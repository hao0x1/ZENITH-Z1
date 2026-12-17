#!/usr/bin/env python3
"""Small ArduPilot helper for the flying-car build (USB, pymavlink).

Run with the project venv:
    python tools/fc_tool.py info
    python tools/fc_tool.py backup            # saves every parameter
    python tools/fc_tool.py apply FILE.param  # dry run: shows changes only
    python tools/fc_tool.py apply FILE.param --write

Safety rules built in:
- A backup of all parameters is written before any change.
- Every name in FILE must already exist on the flight controller; unknown
  names stop the run, so a renamed/mistyped parameter can never be skipped
  silently.
- Every written value is read back and compared.
"""
import argparse
import datetime as dt
import glob
import math
import pathlib
import sys
import time

from pymavlink import mavutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
BACKUP_DIR = ROOT / "params" / "backups"


def find_port(explicit):
    if explicit:
        return explicit
    ports = sorted(glob.glob("/dev/cu.usbmodem*"))
    if not ports:
        sys.exit("No /dev/cu.usbmodem* port found. Is the flight controller plugged in by USB?")
    return ports[0]


def connect(port):
    m = mavutil.mavlink_connection(port, baud=115200, source_system=255)
    hb = m.wait_heartbeat(timeout=10)
    if hb is None:
        sys.exit(f"No MAVLink heartbeat on {port}. Not an ArduPilot board, or still booting.")
    return m


def fetch_params(m, timeout=60):
    m.mav.param_request_list_send(m.target_system, m.target_component)
    params, total, t0 = {}, None, time.time()
    while time.time() - t0 < timeout:
        msg = m.recv_match(type="PARAM_VALUE", blocking=True, timeout=2)
        if msg is None:
            if total and len(params) >= total:
                break
            continue
        params[msg.param_id] = msg.param_value
        total = msg.param_count
        if len(params) >= total:
            break
    if total is None or len(params) < total:
        sys.exit(f"Only received {len(params)} of {total} parameters; try again.")
    return params


def save(params, tag):
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    path = BACKUP_DIR / f"{dt.datetime.now():%Y%m%d-%H%M%S}-{tag}.param"
    with open(path, "w") as f:
        for k in sorted(params):
            f.write(f"{k},{params[k]:.7g}\n")
    return path


def read_param_file(path):
    out = {}
    for n, line in enumerate(open(path), 1):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.replace("\t", ",").replace(" ", ",").split(",")
        parts = [p for p in parts if p]
        if len(parts) != 2:
            sys.exit(f"{path}:{n}: expected NAME,VALUE")
        out[parts[0]] = float(parts[1])
    return out


def same(a, b):
    return math.isclose(a, b, rel_tol=1e-5, abs_tol=1e-6)


def set_and_verify(m, name, value):
    m.mav.param_set_send(m.target_system, m.target_component, name.encode(), value,
                         mavutil.mavlink.MAV_PARAM_TYPE_REAL32)
    t0 = time.time()
    while time.time() - t0 < 5:
        msg = m.recv_match(type="PARAM_VALUE", blocking=True, timeout=1)
        if msg and msg.param_id == name:
            return msg.param_value
    return None


def cmd_info(m):
    m.mav.command_long_send(m.target_system, m.target_component,
                            mavutil.mavlink.MAV_CMD_REQUEST_MESSAGE, 0,
                            mavutil.mavlink.MAVLINK_MSG_ID_AUTOPILOT_VERSION, 0, 0, 0, 0, 0, 0)
    t0 = time.time()
    while time.time() - t0 < 5:
        msg = m.recv_match(type=["AUTOPILOT_VERSION", "STATUSTEXT"], blocking=True, timeout=1)
        if msg is None:
            continue
        if msg.get_type() == "STATUSTEXT":
            print("FC:", msg.text)
        else:
            v = msg.flight_sw_version
            print(f"Firmware {v >> 24}.{(v >> 16) & 255}.{(v >> 8) & 255}, board id {msg.board_version >> 16}")
            break
    sys_status = m.recv_match(type="SYS_STATUS", blocking=True, timeout=3)
    if sys_status:
        print(f"Battery {sys_status.voltage_battery / 1000:.2f} V")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["info", "backup", "apply"])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--write", action="store_true", help="actually write (default is a dry run)")
    ap.add_argument("--port")
    a = ap.parse_args()

    m = connect(find_port(a.port))
    print(f"Connected: system {m.target_system}")
    if a.command == "info":
        cmd_info(m)
        return

    params = fetch_params(m)
    print(f"Read {len(params)} parameters")
    if a.command == "backup":
        print("Saved", save(params, "backup"))
        return

    wanted = read_param_file(a.file)
    unknown = [k for k in wanted if k not in params]
    if unknown:
        sys.exit("Unknown on this firmware (fix the file first): " + ", ".join(unknown))
    changes = {k: v for k, v in wanted.items() if not same(params[k], v)}
    for k, v in changes.items():
        print(f"  {k}: {params[k]:.7g} -> {v:.7g}")
    print(f"{len(changes)} change(s), {len(wanted) - len(changes)} already correct")
    if not a.write or not changes:
        if changes:
            print("Dry run only. Add --write to apply.")
        return

    print("Backup:", save(params, "before-" + pathlib.Path(a.file).stem))
    bad = []
    for k, v in changes.items():
        got = set_and_verify(m, k, v)
        if got is None or not same(got, v):
            bad.append((k, v, got))
    if bad:
        for k, v, got in bad:
            print(f"  FAILED {k}: wanted {v}, flight controller reports {got}")
        sys.exit(1)
    print("All changes written and read back OK. Some (ports, frame, OSD) need a reboot to take effect.")


if __name__ == "__main__":
    main()
