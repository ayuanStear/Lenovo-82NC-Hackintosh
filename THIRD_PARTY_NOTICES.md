# Third-party notices

The repository contains a reconstructed EFI seed and source patches. The top-level project has no license that replaces the terms of the components below.

The `EFI/OC/Kexts` files that are downloaded by `scripts/complete-efi.py` remain under their upstream terms. The script verifies fixed SHA-256 values before placing them in the EFI tree. `UPSTREAM.tsv` records the exact source URL and component paths. The public config also contains disabled fallback entries for WhateverGreen 1.7.1, NVMeFix 1.1.3, USBToolBox 1.2.0 and UTBDefault 1.0. These binaries are not guaranteed to be present in the seed; obtain them from their upstream projects and review their licenses before enabling them.

| Component | Version or revision | License and distribution note |
| --- | --- | --- |
| OpenCorePkg files | 1.0.8 | BSD notices are in `licenses/OpenCorePkg-LICENSE`. OpenHfsPlus also contains the BSD notices in its source files. |
| Lilu, VirtualSMC, CpuTscSync, BrightnessKeys, AppleALC | Recorded versions in the README | BSD-3-Clause notices are in `licenses/`. Lilu also uses Capstone and HDE notices in its upstream source tree. |
| AMFIAnchor and injector | 0.1.2 | BSD-3-Clause, with dependency and research notices in `licenses/AMFIAnchor-NOTICES.md`. |
| WhateverXe | [0.9.0 source](https://github.com/b00t0x/WhateverXe/commit/6a928354b034fa6f43eafba795d0293a6d8ea37c) with [82NC changes](patches/whateverxe-0.9.0-lenovo-82nc.patch) | [WhateverXe license](licenses/WhateverXe-LICENSE) |
| S0ixStandby | Local [Wi-Fi D0 build](patches/s0ixstandby-wifi-d0.patch); `SSDT-BATFULL-82NC.dsl` is adapted from its BSD-3-Clause ACPI example | [S0ixStandby license](licenses/S0ixStandby-LICENSE) |
| TGLDmic | 0.5.0 | BSD-3-Clause code with the Intel SOF firmware notice in `licenses/TGLDmic-SOF-Intel-LICENSE`. |
| VoodooI2C family | commit `927797d4fcf5aaf2f4ccddd3daafd93f53d3adbf` | GPL components and upstream notices. The exact binary is downloaded from the pinned Dortania build artifact. |
| VoodooPS2 | 2.3.7 | APSL notices and component-specific terms apply. The binary is downloaded from the upstream release. |
| AirportItlwm | 2.4.0 PR #44 alpha, merge `59cec91` (`90d4c8e` + `7204c69`) | GPL-2.0 and Intel firmware terms apply. The PR #44 firmware API 77 binary is downloaded through the pinned GitHub Actions artifact proxy, not redistributed in this repository. Preserve the upstream firmware license and do not modify the firmware. |
| IntelBluetoothFirmware and IntelBTPatcher | 2.4.0 | GPL-3.0 and Intel firmware terms apply. Preserve the upstream firmware license and do not modify the firmware. |
| BlueToolFixup | 2.7.2 | GPL-2.0 terms apply through BrcmPatchRAM. |
| PC711Probe | 1.8.1 | PolyForm Noncommercial 1.0.0. Noncommercial use only. The required notice is `Copyright 2026 hrx114514x.` and the complete terms are in `licenses/PC711Probe-LICENSE`. |
| ECEnabler | 1.0.6 | The upstream source does not contain a clear redistribution license. Obtain it through the fixed upstream release and review its terms before redistribution. |
| SSDT-PLUG-DRTNIA | fixed upstream file | The upstream ACPI repository does not state a repository-wide redistribution license. The script obtains the exact file for this profile. |
| OcBinaryData Resources | fixed commit `640e7e9240938f2529e725351e1e1150dc3569db` | Resources are obtained by the script because the upstream tree does not provide a single clear redistribution license for all assets. |

The repository does not redistribute the Apple TGL graphics binaries installed by WhateverXe-Graphics under `/Library/Extensions` or `/Library/GPUBundles`. Those files must be obtained from their upstream distribution.

The TGLDmic HAL package in `downloads/` is an unsigned local package. It installs only the HAL bundle and restarts `coreaudiod`. Review it before installation and retain the BSD-3-Clause and Intel firmware notices.
