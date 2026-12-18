"""Refresh the supplement from a VocaTape checkout and its locally reviewed master images."""
import argparse
import base64
import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def put(path, data):
    if path.exists() and path.read_bytes() == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.part')
    temp.write_bytes(data)
    temp.replace(path)


def read(path):
    return json.loads(path.read_bytes())


def csv_index(path, columns):
    with path.open(encoding='utf-8-sig', newline='') as file:
        return {tuple(r[k] for k in columns): r for r in csv.DictReader(file)}


BOOKS = {
    '小学英语':'primary', '初中英语':'junior', '高中英语':'senior', 'PET 备考词汇':'pet',
    '雅思听力核心词':'listening', '雅思考试词汇':'ielts', '牛津常用词':'oxford',
    '四级常用词':'cet4', '六级常用词':'cet6', '英语专四':'tem4', '英语专八':'tem8'
}


def catalog(root, entries):
    by_id = {e['id']: {} for e in entries}
    with (root / 'data/听写词库.csv').open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            key = row['词条编号']
            if key not in by_id:
                continue
            item = by_id[key]
            require(item.setdefault('level', row['参考难度']) == row['参考难度'], key)
            item.setdefault('books', []).append(BOOKS[row['词库']])
            if row['场景']:
                item['scene'] = row['场景']
    require(all(row.get('books') for row in by_id.values()), 'Missing category')
    return (json.dumps(dict(topics=[[v,k] for k,v in BOOKS.items()],entries=by_id),
                       ensure_ascii=False,separators=(',',':'))+'\n').encode()


def build(root, master, standalone=False):
    source = root / 'data/vocatape'
    raw = (source / 'entries.jsonl').read_bytes()
    text = read(source / 'manifest.json')
    require(sha(raw) == text['sha256'], 'Text checksum')
    entries = list(map(json.loads, raw.splitlines()))
    require(len(entries) == text['entries'] == len({e['id'] for e in entries}), 'Text IDs')
    # A standalone edition can include newer approved images than the live site.
    site = read(master / 'approved.json') if standalone else read(source / 'art/manifest.json')
    full = read(master / 'master.json')
    for key in ('textSha256', 'queueSha256', 'model', 'formatVersion'):
        require(site[key] == full[key], key)
    require(full['textSha256'] == text['sha256'], 'Image edition')
    images = {row['id']: row for row in full['images']}
    require(len(site['images']) == len(full['images']) == len(images), 'Image count')
    for row in site['images']:
        require(row['grade'] == 'A', row['id'])
        original = dict(images[row['id']])
        del original['sha256']
        if standalone:
            require(original == row, row['id'])
        else:
            require({**original, 'sha256': row['sha256']} == row, row['id'])
            require(sha((source / 'art' / (row['key']+'.webp')).read_bytes()) == row['sha256'], row['id'])
    words = csv_index(root / 'data/听写词库.csv', ['词条编号'])
    clips = csv_index(root / 'data/音轨清单.csv', ['英文', '口音'])

    @lru_cache(maxsize=12)
    def audio_pack(pack):
        return read(root / 'public' / f'audio-{pack}.json')

    media = []
    for e in entries:
        key, term = e['id'], e['headword']
        word = words[(key,)]
        require(word['英文'] == term and word['英音来源'].startswith('b') and word['美音来源'].startswith('a'), key)
        token = sha(key.encode())[:16]
        item = dict(id=key, ipa=dict(gb=word['英音音标'], us=word['美音音标']), audio={})
        for accent, label in [('gb', '英音'), ('us', '美音')]:
            clip = clips[(term, label)]
            require(clip['来源'] == word[label+'来源'] and clip['音频包'] == f"audio-{e['pack']}.json", term)
            data = base64.b64decode(audio_pack(e['pack'])[term][accent], validate=True)
            require(sha(data) == clip['sha256'], term+' '+accent)
            path = f'audio/{token[:2]}/{token}-{accent}.mp3'
            put(OUT / path, data)
            item['audio'][accent] = dict(file=path, voice=clip['来源'], seconds=float(clip['秒数']), sha256=sha(data))
        if key in images:
            art = images.pop(key)
            require(0 < art['sense'] <= len(e['senses']), key)
            data = (master / 'webp' / (art['key']+'.webp')).read_bytes()
            require(sha(data) == art['sha256'], key)
            path = f'images/{token[:2]}/{token}.webp'
            put(OUT / path, data)
            item['image'] = dict(file=path, **{k: v for k, v in art.items() if k != 'id'})
        media.append(item)
    require(not images, 'Unmatched illustrations')
    contents = {
        'catalog.json': catalog(root, entries),
        'entries.jsonl': raw, 'text-manifest.json': (source / 'manifest.json').read_bytes(),
        'media.jsonl': ''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in media).encode(),
    }
    for name in ['ECDICT.txt','english-chinese-words.txt','Word-Atlas.md']:
        put(OUT / 'licenses' / name, (root / 'licenses' / name).read_bytes())
    result = dict(name='VocaTape Dictionary', formatVersion=1,
                  counts={k: text[k] for k in ('entries','senses','examples','collocations')},
                  sha256={k: sha(v) for k,v in contents.items()},
                  audioModel='Kokoro-82M v1.0', imageModel='Qwen-Image 2.1 FP8',
                  imageReview=full['model'], queueSha256=full['queueSha256'])
    result['counts'].update(audio=len(media)*2, images=len(full['images']))
    for filename, data in contents.items():
        put(OUT / filename, data)
    put(OUT / 'manifest.json', (json.dumps(result,indent=2,ensure_ascii=False)+'\n').encode())
    print(result['counts'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout',type=Path)
    parser.add_argument('--masters',type=Path)
    parser.add_argument('--standalone',action='store_true',help='Verify against the reviewed queue instead of the web snapshot')
    args = parser.parse_args()
    build(args.checkout, args.masters or args.checkout / 'offline/illustrations/terra-v2', args.standalone)
