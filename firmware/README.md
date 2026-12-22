# Firmware

`arducopter-4.7.2-speedybeef4v4-micovio.apj` is ArduPilot Copter 4.7.2 for the SpeedyBee F405 V4. The source is unmodified ([commit fb773567](https://github.com/ArduPilot/ardupilot/commit/fb773567)). I only turned on three options that the standard build for this board leaves out:

- visual odometry, for the MicoVIO camera sensor
- EKF3 external navigation
- MAVLink rangefinder

Load it with QGroundControl or Mission Planner as custom firmware. ArduPilot is GPL-3.0.

## Settings

- `params/drone.param` – the drone alone, as I flew it on 21 December
- `params/car.param` – the changes for flying with the car, loaded on top
- `params/bench.param` – the first setup on the bench

They don't include my sensor or radio calibration, so do your own first.

## Tools

- `tools/fc_tool.py` backs up the settings, loads a `.param` file and reads every value back.
- `tools/micovio_check.py` shows the MicoVIO's status and position over USB.
