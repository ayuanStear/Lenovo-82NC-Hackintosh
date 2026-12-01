# Lenovo 82NC EFI 清单与当前配置

[简体中文](#简体中文) · [English](#english)

- 记录日期：2026-12-01
- 目标系统：macOS Sequoia 15.8.3（24H241）
- OpenCore：1.0.8（当前核心为 DEBUG 构建）
- SMBIOS：`MacBookPro16,2`

## 简体中文

### 当前目录概览

```text
EFI/
├── BOOT/
│   └── BOOTx64.efi
└── OC/
    ├── ACPI/                 8 个启用的 SSDT
    ├── Backups/              旧驱动、旧 config、未使用实验文件
    ├── Drivers/              3 个 OpenCore 驱动
    ├── Kexts/                24 个被 config 引用的 kext bundle
    ├── Resources/            OpenCanopy 主题资源
    ├── OpenCore.efi
    └── config.plist
```

整理前 `Kexts` 有 42 个目录，其中 18 个没有被 `config.plist` 引用；整理后 `Kexts` 只保留 24 个被引用的 bundle。未引用文件已移入：

`EFI/OC/Backups/Unused-20261201/`

整理前的完整 EFI 备份不放入公开仓库，避免发布机器身份与私有配置。

### ACPI

| AML | 状态 | 用途 |
| --- | --- | --- |
| `SSDT-PLUG-DRTNIA.aml` | 启用 | Intel XCPM 插件 |
| `SSDT-EC-USBX-LAPTOP.aml` | 启用 | EC 条件设备与 USB 供电属性 |
| `SSDT-RHUB-82NC.aml` | 启用 | PCH xHCI 原生 USB 端口枚举 |
| `SSDT-RTC-82NC.aml` | 启用 | Darwin 下选择 legacy RTC |
| `SSDT-PNLF-82NC.aml` | 启用 | 内屏背光设备 `PC00.GFX0`，UID 19 |
| `SSDT-TPD0-82NC.aml` | 启用 | ELAN I²C HID 触控板，轮询模式释放 I²C1 PCI 中断 |
| `SSDT-PEPD-82NC.aml` | 启用 | Darwin 下暴露原生低功耗 ACPI 设备 |
| `SSDT-DEEPIDLE.aml` | 启用 | S0ixStandby Deep Idle 支持 |

移入备份的 ACPI：

- `SSDT-PNLF.aml`
- `SSDT-TPD0-82NC-GPIO.aml`

### OpenCore 驱动

| 驱动 | 状态 | 用途 |
| --- | --- | --- |
| `OpenRuntime.efi` | 启用 | OpenCore 运行时服务 |
| `OpenHfsPlus.efi` | 启用 | HFS+ 文件系统读取 |
| `OpenCanopy.efi` | 启用 | 图形启动选择器 |

### 启用的 kext

当前 config 有 29 个 Kernel Add 条目，其中 25 个启用；嵌套插件由父 bundle 加载。

| Kext | 版本 | 用途与状态 |
| --- | --- | --- |
| Lilu | 1.7.2 | 内核补丁框架 |
| AMFIAnchor | 0.1.2 | 图形栈签名锚点 |
| AMFIAnchorInjector | 1.0.0 | WhateverXe 图形签名 CA |
| WhateverXe | 0.8.6 RenderWait 20261129 | Iris Xe、内屏 PLL、CSB、输入唤醒；二进制 SHA-256 `79985c106048bcf8dbcc2928f8aa40276ee1e332aba98b8c632a6110ede725c9` |
| PC711Probe | 1.8.1 | SK hynix PC711 NVMe 匹配 |
| VirtualSMC | 1.3.8 | SMC 模拟 |
| SMCBatteryManager | 1.3.8 | 电池状态 |
| CpuTscSync | 1.1.2 | CPU TSC 同步 |
| VoodooPS2Controller | 2.3.7 | PS/2 控制器、键盘、鼠标 |
| AirportItlwm | 2.4.0 PR #44 `59cec91` | AX201 Wi-Fi，固件 `77.563a6e92.0`；二进制 SHA-256 `bc35eda5579e83b087285a2e5a1c2b77839f9ce92e3c98f940d4aff259d3d80c` |
| BrightnessKeys | 1.0.3 | 亮度键处理 |
| AppleALC | 1.9.8 | Realtek ALC287 音频 |
| TGLDmic | 0.5.0 | Tiger Lake 数字麦克风 |
| VoodooI2C | 2.9.1（Dortania `927797d` 构建） | Tiger Lake-LP I²C 控制器 |
| VoodooGPIO | 1.1 | GPIO 支持 |
| VoodooI2CServices | 1.0 | I²C 服务 |
| VoodooInput | 1.1.7 | 多点触控输入 |
| VoodooI2CHID | 1.0 | ELAN PNP0C50 触控板 |
| ECEnabler | 1.0.6 | EC 电池字段读取 |
| IntelBluetoothFirmware | 2.4.0 | AX201 蓝牙固件 |
| IntelBTPatcher | 2.4.0 | Intel 蓝牙兼容补丁 |
| BlueToolFixup | 2.7.2 | Sequoia 蓝牙兼容 |
| S0ixStandby | 0.5.20 + 本机 D0 补丁 | Deep Idle 后恢复 CNVi PCI 状态 |

### 禁用的 fallback kext

以下条目保留在 config 中但 `Enabled=false`，当前不会加载：

| Kext | 版本 | 用途 |
| --- | --- | --- |
| WhateverGreen | 1.7.1 | Recovery VESA 模式 fallback |
| NVMeFix | 1.1.3 | NVMe 电源/兼容性 fallback |
| USBToolBox | 1.2.0 | USB 枚举 fallback |
| UTBDefault | 1.0 | 安装阶段 USB controller matching |

发布种子不保证包含这些禁用文件；启用前必须自行补齐并重新验证。

### 本地补丁

| 补丁 | 作用 |
| --- | --- |
| `patches/whateverxe-0.8.6-lenovo-82nc.patch` | WhateverXe RenderWait、Panel PLL、retained CSB、InputWake、Tiger Lake `Wa_1409804808` 与 82NC profile |
| `patches/s0ixstandby-wifi-d0.patch` | Deep Idle 后把 CNVi PCI function 恢复至 D0 |
| `patches/tgldmic-halsiri.patch` | TGLDmic HAL / Siri 输入修复 |

AirportItlwm PR #44 是外部 GitHub Actions 二进制，不属于本地源码补丁；来源和哈希由 `UPSTREAM.tsv` / `active-files.sha256` 固定。

### config 关键配置

```text
SMBIOS: MacBookPro16,2
LauncherOption: Disabled
SecureBootModel: Disabled
csr-active-config: 03080000
PickerMode: External
PickerTimeout: 10s
```

启动参数：

```text
ps2kbdonly=1 -allow3d -disablegfxfirmware -igfxdvmt -tgldmic
-nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm
-wex-tgl-s0-csb-resync -wex-tgl-panel-wake-pll -wex-inputwake
-wex-tgl-render-wait-wa -nopsr
```

NVRAM 中额外写入：

- `bluetoothExternalDongleFailed = 00`
- `bluetoothInternalControllerInfo = 16 bytes zero`
- `prev-lang:kbd = en-US:0`
- `run-efi-updater = No`

公开模板不包含原机 `MLB`、`SystemSerialNumber`、`SystemUUID`、`ROM`。

### 哈希与完整性

- `active-files.sha256`：36 个活动 EFI 文件，与当前启动分区逐项一致。
- `SHA256SUMS.txt`：仓库分发文件、补丁、文档和补全脚本的 SHA-256。
- `AirportItlwm` 外层 Actions ZIP：`62f0c2889466d6c9176e559adb7eaafff1437144b769e23cc98aa78eb7adb30a`
- `AirportItlwm` Mach-O：`bc35eda5579e83b087285a2e5a1c2b77839f9ce92e3c98f940d4aff259d3d80c`

### 清理记录

2026-12-01 移入 `Backups/Unused-20261201` 的未引用项目：

- 2 套 VoodooI2C WakeReset 实验构建
- 1 套 VoodooI2CHID WakeDiag 构建
- 15 套 WhateverXe 历史/实验构建
- 2 个未引用 ACPI 文件

旧 AirportItlwm `7204c69` 驱动保留在：

`EFI/OC/Backups/AirportItlwm.kext.7204c69-old`

---

## English

### Current layout

```text
EFI/
├── BOOT/
│   └── BOOTx64.efi
└── OC/
    ├── ACPI/                 8 enabled SSDTs
    ├── Backups/              old drivers, configs and unused experiments
    ├── Drivers/              3 OpenCore drivers
    ├── Kexts/                24 config-referenced kext bundles
    ├── Resources/            OpenCanopy resources
    ├── OpenCore.efi
    └── config.plist
```

Before cleanup, `Kexts` contained 42 directories and 18 were not referenced by `config.plist`. They were moved, not deleted, to:

`EFI/OC/Backups/Unused-20261201/`

A private full-EFI snapshot is kept outside the public repository.

### ACPI

| AML | State | Purpose |
| --- | --- | --- |
| `SSDT-PLUG-DRTNIA.aml` | Enabled | Intel XCPM plugin |
| `SSDT-EC-USBX-LAPTOP.aml` | Enabled | EC device and USB power properties |
| `SSDT-RHUB-82NC.aml` | Enabled | PCH xHCI native USB enumeration |
| `SSDT-RTC-82NC.aml` | Enabled | Select legacy RTC for Darwin |
| `SSDT-PNLF-82NC.aml` | Enabled | Internal backlight device on `PC00.GFX0`, UID 19 |
| `SSDT-TPD0-82NC.aml` | Enabled | ELAN I²C HID touchpad polling path |
| `SSDT-PEPD-82NC.aml` | Enabled | Native low-power ACPI device on Darwin |
| `SSDT-DEEPIDLE.aml` | Enabled | S0ixStandby Deep Idle support |

Backed-up ACPI files: `SSDT-PNLF.aml`, `SSDT-TPD0-82NC-GPIO.aml`.

### OpenCore drivers

| Driver | State | Purpose |
| --- | --- | --- |
| `OpenRuntime.efi` | Enabled | OpenCore runtime services |
| `OpenHfsPlus.efi` | Enabled | HFS+ filesystem access |
| `OpenCanopy.efi` | Enabled | Graphical boot picker |

### Enabled kexts

The config contains 29 Kernel Add entries: 25 enabled, 4 disabled. Child plugins load through their parent bundles.

| Kext | Version | Purpose / state |
| --- | --- | --- |
| Lilu | 1.7.2 | Kernel patching framework |
| AMFIAnchor | 0.1.2 | Graphics signing anchor |
| AMFIAnchorInjector | 1.0.0 | WhateverXe graphics signing CA |
| WhateverXe | 0.8.6 RenderWait 20261129 | Iris Xe, panel PLL, CSB and input wake; binary SHA-256 `79985c106048bcf8dbcc2928f8aa40276ee1e332aba98b8c632a6110ede725c9` |
| PC711Probe | 1.8.1 | SK hynix PC711 matching |
| VirtualSMC | 1.3.8 | SMC emulation |
| SMCBatteryManager | 1.3.8 | Battery status |
| CpuTscSync | 1.1.2 | CPU TSC synchronization |
| VoodooPS2Controller | 2.3.7 | PS/2 keyboard and pointing device |
| AirportItlwm | 2.4.0 PR #44 `59cec91` | AX201 Wi-Fi, firmware `77.563a6e92.0`; Mach-O SHA-256 `bc35eda5579e83b087285a2e5a1c2b77839f9ce92e3c98f940d4aff259d3d80c` |
| BrightnessKeys | 1.0.3 | Brightness keys |
| AppleALC | 1.9.8 | Realtek ALC287 audio |
| TGLDmic | 0.5.0 | Tiger Lake digital microphone |
| VoodooI2C | 2.9.1 (`927797d` build) | Tiger Lake-LP I²C controller |
| VoodooGPIO | 1.1 | GPIO support |
| VoodooI2CServices | 1.0 | I²C services |
| VoodooInput | 1.1.7 | Multitouch input |
| VoodooI2CHID | 1.0 | ELAN PNP0C50 touchpad |
| ECEnabler | 1.0.6 | EC battery-field access |
| IntelBluetoothFirmware | 2.4.0 | AX201 Bluetooth firmware |
| IntelBTPatcher | 2.4.0 | Intel Bluetooth compatibility |
| BlueToolFixup | 2.7.2 | Sequoia Bluetooth compatibility |
| S0ixStandby | 0.5.20 + local D0 patch | Restore CNVi PCI state after Deep Idle |

### Disabled fallback kexts

| Kext | Version | Purpose |
| --- | --- | --- |
| WhateverGreen | 1.7.1 | Recovery VESA fallback |
| NVMeFix | 1.1.3 | NVMe power/compatibility fallback |
| USBToolBox | 1.2.0 | USB enumeration fallback |
| UTBDefault | 1.0 | Installation USB controller matching |

The distribution seed does not guarantee that these disabled binaries are present. Add and validate them before enabling.

### Local patches

| Patch | Purpose |
| --- | --- |
| `patches/whateverxe-0.8.6-lenovo-82nc.patch` | RenderWait, panel PLL, retained CSB, InputWake, `Wa_1409804808` and the 82NC profile |
| `patches/s0ixstandby-wifi-d0.patch` | Return CNVi to D0 after Deep Idle |
| `patches/tgldmic-halsiri.patch` | TGLDmic HAL / Siri input fix |

AirportItlwm PR #44 is an external GitHub Actions binary, not a local source patch. Its source and hash are pinned in `UPSTREAM.tsv` and `active-files.sha256`.

### Key config values

```text
SMBIOS: MacBookPro16,2
LauncherOption: Disabled
SecureBootModel: Disabled
csr-active-config: 03080000
PickerMode: External
PickerTimeout: 10s
```

Boot arguments:

```text
ps2kbdonly=1 -allow3d -disablegfxfirmware -igfxdvmt -tgldmic
-nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm
-wex-tgl-s0-csb-resync -wex-tgl-panel-wake-pll -wex-inputwake
-wex-tgl-render-wait-wa -nopsr
```

Additional NVRAM data:

- `bluetoothExternalDongleFailed = 00`
- `bluetoothInternalControllerInfo = 16 zero bytes`
- `prev-lang:kbd = en-US:0`
- `run-efi-updater = No`

The public template omits `MLB`, `SystemSerialNumber`, `SystemUUID` and `ROM`.

### Integrity

- `active-files.sha256`: 36 active EFI files; all matched the active boot partition on 2026-12-01.
- `SHA256SUMS.txt`: hashes for distributed repository files, patches, docs and the completion script.
- AirportItlwm outer Actions ZIP: `62f0c2889466d6c9176e559adb7eaafff1437144b769e23cc98aa78eb7adb30a`
- AirportItlwm Mach-O: `bc35eda5579e83b087285a2e5a1c2b77839f9ce92e3c98f940d4aff259d3d80c`

### Cleanup record

Moved to `Backups/Unused-20261201` on 2026-12-01:

- 2 VoodooI2C WakeReset experimental builds
- 1 VoodooI2CHID WakeDiag build
- 15 historical/experimental WhateverXe builds
- 2 unused ACPI files

The old AirportItlwm `7204c69` driver remains at:

`EFI/OC/Backups/AirportItlwm.kext.7204c69-old`
