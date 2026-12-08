#!/usr/bin/env python3
"""
update_ukraine_data.py — 匯入手動下載的烏克蘭海關 Excel，並重跑 HS 8507 分析
Import manually downloaded Ukraine customs Excel files and rerun the HS 8507 analysis.

Ukraine customs (customs.gov.ua/en/statistika-ta-reiestri) blocks automated
downloads, so download these two files by hand from the current-year tab:
  - "Сумарний обсяг імпорту та експорту по країнах"                       -> country_goods
  - "Зовнішня торгівля України із зазначенням основних країн - контрагентів" -> goods_country

Then run:
    python scripts/update_ukraine_data.py                 # looks in ~/Downloads
    python scripts/update_ukraine_data.py path/to/file.xlsx ...
    python scripts/update_ukraine_data.py --no-run        # import only, skip analysis
    python scripts/update_ukraine_data.py --check         # only verify files already in data/raw

The script reads each file's title row to work out which report it is and
what period it covers, renames it to "<MM> month_<YYYY>_<kind>.xlsx", moves it
into data/raw/<kind>/, and deletes any older partial-year file for the same
year (otherwise the analysis would count that year twice).
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
KINDS = {
    # kind: phrase that appears in the report's title cell
    "country_goods": "Сумарний обсяг імпорту та експорту по країнах",
    "goods_country": "із зазначенням основних країн",
}
PERIOD_RE = re.compile(
    r"з\s+(\d{2})\.(\d{2})\.(\d{4}).*?по\s+(\d{2})\.(\d{2})\.(\d{4})", re.S
)
NAME_RE = re.compile(r"^(\d+)\s*month_(\d{4})_(country_goods|goods_country)\.xlsx$")
ANALYSIS = [
    "scripts/fetch_ukraine_taiwan_8507.py",
    "scripts/fetch_ukraine_hs8507_all_countries.py",
    "scripts/chart_ukraine_hs8507.py",
    "scripts/chart_taiwan_ukraine_growth.py",
]


def read_title(path: Path) -> str:
    wb = load_workbook(path, read_only=True)
    try:
        ws = wb.worksheets[0]
        for row in ws.iter_rows(min_row=1, max_row=3, values_only=True):
            for v in row:
                if isinstance(v, str) and v.strip():
                    return v
    finally:
        wb.close()
    return ""


def identify(path: Path):
    """Return (kind, year, months) from the file's title, or None if unrecognised."""
    title = read_title(path)
    kind = next((k for k, phrase in KINDS.items() if phrase in title), None)
    m = PERIOD_RE.search(title)
    if not kind or not m:
        return None
    d1, m1, y1, d2, m2, y2 = (int(x) for x in m.groups())
    if y1 != y2 or (d1, m1) != (1, 1):
        sys.exit(f"Unexpected period in {path.name}: {m.group(0)!r} (expected Jan 1 to a date in the same year)")
    return kind, y2, m2


def target_name(kind: str, year: int, months: int) -> str:
    return f"{months:02d} month_{year}_{kind}.xlsx"


def remove_superseded(kind: str, year: int, months: int) -> None:
    for f in (RAW / kind).glob("*.xlsx"):
        m = NAME_RE.match(f.name)
        if m and m.group(3) == kind and int(m.group(2)) == year and int(m.group(1)) < months:
            print(f"  removing older {f.name} (superseded by {months}-month data)")
            f.unlink()


def import_file(src: Path) -> bool:
    info = identify(src)
    if info is None:
        return False
    kind, year, months = info
    dest = RAW / kind / target_name(kind, year, months)
    print(f"{src.name}\n  -> {kind}, {year}, {months} months")
    if dest.exists() and dest.resolve() != src.resolve():
        print(f"  {dest.name} already exists; replacing it")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.resolve() != src.resolve():
        shutil.move(str(src), dest)
    print(f"  saved as data/raw/{kind}/{dest.name}")
    remove_superseded(kind, year, months)
    return True


def check_existing() -> bool:
    """Make sure every file in data/raw matches its name and there's one file per year."""
    ok = True
    for kind in KINDS:
        per_year = {}
        for f in sorted((RAW / kind).glob("*.xlsx")):
            if f.name.startswith("~$"):
                continue
            info = identify(f)
            expected = target_name(*info) if info else None
            if info is None or info[0] != kind:
                print(f"  ! {kind}/{f.name}: title doesn't look like a {kind} report")
                ok = False
            elif f.name != expected:
                print(f"  ! {kind}/{f.name}: contents say it should be named {expected!r}")
                ok = False
            m = NAME_RE.match(f.name)
            if m:
                per_year.setdefault(m.group(2), []).append(f.name)
        for year, names in per_year.items():
            if len(names) > 1:
                print(f"  ! {kind}: {len(names)} files for {year} ({', '.join(names)}); that year would be double-counted")
                ok = False
    print("  all raw files look consistent" if ok else "  fix the issues above before trusting the output")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", type=Path, help="files or folders to import (default: ~/Downloads)")
    ap.add_argument("--no-run", action="store_true", help="import files but don't rerun the analysis")
    ap.add_argument("--check", action="store_true", help="only check files already in data/raw")
    args = ap.parse_args()

    if not args.check:
        candidates = []
        for p in args.paths or [Path.home() / "Downloads"]:
            p = p.expanduser()
            candidates += sorted(p.glob("*.xls*")) if p.is_dir() else [p]
        candidates = [c for c in candidates if not c.name.startswith("~$")]
        if any(c.suffix.lower() == ".xls" for c in candidates):
            print("Note: .xls files are skipped; download the .xlsx version of the report.")
        imported = sum(import_file(c) for c in candidates if c.suffix.lower() == ".xlsx")
        print(f"\nImported {imported} file(s).")

    print("\nChecking data/raw ...")
    if not check_existing():
        sys.exit(1)
    if args.check or args.no_run:
        return

    for script in ANALYSIS:
        print(f"\n=== Running {script}")
        subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
