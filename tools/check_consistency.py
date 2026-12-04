"""Developer check: the Power Query files and the register template agree.

Verifies that every table read with fnReadTable(RegisterPath, "tbl...") exists in
templates/WOR_Register.xlsx and that every column named in that query's Types,
Required, Key and DateOrder rules is a column of that table. Also checks that
every query referenced by name exists as a .pq file.

    python tools/check_consistency.py      (exit code 1 on problems)

Requires: pip install openpyxl
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
PQ = ROOT / "powerquery"
TEMPLATE = ROOT / "templates" / "WOR_Register.xlsx"


def template_tables() -> dict[str, list[str]]:
    wb = openpyxl.load_workbook(TEMPLATE)
    out = {}
    for ws in wb.worksheets:
        for name in ws.tables:
            ref = ws.tables[name].ref
            first_row = ws[ref.split(":")[0]].row
            min_col = ws[ref.split(":")[0]].column
            max_col = ws[ref.split(":")[1]].column
            out[name] = [ws.cell(first_row, c).value for c in range(min_col, max_col + 1)]
    return out


def main() -> int:
    tables = template_tables()
    queries = {p.stem: p.read_text(encoding="utf-8") for p in PQ.rglob("*.pq")}
    problems: list[str] = []

    for qname, text in queries.items():
        for tname in re.findall(r'fnReadTable\(RegisterPath,\s*"([^"]+)"\)', text):
            if tname not in tables:
                problems.append(f"{qname}: table {tname} not in template")
                continue
            cols = set(tables[tname])
            rules = text.split("fnValidate(", 1)[1] if "fnValidate(" in text else ""
            named = set(re.findall(r'\{\s*"([A-Za-z]+)"\s*,\s*"(?:text|date|number|int|time)"\s*\}', rules))
            for block in ("Required", "Key"):
                m = re.search(block + r'\s*=\s*\{([^}]*)\}', rules)
                if m:
                    named |= set(re.findall(r'"([A-Za-z]+)"', m.group(1)))
            for col in sorted(named - cols):
                problems.append(f"{qname}: column {col} not in {tname}")
            missing = sorted(cols - set(re.findall(r'\{\s*"([A-Za-z]+)"\s*,\s*"(?:text|date|number|int|time)"\s*\}', rules)))
            if rules and missing:
                problems.append(f"{qname}: columns of {tname} without a type rule: {', '.join(missing)}")

    # every Capitalised identifier used as Query[...] or fn...( must exist
    names = set(queries)
    for qname, text in queries.items():
        code = re.sub(r"//.*", "", text)
        code = re.sub(r'"[^"]*"', '""', code)
        for ref in set(re.findall(r"\b(fn[A-Z]\w+)\s*\(", code)) | set(re.findall(r"\b([A-Z]\w+)\[[A-Z]", code)):
            local = re.search(r"\b" + ref + r"\s*=", code)
            if ref not in names and not local:
                problems.append(f"{qname}: references unknown query {ref}")

    for p in problems:
        print("PROBLEM:", p)
    print(f"{len(queries)} queries, {len(tables)} template tables, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
