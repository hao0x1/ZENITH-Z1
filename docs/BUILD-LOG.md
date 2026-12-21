# Build log

What I did, what went wrong, and how I fixed it, in order. The design story and all the numbers are in [ZENITH-Z1.pdf](ZENITH-Z1.pdf); this file is the day-to-day record.

---

## November 2026: parts, a car change, and a sensor that never saw motion

- Saved the full Betaflight config of the Mario 5 before touching anything, so I can always go back.
- Tried indoor position hold with a MicoAir MTF-02P optical-flow + ToF sensor on UART3.
  - **Problem:** Betaflight showed `optical_flow_status: NONE`.
  - **How I found it:** a read-only UART passthrough capture. ToF range tracked my hand fine (126–357 mm), but every flow packet reported zero motion at 3–6 % quality.
  - **Cause:** conformal coating I had brushed on the board had reached the tiny flow lens.
  - **Fix:** dropped it and moved to a MicoVIO (camera + IMU visual odometry).
- The WLtoys A959 order was refunded after the first kit was already designed, so the kit moved to a WLtoys 144016.
- 29 Nov: MicoVIO updated to firmware 1.0.13, gyro calibrated, bench tracking quality 58–83 / 100. Compiled a custom ArduPilot 4.7.2 for the SpeedyBee F405 V4 with visual odometry enabled.

## 16–17 December 2026: first fit on the real car

- First 144016 kit (bolted to the stock rear wing stays) thrown out: the stays are thin plastic and would snap on a hard landing.
- Rebuilt the car side as a cage on the shock towers, from real part files instead of photo guesses.
- **First fit failed:**
  - the front bridge sat about 2 mm high;
  - the round deck holes left no room for print error;
  - the drone's TPU guards dragged on the deck.
- **Fix (v1.1):** ±3 mm slots at every deck screw, the bridge lowered 2.5 mm, slotted deck shims, and the drone rail made 4 mm taller (with the screw heads sunk 4 mm so the same M3×25 screws still reach).
- Drone soldered: MicoVIO on UART6, GPS on UART3, MTF-02P removed.
- Car stripped to the chassis: stock receiver/ESC board and 5-wire servo out, Hobbywing QuicRun WP-1625 in, XT30 battery lead.

<p align="center"><img src="../photos/18_stock_chassis_measuring.jpg" width="49%"> <img src="../photos/19_brackets_height_check.jpg" width="49%"></p>

*Left: measuring the stock chassis. Right: checking the bracket heights on the car.*

## 18 December 2026: car electronics

**New steering servo.** Fitted a 3-wire JX PDI-1181MG in the stock WLtoys servo holder (same spot and screws as the stock servo, screws from under the chassis), with the stock white servo arm and tie rod.

**Receiver wouldn't bind.**
- Setup: RadioMaster ER3C-i (ExpressLRS 3.3.0) with my RadioMaster Pocket (ExpressLRS 3.3.1, ISM 2.4 GHz). Pressing *Bind* in the ExpressLRS menu showed `Binding...` and then 0/250 packets.
- Things it was **not**:
  - Version: both are 3.x, and only the first number has to match.
  - Model Match: it was off.
- **What it was:** I filmed the receiver LED at 60 fps and stepped through the frames.
  - **At power-on:** a slow 0.5 s on / 0.5 s off blink. That means "waiting for the radio I was bound to before", not bind mode (bind mode is a quick double blink).
  - **After about 60 s with no link:** a 20 ms on / 30 ms off flicker. That is ExpressLRS WiFi mode, and in WiFi mode the receiver ignores *Bind*.
  - I had also hit *BLE Joystick* once by mistake, which sits right above *Bind* in the menu.
- **Fix:** put the receiver into real bind mode (double blink) and press *Bind* before the 60 s WiFi timeout. It bound, and the LED went solid.

<p align="center"><img src="../photos/20_car_receiver.jpg" width="49%"> <img src="../photos/21_steering_servo_and_brackets.jpg" width="49%"></p>

*Left: the ER3C-i car receiver. Right: the new steering servo next to the front brackets.*

**Servo not centred.**
- With the stick centred and all trims at zero, the front wheels sat about 10–15° to the right.
- Full lock one way drove the steering into its mechanical stop, and it stayed stuck there until I pushed the other way.
- **Cause:** I pushed the servo arm onto the spline before the servo had ever been powered, so it went on several teeth off centre.
- **Fix (in progress):**
  1. Arm off.
  2. Power the servo so it goes to 1500 µs.
  3. Wheels straight by hand, arm back on the nearest tooth.
  4. Set end-point limits so the servo stops short of the steering stops.

**Controls feel backwards for now.**
- The ESC is on receiver output 1 and the servo on output 2. On the default radio model that puts the throttle on the right stick left/right and the steering on up/down.
- I'm leaving the plugs as they are. Channels 1–4 are the drone's sticks, so the car's trims and limits don't belong there.
- The final setup moves the car to channels 9 and 10 with its own mixes and a FLY/DRIVE switch.

**"Delay" before reverse is normal.** The WP-1625 runs forward / brake / reverse. The first push back brakes; back to neutral and push again to reverse.

**Shocks.**
- Swapped the four stock shocks for purple threaded aluminium oil shocks: 80 mm long, 70 mm eye to eye, with their own springs.
- The 30 mm springs I bought as stiffer replacements are too short for these shocks: they would leave a gap at full droop. They stay as spares.
- The threaded collars set ride height (preload), not stiffness. I'll set them with the drone on top so the arms sit level.

**First drive.** The car drove on the floor on the new ESC, receiver and servo. Car side still to do: centre the servo, set end points, mount the receiver and battery properly.

**Servo centred.** Took the arm off, powered the servo to centre, refitted the arm with the wheels straight.

**Flashing ArduPilot: the GPS was blocking the bootloader.**
- Saved the full Betaflight config first, then rebooted the flight controller into the STM32's built-in USB bootloader (DFU), both with the CLI `bl` command and by holding BOOT while plugging in.
- **Problem:** the Mac never saw a DFU device. In normal Betaflight mode the same cable and port worked fine.
- **How I found it:**
  - The macOS kernel log showed the Mac detecting the board, then `setAddress` timing out five times and giving up with "persistent enumeration failures". The board was on the wire but never answered.
  - Two things ruled out: a second USB port failed the same way, and it wasn't a hub issue.
  - What had changed since the board last worked normally: the day before I soldered the M10 GPS onto UART3 (PC10/PC11). Betaflight's status showed the GPS connected with 23 satellites on **USB power alone**, so it was streaming data the moment the board powered up.
  - The STM32's ROM bootloader doesn't only listen on USB; it also listens on UART3. With the GPS streaming into that pin, the bootloader stopped answering USB.
- **Fix, without unplugging anything:**
  1. Took UART3 out of Betaflight's config so it would leave the GPS alone after a reboot.
  2. Opened `serialpassthrough UART3 57600 rxtx reset` and confirmed about 1,900 bytes/s of UBX coming from the GPS.
  3. Sent one UBX-CFG-VALSET (RAM layer only) turning off the GPS's UBX and NMEA output. Traffic dropped to zero.
  4. Dropped DTR to reset the flight controller. The GPS kept USB power, so it stayed quiet.
  5. `bl` again: the Mac enumerated "STM32 BOOTLOADER" straight away.
- Flashed the custom ArduPilot 4.7.2 (bootloader + firmware, 952,932 bytes) with `dfu-util` in about 2 minutes.
- **Result:**
  - ArduPilot boots, with gyro, accelerometer, barometer and compass healthy and motors on DShot600.
  - After I set SERIAL3 to GPS, ArduPilot probed the GPS, switched it back to UBX at 230400 baud by itself, and had a 3D fix on 12 satellites.
  - The RAM-only change was gone, so nothing was changed on the GPS for good.
- Wrote the bench parameter file (40 changes), every value read back and checked.
- **Lesson:** anything powered from USB and wired to UART1 or UART3 on an F4 board can stop DFU from working. Future firmware updates go over normal USB through the ArduPilot bootloader, so this only mattered once.

<p align="center"><img src="../photos/22_drone_on_usb_for_ardupilot.jpg" width="60%"></p>

### Level and compass calibration

- Accelerometer (six-side) calibration was clean: offsets under 0.2 m/s², scales within 0.4 % of 1.
- **Problem:** the compass calibration in QGroundControl kept ending yellow or red. The USB cable is 1 m, so the drone was always turning within a metre of the laptop, and laptop magnets are strong enough to bend the fit.
- I briefly switched the compass off and let ArduPilot take heading from GPS velocity (the GSF estimator). I went back to the compass because GSF only aligns once the drone is moving outdoors. GSF stays on in the background as the automatic emergency heading if the compass and GPS ever disagree in flight.
- **Fix: calibrating without the cable.**
  - A small script on the laptop waits for the flight battery, then starts the calibration on the flight controller over MAVLink with a 15 s delay, auto-retry and auto-save. I then unplug the USB.
  - The flight controller runs the whole calibration by itself on battery power. The laptop only speaks the steps aloud: one slow full circle with each of the six sides facing the floor, then all six again faster.
  - When the USB goes back in, the script checks whether the calibration is still running and whether the offsets changed.
- First try failed: about 100 s of holding each side without full turns gave the fit too few directions. Second try, with a full circle per side, the calibrator restarted once on its own and then finished.
- **Result:**
  - New offsets about 417 / 6 / −18, scale 0.998.
  - The field strength is steady at about 470 mGauss, a normal value for Earth's field.
  - After a reboot, ArduPilot reports "MAG0 initial yaw alignment complete".
  - With the battery in, logging to the microSD card shows healthy.
  - North check: with the nose pointed north (phone compass), the drone read 0–1°.
- Still to check in flight: how much motor current disturbs the compass (it sits on top of the stack). The flight log will show the heading error against the GPS course.

### Radio layout: one radio for the drone and the car

- Goal: controls as simple as a camera drone. One switch picks FLY or DRIVE, and the radio's screen and voice always say which one is active.
- **Layout on the RadioMaster Pocket (EdgeTX 2.10):**
  - SD in = DRIVE. It only switches while the drone is disarmed, and the arm button is locked out while DRIVE is on. After DRIVE, arming needs a fresh press, so the drone can't arm by surprise when I switch back.
  - SA = arm. SB = flight mode: AUTO (holds place and height), HEIGHT (holds height only) or MANUAL (self-levelling).
  - SC = you fly / land here / come home.
  - DRIVE: right stick up/down = throttle (CH9), left stick left/right = steering (CH10). FLY uses the normal sticks on CH1–4.
  - The car receiver (ER3C-i) now reads CH9 and CH10, with a 1500 µs fail-safe, so the car stops if the link drops.
- **Problem: the voice callouts kept repeating.** EdgeTX read my old "play track" entries as "repeat every 1 s". I changed each one to play once, and triggered them from 0.5 s pulses, so each change is said one time. In DRIVE the radio stays quiet.
- **Problem: the 3-position switches passed through the middle.** Going from away to toward you briefly selected the middle position (land). ArduPilot ignores a switch position held for under 0.2 s, and the "landing" voice now waits 0.3 s, so a quick pass through the middle does nothing.
- Added a status page on the TELE key (Lua script): a big FLY or DRIVE, the flight mode, and ARMED or how to arm.
- Drove the car with the new layout: forward and back, and steering on the left stick, all correct.
- Drone side (35 parameters, all read back): flight-mode slots matching SB, LAND and RTL on CH7 and CH8, throttle fail-safe → RTL, a 50 m height fence, RTL at 10 m and 5 m/s, and softer roll/pitch gains for the first hovers.

### A motor burnt on the bench

- **What happened:**
  - The drone was on USB, props off, disarmed, and I plugged in the flight battery to power the drone's receiver.
  - Several motors twitched, and the front-right motor spun up fast and smoked. I unplugged the battery.
- **What the drone recorded:**
  - No log file was made. ArduPilot only logs after arming, so the drone never armed and never asked any motor to spin.
  - All four outputs were at "stop" (DShot 0).
  - The only error was "main loop stuck", which appeared around the moment the battery went in. After a clean restart it didn't come back in 22 minutes.
- **Damage:** the motor still turns freely by hand, but its coils have black marks, so it's retired. The ESC board shows no marks.
- **Likely cause (not proven yet):**
  - When the battery goes in while the flight controller is already running on USB, the ESC starts up into a signal that's already there.
  - In its first moments, BLHeli_S is still working out which signal type it's getting. Analogue PWM signals have no checksum, so a glitch at that moment can be read as throttle.
  - The other possibility is a fault in that ESC channel. I will tell the two apart with a multimeter check and a test with the burnt motor unsoldered.
- **New rule:** on the bench, the battery goes in first and USB second. Every earlier power-up that way (compass calibration) was normal.
- Spares: buying two motors, so there is always one on the shelf.

<p align="center"><img src="../photos/23_burnt_front_right_motor.jpg" width="45%"></p>

*The front-right motor (circled) that burnt on the bench.*

## 19 December 2026: a fall, a new motor, and an ESC that kept re-arming

- The drone and the car fell down the stairs together. Three printed parts broke, and I reprinted them. Fusion is the master copy, so I export fresh files from it instead of reusing old STL exports.
  - `print-files/` now matches Fusion v17: the belly dock changed slightly, and the pod cap lost its raised Z, so it prints flat on its back (10.7 mm tall). The parts table and mass chart in the PDF are updated to match.
- **Problem: the car sagged.** The springs that came with the purple shocks were too soft for the weight on top.
  - I went back to the 30 mm 65Mn springs (1.2 mm wire, much stiffer).
  - They are about 12 mm shorter than the stock ones, so I printed spacer rings (6, 9 and 12 mm) to set the ride height again.
- Fitted a new front-right motor. The ESC diode test read the same on all four corners (1.34 V / 0.44 V).
- **Problem: on battery only, disarmed, all four motors turned slowly, and the ESC played its "signal found, armed" beeps over and over.**
  - **Cause:** BLHeli_S kept losing or misreading the DShot600 signal and re-arming itself. That is most likely what burnt the motor on the 18th.
  - **Fix:** DShot300. Now there is one clean arm sequence after power-up, then silence.
- Props-off motor test: order and direction correct (front-right CCW, back-right CW, back-left CCW, front-left CW).
- **Problem: with the 8 GB microSD card in, the flight controller took about 2 minutes to boot, and the barometer and compass kept flipping between healthy and unhealthy.** With the card out, everything was normal.
  - **Cause:** the card was formatted with 4 KB clusters.
  - **Fix:** FAT32 with 32 KB clusters (`newfs_msdos -F 32 -c 64`). Boot in 14 s, sensors steady, logging healthy.
- First arm test with props off: all four motors idled evenly at 1100 µs, and the arm switch stopped them at once.

<p align="center"><img src="../photos/24_back_together_after_the_fall.jpg" width="49%"> <img src="../photos/25_spring_spacer_ring.jpg" width="49%"></p>

*Left: putting it back together after the fall. Right: a printed spacer ring under the spring (left shock).*

## 20 December 2026: first hovers

<p align="center"><img src="../photos/26_ready_for_first_hover.jpg" width="60%"></p>

- **Problem: it would not arm** ("mag field 1005, max 875").
  - **How I found it:** a sphere fit over the compass readings from three logs showed one consistent offset error of about 640 mGauss. The compass had most likely shifted with the new motor and the fall.
  - **Fix:** recalibrated the compass indoors. It still failed next to the laptop and outside, so I skipped the compass arming check for the first hovers (height hold only), then recalibrated again outdoors.
- **First 5-minute hover in HEIGHT mode: it bobbed up and down.**
  - **Cause:** this drone is very light for its motors and hovers at only about 10 % throttle. The default height-control gains assume much more, so they were about 4× too strong, and the throttle pumped at 4.7 Hz.
  - **Fix:** scaled the vertical gains to the real hover thrust, widened the throttle dead band, and turned on a notch filter at the motor noise (about 190 Hz).
- **Problem: a slow 1 m bob when flying low (under 1 m).**
  - **Cause:** the barometer sits uncovered on top of the flight controller. Prop wash changes the air pressure it reads, which looks like a height change, and the height control chases it.
  - **Fix tried:** open-cell kitchen sponge over the barometer, with black cloth tape on top. (Closed-cell packing foam would not work, because air has to reach the sensor.) It helped in a steady hover, but the barometer still reads wrong at low throttle and at speed (see 21 December).
- **AutoTune failed** ("Failed to level") during the roll step. The log showed a 16.7 Hz shake in roll: roll D was 2.7× stronger than P at that frequency. I lowered roll D and roll P/I.
- **Problem: the drone "drifted on purpose" in a hover.**
  - **How I found it:** in the log, the gyro said the drone turned −94° while the compass moved the heading +95°.
  - **Cause:** the battery current bends the compass reading by about 52–56 mGauss per amp. The compass is in the GPS puck, which sits right next to the flight controller and ESC.
  - **Fix for now:** compass off. The heading comes from GPS movement (ArduPilot's GSF estimator). The real fix is a short mast that moves the compass away from the wires.
- Level calibration on the floor: trim corrected from −0.44° / +0.87° to −0.04° / −0.12°.

<p align="center"><img src="../photos/27_gps_compass_next_to_fc.jpg" width="60%"></p>

*The GPS/compass puck (left) is only a few centimetres from the flight controller and ESC, which carry the battery current.*

## 21 December 2026: field day and the first flying-car hops

### The MicoVIO is faulty

- Indoors, the MicoVIO's height sensor kept stopping after 30–66 s.
- On USB, the module was running an old app version, 1.0.10 (not the 1.0.13 I installed in November). About 6 s after every power-up it reported "Motion sensor unavailable", sent no position data, and after 30–60 s dropped back into its recovery service.
- I tried updating to the latest firmware (1.2.0) with the maker's tool. 1.2.0 started once, gave the same error, and the module fell back to 1.0.10.
- Both firmwares report the same missing motion sensor, so it is most likely a hardware fault (its IMU or the IMU's connection). The seller agreed to repair it, and I am sending it back. Until then: no indoor position hold, and height comes from the barometer.

<p align="center"><img src="../photos/15_belly_dock_fit.jpg" width="40%"></p>

*The belly dock and pod that carry the MicoVIO under the drone.*

### It would not arm at the field

- **Problem:** "PreArm: Duplicate Aux Switch Options".
- **Cause:** I had set both SC positions (CH7 and CH8) to Land. ArduPilot only runs this check while radio signal is coming in, so my bench check with the radio off never showed it.
- **Fix:** CH8 set to nothing. Now SC away = fly and SC middle = land.
- **Lesson:** after every switch change, check all RC options for duplicates with the radio on.

### Two crashes in HEIGHT mode (2600 LiPo, windy)

- Wind about 2 m/s, gusts about 5 m/s.
- **Problem:** both flights ended on the ground while I thought it was holding height.
- **How I found it:** I integrated the GPS vertical speed to get the real height and compared it with what the barometer said. In wind and at speed the barometer read 1.5–5.9 m too high, so height hold slowly flew the drone down into the ground while the wind pushed it sideways.
- The tune itself was fine: rate tracking within 10–25 ms, and no sign of motor damage in the log.
- **Fix for now:** take-off target raised to 3 m, and HEIGHT mode only when high and slow. The real fix is the MicoVIO's height sensor near the ground.

### Flights on the 5000 mAh Li-ion

- 4 flights. Motors balanced within about 20 µs, vibration low, and calmer wind (it drifted 0.6–1.0 m/s with the sticks centred). Top speed 14 m/s.
- Flight 1 ended when the arm switch went off at about 3 m: the motors stopped, and it fell. **Lesson:** disarm only on the ground. One prop was damaged, so I replaced all four.

### First flying-car hops

<p align="center"><img src="../photos/12_car_on_scale_0955g.jpg" width="32%"> <img src="../photos/13_drone_on_scale_0990g.jpg" width="32%"> <img src="../photos/14_flying_car_on_scale_1945g.jpg" width="32%"></p>

- Weighed everything first:
  - car with the cage: 0.955 kg;
  - drone with the 2600 pack, belly dock and sensor pod: 0.990 kg;
  - both together: 1.945 kg.
  - Flying on the car (5000 Li-ion, dock off) it is about 1.91 kg.
- Car settings:
  - hover throttle 0.22, about twice the drone's;
  - roll / pitch / yaw gains raised about 2.4× / 2.9× / 1.5×. That is less than the extra inertia (about 4× in roll and 6× in pitch), so it responds more gently than the bare drone;
  - a 20° tilt limit;
  - every flight-mode position set to MANUAL (self-levelling). HEIGHT mode is not safe near the ground until the height sensor is back.
- 4 hops, 3 to 27 s each, 1–2 m high. **Lifting the car works:** the highest motor output was 1777 of 2000 µs, about 23 A in hover and 51 A at peak.

<p align="center"><img src="../photos/29_car_lift_off.gif" width="70%"></p>

<p align="center"><img src="../photos/16_first_car_hop_a.jpg" width="49%"> <img src="../photos/17_first_car_hop_b.jpg" width="49%"></p>

- **Problem: I had to hold 57 % stick to hover.** The real hover throttle was 0.285, not the 0.22 I had estimated from the drone's own hover, the extra weight and 10 % for the tyres under the props.
  - Probably more of the downwash hits the car than I allowed for, the pack sags under load, and thrust does not rise in a straight line with throttle.
  - Next time, hover = 0.285 so half stick hovers.
- **Why it was hard to fly:** in MANUAL I hold the height by hand, the wind pushed it up to 2.3 m/s, and the heavy combo turns slowly, especially in yaw.
  - Hop 1 tipped over because I disarmed just before touchdown while it was still drifting.
  - Hop 2 landed while sliding sideways.
  - **Lesson:** stop the sideways drift first, touch down, throttle fully down, then disarm.
- After each hop it refused to arm for a while. Arming checks the raw pack voltage, which right after a hop read 23.2–23.7 V, just under my 23.7 V limit. I am lowering the limit to 22.8 V, still safe for both packs.
- The motor-noise notch filter sat at about 329 Hz, but on the car the noise is at 240–320 Hz, so I am moving it to 285 Hz.

### Wheelies when driving

- **Problem:** the front lifts when I drive. In the log there were 16 nose-up events of 15–61°, all at 30 % throttle or more, most at 60–100 %.
  - The worst ones came when I snapped from reverse to forward while the car was still rolling backwards.
  - Hard braking never tipped it onto its nose. It also rolled over 4 times in fast turns at 4.8–6.8 m/s.
- **Cause:** the centre of gravity is high, about 97 mm above the ground, because the 430 g battery stands on top of the drone. It also sits behind the middle of the wheelbase (65–80 mm in front of the rear axle on a 183 mm wheelbase).
- **Plan:** move the 6S pack into the middle.
  - A tray hangs under the cage deck, and the cage is raised about 15–17 mm (exact number after measuring the gap).
  - The pack lies flat: the 5000 Li-ion is 75 × 66 × 43 mm, the 2600 LiPo 108 × 35 × 48 mm.
  - By my calculation this lowers the centre of gravity by about 18 mm and raises the wheelie and roll-over limits by about 25 %. Full-throttle starts can still lift it, so I will still go easy on the throttle.
  - For drone-only flights the pack goes back on top.
  - I bought five 20 × 350 mm rubber-backed straps, because the 250 mm kit strap is too short for this pack.
- Until then, softer throttle on the car channel, and always stop fully before going from reverse to forward.

<p align="center"><img src="../photos/28_flying_car_assembled.jpg" width="70%"></p>

## Next

- Get the MicoVIO back from repair. Then indoor position hold, ToF height near the ground, and AutoTune.
- Put the GPS/compass on a short mast away from the battery leads and recalibrate, so GPS position hold works when flying high.
- Measure the gap under the deck and the XT60 leads, redesign the cage for the middle battery, and print it.
- Car settings for the next hops: hover 0.285, arming limit 22.8 V, notch at 285 Hz. Softer throttle ramp on the car channel.
