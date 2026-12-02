"""Shared chart style for TalentIQ (palette validated with the dataviz CVD validator)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, TEAL, ORANGE = "#2E6DB4", "#1A9E8F", "#D9822B"   # categorical order, validated light mode
INK, MUTED, GRID = "#1B2A41", "#5B6B7F", "#E3E8EE"
BASE_RATE_COLOR = MUTED


def apply():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight",
        "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlecolor": INK,
        "axes.labelcolor": INK, "axes.edgecolor": GRID, "axes.grid": True, "grid.color": GRID,
        "grid.linewidth": 0.8, "axes.axisbelow": True, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    })


def rate_bars(ax, labels, rates, base_rate=None, color=BLUE, title="", xlabel="Attrition rate (%)", n=None):
    """Horizontal bars of attrition rate with direct value labels and an optional base-rate line."""
    y = range(len(labels))
    ax.barh(list(y), rates, color=color, height=0.6)
    ax.set_yticks(list(y), labels)
    ax.invert_yaxis()
    for i, r in enumerate(rates):
        txt = f"{r:.1f}%" + (f"  (n={n[i]})" if n is not None else "")
        ax.text(r + 0.6, i, txt, va="center", color=INK, fontsize=9)
    if base_rate is not None:
        ax.axvline(base_rate, color=BASE_RATE_COLOR, ls="--", lw=1.2)
        xlabel = f"{xlabel}   (dashed line = overall {base_rate:.1f}%)"
    ax.set_xlabel(xlabel)
    ax.set_title(title, loc="left")
    ax.set_xlim(0, max(rates) * 1.3)
    ax.grid(axis="y", visible=False)
