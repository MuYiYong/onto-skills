"""Offline checks for the JGJ/T 320-2026 navigation indexes."""
import csv
from collections import Counter
from pathlib import Path
import unittest


STANDARD = (Path(__file__).resolve().parents[1] / 'knowledge' / 'finance' /
            'housing-provident-fund' / 'standards')


def read_index(filename):
    with (STANDARD / filename).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


class ProvidentFundIndexes(unittest.TestCase):
    def test_body_inventory_and_codebook_links(self):
        rows = read_index('field-index.tsv')
        books = read_index('codebook-index.tsv')
        tables = {r['表号'] for r in books}
        self.assertEqual(len(tables), len(books))
        self.assertEqual(Counter(t[0] for t in tables), {'A': 90, 'B': 11})
        self.assertEqual(len(rows), len({r['标识符'] for r in rows}))
        # Counts from the 30 body tables; the preface uses a different count.
        self.assertEqual(Counter(r['标识符'][:2] for r in rows), {
            '01': 25, '02': 25, '03': 83, '04': 353,
            '05': 28, '06': 18, '07': 83, '08': 29,
        })
        self.assertEqual(Counter(r['正文约束'] for r in rows), {'M': 385, 'C': 97, 'O': 162})
        self.assertEqual(len({r['正文表号'] for r in rows}), 30)
        for row in rows:
            with self.subTest(identifier=row['标识符']):
                self.assertRegex(row['标识符'], r'^[0-9]{8}$')
                self.assertGreaterEqual(int(row['印刷页']), 27)
                self.assertLessEqual(int(row['印刷页']), 204)
                if row['引用码表']:
                    self.assertIn(row['引用码表'], tables)
                self.assertEqual(bool(row['C项核验提示']), row['正文约束'] == 'C')

    def test_shared_names_and_record_context(self):
        rows = read_index('field-index.tsv')
        self.assertEqual({(r['标识符'], r['数据项名称']) for r in rows if r['数据项代码'] == 'GRZH'},
                         {('04030017', '个人账号'), ('04040001', '个人账号')})
        by_id = {r['标识符']: r for r in rows}
        self.assertEqual(by_id['04030003']['引用码表'], 'A.4.5')
        self.assertEqual(by_id['04030020']['引用码表'], 'A.4.7')
        self.assertEqual(by_id['01010003']['引用码表'], 'B.1.1')
        self.assertEqual(by_id['01010005']['正文约束'], 'C')
        self.assertEqual(by_id['04040017']['数据项名称'], by_id['04050018']['数据项名称'])
        self.assertNotEqual(by_id['04040017']['C项核验提示'], by_id['04050018']['C项核验提示'])
        self.assertEqual(by_id['04030069']['数据格式'], 'n..18,2')
        self.assertEqual(by_id['07060012']['数据格式'], 'YYYY-MM')
        self.assertEqual(by_id['06030001']['数据格式'], 'YYYYMMDDThhmmss')

    def test_appendix_keys_retain_source_grain(self):
        rows = read_index('table-index.tsv')
        keys = {row['表号']: row['标为M/PK的数据项代码（按原表顺序）'].split(' + ') for row in rows}
        self.assertEqual(len(keys), len(rows))
        self.assertEqual(len(keys), 28)
        self.assertEqual(len({r['附录C分类'] for r in rows}), 9)
        self.assertEqual(keys['C.2.3'], ['ZXBH', 'JKHTBH', 'JKRZJLX', 'JKRZJHM'])
        self.assertEqual(keys['C.2.4'], ['ZXBH', 'JKHTBH'])
        self.assertEqual(keys['C.3.1'], ['ZXBH', 'GRZH', 'GJJZHLX', 'YWLSH', 'JZRQ'])
        self.assertEqual(keys['C.3.2'], ['ZXBH', 'GRZH', 'GJJZHLX', 'YWFSRQ', 'YWLSH'])
