"""
Chart: Taiwan's HS 8507 exports to Ukraine, 2019-2025 (annual)
Source: Ukraine State Customs Service, via DSET data pipeline
"""
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np

# DSET style: clean white background, China=red, non-China=blue. We'll use teal as secondary.
TW_BLUE = "#2E75B6"
ACCENT = "#C0392B"
GRID = "#E5E7EB"

years = [2019, 2020, 2021, 2022, 2023, 2024, 2025]
value_tusd = [453, 333, 422, 1290, 2320, 19609, 54603]   # thousand USD
weight_t   = [149,  77,  113,  141,  242,  553,  1077]   # tonnes
tw_rank    = [24,   25,  25,   16,   14,   5,    3]      # Taiwan's rank among Ukraine's HS 8507 importers

fig, ax1 = plt.subplots(figsize=(9.0, 4.5))

# Bars: tonnage
bar_x = np.arange(len(years))
bars = ax1.bar(bar_x, weight_t, width=0.55,
               color=TW_BLUE, alpha=0.85, edgecolor="white", linewidth=0.5,
               label="Tonnes (left axis)")
ax1.set_ylabel("Net weight (tonnes)", fontsize=11, color="#374151")
ax1.set_xlabel("Year", fontsize=11, color="#374151")
ax1.set_xticks(bar_x)
ax1.set_xticklabels(years)
ax1.tick_params(axis="y", colors="#374151")
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.set_axisbelow(True)
ax1.yaxis.grid(True, linestyle="-", color=GRID, linewidth=0.8)
ax1.set_ylim(0, max(weight_t) * 1.20)

# Line: value
ax2 = ax1.twinx()
ax2.plot(bar_x, value_tusd, color=ACCENT, linewidth=2.4, marker="o", markersize=7,
         label="Import value (right axis)")
ax2.set_ylabel("Import value (thousand USD)", fontsize=11, color=ACCENT)
ax2.tick_params(axis="y", colors=ACCENT)
ax2.spines["top"].set_visible(False)
ax2.set_ylim(0, max(value_tusd) * 1.18)
ax2.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${int(x/1000)}M" if x >= 1000 else f"${int(x)}K"))

# Annotate Taiwan rank above bars
for i, (xv, w, r) in enumerate(zip(bar_x, weight_t, tw_rank)):
    ax1.text(xv, w + max(weight_t) * 0.025,
             f"#{r}", ha="center", va="bottom", fontsize=9,
             color="#374151", fontweight="bold")

# Legend
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False, fontsize=10)

# Title and subtitle
fig.suptitle("Taiwan's lithium battery exports to Ukraine, 2019-2025",
             x=0.085, y=0.985, ha="left", fontsize=13, fontweight="bold", color="#111827")
ax1.text(-0.5, max(weight_t) * 1.30,
         "Bars: net weight in tonnes. Line: declared value in thousand USD. Labels show Taiwan's annual\n"
         "rank among Ukraine's importers of HS 8507 (lithium-ion accumulators).",
         fontsize=9.5, color="#4B5563", ha="left", va="top")

plt.subplots_adjust(top=0.83, bottom=0.13, left=0.085, right=0.92)

# Caption / source
fig.text(0.085, 0.015,
         "Source: Ukraine State Customs Service (HS 8507), 2019-2025 annual data, accessed via DSET data pipeline.",
         fontsize=8, color="#6B7280", ha="left")

plt.savefig("taiwan_ukraine_8507.png", dpi=200, bbox_inches="tight", facecolor="white")
print("saved taiwan_ukraine_8507.png")
