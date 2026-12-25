# ZENITH Z1

A 5-inch drone and a 1/14 RC car that drive and fly as one. It runs ArduPilot, and the goal is autonomous flight.

<p align="center"><img src="photos/liftoff.webp" width="100%" alt="ZENITH Z1 lifting off with the car attached"></p>

I built it from a SpeedyBee Mario 5 drone and a WLtoys 144016 car. The drone slides into a 3D-printed frame on the car. Together they drive, take off and land, and one radio controls both.

I first flew it with the car on 21 December 2026, in the wind: four flights, up to about 2 m high, the longest 27 seconds. The motors peaked at 78% output, so there was always thrust left to keep it level. Without the car, the drone has hovered for about 4 minutes and reached 14 m/s.

<p align="center">
<img src="photos/19_in_the_air.jpg" width="49%" alt="In the air with the car">
<img src="photos/28_assembled.jpg" width="49%" alt="Drone and car joined on the bench">
</p>

<p align="center"><img src="photos/drive.webp" width="80%" alt="Driving with the drone on top"></p>

## How it works

<p align="center"><img src="cad/renders/car-and-drone.png" width="62%" alt="CAD model with the battery on top of the drone"> <img src="cad/renders/exploded.png" width="35%" alt="Exploded view"></p>

*Custom parts in orange*

- **Frame.** 3D-printed and modelled in Fusion 360 around the car's own mounting points, with no drilling. A dovetail rail joins the drone to the car.
- **Autopilot.** ArduPilot 4.7.2 on a SpeedyBee F405 V4, in a custom build with camera positioning.
- **Two flight setups.** With the car, the drone weighs about twice as much. That setup has higher roll, pitch and yaw gains and a 20° tilt limit.
- **One radio.** A switch changes between DRIVE and FLY. The drone can't be armed in DRIVE.
- **Car.** A separate motor controller, steering servo and receiver replace the stock board.

| 21 December | |
|---|---|
| Car with the frame | 0.955 kg |
| Drone with a 2600 mAh pack and the belly dock | 0.990 kg |
| Together in the flights (5000 mAh pack, no belly dock) | about 1.91 kg |
| Hover current with the car | 23 A |
| Peak current | 51 A |

<p align="center"><img src="photos/29_graph_longest_flight.png" width="70%" alt="Motor output and battery current during the longest flight with the car"></p>

*Longest flight with the car. The 51 A peak came in the flight after it.*

## Build one

The print files are on [MakerWorld](https://makerworld.com/en/models/3904654-zenith-z1-flying-rc-car-5-inch-fpv-drone-frame): five plates in PLA, 8 to 10 hours depending on the printer, 256 g, set up with supports and print settings. The page also has the full parts list with exact sizes, the screws and the assembly steps.

You need a SpeedyBee Mario 5 and a WLtoys 144016. The MicoVIO camera sensor is optional, and ZENITH drives and flies without it.

## Flight software

FPV drones usually run Betaflight, which is built around manual flying and doesn't support a camera that tracks position. ZENITH runs ArduPilot, which does, and which can hold a position, follow a route and land by itself.

The standard ArduPilot for this board leaves out camera positioning to fit in 1 MB. The custom build adds visual odometry, external navigation and a distance sensor over MAVLink, ready for the MicoVIO camera sensor.

ArduPilot combines the gyro, accelerometer, GPS and barometer into one estimate of height, position and heading. It is set to land by itself if the radio signal drops, the battery runs low or the drone passes its height limit.

### Height in wind

The drone flew into the ground twice in height hold. Wind and fast flight pushed the barometer reading up to 5.9 m above the height calculated from GPS, so the autopilot thought it was level while the drone came down. I flew the car flights on manual throttle.

<p align="center"><img src="photos/31_graph_height.png" width="70%" alt="Height from the barometer, the flight controller and GPS until the drone hits the ground"></p>

*One of the two flights. When the drone hit the ground, the flight controller still read 2 m.*

### Heading

Current in the battery wires disturbs the compass, and its reading about doubles when the drone hovers by itself. The compass is off for now, and the heading comes from GPS movement.

<p align="center"><img src="photos/30_graph_compass.png" width="70%" alt="Compass reading against battery current, rising in a straight line"></p>

*Compass reading against battery current, 3,453 readings from one flight*

## Problems and fixes

| Problem | Cause | Fix |
|---|---|---|
| Early design too complicated | 57 custom metal parts | 3D-printed frame with a slide joint |
| Deck didn't sit flat on the car | Front bridge 2 mm too high, print errors in three brackets | Bridge lowered and shimmed, deck holes turned into slots |
| Suspension sagged under the drone | Twice the weight, and the springs of the new aluminium shocks were too soft | Stiffer springs and printed spacer rings |
| Flight controller refused ArduPilot | GPS data kept the bootloader busy | Silence the GPS first, then flash |
| Motor burnt on the bench | ESC losing the DShot600 signal (most likely) | DShot300 |
| Optical-flow sensor saw no motion | Coating on the lens (most likely) | MicoVIO camera sensor, going back for repair |
| Front wheels lift under acceleration | Battery on top of the drone | [Battery tray](#next-battery-tray) between the wheels |

<p align="center">
<img src="photos/22_drone_on_usb_for_ardupilot.jpg" width="33%" alt="The drone on USB for ArduPilot">
<img src="photos/23_burnt_front_right_motor.jpg" width="18.6%" alt="The burnt motor">
<img src="photos/27_gps_compass_next_to_fc.jpg" width="45%" alt="GPS and compass next to the flight controller">
</p>

## Next: battery tray

<p align="center"><img src="cad/renders/side-battery-on-top.png" width="49%" alt="Side view, battery on top of the drone"> <img src="cad/renders/side-battery-tray.png" width="49%" alt="Side view, battery between the wheels"></p>

*Flown on 21 December (left) and the next frame (right). The next frame will be released on MakerWorld in early January.*

The next frame moves the battery from the top of the drone to a tray between the wheels. By calculation this lowers the centre of gravity by about 18 mm and raises the tipping limit by about 25%, even with the drone sitting 16 mm higher.

## Next: autonomous flight

The goal is one vehicle that drives, takes off, flies a route, lands and drives on by itself.

| Step | What it needs |
|---|---|
| 1. Hold position, hands off | The repaired MicoVIO, and the GPS and compass on a mast away from the battery wires |
| 2. Hold height in wind | Barometer correction, and the MicoVIO's distance sensor near the ground |
| 3. Take off and land by itself | Steps 1 and 2, then one switch on the radio |
| 4. Fly a route | ArduPilot waypoints, first the drone alone, then with the car |
| 5. Drive and fly without a pilot | A small onboard computer that steers the car and commands ArduPilot |

## Files

- [`docs/`](docs) – [build log](docs/build-log.md) and [design notes (PDF)](docs/ZENITH-Z1.pdf)
- [`firmware/`](firmware) – the ArduPilot build and the flight settings
- [`cad/renders/`](cad/renders) – pictures of the CAD model
- [`photos/`](photos) – photos, clips and flight graphs
- [`old-versions/`](old-versions) – pictures of V2 to V6 and the A959 kit
- [MakerWorld](https://makerworld.com/en/models/3904654-zenith-z1-flying-rc-car-5-inch-fpv-drone-frame) – print files, parts list and assembly

## Credits

The Mario 5 scan in the CAD is by PrintedForFun (CC BY-NC). Parts of the car model come from ETechLabs (gearbox, CC BY) and Alexandre M. (front shock tower, CC BY-NC). The A959 car in the old pictures is a model by Filip Johansson ([GrabCAD](https://grabcad.com/library/wltoys-a959-vortex-1)), and the small axles in version 2 are from an SCX24 model by bmc3d ([Cults](https://cults3d.com/en/3d-model/gadget/scx24-mockup)). The firmware is [ArduPilot](https://ardupilot.org) (GPL-3.0). My photos and documents are CC BY-NC-ND and the frame design is all rights reserved, see [LICENSE](LICENSE.md).

Zhihao Wu, 2026
