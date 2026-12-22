# Build log

## November 2026

The Mario 5 came with Betaflight, so I saved its full config first in case I wanted to go back.

I wanted it to hold its position indoors, and tried a MicoAir MTF-02P optical-flow sensor. Betaflight just said `optical_flow_status: NONE`. I read the raw data from the sensor: the distance reading followed my hand from 126 to 357 mm, but the motion reading was always zero. I had brushed conformal coating on the board earlier, and most likely some got on the tiny flow lens. I took the sensor off and ordered a MicoVIO, which uses a camera and an IMU instead.

The first frame was for a WLtoys A959. After I finished the design the seller refunded the car, so I moved to a WLtoys 144016 and started the frame again.

<p align="center"><img src="../old-versions/a959/on-the-car.png" width="49%" alt="CAD of the first version on the A959"> <img src="../old-versions/a959/legs.png" width="49%" alt="CAD of the landing legs"></p>

*The A959 version, and the landing legs I dropped because they tipped over too easily.*

On 29 November I updated the MicoVIO, calibrated its gyro and tested it on the desk. I also compiled ArduPilot 4.7.2 for the SpeedyBee F405 V4 with camera positioning turned on, because the standard build leaves it out.

## 16–17 December: first fit

My first 144016 frame bolted onto the stock rear wing stays. With the print next to the car I could see those stays would snap on a hard landing, so I threw it out. The new one bolts to the shock towers. I drew it from real part files this time, not from photos.

<p align="center"><img src="../photos/01_stock_144016.jpg" width="32%" alt="The 144016 without its body"> <img src="../photos/02_front_tower_test_fit.jpg" width="43%" alt="Front bracket on the shock tower"></p>

It still didn't fit. The front bridge sat about 2 mm too high, the round holes in the deck left no room for print error, and the drone's TPU guards dragged on the deck.

<p align="center"><img src="../photos/09_bracket_hole_check.jpg" width="49%" alt="Hole spacing against a ruler"> <img src="../photos/10_bracket_height_check.jpg" width="49%" alt="Bracket height against a ruler"></p>

*Checking hole spacing and bracket height against a ruler.*

I changed every deck hole to a slot with 3 mm of movement each way, lowered the bridge by 2.5 mm, added thin shims, and made the drone rail 4 mm taller. That version went together.

I also soldered the drone (MicoVIO on UART6, GPS on UART3) and stripped the car: stock receiver board and 5-wire servo out, Hobbywing QuicRun WP-1625 in. The car battery now plugs in with an XT60.

<p align="center"><img src="../photos/04_drone_wiring.jpg" width="49%" alt="The drone opened up for soldering"> <img src="../photos/05_fc_solder_joints.jpg" width="49%" alt="Solder joints on the flight controller"></p>

*The drone opened up for soldering, and the flight controller up close.*

## 18 December: the car drives

A 3-wire JX PDI-1181MG servo went into the stock servo holder, with the stock arm and tie rod.

The car receiver (RadioMaster ER3C-i) wouldn't bind to my Pocket. I filmed its LED at 60 fps and went through the frames. At power-on it blinked slowly, 0.5 s on and 0.5 s off, which means it is looking for its old radio. After 60 s it flickered fast, which means WiFi mode, and in WiFi mode it ignores Bind. So I put it in real bind mode (a quick double blink) and pressed Bind before the 60 s were up. It connected right away.

<p align="center"><img src="../photos/20_car_receiver.jpg" width="49%" alt="The car receiver"> <img src="../photos/21_steering_servo_and_brackets.jpg" width="49%" alt="The steering servo and the front brackets"></p>

*The car receiver, and the new steering servo next to the front brackets.*

The front wheels sat 10 to 15° to the right with the stick centred, because the servo arm was a few teeth off. I took the arm off, powered the servo so it centred itself, and put it back with the wheels straight.

I swapped the four stock shocks for purple aluminium oil shocks, and the car did its first drive on the floor.

### Flashing ArduPilot

The Mac couldn't see the flight controller in bootloader mode, even though the same cable worked fine in Betaflight. The macOS log showed the board being detected and then never answering.

What had changed was the GPS, soldered to UART3 the day before. It gets power from USB, so it starts sending data as soon as the cable goes in. The STM32's bootloader listens on UART3 as well as USB, so it was hearing the GPS and ignoring the Mac.

I didn't want to unsolder it. I opened a serial passthrough to the GPS, sent it one UBX command to stop its output, and reset the flight controller without cutting power to the GPS. "STM32 BOOTLOADER" showed up straight away. Flashing took about 2 minutes, and ArduPilot then found the GPS by itself and got a fix on 12 satellites.

<p align="center"><img src="../photos/22_drone_on_usb_for_ardupilot.jpg" width="60%" alt="The drone on USB for flashing"></p>

### Compass calibration

The calibration in QGroundControl kept failing. My USB cable is 1 m long, so the drone was always turning next to the laptop and its magnets. I wrote a small script that starts the calibration with a 15 s delay, so I could unplug the cable and let the flight controller do it on battery while the laptop read out the steps. The first try didn't have enough turns. The second worked, and north was within 1° of my phone.

### Radio

I wanted one radio for both, as simple as a camera drone. SD picks FLY or DRIVE, SA arms, SB picks the flight mode. The radio only goes into DRIVE when the drone is disarmed, and it can't arm while in DRIVE. The car uses channels 9 and 10, and stops if the signal drops.

The voice callouts repeated over and over at first, because EdgeTX read my "play once" entries as "repeat every second". Now a 0.5 s pulse triggers each one.

### A burnt motor

The drone was on USB with the props off, disarmed. When I plugged in the flight battery a few motors twitched, then the front-right one spun up and smoked.

ArduPilot had never armed and all four outputs were at stop, so the command didn't come from the flight controller. The motor coils had black marks, so I retired it.

<p align="center"><img src="../photos/23_burnt_front_right_motor.jpg" width="42%" alt="The burnt motor, circled in red"></p>

## 19 December: springs, a new motor and the ESC

Three printed parts broke in a fall, so I exported them again from Fusion and reprinted them.

The car sagged under the drone because the springs on the purple shocks were too soft. I had stiffer 1.2 mm springs, but they were about 12 mm too short. I printed spacer rings (6, 9 and 12 mm) that sit between the collar and the spring. The car drove and flew on them two days later.

<p align="center"><img src="../photos/24_back_together_after_the_fall.jpg" width="49%" alt="The car going back together"> <img src="../photos/25_spring_spacer_ring.jpg" width="49%" alt="Printed spacer ring on a shock"></p>

*Putting it back together, and a spacer ring under the spring (left shock).*

With the new motor in, all four motors turned slowly while disarmed and the ESC kept playing its "armed" beeps. It was losing the DShot600 signal and arming itself again and again, which is most likely what burnt the motor. I changed to DShot300. Now it arms once and stays quiet.

The flight controller also took 2 minutes to start with my 8 GB microSD card in, and the barometer and compass kept dropping out. The card was formatted with 4 KB clusters. With 32 KB clusters it starts in 14 s.

## 20 December: first hovers

<p align="center"><img src="../photos/26_ready_for_first_hover.jpg" width="60%" alt="The drone before its first hover"></p>

It wouldn't arm at first because the compass had shifted. I skipped that check for the first hovers and recalibrated outside later.

In the first 5-minute hover it kept bobbing up and down. This drone is so light for its motors that it hovers at about 10 % throttle, and the default height gains were about 4 times too strong. I scaled them down and added a notch filter for the motor noise at about 190 Hz.

Below 1 m it still moved up and down slowly. The barometer sits open on top of the flight controller and the prop wash changes its reading. A piece of kitchen sponge with cloth tape over it helped in a steady hover.

AutoTune failed in roll with a 16.7 Hz shake, because roll D was too high, so I lowered it.

Then the drone kept slowly turning in a hover. In the log the gyro said it turned −94° while the compass said +95°. Battery current was bending the compass reading by more than 50 mGauss per amp, because the GPS puck sits right beside the flight controller and ESC. I turned the compass off, and the heading now comes from GPS movement.

<p align="center"><img src="../photos/27_gps_compass_next_to_fc.jpg" width="60%" alt="GPS and compass next to the flight controller"></p>

*The GPS and compass (left), a few centimetres from the wires that carry the battery current.*

## 21 December: it flies with the car

### Before the car

The MicoVIO stopped working. It reported "Motion sensor unavailable" about 6 s after every start, on two different firmware versions, so it is most likely the hardware. The seller agreed to repair it.

At the field the drone wouldn't arm: "Duplicate Aux Switch Options". I had set two switch channels to Land. ArduPilot only checks that with the radio on, so I hadn't seen it on the bench.

With a 2600 mAh pack, in gusts of about 5 m/s, it flew into the ground twice while holding height. I worked out the real height from the GPS climb speed and compared it with the barometer. In the wind the barometer read 1.5 to 5.9 m too high, so the drone was slowly coming down while it thought it was level.

Then four flights on the 5000 mAh pack, in calmer wind. The fastest reached 14 m/s. The first one ended when the motors were switched off at about 3 m and it fell, so I put on new props.

### With the car

<p align="center"><img src="../photos/12_car_on_scale_0955g.jpg" width="32%" alt="Car, 0.955 kg"> <img src="../photos/13_drone_on_scale_0990g.jpg" width="32%" alt="Drone, 0.990 kg"> <img src="../photos/14_both_on_scale_1945g.jpg" width="32%" alt="Both, 1.945 kg"></p>

I weighed everything first: car 0.955 kg, drone 0.990 kg, both 1.945 kg. With the bigger battery and without the belly dock it flies at about 1.91 kg. I raised the roll, pitch and yaw gains for the extra weight and limited the tilt to 20°.

<p align="center"><img src="../photos/liftoff.webp" width="80%" alt="Lifting off with the car"></p>

It lifted the car. Four flights, 3 to 27 s, 1 to 2 m high, about 23 A in a hover and 51 A at the peak. The hardest-working motor reached 1777 of 2000 µs.

I had to hold the stick at 57 % to hover. The real hover throttle was 0.285 and I had guessed 0.22, probably because more of the prop wash hits the car than I allowed for. The wind also pushed it sideways at up to 2.3 m/s, and it turns slowly with all that weight. On the first landing it was still sliding sideways when the motors went off, and it tipped over.

### Wheelies

<p align="center"><img src="../photos/drive.webp" width="80%" alt="Driving with the drone on top"></p>

Driving with the drone on top, the front wheels lift. The log shows 16 times where the nose came up 15 to 61°, all at 30 % throttle or more. The worst were from going straight from reverse to forward. It also rolled over 4 times in fast turns.

The 430 g battery stands on top of the drone, which puts the centre of gravity about 97 mm above the ground.

<p align="center"><img src="../photos/19_in_the_air.jpg" width="70%" alt="In the air, with the battery on top of the drone"></p>

## 22 December: a battery tray in the middle

I designed a tray that hangs under the deck, so the battery lies flat between the wheels. By my calculation the centre of gravity drops about 18 mm, and it takes about 25 % more to tip it.

<p align="center"><img src="../cad/renders/car-kit.png" width="70%" alt="CAD of the frame with the battery tray"></p>

To make room, the whole frame goes up 16 mm. Only the three brackets change; the deck, rail and drone parts stay the same.

- The tray is 3.6 mm above the motor heatsink, so I will print it in ABS. PETG-CF would go soft there.
- My first version had a shelf on the side for the ESC. It came too close to the front tyre at full lock, so the ESC now sits low in the chassis.
- A rim around the floor makes it stiffer, but it trapped the battery under the deck. I left one side almost open so the battery slides out sideways.
- The rear strap ran right over the heatsink, so I moved it 11 mm forward.

The files are in [`stl/battery-tray`](../stl/battery-tray). I haven't printed it yet.
