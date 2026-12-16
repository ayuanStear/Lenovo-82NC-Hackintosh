# Lenovo 82NC Hackintosh EFI · Core i5-11320H · 16 GB · 512 GB SK hynix PC711

[![OpenCore](https://img.shields.io/badge/OpenCore-1.0.8-1ac3d4)](https://github.com/acidanthera/OpenCorePkg)
[![macOS](https://img.shields.io/badge/macOS-Sequoia%2015-fcd297)](https://www.apple.com/macos/macos-sequoia/)
[![Last Commit](https://img.shields.io/github/last-commit/ayuanStear/Lenovo-82NC-Hackintosh.svg?color=orange&label=last%20commit)](https://github.com/ayuanStear/Lenovo-82NC-Hackintosh/commits/main/)
[![Status](https://img.shields.io/badge/status-experimental-orange)](docs/efi-inventory.md)

[简体中文](README.md) · English

Machine-state record updated December 16, 2026. The target is macOS Sequoia 15.8.3 (24H241, Intel x86_64) with OpenCore 1.0.8 and SMBIOS `MacBookPro16,2`. This repository records the Lenovo 82NC EFI, ACPI, drivers, patches, versions, configuration, validation evidence and known issues, plus a sanitized EFI seed and online completion script.

> This profile targets the Lenovo 82NC hardware, BIOS and system drivers listed below. Read the [EFI inventory](docs/efi-inventory.md), generate your own SMBIOS and keep a bootable USB drive available.

> [!IMPORTANT]
> **This repository provides a sanitized EFI seed.** Run `python3 scripts/complete-efi.py` to fetch the missing files, then verify the result as described below. The completed public EFI still needs a boot test. Hardware results below apply to the specific USB or internal EFI tested on each date.
>
> **December 16, 2026 · Deep Idle sleep/wake GPU hang fix**
>
> Near full charge on AC, the EC stopped charging before the last full capacity while macOS reported neither charging nor full. That caused DarkWakes every 4–5 minutes; repeated Tiger Lake GPU/framebuffer resumes then left the RCS Ring wedged. The template now adds `-s0ixacnortc`, the local `SSDT-BATFULL-82NC.aml` and a BAT1 `_BST → XBST` patch. Two AC Deep Idle cycles (207 s and 412 s) produced zero automatic DarkWakes, 0.815/0.833 s wake times and no new GPU Restarts. See [Deep Idle sleep/wake fix and validation](docs/s0ix-sleep-wake-fix.md#english).
>
> **December 16, 2026 · WhateverXe 0.9.0 internal display fix**
>
> The AUO panel on this 82NC went black on the first upgrade. After rollback and testing, the custom kext with `-wex-tgl-edp-legacy` and WhateverXe Graphics 0.4.6 trained the link on the first attempt. macOS reported 2880 × 1800 at 90 Hz and Metal 2. The new argument requires the custom driver. See [eDP compatibility and verification](docs/whateverxe-0.9.0-edp.md#english).

> **December 1, 2026 · Earlier display wake test**  That EFI included `-nopsr` and a WhateverXe build containing Tiger Lake `Wa_1409804808`. After one internal-display off/on cycle, 14 minutes 36 seconds of post-wake observation produced no continuing VBL timeout and no GPU reset. See [PSR / VBL wake fix](docs/psr-vbl-wake-fix.md) for evidence and rollback.

> **December 1, 2026 · Wi-Fi test**  The AX201 used the AirportItlwm PR #44 CI Release build (`90d4c8e` + `7204c69`, test merge `59cec91`) with firmware `77.563a6e92.0`. Wi-Fi off/on recovered in 10.2 seconds with a 0.502-second association phase; sleep/wake recovered in about five seconds. Auto-Join for a phone hotspot still needs to remain enabled in System Settings. Full cold-boot, throughput and repeated-wake validation remain pending. See [AX201 / AirportItlwm notes](docs/wifi-ax201-sequoia.md).


## Current status

The December 16 check covered panel startup, display mode and driver loading. Other results come from earlier tests dated below.

### Working

- [x] Intel Core i5-11320H and 16 GB RAM detected
- [x] Iris Xe `8086:9A49` with Metal 2
- [x] Internal 2880 × 1800 display, UI 1440 × 900 @ 90 Hz
- [x] PS/2 keyboard and ELAN I²C HID touchpad chain
- [x] Battery, AC power and SK hynix PC711 NVMe detected
- [x] Integrated camera enumerated
- [x] Built-in audio and TGLDmic input/output devices enumerated
- [x] Intel AX201 Wi-Fi connects and auto-rejoins after power changes and sleep/wake
- [x] Intel AX201 Bluetooth controller detected
- [x] Two post-fix AC Deep Idle sleep/wake cycles passed on December 16, 2026 (207 s and 412 s) with zero automatic DarkWakes and no new GPU Restart reports
- [x] WhateverXe RenderWait, Panel PLL, CSB, InputWake and `Wa_1409804808` flags ready
- [ ] Speaker, headphone, microphone recording and Bluetooth audio require real-device tests
- [ ] FaceTime, iMessage, App Store, Apple Music/TV and other iServices are not validated

### Fixed or partially fixed

| Issue | Current result | Evidence |
| --- | --- | --- |
| Black internal screen on 0.9.0 boot | The [custom eDP option](docs/whateverxe-0.9.0-edp.md#english) restores native rate programming and retains DP lane alignment checks | The first upgrade logged five phase 1 failures. With the option enabled, the link trained on the first attempt |
| GPU hang/UI freeze after Deep Idle wake | `-s0ixacnortc` blocks AC RTC DarkWakes; [SSDT-BATFULL-82NC.aml](EFI/OC/ACPI/SSDT-BATFULL-82NC.aml) corrects the 3479/3479 full-charge state and removes the 4–5 minute resume loop | Two AC Deep Idle cycles (207/412 s) had zero automatic DarkWakes, 0.815/0.833 s wake times and no new `gpuRestart`, watchdog or panic reports |
| AX201 long scans after boot, wake or Wi-Fi power changes | PR #44 upgrades firmware to API 77 and fixes fast-join and driver-availability timing | Wi-Fi off/on recovered in 10.2 seconds with a 0.502-second association phase |
| Phone hotspot did not auto-join | macOS stored it as `PersonalHotspot=True` + `AutoJoinDisabled=True`; Auto-Join was re-enabled and persisted | `disabled=0`; auto-join survives Wi-Fi power changes and `airportd` reload |
| iCloud restored stale Wi-Fi profiles | 18 long-unused networks were removed with `networksetup` | Saved networks reduced from 32 to 14 and did not return after sync |
| Wi-Fi unavailable for a long time after wake | PR #44 plus the Auto-Join fix | Wake at 14:06:01, association completed at 14:06:06.492 |
| PSR/VBL display freeze after display wake | `-nopsr` plus WhateverXe RenderWait/`Wa_1409804808` | One 14m36s run on December 1 had no new VBL timeout or GPU reset |
| CNVi stayed in D3 after Deep Idle | Local S0ixStandby D0 patch | D3 → D0 transition observed; full S0ix residency remains unresolved |

## Known defects and unresolved issues

1. **AWDL is unavailable.** The `awdl0` interface does not exist; AirDrop, Handoff, Universal Clipboard and Continuity Camera are not reliable.
2. **Full Wi-Fi scans remain slow.** A full scan takes about nine seconds and an immediate second scan returns `Resource busy`. `itlwm_scanout=360` is not merged or included.
3. **Early wake scans still fail.** Four fast `-536870212` failures appear before auto-join succeeds; the user-visible network returns in about five seconds.
4. **Some CoreWLAN queries fail.** While connected, the driver may still report `Failed to query current SSID/BSSID`, or `networksetup -getairportnetwork` may say it is not associated.
5. **S0ix residency is not fixed.** The latest record shows `SLP_S0 residency` as zero; CSE and CNVI remain potential Deep Idle blockers. The AC periodic-DarkWake loop is blocked by BATFULL + `-s0ixacnortc`, but real S0ix residency remains unresolved.
6. **Long-term GPU stability needs more testing.** The two AC Deep Idle cycles on December 16, 2026 produced no new GPU Restart, WindowServer watchdog or panic reports; overnight, battery-only, clamshell and sustained heavy-load runs remain unverified. Earlier that day the machine logged 19 GPU Restart reports and one kernel panic.
7. **iServices are unvalidated.** With AirportItlwm as `en0`, iMessage, FaceTime, App Store and related Apple services may be affected by network-device properties and upstream limitations.
8. **WPA2/WPA3 transition mode remains risky.** Prefer WPA2-only for phone hotspots; WPA3-only is untested.
9. **The OpenCore core is DEBUG.** `BOOTx64.efi` / `OpenCore.efi` are OpenCore 1.0.8 DEBUG while OpenCanopy is RELEASE; this is not an all-RELEASE OpenCore distribution.
10. **Historical release.** The `82nc-2026.12.01` asset predates this graphics update. Use `main` for the 0.9.0 compatibility build.

## Validation still pending

- More cold boots, display off/on and overnight/battery-only/clamshell sleep/wake with 0.9.0
- Actual cold-boot time after the final Auto-Join setting
- Repeated, overnight, battery-only and lid-close sleep/wake
- Touchpad as the sole wake source
- Speaker, headphone jack, microphone recording, Bluetooth pairing and audio
- HDMI/external display, Thunderbolt/USB4 hot plug, USB mapping and hot plug
- Automatic brightness, DRM, long video playback and sustained Metal load
- FileVault, full SIP, Recovery and internal EFI dual boot without the USB drive
- Real S0ix residency and battery life
- FaceTime, iMessage, App Store, AirDrop, Handoff and Sidecar

## EFI overview

| Item | Current value |
| --- | --- |
| OpenCore | 1.0.8, DEBUG core + RELEASE OpenCanopy |
| System | macOS Sequoia 15.8.3 (24H241) |
| SMBIOS | `MacBookPro16,2` |
| Kexts | 29 Kernel Add entries reference 24 top-level bundles. The 25 enabled entries include 20 top-level bundles and 5 plugins |
| ACPI | 9 enabled SSDTs |
| OpenCore drivers | `OpenRuntime.efi`, `OpenHfsPlus.efi`, `OpenCanopy.efi` |
| Disabled fallback | WhateverGreen, NVMeFix, USBToolBox, UTBDefault |
| Graphics | [WhateverXe 0.9.0 for 82NC](docs/whateverxe-0.9.0-edp.md#english) + WhateverXe Graphics 0.4.6 with `-wex-tgl-edp-legacy` |
| Local patches | WhateverXe, S0ixStandby Wi-Fi D0, TGLDmic HAL/Siri, SSDT-BATFULL / ACPI `_BST → XBST` |
| AirportItlwm | 2.4.0 PR #44 `59cec91`, `fw: 77.563a6e92.0` |
| Active-file hashes | 37 entries; `active-files.sha256` matches the live boot partition |
| Local backups | The internal EFI retains older drivers for rollback. The public seed includes only the selected WhateverXe build |
| Detailed inventory | [EFI inventory and configuration](docs/efi-inventory.md) · [Deep Idle sleep/wake fix](docs/s0ix-sleep-wake-fix.md#english) · [Wi-Fi notes](docs/wifi-ax201-sequoia.md) · [PSR/VBL notes](docs/psr-vbl-wake-fix.md) |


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

> **Upgrading an existing EFI**  Back up your own `config.plist` and drivers. Select `WhateverXe-0.9.0-82NC-LegacyEDP-1216.kext`, include `-nopsr -wex-tgl-edp-legacy` in your boot arguments and keep your own SMBIOS. Check the system component versions below before installing.

**First-time assembly**  Run these commands in the extracted `main` directory or the root of your checkout.

```sh
shasum -a 256 -c SHA256SUMS.txt
python3 scripts/complete-efi.py
```

[`scripts/complete-efi.py`](scripts/complete-efi.py) retrieves the [`UPSTREAM.tsv`](UPSTREAM.tsv)-pinned OcBinaryData Resources and missing upstream PC711Probe, AirportItlwm, Intel Bluetooth, BlueToolFixup, ECEnabler, VoodooPS2, VoodooI2C, and Dortania `SSDT-PLUG-DRTNIA.aml`. OpenCanopy resources are pinned to [OcBinaryData `640e7e9240938f2529e725351e1e1150dc3569db`](https://github.com/acidanthera/OcBinaryData/tree/640e7e9240938f2529e725351e1e1150dc3569db/Resources) and are fetched by the user rather than redistributed in this repository.

AirportItlwm comes from a PR #44 GitHub Actions artifact. The outer Actions ZIP contains a nested kext ZIP; the completion script recursively unpacks and verifies both the outer SHA-256 and the extracted Mach-O hash. The artifact is proxied through `nightly.link`, which may be temporary or return intermittent 500s. The script retries automatically; alternatively supply a previously downloaded `AirportItlwm-pr44.zip` through `--archives`.

The target input stack requires an upstream [VoodooI2C commit `927797d`](https://github.com/VoodooI2C/VoodooI2C/commit/927797d) build, **not the stable 2.9.1 release**. [`UPSTREAM.tsv`](UPSTREAM.tsv) pins Dortania build-repo's [`VoodooI2C-927797d/release.zip`](https://github.com/dortania/build-repo/releases/download/VoodooI2C-927797d/release.zip), which the completion script retrieves and verifies. Treat the profile as assembled only when this build is present and all post-assembly hashes below pass.

## Repository EFI contents and provenance

| Content | Source and verification boundary |
| --- | --- |
| [`EFI/BOOT/BOOTx64.efi`](EFI/BOOT/BOOTx64.efi), [`EFI/OC/OpenCore.efi`](EFI/OC/OpenCore.efi), and [`OpenRuntime.efi`](EFI/OC/Drivers/OpenRuntime.efi) | Recovered from an earlier EFI staging copy from this machine. Their embedded build markers identify an OpenCore 1.0.8 **DEBUG** core, not a RELEASE core |
| [`OpenCanopy.efi`](EFI/OC/Drivers/OpenCanopy.efi) and Resources | OpenCanopy is from the OpenCore 1.0.8 **RELEASE** archive; Resources are downloaded by the completion script from the pinned OcBinaryData commit above |
| [Kexts](EFI/OC/Kexts/) and [ACPI](EFI/OC/ACPI/) | The seed includes the WhateverXe 0.9.0 panel fix for 82NC, the S0ixStandby D0 build and the BATFULL SSDT. Verify 37 entries against [active-files.sha256](active-files.sha256) after assembly |
| [`EFI/OC/config.plist`](EFI/OC/config.plist) | Public sanitized configuration generated from [config.template.plist](config.template.plist). It is not the private configuration containing the original machine identity |
| System-side TGLDmic package | [`downloads/TGLDmic-0.5.0-Siri-Fix.pkg`](downloads/TGLDmic-0.5.0-Siri-Fix.pkg) is an unsigned, HAL-only package; its source change is in [`patches/tgldmic-halsiri.patch`](patches/tgldmic-halsiri.patch) |
| Source and verification materials | [ACPI DSL](acpi/), the [EFI inventory](docs/efi-inventory.md), the [WhateverXe patch](patches/whateverxe-0.9.0-lenovo-82nc.patch), the [S0ixStandby patch](patches/s0ixstandby-wifi-d0.patch), [Deep Idle sleep/wake notes](docs/s0ix-sleep-wake-fix.md#english), [AX201 / AirportItlwm notes](docs/wifi-ax201-sequoia.md), [SHA256SUMS.txt](SHA256SUMS.txt), and related licenses |

The DEBUG core plus RELEASE OpenCanopy combination preserves the provenance of the files that were found. It is not an upstream, all-RELEASE OpenCore distribution. To convert it to a complete OpenCore RELEASE set, replace `BOOTx64.efi`, `OpenCore.efi`, the OpenCore drivers, and Resources together, rerun `ocvalidate`, and repeat USB boot testing.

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

Use `SHA256SUMS.txt` for the seed before assembly. After the completion script runs, check the 36 files in the December 16 baseline with `active-files.sha256`.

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
4. Confirm that the completed result contains the target `927797d` VoodooI2C build, complete the system-side prerequisites above, and run the 36 post-assembly hashes, `plutil`, and `ocvalidate` checks.
5. Perform the first boot only from a spare USB drive. Check cold boot, the internal display, touchpad, Metal, audio, and sleep/wake in order. Test Windows through its existing firmware Windows Boot Manager entry. Do not overwrite your only bootable internal EFI until the USB setup is stable; after deployment, separately test both operating systems with the USB drive removed.

The template uses `SecureBootModel=Disabled` and a custom `csr-active-config` for this WhateverXe-Graphics setup. The tested system had relaxed kext-signing and filesystem protections.

### Enabled kexts

The plist specifies the complete load order. Child plugins appear in order within each row.

| Component | Tested version | Purpose and source |
| --- | --- | --- |
| Lilu | 1.7.2 | Patch framework. [Lilu](https://github.com/acidanthera/Lilu) |
| AMFIAnchor / AMFIAnchorInjector | 0.1.2 / 1.0.0 | Loading components required by the WhateverXe-Graphics setup. [AMFIAnchor](https://github.com/b00t0x/AMFIAnchor) |
| WhateverXe | 0.9.0 · 82NC eDP | `WhateverXe-0.9.0-82NC-LegacyEDP-1216.kext`. Includes Panel WakePLL, InputWake, RenderWait, `Wa_1409804808` and CSB12 enhancements. Binary SHA-256 is `f0789ffa9edb8a2075479367bc79be8a9ee907a33ae96cace51078a131bb4506` |
| PC711Probe | 1.8.1 | Supports the SK hynix PC711 SSD and is retrieved by the completion script; its original-machine hash can be checked after assembly. [PC711Probe v1.8.1](https://github.com/hrx114514x/PC711Probe/releases/tag/v1.8.1) |
| VirtualSMC / SMCBatteryManager | 1.3.8 | SMC emulation and battery status. [VirtualSMC](https://github.com/acidanthera/VirtualSMC) |
| CpuTscSync | 1.1.2 | CPU time stamp counter synchronization. [CpuTscSync](https://github.com/acidanthera/CpuTscSync) |
| VoodooPS2Controller / Keyboard / Mouse | 2.3.7 | PS/2 input chain retrieved by the completion script. [VoodooPS2](https://github.com/acidanthera/VoodooPS2) |
| AirportItlwm | Sequoia 2.4.0 PR #44 alpha, merge `59cec91` | AX201 Wi-Fi CI build retrieved by the completion script (`fw: 77.563a6e92.0`); the extracted Mach-O is verified against [active-files.sha256](active-files.sha256). PR #44 is a test branch, not a stable release. [Technical notes](docs/wifi-ax201-sequoia.md) |
| BrightnessKeys | 1.0.3 | Brightness keys. [BrightnessKeys](https://github.com/acidanthera/BrightnessKeys) |
| AppleALC / TGLDmic | 1.9.8 / 0.5.0 | ALC287 audio and Intel digital microphone. [AppleALC](https://github.com/acidanthera/AppleALC) · [TGLDmic](https://github.com/labrouss/TGLDmic) |
| VoodooI2CServices / VoodooGPIO / VoodooI2C / VoodooInput / VoodooI2CHID | `CFBundleShortVersionString=2.9.1`, Dortania `927797d` build | Target ELAN I²C HID touchpad stack retrieved by the completion script from the manifest-pinned [Dortania build artifact](https://github.com/dortania/build-repo/releases/download/VoodooI2C-927797d/release.zip). Although the bundle version is 2.9.1, do not replace it with the stable 2.9.1 release binary. [VoodooI2C `927797d`](https://github.com/VoodooI2C/VoodooI2C/commit/927797d) |
| ECEnabler | 1.0.6 | EC data access for battery reporting, retrieved by the completion script. [ECEnabler](https://github.com/1Revenger1/ECEnabler) |
| IntelBluetoothFirmware / IntelBTPatcher / BlueToolFixup | 2.4.0 / 2.4.0 / 2.7.2 | AX201 Bluetooth components retrieved by the completion script. [IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) · [BrcmPatchRAM](https://github.com/acidanthera/BrcmPatchRAM) |
| S0ixStandby | 0.5.20, local D0 patch | Deep Idle and Wi-Fi PCI power-state recovery. [S0ixStandby](https://github.com/labrouss/S0ixStandby) |

### Build the patched kexts

Start in the project root and substitute your MacKernelSDK and Lilu development bundle paths. Apply this repository’s 82NC patch to the pinned upstream 0.9.0 commit to build a driver that recognizes `-wex-tgl-edp-legacy`.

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

Place `WhateverXe/build/82nc/WhateverXe.kext` in the staged `EFI/OC/Kexts` directory and name it `WhateverXe-0.9.0-82NC-LegacyEDP-1216.kext` to match the template. The tested binary in this repository has Mach-O UUID `5C948669-D9C8-3F7D-8880-427A1812778A`. Rebuilding can change the UUID and hash.

Build S0ixStandby in its own checkout with the Xcode command-line tools and MacKernelSDK. [Wi-Fi D0 source patch](patches/s0ixstandby-wifi-d0.patch)

```sh
git clone https://github.com/labrouss/S0ixStandby.git
git -C S0ixStandby checkout --detach e9c15aa31a3315d518bb414240998629e2ce3e0d
git -C S0ixStandby apply --unidiff-zero "$PWD/patches/s0ixstandby-wifi-d0.patch"
make -C S0ixStandby SDK=/path/to/MacKernelSDK
```

Copy `S0ixStandby/build/Release/S0ixStandby.kext` to the staged EFI. From `EFI/OC`, run `shasum -a 256 -c /path/to/active-files.sha256` to compare against the December 16 baseline files.


The current `config.plist` contains 29 Kernel Add entries: 25 enabled and four disabled fallbacks. It uses `LauncherOption=Disabled` and writes Bluetooth initialization data, `prev-lang:kbd=en-US:0` and `run-efi-updater=No`. See the [EFI inventory and configuration](docs/efi-inventory.md).

## Patches and settings

```text
ps2kbdonly=1 -allow3d -disablegfxfirmware -igfxdvmt -tgldmic -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -s0ixacnortc -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa -nopsr -wex-tgl-edp-legacy
```

| Area | Change |
| --- | --- |
| Metal and DVMT | `-allow3d -disablegfxfirmware` selects accelerated rendering with host scheduling. `-igfxdvmt` works with the 60 MB framebuffer stolen-memory setting. Keep the three display power flags listed above |
| Internal panel link rate | `-wex-tgl-edp-legacy` restores native probing and rate writes on Tiger Lake while keeping DP retries and lane alignment checks. The switch applies across Tiger Lake regardless of panel model |
| Internal display PLL | `-wex-tgl-panel-wake-pll` reapplies panel PLL settings on the supported eDP wake path, including the observed display Doze/Wake transition |
| GPU context across Deep Idle | CSB12 uses guarded reinitialization. The optional `-wex-tgl-s0-csb-resync` snapshot path remains in the code. Both the tested boot and the public template leave it disabled |
| GPU scanline waits | `-wex-tgl-render-wait-wa` requires the physical `8086:9A49` GPU and a matching Apple TGL driver ABI. It checks the render engine during queue initialization, retained-queue wake or GPU reset and uses a masked write and readback for bits `0x1080` in `RING_PSMI_CTL 0x2050` while ForceWake is held. [i915 Tiger Lake workarounds](https://github.com/torvalds/linux/blob/v6.12/drivers/gpu/drm/i915/gt/intel_workarounds.c) · [WhateverXe XPS fork](https://github.com/jkbuha/WhateverXe) |
| PSR / VBL | `-nopsr` disables AppleIntelTGLGraphicsFramebuffer Panel Self Refresh. The old wake path logged `startFrame == endFrame` VBL timeouts that progressed to `WAIT_ON_SCANLINE`; one 14 minute 36 second post-wake run on December 1 with PSR disabled produced no new VBL timeout and no GPU reset. See [PSR / VBL wake fix](docs/psr-vbl-wake-fix.md) |
| Keyboard and touchpad | `-wex-inputwake` and `ps2kbdonly=1` cover PS/2 IRQ1 and Tiger Lake-LP GPI0 wake. Before Deep Idle, the tested build routes pin 16 to the IOAPIC, sets active-low input and restores PADCFG on wake. The I²C stack uses upstream VoodooI2C/HID and I²C1 `force-polling` as Data `01` |
| Wi-Fi | With `-s0ixwifipm`, the local S0ixStandby 0.5.20 build returns CNVi from D3 to D0 and restores BARs and PCI command if configuration is lost. The recorded Deep Idle cycle reported D3 → D0 |
| Audio and GPU device properties | On `PciRoot(0x0)/Pci(0x1F,0x3)`, `layout-id` is Data `15000000`. On `PciRoot(0x0)/Pci(0x2,0x0)`, `framebuffer-patch-enable` is `01000000` and `framebuffer-stolenmem` is `0000C003` |

The nine SSDTs cover XCPM, EC/USBX, RHUB, RTC, PNLF backlight, the TPD0 resource table, PEPD, Deep Idle and the BAT1 battery-full wrapper, in that order. The template also contains 15 BIOS-specific ACPI patches for missing scopes, I²C/SPI initialization, `_CRS → XCRS` for TPD0, `_STA → XSTA` for PEPD and `_BST → XBST` for BAT1. Apply the matching SSDTs and ACPI patches together.

Use `iasl` to build the DSL files. The manifest records the original AML hashes. If a rebuilt hash differs, check the compiler version and the source. Use the matching Dortania prebuilt AML for `SSDT-PLUG-DRTNIA.aml`. [Dortania prebuilt SSDT-PLUG-DRTNIA](https://github.com/dortania/Getting-Started-With-ACPI/blob/master/extra-files/compiled/SSDT-PLUG-DRTNIA.aml)

## Verification and feature status

| Status | Function and evidence |
| --- | --- |
| **Public seed · boot test pending** | The completed directory needs its own boot test with all required upstream files, including the pinned `927797d` VoodooI2C build |
| **December 16, 2026 · internal EFI reboot** | The 0.9.0 compatibility build loaded with `WEXTGLLegacyRateRequested=Yes`, `WEXTGLTrainingRateReady=No` and `WEXDPChannelEqualizationReady=Yes`. DPCD `0x100` read back `14 84` after the write. The internal display ran at 2880 × 1800 and 90 Hz with Metal 2 |
| **December 16, 2026 · Deep Idle sleep/wake fix** | Two AC Deep Idle cycles (207 s and 412 s) had zero automatic DarkWakes and 0.815/0.833 s wake times; S0ixStandby reported battery state `ok` and `FullyCharged=Yes`, with no new GPU Restart, watchdog or panic reports. See [Deep Idle sleep/wake fix](docs/s0ix-sleep-wake-fix.md#english) |
| **December 16, 2026 · driver status** | RenderWait, Panel WakePLL, InputWake, CSB12 and `TGLPushConstantHoldWorkaroundReady` (`Wa_1409804808`) reported ready. This check covered driver loading and panel startup. Wake and reset behavior still need testing |
| **November 29, 2026 · original USB EFI** | USB boot, expected WhateverXe UUID and boot arguments, 2880 × 1800 internal display at 90 Hz, and Metal 2 reported by macOS |
| **November 29, 2026 · original USB EFI** | The user confirmed the internal display and touchpad work. On AC power, the logs recorded one Deep Idle cycle of about 56 seconds with RenderWait enabled, and the user confirmed the display and touchpad worked after wake |
| **December 1, 2026 · earlier display wake test** | Completed one internal-display off/on cycle with `-nopsr`. After wake, 14 minutes 36 seconds produced 0 new `Wait for VBL timed out`, 0 new GPU-progress/hardware errors and 0 new `Kernel_*.gpuRestart`. One scanline warning at display-off and one flip warning at wake did not cascade |
| **Earlier build observations** | `WEXTGLRenderWaitReady`, `WEXTGLPanelWakePLLReady`, `TGLS0SleepHookRouted`, `TGLCSB12Routed` and `WEXInputWakeReady` all reported Yes. Both checks read back `0x1090`, so the test cycle did not exercise the corrective write. The Wi-Fi PCI state moved from D3 to D0 |
| **December 1, 2026 · Wi-Fi test** | AirportItlwm PR #44 is loaded as `fw: 77.563a6e92.0`. Wi-Fi off/on with an `airportd` reload recovered in 10.2 seconds, with a 0.502-second association phase; sleep/wake recovered in about five seconds. Full cold boot after the final Auto-Join setting, throughput and repeated wake remain to be recorded |
| **Loaded, functional testing pending** | The internal audio and microphone devices enumerated. Speaker playback, headphone jack, audio recording and Bluetooth pairing and audio with real devices still need tests |
| **Earlier verification showed gaps** | The AWDL interface was previously absent, leaving AirDrop and related Continuity features unresolved. Earlier SLP_S0 measurements were zero. Actual S0ix residency and sleep power targets remain unverified |
| **Pending** | Long-term Metal/UI stability after wake, full-system sleep/wake, repeated overnight sleep, battery-only sleep, automatic sleep, lid wake, touchpad as the sole wake source and a real corrective register write after GPU reset. The older build produced GPU resets minutes after the display turned on; the December 1 display-only pass is recorded above |
| **Pending** | HDMI and external-display reconnection and wake, Thunderbolt/USB4 hot plug, automatic brightness, DRM and prolonged video playback, AirPlay/Handoff/Universal Clipboard, FileVault, full SIP and macOS/Windows boot from the internal EFI with the USB drive removed |

Focused source tests cover the retained CSB wake path, masked register writes, owner validation, invalid readback and existing ForceWake balance. Some Apple driver replay tests require specific original Mach-O inputs. [config.template.plist](config.template.plist) passes OpenCore 1.0.8 `ocvalidate`; this structural check does not mean that the repository reconstruction has completed a real boot test.


## Change log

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
- Added nested Actions ZIP extraction and download retries to `complete-efi.py`.
- Organized the live EFI from 42 kext directories to 24 referenced bundles; moved 18 experiments and two ACPI files into Backups.
- Added the [EFI inventory](docs/efi-inventory.md) and [AX201 / AirportItlwm notes](docs/wifi-ax201-sequoia.md).
- Added the four disabled fallback entries, Bluetooth NVRAM initialization and `LauncherOption=Disabled` to the public config.

### December 1, 2026 — PSR / VBL and WhateverXe

- Added `-nopsr` and the WhateverXe RenderWait build containing `Wa_1409804808`.
- One 14m36s post-wake observation had no new VBL timeout or GPU reset.
- See [PSR / VBL notes](docs/psr-vbl-wake-fix.md).

### November 29, 2026

- Recorded the first bootable USB EFI, internal display, touchpad, Metal 2, Deep Idle and Wi-Fi D0 experiments.

## FAQ

### Why does the UI stutter or GPU-hang after sleep/wake?

Run `python3 scripts/check-sleep-fix.py` first. On this machine the trigger was the EC stopping just short of full while macOS did not report `FullyCharged`, causing DarkWakes every 4–5 minutes and repeated Tiger Lake resumes until the RCS Ring stalled. The template now blocks that path with `-s0ixacnortc` and the BATFULL SSDT; see the [Deep Idle sleep/wake notes](docs/s0ix-sleep-wake-fix.md#english).

### Wi-Fi networks are visible, but the hotspot does not auto-join

Check System Settings → Wi-Fi → Details → Auto-Join. macOS may store a phone hotspot with `PersonalHotspot=True` and `AutoJoinDisabled=True`; the driver can be healthy while no join is attempted. A temporary CoreWLAN cache change may be restored by iCloud, so use System Settings or `networksetup`.

### Why are AirDrop, Handoff and Universal Clipboard unavailable?

The current AirportItlwm build does not expose `awdl0`. This is an unresolved driver limitation, not a normal Wi-Fi connectivity failure.

### Why does a full Wi-Fi scan still take about nine seconds?

This build improves auto-join and reconnect timing but does not include the unmerged `itlwm_scanout=360` scan-dwell patch. An immediate second scan returning `Resource busy` is a known symptom.

### The GitHub Actions completion artifact fails to download

`nightly.link` is a third-party proxy for GitHub Actions artifacts and may return a transient 500. The script retries; if it still fails, download the outer ZIP from the same CI run manually, name it `AirportItlwm-pr44.zip`, and run:

```sh
python3 scripts/complete-efi.py --archives /path/to/archives
```

### Why is the Release ZIP different from main?

The historical `82nc-2026.12.01` asset predates `-nopsr`, PR #44 Wi-Fi and the 0.9.0 panel fix. Use the matching kext, [configuration template](config.template.plist) and [EFI inventory](docs/efi-inventory.md) from `main`.

### Can this EFI be shared as a ready-to-use download?

No. Generate a unique SMBIOS, recheck ACPI/PCI paths for the target hardware, and install the matching WhateverXe-Graphics and TGLDmic system components. Never publish a config containing real `MLB`, serial number, UUID or ROM values.

## Boot checks and rollback

Run `python3 scripts/check-display.py` on the reference laptop to check the loaded driver, eDP trace and boot errors. See the [reference results](docs/whateverxe-0.9.0-edp.md#english) or use the commands below to inspect individual components.

```sh
sysctl -n kern.bootargs
sysctl -n kern.bootargs | grep -- '-wex-tgl-edp-legacy'
kmutil showloaded --list-only | grep -E 'WhateverXe|VoodooI2C|S0ixStandby|AirportItlwm'
system_profiler SPAirPortDataType | grep -E 'Firmware Version|Status|Transmit Rate'
/usr/bin/log show --last boot --info --style compact --predicate 'process == "kernel" AND (eventMessage CONTAINS "Phase 1 of link training failed" OR eventMessage CONTAINS "FB0: Hardware mode set failed" OR eventMessage CONTAINS "FB0 is not enabled")'
system_profiler SPDisplaysDataType | grep -E 'Metal Support|Online|Resolution|UI Looks like'
ioreg -l -w0 | grep -E 'WEXTGLRenderWait(Ready|Live)|WEXTGLPanelWakePLLReady|WEXTGLLegacyRateRequested|WEXTGLTrainingRateReady|WEXDPChannelEqualizationReady|TGLPushConstantHoldWorkaroundReady|TGLCSB12Routed|WEXInputWakeReady|Wi-Fi PCI power state'
ioreg -l -w0 | grep -E 'TPD0|VoodooI2CHIDDevice|VoodooI2CPrecisionTouchpadHIDEventDriver'
pmset -g log | grep -E 'Entering Sleep|Wake from|Display is turned' | tail -30
/usr/bin/log show --last 20m --style compact --predicate 'process == "kernel" AND (eventMessage CONTAINS "Wait for VBL timed out" OR eventMessage CONTAINS "scanline not advancing" OR eventMessage CONTAINS "Flip called without enabling VBL")'
ls -lt /Library/Logs/DiagnosticReports | grep -E 'gpuRestart|panic' | head
```

With the compatibility option enabled, expect `WEXTGLTrainingRateReady=No` together with `WEXTGLLegacyRateRequested=Yes`. These flags indicate native rate programming. Also check the display mode, visible output and current boot log.

1. On cold boot, check the internal display, touchpad and Metal 2. Test display-only sleep/wake and actual Deep Idle separately. Use the desktop for at least 15 minutes after each wake. Record fresh GPU reset reports and any observed lag.
2. Change one component at a time and keep a bootable USB EFI. Record the power source, wake source, boot device and GPU report timestamps.
3. If the screen stays black after upgrading, use a bootable USB or Windows to mount the target EFI. Restore your own pre-upgrade `EFI/OC/config.plist` and matching WhateverXe bundle. Verify that `BundlePath` points to the restored kext before rebooting. Removing only `-wex-tgl-edp-legacy` restores upstream rate selection and may reproduce the black screen. For the earlier PSR experiment, see [PSR / VBL notes](docs/psr-vbl-wake-fix.md).
4. If the touchpad fails on cold boot, first check `TPD0 → VoodooI2CHID → AppleMultitouchDevice`. An earlier experimental VoodooI2C WakeReset build failed to probe the controller on cold boot.
5. To roll back Wi-Fi, replace only `AirportItlwm.kext`; do not change ACPI, graphics or unrelated kexts at the same time. If a phone hotspot does not auto-join, first verify Auto-Join under System Settings → Wi-Fi → Details. A temporary CoreWLAN cache change may be restored by iCloud after reboot. See [AX201 / AirportItlwm notes](docs/wifi-ax201-sequoia.md).
