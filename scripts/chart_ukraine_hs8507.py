"""
Ukraine HS 8507 charts — reads from processed CSVs, no xlsx needed.
Outputs:
  data/processed/ukraine_hs8507_stacked_value.png
  data/processed/ukraine_hs8507_stacked_weight.png
  data/processed/ukraine_hs8507_line_value.png
  data/processed/ukraine_hs8507_line_weight.png
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.font_manager as fm

# ── Inter font ─────────────────────────────────────────────────────────────────
for _weight in ("Regular", "Bold"):
    _path = os.path.expanduser(f"~/Library/Fonts/Inter-{_weight}.ttf")
    if os.path.exists(_path):
        fm.fontManager.addfont(_path)
plt.rcParams["font.family"] = "Inter"

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

COUNTRY_COLORS = {
    "China":          "#D65740",
    "Vietnam":        "#093A8C",
    "Taiwan":         "#F0943A",
    "Czech Republic": "#314F78",
    "Italy":          "#2E7D5E",
    "Poland":         "#859BD5",
    "USA":            "#F2C94C",
    "Bulgaria":       "#5B5EA6",
    "Germany":        "#4A9B8E",
    "Slovenia":       "#E8892A",
    "Kazakhstan":     "#99C0D3",
    "Turkey":         "#2B3A52",
    "South Korea":    "#B56576",
    "Malaysia":       "#7A9E7E",
    "Others":         "#9CA3AF",
}

TOP_N = 10

# ── Load processed data ────────────────────────────────────────────────────────
df_all = pd.read_csv(os.path.join(OUT_DIR, "ukraine_hs8507_all_countries.csv"))

partial_years = df_all[df_all["Months"] < 12]["Year"].unique().tolist()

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


# ── Stacked bar ────────────────────────────────────────────────────────────────
def make_stacked_bar(piv, unit_label, filename, ylabel, title, start_year=2022,
                     annotate_china_pct=False, annotate_total_years=None):
    years = sorted(y for y in piv.columns if y >= start_year)
    last_full_year = max(y for y in years if y not in partial_years)
    featured = (
        piv[last_full_year]
        .sort_values(ascending=False)
        .head(TOP_N)
        .index.tolist()
    )

    other_countries = piv.index.difference(featured)
    data = piv.loc[featured].copy()
    if len(other_countries) > 0:
        data.loc["Others"] = piv.loc[other_countries].sum()

    order = featured + (["Others"] if len(other_countries) > 0 else [])
    data = data.loc[order]
    data = data[years]

    fallback = plt.get_cmap("tab20")
    colors = [
        COUNTRY_COLORS.get(c, fallback(i / max(len(data), 1)))
        for i, c in enumerate(data.index)
    ]

    xlabels = [f"{y}*" if y in partial_years else str(y) for y in years]

    xpos = list(range(len(years)))
    y2025_x = xpos[years.index(2025)] if 2025 in years else None
    y2025_i = years.index(2025) if 2025 in years else None

    fig, ax = plt.subplots(figsize=(13, 6))
    fig.patch.set_alpha(0)
    ax.set_facecolor("none")

    bottom = [0.0] * len(years)
    segment_info = []
    china_bottoms = None
    china_vals_arr = None

    for i, country in enumerate(data.index):
        vals = data.loc[country, years].values.astype(float)
        ax.bar(xpos, vals, bottom=bottom, color=colors[i], width=0.6)
        if country == "China":
            china_bottoms = list(bottom)
            china_vals_arr = vals.tolist()
        if y2025_i is not None:
            segment_info.append((country, colors[i], bottom[y2025_i], vals[y2025_i]))
        bottom = [bottom[j] + vals[j] for j in range(len(years))]

    totals = list(bottom)

    ax.set_xticks(xpos)
    ax.set_xticklabels(xlabels, fontsize=10)
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Year  (* = partial year)", fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)

    bar_hw = 0.3

    # Right-side 2025 country labels + % centered inside each 2025 segment
    if y2025_x is not None and segment_info:
        total_2025 = sum(info[3] for info in segment_info)
        for country, color, bot, val in segment_info[:5]:
            if val <= 0:
                continue
            mid_y = bot + val / 2
            ax.text(y2025_x + bar_hw + 0.1, mid_y, country,
                    ha="left", va="center", fontsize=8.5,
                    color=color, fontweight="bold", clip_on=False)
            if total_2025 > 0:
                pct = val / total_2025 * 100
                ax.text(y2025_x, mid_y, f"{pct:.0f}%",
                        ha="center", va="center", fontsize=8,
                        color="white", fontweight="bold")

    # China market share centered inside China's segment
    if annotate_china_pct and china_bottoms is not None:
        for j, xp in enumerate(xpos):
            if totals[j] > 0 and china_vals_arr[j] > 0:
                pct = china_vals_arr[j] / totals[j] * 100
                mid_y = china_bottoms[j] + china_vals_arr[j] / 2
                ax.text(xp, mid_y, f"{pct:.0f}%",
                        ha="center", va="center", fontsize=8,
                        color="white", fontweight="bold")

    # Total label above specified years
    if annotate_total_years:
        for yr in annotate_total_years:
            if yr in years:
                j = years.index(yr)
                ax.text(xpos[j], totals[j] * 1.01, f"{totals[j]:,.0f}",
                        ha="center", va="bottom", fontsize=9,
                        fontweight="bold", color="#333333", clip_on=False)

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, filename)
    plt.savefig(out_path, dpi=150, bbox_inches="tight", transparent=True)
    plt.close()
    print(f"Saved: {out_path}")


# ── Line chart ─────────────────────────────────────────────────────────────────
def make_line_chart(piv, filename, ylabel, title, log_scale=False, start_year=None):
    years = [y for y in sorted(piv.columns) if y not in partial_years]
    if start_year is not None:
        years = [y for y in years if y >= start_year]
    last_full_year = max(years)
    featured = (
        piv[last_full_year]
        .sort_values(ascending=False)
        .head(TOP_N)
        .index.tolist()
    )

    xlabels = [str(y) for y in years]
    fallback = plt.get_cmap("tab10")
    fig, ax = plt.subplots(figsize=(12, 6))

    for i, country in enumerate(featured):
        vals = piv.loc[country, years].values.astype(float)
        if log_scale:
            vals = vals.clip(min=1)
        color = COUNTRY_COLORS.get(country, fallback(i / max(len(featured), 1)))
        ax.plot(xlabels, vals, label=country, color=color,
                linewidth=2.5 if country == "Taiwan" else 1.5,
                marker="o", markersize=5,
                zorder=3 if country == "Taiwan" else 2)

    if log_scale:
        ax.set_yscale("log")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Year", fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.legend(loc="upper left", fontsize=8, framealpha=0.9, ncol=2)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, filename)
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {out_path}")


# ── Run ────────────────────────────────────────────────────────────────────────
make_stacked_bar(
    piv_val, "TUSD", "ukraine_hs8507_stacked_value.png",
    "Import Value (thousand USD)",
    "Ukraine Imports of HS 8507 (Electric Accumulators) by Source Country\n"
    "Import Value (thousand USD)",
    start_year=2019,
)

make_stacked_bar(
    piv_wt, "tonnes", "ukraine_hs8507_stacked_weight.png",
    "Net Weight (metric tons)",
    "Ukraine Imports of HS 8507 (Electric Accumulators) by Source Country\n"
    "Net Weight (metric tons)",
    annotate_china_pct=True,
    annotate_total_years=[2022, 2025],
)

make_line_chart(
    piv_val, "ukraine_hs8507_line_value.png",
    "Import Value (thousand USD, log scale)",
    "Ukraine Imports of HS 8507 (Electric Accumulators) by Source Country\n"
    "Import Value (thousand USD)",
    log_scale=True,
    start_year=2019,
)

make_line_chart(
    piv_wt, "ukraine_hs8507_line_weight.png",
    "Net Weight (metric tons)",
    "Ukraine Imports of HS 8507 (Electric Accumulators) by Source Country\n"
    "Net Weight (metric tons)",
)

print("\nDone.")
