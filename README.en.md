# Lenovo 82NC Hackintosh EFI · Core i5-11320H · 16 GB · 512 GB SK hynix PC711

[![OpenCore](https://img.shields.io/badge/OpenCore-1.0.8-1ac3d4)](https://github.com/acidanthera/OpenCorePkg)
[![macOS](https://img.shields.io/badge/macOS-Sequoia%2015-fcd297)](https://www.apple.com/macos/macos-sequoia/)
[![Last Commit](https://img.shields.io/github/last-commit/ayuanStear/Lenovo-82NC-Hackintosh.svg?color=orange&label=last%20commit)](https://github.com/ayuanStear/Lenovo-82NC-Hackintosh/commits/main/)
[![Status](https://img.shields.io/badge/status-experimental-orange)](docs/efi-inventory.md)

[简体中文](README.md) · English

Machine-state record updated December 18, 2026. The target is macOS Sequoia 15.8.3 (24H241, Intel x86_64) with OpenCore 1.0.8 and SMBIOS `MacBookPro16,2`. This repository records the Lenovo 82NC EFI, ACPI, drivers, patches, versions, configuration, validation evidence and known issues, plus a sanitized EFI seed and online completion script.

> This profile targets the Lenovo 82NC hardware, BIOS and system drivers listed below. Read the [EFI inventory](docs/efi-inventory.md), generate your own SMBIOS and keep a bootable USB drive available.

> [!IMPORTANT]
> **This repository provides a sanitized EFI seed.** Run `python3 scripts/complete-efi.py` to fetch the missing files, then verify the result as described below. The completed public EFI still needs a boot test. Hardware results below apply to the specific USB or internal EFI tested on each date.
>
> **December 18, 2026 · XeGuC Scheduler 3 fixes the severe UI stall, flicker and GPU hang**
>
> The previous profile forced Apple's Host Scheduler with `-disablegfxfirmware`. On this Tiger Lake GPU, the RCS could stop in a batch/`PIPE_CONTROL`, abort Metal work and leave WindowServer waiting 8–9 seconds for GPU recovery; this appeared as severe UI stalling, flicker and a complete freeze. The template now uses `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext` + `XeGuC 0.2.0` + `XeGuCFirmware 0.1.0` (Intel `tgl_guc_70.bin` 70.49.5, Scheduler 3), and removes `-disablegfxfirmware`, `-wex-tgl-gpurec` and `-wex-tgl-stampfix`. The first observation window recorded roughly 560k scheduler submissions, `stalls=0`, zero GPU hang / GPURestart / Metal `00000813` / WindowServer watchdog entries, and a `0.965s` Deep Idle wake. See [XeGuC Scheduler 3 notes](docs/xeguc-scheduler3-gpu-fix.md#english).
>
> **December 18, 2026 · LPSS, lid, power-button and Wi-Fi wake fixes**
>
> `S0ixStandby 0.10.6` adds `-s0ixlpssd3`, `-s0ixtpmidle`, `-s0ixpwrbtnwake`, `-s0ixd3` and a local Wi-Fi D0 wake patch. `SSDT-LIDWAKE.aml` adds a Darwin-only EC GPE `0x6e` `_PRW` to `LID0`. After Deep Idle, all three LPSS I²C controllers recovered from D3 and Wi-Fi logged sleep D3 → wake D0 restore OK. `AirportItlwm` is updated to PR #44 + 82NC wakefix v2, fixing the IO80211/WCL race where scan/join arrived before the driver became ready. Real S0ix residency is still not achieved: `PC10=0%`, `SLP_S0 residency=0`, and `CNVI` remains the halt blocker. See [input/power/LPSS wake fixes](docs/s0ix-input-wake-fixes.md#english) and [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md#english).
>
> **December 18, 2026 · eDP Doze → Wake Phase 2 training retry**
>
> The first display wake after Doze could occasionally hit `Phase 2 of link training failed` and `FB0: Hardware mode set failed`, while a second training attempt about 0.1 s later succeeded. Because AGDC had already taken the display offline, CoreDisplay lost the display capabilities and the screen stayed black or ignored several wake attempts. The revised WhateverXe build detects the failure and replays a complete `Doze → Wake` (`native(1)` then `native(2)`) inside the same `setFramebufferPowerState` call; a hit publishes `WEXTGLPanelWakeRetry`. The reference machine then completed a 274-second AC sleep with `0.936s` wake time and no Phase 2, hardware modeset or capability-loss entries. See [eDP Phase 2 wake retry](docs/tgl-panel-wake-phase2-retry.md#english).
>
> **December 16, 2026 · Historical fixes**
>
> Near full charge on AC, the EC stopped just below the full threshold and macOS issued an automatic DarkWake every 4–5 minutes; repeated Tiger Lake resumes exposed the RCS hang more readily. That chain is now blocked by `-s0ixacnortc`, [SSDT-BATFULL-82NC.aml](EFI/OC/ACPI/SSDT-BATFULL-82NC.aml) and a BAT1 `_BST → XBST` patch. The 82NC AUO panel still uses [`-wex-tgl-edp-legacy`](docs/whateverxe-0.9.0-edp.md#english) with WhateverXe Graphics 0.4.6 to restore 2880 × 1800 at 90 Hz. See [Deep Idle sleep/wake notes](docs/s0ix-sleep-wake-fix.md#english) and [eDP compatibility notes](docs/whateverxe-0.9.0-edp.md#english).

## Current status

The December 18 check covered XeGuC Scheduler 3, display recovery, Deep Idle/LPSS/Wi-Fi wake and file integrity. Other results remain from the dated tests below.

### Working

- [x] Intel Core i5-11320H and 16 GB RAM detected
- [x] Iris Xe `8086:9A49` with Metal 2; internal 2880 × 1800 display, UI 1440 × 900 @ 90 Hz
- [x] XeGuC 0.2.0 / GuC 70.49.5 / Scheduler 3: `XeGuC = Swapped70`, `G15Sched4 = Requested3`, `G15Guc70 = External`
- [x] The first December 18 window had zero GPU hang, GPURestart, Metal `00000813` or WindowServer watchdog reports; about 560k scheduler submissions with `stalls=0`
- [x] December 18 Deep Idle wake took `0.965s`; all three LPSS I²C controllers completed D3 → D0 and Wi-Fi completed sleep D3 → wake D0 restore OK
- [x] PS/2 keyboard and ELAN I²C HID touchpad chain; battery, AC power and SK hynix PC711 NVMe detected
- [x] Integrated camera and built-in audio/TGLDmic devices enumerated
- [x] Intel AX201 Wi-Fi connects; PR #44 + wakefix v2 logged the complete `resetBegin → ready → resumeScan → scanStart` wake trace
- [x] Intel AX201 Bluetooth controller detected
- [x] Historical two AC Deep Idle cycles on December 16, 2026 (207 s and 412 s) had zero automatic DarkWakes and no new GPU Restart
- [x] WhateverXe RenderWait, Panel WakePLL, CSB12, InputWake, POSH disable/repair and `Wa_1409804808` flags ready
- [x] eDP Doze → Wake Phase 2 training retry: a December 18, 2026 274-second AC sleep woke in `0.936s` with no Phase 2, hardware modeset or CoreDisplay capability-loss entries
- [ ] Repeated lid-open, power-button, touchpad-only, overnight and battery-only wake tests remain pending
- [ ] Speaker, headphone, microphone recording and Bluetooth audio require real-device tests
- [ ] FaceTime, iMessage, App Store, Apple Music/TV and other iServices are not validated

### Fixed or partially fixed

| Issue | Current result | Evidence |
| --- | --- | --- |
| Severe UI stall, flicker, complete freeze / GPU hang | Switched to XeGuC 0.2.0 + GuC 70.49.5 + Scheduler 3 and removed host-scheduler `-disablegfxfirmware` plus experimental `-wex-tgl-gpurec` / `-wex-tgl-stampfix`; see [XeGuC notes](docs/xeguc-scheduler3-gpu-fix.md#english) | About 560k submissions, 8,670 watchdog scans, `CAT/context/engine/stamp = 0`, zero GPU hang / GPURestart / Metal `00000813` / WindowServer watchdog |
| Automatic DarkWake every 4–5 minutes near full AC charge | `-s0ixacnortc` blocks AC RTC maintenance wake; [SSDT-BATFULL-82NC.aml](EFI/OC/ACPI/SSDT-BATFULL-82NC.aml) fixes the 3479/3479 full-charge state | Historical two AC Deep Idle cycles (207/412 s) had zero automatic DarkWakes and 0.815/0.833 s wakes |
| Occasional 11–14 s Deep Idle wake and I²C-HID timeouts | S0ixStandby 0.10.6 `-s0ixlpssd3` puts LPSS I²C into D3hot before halt and restores it first on wake | December 18 wake `0.965s`; 00:15.0 / 00:15.1 / 00:15.3 all recorded D3 → D0 |
| Clamshell close/open did not wake the system | Added [SSDT-LIDWAKE.aml](EFI/OC/ACPI/SSDT-LIDWAKE.aml), adding a Darwin-only `_PRW → EC GPE 0x6e` to `\_SB.PC00.LPCB.H_EC.LID0` | AML enabled and structurally checked; repeated lid open/close still needs hardware validation |
| Power-button wake route unverified | Added `-s0ixpwrbtnwake`; S0ixStandby recognizes `\_SB.PWRB`, `_PRW GPE 0x43` and FADT low-power S0 idle | Configured; real lid-close/sleep power-button wake still needs testing |
| CNVi stayed in D3 at sleep and did not return to D0 promptly | Local S0ixStandby 0.10.6 patch snapshots the PCI config header, forces D0 in the wake action and restores BAR/command | 10:38:48 log records sleep D3 → wake D0 restore OK |
| AX201 scan/join ran before driver ready on wake | AirportItlwm PR #44 + [wakefix v2](patches/airportitlwm-wakefix-v2.patch) restores native reset/ready order, starts `enableAdapter()` earlier and adds an explicit wake hold | `WEXWCLWakeFix = early-reset-v2`, complete wake trace, `WEXWCLWakeHold = No` |
| Phone hotspot did not auto-join / iCloud restored stale networks | macOS stored the hotspot as `PersonalHotspot=True` + `AutoJoinDisabled=True`; Auto-Join was re-enabled and stale networks were removed with `networksetup` | `disabled=0`; saved networks reduced from 32 to 14 |
| Black internal screen on 0.9.0 boot | The [custom eDP option](docs/whateverxe-0.9.0-edp.md#english) restores native rate programming and retains DP lane alignment checks | The first upgrade logged five phase 1 failures. With the option enabled, the link trained on the first attempt |
| PSR/VBL display freeze after display wake | `-nopsr` plus WhateverXe RenderWait / `Wa_1409804808` | One 14m36s run on December 1 had no new VBL timeout or GPU reset |

## Known defects and unresolved issues

1. **AWDL is unavailable.** The `awdl0` interface does not exist; AirDrop, Handoff, Universal Clipboard and Continuity Camera are not reliable.
2. **Full Wi-Fi scans remain slow.** A full scan takes about nine seconds and an immediate second scan returns `Resource busy`. `itlwm_scanout=360` is not merged or included.
3. **Some CoreWLAN queries fail.** While connected, the driver may still report `Failed to query current SSID/BSSID`, or `networksetup -getairportnetwork` may say it is not associated.
4. **S0ix residency is not achieved.** The current `Last halt C-state percent` is `PC8=99%, PC10=0%`, `SLP_S0 residency=0 us`, and the latest halt blocker is `CNVI`. Deep Idle wake latency, LPSS D3 and Wi-Fi D0 are improved, but real PC10/SLP_S0 residency remains unresolved.
5. **A few display-recovery warnings remain.** The current boot still logged a few `Wait for VBL timed out`, `scanline not advancing`, `AUX timeout` and `Flip called without enabling VBL` entries. They were not accompanied by GPU hang or GPURestart, but may cause brief display artifacts and need further observation.
6. **The G15 Metal ad-hoc patches are not installed.** They re-sign bundles under `/Library/GPUBundles`, while this machine trusts a fixed CA through AMFIAnchor; ad-hoc signing may prevent the graphics bundles from loading. Heavy Metal/compute workloads remain a separate validation item.
7. **Long-term GPU stability needs more testing.** The first December 18 window and one Deep Idle cycle produced no GPU hang/GPURestart/watchdog, but repeated sleep, overnight, battery-only, clamshell and sustained heavy-load runs remain unverified.
8. **iServices are unvalidated.** With AirportItlwm as `en0`, iMessage, FaceTime, App Store and related Apple services may be affected by network-device properties and upstream limitations.
9. **WPA2/WPA3 transition mode remains risky.** Prefer WPA2-only for phone hotspots; WPA3-only is untested.
10. **The OpenCore core is DEBUG.** `BOOTx64.efi` / `OpenCore.efi` are OpenCore 1.0.8 DEBUG while OpenCanopy is RELEASE; this is not an all-RELEASE OpenCore distribution.
11. **Historical release.** The `82nc-2026.12.01` asset predates `-nopsr`, PR #44 Wi-Fi, 0.9.0 eDP and the XeGuC update. Use the matching files from `main`.
12. **SSDT-LIDWAKE has an EC-wake side effect.** Because `LID0` uses EC GPE `0x6e`, battery, AC, charging or thermal EC events may also wake the machine. This is the tradeoff when native `LID0._PRW` is absent.

## Validation still pending

- Repeated cold boot, display off/on, repeated sleep, overnight, battery-only, lid open/close and automatic sleep
- Lid open, power-button, touchpad-only wake and wake from a real clamshell state
- Heavy Metal/compute, preview, long video/DRM, external-display hot plug and sleep/wake
- Actual S0ix/PC10 residency and battery life
- Cold-boot time after the final Auto-Join setting and Wi-Fi throughput
- Speaker, headphone jack, microphone recording, Bluetooth pairing and audio
- Thunderbolt/USB4 hot plug, USB mapping/hot plug and automatic brightness
- FileVault, full SIP, Recovery and internal EFI dual boot without the USB drive
- FaceTime, iMessage, App Store, AirDrop, Handoff and Sidecar

## EFI overview

| Item | Current value |
| --- | --- |
| OpenCore | 1.0.8, DEBUG core + RELEASE OpenCanopy |
| System | macOS Sequoia 15.8.3 (24H241) |
| SMBIOS | `MacBookPro16,2` |
| Kexts | 31 Kernel Add entries; 27 enabled (22 top-level bundles + 5 plugins), 4 disabled fallbacks |
| ACPI | 10 enabled SSDTs |
| OpenCore drivers | `OpenRuntime.efi`, `OpenHfsPlus.efi`, `OpenCanopy.efi` |
| Disabled fallback | WhateverGreen, NVMeFix, USBToolBox, UTBDefault |
| Graphics | [WhateverXe 0.9.0 82NC XeGuC](docs/xeguc-scheduler3-gpu-fix.md#english) + `XeGuC 0.2.0` + `XeGuCFirmware 0.1.0` (GuC 70.49.5, Scheduler 3) + WhateverXe Graphics 0.4.6 |
| Local patches | WhateverXe G15/XeGuC/82NC, eDP Doze/Wake Phase 2 retry, AirportItlwm wakefix v2, S0ixStandby 0.10.6 Wi-Fi D0, TGLDmic HAL/Siri, SSDT-BATFULL, SSDT-LIDWAKE and ACPI `_BST → XBST` |
| AirportItlwm | 2.4.0 PR #44 `59cec91` + wakefix v2, `fw: 77.563a6e92.0`, binary SHA-256 `b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de` |
| Active-file hashes | 40 entries; `active-files.sha256` matches the live boot partition |
| Local backups | The internal EFI retains older drivers for rollback. The public seed includes only the selected WhateverXe and wakefix components |
| Detailed inventory | [EFI inventory and configuration](docs/efi-inventory.md#english) · [XeGuC Scheduler 3](docs/xeguc-scheduler3-gpu-fix.md#english) · [eDP Phase 2 wake retry](docs/tgl-panel-wake-phase2-retry.md#english) · [input/power/LPSS wake](docs/s0ix-input-wake-fixes.md#english) · [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md#english) · [historical Deep Idle fix](docs/s0ix-sleep-wake-fix.md#english) |

## Hardware

| Item | Recorded configuration |
| --- | --- |
| Model and BIOS | Lenovo 82NC, FJCN75WW (March 17, 2023) |
| CPU | Core i5-11320H (Tiger Lake-H35, 4 cores and 8 threads) |
| Memory | 16 GB |
| Storage | 512 GB SK hynix PC711 / HFS512GDE9X084N PCIe NVMe SSD |
| Integrated GPU | Iris Xe 96 EU, PCI `8086:9A49`, revision `03`, with Metal 2 |
| Internal display | AUO eDP, 2880 × 1800, scaled to 1440 × 900 at 90 Hz |
| Keyboard and touchpad | PS/2 keyboard. ELAN I²C HID touchpad at `\_SB.PC00.I2C1.TPD0`, address `0x15` |
| Wireless and audio | Intel AX201, Realtek ALC287, Intel digital microphone |
| OpenCore SMBIOS model | `MacBookPro16,2` (spoofed identity, not the physical model) |


### Compatibility scope

| Scope | Description |
| --- | --- |
| Closest match | Lenovo 82NC, BIOS FJCN75WW, i5-11320H, Iris Xe 96 EU, AX201 A0F0 |
| Reference only | Other 82NC variants with a different panel, touchpad, Wi-Fi module or BIOS; ACPI, USB and PCI paths must be rechecked |
| Not a direct fit | Other Lenovo models, different GPUs/ECs/Wi-Fi cards, or a Sequoia install without the WhateverXe-Graphics system components |

Device paths, `_CRS → XCRS`, PEPD, PNLF, TPD0, CNVi and audio layout in this EFI are specific to this recorded machine. They are not a generic configuration for all 82NC systems.

## Download and complete the EFI

[Download the current main ZIP](https://github.com/ayuanStear/Lenovo-82NC-Hackintosh/archive/refs/heads/main.zip) · [View the older 82nc-2026.12.01 release](https://github.com/ayuanStear/Lenovo-82NC-Hackintosh/releases/tag/82nc-2026.12.01)

> **Upgrading an existing EFI**  Back up your own `config.plist` and drivers. Select `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext`, keep your own SMBIOS, and synchronize the `Kernel → Add` order plus `XeGuC.kext`, `XeGuCFirmware.kext`, `AirportItlwm.kext`, `S0ixStandby.kext` and `SSDT-LIDWAKE.aml`. The new graphics route uses `-xeguc-modo3 -xeguc-nogucrc -xeguc-prio`; do not combine it with `-disablegfxfirmware`, `-wex-tgl-gpurec` or `-wex-tgl-stampfix`.

**First-time assembly**  Run these commands in the extracted `main` directory or the root of your checkout.

```sh
shasum -a 256 -c SHA256SUMS.txt
python3 scripts/complete-efi.py
```

[`scripts/complete-efi.py`](scripts/complete-efi.py) retrieves the [`UPSTREAM.tsv`](UPSTREAM.tsv)-pinned OcBinaryData Resources, the official XeGuC 0.2.0 release ZIP and the missing upstream PC711Probe, Intel Bluetooth, BlueToolFixup, ECEnabler, VoodooPS2, VoodooI2C and Dortania `SSDT-PLUG-DRTNIA.aml`. OpenCanopy resources are pinned to [OcBinaryData `640e7e9240938f2529e725351e1e1150dc3569db`](https://github.com/acidanthera/OcBinaryData/tree/640e7e9240938f2529e725351e1e1150dc3569db/Resources) and are fetched by the user rather than redistributed in this repository.

AirportItlwm PR #44 + 82NC wakefix v2 and the locally patched S0ixStandby 0.10.6 are shipped directly in the EFI seed; `UPSTREAM.tsv` no longer downloads the AirportItlwm Actions artifact through `nightly.link`. Source rebuilds use the [AirportItlwm wakefix v2 patch](patches/airportitlwm-wakefix-v2.patch) and the [S0ixStandby Wi-Fi D0 patch](patches/s0ixstandby-wifi-d0.patch). See [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md#english).

The target input stack requires an upstream [VoodooI2C commit `927797d`](https://github.com/VoodooI2C/VoodooI2C/commit/927797d) build, **not the stable 2.9.1 release**. [`UPSTREAM.tsv`](UPSTREAM.tsv) pins Dortania build-repo's [`VoodooI2C-927797d/release.zip`](https://github.com/dortania/build-repo/releases/download/VoodooI2C-927797d/release.zip), which the completion script retrieves and verifies. Treat the profile as assembled only when this build is present and all post-assembly hashes below pass.

## Repository EFI contents and provenance

| Item | Source and validation boundary |
| --- | --- |
| [`EFI/BOOT/BOOTx64.efi`](EFI/BOOT/BOOTx64.efi), [`EFI/OC/OpenCore.efi`](EFI/OC/OpenCore.efi), [`OpenRuntime.efi`](EFI/OC/Drivers/OpenRuntime.efi) | From the previously saved EFI staging. The build identifies OpenCore 1.0.8 **DEBUG** core, not RELEASE |
| [`OpenCanopy.efi`](EFI/OC/Drivers/OpenCanopy.efi) and Resources | OpenCanopy is OpenCore 1.0.8 **RELEASE**; Resources are fetched by the completion script from the pinned OcBinaryData commit above |
| [Kexts](EFI/OC/Kexts/) and [ACPI](EFI/OC/ACPI/) | The seed includes WhateverXe 0.9.0 82NC XeGuC, AirportItlwm wakefix v2, S0ixStandby 0.10.6, SSDT-BATFULL and SSDT-LIDWAKE. `XeGuC.kext` / `XeGuCFirmware.kext` are fetched by the completion script from the official 0.2.0 ZIP. Verify 40 entries with [active-files.sha256](active-files.sha256) after assembly |
| [`EFI/OC/config.plist`](EFI/OC/config.plist) | Sanitized public configuration generated from [config.template.plist](config.template.plist); it is not the private configuration with machine identity values |
| TGLDmic system package | [`downloads/TGLDmic-0.5.0-Siri-Fix.pkg`](downloads/TGLDmic-0.5.0-Siri-Fix.pkg) is an unsigned HAL-only installer. Source changes are in [`patches/tgldmic-halsiri.patch`](patches/tgldmic-halsiri.patch) |
| Source and verification materials | [ACPI DSL](acpi/), [EFI inventory](docs/efi-inventory.md), [XeGuC Scheduler 3](docs/xeguc-scheduler3-gpu-fix.md#english), [input/power/LPSS wake](docs/s0ix-input-wake-fixes.md#english), [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md#english), [WhateverXe patch](patches/whateverxe-0.9.0-lenovo-82nc.patch), [AirportItlwm patch](patches/airportitlwm-wakefix-v2.patch), [S0ixStandby patch](patches/s0ixstandby-wifi-d0.patch), [SHA256SUMS.txt](SHA256SUMS.txt) and related licenses |

The DEBUG core plus RELEASE OpenCanopy combination preserves the provenance of the files found on the machine and is not an official all-RELEASE OpenCore distribution. To convert to all-RELEASE, replace `BOOTx64.efi`, `OpenCore.efi`, OpenCore drivers and Resources as one matching set, rerun `ocvalidate`, and repeat the USB boot test.

## Generate a unique SMBIOS before use

The public configuration omits the original machine's `MLB`, `SystemSerialNumber`, `SystemUUID`, and `ROM`. Before the first boot, generate a **unique** identity for your own computer and enter it in `EFI/OC/config.plist`:

1. Keep `SystemProductName=MacBookPro16,2`. Use OpenCorePkg's `macserial`, GenSMBIOS, or another trusted tool to generate a matching `MLB` and `SystemSerialNumber`.
2. Generate a new `SystemUUID` and use a unique six-byte value for `ROM`. Never copy values belonging to this repository's maintainer or another computer.
3. Run `ocvalidate` again after editing. Never commit a populated private `config.plist`, NVRAM export, or system log to a public repository.

Blank or zero identity values are safe for distribution but are not a shared identity that multiple users should run in daily use.

## System-side macOS prerequisites not bundled in the EFI

Copying the EFI alone does not reproduce the current Iris Xe acceleration or digital-microphone environment. The target macOS installation also requires:

1. [WhateverXe-Graphics 0.4.6](https://github.com/b00t0x/WhateverXe-Graphics/releases), which installs the system-side TGL graphics drivers, `AppleIntelTGLCompat`, and related GPU bundles.
2. TGLDmic. In addition to the EFI kext, the system-side HAL audio driver is required. The bundled [`TGLDmic-0.5.0-Siri-Fix.pkg`](downloads/TGLDmic-0.5.0-Siri-Fix.pkg) is an **unsigned, HAL-only** installer that restarts CoreAudio; it does not replace the TGLDmic kext in the EFI. Verify it against [SHA256SUMS.txt](SHA256SUMS.txt) and review the [HAL/Siri patch](patches/tgldmic-halsiri.patch) and [TGLDmic upstream](https://github.com/labrouss/TGLDmic) before installation.

This repository does not redistribute the proprietary Apple TGL binaries that WhateverXe-Graphics installs under `/Library/Extensions`, `/Library/GPUBundles`, and related locations. Obtain them through the upstream project and follow its instructions for SIP, Authenticated Root, and cache updates. Without those system-side components, the WhateverXe and TGLDmic entries in the EFI cannot provide the same functionality by themselves.

These commands show the package receipts used on the recorded machine. Package identifiers or versions may change upstream, so also consult the matching release notes:

```sh
pkgutil --pkg-info org.b00t0x.WhateverXe.Common
pkgutil --pkg-info org.b00t0x.WhateverXe.Sequoia
pkgutil --pkg-info com.labrouss.TGLDmic.driver.pkg
```

## Verify the release seed and assembled profile

Use `SHA256SUMS.txt` for the seed before assembly. After the completion script runs, check the 40 files in the December 18 baseline with `active-files.sha256`.

```sh
shasum -a 256 -c SHA256SUMS.txt
python3 scripts/complete-efi.py
plutil -lint EFI/OC/config.plist
(
  cd EFI/OC
  shasum -a 256 -c ../../active-files.sha256
)
/path/to/OpenCore-1.0.8/Utilities/ocvalidate/ocvalidate EFI/OC/config.plist
```

Personalizing your SMBIOS changes the hash of `config.plist`. Rerun `ocvalidate` after editing. Checksums and configuration checks establish file integrity and structure. A USB boot test is still required.

## Use or manually rebuild the USB EFI

1. Use a Lenovo 82NC with the matching BIOS. Download the `main` ZIP or check out that branch, verify `SHA256SUMS.txt`, and run `python3 scripts/complete-efi.py`; do not copy the incomplete [EFI seed](EFI/) to a boot drive. To rebuild a pure RELEASE setup from [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg), use matching versions of `BOOTx64.efi`, `OpenCore.efi`, `OpenRuntime.efi`, `OpenCanopy.efi`, and Resources as one set rather than replacing only one core file.
2. Generate the unique SMBIOS described above. The template preserves the active ACPI match bytes, load order, kernel version ranges, device properties, quirks, and boot arguments while removing machine identity values.
3. Keep the plist's `BundlePath` values and load order. Entries under `Contents/PlugIns` come from their parent bundles; AML files belong in `EFI/OC/ACPI`. Use the [ACPI source](acpi/) and [enabled-file hashes](active-files.sha256) for comparison.
4. Confirm that the completed result contains XeGuC 0.2.0, XeGuCFirmware 0.1.0 and the target `927797d` VoodooI2C build, complete the system-side prerequisites above, and run the 40 post-assembly hashes, `plutil`, and `ocvalidate` checks.
5. Perform the first boot only from a spare USB drive. Check cold boot, the internal display, touchpad, Metal, audio, XeGuC Scheduler 3 and sleep/wake in order. Test Windows through its existing firmware Windows Boot Manager entry. Do not overwrite your only bootable internal EFI until the USB setup is stable; after deployment, separately test both operating systems with the USB drive removed.

The template uses `SecureBootModel=Disabled` and a custom `csr-active-config` for this WhateverXe-Graphics setup. The tested system had relaxed kext-signing and filesystem protections.

### Enabled kexts

The plist specifies the complete load order; child plugins appear in order within each row. The current order begins `Lilu → AMFIAnchor → AMFIAnchorInjector → WhateverXe → XeGuC → XeGuCFirmware → PC711Probe → ...`.

| Component | Tested version | Purpose and source |
| --- | --- | --- |
| Lilu | 1.7.2 | Patch framework. [Lilu](https://github.com/acidanthera/Lilu) |
| AMFIAnchor / AMFIAnchorInjector | 0.1.2 / 1.0.0 | Signing anchor and codeless provider required by WhateverXe-Graphics. [AMFIAnchor](https://github.com/b00t0x/AMFIAnchor) |
| WhateverXe | 0.9.0 · 82NC XeGuC | `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext`. Includes XeGuC support, native eDP, Panel WakePLL, InputWake, RenderWait, `Wa_1409804808`, CSB12, POSH repair and Doze/Wake Phase 2 retry. Binary SHA-256 `9b0fc895691dc964cf085811c5000cde99fb90c880c76009746e1cf591b90727` |
| XeGuC | 0.2.0 | GuC 70 layer, Scheduler 3, SLPC, context/engine reset and sleep recovery; fetched by the completion script from the official release ZIP. Binary SHA-256 `8ed854d2c1164eb2147223adf08ed7c4e41008f6be55b817c5d352761c840636` |
| XeGuCFirmware | 0.1.0 | Intel `tgl_guc_70.bin` 70.49.5; fetched by the completion script from the same release ZIP. Binary SHA-256 `81bdc2b493d7537d713d8cc5c5b64c61090f5f91b7ca64b6901f3e742b496ac5` |
| PC711Probe | 1.8.1 | Supports the SK hynix PC711 SSD and is retrieved by the completion script; its original-machine hash can be checked after assembly. [PC711Probe v1.8.1](https://github.com/hrx114514x/PC711Probe/releases/tag/v1.8.1) |
| VirtualSMC / SMCBatteryManager | 1.3.8 | SMC emulation and battery status. [VirtualSMC](https://github.com/acidanthera/VirtualSMC) |
| CpuTscSync | 1.1.2 | CPU time stamp counter synchronization. [CpuTscSync](https://github.com/acidanthera/CpuTscSync) |
| VoodooPS2Controller / Keyboard / Mouse | 2.3.7 | PS/2 input chain retrieved by the completion script. [VoodooPS2](https://github.com/acidanthera/VoodooPS2) |
| AirportItlwm | Sequoia 2.4.0 PR #44 alpha, merge `59cec91` + wakefix v2 | AX201 Wi-Fi; the seed ships the locally patched binary directly (`fw: 77.563a6e92.0`), Mach-O SHA-256 `b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de`. PR #44 is a test branch, not a stable release. [Technical notes](docs/wifi-wakefix-v2.md#english) |
| BrightnessKeys | 1.0.3 | Brightness keys. [BrightnessKeys](https://github.com/acidanthera/BrightnessKeys) |
| AppleALC / TGLDmic | 1.9.8 / 0.5.0 | ALC287 audio and Intel digital microphone. [AppleALC](https://github.com/acidanthera/AppleALC) · [TGLDmic](https://github.com/labrouss/TGLDmic) |
| VoodooI2CServices / VoodooGPIO / VoodooI2C / VoodooInput / VoodooI2CHID | `CFBundleShortVersionString=2.9.1`, Dortania `927797d` build | Target ELAN I²C HID touchpad stack retrieved by the completion script from the manifest-pinned [Dortania build artifact](https://github.com/dortania/build-repo/releases/download/VoodooI2C-927797d/release.zip). Although the bundle version is 2.9.1, do not replace it with the stable 2.9.1 release binary. [VoodooI2C `927797d`](https://github.com/VoodooI2C/VoodooI2C/commit/927797d) |
| ECEnabler | 1.0.6 | EC data access for battery reporting, retrieved by the completion script. [ECEnabler](https://github.com/1Revenger1/ECEnabler) |
| IntelBluetoothFirmware / IntelBTPatcher / BlueToolFixup | 2.4.0 / 2.4.0 / 2.7.2 | AX201 Bluetooth components retrieved by the completion script. [IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) · [BrcmPatchRAM](https://github.com/acidanthera/BrcmPatchRAM) |
| S0ixStandby | 0.10.6 + local Wi-Fi D0 patch | Deep Idle, LPSS/TPM/PCI D3, power-button and Wi-Fi wake. Binary SHA-256 `d1fdc42a699e88c3c56a8f4190d61b77dd88bd8fcec3eb8e71c9cb16bd0ed753`. [S0ixStandby](https://github.com/labrouss/S0ixStandby) |

### Build the local patched kexts

**WhateverXe.** Start in the project root and substitute your MacKernelSDK and Lilu development bundle paths. This repository patch is based on upstream 0.9.0 commit `6a92835` and includes both G15/XeGuC support and the 82NC eDP, WakePLL, InputWake, RenderWait, CSB12 and POSH fixes.

```sh
git clone https://github.com/b00t0x/WhateverXe.git
git -C WhateverXe checkout --detach 6a928354b034fa6f43eafba795d0293a6d8ea37c
git -C WhateverXe apply "$PWD/patches/whateverxe-0.9.0-lenovo-82nc.patch"
(
  cd WhateverXe
  python3 tools/build.py --release \
    --sdk /path/to/MacKernelSDK \
    --lilu /path/to/Lilu.kext \
    --output "$PWD/build/82nc"
)
```

Place `WhateverXe/build/82nc/WhateverXe.kext` in the staged `EFI/OC/Kexts` directory and name it `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext` to match the template. The tested binary has Mach-O UUID `EA173271-1A25-30E8-B167-C8A08B7CCC41` and SHA-256 `9b0fc895691dc964cf085811c5000cde99fb90c880c76009746e1cf591b90727`; local rebuilds can change both.

**XeGuC / XeGuCFirmware.** Use `XeGuC.kext` and `XeGuCFirmware.kext` from the [XeGuC 0.2.0 release](https://github.com/rodgod-rr/XeGuC/releases/tag/v0.2.0), or let `complete-efi.py` download and verify ZIP SHA-256 `b56670a62196298cdc6e9b933b84a42b960909e04d5d89c6b90a84b51f502b2e` through `UPSTREAM.tsv`. Do not combine them with the host-scheduler arguments.

**AirportItlwm wakefix v2.** Apply [the patch](patches/airportitlwm-wakefix-v2.patch) on top of `laobamac/itlwm` PR #44 test merge `59cec91394af3e43fe3e84f5a94fcf8378666492`, then build the AirportItlwm Sequoia scheme. The tested binary SHA-256 is `b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de`. See [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md#english) for full steps.

**S0ixStandby 0.10.6 Wi-Fi D0 patch.** Use the upstream snapshot corresponding to 0.10.6 (this patch is not for the older 0.5.20 commit `e9c15aa`), apply the [Wi-Fi D0 source patch](patches/s0ixstandby-wifi-d0.patch) in its own checkout and build:

```sh
git -C S0ixStandby apply --unidiff-zero "$PWD/patches/s0ixstandby-wifi-d0.patch"
make -C S0ixStandby SDK=/path/to/MacKernelSDK
```

Copy `S0ixStandby/build/Release/S0ixStandby.kext` to the staged EFI. From `EFI/OC`, run `shasum -a 256 -c /path/to/active-files.sha256` to compare against the December 18 baseline; the tested binary SHA-256 is `d1fdc42a699e88c3c56a8f4190d61b77dd88bd8fcec3eb8e71c9cb16bd0ed753`.

The current `config.plist` contains 31 Kernel Add entries: 27 enabled (22 top-level bundles and five plugins) and four disabled fallbacks. It uses `LauncherOption=Disabled` and writes Bluetooth initialization data, `prev-lang:kbd=en-US:0` and `run-efi-updater=No`. See the [EFI inventory and configuration](docs/efi-inventory.md#english).

## Patches and settings

```text
ps2kbdonly=1 -allow3d -igfxdvmt -tgldmic -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -s0ixtpmidle -s0ixacnortc -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa -nopsr -wex-tgl-edp-legacy -s0ixlpssd3 -wex-tgl-no-posh -s0ixpwrbtnwake -s0ixd3 -wex-g15-kbdwake-off -xeguc-modo3 -xeguc-nogucrc -xeguc-prio
```

| Area | Change |
| --- | --- |
| Metal / DVMT / XeGuC | `-allow3d -igfxdvmt` works with the 60 MB framebuffer stolen-memory setting; `-xeguc-modo3 -xeguc-nogucrc -xeguc-prio` selects XeGuC GuC 70 Scheduler 3. The current route must remove `-disablegfxfirmware`, `-wex-tgl-gpurec` and `-wex-tgl-stampfix`; `Kernel → Add` places XeGuC / XeGuCFirmware after WhateverXe |
| Internal panel link rate | `-wex-tgl-edp-legacy` restores native probing and rate writes on Tiger Lake while keeping DP retries and lane alignment checks. The switch applies across Tiger Lake regardless of panel model |
| Internal display PLL | `-wex-tgl-panel-wake-pll` reapplies panel PLL settings on the supported eDP wake path, including the observed display Doze/Wake transition |
| GPU context across Deep Idle | CSB12 uses guarded reinitialization. The optional `-wex-tgl-s0-csb-resync` snapshot path remains in the code and is disabled in the tested boot and template; `-wex-tgl-no-posh` disables the POSH path while retaining context repair |
| GPU scanline waits | `-wex-tgl-render-wait-wa` requires the physical `8086:9A49` GPU and a matching Apple TGL driver ABI. It checks the render engine during queue initialization, retained-queue wake or GPU reset and uses a masked write and readback for bits `0x1080` in `RING_PSMI_CTL 0x2050` while ForceWake is held. [i915 Tiger Lake workarounds](https://github.com/torvalds/linux/blob/v6.12/drivers/gpu/drm/i915/gt/intel_workarounds.c) · [WhateverXe XPS fork](https://github.com/jkbuha/WhateverXe) |
| PSR / VBL | `-nopsr` disables AppleIntelTGLGraphicsFramebuffer Panel Self Refresh. The old wake path logged `startFrame == endFrame` VBL timeouts that progressed to `WAIT_ON_SCANLINE`; one 14 minute 36 second post-wake run on December 1 with PSR disabled produced no new VBL timeout and no GPU reset. See [PSR / VBL wake fix](docs/psr-vbl-wake-fix.md) |
| Keyboard and touchpad | `-wex-inputwake` and `ps2kbdonly=1` cover PS/2 IRQ1 and Tiger Lake-LP GPI0 wake; `-wex-g15-kbdwake-off` disables the G15 layer's duplicate ACPI keyboard/touchpad wake hook so it cannot override the validated 82NC route. VoodooI2C/HID stays on the upstream `927797d` build and I²C1 `force-polling` is Data `01` |
| S0ix / LPSS / power button | S0ixStandby 0.10.6 uses `-s0ixlpssd3` to put LPSS I²C into D3hot before halt and restore it first on wake; `-s0ixtpmidle` releases TPM idle, `-s0ixpwrbtnwake` configures the power-button route, and `-s0ixd3` puts driverless endpoints into D3hot and clears PME_En. `-s0ixacnortc` continues to block AC RTC maintenance wake |
| Wi-Fi | The local S0ixStandby 0.10.6 patch forces CNVi back to D0 and restores BAR/PCI command in the wake action; AirportItlwm PR #44 + wakefix v2 restores native reset/ready order and starts firmware initialization earlier. The Deep Idle record shows sleep D3 → wake D0 restore OK |
| Audio and GPU device properties | On `PciRoot(0x0)/Pci(0x1F,0x3)`, `layout-id` is Data `15000000`. On `PciRoot(0x0)/Pci(0x2,0x0)`, `framebuffer-patch-enable` is `01000000` and `framebuffer-stolenmem` is `0000C003` |

The ten SSDTs cover XCPM, EC/USBX, RHUB, RTC, PNLF backlight, the TPD0 resource table, PEPD, Deep Idle, the BAT1 battery-full wrapper and LID0 wake. `SSDT-LIDWAKE.aml` adds a Darwin-only `_PRW → EC GPE 0x6e` to `\_SB.PC00.LPCB.H_EC.LID0`; other EC events may therefore also wake the machine. The template also contains 15 BIOS-specific ACPI patches for missing scopes, I²C/SPI initialization, `_CRS → XCRS` for TPD0, `_STA → XSTA` for PEPD and `_BST → XBST` for BAT1. Apply the matching SSDTs and ACPI patches together.

Use `iasl` to build the DSL files. The manifest records the original AML hashes. If a rebuilt hash differs, check the compiler version and the source. Use the matching Dortania prebuilt AML for `SSDT-PLUG-DRTNIA.aml`. [Dortania prebuilt SSDT-PLUG-DRTNIA](https://github.com/dortania/Getting-Started-With-ACPI/blob/master/extra-files/compiled/SSDT-PLUG-DRTNIA.aml)

## Verification and feature status

| Status | Function and evidence |
| --- | --- |
| **Public seed · boot test pending** | The completed directory needs its own boot test with all required upstream files, including XeGuC 0.2.0 and the pinned `927797d` VoodooI2C build |
| **December 18, 2026 · first XeGuC Scheduler 3 window** | After the 10:29:43 reboot, XeGuC 0.2.0 / GuC 70.49.5 loaded with `XeGuC = Swapped70`, `G15Sched4 = Requested3` and `G15Guc70 = External`. About 560k submissions, 2,719 liveness checks (`not-ready=0`), 8,670 watchdog scans (`stalls=0`); CAT/context/engine/stamp all zero and zero GPU hang / GPURestart / Metal `00000813` / WindowServer watchdog |
| **December 18, 2026 · Deep Idle / LPSS / Wi-Fi wake** | 10:38:31 → 10:38:48, `WakeTime = 0.965s`; all three LPSS I²C controllers recovered from D3, Wi-Fi logged sleep D3 → wake D0 restore OK. `G15Guc70E7` recorded two internal XeGuC full recoveries, last trigger `7` (GuC not READY on wake), recovered to `C000=0x8002f0ec` with no UI freeze or watchdog |
| **December 18, 2026 · display and eDP** | `TGLPOSHOff=Yes`, `TGLPOSHRepairReady=Yes`, internal 2880 × 1800 @ 90 Hz with Metal 2; a few VBL/scanline/AUX/flip warnings remain in the boot log, without GPU hang or GPURestart |
| **December 18, 2026 · eDP Phase 2 Doze/Wake retry** | Revised WhateverXe loaded after the 13:07:50 reboot. The 13:11:04 → 13:15:38 AC sleep lasted 274 s and woke in `0.936s`, with no `Phase 2 of link training failed`, `FB0: Hardware mode set failed` or `Attempting to get capabilities when none exist`. The first attempt succeeded, so `WEXTGLPanelWakeRetry` did not trigger |
| **December 16, 2026 · historical Deep Idle fix** | Two AC Deep Idle cycles (207 s and 412 s) had zero automatic DarkWakes and 0.815/0.833 s wake times, with no new GPU Restart, watchdog or panic reports. See [Deep Idle sleep/wake fix](docs/s0ix-sleep-wake-fix.md#english) |
| **December 16, 2026 · driver status** | RenderWait, Panel WakePLL, InputWake, CSB12 and `TGLPushConstantHoldWorkaroundReady` (`Wa_1409804808`) reported ready. This check covered loading and panel startup |
| **December 1, 2026 · earlier display wake test** | Completed one internal-display off/on cycle with `-nopsr`. After wake, 14 minutes 36 seconds produced 0 new `Wait for VBL timed out`, 0 new GPU-progress/hardware errors and 0 new `Kernel_*.gpuRestart` |
| **December 1, 2026 · Wi-Fi baseline** | AirportItlwm PR #44 is loaded as `fw: 77.563a6e92.0`. Wi-Fi off/on with an `airportd` reload recovered in 10.2 seconds with a 0.502-second association phase; this result predates wakefix v2 |
| **Loaded, functional testing pending** | The internal audio and microphone devices enumerated. Speaker playback, headphone jack, audio recording and Bluetooth pairing/audio with real devices still need tests |
| **Not yet verified** | AWDL interface is missing and AirDrop/Continuity remain unavailable. Real S0ix residency is not achieved: `PC10=0%`, `SLP_S0 residency=0`, `CNVI` blocker remains |
| **Pending** | Repeated sleep, overnight, battery-only and lid wake; power-button and touchpad-only wake; long Metal and heavy compute; whether the remaining display warnings cause brief artifacts. G15 Metal ad-hoc patches are not installed |
| **Pending** | HDMI/external display and sleep recovery, Thunderbolt/USB4 hot plug, automatic brightness, DRM and prolonged video, AirPlay/Handoff/Universal Clipboard, FileVault, full SIP and macOS/Windows boot from the internal EFI with the USB drive removed |

Focused source tests cover XeGuC scheduling order, watchdog counters, GuC internal recovery, CSB wake, masked register writes, owner validation, invalid readback and existing ForceWake balance; some Apple driver replay tests require specific original Mach-O inputs. [config.template.plist](config.template.plist) passes OpenCore 1.0.8 `ocvalidate`; this structural check does not mean that the repository reconstruction has completed a real boot test.

## Change log

### December 18, 2026 — XeGuC 0.2.0 / GuC 70 / Scheduler 3 GPU stall and flicker fix

- Under the old host-scheduler path, the RCS hung in a batch/`PIPE_CONTROL`, followed by `GPURestartEnqueued`, Metal `00000813` and an 8–9 second WindowServer recovery wait. `-wex-tgl-gpurec` / `-wex-tgl-stampfix` only improved recovery after a hang and did not eliminate the first hang.
- Enabled `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext`, `XeGuC 0.2.0`, `XeGuCFirmware 0.1.0` (GuC 70.49.5) and `xeguc-modo3` Scheduler 3, removing `-disablegfxfirmware`, `-wex-tgl-gpurec` and `-wex-tgl-stampfix`.
- The first window recorded about 560k submissions and `stalls=0`, with zero GPU hang / GPURestart / Metal `00000813` / WindowServer watchdog; Deep Idle wake took `0.965s`. See [XeGuC Scheduler 3 fixes](docs/xeguc-scheduler3-gpu-fix.md#english).

### December 18, 2026 — Lid/power/LPSS wake and Wi-Fi wakefix v2

- Updated `S0ixStandby` to 0.10.6 with the local Wi-Fi D0 patch; added `-s0ixlpssd3`, `-s0ixtpmidle`, `-s0ixpwrbtnwake`, `-s0ixd3`, `-wex-g15-kbdwake-off` and `SSDT-LIDWAKE.aml`.
- After Deep Idle, all three LPSS I²C controllers and Wi-Fi completed D3 → D0. The lid-open and power-button routes are configured but still need repeated hardware tests.
- Updated AirportItlwm to PR #44 + 82NC wakefix v2, restoring native reset/ready order and adding an explicit wake hold. The current wake trace is complete.
- Real S0ix residency remains unresolved: `PC10=0%`, `SLP_S0 residency=0`, and `CNVI` remains the blocker. See [input/power/LPSS wake fixes](docs/s0ix-input-wake-fixes.md#english) and [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md#english).

### December 18, 2026 — eDP Doze → Wake Phase 2 link-training retry

- The first display wake after Doze occasionally failed Phase 2 training (`0x202 = 77 17 80`), while a second attempt about 0.1 s later reached `77 77 81`. The first failure had already sent the display offline to AGDC, leaving CoreDisplay without capabilities.
- The revised build detects the failure before `setFramebufferPowerState` returns and replays a complete `Doze → Wake` inside the same wake transition. A hit publishes `WEXTGLPanelWakeRetry`.
- The reference machine woke from a 274-second sleep at 13:15:38 on December 18 in `0.936s`, with no Phase 2, hardware modeset or capability-loss entries. See [eDP Phase 2 wake retry](docs/tgl-panel-wake-phase2-retry.md#english).

### December 16, 2026 — Deep Idle sleep/wake GPU hang fix

- Near-full battery on AC was not reported full, causing automatic DarkWakes every 4–5 minutes; one pre-fix sleep cycle produced 33 DarkWakes and repeated Tiger Lake GPU resumes eventually caused an RCS GPU hang.
- Added `-s0ixacnortc`, `SSDT-BATFULL-82NC.aml` and a BAT1 `_BST → XBST` ACPI patch to the template.
- Two AC Deep Idle cycles (207/412 s) produced zero automatic DarkWakes, 0.815/0.833 s wake times and no new GPU Restart, watchdog or panic reports. See [Deep Idle sleep/wake fix and validation](docs/s0ix-sleep-wake-fix.md#english).

### December 16, 2026 — WhateverXe 0.9.0 and AUO panel startup

- Updated the custom driver to WhateverXe 0.9.0 with WhateverXe Graphics 0.4.6 on macOS.
- Kept `-nopsr`, added `-wex-tgl-edp-legacy` and removed `-wex-tgl-s0-csb-resync` from the template to match the tested boot arguments.
- Updated the binary, source patch, template and checksums. See [eDP fix and reboot verification](docs/whateverxe-0.9.0-edp.md#english).

### December 1, 2026 — AX201 Wi-Fi, EFI cleanup and status docs

- Switched AirportItlwm to the PR #44 GitHub Actions build (`90d4c8e` + `7204c69`, test merge `59cec91`) with firmware `77.563a6e92.0`.
- Fixed the phone hotspot `AutoJoinDisabled` state; Wi-Fi off/on recovered in 10.2 seconds and sleep/wake in about five seconds.
- Persistently reduced saved networks from 32 to 14.
- Organized the live EFI from 42 kext directories to 24 referenced bundles; moved 18 experiments and two ACPI files into Backups.
- Added the [EFI inventory](docs/efi-inventory.md) and [AX201 / AirportItlwm notes](docs/wifi-ax201-sequoia.md).

### December 1, 2026 — PSR / VBL and WhateverXe

- Added `-nopsr` and the WhateverXe RenderWait build containing `Wa_1409804808`.
- One 14m36s post-wake observation had no new VBL timeout or GPU reset.
- See [PSR / VBL notes](docs/psr-vbl-wake-fix.md).

### November 29, 2026

- Recorded the first bootable USB EFI, internal display, touchpad, Metal 2, Deep Idle and Wi-Fi D0 experiments.

## FAQ

### Why does the UI stall, flicker or GPU-hang after sleep/wake?

Run these read-only checks first:

```sh
python3 scripts/check-xeguc.py
python3 scripts/check-display.py
python3 scripts/check-sleep-fix.py
```

This failure chain combined two problems: under the host scheduler the RCS hung in a batch/`PIPE_CONTROL`, appearing as severe stalling, flicker and an 8–9 second WindowServer recovery wait; near full charge on AC, a wrong EC state caused DarkWakes every 4–5 minutes that repeatedly resumed the GPU and amplified the issue. The current profile addresses them with XeGuC Scheduler 3 and with `-s0ixacnortc` + the BATFULL SSDT. If wake leaves a black screen or ignores several key presses without a GPU hang, check `Phase 2 of link training failed` and `WEXTGLPanelWakeRetry`; see [eDP Phase 2 wake retry](docs/tgl-panel-wake-phase2-retry.md#english). Never combine XeGuC with `-disablegfxfirmware`, `-wex-tgl-gpurec` or `-wex-tgl-stampfix`. See [XeGuC fixes](docs/xeguc-scheduler3-gpu-fix.md#english) and [Deep Idle sleep/wake notes](docs/s0ix-sleep-wake-fix.md#english).

### Wi-Fi networks are visible, but the hotspot does not auto-join

Check System Settings → Wi-Fi → Details → Auto-Join. macOS may store a phone hotspot with `PersonalHotspot=True` and `AutoJoinDisabled=True`; the driver can be healthy while no join is attempted. A temporary CoreWLAN cache change may be restored by iCloud, so use System Settings or `networksetup`.

### Why are AirDrop, Handoff and Universal Clipboard unavailable?

The current AirportItlwm build does not expose `awdl0`. This is an unresolved driver limitation, not a normal Wi-Fi connectivity failure.

### Why does a full Wi-Fi scan still take about nine seconds?

This build improves auto-join, reconnect and Deep Idle wake timing, but does not include the unmerged `itlwm_scanout=360` scan-dwell patch. An immediate second scan returning `Resource busy` is a known symptom.

### What if the completion script cannot download a file?

`complete-efi.py` fetches fixed-SHA-256 files from GitHub Releases, raw and codeload endpoints; proxy issues or transient 5xx responses may cause failures. The script retries automatically. You can also place the archives named in [`UPSTREAM.tsv`](UPSTREAM.tsv) in a directory and run:

```sh
python3 scripts/complete-efi.py --archives /path/to/archives
```

### Why is the Release ZIP different from main?

The historical `82nc-2026.12.01` asset predates `-nopsr`, PR #44 Wi-Fi, 0.9.0 eDP, XeGuC Scheduler 3, S0ixStandby 0.10.6 and wakefix v2. Use the matching kexts, [configuration template](config.template.plist), [EFI inventory](docs/efi-inventory.md#english) and updated docs from `main`.

### Can this EFI be shared as a ready-to-use download?

No. Generate a unique SMBIOS, recheck ACPI/PCI paths for the target hardware, and install the matching WhateverXe-Graphics and TGLDmic system components. Never publish a config containing real `MLB`, serial number, UUID or ROM values.

## Boot checks and rollback

On the reference laptop, run `python3 scripts/check-xeguc.py`, `python3 scripts/check-display.py` and `python3 scripts/check-sleep-fix.py` to check XeGuC Scheduler 3, the panel link, eDP Doze/Wake Phase 2 retry, LPSS/Wi-Fi wake and boot errors. Use the commands below for component-level inspection.

```sh
python3 scripts/check-xeguc.py
python3 scripts/check-display.py
python3 scripts/check-sleep-fix.py
sysctl -n kern.bootargs
sysctl -n kern.bootargs | grep -E -- '(-wex-tgl-edp-legacy|-xeguc-modo3)'
kmutil showloaded --list-only | grep -E 'WhateverXe|XeGuC|VoodooI2C|S0ixStandby|AirportItlwm'
ioreg -l -w0 | grep -E 'XeGuC|G15Sched4|G15Guc70E7|TGLPOSHOff|TGLPOSHRepairReady'
system_profiler SPAirPortDataType | grep -E 'Firmware Version|Status|Transmit Rate'
/usr/bin/log show --last boot --info --style compact --predicate 'process == "kernel" AND (eventMessage CONTAINS "Phase 1 of link training failed" OR eventMessage CONTAINS "FB0: Hardware mode set failed" OR eventMessage CONTAINS "FB0 is not enabled")'
system_profiler SPDisplaysDataType | grep -E 'Metal Support|Online|Resolution|UI Looks like'
ioreg -l -w0 | grep -E 'WEXTGLRenderWait(Ready|Live)|WEXTGLPanelWakePLLReady|WEXTGLPanelWakeRetry|TGLQuietTrainingCalls|WEXTGLLegacyRateRequested|WEXTGLTrainingRateReady|WEXDPChannelEqualizationReady|TGLPushConstantHoldWorkaroundReady|TGLCSB12Routed|WEXInputWakeReady|Wi-Fi PCI power state'
ioreg -l -w0 | grep -E 'TPD0|VoodooI2CHIDDevice|VoodooI2CPrecisionTouchpadHIDEventDriver'
pmset -g log | grep -E 'Entering Sleep|Wake from|Display is turned' | tail -30
/usr/bin/log show --last 20m --style compact --predicate 'process == "kernel" AND (eventMessage CONTAINS "Wait for VBL timed out" OR eventMessage CONTAINS "scanline not advancing" OR eventMessage CONTAINS "Flip called without enabling VBL")'
ls -lt /Library/Logs/DiagnosticReports | grep -E 'gpuRestart|panic' | head
```

With the compatibility option enabled, `WEXTGLTrainingRateReady=No` together with `WEXTGLLegacyRateRequested=Yes` is expected and means native rate programming. `XeGuC = Swapped70`, `G15Sched4 = Requested3` and zero failure counters in `G15Guc70E7` are expected for the current GPU route; `WEXTGLPanelWakeRetry` appears only when a failed first Phase 2 training attempt triggered the internal replay. Also check the display mode, visible output and current boot log.

1. On cold boot, check the internal display, touchpad and Metal 2. Test display-only off/on, real Deep Idle, lid open/close and power-button wake separately. Use the desktop for at least 15 minutes after each wake and record fresh GPU reset reports and observed lag.
2. Change one component at a time and keep a bootable USB EFI. Record the power source, wake source, boot device and GPU report timestamps.
3. If the screen stays black after upgrading, use a bootable USB or Windows to mount the target EFI. Restore your own pre-upgrade `EFI/OC/config.plist` and matching WhateverXe bundle. Verify that `BundlePath` points to the restored kext before rebooting. Removing only `-wex-tgl-edp-legacy` restores upstream rate selection and may reproduce the black screen. For the earlier PSR experiment, see [PSR / VBL notes](docs/psr-vbl-wake-fix.md).
4. If the touchpad fails on cold boot, first check `TPD0 → VoodooI2CHID → AppleMultitouchDevice`. The current profile uses the upstream Dortania `927797d` build; do not replace it with an experimental VoodooI2C that writes LPSS resets.
5. To roll back Wi-Fi, replace only `AirportItlwm.kext`; do not change ACPI, graphics or unrelated kexts at the same time. If a phone hotspot does not auto-join, first verify Auto-Join under System Settings → Wi-Fi → Details. A temporary CoreWLAN cache change may be restored by iCloud after reboot. See [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md#english).
6. To roll back XeGuC, restore the old `config.plist` selecting the previous WhateverXe LegacyEDP bundle and remove `XeGuC.kext` / `XeGuCFirmware.kext` from `Kernel → Add` or let the old config control the order; also restore the old host-scheduler arguments. Never combine XeGuC with `-disablegfxfirmware`, `-wex-tgl-gpurec` or `-wex-tgl-stampfix`. See [XeGuC rollback steps](docs/xeguc-scheduler3-gpu-fix.md#english).
7. If `SSDT-LIDWAKE` causes unwanted EC-event wakes, first remove the AML and its ACPI entry and revalidate lid wake. Test the power-button and LPSS D3 arguments separately rather than rolling back multiple components at once.
