# Lenovo 82NC · OpenCore Configuration and Maintenance Guide

[简体中文](README.md) · English

Hardware snapshot from November 29, 2026. The target is macOS Sequoia 15.8.3 (24H241, Intel x86_64) with OpenCore 1.0.8. The configuration was tested from a USB boot drive on this machine.

## Hardware

| Item | Recorded configuration |
| --- | --- |
| Model and BIOS | Lenovo 82NC, FJCN75WW (March 17, 2023) |
| CPU and memory | Core i5-11320H (Tiger Lake-H35, 4 cores and 8 threads), 16 GB |
| Integrated GPU | Iris Xe 96 EU, PCI `8086:9A49`, revision `03`, with Metal 2 |
| Internal display | eDP, 2880 × 1800, scaled to 1440 × 900 at 90 Hz |
| Keyboard and touchpad | PS/2 keyboard. ELAN I²C HID touchpad at `\_SB.PC00.I2C1.TPD0`, address `0x15` |
| Wireless and audio | Intel AX201, Realtek ALC287, Intel digital microphone |
| OpenCore SMBIOS model | `MacBookPro16,2` |

## Rebuild the USB EFI

1. Use a Lenovo 82NC with the matching BIOS. Assemble a spare USB boot drive with OpenCore **1.0.8 RELEASE**, including `BOOTx64.efi`, `OpenCore.efi`, `OpenRuntime.efi`, `OpenCanopy.efi` and matching `Resources`. Keep `ocvalidate` available and use the `OpenHfsPlus.efi` build listed in the file manifest. [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) · [OcBinaryData](https://github.com/acidanthera/OcBinaryData)
2. Copy `config.template.plist` to `EFI/OC/config.plist`. Generate a machine-specific `MLB`, `SystemSerialNumber`, `SystemUUID` and six-byte `ROM`. The template preserves the active ACPI match bytes, load order, kernel version ranges, device properties, quirks and boot arguments. [Configuration template](config.template.plist)
3. Place the kexts below in `EFI/OC/Kexts` and keep the order and `BundlePath` values from the template. Entries under `Contents/PlugIns` come from their parent bundle. Install the matching AML files under `EFI/OC/ACPI`. [ACPI source](acpi/) · [Original file hashes](active-files.sha256)
4. Install **WhateverXe-Graphics 0.4.5** in the target Sequoia installation. It supplies the system-side TGL graphics drivers and AppleIntelTGLCompat. Build the OpenCore-injected WhateverXe kext using the instructions below. [WhateverXe-Graphics 0.4.5](https://github.com/b00t0x/WhateverXe-Graphics/releases/tag/v0.4.5)
5. Run `ocvalidate EFI/OC/config.plist`, boot from the spare USB drive and check the internal display, touchpad, Metal and sleep/wake. Check Windows through the firmware's Windows Boot Manager entry. After deploying to the internal EFI, test both systems with the USB drive removed.

The template uses `SecureBootModel=Disabled` and a custom `csr-active-config` for this WhateverXe-Graphics setup. The tested system had relaxed kext-signing and filesystem protections.

### Enabled kexts

The plist specifies the complete load order. Child plugins appear in order within each row.

| Component | Tested version | Purpose and source |
| --- | --- | --- |
| Lilu | 1.7.2 | Patch framework. [Lilu](https://github.com/acidanthera/Lilu) |
| AMFIAnchor / AMFIAnchorInjector | 0.1.2 / 1.0.0 | Loading components required by the WhateverXe-Graphics setup. [AMFIAnchor](https://github.com/b00t0x/AMFIAnchor) |
| WhateverXe | 0.8.6, 82NC RenderWait build | Iris Xe acceleration, internal display and input wake. The EFI bundle is named `WhateverXe-0.8.6-RenderWait-20261129.kext` |
| PC711Probe | 1.8.1 | Supports the SK hynix PC711 SSD in this configuration. The release executable matches the original SHA-256. [PC711Probe v1.8.1](https://github.com/hrx114514x/PC711Probe/releases/tag/v1.8.1) |
| VirtualSMC / SMCBatteryManager | 1.3.8 | SMC emulation and battery status. [VirtualSMC](https://github.com/acidanthera/VirtualSMC) |
| CpuTscSync | 1.1.2 | CPU time stamp counter synchronization. [CpuTscSync](https://github.com/acidanthera/CpuTscSync) |
| VoodooPS2Controller / Keyboard / Mouse | 2.3.7 | PS/2 input chain. [VoodooPS2](https://github.com/acidanthera/VoodooPS2) |
| AirportItlwm | Sequoia 2.4.0 RELEASE alpha `7204c69` | AX201 Wi-Fi. The release executable matches the original SHA-256. [Sequoia release archive](https://github.com/laobamac/itlwm/releases/download/v2.4.0-alpha/AirportItlwm-Sequoia-v2.4.0-RELEASE-alpha-7204c69.zip) |
| BrightnessKeys | 1.0.3 | Brightness keys. [BrightnessKeys](https://github.com/acidanthera/BrightnessKeys) |
| AppleALC / TGLDmic | 1.9.8 / 0.5.0 | ALC287 audio and Intel digital microphone. [AppleALC](https://github.com/acidanthera/AppleALC) · [TGLDmic](https://github.com/labrouss/TGLDmic) |
| VoodooI2CServices / VoodooGPIO / VoodooI2C / VoodooInput / VoodooI2CHID | 1 / 1.1 / 2.9.1 / 1.1.7 / 1 | Upstream input stack for the ELAN I²C HID touchpad. [VoodooI2C](https://github.com/VoodooI2C/VoodooI2C) |
| ECEnabler | 1.0.6 | EC data access for battery reporting. [ECEnabler](https://github.com/1Revenger1/ECEnabler) |
| IntelBluetoothFirmware / IntelBTPatcher / BlueToolFixup | 2.4.0 / 2.4.0 / 2.7.2 | Bluetooth components for the AX201. [IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) · [BrcmPatchRAM](https://github.com/acidanthera/BrcmPatchRAM) |
| S0ixStandby | 0.5.20, local D0 patch | Deep Idle and Wi-Fi PCI power-state recovery. [S0ixStandby](https://github.com/labrouss/S0ixStandby) |

### Build the patched kexts

Run the commands below from this project root. Supply the paths to MacKernelSDK and the Lilu development bundle. You can also check out the already patched source and build it directly. [Patched WhateverXe source commit](https://github.com/ayuanStear/WhateverXe/commit/007bc7afa44b71cb762ec20cd245996dca5721f4)

```sh
git clone https://github.com/b00t0x/WhateverXe.git
git -C WhateverXe checkout --detach 30f6604585988a80a6cc5e469f17c8b4da1a27d2
git -C WhateverXe apply "$PWD/patches/whateverxe-0.8.6-lenovo-82nc.patch"
(
  cd WhateverXe
  python3 tools/build.py --release \
    --sdk /path/to/MacKernelSDK \
    --lilu /path/to/Lilu.kext \
    --output "$PWD/build/82nc"
)
```

Copy `WhateverXe/build/82nc/WhateverXe.kext` to the staged EFI under the name in the template. The original loaded Mach-O UUID was `583CB3D1-7E3A-3F48-8AA5-1456C51AB63C`. Build paths and toolchain differences can change the UUID and hash.

Build S0ixStandby in its own checkout with the Xcode command-line tools and MacKernelSDK. [Wi-Fi D0 source patch](patches/s0ixstandby-wifi-d0.patch)

```sh
git clone https://github.com/labrouss/S0ixStandby.git
git -C S0ixStandby checkout --detach e9c15aa31a3315d518bb414240998629e2ce3e0d
git -C S0ixStandby apply --unidiff-zero "$PWD/patches/s0ixstandby-wifi-d0.patch"
make -C S0ixStandby SDK=/path/to/MacKernelSDK
```

Copy `S0ixStandby/build/Release/S0ixStandby.kext` to the staged EFI. From `EFI/OC`, run `shasum -a 256 -c /path/to/active-files.sha256` to compare against the files used on the tested machine.

## Patches and settings

```text
ps2kbdonly=1 -allow3d -disablegfxfirmware -igfxdvmt -tgldmic -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -wex-tgl-s0-csb-resync -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa
```

| Area | Change |
| --- | --- |
| Metal and DVMT | `-allow3d -disablegfxfirmware` selects accelerated rendering with host scheduling. `-igfxdvmt` works with the 60 MB framebuffer stolen-memory setting. Keep the three display power flags listed above |
| Internal display PLL | `-wex-tgl-panel-wake-pll` reapplies panel PLL settings on the supported eDP wake path, including the observed display Doze/Wake transition |
| GPU context across Deep Idle | `-wex-tgl-s0-csb-resync` snapshots the context status buffer (CSB) before interrupt shutdown. Wake validates whether the queue can be retained or needs guarded reinitialization |
| GPU scanline waits | `-wex-tgl-render-wait-wa` requires the physical `8086:9A49` GPU and a matching Apple TGL driver ABI. It checks the render engine during queue initialization, retained-queue wake or GPU reset and uses a masked write and readback for bits `0x1080` in `RING_PSMI_CTL 0x2050` while ForceWake is held. [i915 Tiger Lake workarounds](https://github.com/torvalds/linux/blob/v6.12/drivers/gpu/drm/i915/gt/intel_workarounds.c) · [WhateverXe XPS fork](https://github.com/jkbuha/WhateverXe) |
| Keyboard and touchpad | `-wex-inputwake` and `ps2kbdonly=1` cover PS/2 IRQ1 and Tiger Lake-LP GPI0 wake. Before Deep Idle, the tested build routes pin 16 to the IOAPIC, sets active-low input and restores PADCFG on wake. The I²C stack uses upstream VoodooI2C/HID and I²C1 `force-polling` as Data `01` |
| Wi-Fi | With `-s0ixwifipm`, the local S0ixStandby 0.5.20 build returns CNVi from D3 to D0 and restores BARs and PCI command if configuration is lost. The recorded Deep Idle cycle reported D3 → D0 |
| Audio and GPU device properties | On `PciRoot(0x0)/Pci(0x1F,0x3)`, `layout-id` is Data `15000000`. On `PciRoot(0x0)/Pci(0x2,0x0)`, `framebuffer-patch-enable` is `01000000` and `framebuffer-stolenmem` is `0000C003` |

The eight SSDTs cover XCPM, EC/USBX, RHUB, RTC, PNLF backlight, the TPD0 resource table, PEPD and Deep Idle, in that order. The template also contains 14 BIOS-specific ACPI patches for missing scopes, I²C/SPI initialization, `_CRS → XCRS` for TPD0 and `_STA → XSTA` for PEPD. Apply the matching SSDTs and ACPI patches together.

Use `iasl` to build the DSL files. The manifest records the original AML hashes. If a rebuilt hash differs, check the compiler version and the source. Use the matching Dortania prebuilt AML for `SSDT-PLUG-DRTNIA.aml`. [Dortania prebuilt SSDT-PLUG-DRTNIA](https://github.com/dortania/Getting-Started-With-ACPI/blob/master/extra-files/compiled/SSDT-PLUG-DRTNIA.aml)

## Verification and feature status

| Status | Function and evidence |
| --- | --- |
| **Verified** | USB boot, expected WhateverXe UUID and boot arguments, 2880 × 1800 internal display at 90 Hz, and Metal 2 reported by macOS |
| **Verified** | The user confirmed the internal display and touchpad work. On AC power, the logs recorded one Deep Idle cycle of about 56 seconds with RenderWait enabled, and the user confirmed the display and touchpad worked after wake |
| **Observed** | `WEXTGLRenderWaitReady`, `WEXTGLPanelWakePLLReady`, `TGLS0SleepHookRouted`, `TGLCSB12Routed` and `WEXInputWakeReady` all reported Yes. Both checks read back `0x1090`, so the test cycle did not exercise the corrective write. The Wi-Fi PCI state moved from D3 to D0 |
| **Loaded, functional testing pending** | The internal audio and microphone devices enumerated. Speaker playback, headphone jack, audio recording and Bluetooth pairing and audio with real devices still need tests. Wi-Fi reconnection latency, throughput and repeated wake also need testing |
| **Earlier verification showed gaps** | The AWDL interface was previously absent, leaving AirDrop and related Continuity features unresolved. Earlier SLP_S0 measurements were zero. Actual S0ix residency and sleep power targets remain unverified |
| **Pending** | Long-term Metal and UI stability after wake, a separate display-only sleep/wake cycle on this build, repeated overnight sleep, battery-only sleep, automatic sleep, lid wake, touchpad as the sole wake source and a real corrective register write after GPU reset. The older build produced GPU resets minutes after the display turned on |
| **Pending** | HDMI and external-display reconnection and wake, Thunderbolt/USB4 hot plug, automatic brightness, DRM and prolonged video playback, AirPlay/Handoff/Universal Clipboard, FileVault, full SIP and macOS/Windows boot from the internal EFI with the USB drive removed |

Focused source tests cover the retained CSB wake path, masked register writes, owner validation, invalid readback and existing ForceWake balance. Some Apple driver replay tests require specific original Mach-O inputs. The EFI template passes OpenCore 1.0.8 `ocvalidate`.

## Agent checks and rollback

```sh
sysctl -n kern.bootargs
kmutil showloaded --list-only | grep -E 'WhateverXe|VoodooI2C|S0ixStandby'
system_profiler SPDisplaysDataType | grep -E 'Metal Support|Online|Resolution'
ioreg -l -w0 | grep -E 'WEXTGLRenderWait(Ready|Live)|WEXTGLPanelWakePLLReady|TGLS0SleepHookRouted|TGLCSB12Routed|WEXInputWakeReady|Wi-Fi PCI power state'
ioreg -l -w0 | grep -E 'TPD0|VoodooI2CHIDDevice|VoodooI2CPrecisionTouchpadHIDEventDriver'
pmset -g log | grep -E 'Entering Sleep|Wake from|Display is turned' | tail -30
ls -lt /Library/Logs/DiagnosticReports | grep -E 'gpuRestart|panic' | head
```

1. On cold boot, check the internal display, touchpad and Metal 2. Test display-only sleep/wake and actual Deep Idle separately. Use the desktop for at least 15 minutes after each wake. Record fresh GPU reset reports and any observed lag.
2. Change one component at a time and keep a bootable USB EFI. Record the power source, wake source, boot device and GPU report timestamps.
3. If the display stays black or input stops working, restore the previous `config.plist` and the kext it references. The prior rollback build is `WhateverXe-0.8.6-PadCfgWake-20261129-165306.kext`. On the original USB drive, `82NC-tools/render-wait-20261129/restore-config.bat` restores the matching plist from Windows.
4. If the touchpad fails on cold boot, first check `TPD0 → VoodooI2CHID → AppleMultitouchDevice`. An earlier experimental VoodooI2C WakeReset build failed to probe the controller on cold boot.
