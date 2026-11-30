"""Explicit folder grants; no shell, code execution, or model-selected permissions."""
import ast
import csv
import io
import json
import math
import operator
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zipfile import ZipFile

MAX_BYTES = 5_000_000
MAX_ROWS = 20_000


class FileTools:
    def __init__(self, grants, confirm, protected):
        self.grants = grants
        self.confirm = confirm
        self.protected = Path(protected).resolve()

    def path(self, value, write=False):
        raw = Path(value).expanduser()
        if not raw.is_absolute():
            raise PermissionError('To‘liq fayl yo‘lini ko‘rsating.')
        p = raw.resolve()
        if p == self.protected or self.protected in p.parents:
            raise PermissionError('Dastur va sozlamalar papkasiga kirish taqiqlangan.')
        if any(x.startswith('.') for x in p.parts) or ':' in p.name:
            raise PermissionError('Yashirin fayl yoki maxsus oqimga kirish taqiqlangan.')
        allowed = False
        for grant in self.grants:
            root = Path(grant['path']).expanduser().resolve(strict=True)
            if not root.is_dir() or root == Path(root.anchor):
                continue
            if (p == root or root in p.parents) and grant.get('write' if write else 'read') is True:
                allowed = True
        if not allowed:
            raise PermissionError('Bu yo‘l uchun ruxsat berilmagan.')
        if p.exists() and p.is_file() and p.stat().st_size > MAX_BYTES:
            raise ValueError('Fayl 5 MB dan katta.')
        return p

    def list_files(self, path):
        p = self.path(path)
        result = []
        for child in sorted(p.iterdir()):
            try:
                safe = self.path(str(child))
            except PermissionError:
                continue
            result.append({'path': str(safe), 'folder': safe.is_dir()})
            if len(result) == 100:
                break
        if not self.confirm('Fayl nomlarini AI xizmatiga yuborish', result):
            raise PermissionError('Bekor qilindi.')
        return result

    def read_text(self, path):
        p = self.path(path)
        if p.suffix.lower() not in {'.txt', '.md', '.csv', '.json'}:
            raise ValueError('Faqat txt, md, csv, json qo‘llanadi.')
        text = p.read_text(encoding='utf-8-sig')
        if len(text) > 16000:
            raise ValueError('Matn 16000 belgidan katta. Kichikroq fayl tanlang.')
        if not self.confirm(f'{p}: matnni AI xizmatiga yuborish', text):
            raise PermissionError('Bekor qilindi.')
        return text

    def summarize_table(self, path, column, sheet=None):
        p = self.path(path)
        rows = []
        if p.suffix.lower() == '.csv':
            with p.open(encoding='utf-8-sig', newline='') as f:
                reader = csv.DictReader(f)
                if column not in (reader.fieldnames or []):
                    raise ValueError('Ustun topilmadi (nomi aynan mos bo‘lsin).')
                for row in reader:
                    rows.append(row[column])
                    if len(rows) > MAX_ROWS:
                        raise ValueError('20000 qatordan ko‘p.')
        elif p.suffix.lower() == '.xlsx':
            from openpyxl import load_workbook
            with ZipFile(p) as z:
                if sum(i.file_size for i in z.infolist()) > 30_000_000:
                    raise ValueError('XLSX ochilganda juda katta.')
            wb = load_workbook(p, read_only=True, data_only=False, keep_links=False)
            try:
                ws = wb[sheet] if sheet else wb.active
                if ws.max_column > 200 or ws.max_row > MAX_ROWS + 1:
                    raise ValueError('Jadval 200 ustun yoki 20000 qatordan katta.')
                iterator = ws.iter_rows(values_only=True)
                headers = list(next(iterator, ()))
                if column not in headers or headers.count(column) != 1:
                    raise ValueError('Ustun topilmadi yoki nomi takrorlangan.')
                index = headers.index(column)
                rows = [r[index] for r in iterator]
            finally:
                wb.close()
        else:
            raise ValueError('Faqat CSV yoki XLSX.')
        values = []
        blanks = 0
        for row_number, value in enumerate(rows, 2):
            if value is None or str(value).strip() == '':
                blanks += 1
                continue
            if isinstance(value, bool) or str(value).startswith('='):
                raise ValueError(f'{row_number}-qatorda formula yoki mantiqiy qiymat bor. Son kerak.')
            try:
                number = Decimal(str(value).strip())
            except InvalidOperation:
                raise ValueError(f'{row_number}-qatorda son emas: {str(value)[:60]}') from None
            if not number.is_finite():
                raise ValueError('Cheksiz yoki NaN son taqiqlangan.')
            values.append(number)
        if not values:
            raise ValueError('Sonlar yo‘q.')
        total = sum(values, Decimal(0))
        result = {'column': column, 'count': len(values), 'blank': blanks,
                  'sum': str(total), 'min': str(min(values)), 'max': str(max(values)),
                  'average': str(total / len(values))}
        if not self.confirm('Hisob natijasini AI xizmatiga yuborish', result):
            raise PermissionError('Bekor qilindi.')
        return result

    def write_report(self, path, content):
        p = self.path(path, write=True)
        if p.suffix.lower() not in {'.txt', '.md', '.csv', '.json'}:
            raise ValueError('Hisobot: txt, md, csv yoki json bo‘lsin.')
        if len(content.encode('utf-8')) > 100_000:
            raise ValueError('Hisobot juda katta.')
        if p.exists():
            raise FileExistsError('Mavjud fayl almashtirilmaydi. Yangi nom tanlang.')
        if not p.parent.is_dir():
            raise ValueError('Avval papkani yarating va ruxsat bering.')
        if p.suffix.lower() == '.json':
            json.loads(content)
        if p.suffix.lower() == '.csv':
            for row in csv.reader(io.StringIO(content)):
                if any(c.lstrip().startswith(('=', '+', '-', '@', '\t', '\r')) for c in row if c):
                    raise ValueError('CSV formulasi yoki formula kabi boshlanuvchi katak taqiqlangan; TXT tanlang.')
        if not self.confirm(f'Yangi fayl yozish: {p}', content):
            raise PermissionError('Bekor qilindi.')
        # Revalidate after human review; exclusive creation never overwrites an existing file.
        p = self.path(path, write=True)
        with p.open('x', encoding='utf-8', newline='') as f:
            f.write(content)
        return {'saved': str(p)}


def calculate(expression):
    if len(expression) > 250:
        raise ValueError('Ifoda juda uzun.')
    tree = ast.parse(expression, mode='eval')
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.Mod: operator.mod}
    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return Decimal(str(node.value))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            value = ops[type(node.op)](visit(node.left), visit(node.right))
            if not value.is_finite() or abs(value) > Decimal('1e30'):
                raise ValueError('Natija chegaradan tashqarida.')
            return value
        raise ValueError('Faqat sonlar, qavs va + - * / % belgilariga ruxsat.')
    return str(visit(tree.body))
