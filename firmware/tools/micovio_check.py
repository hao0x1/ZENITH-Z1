#!/usr/bin/env python3
"""Listen-only MicoVIO health check over its USB-C port.

    python tools/micovio_check.py [seconds]

Protocol taken from MicoAir's own MicoAssistant web app (index-Cz03cBRl.js,
checked 2026-11-29): "MicoLink" frames
    [0xEF, deviceId, systemId, msgId, seq, len, payload..., sum8]
with sum8 = sum of every earlier byte & 0xFF.

This script ONLY sends the app's host heartbeat (msgId 1, once per second,
same 13 bytes as MicoAssistant's Hx(0)). It never sends CMD frames
(parameter write, gyro calibration) or the "MVOUP1" firmware-update entry.
"""
import struct
import sys
import time
import glob

import serial

SOF, HDR = 0xEF, 6
PC_GCS, VIO_DEVICE = 1, 20
MSG_HEARTBEAT, MSG_VIO, MSG_DIAG = 1, 86, 89
DIAG = ["", "Motion sensor unavailable. Restart the device.",
        "Range unavailable. Check beneath the device and its surroundings.",
        "Camera unavailable. Restart the device.",
        "Positioning conditions are poor. Improve lighting or try another surface.",
        "Position unavailable. Hold the device steady.",
        "Device configuration error. Contact support.",
        "Device error. Restart the device.",
        "IMU not detected or initialization failed.",
        "IMU model or configuration not supported; update firmware.",
        "IMU extrinsic init order error; update firmware.",
        "Waiting for stable heading data."]
FLAGS = {1: "INIT", 2: "NAV_VALID", 4: "ATT_VALID", 8: "TOF_VALID"}
_seq = 0


def frame(device_id, system_id, msg_id, payload):
    global _seq
    head = bytes([SOF, device_id, system_id, msg_id, _seq & 255, len(payload)])
    _seq += 1
    body = head + payload
    return body + bytes([sum(body) & 255])


def host_heartbeat():
    t = int(time.time() * 1000) & 0xFFFFFFFF
    return frame(PC_GCS, 0, MSG_HEARTBEAT, struct.pack("<IBBBBBI", t, 0, 0, 1, 0, 1, 0))


def parse(buf):
    out = []
    while True:
        while buf and buf[0] != SOF:
            buf.pop(0)
        if len(buf) < HDR:
            return out
        n = HDR + buf[5] + 1
        if buf[5] > 100:
            buf.pop(0)
            continue
        if len(buf) < n:
            return out
        if sum(buf[:n - 1]) & 255 != buf[n - 1]:
            buf.pop(0)
            continue
        out.append((buf[1], buf[2], buf[3], bytes(buf[HDR:n - 1])))
        del buf[:n]


def vio(p):
    if len(p) != 56:
        return None
    pos = struct.unpack_from("<3f", p, 16)
    vel = struct.unpack_from("<3f", p, 28)
    att = struct.unpack_from("<3f", p, 40)
    return dict(frame="body" if p[0] == 2 else "local", flags=p[1], state=p[2],
                quality=struct.unpack_from("<b", p, 3)[0], reset=struct.unpack_from("<I", p, 12)[0],
                pos=pos, vel=vel, att=att, tof_mm=struct.unpack_from("<H", p, 52)[0],
                tof_conf=p[54], diag=p[55])


def main():
    secs = float(sys.argv[1]) if len(sys.argv) > 1 else 15
    ports = [p for p in glob.glob("/dev/cu.usbmodem*")]
    if not ports:
        sys.exit("MicoVIO not found on USB")
    s = serial.Serial(ports[0], 115200, timeout=0.05)
    buf, last_hb, t0 = [], 0, time.time()
    info, samples, diags = None, [], set()
    print(f"Listening on {ports[0]} for {secs:.0f} s (module needs ~12 s after power-on)...")
    while time.time() - t0 < secs:
        if time.time() - last_hb > 1:
            s.write(host_heartbeat())
            last_hb = time.time()
        buf.extend(s.read(4096))
        for dev, sysid, msg, p in parse(buf):
            if dev != VIO_DEVICE:
                continue
            if msg == MSG_HEARTBEAT and len(p) >= 13 and info is None:
                info = dict(model=p[4], hw=f"{p[5] // 10}.{p[5] % 10}", sw=f"{p[8]}.{p[7]}.{p[6]}")
                print(f"MicoVIO found: product model {info['model']} (2 = MicoVIO), hardware {info['hw']}, firmware {info['sw']}")
            elif msg == MSG_VIO:
                v = vio(p)
                if v:
                    samples.append((time.time(), v))
                    if v["diag"]:
                        diags.add(v["diag"])
            elif msg == MSG_DIAG and len(p) == 6 and p[0] == 1 and p[1]:
                diags.add(p[1])
    s.close()

    if info is None:
        print("No heartbeat from the MicoVIO. Unplug/replug it and try again.")
    if not samples:
        print("No position data received.")
        return
    span = samples[-1][0] - samples[0][0]
    rate = (len(samples) - 1) / span if span > 0 else 0
    last = samples[-1][1]
    q = [v["quality"] for _, v in samples]
    flags = [name for bit, name in FLAGS.items() if last["flags"] & bit]
    print(f"Position data: {len(samples)} messages, {rate:.0f} Hz")
    print(f"Quality now {last['quality']} (min {min(q)}, max {max(q)}; 0-100, -1 = none)   state {last['state']}   flags {' '.join(flags) or '-'}")
    print("Position (m)  x {:.3f}  y {:.3f}  z {:.3f}".format(*last["pos"]))
    print("Attitude (deg) roll {:.1f}  pitch {:.1f}  yaw {:.1f}".format(*last["att"]))
    print(f"Distance sensor {last['tof_mm']} mm (confidence {last['tof_conf']}%)   resets {last['reset']}")
    for d in sorted(diags):
        print("Diagnostic:", DIAG[d] if d < len(DIAG) else d)


if __name__ == "__main__":
    main()
