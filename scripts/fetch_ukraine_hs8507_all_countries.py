"""
Ukraine imports of HS 8507 (electric accumulators) — all source countries
Source files: data/raw/country_goods/
Outputs:
  - data/processed/ukraine_hs8507_all_countries.csv   (full detail)
  - data/processed/ukraine_hs8507_by_country_year.csv (pivoted summary)
Charts: run chart_ukraine_hs8507.py
"""

import os
import re
import pandas as pd

# ── Paths ──────────────────────────────────────────────────────────────────────
DATA_DIR  = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "country_goods")
OUT_DIR   = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)

HS_PREFIX = "8507"

COL_COUNTRY = 0
COL_HS      = 3
COL_DESC    = 4
COL_IMP_VAL = 5   # thousands USD
COL_IMP_WT  = 7   # metric tons

# ── Ukrainian → English country names ─────────────────────────────────────────
COUNTRY_EN = {
    "Австралія": "Australia",
    "Австрія": "Austria",
    "Азербайджан": "Azerbaijan",
    "Афганістан": "Afghanistan",
    "Беліз": "Belize",
    "Бельгія": "Belgium",
    "Болгарія": "Bulgaria",
    "Велика Британія": "United Kingdom",
    "В'єтнам": "Vietnam",
    "Вірменія": "Armenia",
    "Гана": "Ghana",
    "Гонконг": "Hong Kong",
    "Греція": "Greece",
    "Грузія": "Georgia",
    "Данія": "Denmark",
    "Естонія": "Estonia",
    "Єгипет": "Egypt",
    "Ізраїль": "Israel",
    "Індія": "India",
    "Індонезія": "Indonesia",
    "Ірландiя": "Ireland",
    "Іспанія": "Spain",
    "Італiя": "Italy",
    "Казахстан": "Kazakhstan",
    "Канада": "Canada",
    "Китай": "China",
    "Кіпр": "Cyprus",
    "Корея, Республіка": "South Korea",
    "Корея, Республіка ": "South Korea",
    "Латвія": "Latvia",
    "Литва": "Lithuania",
    "Люксембург": "Luxembourg",
    "Малайзія": "Malaysia",
    "Марокко": "Morocco",
    "Мексика": "Mexico",
    "Молдова, Республіка": "Moldova",
    "Нідерланди": "Netherlands",
    "Німеччина": "Germany",
    "Норвегія": "Norway",
    "Польща": "Poland",
    "Португалія": "Portugal",
    "Республіка Північна Македонія": "North Macedonia",
    "Румунія": "Romania",
    "Сербія": "Serbia",
    "Сингапур": "Singapore",
    "Словаччина": "Slovakia",
    "Словенія": "Slovenia",
    "США": "USA",
    "Таїланд": "Thailand",
    "Тайвань, провінція Китаю": "Taiwan",
    "Туреччина": "Turkey",
    "Угорщина": "Hungary",
    "Узбекистан": "Uzbekistan",
    "Україна": "Ukraine",
    "Філіппіни": "Philippines",
    "Фінляндія": "Finland",
    "Франція": "France",
    "Хорватія": "Croatia",
    "Чехія": "Czech Republic",
    "Швейцарія": "Switzerland",
    "Швеція": "Sweden",
    "Шри-Ланка": "Sri Lanka",
    "Японія": "Japan",
    "Південна Африка": "South Africa",
    "Білорусь": "Belarus",
    "Об'єднані Арабські Емірати": "UAE",
    "Саудівська Аравія": "Saudi Arabia",
    "Маршаллові острови": "Marshall Islands",
    "Танзанія, Об'єднана Республіка": "Tanzania",
    "Конго, Демократична Республіка": "DR Congo",
    "Центральноафриканська Республіка": "CAR",
    "Республіка Північна Македонія": "North Macedonia",
    "Палау ": "Palau",
    "Чорногорія": "Montenegro",
    "Чилі": "Chile",
    "Перу": "Peru",
    "Куба": "Cuba",
    "Ірак": "Iraq",
    "Туніс": "Tunisia",
    "Уганда": "Uganda",
    "Малі": "Mali",
    "Гана": "Ghana",
    "Вірменія": "Armenia",
    "Грузія": "Georgia",
    "Нова Зеландія": "New Zealand",
    "Захiдна Сахара": "Western Sahara",
    "Західна Сахара": "Western Sahara",
}


def translate_country(name):
    name = str(name).strip()
    return COUNTRY_EN.get(name, name)


def parse_year(fname):
    m = re.search(r"(\d{4})", fname)
    return int(m.group(1)) if m else None


def parse_period(fname):
    m = re.match(r"^(\d+)\s*month", fname, re.IGNORECASE)
    months = int(m.group(1)) if m else 12
    return months


def load_file(path):
    df = pd.read_excel(path, dtype=str, header=None)
    df = df.iloc[4:].reset_index(drop=True)
    df[COL_COUNTRY] = df[COL_COUNTRY].ffill()
    return df


def to_num(series):
    return pd.to_numeric(
        series.astype(str).str.replace(",", "").str.replace(" ", "").str.strip(),
        errors="coerce"
    ).fillna(0)


# ── Load all files ─────────────────────────────────────────────────────────────
files = sorted(f for f in os.listdir(DATA_DIR) if f.endswith(".xlsx"))
records = []

for fname in files:
    year = parse_year(fname)
    months = parse_period(fname)
    if year is None:
        continue

    path = os.path.join(DATA_DIR, fname)
    print(f"Reading {fname} ...")

    df = load_file(path)
    mask_hs = df[COL_HS].astype(str).str.startswith(HS_PREFIX)
    filtered = df[mask_hs].copy()

    print(f"  -> {len(filtered)} HS 8507 rows")

    for _, row in filtered.iterrows():
        country_ua = str(row[COL_COUNTRY]).strip()
        records.append({
            "Year":              year,
            "Months":            months,
            "Country_UA":        country_ua,
            "Country":           translate_country(country_ua),
            "HS_Code":           str(row[COL_HS]).strip(),
            "Import_Value_TUSD": row[COL_IMP_VAL],
            "Import_NetWt_t":    row[COL_IMP_WT],
        })

# ── Build DataFrame ────────────────────────────────────────────────────────────
df_all = pd.DataFrame(records)
df_all["Import_Value_TUSD"] = to_num(df_all["Import_Value_TUSD"])
df_all["Import_NetWt_t"]    = to_num(df_all["Import_NetWt_t"])

# Remove zero rows (countries with no trade)
df_all = df_all[(df_all["Import_Value_TUSD"] > 0) | (df_all["Import_NetWt_t"] > 0)]

# Save full detail
detail_path = os.path.join(OUT_DIR, "ukraine_hs8507_all_countries.csv")
df_all.to_csv(detail_path, index=False, encoding="utf-8-sig")
print(f"\nSaved detail: {detail_path}")

# ── Pivot by Country × Year ────────────────────────────────────────────────────
piv_val = (
    df_all.groupby(["Country", "Year"])["Import_Value_TUSD"]
    .sum().reset_index()
    .pivot(index="Country", columns="Year", values="Import_Value_TUSD")
    .fillna(0)
)
piv_wt = (
    df_all.groupby(["Country", "Year"])["Import_NetWt_t"]
    .sum().reset_index()
    .pivot(index="Country", columns="Year", values="Import_NetWt_t")
    .fillna(0)
)

pivot_path = os.path.join(OUT_DIR, "ukraine_hs8507_by_country_year.csv")
piv_val.to_csv(pivot_path, encoding="utf-8-sig")
print(f"Saved pivot (value): {pivot_path}")

print("\nDone. Run chart_ukraine_hs8507.py to regenerate charts.")
