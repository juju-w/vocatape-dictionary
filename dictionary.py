"""Read and verify a local VocaTape Dictionary. Python 3.9+ standard library."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(ok, description):
    if not ok:
        raise ValueError(description)


def rows(name):
    with (ROOT / name).open(encoding='utf8') as source:
        for line in source:
            yield json.loads(line)


def lookup(word):
    key = word.strip().casefold().replace('’', "'")
    for item in rows('entries.jsonl'):
        if key in (item['id'], item['headword'].casefold(), item['display'].casefold()):
            asset = next(row for row in rows('media.jsonl') if row['id'] == item['id'])
            yield {**item, **asset}


def verify():
    info = json.loads((ROOT / 'manifest.json').read_bytes())
    check(info['formatVersion'] == 1, 'Format')
    for name in ['entries.jsonl','media.jsonl','text-manifest.json','catalog.json']:
        check(sha256((ROOT / name).read_bytes()).hexdigest() == info['sha256'][name], name)
    check(json.loads((ROOT / 'text-manifest.json').read_bytes())['sha256'] == info['sha256']['entries.jsonl'], 'Edition')
    entries = {}
    counts = Counter()
    for row in rows('entries.jsonl'):
        key = row['id']
        check(key not in entries and row['senses'] and row['headword'] and row['tip'], key)
        entries[key] = row
        counts['entries'] += 1
        for sense in row['senses']:
            check(all(sense[field] for field in ('en','zh','pos','ex','col')), key)
            check(all(ex['en'] and ex['zh'] for ex in sense['ex']), key)
            check(all(col.count('｜') == 1 for col in sense['col']), key)
            counts.update(senses=1,examples=len(sense['ex']),collocations=len(sense['col']))
    paths = set()

    def asset(item, name):
        check(item['file'] == name and name not in paths, name)
        paths.add(name)
        data = (ROOT / name).read_bytes()
        check(sha256(data).hexdigest() == item['sha256'], name)
        return data

    for row in rows('media.jsonl'):
        key = row['id']
        entry = entries.pop(key)
        tag = sha256(key.encode()).hexdigest()[:16]
        check(set(row['audio']) == {'gb','us'}, key)
        for accent, prefix in [('gb','b'),('us','a')]:
            track = row['audio'][accent]
            check(row['ipa'][accent] and track['seconds'] > 0 and track['voice'].startswith(prefix), key)
            data = asset(track, f'audio/{tag[:2]}/{tag}-{accent}.mp3')
            check(len(data) > 1024 and (data.startswith(b'ID3') or data[0] == 255 and data[1]&224 == 224), key)
            counts['audio'] += 1
        if 'image' in row:
            art = row['image']
            check(art['grade']=='A' and 1 <= art['sense'] <= len(entry['senses']), key)
            data = asset(art, f'images/{tag[:2]}/{tag}.webp')
            check(data[:4] == b'RIFF' and data[8:12] == b'WEBP' and
                  int.from_bytes(data[4:8],'little')+8 == len(data), key)
            if data[12:16] == b'VP8X':
                size = [int.from_bytes(data[i:i+3],'little')+1 for i in (24,27)]
            else:
                check(data[12:16] == b'VP8 ' and data[23:26] == b'\x9d\x01\x2a', key)
                size = [int.from_bytes(data[i:i+2],'little') & 16383 for i in (26,28)]
            check(size == [1024,1024], key)
            counts['images'] += 1
    check(not entries, 'Missing media')
    actual = {p.relative_to(ROOT).as_posix() for folder in ('images','audio')
              for p in (ROOT / folder).rglob('*') if p.is_file() and p.name != '.DS_Store'}
    check(paths == actual,'Unlisted media')
    check(dict(counts) == info['counts'], 'Counts')
    return dict(counts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('word', nargs='?')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    if args.verify:
        print(verify())
    elif args.word:
        matches = list(lookup(args.word))
        print(json.dumps(matches, indent=2, ensure_ascii=False))
        raise SystemExit(0 if matches else 1)
    else:
        parser.print_help()
