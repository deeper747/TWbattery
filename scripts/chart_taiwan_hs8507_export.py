"""
Taiwan HS 8507 export chart by destination (EU grouped).
Output: data/processed/taiwan_hs8507_export_stacked.png
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.font_manager as fm

for _weight in ("Regular", "Bold"):
    _path = os.path.expanduser(f"~/Library/Fonts/Inter-{_weight}.ttf")
    if os.path.exists(_path):
        fm.fontManager.addfont(_path)
plt.rcParams["font.family"] = "Inter"

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

EU_COUNTRIES = {
    "奧地利", "比利時", "保加利亞", "克羅埃西亞", "賽普勒斯",
    "捷克", "丹麥", "愛沙尼亞", "芬蘭", "法國",
    "德國", "希臘", "匈牙利", "愛爾蘭", "義大利",
    "拉脫維亞", "立陶宛", "盧森堡", "馬爾他", "荷蘭",
    "波蘭", "葡萄牙", "羅馬尼亞", "斯洛伐克", "斯洛維尼亞",
    "西班牙", "瑞典",
}

REGION_EN = {
    "EU":    "EU",
    "美國":   "USA",
    "中國大陸": "China",
    "香港":   "Hong Kong",
    "日本":   "Japan",
    "馬來西亞": "Malaysia",
    "越南":   "Vietnam",
    "菲律賓":  "Philippines",
    "加拿大":  "Canada",
    "泰國":   "Thailand",
    "南韓":   "South Korea",
    "英國":   "UK",
    "柬埔寨":  "Cambodia",
    "Others": "Others",
}

COLORS = {
    "EU":           "#003F87",
    "USA":          "#C0392B",
    "China":        "#D65740",
    "Hong Kong":    "#7D3C98",
    "Japan":        "#E67E22",
    "Malaysia":     "#27AE60",
    "Vietnam":      "#2980B9",
    "Philippines":  "#16A085",
    "Canada":       "#F39C12",
    "Thailand":     "#A93226",
    "South Korea":  "#B56576",
    "UK":           "#2C3E50",
    "Cambodia":     "#76D7C4",
    "Others":       "#9CA3AF",
}

TOP_N = 9

# ── Load & transform ───────────────────────────────────────────────────────────
df = pd.read_csv(os.path.join(OUT_DIR, "battery_trade.csv"))
exp = df[(df["direction"] == "E") & (df["hs6"].astype(str).str.startswith("8507"))].copy()

exp["region"] = exp["country"].apply(lambda c: "EU" if c in EU_COUNTRIES else c)

months_per_year = exp.groupby("year")["month"].nunique()
partial_years = months_per_year[months_per_year < 12].index.tolist()

agg = exp.groupby(["region", "year"])["value_kusd"].sum().reset_index()
piv = agg.pivot(index="region", columns="year", values="value_kusd").fillna(0)

start_year = 2020
years = sorted(y for y in piv.columns if y >= start_year)
last_full_year = max(y for y in years if y not in partial_years)

top_regions = (
    piv[last_full_year]
    .sort_values(ascending=False)
    .head(TOP_N)
    .index.tolist()
)
other_regions = piv.index.difference(top_regions)
data = piv.loc[top_regions].copy()
if len(other_regions) > 0:
    data.loc["Others"] = piv.loc[other_regions].sum()

order = top_regions + (["Others"] if len(other_regions) > 0 else [])
data = data.loc[order, years]

en_labels = [REGION_EN.get(r, r) for r in data.index]
colors = [COLORS.get(REGION_EN.get(r, r), COLORS["Others"]) for r in data.index]

# ── Plot ───────────────────────────────────────────────────────────────────────
xlabels = [f"{y}*" if y in partial_years else str(y) for y in years]
xpos = list(range(len(years)))
last_full_x = xpos[years.index(last_full_year)]
bar_hw = 0.3

fig, ax = plt.subplots(figsize=(14, 6))
fig.patch.set_alpha(0)
ax.set_facecolor("none")

bottom = [0.0] * len(years)
segment_info = []

for i, (region, en) in enumerate(zip(data.index, en_labels)):
    vals = data.loc[region, years].values.astype(float)
    ax.bar(xpos, vals, bottom=bottom, color=colors[i], width=0.6)
    segment_info.append((en, colors[i], list(bottom), vals.tolist()))
    bottom = [bottom[j] + vals[j] for j in range(len(years))]

totals = list(bottom)

# Market share % centered inside each segment (all years, threshold ≥ 5%)
for en, color, bots, vals in segment_info:
    for j, xp in enumerate(xpos):
        if totals[j] > 0 and vals[j] > 0:
            pct = vals[j] / totals[j] * 100
            if pct >= 5:
                mid_y = bots[j] + vals[j] / 2
                ax.text(xp, mid_y, f"{pct:.0f}%",
                        ha="center", va="center", fontsize=7.5,
                        color="white", fontweight="bold")

# Country/region names on right of last full year bar
for en, color, bots, vals in segment_info:
    val = vals[years.index(last_full_year)]
    bot = bots[years.index(last_full_year)]
    if val <= 0:
        continue
    mid_y = bot + val / 2
    ax.text(last_full_x + bar_hw + 0.1, mid_y, en,
            ha="left", va="center", fontsize=8.5,
            color=color, fontweight="bold", clip_on=False)

ax.set_xticks(xpos)
ax.set_xticklabels(xlabels, fontsize=10)
ax.set_xlim(xpos[0] - 0.5, xpos[-1] + 1.8)
ax.set_title(
    "Taiwan Exports of HS 8507 (Electric Accumulators) by Destination\n"
    "Export Value (thousand USD)",
    fontsize=13, fontweight="bold", pad=12,
)
ax.set_xlabel("Year  (* = partial year)", fontsize=10)
ax.set_ylabel("Export Value (thousand USD)", fontsize=10)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
ax.grid(axis="y", linestyle="--", alpha=0.4)
ax.spines[["top", "right"]].set_visible(False)

plt.tight_layout()
out_path = os.path.join(OUT_DIR, "taiwan_hs8507_export_stacked.png")
plt.savefig(out_path, dpi=150, bbox_inches="tight", transparent=True)
plt.close()
print(f"Saved: {out_path}")
