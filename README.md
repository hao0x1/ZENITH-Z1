# ZENITH Z1

A 5-inch drone and a 1/14 RC car that drive and fly as one. Two screws and they come apart.

<p align="center"><img src="photos/liftoff.webp" width="100%" alt="ZENITH Z1 lifting off with the car attached"></p>

I took a SpeedyBee Mario 5 drone and a WLtoys 144016 buggy and designed a 3D-printed frame that joins them. The drone slides into a channel on top of the car. Together they drive, take off and land, and without the car the drone flies by itself. One radio controls both.

It first flew with the car on 21 December 2026: four flights, up to about 2 m high, the longest 27 seconds.

<p align="center">
<img src="photos/19_in_the_air.jpg" width="49%" alt="In the air with the car">
<img src="photos/28_assembled.jpg" width="49%" alt="Drone and car joined on the bench">
</p>

<p align="center"><img src="photos/drive.webp" width="80%" alt="Driving with the drone on top"></p>

## How it works

<p align="center"><img src="cad/renders/car-and-drone.png" width="62%" alt="CAD model, my parts in orange"> <img src="cad/renders/exploded.png" width="35%" alt="Exploded view"></p>

*My parts in orange. The battery tray in the middle is new and not printed yet.*

- **Frame.** Three printed brackets bolt to the car's own screw holes and hold a deck with a dovetail channel. The drone has the matching rail underneath. Nothing on the car is drilled.
- **One radio.** A RadioMaster Pocket controls both. One switch picks FLY or DRIVE, and the motors can't be armed in DRIVE.
- **Flight controller.** ArduPilot 4.7.2 on a SpeedyBee F405 V4. The standard build for this board can't use a camera sensor to hold its position, so this is a custom build with that turned on.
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

*The longest flight with the car, 27 seconds in the air. The motors sit around the middle of their range, and the current stays well under what the battery is rated for.*

## Problems along the way

- The early designs grew to 57 custom metal pieces. I dropped them for a slide that my own 3D printer can make.
- The first frame didn't fit. One bracket sat 2 mm too high and the round holes had no room to adjust, so I changed them to slots.
- The flight controller wouldn't take new firmware. The GPS started sending data at power-on and kept the bootloader busy, so I silenced it with one command and flashed.
- One motor burnt on the bench, most likely because the ESC kept losing the DShot600 motor signal. Changing to DShot300 stopped that.
- The compass read about double in a hover, because it sits right next to the battery wires. I turned it off, and the heading comes from GPS for now.
- The car does wheelies with the battery on top, so I designed a tray that puts it between the wheels.

<p align="center">
<img src="photos/09_bracket_hole_check.jpg" height="215" alt="Checking the bracket holes with a ruler">
<img src="photos/23_burnt_front_right_motor.jpg" height="215" alt="The burnt motor, circled in red">
<img src="photos/27_gps_compass_next_to_fc.jpg" height="215" alt="GPS and compass next to the flight controller">
</p>

*Checking the bracket holes, the burnt motor, and the compass next to the battery wires.*

<p align="center"><img src="photos/30_graph_compass.png" width="70%" alt="Compass reading against battery current, rising in a straight line"></p>

*Why the compass is off. The more current the battery gives, the more the reading climbs away from the green line, where it should stay.*

The whole story, day by day, is in the [build log](docs/build-log.md). The drawings, wiring and numbers are in the [design notes (PDF)](docs/ZENITH-Z1.pdf).

## Files

- [`cad/`](cad) – Fusion 360 file and STEP
- [`stl/`](stl) – parts ready to print: `car`, `drone` and the new `battery-tray`
- [`firmware/`](firmware) – my ArduPilot build, the settings I fly with, and two Python tools
- [`docs/`](docs) – build log and design notes
- [`photos/`](photos)
- [`old-versions/`](old-versions) – the first designs, the kit for a different car, and a frame I threw out

The car parts print without supports and use plain M3 nuts. Print settings and screws are in the design notes.

## Further improvements

- Print the battery tray. It should bring the centre of gravity down by about 18 mm.
- Put the GPS and compass on a mast, away from the battery wires.
- Fly with the camera position sensor (MicoVIO), so it can hold its place without GPS. Mine is going back for repair.
- Soften the throttle on the car, so it lifts its nose less.

## Credits

The Mario 5 scan in the CAD is by PrintedForFun (CC BY-NC). Parts of the car model come from ETechLabs (gearbox, CC BY) and Alexandre M. (front shock tower, CC BY-NC). The A959 car in the old pictures is a model by Filip Johansson ([GrabCAD](https://grabcad.com/library/wltoys-a959-vortex-1)), and the small axles in version 2 are from an SCX24 model by bmc3d ([Cults](https://cults3d.com/en/3d-model/gadget/scx24-mockup)). The firmware is [ArduPilot](https://ardupilot.org) (GPL-3.0). My files are CC BY-NC and the code is MIT, see [LICENSE](LICENSE.md).

Zhihao Wu, 2026
