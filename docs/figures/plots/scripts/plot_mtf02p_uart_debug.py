"""Plot 2: MTF-02P raw UART3 passthrough diagnostic capture (45 s continuous test).

Reads raw decoded MSPv2 packets and chunk timestamps from
docs/figures/plots/data/mtf02p-uart3-capture/
(packets.ndjson + chunks.json + summary.json).

Shows that power, UART3, MSPv2 framing, and the ToF rangefinder (0x1F01) all
work cleanly while the drone is moved continuously over a textured green mat,
whereas optical-flow quality (0x1F02) stays stuck at 3.1-6.3% (well below the
30% default fusion gate) and raw X/Y flow motion remains strictly zero across
all 2,147 flow packets — caused by conformal coating on the optical-flow lens.
"""
from pathlib import Path
import bisect
import json
import numpy as np
import matplotlib.pyplot as plt

from _style import (
    apply_style, save_fig,
    BLACK, DARK_GREY, MID_GREY, RED_MUTED,
)

ROOT = Path(__file__).resolve().parents[4]  # repository root
DATA = Path(__file__).resolve().parents[1] / "data"
PROBE_DIR = DATA / "mtf02p-uart3-capture"
OUT_DIR = Path(__file__).resolve().parent.parent


def load_probe(probe_dir: Path):
    chunks = json.loads((probe_dir / "chunks.json").read_text())
    summary = json.loads((probe_dir / "summary.json").read_text())
    offsets = [c["offset"] for c in chunks]
    times = [c["elapsed"] for c in chunks]

    def offset_to_time(off: int) -> float:
        idx = bisect.bisect_right(offsets, off) - 1
        idx = max(0, min(idx, len(times) - 1))
        return times[idx]

    rt, rd, rq = [], [], []
    ft, fq_raw, fmx, fmy = [], [], [], []
    with open(probe_dir / "packets.ndjson") as f:
        for line in f:
            p = json.loads(line)
            t = offset_to_time(p["offset"])
            if p["kind"] == "range":
                rt.append(t)
                rd.append(p["distance_mm"])
                rq.append(p["quality"])
            elif p["kind"] == "flow":
                ft.append(t)
                fq_raw.append(p["quality"])
                fmx.append(p["raw_motion_x"])
                fmy.append(p["raw_motion_y"])

    return (
        np.array(rt), np.array(rd), np.array(rq),
        np.array(ft), np.array(fq_raw), np.array(fmx), np.array(fmy),
        summary,
    )


def main():
    apply_style()
    rt, rd, rq, ft, fq_raw, fmx, fmy, summary = load_probe(PROBE_DIR)
    fq_pct = fq_raw / 255.0 * 100.0
    rate_hz = len(rt) / (rt[-1] - rt[0])
    n_pass = int(np.sum(fq_pct >= 30.0))
    n_nonzero = int(np.sum((fmx != 0) | (fmy != 0)))

    print(f"Range packets: {len(rd)}, {rd.min()}..{rd.max()} mm, quality {rq.min()}..{rq.max()}/255 (median {np.median(rq):.0f})")
    print(f"Flow packets:  {len(fq_raw)}, raw quality {fq_raw.min()}..{fq_raw.max()}/255 ({fq_pct.min():.2f}..{fq_pct.max():.2f}%)")
    print(f"Pass >=30%: {n_pass} | Nonzero motion: {n_nonzero} | Invalid CRC: {summary['invalid_crc_candidates']} | Rate: {rate_hz:.1f} Hz")

    fig, (ax1, ax2, ax3) = plt.subplots(
        3, 1, figsize=(7.0, 4.75), sharex=True,
        gridspec_kw={"height_ratios": [1.35, 1.15, 0.90], "hspace": 0.14},
    )

    # Panel 1: ToF rangefinder distance
    ax1.plot(rt, rd, color=BLACK, lw=1.0, label="ToF rangefinder (0x1F01)")
    ax1.set_ylabel("Distance (mm)")
    ax1.set_ylim(90, 420)
    ax1.set_yticks([100, 200, 300, 400])
    ax1.set_title("MTF-02P UART3 passthrough capture (115 200 baud, MSPv2, continuous motion)")
    ax1.legend(loc="upper left", fontsize=7.5)
    ax1.text(
        44.3, 112,
        f"{len(rd):,} range pkts · {rate_hz:.1f} Hz · {summary['invalid_crc_candidates']} CRC errors\n"
        f"range {rd.min()}–{rd.max()} mm · quality {rq.min()}–{rq.max()}/255",
        ha="right", va="bottom", fontsize=7.2, color=DARK_GREY,
        bbox=dict(boxstyle="square,pad=0.25", fc="white", ec="#cccccc", lw=0.6, alpha=0.95),
    )

    # Panel 2: Optical-flow quality vs default 30% fusion threshold
    ax2.plot(ft, fq_pct, color=BLACK, lw=0.95, label="Flow quality (0x1F02)")
    ax2.axhline(30.0, color=RED_MUTED, lw=1.1, ls="--", label="Default fusion gate (30%)")
    ax2.set_ylabel("Flow quality (%)")
    ax2.set_ylim(0, 38)
    ax2.set_yticks([0, 10, 20, 30])
    ax2.legend(loc="center left", bbox_to_anchor=(0.01, 0.50), fontsize=7.5)
    ax2.text(
        44.3, 18.5,
        f"Measured: {fq_pct.min():.1f}–{fq_pct.max():.1f}% (raw {fq_raw.min()}–{fq_raw.max()}/255)\n"
        f"{n_pass} / {len(fq_raw):,} packets above 30% gate",
        ha="right", va="center", fontsize=7.2, color=DARK_GREY,
        bbox=dict(boxstyle="square,pad=0.25", fc="white", ec="#cccccc", lw=0.6, alpha=0.95),
    )

    # Panel 3: Raw X/Y flow motion (flat zero)
    ax3.plot(ft, fmx, color=BLACK, lw=1.25, label="raw_motion_x")
    ax3.plot(ft, fmy, color=MID_GREY, lw=1.25, ls="--", label="raw_motion_y")
    ax3.set_ylabel("Raw motion\n(counts)")
    ax3.set_xlabel("Elapsed time (s)")
    ax3.set_ylim(-8, 8)
    ax3.set_yticks([-5, 0, 5])
    ax3.set_xlim(0, 45.0)
    ax3.set_xticks(np.arange(0, 46, 5))
    ax3.legend(loc="upper left", ncol=2, fontsize=7.5)
    ax3.text(
        44.3, 4.8,
        f"{n_nonzero} / {len(fmx):,} nonzero motion packets",
        ha="right", va="center", fontsize=7.2, color=DARK_GREY,
        bbox=dict(boxstyle="square,pad=0.22", fc="white", ec="#cccccc", lw=0.6, alpha=0.95),
    )

    fig.align_ylabels([ax1, ax2, ax3])
    save_fig(fig, OUT_DIR, "mtf02p_uart_debug")


if __name__ == "__main__":
    main()
