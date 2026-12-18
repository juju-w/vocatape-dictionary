"""Create three portable archives from explicit file lists. No network access."""
import argparse
from hashlib import sha256
from pathlib import Path
import tempfile
import zipfile

from build_atlas import ROOT, WEB, export
from dictionary import check, rows

NOTICES = ('LICENSE','CONTENT_LICENSE.md','SOURCES.md','docs/dataset.md','docs/pipeline.md',
           'licenses/ECDICT.txt','licenses/english-chinese-words.txt','licenses/Word-Atlas.md')
PACKS = ('data','atlas','source')


def inventory():
    generated = export()
    text = {p for p in generated if p.parts[0]=='data'}
    web = {p for p in generated if WEB in p.parents}
    source = set(map(Path,('entries.jsonl','media.jsonl','manifest.json','text-manifest.json',
                           'catalog.json','dictionary.py')))
    for row in rows('media.jsonl'):
        source.update(Path(a['file']) for a in row['audio'].values())
        if 'image' in row:
            source.add(Path(row['image']['file']))
    common = set(map(Path,NOTICES))
    return {'data': text|common|{Path('data/README.md')}, 'atlas': web|common, 'source': source|common}


def write_zip(target, files):
    with zipfile.ZipFile(target,'w') as out:
        for rel in sorted(files):
            path = ROOT/rel
            check(not rel.is_absolute() and '..' not in rel.parts and path.resolve()==path and path.is_file(),str(rel))
            info = zipfile.ZipInfo(rel.as_posix(), date_time=(2026,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_STORED if rel.suffix in ('.mp3','.webp') else zipfile.ZIP_DEFLATED
            out.writestr(info,path.read_bytes())
    with zipfile.ZipFile(target) as archive:
        check(archive.testzip() is None and archive.namelist()==sorted(f.as_posix() for f in files),target)


def digest(path):
    value = sha256()
    with path.open('rb') as source:
        for block in iter(lambda:source.read(1024*1024),b''):
            value.update(block)
    return value.hexdigest()


def safe_output(dest):
    # Require a dedicated output folder. Replace only unmodified previous exports.
    check(not dest.is_symlink(), 'Refusing a symlink output directory')
    dest = dest.resolve()
    check(not ROOT.is_relative_to(dest), 'Refusing the repository or its parent')
    if not dest.exists():
        return dest
    check(dest.is_dir(), 'Expected a directory')
    items = set(dest.iterdir())
    if items:
        archives = [dest/f'vocatape-{k}.zip' for k in PACKS]
        sums = dest/'SHA256SUMS'
        check(items==set(archives+[sums]) and all(p.is_file() and not p.is_symlink() for p in items),
              'Choose a new directory for the release')
        check(sums.read_text(encoding='ascii')==checksums(archives),'Existing downloads have been modified')
    return dest


def checksums(files):
    return ''.join(f'{digest(f)}  {f.name}\n' for f in files)


def package(dest):
    dest = safe_output(dest)
    files = inventory()
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as stage:
        paths = []
        for name in PACKS:
            output = Path(stage)/f'vocatape-{name}.zip'
            write_zip(output,files[name])
            print(output.name,len(files[name]),f'{output.stat().st_size/1048576:.2f} MiB')
            paths.append(output)
        sums = Path(stage)/'SHA256SUMS'
        sums.write_bytes(checksums(paths).encode('ascii'))
        safe_output(dest)
        dest.mkdir(exist_ok=True)
        for path in paths+[sums]:
            path.replace(dest/path.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'dist')
    package(parser.parse_args().out)
