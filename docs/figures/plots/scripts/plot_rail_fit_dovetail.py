"""Plot 5: Dovetail rail cross-section and fit tolerance (0.35 mm -> 0.15 mm).

Slices the actual binary STL meshes at Y = 0 (mid-span, clear of screw holes):
  - print-files/drone-side/Z1-201_Drone_Rail.stl
  - cad/assembly-stl/Z1-101_Deck.stl (Z1-101 Deck in vehicle frame)
  - print-files/drone-side/Z1-401_Rail_Fit_Gauge_{0.10,0.15,0.20}mm.stl

Compares the final 0.15 mm/side flank clearance and the three Z1-401 test gauges
against the original 0.35 mm/side first print (tools/v16_build_simple_slide_on.py).
"""
from pathlib import Path
import struct
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Polygon, Rectangle, Patch

from _style import (
    apply_style, save_fig,
    BLACK, DARK_GREY, MID_GREY, BLUE_MUTED, RED_MUTED,
)

ROOT = Path(__file__).resolve().parents[4]  # repository root
DATA = Path(__file__).resolve().parents[1] / "data"
PRINT_DIR = ROOT / "print-files"
STL_DIR = ROOT / "cad/assembly-stl"
OUT_DIR = Path(__file__).resolve().parent.parent

DECK_Z0 = 68.7       # Z1-101 Deck underside in vehicle coordinates (mm)
DECK_T = 7.0         # Dovetail floor height above deck underside (mm)
RAIL_H = 6.0         # Dovetail height (mm)
TB, TT = 21.0, 18.0  # Tongue bottom/top nominal half-widths (mm)


def read_stl(path: Path):
    with open(path, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        tris = []
        for _ in range(n):
            d = struct.unpack("<12fH", f.read(50))
            tris.append((d[3:6], d[6:9], d[9:12]))
    return tris


def slice_y_segments(tris, y0: float):
    segs = []
    eps = 1e-8
    for v0, v1, v2 in tris:
        d0, d1, d2 = v0[1] - y0, v1[1] - y0, v2[1] - y0
        if abs(d0) < eps: d0 = eps
        if abs(d1) < eps: d1 = eps
        if abs(d2) < eps: d2 = eps
        pos = [(v, d) for v, d in ((v0, d0), (v1, d1), (v2, d2)) if d > 0]
        neg = [(v, d) for v, d in ((v0, d0), (v1, d1), (v2, d2)) if d < 0]
        if not pos or not neg:
            continue
        pts = []
        for va, da in pos:
            for vb, db in neg:
                t = da / (da - db)
                pts.append((va[0] + t * (vb[0] - va[0]),
                            va[2] + t * (vb[2] - va[2])))
        if len(pts) == 2:
            segs.append((pts[0], pts[1]))
    return segs


def stitch_loops(segs, tol=1e-3):
    unused = list(segs)
    loops = []
    while unused:
        a, b = unused.pop(0)
        loop = [a, b]
        changed = True
        while changed:
            changed = False
            for i, (p, q) in enumerate(unused):
                if math.hypot(p[0] - loop[-1][0], p[1] - loop[-1][1]) < tol:
                    loop.append(q)
                    unused.pop(i)
                    changed = True
                    break
                if math.hypot(q[0] - loop[-1][0], q[1] - loop[-1][1]) < tol:
                    loop.append(p)
                    unused.pop(i)
                    changed = True
                    break
        if len(loop) >= 3:
            loops.append(np.array(loop))
    return loops


def extract_right_flank_from_gauge(path: Path):
    """Slice a Z1-401 gauge STL at mid-Y, align its dovetail seat to z=DECK_T,
    and return only the sloped inner right channel wall segments."""
    tris = read_stl(path)
    ys = [v[1] for tri in tris for v in tri]
    ymid = 0.5 * (min(ys) + max(ys))
    segs = slice_y_segments(tris, ymid)
    xs = [p[0] for s in segs for p in s]
    cx = 0.5 * (min(xs) + max(xs))
    dz = DECK_T - 6.0
    shifted = [((p[0] - cx, p[1] + dz), (q[0] - cx, q[1] + dz)) for p, q in segs]
    flank = [
        (p, q) for p, q in shifted
        if 17.8 <= p[0] <= 22.0 and 17.8 <= q[0] <= 22.0
        and 6.95 <= p[1] <= 13.05 and 6.95 <= q[1] <= 13.05
        and abs(p[1] - q[1]) > 0.05  # exclude horizontal top/bottom edges
    ]
    return flank


def main():
    apply_style()

    rail_tris = read_stl(PRINT_DIR / "drone-side/Z1-201_Drone_Rail.stl")
    deck_tris = read_stl(STL_DIR / "Z1-101_Deck.stl")

    rail_segs = [((p[0], p[1] - DECK_Z0), (q[0], q[1] - DECK_Z0))
                 for p, q in slice_y_segments(rail_tris, 0.0)]
    deck_segs = [((p[0], p[1] - DECK_Z0), (q[0], q[1] - DECK_Z0))
                 for p, q in slice_y_segments(deck_tris, 0.0)]

    rail_loops = stitch_loops(rail_segs)
    deck_loops = stitch_loops(deck_segs)

    gauge_flanks = {
        g: extract_right_flank_from_gauge(
            PRINT_DIR / f"drone-side/Z1-401_Rail_Fit_Gauge_{g:.2f}mm.stl"
        )
        for g in (0.10, 0.15, 0.20)
    }

    def x_at_z(segs, zt):
        out = []
        for (x0, z0), (x1, z1) in segs:
            if (z0 <= zt <= z1) or (z1 <= zt <= z0):
                if abs(z1 - z0) > 1e-9:
                    t = (zt - z0) / (z1 - z0)
                    out.append(x0 + t * (x1 - x0))
        return out

    xr_mid = max(x_at_z(rail_segs, 10.0))
    xd_mid = min(x for x in x_at_z(deck_segs, 10.0) if x > 0)
    theta_deg = math.degrees(math.atan((TB - TT) / RAIL_H))
    cos_t = math.cos(math.radians(theta_deg))
    print(f"STL Y=0 mid-height (z=10.0 mm): rail X={xr_mid:.3f} mm, deck X={xd_mid:.3f} mm, gap={xd_mid-xr_mid:.3f} mm")
    for g in (0.10, 0.15, 0.20):
        xg = min(x_at_z(gauge_flanks[g], 10.0))
        print(f"  Z1-401 {g:.2f} mm gauge: wall X={xg:.3f} mm, gap={xg-xr_mid:.3f} mm, normal={cos_t*(xg-xr_mid):.3f} mm")

    fig = plt.figure(figsize=(7.6, 5.15))
    gs = GridSpec(2, 2, height_ratios=[0.95, 1.40], hspace=0.38, wspace=0.35)
    ax_top = fig.add_subplot(gs[0, :])
    ax_zoom = fig.add_subplot(gs[1, 0])
    ax_bar = fig.add_subplot(gs[1, 1])

    # --- Top panel: full true-scale Y = 0 cross-section ---
    for lp in deck_loops:
        ax_top.add_patch(Polygon(lp, closed=True, facecolor="#e4e4e4", edgecolor=BLACK, lw=0.95, zorder=2))
    for lp in rail_loops:
        ax_top.add_patch(Polygon(lp, closed=True, facecolor="#b8b8b8", edgecolor=BLACK, lw=0.95,
                                 hatch="////", zorder=3))

    top_handles = [
        Patch(facecolor="#b8b8b8", edgecolor=BLACK, lw=0.8, hatch="////", label="Z1-201 Drone Rail"),
        Patch(facecolor="#e4e4e4", edgecolor=BLACK, lw=0.8, label="Z1-101 Deck (0.15 mm/side)"),
    ]
    ax_top.legend(handles=top_handles, loc="upper left", ncol=2, fontsize=7.2, framealpha=0.96)

    ax_top.annotate("", xy=(-27.5, -2.0), xytext=(27.5, -2.0),
                    arrowprops=dict(arrowstyle="<->", color=DARK_GREY, lw=0.75, shrinkA=0, shrinkB=0))
    ax_top.text(0.0, -2.4, "55.0 mm", ha="center", va="top", fontsize=7.1, color=DARK_GREY)

    ax_top.annotate("", xy=(-29.2, 7.0), xytext=(-29.2, 13.0),
                    arrowprops=dict(arrowstyle="<->", color=DARK_GREY, lw=0.75, shrinkA=0, shrinkB=0))
    ax_top.text(-30.0, 10.0, "6.0", ha="right", va="center", fontsize=7.0, color=DARK_GREY)

    zx0, zx1, zz0, zz1 = 17.5, 22.0, 6.4, 13.4
    ax_top.add_patch(Rectangle((zx0, zz0), zx1 - zx0, zz1 - zz0,
                               fill=False, edgecolor=RED_MUTED, lw=0.95, ls="--", zorder=6))
    ax_top.text(28.5, 10.0, "Flank\nzoom", ha="left", va="center",
                fontsize=6.9, color=RED_MUTED)
    ax_top.plot([22.0, 28.2], [10.0, 10.0], color=RED_MUTED, lw=0.75, ls="--", zorder=6)

    ax_top.set_aspect("equal", adjustable="box")
    ax_top.set_xlim(-35.5, 36.5)
    ax_top.set_ylim(-4.8, 19.6)
    ax_top.set_xlabel("Lateral coordinate, X (mm)")
    ax_top.set_ylabel(r"$Z - Z_{\mathrm{deck}}$ (mm)")
    ax_top.set_title("True-scale STL cross-section at mid-span (Y = 0)")

    # --- Bottom-Left panel: Magnified right dovetail flank from actual STLs ---
    for lp in deck_loops:
        ax_zoom.add_patch(Polygon(lp, closed=True, facecolor="#f1f1f1", edgecolor="none", zorder=1))
    for lp in rail_loops:
        ax_zoom.add_patch(Polygon(lp, closed=True, facecolor="#cccccc", edgecolor=BLACK, lw=1.25,
                                  hatch="///", zorder=2))

    def plot_segs(ax, segs, **kw):
        first = True
        for p, q in segs:
            ax.plot([p[0], q[0]], [p[1], q[1]],
                    label=kw.get("label") if first else None,
                    **{k: v for k, v in kw.items() if k != "label"})
            first = False

    plot_segs(ax_zoom, gauge_flanks[0.10], color=MID_GREY, lw=1.1, ls=":", zorder=4,
              label="Z1-401 0.10 mm gauge")
    plot_segs(ax_zoom, gauge_flanks[0.15], color=BLACK, lw=1.55, ls="-", zorder=5,
              label="Z1-101 Deck / 0.15 mm")
    plot_segs(ax_zoom, gauge_flanks[0.20], color=BLUE_MUTED, lw=1.2, ls="--", zorder=4,
              label="Z1-401 0.20 mm gauge")

    ax_zoom.plot([TB + 0.35, TT + 0.35], [DECK_T, DECK_T + RAIL_H],
                 color=RED_MUTED, lw=1.35, ls="-.", zorder=4,
                 label="First print (0.35 mm)")

    # Exact flank annotations at z = 10.2 mm (rail X = 19.40) and z = 8.4 mm (rail X = 20.30)
    z_old = 10.2
    x_r_old = TB - (z_old - DECK_T) * 0.5  # 19.40
    ax_zoom.plot([x_r_old, x_r_old + 0.35], [z_old, z_old], color=RED_MUTED, lw=1.2, zorder=6)
    ax_zoom.annotate("0.35 mm (old)", xy=(x_r_old + 0.35, z_old), xytext=(20.45, 10.45),
                     ha="left", va="center", fontsize=6.8, color=RED_MUTED,
                     arrowprops=dict(arrowstyle="->", color=RED_MUTED, lw=0.75, shrinkA=1, shrinkB=1))

    z_new = 8.5
    x_r_new = TB - (z_new - DECK_T) * 0.5  # 20.25
    ax_zoom.plot([x_r_new, x_r_new + 0.15], [z_new, z_new], color=BLACK, lw=1.3, zorder=6)
    ax_zoom.annotate("0.15 mm (final)", xy=(x_r_new + 0.15, z_new), xytext=(20.78, 9.15),
                     ha="left", va="center", fontsize=6.8, color=BLACK,
                     arrowprops=dict(arrowstyle="->", color=BLACK, lw=0.75, shrinkA=1, shrinkB=1))

    ax_zoom.annotate(
        "0.5 mm\nchamfer", xy=(20.66, 7.26), xytext=(18.45, 7.55),
        ha="center", va="center", fontsize=6.6, color=DARK_GREY,
        bbox=dict(boxstyle="square,pad=0.2", fc="white", ec="#cccccc", lw=0.55, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color=DARK_GREY, lw=0.75, shrinkA=2, shrinkB=1),
    )

    ax_zoom.set_xlim(17.7, 22.40)
    ax_zoom.set_ylim(6.75, 13.35)
    ax_zoom.set_xlabel("Lateral coordinate, X (mm)")
    ax_zoom.set_ylabel(r"$Z - Z_{\mathrm{deck}}$ (mm)")
    ax_zoom.set_title(f"Right dovetail flank ({theta_deg:.1f}° slope)")
    ax_zoom.legend(loc="upper right", fontsize=6.4, framealpha=0.96, handlelength=1.8)

    # --- Bottom-Right panel: Per-side clearance, normal flank gap & total play ---
    configs = [
        "First print\n(slid freely)",
        "Z1-401\n0.20 mm (3)",
        "Z1-401\n0.15 mm (2)",
        "Z1-401\n0.10 mm (1)",
    ]
    clrs = np.array([0.35, 0.20, 0.15, 0.10])
    normal_gaps = clrs * cos_t
    total_play = 2.0 * clrs
    y = np.arange(len(configs))
    h = 0.28

    ax_bar.axvspan(0.15, 0.20, color="#d8e3ee", alpha=0.65, zorder=0,
                   label="0.4 mm nozzle drift (~0.15–0.20)")
    ax_bar.barh(y - h / 2, clrs, height=h, color=BLACK, edgecolor=BLACK, lw=0.5,
                label="Horizontal gap / side (CLR)")
    ax_bar.barh(y + h / 2, normal_gaps, height=h, color="#9a9a9a", edgecolor=BLACK, lw=0.5,
                label=r"Normal flank gap (CLR·cos 26.6°)")

    for yi, c, ng, tp in zip(y, clrs, normal_gaps, total_play):
        suffix = "  ← final" if abs(c - 0.15) < 1e-6 else ""
        ax_bar.text(c + 0.014, yi - h / 2, f"{c:.2f} mm (2×={tp:.2f}){suffix}",
                    va="center", ha="left", fontsize=6.6,
                    color=BLACK, fontweight="bold" if suffix else "normal")
        ax_bar.text(ng + 0.014, yi + h / 2, f"{ng:.3f} mm",
                    va="center", ha="left", fontsize=6.5, color=DARK_GREY)

    ax_bar.set_yticks(y)
    ax_bar.set_yticklabels(configs, fontsize=7.0)
    ax_bar.set_xlim(0, 0.68)
    ax_bar.set_ylim(5.15, -0.55)  # extra space at bottom for clean legend below bars
    ax_bar.set_xlabel("Clearance per flank (mm)")
    ax_bar.set_title("Rail clearance revision & Z1-401 gauges")
    ax_bar.grid(axis="y", visible=False)
    ax_bar.grid(axis="x", color="#dcdcdc", lw=0.5)
    ax_bar.legend(loc="lower right", fontsize=6.3, framealpha=0.96)

    save_fig(fig, OUT_DIR, "rail_fit_dovetail")


if __name__ == "__main__":
    main()
