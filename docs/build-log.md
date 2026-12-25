# Build log

November and December 2026. ArduPilot was running on 18 December, the first hovers were on 20 December, and the first flights with the car on 21 December.

## 5–7 November: early designs

The goal was one vehicle that drives and flies, built around an existing 5-inch drone.

| Version | Layout | Why it was dropped |
|---|---|---|
| First draft | Three wheels | No four-wheel drive |
| V2 | Crawler axles, 83 mm between the wheels | Too narrow, would tip over |
| V3 | WLtoys A959 wheels and suspension, square printed frame | Corners judged too weak for a hard landing |
| V4 | V3 with braces, car part about 595 g (calculated) | More weight instead of a better load path |
| V5 | Aluminium rails, removable roof | Servo mount too thin, front arch cut away for clearance |
| V6 | Metal arches, 49/51 front/rear balance (calculated) | Grew to 57 custom metal parts by V15 |

<p align="center"><img src="../old-versions/first-designs/v02-narrow.jpg" width="32%" alt="V2 with the drone on top"> <img src="../old-versions/first-designs/v03-a959-parts.jpg" width="32%" alt="V3"> <img src="../old-versions/first-designs/v04-braces.jpg" width="32%" alt="V4"></p>

*V2, V3, V4*

<p align="center"><img src="../old-versions/first-designs/v05-aluminium-rails.jpg" width="49%" alt="V5"> <img src="../old-versions/first-designs/v06-metal-arches.jpg" width="49%" alt="V6"></p>

*V5, V6*

## 8 November: parts and position sensor

A complete A959 cost less than its parts bought separately, so a stock car became the base.

The drone's MTF-02P optical-flow sensor gave valid distance data (126 to 357 mm) but zero motion in all 2,147 readings. The likely cause is conformal coating on the lens. A MicoAir MicoVIO, with a camera and an IMU, replaces it.

## 9 November: redesign for 3D printing

ZENITH replaces the 57 metal parts of V15 with a printed slide that joins the drone to the car.

- **Sensor pod.** The 3 mm neck was too thin. The pod is now a separate module that fits on the drone or the car.
- **Landing gear.** A flat belly pad replaced skids, which tipped too easily, and angled legs, which could snap in a hard landing.
- **Print fit.** 0.35 mm of clearance on each side of the slide at first. That was loose in the first print, so it is now 0.15 mm.

<p align="center"><img src="../old-versions/a959/legs.png" width="49%" alt="CAD of the angled legs"> <img src="../old-versions/a959/landing-pad.png" width="49%" alt="CAD of the belly pad"></p>

## 10 November: change of car

The base changed to a WLtoys 144016, a larger 1/14 car. The drone rail carried over and the car side was redesigned around measurements of the open chassis.

<p align="center"><img src="../photos/18_stock_chassis_measuring.jpg" width="60%" alt="Measuring the stock chassis with a steel ruler"></p>

<p align="center"><img src="../old-versions/a959/on-the-car.png" width="60%" alt="CAD of the slide design on the A959"></p>

*The slide design on the A959*

## 29 November: MicoVIO setup

The MicoVIO got a firmware update and a gyro calibration. Moved by hand, it tracked at heights from 7 to 84 cm.

## 16–17 December: frame and wiring

The A959 deck didn't fit the 144016, which has different shock towers. The first 144016 frame, on the rear wing stays, was dropped in CAD as too weak for a hard landing. The final frame mounts to the shock towers and is based on 3D files of the gearbox and front tower.

<p align="center"><img src="../photos/01_stock_144016.jpg" width="32%" alt="The 144016 without its body"> <img src="../photos/02_front_tower_test_fit.jpg" width="43%" alt="Front bracket on the shock tower"></p>

A test fit on the real car showed what to change before the final print:

| Problem | Cause | Fix |
|---|---|---|
| Front bridge about 2 mm above the other brackets | The CAD model of the car was slightly off | Lowered by 2.5 mm, final height set with 0.5 mm shims |
| Deck holes didn't line up | Print errors of three separate brackets add up | Holes turned into slots, 3 mm of travel each way |
| Drone dragged on the deck | The TPU guards under its camera and antenna touched it | Drone rail 4 mm taller |

<p align="center"><img src="../photos/10_bracket_height_check.jpg" width="62%" alt="The brackets on the car next to a steel ruler"> <img src="../photos/11_deck_rail_scrape.jpg" width="33%" alt="The printed deck held over the car"></p>

On the drone, the MicoVIO went to UART6 and the GPS to UART3. On the car, the stock board with the receiver and ESC came out, and a Hobbywing QuicRun WP-1625 went in as the new ESC.

<p align="center"><img src="../photos/04_drone_wiring.jpg" width="49%" alt="The drone opened up for soldering"> <img src="../photos/05_fc_solder_joints.jpg" width="49%" alt="Solder joints on the flight controller"></p>

## 18 December: car electronics and ArduPilot

### Car

With a RadioMaster ER3C-i receiver, a JX PDI-1181MG servo and aluminium oil shocks fitted, the car made its first drive.

<p align="center"><img src="../photos/20_car_receiver.jpg" width="49%" alt="The car receiver"> <img src="../photos/21_steering_servo_and_brackets.jpg" width="49%" alt="The steering servo and the front brackets"></p>

### From Betaflight to ArduPilot

Betaflight can't use a camera position sensor, so the drone moved to ArduPilot 4.7.2. The standard build for the F405 V4 leaves camera positioning out, so this is a custom build with it turned on.

The flight controller didn't show up on USB in bootloader mode. The STM32 bootloader listens on UART3 as well as USB, and the GPS on UART3 starts sending as soon as USB powers it, so the bootloader answered the GPS instead of the computer. The fix was one UBX command over serial passthrough to silence the GPS, then a reset without cutting its power. Flashing took 2 minutes, and the GPS got a fix on 12 satellites.

<p align="center"><img src="../photos/22_drone_on_usb_for_ardupilot.jpg" width="60%" alt="The drone on USB for flashing"></p>

### Compass calibration

Calibration over a 1 m USB cable kept failing, most likely because of the magnets in the laptop. A script now starts it with a 15 s delay, so it runs on battery away from the laptop. North matched a phone compass within 1°.

### Radio

One RadioMaster Pocket controls both. SD selects FLY or DRIVE, SA arms, SB sets the flight mode. DRIVE only engages while the drone is disarmed, and arming is blocked in DRIVE. The car stops if the signal drops.

### Motor failure

The front-right motor burnt when the flight battery was connected. The drone was disarmed and all four outputs were at stop, which ruled out a throttle command from the flight controller.

<p align="center"><img src="../photos/23_burnt_front_right_motor.jpg" width="42%" alt="The burnt motor"></p>

## 19 December: ESC, springs and SD card

**ESC.** With a new motor in, all four motors turned slowly while disarmed. The ESC was losing the DShot600 signal and re-arming in a loop, which most likely burnt the motor. DShot300 fixed it.

**Springs.** The drone doubles the load on the suspension, and the springs that came with the aluminium shocks sagged. Stiffer springs of 1.2 mm wire went on. They are about 12 mm shorter than the shocks need, so printed rings of 6, 9 and 12 mm take up the difference.

**SD card.** Startup took 2 minutes with an 8 GB card, and the barometer and compass dropped out. Reformatting from 4 KB to 32 KB clusters brought it down to 14 s.

**Frame.** Three printed parts broke in a fall and were reprinted.

<p align="center"><img src="../photos/24_back_together_after_the_fall.jpg" width="49%" alt="The car during reassembly"> <img src="../photos/25_spring_spacer_ring.jpg" width="49%" alt="Printed spacer ring on a shock"></p>

## 20 December: first hovers

<p align="center"><img src="../photos/26_ready_for_first_hover.jpg" width="60%" alt="The drone before its first hover"></p>

The first long hover lasted about 4 minutes.

| Problem | Cause | Fix |
|---|---|---|
| Bobbing in a hover | Hover throttle of about 10 % (25 % motor output), default height gains about 4 times too high | Lower gains |
| Vibration in the gyro | Motor noise at about 190 Hz | Notch filter |
| Slow bobbing below 1 m | Prop wash on the open barometer | Foam cover (partial fix) |
| AutoTune failed, 16.7 Hz roll shake | Roll D too high | Lower roll D |
| Slow turn in a hover | Compass a few centimetres from the battery wires, shifted by up to 85 mG per amp | Compass off, heading from GPS |

<p align="center"><img src="../photos/27_gps_compass_next_to_fc.jpg" width="60%" alt="GPS and compass next to the flight controller"></p>

## 21 December: first flights with the car

### Drone alone

The MicoVIO reported "Motion sensor unavailable" about 6 s after every start, on two firmware versions. It is going back for repair.

In gusts of about 5 m/s the drone flew into the ground twice in height hold. The barometer read 1.5 to 5.9 m above the height calculated from GPS, so the drone came down while its own height estimate stayed level. Four flights followed on the 5000 mAh pack in calmer wind, the fastest at 14 m/s.

### With the car

<p align="center"><img src="../photos/liftoff.webp" width="80%" alt="Lifting off with the car"></p>

| | |
|---|---|
| Car with the frame | 0.955 kg |
| Drone with a 2600 mAh pack and the belly dock | 0.990 kg |
| Flight weight, 5000 mAh pack, no belly dock | about 1.91 kg |
| Flights | 4, from 3 to 27 s |
| Height | up to about 2 m |
| Hover current | about 23 A |
| Peak current | 51 A |
| Motor output in the hover | 47 % on average |
| Highest motor output | 78 % (1777 µs) |
| Hover throttle | 0.285, against 0.22 predicted |

<p align="center"><img src="../photos/12_car_on_scale_0955g.jpg" width="32%" alt="Car with the frame, 0.955 kg"> <img src="../photos/13_drone_on_scale_0990g.jpg" width="32%" alt="Drone with the belly dock, 0.990 kg"> <img src="../photos/14_both_on_scale_1945g.jpg" width="32%" alt="Both, 1.945 kg"></p>

Roll, pitch and yaw gains went up for the extra weight, and tilt was limited to 20°. Wind drift reached 2.3 m/s and yaw is slow at this weight. On the first landing the motors went off while it was still sliding sideways, and it tipped over.

### Driving with the drone on top

<p align="center"><img src="../photos/drive.webp" width="80%" alt="Driving with the drone on top"></p>

Hard acceleration lifts the front wheels: about 15 times in the log, up to 61°, worst from reverse straight to forward. The car also rolled over 3 times in fast turns. The 430 g battery on top of the drone puts the centre of gravity about 97 mm above the ground.

<p align="center"><img src="../photos/19_in_the_air.jpg" width="70%" alt="In the air, with the battery on top of the drone"></p>

## 22 December: battery tray

The next frame moves the battery from the top of the drone to a tray under the deck. By calculation this lowers the centre of gravity by about 18 mm and raises the tipping limit by about 25 %. The frame goes up 16 mm, and only the three brackets change.

<p align="center"><img src="../cad/renders/battery-tray.png" width="70%" alt="CAD of the next frame with the battery in the tray"></p>

- **Material.** ABS, because the tray sits 3.6 mm above the motor heatsink and PLA would soften there.
- **Battery access.** One side is almost open, so the battery slides out with the deck on.

## Next

Print and test the tray, then start on [autonomous flight](../README.md#next-autonomous-flight): hold position first, then take-off and landing, then a route.
