"""
Taiwan → Ukraine exports of HS 8507, 2022–present
Two grouped bars per year: Import Value (TUSD) and Net Weight (t)
Dual y-axes, transparent background, Inter font.
Outputs:
  data/processed/taiwan_ukraine_8507_growth.png
  data/processed/taiwan_ukraine_8507_growth.csv
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.font_manager as fm

# ── Register Inter font ────────────────────────────────────────────────────────
for _weight in ("Regular", "Bold"):
    _path = os.path.expanduser(f"~/Library/Fonts/Inter-{_weight}.ttf")
    if os.path.exists(_path):
        fm.fontManager.addfont(_path)

plt.rcParams["font.family"] = "Inter"

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

# ── Data ──────────────────────────────────────────────────────────────────────
df = pd.read_csv(os.path.join(OUT_DIR, "ukraine_hs8507_all_countries.csv"))
tw = (
    df[df["Country"] == "Taiwan"]
    .groupby("Year")[["Import_Value_TUSD", "Import_NetWt_t", "Months"]]
    .agg({"Import_Value_TUSD": "sum", "Import_NetWt_t": "sum", "Months": "first"})
    .reset_index()
    .query("Year >= 2022")
    .sort_values("Year")
)

# ── Export CSV ─────────────────────────────────────────────────────────────────
csv_out = tw[["Year", "Months", "Import_Value_TUSD", "Import_NetWt_t"]].copy()
csv_out.columns = ["Year", "Months", "Import_Value_ThousandUSD", "Import_NetWeight_t"]
csv_path = os.path.join(OUT_DIR, "taiwan_ukraine_8507_growth.csv")
csv_out.to_csv(csv_path, index=False, encoding="utf-8-sig")
print(f"Saved CSV: {csv_path}")

years       = tw["Year"].tolist()
values      = tw["Import_Value_TUSD"].tolist()
weights     = tw["Import_NetWt_t"].tolist()
partial_yrs = tw.loc[tw["Months"] < 12, "Year"].tolist()

xlabels = [f"{y}*" if y in partial_yrs else str(y) for y in years]

# ── Layout ────────────────────────────────────────────────────────────────────
COLOR_VAL = "#D65740"
COLOR_WT  = "#093A8C"

x     = np.arange(len(years))
width = 0.35

fig, ax1 = plt.subplots(figsize=(9, 5))
fig.patch.set_alpha(0)
ax1.set_facecolor("none")

bars1 = ax1.bar(x - width / 2, values, width, color=COLOR_VAL,
                label="Import Value (thousand USD)", zorder=3)

ax2 = ax1.twinx()
ax2.set_facecolor("none")
bars2 = ax2.bar(x + width / 2, weights, width, color=COLOR_WT,
                label="Net Weight (metric tons)", zorder=3)

# ── Axes formatting ────────────────────────────────────────────────────────────
ax1.set_xticks(x)
ax1.set_xticklabels(xlabels, fontsize=11)
ax1.set_xlabel("Year  (* = partial year)", fontsize=10, color="#333333")

ax1.set_ylabel("Import Value (thousand USD)", fontsize=10, color=COLOR_VAL)
ax1.tick_params(axis="y", colors=COLOR_VAL)
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))

ax2.set_ylabel("Net Weight (metric tons)", fontsize=10, color=COLOR_WT)
ax2.tick_params(axis="y", colors=COLOR_WT)
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))

for spine in ax1.spines.values():
    spine.set_visible(False)
for spine in ax2.spines.values():
    spine.set_visible(False)

ax1.tick_params(axis="x", colors="#333333")
ax1.grid(axis="y", linestyle="--", alpha=0.3, zorder=0)

for bar in bars1:
    h = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width() / 2, h * 1.02,
             f"{h:,.0f}", ha="center", va="bottom",
             fontsize=8, color=COLOR_VAL, fontweight="bold")

for bar in bars2:
    h = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width() / 2, h * 1.02,
             f"{h:,.0f}", ha="center", va="bottom",
             fontsize=8, color=COLOR_WT, fontweight="bold")

ax1.set_title(
    "Taiwan Exports to Ukraine — HS 8507 (Electric Accumulators)\n"
    "Import Value & Net Weight, 2022–Present",
    fontsize=12, fontweight="bold", color="#222222", pad=14
)


plt.tight_layout()
out_path = os.path.join(OUT_DIR, "taiwan_ukraine_8507_growth.png")
plt.savefig(out_path, dpi=150, bbox_inches="tight", transparent=True)
plt.close()
print(f"Saved PNG: {out_path}")
