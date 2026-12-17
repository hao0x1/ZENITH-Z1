"""Plot 1: Printed kit mass breakdown computed directly from STL meshes.

Reads every flight STL in print-files/ (car-kit/ and
drone-side/), computes exact closed-mesh volume via signed tetrahedra, and
multiplies by PETG-CF density (1.30 g/cm^3, 100% solid and 88% printed fill
for the 4-wall / 5-top-bottom / 35% gyroid profile) and PLA density
(1.24 g/cm^3, 100% solid).
"""
from pathlib import Path
import struct
import numpy as np
import matplotlib.pyplot as plt

from _style import (
    apply_style, save_fig,
    BLACK, DARK_GREY, MID_GREY, LIGHT_GREY, PALE_GREY,
)

ROOT = Path(__file__).resolve().parents[4]  # repository root
DATA = Path(__file__).resolve().parents[1] / "data"
PRINT_DIR = ROOT / "print-files"
OUT_DIR = Path(__file__).resolve().parent.parent

RHO_PETG_CF = 1.30   # g/cm^3 (design material)
RHO_PLA = 1.24       # g/cm^3 (test-fit material)
FILL_FACTOR = 0.88   # 4 walls, 5 top/bottom layers, 35% gyroid infill (car kit)


def stl_volume_cm3(path: Path) -> float:
    """Exact signed-tetrahedron mesh volume in cm^3 (binary STL in mm)."""
    with open(path, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        vol_mm3 = 0.0
        for _ in range(n):
            d = struct.unpack("<12fH", f.read(50))
            v0, v1, v2 = d[3:6], d[6:9], d[9:12]
            cx = v1[1] * v2[2] - v1[2] * v2[1]
            cy = v1[2] * v2[0] - v1[0] * v2[2]
            cz = v1[0] * v2[1] - v1[1] * v2[0]
            vol_mm3 += (v0[0] * cx + v0[1] * cy + v0[2] * cz) / 6.0
    return abs(vol_mm3) / 1000.0


def main():
    apply_style()

    parts = [
        ("Z1-101 Deck",             "car-kit/Z1-101_Deck.stl",            "Car kit"),
        ("Z1-106 Tail Dock",        "car-kit/Z1-106_Tail_Dock.stl",       "Car kit"),
        ("Z1-104 Rear Arch",        "car-kit/Z1-104_Rear_Arch.stl",       "Car kit"),
        ("Z1-103 Nose Mount",       "car-kit/Z1-103_Nose_Mount.stl",      "Car kit"),
        ("Z1-102 Front Bridge",     "car-kit/Z1-102_Front_Bridge.stl",    "Car kit"),
        ("Z1-105 Span Shim (1 mm)", "car-kit/Z1-105_Span_Shim_1.0mm.stl", "Car kit"),
        ("Z1-301 Sensor Pod",       "drone-side/Z1-301_Sensor_Pod.stl",   "Shared"),
        ("Z1-201 Drone Rail",       "drone-side/Z1-201_Drone_Rail.stl",   "Shared"),
        ("Z1-302 Pod Cap",          "drone-side/Z1-302_Pod_Cap.stl",      "Shared"),
        ("Z1-202 Belly Dock",       "drone-side/Z1-202_Belly_Dock.stl",   "Drone-only"),
        ("Z1-203 Landing Pad",      "drone-side/Z1-203_Landing_Pad.stl",  "Drone-only"),
    ]

    rows = []
    for label, rel, grp in parts:
        vol = stl_volume_cm3(PRINT_DIR / rel)
        rows.append({
            "label": label,
            "group": grp,
            "vol": vol,
            "petg_solid": vol * RHO_PETG_CF,
            "petg_88": vol * RHO_PETG_CF * FILL_FACTOR,
            "pla_solid": vol * RHO_PLA,
        })

    car_rows = [r for r in rows if r["group"] == "Car kit"]
    shr_rows = [r for r in rows if r["group"] == "Shared"]
    drn_rows = [r for r in rows if r["group"] == "Drone-only"]

    car_solid = sum(r["petg_solid"] for r in car_rows)
    car_88 = sum(r["petg_88"] for r in car_rows)
    car_pla = sum(r["pla_solid"] for r in car_rows)
    shr_solid = sum(r["petg_solid"] for r in shr_rows)
    shr_88 = sum(r["petg_88"] for r in shr_rows)
    drn_solid = sum(r["petg_solid"] for r in drn_rows)
    drn_88 = sum(r["petg_88"] for r in drn_rows)

    print(f"Car kit:      vol={sum(r['vol'] for r in car_rows):.2f} cm3 | PETG-CF solid={car_solid:.1f} g | 88%={car_88:.1f} g | PLA solid={car_pla:.1f} g")
    print(f"Shared:       vol={sum(r['vol'] for r in shr_rows):.2f} cm3 | PETG-CF solid={shr_solid:.1f} g | 88%={shr_88:.1f} g")
    print(f"Drone-only:   vol={sum(r['vol'] for r in drn_rows):.2f} cm3 | PETG-CF solid={drn_solid:.1f} g | 88%={drn_88:.1f} g")
    print(f"Flying car:   PETG-CF solid={car_solid+shr_solid:.1f} g | 88%={car_88+shr_88:.1f} g")
    print(f"Drone only:   PETG-CF solid={shr_solid+drn_solid:.1f} g | 88%={shr_88+drn_88:.1f} g")

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(7.6, 4.35),
        gridspec_kw={"width_ratios": [1.55, 1.0], "wspace": 0.27},
    )

    # --- Left panel: per-part horizontal bars ---
    y_pos = []
    curr = 0.0
    prev_grp = None
    group_spans = {}
    for r in rows:
        if prev_grp is not None and r["group"] != prev_grp:
            curr += 0.65
        y_pos.append(curr)
        group_spans.setdefault(r["group"], []).append(curr)
        curr += 1.0
        prev_grp = r["group"]
    y_pos = np.array(y_pos)

    h = 0.26
    ax1.barh(y_pos - h, [r["petg_solid"] for r in rows], height=h,
             color="#666666", edgecolor=BLACK, linewidth=0.45,
             label="PETG-CF solid (1.30 g/cm³)")
    ax1.barh(y_pos,     [r["pla_solid"] for r in rows], height=h,
             color="#dcdcdc", edgecolor=DARK_GREY, linewidth=0.45,
             label="PLA solid (1.24 g/cm³)")
    ax1.barh(y_pos + h, [r["petg_88"] for r in rows], height=h,
             color=BLACK, edgecolor=BLACK, linewidth=0.45,
             label="PETG-CF printed (88% fill)")

    for yp, r in zip(y_pos, rows):
        ax1.text(
            r["petg_solid"] + 2.0, yp,
            f"{r['petg_solid']:.1f} ({r['petg_88']:.1f}) g",
            va="center", ha="left", fontsize=7.0, color=BLACK,
        )

    for g1, g2 in [("Car kit", "Shared"), ("Shared", "Drone-only")]:
        y_div = 0.5 * (max(group_spans[g1]) + min(group_spans[g2]))
        ax1.axhline(y_div, color=MID_GREY, lw=0.65, ls="--", zorder=1)

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([r["label"] for r in rows], fontsize=7.8)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 146)
    ax1.set_xlabel("Mass from STL mesh volume (g)")
    ax1.set_title("Per-part mass — solid (88% printed)")
    ax1.grid(axis="y", visible=False)
    ax1.grid(axis="x", color="#dcdcdc", lw=0.5)

    # Clean italic group labels placed in guaranteed empty corners
    ax1.text(142.5, group_spans["Car kit"][1] - 0.1, "Car kit",
             ha="right", va="center", fontsize=7.3, color=DARK_GREY, style="italic")
    ax1.text(142.5, group_spans["Shared"][2] + 0.05, "Shared",
             ha="right", va="center", fontsize=7.3, color=DARK_GREY, style="italic")
    ax1.text(142.5, group_spans["Drone-only"][1] + 0.05, "Drone-only",
             ha="right", va="center", fontsize=7.3, color=DARK_GREY, style="italic")

    # Legend sits cleanly in the wide open area next to Z1-103..Z1-105
    ax1.legend(loc="center right", bbox_to_anchor=(0.985, 0.595),
               fontsize=7.0, framealpha=0.96, borderpad=0.45)

    # --- Right panel: configuration totals ---
    configs = [
        "Car kit\n(Z1-101–106)",
        "Flying car\n(total)",
        "Drone only\n(total)",
    ]
    x = np.arange(len(configs))
    w = 0.34
    dx = 0.19

    solid_totals = [car_solid, car_solid + shr_solid, drn_solid + shr_solid]
    printed_totals = [car_88, car_88 + shr_88, drn_88 + shr_88]

    ax2.bar(x - dx, [car_88, car_88, 0.0], width=w,
            color=BLACK, edgecolor=BLACK, lw=0.55, label="Car kit (88% fill)")
    ax2.bar(x - dx, [0.0, 0.0, drn_88], width=w,
            color="#666666", edgecolor=BLACK, lw=0.55, label="Belly dock + pad (88%)")
    ax2.bar(x - dx, [0.0, shr_88, shr_88], bottom=[0.0, car_88, drn_88], width=w,
            color="#c8c8c8", edgecolor=BLACK, lw=0.55, label="Shared rail + pod (88%)")
    ax2.bar(x + dx, solid_totals, width=w,
            color="white", edgecolor=DARK_GREY, lw=0.65, hatch="///",
            label="100% solid PETG-CF")

    ax2.axhline(150.0, color=BLACK, lw=0.85, ls="--", zorder=4,
                label="Car-kit budget (150 g)")

    for i, (xi, pt, st) in enumerate(zip(x, printed_totals, solid_totals)):
        if i == 0:
            ax2.text(xi - dx - 0.05, pt + 16.5, f"{pt:.1f}", ha="center", va="bottom",
                     fontsize=6.7, color=BLACK)
            ax2.plot([xi - dx, xi - dx], [pt + 1.5, pt + 14.5], color=BLACK, lw=0.55)
        else:
            ax2.text(xi - dx - 0.03, pt + 4.0, f"{pt:.1f}", ha="center", va="bottom",
                     fontsize=6.7, color=BLACK)
        if i == 2:
            ax2.text(xi + dx + 0.02, st + 12.0, f"{st:.1f}", ha="center", va="bottom",
                     fontsize=6.7, color=DARK_GREY)
            ax2.plot([xi + dx, xi + dx], [st + 1.5, st + 10.0], color=DARK_GREY, lw=0.55)
        elif i == 0:
            ax2.text(xi + dx + 0.05, st + 4.0, f"{st:.1f}", ha="center", va="bottom",
                     fontsize=6.7, color=DARK_GREY)
        else:
            ax2.text(xi + dx + 0.02, st + 4.0, f"{st:.1f}", ha="center", va="bottom",
                     fontsize=6.7, color=DARK_GREY)

    ax2.set_xticks(x)
    ax2.set_xticklabels(configs, fontsize=7.6)
    ax2.set_ylim(0, 325)
    ax2.set_xlim(-0.58, 2.58)
    ax2.set_ylabel("Total printed mass (g)")
    ax2.set_title("Assembly totals (PETG-CF)")
    ax2.grid(axis="x", visible=False)
    ax2.grid(axis="y", color="#dcdcdc", lw=0.5)
    ax2.legend(loc="upper left", fontsize=6.8, framealpha=0.96, ncol=1)

    save_fig(fig, OUT_DIR, "printed_kit_mass")


if __name__ == "__main__":
    main()
