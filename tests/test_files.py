import tempfile
import unittest
from pathlib import Path
from jarvis.files import FileTools, calculate


class FileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.docs = self.base / 'docs'
        self.docs.mkdir()
        self.app = self.base / 'app'
        self.app.mkdir()
        self.files = FileTools([{'path': str(self.docs), 'read': True, 'write': True}], lambda *a: True, self.app)

    def test_escape_and_sibling_denied(self):
        for path in [self.docs / '..' / 'secret.txt', self.base / 'docs_other' / 'x.txt', self.app / '.env']:
            with self.assertRaises(PermissionError):
                self.files.path(str(path))

    def test_symlink_denied(self):
        secret = self.base / 'secret.txt'
        secret.write_text('secret')
        link = self.docs / 'linked.txt'
        try:
            link.symlink_to(secret)
        except OSError:
            self.skipTest('OS disallows symlinks')
        with self.assertRaises(PermissionError):
            self.files.read_text(str(link))

    def test_read_only_grant_denies_writes(self):
        self.files.grants[0]['write'] = False
        with self.assertRaises(PermissionError):
            self.files.write_report(str(self.docs / 'x.txt'), 'test')

    def test_write_confirmation_and_no_overwrite(self):
        p = self.docs / 'report.txt'
        self.files.confirm = lambda *a: False
        with self.assertRaises(PermissionError):
            self.files.write_report(str(p), 'new')
        self.assertFalse(p.exists())
        self.files.confirm = lambda *a: True
        self.files.write_report(str(p), 'original')
        with self.assertRaises(FileExistsError):
            self.files.write_report(str(p), 'changed')
        self.assertEqual(p.read_text(), 'original')

    def test_read_needs_cloud_confirmation(self):
        p = self.docs / 'text.txt'
        p.write_text('private')
        self.files.confirm = lambda *a: False
        with self.assertRaises(PermissionError):
            self.files.read_text(str(p))

    def test_decimal_csv(self):
        p = self.docs / 'sales.csv'
        p.write_text('amount,name\n0.1,A\n0.2,B\n,C\n', encoding='utf-8')
        result = self.files.summarize_table(str(p), 'amount')
        self.assertEqual(result['sum'], '0.3')
        self.assertEqual(result['count'], 2)
        self.assertEqual(result['blank'], 1)

    def test_bad_numbers_fail(self):
        p = self.docs / 'sales.csv'
        for value in ['NaN', 'Infinity', '=SUM(A1:A2)', 'abc']:
            p.write_text('amount\n' + value + '\n')
            with self.assertRaises(ValueError):
                self.files.summarize_table(str(p), 'amount')

    def test_xlsx_and_formula_rejection(self):
        from openpyxl import Workbook
        p = self.docs / 'test.xlsx'
        wb = Workbook()
        ws = wb.active
        ws.append(['summa'])
        ws.append([10])
        ws.append([20])
        wb.save(p)
        self.assertEqual(self.files.summarize_table(str(p), 'summa')['sum'], '30')
        ws.append(['=1+1'])
        wb.save(p)
        with self.assertRaises(ValueError):
            self.files.summarize_table(str(p), 'summa')
        wb.close()

    def test_csv_formula_injection_denied(self):
        with self.assertRaises(ValueError):
            self.files.write_report(str(self.docs / 'bad.csv'), 'name\n=HYPERLINK("x")')

    def test_arithmetic_no_code(self):
        self.assertEqual(calculate('0.1 + 0.2'), '0.3')
        self.assertEqual(calculate('2500000 * 12 / 100'), '300000')
        for bad in ['__import__("os").system("echo bad")', '2**999', 'True', '1/0']:
            with self.assertRaises((ValueError, ArithmeticError)):
                calculate(bad)


if __name__ == '__main__':
    unittest.main()
