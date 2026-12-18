"""Cross-check the download formats without model access or third-party libraries."""
import csv
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from build_atlas import ROOT, WEB, COLUMNS, slug, table
from package_public import safe_output, write_zip


def read(name):
    return json.loads((ROOT/name).read_bytes())


class Edition(unittest.TestCase):
    def test_index_and_all_chunks(self):
        index = read(WEB/'index.json')
        records = read('data/vocatape.json')
        self.assertEqual(index['chunk'],100)
        self.assertEqual(index['count'],len(records))
        self.assertEqual(len(index['words']),len(records))
        self.assertEqual(len({e['id'] for e in records}),len(records))
        for n in range(0,len(records),100):
            self.assertEqual(records[n:n+100],read(WEB/'entries'/f'{n//100}.json'))
        for row, word in zip(index['words'],records):
            self.assertEqual(row[:3],[word['id'],word['w'],word['senses'][0]['zh']])
            self.assertEqual(index['cefr'][row[4]],word['cefr'])
            self.assertEqual(index['topics'][row[5]][0],word['topic'])
            self.assertEqual(row[6],7 if 'imageSense' in word else 6)
            if 'imageSense' in word:
                self.assertTrue(1<=word['imageSense']<=len(word['senses']))
            self.assertEqual(row[7],'|'.join(s['pos']+' '+s['zh'] for s in word['senses'][1:]))
        self.assertTrue(any(r.get('imageSense',0)>1 for r in records))
        self.assertTrue(any(len(r['senses'])>3 for r in records))

    def test_csv_join(self):
        info = read('manifest.json')['counts']
        entries = {r['id']:r for r in read('data/vocatape.json')}
        with (ROOT/'data/vocatape.csv').open(encoding='utf-8-sig',newline='') as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(reader.fieldnames,list(COLUMNS))
            self.assertEqual([r['id'] for r in reader],list(entries))
        with (ROOT/'data/senses.csv').open(encoding='utf-8-sig',newline='') as stream:
            senses = list(csv.DictReader(stream))
        self.assertEqual(len(senses),info['senses'])
        self.assertEqual(sum(1+bool(x['example2_en']) for x in senses),info['examples'])
        self.assertEqual(sum(int(x['illustrated']) for x in senses),info['images'])
        self.assertEqual(len({(r['id'],r['sense']) for r in senses}),len(senses))
        for row in senses:
            e = entries[row['id']]
            s = e['senses'][int(row['sense'])-1]
            self.assertEqual(row['zh'],s['zh'])
            self.assertEqual(row['collocations'],' ; '.join(s['col']))

    def test_portable_names_and_cells(self):
        for pair in [('ms','ms.'),('no','no.')]:
            self.assertNotEqual(*map(slug,pair))
        self.assertEqual(slug('con'),'vt-con')
        self.assertEqual(slug("we'll"),'we-ll')
        self.assertIn("'-facing",table(['word'],[['-facing']]).decode())

    def test_safe_output(self):
        for directory in (ROOT,ROOT.parent,ROOT/'images'):
            with self.assertRaises(ValueError):
                safe_output(directory)
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)/'new'
            self.assertEqual(safe_output(dest),dest.resolve())
            dest.mkdir()
            (dest/'keep.txt').write_bytes(b'saved')
            with self.assertRaises(ValueError):
                safe_output(dest)
            self.assertEqual((dest/'keep.txt').read_bytes(),b'saved')
            archive = Path(tmp)/'test.zip'
            with self.assertRaises(ValueError):
                write_zip(archive,{Path('../.env')})
            write_zip(archive,{Path('LICENSE')})
            with zipfile.ZipFile(archive) as z:
                self.assertEqual(z.namelist(),['LICENSE'])


if __name__ == '__main__':
    unittest.main()
