# ZENITH Z1

A 5-inch FPV drone that carries its own car.

![ZENITH Z1, flying-car configuration](renders/01_hero_iso.png)

The drone (SpeedyBee Mario 5 DC) slides onto a 3D-printed kit bolted to a stock WLtoys 144016 1/14 buggy, and two screws lock it down. From there it can:
- drive like a normal RC car;
- take off with the whole buggy hanging underneath;
- land and drive away.

Pull the two screws and slide the drone off the back, and it flies alone. In both modes a MicoAir MicoVIO camera/ToF sensor is designed to hold position without GPS. The flight controller runs a custom ArduPilot 4.7.2 build, and one RadioMaster Pocket drives both the drone and the car.

The full write-up is in **[docs/ZENITH-Z1.pdf](docs/ZENITH-Z1.pdf)**. It covers:
- design iterations, clearance and load checks;
- electronics and the MTF-02P debugging detour;
- wiring, controls, setup and flight plan.

## Status (December 2026)

- **Done:**
  - MicoVIO updated to firmware 1.0.13 and bench-tested (tracking quality 58–83/100);
  - drone soldered: MicoVIO on UART6, GPS on UART3, MTF-02P removed;
  - car stripped to the chassis, QuicRun WP-1625 fitted with an XT30;
  - first PLA fit check on the real car. The deck didn't go on: the front bridge sits about 2 mm high and the round deck holes left no room for print error. The drone's TPU guards also dragged on the deck. Version 1.1 of the deck, front bridge and drone rail fixes all three (see "First fit on the real car" in the PDF).
  - car electronics in: JX 3-wire servo, ER3C-i receiver bound to the Pocket, purple threaded oil shocks. The car drives.
  - ArduPilot 4.7.2 flashed and bench parameters written; GPS (M10) gets a 3D fix on the bench.
  - radio set up with one FLY/DRIVE switch; ESC re-arm loop fixed with DShot300; first hovers and gain changes for a very light hover;
  - first flying-car hops on 21 December: 1.91 kg lifted at about 23 A in hover (see the build log).
- **Next:** MicoVIO back from repair for position hold near the ground, a compass mast for GPS hold up high, and a lower battery position so the car wheelies less.
- **Day-by-day record** of what broke and how it got fixed: [docs/BUILD-LOG.md](docs/BUILD-LOG.md).

## Repository

| Folder | Contents |
|---|---|
| `docs/` | `ZENITH-Z1.pdf` and its LaTeX source (`src/`) and figures, plus `BUILD-LOG.md` (problems and fixes, in order). The plots are made by the scripts in `figures/plots/scripts/`. |
| `cad/` | `ZENITH-Z1.f3d` (full Fusion 360 design) and `ZENITH-Z1-assembly.step` |
| `print-files/car-kit/` | Z1-101 to Z1-107, oriented for printing, no supports |
| `print-files/drone-side/` | Drone rail, belly dock, landing pad, sensor pod and cap, rail fit gauges, preload clips |
| `firmware/` | Custom ArduPilot Copter 4.7.2 build for the SpeedyBee F405 V4 (visual odometry enabled), the bench parameter file, and two small Python tools: a parameter writer that checks every name against the live FC, and a listen-only MicoVIO health check |
| `renders/` | CAD renders of the assembly and every printed part |
| `photos/` | Build photos: the stock car, soldering, the first fit check, weighing, the belly dock, the first flying-car hops |
| `history/` | Earlier versions: the first kit for a WLtoys A959, and the rejected first try on the 144016 |

## Parts

| Part no. | Name | Notes |
|---|---|---|
| Z1-101 | Deck | Twin-girder deck with the dovetail channel, ±3 mm slots at every screw |
| Z1-102 | Front Bridge | On two brass standoffs over the X-plate steering posts |
| Z1-103 | Nose Mount | Front shock tower, 4 stock screw holes |
| Z1-104 | Rear Arch | Rear shock tower, 4 stock screw holes |
| Z1-105 | Span Shim | 0.5 / 1.0 / 1.5 / 2.0 mm, takes up tower-span variation |
| Z1-106 | Tail Dock | Holds the sensor pod behind the car |
| Z1-107 | Deck Shim | 0.5 / 1.0 / 1.5 / 2.0 mm slotted shims, level the deck on the three brackets |
| Z1-201 | Drone Rail | Dovetail rail under the drone, 0.15 mm per side, 13.5 mm tall so the drone clears the deck |
| Z1-202 | Belly Dock | Sensor dock for drone-only flights |
| Z1-203 | Landing Pad | Flat diamond pad, outside the prop circles |
| Z1-301 | Sensor Pod | Rigid MicoVIO housing |
| Z1-302 | Pod Cap | |
| Z1-401 | Rail Fit Gauge | 0.10 / 0.15 / 0.20 mm test slices |
| Z1-402 | Preload Clips | 2 / 3 / 4 mm, optional |

The kit is designed and load-checked for PETG-CF. All car-kit parts print flat with no supports. Captive M3 nuts are used throughout, so no heat-set inserts are needed.

## Credits

- The Mario 5 reference mesh used in the CAD and renders is a 3D scan by PrintedForFun (CC BY-NC).
- The 144016 reference model was built using:
  - ETechLabs' gearbox 1254 model;
  - Alexandre M.'s front tower 2711 STL;
  - the WLtoys 144010 exploded view.
- RadioMaster Pocket photo in the docs: RadioMaster.
- SpeedyBee, WLtoys, DJI, RadioMaster, MicoAir, Hobbywing and ArduPilot are trademarks of their owners.

Zhihao Wu, 2026
