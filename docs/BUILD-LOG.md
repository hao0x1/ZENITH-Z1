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

## Next

- Replace the front-right motor and check that ESC channel (multimeter, then a 3-motor power test).
- Check every switch and stick direction on the drone over USB, then a props-off motor test.
- First hovers in HEIGHT, then AUTO; AutoTune; MicoVIO for position hold indoors; then flying-car hops.
