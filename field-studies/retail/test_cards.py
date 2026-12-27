import tempfile
import unittest
from pathlib import Path
from cards import read_products

HEADER = 'sku,item,pack,section,usd\n'
ROW = 'FS2701,Twine,50 m,Tools,6.50\n'


class InputTests(unittest.TestCase):
    def check_rows(self, data):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "input.csv"
            path.write_text(HEADER + data, encoding="utf-8")
            return read_products(path)

    def test_input(self):
        self.assertEqual(self.check_rows(ROW)[0][4], '6.50')

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            self.check_rows(ROW + ROW)

    def test_invalid_price(self):
        for value in ('0.00', '-3.00', '1.234', 'NaN', '100.00', ''):
            with self.subTest(price=value), self.assertRaisesRegex(ValueError, 'price'):
                self.check_rows(ROW.replace('6.50', value))

    def test_invalid_sku(self):
        with self.assertRaisesRegex(ValueError, 'Invalid SKU'):
            self.check_rows(ROW.replace('FS2701', '../abc'))

    def test_wrong_count(self):
        for size in (0, 9):
            with self.subTest(size=size), self.assertRaisesRegex(ValueError, '1 to 8'):
                self.check_rows(''.join(ROW.replace('2701', str(2700+i)) for i in range(size)))

    def test_empty_and_long_text(self):
        for name in ('', 'a' * 21):
            with self.assertRaisesRegex(ValueError, 'label'):
                self.check_rows(ROW.replace('Twine', name))
