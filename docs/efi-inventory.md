# Lenovo 82NC EFI 清单与当前配置

[简体中文](#简体中文) · [English](#english)

- 记录日期：2026-12-18
- 目标系统：macOS Sequoia 15.8.3（24H241）
- OpenCore：1.0.8（当前核心为 DEBUG 构建）
- SMBIOS：`MacBookPro16,2`

## 简体中文

### 实机与公开模板

2026 年 12 月 18 日，联想 82NC 在原机 EFI 上加载了 `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext`、`XeGuC.kext 0.2.0` 和 `XeGuCFirmware.kext 0.1.0`，使用 GuC 70.49.5 + Scheduler 3。重启后的首个观察窗口内未出现 GPU hang、GPURestart、Metal 00000813 或 WindowServer watchdog；随后 13:11:04 → 13:15:38 的 274 秒 AC 睡眠唤醒 `0.936s`，未出现 eDP Phase 2 链路训练失败或显示 capabilities 丢失。详见 [XeGuC Scheduler 3 修复](xeguc-scheduler3-gpu-fix.md) 与 [eDP Phase 2 唤醒重试](tgl-panel-wake-phase2-retry.md)。

同一套 EFI 还保留了此前验证/配置的 82NC eDP 兼容、Panel WakePLL、InputWake、RenderWait、CSB12、POSH 修复、BATFULL RTC DarkWake 阻断、SSDT-LIDWAKE、S0ixStandby 0.10.6 LPSS D3、电源键参数和 AirportItlwm wakefix v2。相关记录：[eDP](whateverxe-0.9.0-edp.md)、[eDP Phase 2 唤醒重试](tgl-panel-wake-phase2-retry.md)、[Deep Idle](s0ix-sleep-wake-fix.md)、[输入/电源/LPSS 唤醒](s0ix-input-wake-fixes.md)、[Wi-Fi wakefix v2](wifi-wakefix-v2.md)。

公开 [EFI 种子](../EFI/) 只含部分文件；补全脚本会按 [UPSTREAM.tsv](../UPSTREAM.tsv) 下载 XeGuC 0.2.0、PC711Probe、Intel Bluetooth、BlueToolFixup、ECEnabler、VoodooPS2、VoodooI2C、Dortania `SSDT-PLUG-DRTNIA.aml` 和 OpenCanopy Resources。使用前填写自己的 SMBIOS 信息，并在备用 U 盘测试。

### 实机目录概览

```text
EFI/
├── BOOT/
│   └── BOOTx64.efi
└── OC/
    ├── ACPI/                 10 个启用的 SSDT
    ├── Backups/              旧驱动、旧 config、未使用实验文件（不随种子发布）
    ├── Drivers/              3 个 OpenCore 驱动
    ├── Kexts/                26 个被 config 引用的顶层 kext bundle
    ├── Resources/            OpenCanopy 主题资源（由补全脚本取得）
    ├── OpenCore.efi
    └── config.plist
```

`Kernel → Add` 共 31 项：启用 27 项（22 个顶层 kext + 5 个内嵌插件），禁用 4 个 fallback。`AMFIAnchorInjector.kext` 为 codeless kext，没有可执行文件，因此 `active-files.sha256` 记录 26 个 kext 可执行文件。

### ACPI

| AML | 状态 | 用途 |
| --- | --- | --- |
| `SSDT-PLUG-DRTNIA.aml` | 启用 | Intel XCPM 插件（由补全脚本取得） |
| `SSDT-EC-USBX-LAPTOP.aml` | 启用 | EC 条件设备与 USB 供电属性 |
| `SSDT-RHUB-82NC.aml` | 启用 | PCH xHCI 原生 USB 端口枚举 |
| `SSDT-RTC-82NC.aml` | 启用 | Darwin 下选择 legacy RTC |
| `SSDT-PNLF-82NC.aml` | 启用 | 内屏背光设备 `PC00.GFX0`，UID 19 |
| `SSDT-TPD0-82NC.aml` | 启用 | ELAN I²C HID 触控板，轮询模式释放 I²C1 PCI 中断 |
| `SSDT-PEPD-82NC.aml` | 启用 | Darwin 下暴露原生低功耗 ACPI 设备 |
| `SSDT-DEEPIDLE.aml` | 启用 | S0ixStandby Deep Idle 支持 |
| `SSDT-BATFULL-82NC.aml` | 启用 | BAT1 满电状态包装；配合 `-s0ixacnortc` |
| `SSDT-LIDWAKE.aml` | 启用 | `\_SB.PC00.LPCB.H_EC.LID0` 的 `_PRW → EC GPE 0x6e`；仅在 Darwin 生效 |

`SSDT-LIDWAKE.aml` 的副作用是 EC 事件也可能唤醒机器，详见 [输入/电源/LPSS 唤醒记录](s0ix-input-wake-fixes.md)。

### OpenCore 驱动

| 驱动 | 状态 | 用途 |
| --- | --- | --- |
| `OpenRuntime.efi` | 启用 | OpenCore 运行时服务 |
| `OpenHfsPlus.efi` | 启用 | HFS+ 文件系统读取 |
| `OpenCanopy.efi` | 启用 | 图形启动选择器 |

### 启用的 kext

| Kext | 版本 | 用途与状态 |
| --- | --- | --- |
| Lilu | 1.7.2 | 内核补丁框架 |
| AMFIAnchor / AMFIAnchorInjector | 0.1.2 / 1.0.0 | WhateverXe Graphics 的签名锚点与 codeless provider |
| WhateverXe | 0.9.0 · 82NC XeGuC | Iris Xe、XeGuC Scheduler 3 支持、原生 eDP、WakePLL、InputWake、RenderWait、CSB12、POSH 修复及 Doze/Wake Phase 2 重试。二进制 SHA-256 `9b0fc895691dc964cf085811c5000cde99fb90c880c76009746e1cf591b90727` |
| XeGuC | 0.2.0 | GuC 70 驱动层、Scheduler 3、SLPC、Context/Engine Reset、睡眠恢复。二进制 SHA-256 `8ed854d2c1164eb2147223adf08ed7c4e41008f6be55b817c5d352761c840636` |
| XeGuCFirmware | 0.1.0 | Intel `tgl_guc_70.bin` 70.49.5。二进制 SHA-256 `81bdc2b493d7537d713d8cc5c5b64c61090f5f91b7ca64b6901f3e742b496ac5` |
| PC711Probe | 1.8.1 | SK hynix PC711 NVMe 匹配（补全脚本取得） |
| VirtualSMC / SMCBatteryManager | 1.3.8 | SMC 模拟与电池状态 |
| CpuTscSync | 1.1.2 | CPU TSC 同步 |
| VoodooPS2Controller / Keyboard / Mouse | 2.3.7 | PS/2 输入链（补全脚本取得） |
| AirportItlwm | 2.4.0 PR #44 `59cec91` + wakefix v2 | AX201 Wi-Fi，固件 API 77；二进制 SHA-256 `b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de`；见 [wakefix v2](wifi-wakefix-v2.md) |
| BrightnessKeys | 1.0.3 | 亮度键处理 |
| AppleALC | 1.9.8 | Realtek ALC287 音频 |
| TGLDmic | 0.5.0 | Tiger Lake 数字麦克风 |
| VoodooI2C 系列（Services / GPIO / VoodooI2C / Input） | 2.9.1 / 1.1 / 2.9.1 / 1.1.7 | Tiger Lake-LP I²C 与多点触控；使用 Dortania `927797d` 构建，未使用本地 WakeReset 实验版 |
| VoodooI2CHID | 1.0 | ELAN PNP0C50 触控板 |
| ECEnabler | 1.0.6 | EC 电池字段读取（补全脚本取得） |
| IntelBluetoothFirmware / IntelBTPatcher / BlueToolFixup | 2.4.0 / 2.4.0 / 2.7.2 | AX201 蓝牙组件 |
| S0ixStandby | 0.10.6 + 本机 Wi-Fi D0 patch | Deep Idle、LPSS D3、TPM/PCA D3、电源键/Wi-Fi D0 唤醒。二进制 SHA-256 `d1fdc42a699e88c3c56a8f4190d61b77dd88bd8fcec3eb8e71c9cb16bd0ed753` |

### 禁用的 fallback kext

以下条目保留在 config 中但 `Enabled=false`：

| Kext | 版本 | 用途 |
| --- | --- | --- |
| WhateverGreen | 1.7.1 | Recovery VESA 模式 fallback |
| NVMeFix | 1.1.3 | NVMe 电源/兼容性 fallback |
| USBToolBox | 1.2.0 | USB 枚举 fallback |
| UTBDefault | 1.0 | 安装阶段 USB controller matching |

### 本地补丁

| 补丁 | 作用 |
| --- | --- |
| [`patches/whateverxe-0.9.0-lenovo-82nc.patch`](../patches/whateverxe-0.9.0-lenovo-82nc.patch) | 以 `6a92835` 为基线的 82NC + G15/XeGuC 支持构建：eDP rate、RenderWait、WakePLL、InputWake、CSB12、POSH repair、XeGuC 调度支持及 Doze/Wake Phase 2 重试 |
| [`patches/airportitlwm-wakefix-v2.patch`](../patches/airportitlwm-wakefix-v2.patch) | AirportItlwm PR #44 的 82NC wake hold / reset 顺序 / 早期 `enableAdapter()` 修复 |
| [`patches/s0ixstandby-wifi-d0.patch`](../patches/s0ixstandby-wifi-d0.patch) | S0ixStandby 0.10.6 的 Wi-Fi 配置头保存与 wake D0 恢复 |
| [`patches/tgldmic-halsiri.patch`](../patches/tgldmic-halsiri.patch) | TGLDmic HAL / Siri 输入修复 |
| [`SSDT-BATFULL-82NC.dsl`](../acpi/SSDT-BATFULL-82NC.dsl) | BAT1 满电包装，配对 `_BST → XBST` ACPI patch |
| [`SSDT-LIDWAKE.dsl`](../acpi/SSDT-LIDWAKE.dsl) | LID0 `_PRW → EC GPE 0x6e` |

XeGuC 0.2.0 直接使用上游 release ZIP，由 [UPSTREAM.tsv](../UPSTREAM.tsv) 固定 SHA-256；AirportItlwm wakefix v2 与 S0ixStandby 0.10.6 的二进制随 EFI 种子分发，补丁用于从源码重建。

### config 关键配置

```text
SMBIOS: MacBookPro16,2
LauncherOption: Disabled
SecureBootModel: Disabled
csr-active-config: 03080000
PickerMode: External
PickerTimeout: 10s
```

当前完整 boot-args：

```text
ps2kbdonly=1 -allow3d -igfxdvmt -tgldmic -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -s0ixtpmidle -s0ixacnortc -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa -nopsr -wex-tgl-edp-legacy -s0ixlpssd3 -wex-tgl-no-posh -s0ixpwrbtnwake -s0ixd3 -wex-g15-kbdwake-off -xeguc-modo3 -xeguc-nogucrc -xeguc-prio
```

当前 `Kernel → Add` 顺序：

```text
Lilu → AMFIAnchor → AMFIAnchorInjector → WhateverXe → XeGuC → XeGuCFirmware → PC711Probe → ...
```

模板还设置：

- `bluetoothExternalDongleFailed = 00`
- `bluetoothInternalControllerInfo = 16 zero bytes`
- `prev-lang:kbd = en-US:0`
- `run-efi-updater = No`
- `MLB`、`SystemSerialNumber`、`SystemUUID` 为空，`ROM` 为 6 个零字节占位

### 完整性与校验

- 组装前：`shasum -a 256 -c SHA256SUMS.txt`
- 组装后：在 `EFI/OC` 下执行 `shasum -a 256 -c ../../active-files.sha256`
- `active-files.sha256` 共 40 项：10 个 AML、26 个 kext 可执行文件、`OpenCore.efi` 与 3 个驱动；不包含个人 `config.plist`、Resources 和 `BOOTx64.efi`
- `plutil -lint EFI/OC/config.plist`
- OpenCore 1.0.8 `ocvalidate EFI/OC/config.plist`
- XeGuC 0.2.0 额外由 `scripts/check-xeguc.py` 检查已加载版本、调度器、CAT/reset 计数与启动日志

### 清理记录

2026-12-01 曾把 18 个未引用 kext 目录和 2 个未使用 AML 移入原机 `Backups/`；公开种子不包含这些私有备份。2026-12-16 之后原机 EFI 还保留多个历史 WhateverXe 构建用于回滚，但模板只启用当前 0.9.0 XeGuC 构建。

---

## English

### Tested machine and public seed

On December 18, 2026 the reference Lenovo 82NC loaded `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext`, `XeGuC.kext 0.2.0` and `XeGuCFirmware.kext 0.1.0` with GuC 70.49.5 and Scheduler 3. In the first observation window after reboot there were no GPU hangs, GPURestarts, Metal 00000813 aborts or WindowServer watchdog timeouts; see [XeGuC Scheduler 3 notes](xeguc-scheduler3-gpu-fix.md).

The same EFI keeps the earlier 82NC eDP compatibility, Panel WakePLL, InputWake, RenderWait, CSB12, POSH repair, BATFULL RTC DarkWake block, SSDT-LIDWAKE, S0ixStandby 0.10.6 LPSS D3, power-button argument and AirportItlwm wakefix v2. See [eDP](whateverxe-0.9.0-edp.md), [Deep Idle](s0ix-sleep-wake-fix.md), [input/power/LPSS wake](s0ix-input-wake-fixes.md) and [Wi-Fi wakefix v2](wifi-wakefix-v2.md).

The public [EFI seed](../EFI/) contains only part of the tree. `scripts/complete-efi.py` obtains XeGuC 0.2.0, PC711Probe, Intel Bluetooth, BlueToolFixup, ECEnabler, VoodooPS2, VoodooI2C, Dortania `SSDT-PLUG-DRTNIA.aml` and OpenCanopy Resources through [UPSTREAM.tsv](../UPSTREAM.tsv). Generate your own SMBIOS and test from a spare USB drive.

### Reference EFI layout

```text
EFI/
├── BOOT/
│   └── BOOTx64.efi
└── OC/
    ├── ACPI/                 10 enabled SSDTs
    ├── Backups/              private local backups, not shipped
    ├── Drivers/              3 OpenCore drivers
    ├── Kexts/                26 referenced top-level kext bundles
    ├── Resources/            OpenCanopy resources (fetched by script)
    ├── OpenCore.efi
    └── config.plist
```

`Kernel → Add` has 31 entries: 27 enabled (22 top-level kexts + 5 child plugins) and 4 disabled fallbacks. `AMFIAnchorInjector.kext` is codeless and has no executable, so `active-files.sha256` covers 26 kext executables.

### ACPI

| AML | State | Purpose |
| --- | --- | --- |
| `SSDT-PLUG-DRTNIA.aml` | Enabled | Intel XCPM plugin (fetched by script) |
| `SSDT-EC-USBX-LAPTOP.aml` | Enabled | EC conditional device and USB power properties |
| `SSDT-RHUB-82NC.aml` | Enabled | Native PCH xHCI port enumeration |
| `SSDT-RTC-82NC.aml` | Enabled | Legacy RTC under Darwin |
| `SSDT-PNLF-82NC.aml` | Enabled | Internal backlight `PC00.GFX0`, UID 19 |
| `SSDT-TPD0-82NC.aml` | Enabled | ELAN I²C HID touchpad, polling mode on I²C1 |
| `SSDT-PEPD-82NC.aml` | Enabled | Native low-power ACPI devices under Darwin |
| `SSDT-DEEPIDLE.aml` | Enabled | S0ixStandby Deep Idle support |
| `SSDT-BATFULL-82NC.aml` | Enabled | BAT1 full-charge wrapper with `-s0ixacnortc` |
| `SSDT-LIDWAKE.aml` | Enabled | `\_SB.PC00.LPCB.H_EC.LID0` `_PRW → EC GPE 0x6e`, Darwin only |

`SSDT-LIDWAKE.aml` allows other EC events to wake the system; see [input/power/LPSS wake notes](s0ix-input-wake-fixes.md).

### OpenCore drivers

| Driver | State | Purpose |
| --- | --- | --- |
| `OpenRuntime.efi` | Enabled | OpenCore runtime services |
| `OpenHfsPlus.efi` | Enabled | HFS+ filesystem access |
| `OpenCanopy.efi` | Enabled | Graphical boot picker |

### Enabled kexts

| Kext | Version | Purpose / state |
| --- | --- | --- |
| Lilu | 1.7.2 | Kernel patching framework |
| AMFIAnchor / AMFIAnchorInjector | 0.1.2 / 1.0.0 | WhateverXe Graphics signing anchor and codeless provider |
| WhateverXe | 0.9.0 · 82NC XeGuC | Iris Xe, XeGuC Scheduler 3 support, native eDP, WakePLL, InputWake, RenderWait, CSB12, POSH repair and Doze/Wake Phase 2 retry. SHA-256 `9b0fc895691dc964cf085811c5000cde99fb90c880c76009746e1cf591b90727` |
| XeGuC | 0.2.0 | GuC 70 layer, Scheduler 3, SLPC, context/engine recovery, sleep recovery. SHA-256 `8ed854d2c1164eb2147223adf08ed7c4e41008f6be55b817c5d352761c840636` |
| XeGuCFirmware | 0.1.0 | Intel `tgl_guc_70.bin` 70.49.5. SHA-256 `81bdc2b493d7537d713d8cc5c5b64c61090f5f91b7ca64b6901f3e742b496ac5` |
| PC711Probe | 1.8.1 | SK hynix PC711 matching (fetched by script) |
| VirtualSMC / SMCBatteryManager | 1.3.8 | SMC emulation and battery status |
| CpuTscSync | 1.1.2 | CPU TSC synchronization |
| VoodooPS2Controller / Keyboard / Mouse | 2.3.7 | PS/2 input chain (fetched by script) |
| AirportItlwm | 2.4.0 PR #44 `59cec91` + wakefix v2 | AX201 Wi-Fi, firmware API 77; SHA-256 `b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de`; see [wakefix v2](wifi-wakefix-v2.md) |
| BrightnessKeys | 1.0.3 | Brightness keys |
| AppleALC | 1.9.8 | Realtek ALC287 audio |
| TGLDmic | 0.5.0 | Tiger Lake digital microphone |
| VoodooI2C family (Services / GPIO / VoodooI2C / Input) | 2.9.1 / 1.1 / 2.9.1 / 1.1.7 | Tiger Lake-LP I²C and multitouch; Dortania `927797d` build, not the local WakeReset experiment |
| VoodooI2CHID | 1.0 | ELAN PNP0C50 touchpad |
| ECEnabler | 1.0.6 | EC battery fields (fetched by script) |
| IntelBluetoothFirmware / IntelBTPatcher / BlueToolFixup | 2.4.0 / 2.4.0 / 2.7.2 | AX201 Bluetooth components |
| S0ixStandby | 0.10.6 + local Wi-Fi D0 patch | Deep Idle, LPSS/TPM/PCI D3, power-button and Wi-Fi wake. SHA-256 `d1fdc42a699e88c3c56a8f4190d61b77dd88bd8fcec3eb8e71c9cb16bd0ed753` |

### Disabled fallback kexts

| Kext | Version | Purpose |
| --- | --- | --- |
| WhateverGreen | 1.7.1 | Recovery VESA fallback |
| NVMeFix | 1.1.3 | NVMe power/compatibility fallback |
| USBToolBox | 1.2.0 | USB enumeration fallback |
| UTBDefault | 1.0 | Installation USB controller matching |

### Local patches

| Patch | Purpose |
| --- | --- |
| [`patches/whateverxe-0.9.0-lenovo-82nc.patch`](../patches/whateverxe-0.9.0-lenovo-82nc.patch) | 82NC + G15/XeGuC support on top of `6a92835`: eDP rate, RenderWait, WakePLL, InputWake, CSB12, POSH repair, XeGuC support and Doze/Wake Phase 2 retry |
| [`patches/airportitlwm-wakefix-v2.patch`](../patches/airportitlwm-wakefix-v2.patch) | AirportItlwm PR #44 wake hold, native reset order and early `enableAdapter()` |
| [`patches/s0ixstandby-wifi-d0.patch`](../patches/s0ixstandby-wifi-d0.patch) | S0ixStandby 0.10.6 Wi-Fi config snapshot and wake D0 restore |
| [`patches/tgldmic-halsiri.patch`](../patches/tgldmic-halsiri.patch) | TGLDmic HAL / Siri input fix |
| [`SSDT-BATFULL-82NC.dsl`](../acpi/SSDT-BATFULL-82NC.dsl) | BAT1 full-charge wrapper with `_BST → XBST` ACPI patch |
| [`SSDT-LIDWAKE.dsl`](../acpi/SSDT-LIDWAKE.dsl) | LID0 `_PRW → EC GPE 0x6e` |

XeGuC 0.2.0 is fetched from its upstream release ZIP pinned in [UPSTREAM.tsv](../UPSTREAM.tsv). AirportItlwm wakefix v2 and S0ixStandby 0.10.6 binaries ship in the EFI seed; patches are provided for source rebuilds.

### Key config values

```text
SMBIOS: MacBookPro16,2
LauncherOption: Disabled
SecureBootModel: Disabled
csr-active-config: 03080000
PickerMode: External
PickerTimeout: 10s
```

Current complete boot-args:

```text
ps2kbdonly=1 -allow3d -igfxdvmt -tgldmic -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -s0ixtpmidle -s0ixacnortc -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa -nopsr -wex-tgl-edp-legacy -s0ixlpssd3 -wex-tgl-no-posh -s0ixpwrbtnwake -s0ixd3 -wex-g15-kbdwake-off -xeguc-modo3 -xeguc-nogucrc -xeguc-prio
```

Current `Kernel → Add` order:

```text
Lilu → AMFIAnchor → AMFIAnchorInjector → WhateverXe → XeGuC → XeGuCFirmware → PC711Probe → ...
```

The template also sets:

- `bluetoothExternalDongleFailed = 00`
- `bluetoothInternalControllerInfo = 16 zero bytes`
- `prev-lang:kbd = en-US:0`
- `run-efi-updater = No`
- empty `MLB`, `SystemSerialNumber`, `SystemUUID` and six zero `ROM` bytes

### Integrity

- Before assembly: `shasum -a 256 -c SHA256SUMS.txt`
- After assembly: run `shasum -a 256 -c ../../active-files.sha256` in `EFI/OC`
- `active-files.sha256` covers 40 entries: 10 AML files, 26 kext executables, `OpenCore.efi` and 3 drivers; personal `config.plist`, Resources and `BOOTx64.efi` are excluded
- `plutil -lint EFI/OC/config.plist`
- OpenCore 1.0.8 `ocvalidate EFI/OC/config.plist`
- XeGuC 0.2.0 is additionally checked at runtime by `scripts/check-xeguc.py`

### Cleanup record

On December 1, 2026, 18 unreferenced kext directories and two unused AML files were moved into the reference machine's private `Backups/`; they are not part of the public seed. Several historical WhateverXe builds were kept locally for rollback after December 16, while the template enables only the current 0.9.0 XeGuC build.
