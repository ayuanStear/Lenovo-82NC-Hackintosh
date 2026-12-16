#!/usr/bin/env python3
"""Compare a running macOS boot with the 82NC AUO eDP reference capture."""
import json
import plistlib
import re
import struct
import subprocess
import sys


BUILD = "5C948669-D9C8-3F7D-8880-427A1812778A"
ARG = "-wex-tgl-edp-legacy"
FLAGS = {
    "WEXTGLLegacyRateRequested": True,
    "WEXTGLTrainingRateReady": False,
    "WEXDPChannelEqualizationReady": True,
    "TGLWEGRoutePathObservations": True,
}


def read(*args):
    return subprocess.check_output(args, stderr=subprocess.DEVNULL, timeout=60)


def trace(data):
    # TGLDPCDRecord in kern_xe.cpp. Ignore addresses, thread IDs and other ports.
    if not data or len(data) % 80:
        return []
    events = []
    for offset in range(0, len(data), 80):
        fields = struct.unpack_from("<16I", data, offset + 16)
        _, reg, length, write, done, result, count = fields[:7]
        if fields[12] != 0 or not done or reg not in (0x100, 0x115, 0x202):
            continue
        start = offset + 48
        payload = data[start:start + count] if count <= min(length, 16) else b""
        events.append((write, reg, result, payload))
    return events


def matches_capture(events):
    # Match the first full training sequence seen on the reference display.
    expected = [(1, 0x100, b"\x14\x84"), (0, 0x202, b"\x11\x11\x80"),
                (0, 0x202, b"\x77\x77\x81"), (0, 0x100, b"\x14\x84")]
    step = 0
    for write, reg, result, data in events:
        if write and reg == 0x115:
            return False
        if step == len(expected):
            continue
        kind, address, prefix = expected[step]
        if (write, reg) == (kind, address) and not result and data.startswith(prefix):
            step += 1
    return step == len(expected)


def main():
    if sys.platform != "darwin":
        print("Run on the booted Mac.", file=sys.stderr)
        return 2
    loaded = read("/usr/bin/kmutil", "showloaded", "--list-only").decode()
    match = re.search(r"org\.b00t0x\.WhateverXe\s+\(([^)]+)\)\s+([0-9A-Fa-f-]+)", loaded)
    if not match:
        print("WhateverXe was not found in the loaded kext list.")
        return 1
    version, uuid = match.groups()
    print("WhateverXe", version, uuid)
    args = read("/usr/sbin/sysctl", "-n", "kern.bootargs").decode().split()
    root = plistlib.loads(read("/usr/sbin/ioreg", "-a", "-l", "-d", "1"))
    if isinstance(root, list):
        root = root[0]
    checks = {"Reference build": uuid.upper() == BUILD, ARG: ARG in args}
    for key, target in FLAGS.items():
        checks[f"{key} = {target}"] = root.get(key) == target
    checks["DDI 0 native HBR2 x4 trace"] = matches_capture(trace(root.get("WhateverXeDPCDFirst")))
    displays = json.loads(read("/usr/sbin/system_profiler", "-json", "SPDisplaysDataType"))
    checks["2880 x 1800 internal panel online at 90 Hz"] = False
    for gpu in displays["SPDisplaysDataType"]:
        for panel in gpu.get("spdisplays_ndrvs", []):
            if panel.get("spdisplays_connection_type") != "spdisplays_internal":
                continue
            pixels = panel.get("spdisplays_pixelresolution") or panel.get("_spdisplays_pixels", "")
            ui = panel.get("spdisplays_resolution") or panel.get("_spdisplays_resolution", "")
            print("Internal panel", pixels, ui)
            if (panel.get("spdisplays_online") == "spdisplays_yes"
                    and re.search(r"2880\s*[x×]\s*1800", pixels)
                    and re.search(r"@\s*90(?:[.,]0+)?\s*Hz", ui, re.I)):
                checks["2880 x 1800 internal panel online at 90 Hz"] = True
    for label, ok in checks.items():
        print("[match]" if ok else "[check]", label)
    log = read("/usr/bin/log", "show", "--last", "boot", "--info", "--style", "compact",
               "--predicate", 'process == "kernel" AND eventMessage CONTAINS "[IGFB]"')
    if b"[IGFB]" not in log:
        print("No IGFB boot log available. The check is incomplete.")
        return 2
    for term in (b"Phase 1 of link training failed", b"FB0: Hardware mode set failed",
                 b"FB0 is not enabled"):
        print(log.count(term), term.decode())
        checks[term] = term not in log
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, LookupError, TypeError, plistlib.InvalidFileException,
            subprocess.SubprocessError) as exc:
        print("Incomplete display check:", exc, file=sys.stderr)
        sys.exit(2)
