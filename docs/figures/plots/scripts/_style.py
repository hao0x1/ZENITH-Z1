"""Shared matplotlib styling for ZENITH Z1 engineering plots.

Matches a clean, black-and-white technical publication look:
white background, full thin box spines, light grey grid, DejaVu Sans,
black/grey/dashed primary styles with at most 2 muted accents where needed.
"""
import matplotlib as mpl
import matplotlib.pyplot as plt

# Palette: black/grey primary + two muted accents only when lines must separate
BLACK = "#111111"
DARK_GREY = "#444444"
MID_GREY = "#777777"
LIGHT_GREY = "#b8b8b8"
PALE_GREY = "#ececec"
BLUE_MUTED = "#2f5d8a"
RED_MUTED = "#9e3b33"


def apply_style():
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans"],
        "font.size": 8.5,
        "axes.titlesize": 9.5,
        "axes.titleweight": "normal",
        "axes.titlepad": 6.0,
        "axes.labelsize": 8.5,
        "axes.labelpad": 4.5,
        "axes.edgecolor": "#222222",
        "axes.linewidth": 0.75,
        "axes.facecolor": "white",
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": "#d8d8d8",
        "grid.linewidth": 0.5,
        "grid.linestyle": "-",
        "xtick.labelsize": 8.0,
        "ytick.labelsize": 8.0,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.size": 3.5,
        "ytick.major.size": 3.5,
        "xtick.major.width": 0.7,
        "ytick.major.width": 0.7,
        "xtick.color": "#222222",
        "ytick.color": "#222222",
        "legend.fontsize": 7.6,
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.edgecolor": "#cccccc",
        "legend.framealpha": 0.95,
        "legend.borderpad": 0.45,
        "legend.handlelength": 2.0,
        "figure.facecolor": "white",
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "savefig.facecolor": "white",
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.08,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def save_fig(fig, out_dir, stem):
    pdf_path = out_dir / f"{stem}.pdf"
    png_path = out_dir / f"{stem}.png"
    fig.savefig(pdf_path)
    fig.savefig(png_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
