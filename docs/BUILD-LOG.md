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

## Next

- Flash ArduPilot on the flight controller (props off), bench setup, radio settings (333 Hz Full, 12 ch Mixed, telemetry off).
- Car on channels 9 and 10 with the FLY/DRIVE switch; steering limits and fail-safe 1500 µs on the car outputs.
- First hovers, AutoTune, MicoVIO position hold, then flying-car hops.
