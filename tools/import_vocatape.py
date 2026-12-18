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


def build(root, master):
    source = root / 'data/vocatape'
    raw = (source / 'entries.jsonl').read_bytes()
    text = read(source / 'manifest.json')
    require(sha(raw) == text['sha256'], 'Text checksum')
    entries = list(map(json.loads, raw.splitlines()))
    require(len(entries) == text['entries'] == len({e['id'] for e in entries}), 'Text IDs')
    site, full = read(source / 'art/manifest.json'), read(master / 'master.json')
    for key in ('textSha256', 'queueSha256', 'model', 'formatVersion'):
        require(site[key] == full[key], key)
    require(full['textSha256'] == text['sha256'], 'Image edition')
    images = {row['id']: row for row in full['images']}
    require(len(site['images']) == len(full['images']) == len(images), 'Image count')
    for row in site['images']:
        require({**images[row['id']], 'sha256': row['sha256']} == row, row['id'])
        require(row['grade'] == 'A' and sha((source / 'art' / (row['key']+'.webp')).read_bytes()) == row['sha256'], row['id'])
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
    args = parser.parse_args()
    build(args.checkout, args.masters or args.checkout / 'offline/illustrations/terra-v2')
