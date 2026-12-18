#!/usr/bin/env python3
"""Read-only check for the 82NC XeGuC / GuC 70 Scheduler 3 GPU fix."""
import re
import struct
import subprocess
import sys

REQUIRED_ARGS = ("-xeguc-modo3", "-xeguc-nogucrc", "-xeguc-prio", "-wex-tgl-no-posh")
FORBIDDEN_ARGS = ("-disablegfxfirmware", "-wex-tgl-gpurec", "-wex-tgl-stampfix")
LOG_TERMS = (
    "Signaling hardware error",
    "GPURestart",
    "GPU hang",
    "Internal Error (00000813",
    "userspace_watchdog",
    "CAT_ERROR",
    "ENGINE_FAILURE",
    "CONTEXT_RESET",
)


def read(*args):
    return subprocess.check_output(args, stderr=subprocess.DEVNULL, timeout=60).decode()


def scalar(text, name):
    match = re.search(r'^\s*"' + re.escape(name) + r'" = (.*)$', text, re.M)
    return match.group(1).strip().strip('"') if match else None


def dwords(text, name):
    match = re.search(r'"' + re.escape(name) + r'" = <([0-9a-fA-F]+)>', text)
    if not match:
        return None
    raw = bytes.fromhex(match.group(1))
    if len(raw) % 4:
        return None
    return struct.unpack("<" + "I" * (len(raw) // 4), raw)


def main():
    if sys.platform != "darwin":
        print("Run on the booted Mac.", file=sys.stderr)
        return 2

    args = read("/usr/sbin/sysctl", "-n", "kern.bootargs").split()
    root = read("/usr/sbin/ioreg", "-l", "-d1", "-w0")
    loaded = read("/usr/bin/kmutil", "showloaded", "--list-only")
    boot_log = read("/usr/bin/log", "show", "--last", "boot", "--style", "compact")

    xeguc = scalar(root, "XeGuC")
    sched = scalar(root, "G15Sched4")
    seen = scalar(root, "G15XeGuCSeen")
    posh = scalar(root, "TGLPOSHOff")
    repair = scalar(root, "TGLPOSHRepairReady")
    push = dwords(root, "G15M3Push") or ()
    vigia = dwords(root, "G15M3Vigia") or ()
    e7 = dwords(root, "G15Guc70E7") or ()
    cat = dwords(root, "G15Guc70Cat") or ()

    checks = {
        "loaded XeGuC 0.2.0": bool(re.search(r"io\.github\.rodgod-rr\.XeGuC\s+\(0\.2\.0\)", loaded)),
        "loaded XeGuCFirmware 0.1.0": bool(re.search(r"io\.github\.rodgod-rr\.XeGuCFirmware\s+\(0\.1\.0\)", loaded)),
        "XeGuC = Swapped70": bool(xeguc and xeguc.startswith("Swapped70")),
        "G15Sched4 = Requested3": sched == "Requested3",
        "G15XeGuCSeen = Yes": seen == "Yes",
        "TGLPOSHOff = Yes": posh == "Yes",
        "TGLPOSHRepairReady = Yes": repair == "Yes",
    }
    for arg in REQUIRED_ARGS:
        checks[f"boot-arg {arg}"] = arg in args
    for arg in FORBIDDEN_ARGS:
        checks[f"boot-arg {arg} removed"] = arg not in args

    checks["G15M3Push present"] = len(push) >= 8 and push[0] > 0
    checks["G15M3Push GuC not-ready = 0"] = len(push) >= 8 and push[6] == 0
    checks["G15M3Vigia stalls = 0"] = len(vigia) >= 2 and vigia[1] == 0
    checks["G15Guc70E7 CAT/context/engine/stamp failures = 0"] = bool(
        len(e7) >= 31 and e7[0] == 0 and e7[5] == 0 and e7[7] == 0
        and e7[19] == 0 and e7[30] == 0
    )
    checks["G15Guc70Cat log empty"] = bool(cat) and all(v == 0 for v in cat)
    checks["no GPU hang / reset / Metal abort in this boot log"] = not any(
        term in boot_log for term in LOG_TERMS
    )

    print("Lenovo 82NC XeGuC check")
    print("XeGuC:", xeguc)
    print("Scheduler:", sched, "| GuC mode:", scalar(root, "G15Guc70"))
    if len(push) >= 8:
        print("Scheduler 3 submissions:", push[0], "| longest us:", push[1],
              "| slow:", push[2], "| checks:", push[5], "| not-ready:", push[6])
    if len(vigia) >= 2:
        print("Watchdog scans:", vigia[0], "| stalls:", vigia[1])
    if len(e7) >= 31:
        print("CAT:", e7[0], "| context resets:", e7[5], "| engine failures:", e7[7],
              "| GuC recoveries:", e7[10], "| stamp timeouts:", e7[19],
              "| last trigger:", e7[24])
    for label, ok in checks.items():
        print("[match]" if ok else "[check]", label)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, LookupError, struct.error, subprocess.SubprocessError) as exc:
        print("Incomplete XeGuC check:", exc, file=sys.stderr)
        sys.exit(2)
