# Firmware

`arducopter-4.7.2-speedybeef4v4-micovio.apj` is ArduPilot Copter 4.7.2 for the SpeedyBee F405 V4,
built from unmodified ArduPilot source (commit `fb773567`) with these options turned on, because the
standard F405 build leaves them out:

- visual odometry (MAVLink `VISION_POSITION_ESTIMATE` / `ODOMETRY` from the MicoVIO)
- EKF3 external navigation
- MAVLink rangefinder

ArduPilot is GPL-3.0. Source: <https://github.com/ArduPilot/ardupilot/commit/fb773567>

Flash it with QGroundControl or Mission Planner (load custom firmware), or over DFU.

## Tools

- `tools/fc_tool.py`: backs up all parameters, then writes a `.param` file and reads every value
  back. It refuses names the FC doesn't know, so a typo can't slip through.
- `tools/micovio_check.py`: listen-only health check for the MicoVIO over USB. It only sends a host
  heartbeat, never a command.

`params/bench.param` is the first parameter set (props off): ports, frame, failsafes, the MicoVIO as the
position source.
