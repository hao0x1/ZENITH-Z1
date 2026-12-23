# ZENITH Z1

A 5-inch drone and a 1/14 RC car that drive and fly as one:

<p align="center"><img src="photos/liftoff.webp" width="100%" alt="ZENITH Z1 lifting off with the car attached"></p>

A SpeedyBee Mario 5 drone slides into a printed frame on a WLtoys 144016 buggy. Together they drive, take off and land. Without the car, the drone flies alone. One radio controls both.

It first flew with the car on 21 December 2026: four flights, up to about 2 m high (it can theoretically go even higher, it was just super windy), the longest 27 seconds.

<p align="center">
<img src="photos/19_in_the_air.jpg" width="49%" alt="In the air with the car">
<img src="photos/28_assembled.jpg" width="49%" alt="Drone and car joined on the bench">
</p>

<p align="center"><img src="photos/drive.webp" width="80%" alt="Driving with the drone on top"></p>

## How it works

<p align="center"><img src="cad/renders/car-and-drone.png" width="62%" alt="CAD model, custom parts in orange"> <img src="cad/renders/exploded.png" width="35%" alt="Exploded view"></p>

*Custom parts in orange. The battery tray in the middle is the next part to print.*

- **Frame.** Three printed brackets bolt to the car's own screw holes and hold a deck with a dovetail channel. The drone has the matching rail underneath. Nothing on the car is drilled.
- **One radio.** A RadioMaster Pocket controls both. One switch selects FLY or DRIVE, and arming is blocked in DRIVE.
- **Flight controller.** ArduPilot 4.7.2 on a SpeedyBee F405 V4. It is a custom build with camera positioning, which the standard build for this board leaves out.
- **Car electronics.** Hobbywing QuicRun WP-1625 ESC, JX PDI-1181MG servo and a RadioMaster ER3C-i receiver in place of the stock board.

<p align="center">
<img src="photos/12_car_on_scale_0955g.jpg" width="49%" alt="The car with the printed frame on a scale">
<img src="photos/13_drone_on_scale_0990g.jpg" width="49%" alt="The drone on a scale">
</p>

| 21 December | |
|---|---|
| Car with the frame | 0.955 kg |
| Drone with a 2600 mAh pack | 0.990 kg |
| Together in the flights (5000 mAh pack, no belly dock) | about 1.91 kg |
| Hover current with the car | 23 A |
| Peak current | 51 A |
| Highest motor output | 78 % |

<p align="center"><img src="photos/29_graph_longest_flight.png" width="70%" alt="Motor output and battery current during the longest flight with the car"></p>

## Problems and fixes

| Problem | Cause | Fix |
|---|---|---|
| Early designs too complicated | 57 custom metal parts | One printed slide, two screws |
| Frame didn't fit the car | Bracket 2 mm too high, no room for print error | Lower bracket, slots instead of round holes |
| Flight controller refused new firmware | GPS data kept the bootloader busy | Silence the GPS with one command, then flash |
| Motor burnt on the bench | ESC losing the DShot600 signal (most likely) | DShot300 |
| Compass reads about double in a hover | Mounted next to the battery wires | Heading from GPS, mast planned |
| Front wheels lift under acceleration | Battery on top of the drone | Battery tray between the wheels, in progress |

<p align="center">
<img src="photos/09_bracket_hole_check.jpg" height="215" alt="Checking the bracket holes with a ruler">
<img src="photos/23_burnt_front_right_motor.jpg" height="215" alt="The burnt motor">
<img src="photos/27_gps_compass_next_to_fc.jpg" height="215" alt="GPS and compass next to the flight controller">
</p>

<p align="center"><img src="photos/30_graph_compass.png" width="70%" alt="Compass reading against battery current, rising in a straight line"></p>

Day-by-day notes are in the [build log](docs/build-log.md). Drawings, wiring and calculations are in the [design notes (PDF)](docs/ZENITH-Z1.pdf).

## Files

- [`cad/`](cad) – Fusion 360 file and STEP
- [`stl/`](stl) – parts ready to print: `car`, `drone` and the new `battery-tray`
- [`firmware/`](firmware) – the ArduPilot build, flight settings and two Python tools
- [`docs/`](docs) – build log and design notes
- [`photos/`](photos)
- [`old-versions/`](old-versions) – V2 to V6, the A959 kit, and the first 144016 frame

The car parts print without supports and use plain M3 nuts. Print settings and screw sizes are in the design notes.

## Further improvements

- Print and test the battery tray (calculated 18 mm drop in the centre of gravity).
- Move the GPS and compass to a mast, away from the battery wires.
- Hold position without GPS, using the MicoVIO camera sensor (going back for repair).
- Soften the car's throttle curve.

## Credits

The Mario 5 scan in the CAD is by PrintedForFun (CC BY-NC). Parts of the car model come from ETechLabs (gearbox, CC BY) and Alexandre M. (front shock tower, CC BY-NC). The A959 car in the old pictures is a model by Filip Johansson ([GrabCAD](https://grabcad.com/library/wltoys-a959-vortex-1)), and the small axles in version 2 are from an SCX24 model by bmc3d ([Cults](https://cults3d.com/en/3d-model/gadget/scx24-mockup)). The firmware is [ArduPilot](https://ardupilot.org) (GPL-3.0). My files are CC BY-NC and the code is MIT, see [LICENSE](LICENSE.md).

Zhihao Wu, 2026
