#!/usr/bin/env python3
"""Read-only check for the Lenovo 82NC Deep Idle / battery-full sleep fix."""
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPORT_TERMS = ("gpuRestart", "userspace_watchdog_timeout", "panic")


def read(*args):
    return subprocess.check_output(args, stderr=subprocess.DEVNULL, timeout=60).decode()


def prop(text, name):
    match = re.search(r'^\s*"' + re.escape(name) + r'" = (.*)$', text, re.M)
    return match.group(1).strip().strip('"') if match else None


def number(text, name):
    match = re.search(r'^\s*"' + re.escape(name) + r'" = ([0-9]+)', text, re.M)
    return int(match.group(1)) if match else None


def main():
    if sys.platform != "darwin":
        print("Run on the booted Mac.", file=sys.stderr)
        return 2

    args = read("/usr/sbin/sysctl", "-n", "kern.bootargs").split()
    s0ix = read("/usr/sbin/ioreg", "-rd1", "-c", "S0ixStandby", "-l")
    battery = read("/usr/sbin/ioreg", "-rn", "AppleSmartBattery", "-l")

    rtc_block = prop(s0ix, "AC RTC wake block")
    full_state = prop(s0ix, "Battery full state")
    sleep_count = number(s0ix, "Sleep count")
    gpu_reset = prop(s0ix, "GPU reset")
    external = prop(battery, "ExternalConnected")
    charging = prop(battery, "IsCharging")
    fully_charged = prop(battery, "FullyCharged")
    current = number(battery, "CurrentCapacity")
    maximum = number(battery, "MaxCapacity")

    checks = {
        "boot-arg -s0ixacnortc": "-s0ixacnortc" in args,
        "S0ixStandby AC RTC wake block armed": bool(rtc_block and rtc_block.startswith(("armed", "on"))),
        "S0ixStandby Battery full state ok": bool(full_state and full_state.startswith("ok")),
    }

    if external == "Yes" and current is not None and maximum and current * 100 >= maximum * 97:
        checks["AC near 100% reports FullyCharged=Yes"] = fully_charged == "Yes"
    else:
        checks["AC near 100% reports FullyCharged=Yes"] = True
        print("[skip] Battery is not within 3% of full on AC")

    boot = re.search(r"sec = ([0-9]+)", read("/usr/sbin/sysctl", "-n", "kern.boottime"))
    boot_epoch = int(boot.group(1)) if boot else 0
    boot_human = datetime.fromtimestamp(boot_epoch).strftime("%Y-%m-%d %H:%M:%S")
    reports = []
    for directory in (Path("/Library/Logs/DiagnosticReports"),
                      Path.home() / "Library/Logs/DiagnosticReports"):
        if not directory.is_dir():
            continue
        for path in directory.iterdir():
            if not path.is_file() or any(term not in path.name for term in REPORT_TERMS):
                continue
            if path.stat().st_mtime >= boot_epoch:
                reports.append(str(path))
    checks["no GPU Restart / WindowServer watchdog / panic since boot"] = not reports

    print("Lenovo 82NC sleep-fix check, boot", boot_human)
    print("boot-args:", " ".join(args))
    print("AC RTC wake block:", rtc_block)
    print("Battery full state:", full_state)
    print("Battery:", f"{current}/{maximum}", "FullyCharged=" + str(fully_charged),
          "IsCharging=" + str(charging))
    print("S0ixStandby Sleep count:", sleep_count, "GPU reset:", gpu_reset)

    power = read("/usr/bin/pmset", "-g", "log")
    events = []
    for line in power.splitlines():
        fields = line.split()
        if len(fields) < 4 or not fields[2].startswith("+"):
            continue
        stamp = fields[0] + " " + fields[1]
        if stamp >= boot_human and fields[3] in ("Sleep", "Wake", "DarkWake"):
            events.append(line)
    if events:
        print("Recent sleep/wake events since boot:")
        for line in events[-12:]:
            print(" ", line)

    for label, ok in checks.items():
        print("[match]" if ok else "[check]", label)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print("Incomplete sleep-fix check:", exc, file=sys.stderr)
        sys.exit(2)
