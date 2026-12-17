"""Plot 4: Structural stress utilization and 10 g crash capacity of the 144016 car kit.

Computes exact Green's-theorem cross-section properties (A, I, Z) directly from
the final car-kit STL meshes in cad/assembly-stl/ (identical geometry to
print-files/car-kit/ in vehicle coordinates), then runs a
2D sagittal frame model and a 3D roll-equilibrium check of the car kit.

PETG-CF design allowables: 20 MPa along XY print layers, 8 MPa across Z layers
(halved to 10 / 4 MPa for 5 g fatigue; design requirement SF >= 2.0, i.e.,
utilization <= 50%).
"""
from pathlib import Path
import struct
import math
import numpy as np
import matplotlib.pyplot as plt

from _style import (
    apply_style, save_fig,
    BLACK, DARK_GREY, MID_GREY, LIGHT_GREY, RED_MUTED,
)

ROOT = Path(__file__).resolve().parents[4]  # repository root
DATA = Path(__file__).resolve().parents[1] / "data"
STL_DIR = ROOT / "cad/assembly-stl"
OUT_DIR = Path(__file__).resolve().parent.parent

E_PAR = 4500.0
E_PERP = 2800.0
G_MOD = 1600.0
SIG_PAR = 20.0
SIG_PERP = 8.0


def read_stl(path: Path):
    with open(path, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        tris = []
        for _ in range(n):
            d = struct.unpack("<12fH", f.read(50))
            tris.append((d[3:6], d[6:9], d[9:12]))
    return tris


def sub3(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def dot3(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross3(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def slice_plane(tris, origin, normal, u_ax, v_ax):
    segs = []
    eps = 1e-7
    for v0, v1, v2 in tris:
        d0 = dot3(sub3(v0, origin), normal)
        d1 = dot3(sub3(v1, origin), normal)
        d2 = dot3(sub3(v2, origin), normal)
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
                            va[1] + t * (vb[1] - va[1]),
                            va[2] + t * (vb[2] - va[2])))
        if len(pts) != 2:
            continue
        pA, pB = pts
        ntri = cross3(sub3(v1, v0), sub3(v2, v0))
        tang = cross3(normal, ntri)
        if dot3(sub3(pB, pA), tang) < 0:
            pA, pB = pB, pA
        rA, rB = sub3(pA, origin), sub3(pB, origin)
        segs.append(((dot3(rA, u_ax), dot3(rA, v_ax)),
                     (dot3(rB, u_ax), dot3(rB, v_ax))))
    return segs


def sec_props(segs):
    A = Su = Sv = Iuu0 = Ivv0 = 0.0
    umin = vmin = 1e9
    umax = vmax = -1e9
    for (u0, v0), (u1, v1) in segs:
        umin = min(umin, u0, u1); umax = max(umax, u0, u1)
        vmin = min(vmin, v0, v1); vmax = max(vmax, v0, v1)
        c = u0 * v1 - u1 * v0
        A += c; Su += (u0 + u1) * c; Sv += (v0 + v1) * c
        Ivv0 += (u0 * u0 + u0 * u1 + u1 * u1) * c
        Iuu0 += (v0 * v0 + v0 * v1 + v1 * v1) * c
    A *= 0.5
    if A < 0:
        A, Su, Sv, Iuu0, Ivv0 = -A, -Su, -Sv, -Iuu0, -Ivv0
    uc = Su / (6.0 * A); vc = Sv / (6.0 * A)
    Iuu = Iuu0 / 12.0 - A * vc * vc
    Ivv = Ivv0 / 12.0 - A * uc * uc
    dv = max(vmax - vc, vc - vmin); du = max(umax - uc, uc - umin)
    return {"A": A, "Iuu": Iuu, "Ivv": Ivv, "Zuu": Iuu / dv, "Zvv": Ivv / du}


def frame2d_K(x0, y0, x1, y1, E, A, I):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy); c, s = dx / L, dy / L
    ea = E * A / L
    ei1 = 12 * E * I / L ** 3
    ei2 = 6 * E * I / L ** 2
    ei3 = 4 * E * I / L
    ei4 = 2 * E * I / L
    kl = np.array([
        [ ea,    0,    0, -ea,    0,    0],
        [  0,  ei1,  ei2,   0, -ei1,  ei2],
        [  0,  ei2,  ei3,   0, -ei2,  ei4],
        [-ea,    0,    0,  ea,    0,    0],
        [  0, -ei1, -ei2,   0,  ei1, -ei2],
        [  0,  ei2,  ei4,   0, -ei2,  ei3],
    ])
    T = np.array([
        [ c, s, 0,  0, 0, 0],
        [-s, c, 0,  0, 0, 0],
        [ 0, 0, 1,  0, 0, 0],
        [ 0, 0, 0,  c, s, 0],
        [ 0, 0, 0, -s, c, 0],
        [ 0, 0, 0,  0, 0, 1],
    ])
    K = T.T @ kl @ T
    return K, kl, T


def solve_car_kit():
    meshes = {
        "deck": read_stl(STL_DIR / "Z1-101_Deck.stl"),
        "fb":   read_stl(STL_DIR / "Z1-102_Front_Bridge.stl"),
        "nm":   read_stl(STL_DIR / "Z1-103_Nose_Mount.stl"),
        "ra":   read_stl(STL_DIR / "Z1-104_Rear_Arch.stl"),
    }

    # Exact STL cross-sections (same section planes as the original load calculation)
    deck_sec = {
        y: sec_props(slice_plane(meshes["deck"], (0, y, 0), (0, 1, 0), (1, 0, 0), (0, 0, 1)))
        for y in (-76.0, -61.5, -30.0, 20.0, 38.0, 60.0)
    }
    fb_leg = sec_props([s for s in slice_plane(meshes["fb"], (0, 0, 49.0), (0, 0, 1), (1, 0, 0), (0, 1, 0)) if s[0][0] > 0 and s[1][0] > 0])
    fb_ft  = sec_props(slice_plane(meshes["fb"], (17.5, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)))
    nm_45  = sec_props(slice_plane(meshes["nm"], (0, 0, 45.0), (0, 0, 1), (1, 0, 0), (0, 1, 0)))
    nm_54  = sec_props(slice_plane(meshes["nm"], (0, 0, 54.0), (0, 0, 1), (1, 0, 0), (0, 1, 0)))
    nm_fl  = sec_props(slice_plane(meshes["nm"], (0, -90.0, 0), (0, 1, 0), (1, 0, 0), (0, 0, 1)))
    ra_sp  = sec_props(slice_plane(meshes["ra"], (0, 0, 54.0), (0, 0, 1), (1, 0, 0), (0, 1, 0)))
    ra_fl  = sec_props(slice_plane(meshes["ra"], (0, 92.0, 0), (0, 1, 0), (1, 0, 0), (0, 0, 1)))
    ra_up  = sec_props(slice_plane(meshes["ra"], (0, 0, 39.1), (0, 0, 1), (1, 0, 0), (0, 1, 0)))

    nodes = [
        (-94.0, 54.4), (-102.0, 65.8), (-105.2, 74.8), (-103.0, 84.0), (-83.0, 89.5),
        (-83.0, 94.3), (-61.5, 94.3), (-61.5, 89.5), (-59.0, 57.44), (-50.0, 94.3),
        (0.0, 94.3), (38.0, 94.3), (60.0, 94.3), (83.7, 94.3), (83.7, 89.5),
        (97.5, 84.0), (100.5, 74.8), (97.7, 54.1),
    ]
    elems = [
        (0, 1, E_PERP, nm_45["A"],         nm_45["Iuu"],          "nm_heel_45"),
        (1, 2, E_PERP, nm_54["A"],         nm_54["Iuu"],          "nm_45_54"),
        (2, 3, E_PERP, nm_54["A"],         nm_54["Iuu"],          "nm_54_knee"),
        (3, 4, E_PAR,  nm_fl["A"],         nm_fl["Iuu"],          "nm_flange"),
        (5, 6, E_PAR,  deck_sec[-76.0]["A"], deck_sec[-76.0]["Iuu"], "dk_front"),
        (6, 9, E_PAR,  deck_sec[-61.5]["A"], deck_sec[-61.5]["Iuu"], "dk_fb_stop"),
        (9, 10, E_PAR, deck_sec[-30.0]["A"], deck_sec[-30.0]["Iuu"], "dk_fwin"),
        (10, 11, E_PAR, deck_sec[20.0]["A"], deck_sec[20.0]["Iuu"],  "dk_mwin"),
        (11, 12, E_PAR, deck_sec[38.0]["A"], deck_sec[38.0]["Iuu"],  "dk_lock"),
        (12, 13, E_PAR, deck_sec[60.0]["A"], deck_sec[60.0]["Iuu"],  "dk_rwin"),
        (14, 15, E_PERP, ra_fl["A"],       ra_fl["Iuu"],          "ra_flange"),
        (15, 16, E_PAR,  ra_sp["A"],       ra_sp["Iuu"],          "ra_spine"),
        (16, 17, E_PAR,  ra_up["A"],       ra_up["Iuu"],          "ra_heel"),
        (7, 8, E_PAR,  2 * fb_leg["A"],    2 * fb_leg["Iuu"],     "fb_legs"),
    ]

    def run_sag(Fy_cg, Fz_cg):
        ndof = len(nodes) * 3
        K = np.zeros((ndof, ndof))
        for n0, n1, E, A, I, _ in elems:
            Ke, _, _ = frame2d_K(*nodes[n0], *nodes[n1], E, A, I)
            dofs = [3 * n0, 3 * n0 + 1, 3 * n0 + 2, 3 * n1, 3 * n1 + 1, 3 * n1 + 2]
            K[np.ix_(dofs, dofs)] += Ke

        def cpl(a, b, ky, kz, kth):
            for off, kv in [(0, ky), (1, kz), (2, kth)]:
                i, j = 3 * a + off, 3 * b + off
                K[i, i] += kv; K[j, j] += kv; K[i, j] -= kv; K[j, i] -= kv

        cpl(4, 5, 40000.0, 50000.0, 80000.0)
        cpl(6, 7, 1.0, 50000.0, 15000.0)
        cpl(13, 14, 40000.0, 50000.0, 150000.0)
        for nid, (ky, kz, kth) in [
            (0, (6000.0, 5000.0, 175000.0)),
            (8, (1500.0, 1500.0, 50000.0)),
            (17, (6000.0, 5000.0, 195000.0)),
        ]:
            K[3 * nid, 3 * nid] += ky
            K[3 * nid + 1, 3 * nid + 1] += kz
            K[3 * nid + 2, 3 * nid + 2] += kth

        Fvec = np.zeros(ndof)
        M_pitch = -Fy_cg * (126.5 - 94.3)
        F_cpl = M_pitch / 88.0
        Fvec[3 * 10 + 1] += Fz_cg
        Fvec[3 * 9 + 1] -= F_cpl
        Fvec[3 * 11 + 1] += F_cpl
        if Fy_cg <= 0:
            Fvec[3 * 9 + 0] += Fy_cg
        else:
            Fvec[3 * 11 + 0] += Fy_cg

        u = np.linalg.solve(K, Fvec)
        rxn = {
            "nm": (6000 * u[0], 5000 * u[1], 175000 * u[2]),
            "fb": (1500 * u[24], 1500 * u[25], 50000 * u[26]),
            "ra": (6000 * u[51], 5000 * u[52], 195000 * u[53]),
        }
        el = {}
        for n0, n1, E, A, I, name in elems:
            _, kl, T = frame2d_K(*nodes[n0], *nodes[n1], E, A, I)
            ue = np.array([u[3 * n0], u[3 * n0 + 1], u[3 * n0 + 2], u[3 * n1], u[3 * n1 + 1], u[3 * n1 + 2]])
            fl = kl @ (T @ ue)
            el[name] = {"M0": fl[2], "M1": fl[5]}

        M_nm45 = max(abs(el["nm_heel_45"]["M1"]), abs(el["nm_45_54"]["M0"]))
        M_nm54 = max(abs(el["nm_45_54"]["M1"]), abs(el["nm_54_knee"]["M1"]))
        sig_nm45 = M_nm45 / nm_45["Zuu"] + abs(rxn["nm"][1]) / nm_45["A"]
        sig_nm54 = M_nm54 / nm_54["Zuu"] + abs(rxn["nm"][1]) / nm_54["A"]
        M_ra_fl = max(abs(el["ra_flange"]["M0"]), abs(el["ra_flange"]["M1"]))
        sig_ra_fl = M_ra_fl / ra_fl["Zuu"]
        M_ra_sp = max(abs(el["ra_spine"]["M0"]), abs(el["ra_spine"]["M1"]))
        sig_ra_sp = M_ra_sp / ra_sp["Zuu"] + abs(rxn["ra"][1]) / ra_sp["A"]

        Fy0, _, M0 = rxn["nm"]
        T_m26_f = max(0.0, (-Fy0) / 4.0 + abs(M0) / (2.0 * 11.00))
        Fy17, _, M17 = rxn["ra"]
        T_m26_r = max(0.0, (+Fy17) / 4.0 + abs(M17) / (2.0 * 11.56))

        s_deck_max = max(
            max(abs(el["dk_front"]["M1"]), abs(el["dk_fb_stop"]["M0"])) / deck_sec[-61.5]["Zuu"],
            max(abs(el["dk_fwin"]["M1"]), abs(el["dk_mwin"]["M0"])) / deck_sec[20.0]["Zuu"],
            max(abs(el["dk_mwin"]["M1"]), abs(el["dk_lock"]["M0"])) / deck_sec[38.0]["Zuu"],
            max(abs(el["dk_lock"]["M1"]), abs(el["dk_rwin"]["M0"])) / deck_sec[60.0]["Zuu"],
        )
        return {
            "rxn": rxn, "dz0": u[31],
            "sig_nm45": sig_nm45, "sig_nm54": sig_nm54,
            "sig_ra_fl": sig_ra_fl, "sig_ra_sp": sig_ra_sp,
            "T_m26_f": T_m26_f, "T_m26_r": T_m26_r,
            "s_deck_max": s_deck_max,
        }

    def run_lateral(Fx, z_app):
        kx_fb, kx_nm, kx_ra = 1400.0, 1100.0, 1000.0
        kxt = kx_fb + kx_nm + kx_ra
        Fx_fb, Fx_nm, Fx_ra = Fx * kx_fb / kxt, Fx * kx_nm / kxt, Fx * kx_ra / kxt
        K_t_f = G_MOD * 5800.0 / 61.5
        K_t_r = G_MOD * 5600.0 / 97.7
        K_roll_fb = 2 * 750.0 * 21.0 ** 2
        K_roll_nm = 1.0 / (1.0 / (2 * 1250 * (7.0 ** 2 + 13.6 ** 2)) + 1.0 / (E_PERP * nm_54["Ivv"] / 30.0))
        K_roll_ra = 1.0 / (1.0 / (2 * 1250 * (7.32 ** 2 + 13.7 ** 2)) + 1.0 / (E_PAR * ra_sp["Ivv"] / 30.0))
        K_f_tot = 1.0 / (1.0 / K_t_f + 1.0 / (K_roll_fb + K_roll_nm))
        K_r_tot = 1.0 / (1.0 / K_t_r + 1.0 / K_roll_ra)
        frac_f = K_f_tot / (K_f_tot + K_r_tot)
        frac_r = 1.0 - frac_f
        w_fb = K_roll_fb / (K_roll_fb + K_roll_nm)
        w_nm = 1.0 - w_fb
        M_deck = Fx * (z_app - 94.3)
        M_base_fb = M_deck * frac_f * w_fb + Fx_fb * (94.3 - 47.44)
        M_base_nm = M_deck * frac_f * w_nm + Fx_nm * (94.3 - 54.40)
        M_base_ra = M_deck * frac_r + Fx_ra * (94.3 - 54.10)
        F_stud_z = M_base_fb / 42.0
        M_lat_nm45 = 0.5 * (M_deck * frac_f * w_nm) + Fx_nm * 15.0
        M_lat_nm54 = 0.5 * (M_deck * frac_f * w_nm) + Fx_nm * 10.0
        sig_nm45_lat = M_lat_nm45 / nm_45["Zvv"]
        sig_nm54_lat = M_lat_nm54 / nm_54["Zvv"]
        sig_ra_lat = (0.5 * (M_deck * frac_r) + Fx_ra * 15.0) / ra_sp["Zvv"]
        dFz_nm = M_base_nm * 13.6 / (2 * (7.0 ** 2 + 13.6 ** 2))
        dFz_ra = M_base_ra * 13.7 / (2 * (7.32 ** 2 + 13.7 ** 2))
        return {
            "F_stud_z": F_stud_z, "sig_nm45_lat": sig_nm45_lat,
            "sig_nm54_lat": sig_nm54_lat, "sig_ra_lat": sig_ra_lat,
            "dFz_nm": dFz_nm, "dFz_ra": dFz_ra,
        }

    # Evaluate the 6 design cases
    design_cases = [
        ("Vert.\n80 N",      0.0,  -80.0,  0.0, 126.5, False),
        ("Land\nfwd+X",    -30.0,  -80.0, 30.0, 126.5, False),
        ("Land\nrear+X",    30.0,  -80.0, 30.0, 126.5, False),
        ("Roll-\nover",      0.0,  -40.0, 40.0, 102.5, False),
        ("5 g fat.\nfwd",  -15.0,  -50.0, 15.0, 126.5, True),
        ("5 g fat.\nrear",  15.0,  -50.0, 15.0, 126.5, True),
    ]

    util = {"deck": [], "ra": [], "nm": [], "fb": []}
    for lbl, fy, fz, fx, zapp, fat in design_cases:
        s = run_sag(fy, fz)
        l = run_lateral(fx, zapp)
        lpar = SIG_PAR / 2.0 if fat else SIG_PAR
        lper = SIG_PERP / 2.0 if fat else SIG_PERP

        u_deck = 100.0 * s["s_deck_max"] / lpar
        s_nm = max(s["sig_nm45"] + l["sig_nm45_lat"], s["sig_nm54"] + l["sig_nm54_lat"])
        u_nm = 100.0 * s_nm / lper
        u_ra = 100.0 * max((s["sig_ra_sp"] + l["sig_ra_lat"]) / lpar, s["sig_ra_fl"] / lper)
        F_st_t = max(0.0, l["F_stud_z"] + s["rxn"]["fb"][1] / 2.0)
        F_st_c = abs(s["rxn"]["fb"][1] / 2.0 - l["F_stud_z"])
        s_fb = max(F_st_t * 3.5 / fb_ft["Zuu"], 0.5 * F_st_c * 3.5 / fb_ft["Zuu"])
        u_fb = 100.0 * s_fb / lpar

        util["deck"].append(u_deck)
        util["ra"].append(u_ra)
        util["nm"].append(u_nm)
        util["fb"].append(u_fb)
        print(f"{lbl.replace(chr(10),' '):20s}: Deck={u_deck:4.1f}% (SF {100/u_deck:4.2f}) | "
              f"RearArch={u_ra:4.1f}% (SF {100/u_ra:4.2f}) | NoseMt={u_nm:4.1f}% (SF {100/u_nm:4.2f}) | "
              f"FrontBr={u_fb:4.1f}% (SF {100/u_fb:4.2f})")

    # Evaluate the 3 crash cases (10 g = 100 N + 10 N down)
    sf = run_sag(-100.0, -10.0)
    sr = run_sag(+100.0, -10.0)
    ss = run_sag(0.0, -10.0)
    ls = run_lateral(100.0, 126.5)

    F_st10 = max(0.0, ls["F_stud_z"] + ss["rxn"]["fb"][1] / 2.0)
    s_ft10 = F_st10 * 3.5 / fb_ft["Zuu"]

    crash_items = [
        # (group, label, g_nom, g_low_optional, is_car_hw)
        ("Frontal", "Front M2.6 screws",   10.0 * 100.0 / sf["T_m26_f"], 10.0 * 75.0 / sf["T_m26_f"], True),
        ("Frontal", "Z1-103 neck (Z)",     10.0 * SIG_PERP / max(sf["sig_nm45"], sf["sig_nm54"]), None, False),
        ("Frontal", "Z1-104 spine",        10.0 * SIG_PAR / sf["sig_ra_sp"], None, False),
        ("Rear",    "Rear M2.6 screws",    10.0 * 100.0 / sr["T_m26_r"], 10.0 * 75.0 / sr["T_m26_r"], True),
        ("Rear",    "Z1-103 neck (Z)",     10.0 * SIG_PERP / max(sr["sig_nm45"], sr["sig_nm54"]), None, False),
        ("Rear",    "Z1-104 spine",        10.0 * SIG_PAR / sr["sig_ra_sp"], None, False),
        ("Side",    "Z1-102 5 mm foot",    10.0 * SIG_PAR / s_ft10, None, False),
        ("Side",    "Chassis floor",       10.0 * 250.0 / F_st10, None, True),
        ("Side",    "Diff boss shear",     10.0 * 280.0 / max(ls["dFz_nm"], ls["dFz_ra"]), None, True),
    ]
    print("\n10 g Crash Capacities:")
    for g, nm, val, lo, hw in crash_items:
        lo_s = f" (75 N: {lo:.1f} g)" if lo else ""
        print(f"  [{g:7s}] {nm:26s}: {val:5.1f} g{lo_s}")

    return [c[0] for c in design_cases], util, crash_items


def main():
    apply_style()
    case_labels, util, crash_items = solve_car_kit()

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(7.7, 4.05),
        gridspec_kw={"width_ratios": [1.12, 1.05], "wspace": 0.45},
    )

    # --- Left panel: Peak stress utilization across 6 load cases ---
    x = np.arange(len(case_labels))
    w = 0.19
    series = [
        ("deck", "Z1-101 Deck",         BLACK,      -1.5 * w),
        ("ra",   "Z1-104 Rear Arch",    "#585858",  -0.5 * w),
        ("nm",   "Z1-103 Nose Mount",   "#9e9e9e",  +0.5 * w),
        ("fb",   "Z1-102 Front Bridge", "#dedede",  +1.5 * w),
    ]
    for key, lbl, col, off in series:
        ax1.bar(x + off, util[key], width=w, color=col, edgecolor=BLACK, lw=0.45, label=lbl)

    ax1.axhline(50.0, color=RED_MUTED, lw=1.05, ls="--", zorder=4)
    ax1.text(5.45, 51.2, "SF = 2.0 limit (50%)", ha="right", va="bottom",
             fontsize=7.0, color=RED_MUTED)

    peak_x = 5 - 0.5 * w
    peak_y = util["ra"][5]
    ax1.annotate(
        f"Peak: {peak_y:.1f}%\n(SF {100/peak_y:.2f})",
        xy=(peak_x, peak_y + 0.6),
        xytext=(3.75, 38.5),
        ha="center", va="bottom", fontsize=7.0, color=BLACK,
        arrowprops=dict(arrowstyle="->", color=BLACK, lw=0.75, shrinkA=1, shrinkB=2),
    )

    ax1.set_xticks(x)
    ax1.set_xticklabels(case_labels, fontsize=7.2)
    ax1.set_ylim(0, 66)
    ax1.set_xlim(-0.55, 5.55)
    ax1.set_ylabel(r"Stress utilization, $\sigma / \sigma_{\mathrm{allow}}$ (%)")
    ax1.set_title("Static & 5 g fatigue utilization")
    ax1.grid(axis="x", visible=False)
    ax1.grid(axis="y", color="#dcdcdc", lw=0.5)
    ax1.legend(loc="upper left", ncol=2, fontsize=6.6, columnspacing=0.9,
               handlelength=1.4, framealpha=0.96)

    # --- Right panel: 10 g crash failure sequence (Frontal / Rear / Side) ---
    y_pos = []
    curr = 0.0
    prev_grp = None
    grp_spans = {}
    for grp, nm, val, lo, hw in crash_items:
        if prev_grp is not None and grp != prev_grp:
            curr += 0.70
        y_pos.append(curr)
        grp_spans.setdefault(grp, []).append(curr)
        curr += 1.0
        prev_grp = grp
    y_pos = np.array(y_pos)

    for yp, (grp, nm, val, lo, hw) in zip(y_pos, crash_items):
        col = "#d8d8d8" if hw else "#333333"
        hatch = "///" if hw else None
        ax2.barh(yp, val, height=0.60, color=col, edgecolor=BLACK, lw=0.55, hatch=hatch)
        if lo is not None:
            ax2.plot([lo, val], [yp, yp], color=BLACK, lw=1.3, zorder=5)
            ax2.plot(lo, yp, "|", ms=6.5, color=BLACK, mew=1.2, zorder=6)
            ax2.text(val + 1.1, yp, f"{lo:.1f}–{val:.1f} g",
                     va="center", ha="left", fontsize=6.8, color=BLACK)
        else:
            ax2.text(val + 1.1, yp, f"{val:.1f} g",
                     va="center", ha="left", fontsize=6.8, color=BLACK)

    for g1, g2 in [("Frontal", "Rear"), ("Rear", "Side")]:
        y_div = 0.5 * (max(grp_spans[g1]) + min(grp_spans[g2]))
        ax2.axhline(y_div, color=MID_GREY, lw=0.6, ls="--")

    ax2.axvline(10.0, color=RED_MUTED, lw=1.05, ls="--", zorder=4)
    ax2.text(11.0, -0.88, "10 g survival req.", ha="left", va="center",
             fontsize=6.9, color=RED_MUTED)

    for grp, ys in grp_spans.items():
        ax2.text(55.5, ys[0], grp, ha="right", va="center",
                 fontsize=7.1, color=DARK_GREY, style="italic")

    from matplotlib.patches import Patch
    handles = [
        Patch(facecolor="#333333", edgecolor=BLACK, lw=0.55, label="Printed PETG-CF"),
        Patch(facecolor="#d8d8d8", edgecolor=BLACK, lw=0.55, hatch="///", label="Car screw / chassis"),
    ]
    ax2.legend(handles=handles, loc="lower center", ncol=2, fontsize=6.5,
               columnspacing=0.9, handlelength=1.4, framealpha=0.96)

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([c[1] for c in crash_items], fontsize=7.2)
    ax2.set_xlim(0, 57)
    ax2.set_ylim(y_pos[-1] + 2.05, -1.45)
    ax2.set_xlabel("Modeled crash load to failure (g)")
    ax2.set_title("10 g crash capacity by direction")
    ax2.grid(axis="y", visible=False)
    ax2.grid(axis="x", color="#dcdcdc", lw=0.5)

    save_fig(fig, OUT_DIR, "car_kit_structural_loads")


if __name__ == "__main__":
    main()
