"""Plot 3: Propulsion thrust-to-weight sensitivity vs takeoff mass and pack voltage.

Uses the published BZ-2207 1960KV / Gemfan GF51499-3 bench table in
docs/figures/plots/data/v05-propulsion-verification.json, V^2 thrust/current scaling and
0.80 assumed installation retention from docs/figures/plots/data/v06-final-mass-propulsion-inputs.json,
and recomputes reference takeoff masses for the WLtoys 144016 configuration
from repo component specs and STL mesh volumes.

Note: Installed propellers are T-Motor T5146 (unmeasured); GF51499-3 is the
published same-motor 5.1-inch benchmark. Physical 144016 assembly has not yet
been weighed or flown.
"""
from pathlib import Path
import json
import struct
import numpy as np
import matplotlib.pyplot as plt

from _style import (
    apply_style, save_fig,
    BLACK, DARK_GREY, MID_GREY, LIGHT_GREY, BLUE_MUTED, RED_MUTED,
)

ROOT = Path(__file__).resolve().parents[4]  # repository root
DATA = Path(__file__).resolve().parents[1] / "data"
PRINT_DIR = ROOT / "print-files"
OUT_DIR = Path(__file__).resolve().parent.parent

RHO_PETG_CF = 1.30
FILL_FACTOR = 0.88


def stl_volume_cm3(path: Path) -> float:
    with open(path, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        vol = 0.0
        for _ in range(n):
            d = struct.unpack("<12fH", f.read(50))
            v0, v1, v2 = d[3:6], d[6:9], d[9:12]
            cx = v1[1] * v2[2] - v1[2] * v2[1]
            cy = v1[2] * v2[0] - v1[0] * v2[2]
            cz = v1[0] * v2[1] - v1[1] * v2[0]
            vol += (v0[0] * cx + v0[1] * cy + v0[2] * cz) / 6.0
    return abs(vol) / 1000.0


def main():
    apply_style()

    # Load published BZ-2207 1960KV / GF51499-3 bench data
    ver = json.loads((DATA / "v05-propulsion-verification.json").read_text())
    gf51499 = next(
        c for c in ver["published_same_motor_chart"]["curves"]
        if c["propeller"] == "GF51499-3"
    )
    rows = {r["throttle_pct"]: r for r in gf51499["rows"]}

    # Load baseline model inputs (dry quad, Tattu 1300, retention, target TWR)
    inp = json.loads((DATA / "v06-final-mass-propulsion-inputs.json").read_text())
    dry_drone_g = inp["dry_aircraft"]["mass_g"]["reference"]           # 427 g
    tattu_1300_g = next(b["mass_g"]["reference"] for b in inp["flight_batteries"] if b["key"] == "tattu1300")  # 212 g
    retention = inp["model"]["installation_retained_fraction"]          # 0.80
    target_twr = inp["model"]["target_twr"]                             # 2.0

    # Component masses from repo sources + exact STL volumes
    # MicoVIO: 16 g (MicoAir spec)
    micovio_g = 16.0
    # Shared drone-side prints at 88% PETG-CF
    shared_stls = [
        "drone-side/Z1-201_Drone_Rail.stl",
        "drone-side/Z1-301_Sensor_Pod.stl",
        "drone-side/Z1-302_Pod_Cap.stl",
    ]
    shared_print_g = sum(stl_volume_cm3(PRINT_DIR / p) * RHO_PETG_CF * FILL_FACTOR for p in shared_stls)

    # Car-kit prints at 88% PETG-CF (incl. 1.0 mm nominal shim)
    car_kit_stls = [
        "car-kit/Z1-101_Deck.stl",
        "car-kit/Z1-102_Front_Bridge.stl",
        "car-kit/Z1-103_Nose_Mount.stl",
        "car-kit/Z1-104_Rear_Arch.stl",
        "car-kit/Z1-105_Span_Shim_1.0mm.stl",
        "car-kit/Z1-106_Tail_Dock.stl",
    ]
    car_kit_print_g = sum(stl_volume_cm3(PRINT_DIR / p) * RHO_PETG_CF * FILL_FACTOR for p in car_kit_stls)

    # Car-kit fasteners/standoffs/nuts: ~21 g (car-kit engineering notes)
    car_kit_hw_g = 21.0
    # Drone-only Z1-202 + Z1-203 printed at 3-wall/15-20% profile: ~60 g (design notes)
    drone_only_gear_g = 60.0
    # WLtoys 144016 naked car spec: ~750 g (online spec sheets)
    car_144016_g = 750.0
    # Flight pack for flying car: Auline S70 Ultra 6S1P 5000 mAh Li-ion: 428 g (design notes)
    pack_5000_g = 428.0
    # Earlier A959 flying-car estimate: ~1020 g + 428 g pack (design notes)
    m_a959_5000 = (1020.0 + pack_5000_g) / 1000.0

    # Recomputed takeoff masses (kg)
    m_drone_1300 = (dry_drone_g + micovio_g + shared_print_g + drone_only_gear_g + tattu_1300_g) / 1000.0
    m_drone_5000 = (dry_drone_g + micovio_g + shared_print_g + drone_only_gear_g + pack_5000_g) / 1000.0
    m_144016_1300 = (dry_drone_g + micovio_g + shared_print_g + car_kit_print_g + car_kit_hw_g + car_144016_g + tattu_1300_g) / 1000.0
    m_144016_5000 = (dry_drone_g + micovio_g + shared_print_g + car_kit_print_g + car_kit_hw_g + car_144016_g + pack_5000_g) / 1000.0

    def inst_thrust_4_gf(th_pct: int, v_load: float) -> float:
        r = rows[th_pct]
        return 4.0 * retention * r["thrust_gf"] * (v_load / r["voltage_v"]) ** 2

    def current_4_a(th_pct: int, v_load: float) -> float:
        r = rows[th_pct]
        return 4.0 * r["current_a"] * (v_load / r["voltage_v"]) ** 2

    print(f"Drone-only (VIO+pad):   1300 LiPo = {m_drone_1300:.3f} kg | 5000 Li-ion = {m_drone_5000:.3f} kg")
    print(f"Earlier A959 est:       5000 Li-ion = {m_a959_5000:.3f} kg")
    print(f"WLtoys 144016 est:      1300 LiPo = {m_144016_1300:.3f} kg | 5000 Li-ion = {m_144016_5000:.3f} kg")
    for th in (60, 80, 100):
        t21 = inst_thrust_4_gf(th, 21.0)
        i21 = current_4_a(th, 21.0)
        print(f"  {th:3d}% @ 21.0 V: 4-motor inst={t21:.0f} gf, I={i21:.1f} A | "
              f"TWR(drone 5000)={t21/(m_drone_5000*1000):.2f} | "
              f"TWR(A959)={t21/(m_a959_5000*1000):.2f} | "
              f"TWR(144016 5000)={t21/(m_144016_5000*1000):.2f}")

    # ArduPilot Li-ion voltage thresholds (bench.param)
    v_low_warn = 19.8   # BATT_LOW_VOLT (3.3 V/cell)
    v_crt_land = 19.2   # BATT_CRT_VOLT (3.2 V/cell)

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(7.6, 3.75),
        gridspec_kw={"wspace": 0.24},
    )

    # --- Left panel: Modeled installed TWR vs Takeoff Mass at 21.0 V ---
    m_grid = np.linspace(0.60, 2.00, 250)
    v_nom = 21.0
    t60 = inst_thrust_4_gf(60, v_nom) / (1000.0 * m_grid)
    t80 = inst_thrust_4_gf(80, v_nom) / (1000.0 * m_grid)
    t100 = inst_thrust_4_gf(100, v_nom) / (1000.0 * m_grid)

    i60 = current_4_a(60, v_nom)
    i80 = current_4_a(80, v_nom)
    i100 = current_4_a(100, v_nom)

    # Shaded mass bands (very light grey so grid and curves remain dominant)
    ax1.axvspan(m_drone_1300, m_drone_5000, color="#d8e3ee", alpha=0.55, zorder=0)
    ax1.axvspan(m_144016_1300, m_144016_5000, color="#e6e6e6", alpha=0.75, zorder=0)
    ax1.axvline(m_a959_5000, color=MID_GREY, lw=0.75, ls=":", zorder=1)

    ax1.plot(m_grid, t100, color=MID_GREY, lw=1.25, ls=":",
             label=f"100% row ({i100:.0f} A, 4 motors)")
    ax1.plot(m_grid, t80, color=BLACK, lw=1.3, ls="--",
             label=f"80% row ({i80:.0f} A)")
    ax1.plot(m_grid, t60, color=BLACK, lw=1.5, ls="-",
             label=f"60% row ({i60:.0f} A)")

    ax1.axhline(target_twr, color=RED_MUTED, lw=1.0, ls="-.", label="2:1 screening target")
    ax1.axhline(1.0, color=LIGHT_GREY, lw=0.9, ls="-")
    ax1.text(0.63, 1.06, "1:1 hover", fontsize=7.0, color=MID_GREY, va="bottom")

    # Band labels cleanly positioned in open areas
    ax1.text(0.5 * (m_drone_1300 + m_drone_5000), 0.62, "Drone\nonly",
             ha="center", va="bottom", fontsize=7.1, color=BLUE_MUTED)
    ax1.text(m_a959_5000 - 0.03, 0.62, "Earlier\nA959",
             ha="right", va="bottom", fontsize=7.0, color=DARK_GREY)
    ax1.text(0.5 * (m_144016_1300 + m_144016_5000), 0.62, "144016\nest.",
             ha="center", va="bottom", fontsize=7.1, color=BLACK)

    # Mark 144016 + 5000 mAh Li-ion points at 60% and 80%
    for th, mk in [(60, "o"), (80, "s")]:
        tw = inst_thrust_4_gf(th, v_nom) / (1000.0 * m_144016_5000)
        ax1.plot(m_144016_5000, tw, marker=mk, ms=4.2, color=BLACK, mfc="white", mew=1.1, zorder=5)

    ax1.set_xlim(0.60, 2.00)
    ax1.set_ylim(0.50, 4.50)
    ax1.set_xlabel("Takeoff mass (kg)")
    ax1.set_ylabel("Modeled installed TWR (0.80 retention)")
    ax1.set_title("TWR vs takeoff mass at 21.0 V loaded")
    ax1.legend(loc="upper right", fontsize=7.0, framealpha=0.96)

    # --- Right panel: Modeled installed TWR vs Loaded Pack Voltage ---
    v_grid = np.linspace(19.0, 24.4, 200)

    twr_drn60 = inst_thrust_4_gf(60, v_grid) / (1000.0 * m_drone_5000)
    twr_a959 = inst_thrust_4_gf(60, v_grid) / (1000.0 * m_a959_5000)
    twr_144_80 = inst_thrust_4_gf(80, v_grid) / (1000.0 * m_144016_5000)
    twr_144_60 = inst_thrust_4_gf(60, v_grid) / (1000.0 * m_144016_5000)

    # Li-ion voltage thresholds (labels placed in open gap between blue curve and legend)
    ax2.axvline(v_crt_land, color=RED_MUTED, lw=0.85, ls=":", zorder=1)
    ax2.axvline(v_low_warn, color=MID_GREY, lw=0.85, ls=":", zorder=1)
    ax2.text(v_crt_land - 0.08, 2.92, "19.2 V (land)", ha="right", va="center",
             fontsize=6.7, color=RED_MUTED, rotation=90)
    ax2.text(v_low_warn + 0.09, 2.92, "19.8 V (warn)", ha="left", va="center",
             fontsize=6.7, color=DARK_GREY, rotation=90)

    ax2.plot(v_grid, twr_drn60, color=BLUE_MUTED, lw=1.45, ls="-",
             label=f"Drone only ({m_drone_5000:.2f} kg, 60% row)")
    ax2.plot(v_grid, twr_144_80, color=BLACK, lw=1.35, ls="--",
             label=f"144016 est. ({m_144016_5000:.2f} kg, 80% row)")
    ax2.plot(v_grid, twr_a959, color=MID_GREY, lw=1.25, ls=":",
             label=f"Earlier A959 ({m_a959_5000:.2f} kg, 60% row)")
    ax2.plot(v_grid, twr_144_60, color=BLACK, lw=1.5, ls="-",
             label=f"144016 est. ({m_144016_5000:.2f} kg, 60% row)")

    # Open circle bench-voltage anchors (not measured installed flights)
    v60_ref = rows[60]["voltage_v"]
    v80_ref = rows[80]["voltage_v"]
    for vr, mkg, col in [
        (v60_ref, m_drone_5000, BLUE_MUTED),
        (v80_ref, m_144016_5000, BLACK),
        (v60_ref, m_a959_5000, MID_GREY),
        (v60_ref, m_144016_5000, BLACK),
    ]:
        th = 80 if vr == v80_ref else 60
        ax2.plot(vr, inst_thrust_4_gf(th, vr) / (1000.0 * mkg),
                 "o", ms=4.5, mfc="white", mec=col, mew=1.15, zorder=6)

    ax2.axhline(target_twr, color=RED_MUTED, lw=1.0, ls="-.")
    ax2.axhline(1.0, color=LIGHT_GREY, lw=0.9, ls="-")

    ax2.set_xlim(18.75, 24.55)
    ax2.set_ylim(0.80, 4.55)
    ax2.set_xlabel("Loaded pack voltage (V)")
    ax2.set_ylabel("Modeled installed TWR")
    ax2.set_title("Voltage sag sensitivity (5000 mAh 6S Li-ion)")
    ax2.legend(loc="upper left", fontsize=6.9, framealpha=0.96)

    save_fig(fig, OUT_DIR, "propulsion_twr_sensitivity")


if __name__ == "__main__":
    main()
