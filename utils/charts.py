"""
Charts Module — healthcare blue palette, white backgrounds.
All figures use light theme so they blend with the app's white cards.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import io

# ── Palette (matches healthcare blue theme) ───────────────────────────────────
BG      = "#FFFFFF"   # white card background
PLOT_BG = "#EAF4FB"   # light blue plot area
BLUE    = "#1A6FA8"   # main healthcare blue
LBLUE   = "#00D4FF"   # accent neon blue
GREEN   = "#1E9E6B"
ORANGE  = "#E07B2A"
RED     = "#D03030"
TEXT    = "#0D2D45"
MUTED   = "#5A8AAD"
GOLD    = "#1A6FA8"   # reused as accent line


def _style_axes(ax, fig=None):
    if fig:
        fig.patch.set_facecolor(BG)
    ax.set_facecolor(PLOT_BG)
    ax.tick_params(colors=TEXT, labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor("#A8CEEA")
        spine.set_linewidth(0.8)
    ax.title.set_color(BLUE)
    ax.xaxis.label.set_color(TEXT)
    ax.yaxis.label.set_color(TEXT)
    ax.grid(alpha=0.3, color=MUTED, linewidth=0.6)


def bmi_history_chart(records: list) -> bytes:
    if not records:
        return _empty("No history yet")

    records = list(reversed(records))
    dates = [r["date"][:10] for r in records]
    bmis  = [r["bmi"] for r in records]

    fig, ax = plt.subplots(figsize=(7, 3.5), dpi=100)
    _style_axes(ax, fig)

    # Zone bands
    ax.axhspan(0,    18.5, alpha=0.10, color=LBLUE,  zorder=0)
    ax.axhspan(18.5, 25.0, alpha=0.10, color=GREEN,  zorder=0)
    ax.axhspan(25.0, 30.0, alpha=0.10, color=ORANGE, zorder=0)
    ax.axhspan(30.0, 50.0, alpha=0.10, color=RED,    zorder=0)

    x = np.arange(len(dates))
    ax.plot(x, bmis, color=BLUE, linewidth=2.5, marker="o",
            markersize=6, markerfacecolor=LBLUE, zorder=5)
    ax.fill_between(x, bmis, alpha=0.12, color=BLUE)

    ax.set_xticks(x)
    ax.set_xticklabels(dates, rotation=28, ha="right", fontsize=7)
    ax.set_ylabel("BMI", fontsize=9, color=TEXT)
    ax.set_title("BMI Over Time", fontsize=11, pad=10)

    patches = [
        mpatches.Patch(color=LBLUE,  alpha=0.5, label="Underweight"),
        mpatches.Patch(color=GREEN,  alpha=0.5, label="Normal"),
        mpatches.Patch(color=ORANGE, alpha=0.5, label="Overweight"),
        mpatches.Patch(color=RED,    alpha=0.5, label="Obese"),
    ]
    ax.legend(handles=patches, fontsize=7, loc="upper right",
              facecolor=BG, edgecolor="#A8CEEA",
              labelcolor=TEXT)

    plt.tight_layout()
    return _to_bytes(fig)


def weight_history_chart(records: list) -> bytes:
    if not records:
        return _empty("No weight data yet")

    records  = list(reversed(records))
    dates    = [r["date"][:10] for r in records]
    weights  = [r["weight_kg"] for r in records]

    fig, ax = plt.subplots(figsize=(7, 3.5), dpi=100)
    _style_axes(ax, fig)

    x = np.arange(len(dates))
    cmap = plt.cm.Blues
    colours = [cmap(0.4 + 0.5 * i / max(len(x)-1, 1)) for i in range(len(x))]
    ax.bar(x, weights, color=colours, alpha=0.85, width=0.6, zorder=3)
    ax.plot(x, weights, color=BLUE, linewidth=1.5, linestyle="--",
            marker="D", markersize=4, zorder=5)

    ax.set_xticks(x)
    ax.set_xticklabels(dates, rotation=28, ha="right", fontsize=7)
    ax.set_ylabel("Weight (kg)", fontsize=9, color=TEXT)
    ax.set_title("Weight History", fontsize=11, pad=10)

    plt.tight_layout()
    return _to_bytes(fig)


def bmi_gauge_chart(bmi: float, category_color: str) -> bytes:
    """Semicircular gauge — light background."""
    fig, ax = plt.subplots(figsize=(4, 2.4), dpi=100,
                            subplot_kw={"projection":"polar"})
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    bmi_max = 40.0
    zone_edges  = [0, 18.5, 25, 30, 40]
    zone_colors = [LBLUE, GREEN, ORANGE, RED]

    for i in range(4):
        t1 = np.pi * (1 - zone_edges[i]   / bmi_max)
        t2 = np.pi * (1 - zone_edges[i+1] / bmi_max)
        th = np.linspace(t1, t2, 60)
        ax.fill_between(th, 0.60, 1.0, color=zone_colors[i], alpha=0.55)

    needle = np.pi * (1 - min(bmi, bmi_max) / bmi_max)
    ax.annotate("", xy=(needle, 0.95), xytext=(needle, 0.0),
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=2.5))

    ax.text(np.pi/2, 0.0, f"{bmi:.1f}", ha="center", va="center",
            fontsize=20, color=BLUE, fontweight="bold")

    ax.set_ylim(0, 1.1)
    ax.set_theta_zero_location("E")
    ax.set_theta_direction(-1)
    ax.axis("off")
    ax.set_title("BMI Gauge", color=BLUE, fontsize=10, pad=4)

    plt.tight_layout()
    return _to_bytes(fig)


def category_donut_chart(bmi: float) -> bytes:
    fig, ax = plt.subplots(figsize=(3.5, 3.5), dpi=100)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    zones  = [18.5, 6.5, 5.0, 10.0]
    colors = [LBLUE, GREEN, ORANGE, RED]
    labels = ["Underweight\n<18.5","Normal\n18.5–25",
               "Overweight\n25–30","Obese\n>30"]

    if bmi < 18.5:   bmi_idx = 0
    elif bmi < 25.0: bmi_idx = 1
    elif bmi < 30.0: bmi_idx = 2
    else:            bmi_idx = 3

    explode = [0.08 if i == bmi_idx else 0 for i in range(4)]
    wedges, _ = ax.pie(
        zones, colors=colors, explode=explode,
        wedgeprops={"width":0.5,"edgecolor":BG,"linewidth":2},
        startangle=90)

    ax.text(0, 0, f"BMI\n{bmi:.1f}", ha="center", va="center",
            fontsize=12, color=BLUE, fontweight="bold")
    ax.legend(wedges, labels, fontsize=7, loc="lower center",
              bbox_to_anchor=(0.5,-0.22), ncol=2,
              facecolor=BG, edgecolor="#A8CEEA", labelcolor=TEXT)
    ax.set_title("BMI Category", fontsize=10, pad=6, color=BLUE)

    plt.tight_layout()
    return _to_bytes(fig)


def _to_bytes(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight",
                facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def _empty(msg: str) -> bytes:
    fig, ax = plt.subplots(figsize=(6,3), dpi=80)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(PLOT_BG)
    ax.text(0.5, 0.5, msg, ha="center", va="center",
            fontsize=13, color=MUTED, transform=ax.transAxes)
    ax.axis("off")
    return _to_bytes(fig)
