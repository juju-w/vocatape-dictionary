"""Build and validate a VocaTape edition of the Word Atlas file layout."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dictionary import check, rows, verify

WEB = Path('public/atlas')
LEVELS = ('A1','A2','B1','B2','C1','C2')
CHUNK = 100
COLUMNS = ('id','word','ipa_uk','ipa_us','cefr','topic','meanings_zh','definition_en',
           'example1_en','example1_zh','example2_en','example2_zh','collocations',
           'word_family','synonyms','antonyms','tip_zh')


def slug(original):
    # Keep abbreviation dots significant. A bare CON is reserved even with a suffix.
    name = re.sub('[^a-z0-9]+', '-', original.lower()).strip('-')
    if original.endswith('.'):
        name += '-abbr'
    if re.fullmatch(r'con|prn|aux|nul|com[1-9]|lpt[1-9]', name):
        name = 'vt-' + name
    check(re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', name), original)
    return name


def record(entry, media, category):
    first = entry['senses'][0]
    result = dict(id=slug(entry['id']), w=entry['display'], uk=media['ipa']['gb'], us=media['ipa']['us'],
                  senses=entry['senses'], ex=first['ex'], col=first['col'], fam=[], syn=[], ant=[],
                  tip=entry['tip'], cefr=category['level'], topic=category['books'][0], note='',
                  sourceId=entry['id'], headword=entry['headword'], books=category['books'])
    if 'scene' in category:
        result['scene'] = category['scene']
    if 'practice' in entry:
        result.update(practice=entry['practice'], note='仅供查阅，不纳入默认听写。')
    if 'image' in media:
        result['imageSense'] = media['image']['sense']
    return result


def compact(data):
    return (json.dumps(data, ensure_ascii=False, separators=(',',':'))+'\n').encode()


def table(header, lines):
    out = StringIO(newline='')
    writer = csv.writer(out, lineterminator='\r\n')
    writer.writerow(header)
    for row in lines:
        # Quote formula-like text (including the suffix -facing) for spreadsheet readers.
        writer.writerow(["'" + v if isinstance(v,str) and v.lstrip().startswith(('=', '+', '-', '@'))
                         else v for v in row])
    return out.getvalue().encode('utf-8-sig')


def summary(row):
    ex1, ex2 = row['ex']
    return [row['id'],row['w'],row['uk'],row['us'],row['cefr'],row['topic'],
            ' | '.join(s['pos']+' '+s['zh'] for s in row['senses']),
            ' | '.join(s['en'] for s in row['senses']),
            ex1['en'],ex1['zh'],ex2['en'],ex2['zh'],' ; '.join(row['col']),'','','',row['tip']]


def sense_rows(entries):
    for entry in entries:
        for n, sense in enumerate(entry['senses'], 1):
            pair = sense['ex']
            second = pair[1] if len(pair)>1 else {}
            yield [entry['id'],n,sense.get('display',entry['w']),sense['pos'],sense['zh'],sense['en'],
                   pair[0]['en'],pair[0]['zh'],second.get('en',''),second.get('zh',''),
                   ' ; '.join(sense['col']),int(entry.get('imageSense')==n)]


def render_text(entries, topics):
    index = []
    for item in entries:
        senses = item['senses']
        more = '|'.join(s['pos']+' '+s['zh'] for s in senses[1:])
        flags = 2 | 4 | int('imageSense' in item)
        index.append([item['id'],item['w'],senses[0]['zh'],item['uk'],LEVELS.index(item['cefr']),
                      list(topics).index(item['topic']),flags,more])
    meta = dict(id='vocatape-dictionary',version=1,name='VocaTape Dictionary',license='CC BY 4.0',
                count=len(entries),examples=sum(len(s['ex']) for r in entries for s in r['senses']),
                illustrated=sum(i[6]&1 for i in index),voiced=len(entries),chunk=CHUNK,
                topics=list(topics.items()),cefr=LEVELS,
                fields=['id','word','zh','ipa','cefr','topic','media','more'],words=index)
    yield WEB/'index.json', compact(meta)
    for start in range(0,len(entries),CHUNK):
        yield WEB/'entries'/f'{start//CHUNK}.json', compact(entries[start:start+CHUNK])
    yield Path('data/vocatape.json'), compact(entries)
    yield Path('data/vocatape.csv'), table(COLUMNS, map(summary,entries))
    yield Path('data/senses.csv'), table(('id','sense','word','pos','zh','en','example1_en','example1_zh',
                                          'example2_en','example2_zh','collocations','illustrated'), sense_rows(entries))


def export(build=False):
    counts = verify()
    catalog = json.loads((ROOT/'catalog.json').read_bytes())
    topics = dict(catalog['topics'])
    sources = {r['id']:r for r in rows('media.jsonl')}
    check(set(catalog['entries']) == set(sources),'Category IDs')
    entries = [record(r,sources[r['id']],catalog['entries'][r['id']]) for r in rows('entries.jsonl')]
    check(len(set(e['id'] for e in entries))==len(entries),'Duplicate media slug')
    check(all(set(e['books'])<=topics.keys() for e in entries),'Unknown word book')
    entries.sort(key=lambda e:(LEVELS.index(e['cefr']),e['w'].casefold(),e['id']))
    expected = set()

    def output(path, data):
        dest = ROOT/path
        if build:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        else:
            check(not dest.is_symlink() and dest.read_bytes()==data, str(path))
        expected.add(path)

    for path, data in render_text(entries, topics):
        output(path,data)

    def convert(item):
        slug_id = item['id']
        source = sources[item['sourceId']]
        items = []
        for src,dst in [('gb','uk'),('us','us')]:
            path = WEB/'audio'/dst/(slug_id+'.mp3')
            original = ROOT/source['audio'][src]['file']
            if build:
                (ROOT/path).parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(original,ROOT/path)
            check(not (ROOT/path).is_symlink() and sha256((ROOT/path).read_bytes()).hexdigest()==source['audio'][src]['sha256'],str(path))
            items.append((path,source['audio'][src]['sha256']))
        if 'image' in source:
            for folder,size,quality in [('img',512,74),('thumb',256,70)]:
                path = WEB/folder/(slug_id+'.webp')
                dest = ROOT/path
                if build:
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    subprocess.run(['cwebp','-quiet','-resize',str(size),str(size),'-q',str(quality),
                                    str(ROOT/source['image']['file']),'-o',str(dest)],check=True)
                buf = dest.read_bytes()
                check(not dest.is_symlink() and buf[:4]==b'RIFF' and buf[8:12]==b'WEBP' and
                      int.from_bytes(buf[4:8],'little')+8==len(buf),str(path))
                if buf[12:16] == b'VP8X':
                    dims = [1+int.from_bytes(buf[i:i+3],'little') for i in (24,27)]
                else:
                    check(buf[12:16]==b'VP8 ' and buf[23:26]==b'\x9d\x01\x2a',str(path))
                    dims = [int.from_bytes(buf[i:i+2],'little')&16383 for i in (26,28)]
                check(dims==[size,size],str(path))
                items.append((path,sha256(buf).hexdigest()))
        return items

    with ThreadPoolExecutor(max_workers=6) as pool:
        assets = dict(pair for group in pool.map(convert,entries) for pair in group)
    check(len(assets)==counts['audio']+2*counts['images'],'Asset count')
    expected.update(assets)
    output(WEB/'SHA256SUMS',''.join(f'{assets[p]}  {p.relative_to(WEB).as_posix()}\n' for p in sorted(assets)).encode())
    actual = {p.relative_to(ROOT) for p in (ROOT/WEB).rglob('*') if p.is_file() and p.name!='.DS_Store'}
    check(actual=={p for p in expected if WEB in p.parents},'Unexpected files in public/atlas')
    return expected


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['build','check'])
    args = parser.parse_args()
    print('Verified files:',len(export(build=args.command=='build')))
