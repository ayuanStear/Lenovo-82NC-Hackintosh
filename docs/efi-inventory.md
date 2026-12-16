# Lenovo 82NC EFI 清单与当前配置

[简体中文](#简体中文) · [English](#english)

- 记录日期：2026-12-16
- 目标系统：macOS Sequoia 15.8.3（24H241）
- OpenCore：1.0.8（当前核心为 DEBUG 构建）
- SMBIOS：`MacBookPro16,2`

## 简体中文

### 实机与公开模板

2026 年 12 月 16 日，联想 82NC 在原机 EFI 上加载了 `WhateverXe-0.9.0-82NC-LegacyEDP-1216.kext`。AUO 内屏一次训练成功，以 2880 × 1800、90 Hz 启动。同日修复 AC 满电附近周期性 DarkWake 后，两轮 Deep Idle 睡眠唤醒（207 秒、412 秒）均无自动 DarkWake、无新增 GPU Restart；详见 [0.9.0 内屏兼容说明](whateverxe-0.9.0-edp.md) 与 [Deep Idle 睡醒修复](s0ix-sleep-wake-fix.md)。独立熄屏恢复、过夜和长期稳定性仍需复测。

下面列出实机配置引用的文件。公开 [EFI 种子](../EFI/) 只含部分文件，另有 1 个 SSDT、9 个顶层 kext 和 OpenCanopy 资源需要用 [补全脚本](../scripts/complete-efi.py) 获取。使用前填写自己的 SMBIOS 信息，在备用 U 盘测试。原机的私有备份和历史驱动未随种子分发。

### 实机目录概览

```text
EFI/
├── BOOT/
│   └── BOOTx64.efi
└── OC/
    ├── ACPI/                 9 个启用的 SSDT
    ├── Backups/              旧驱动、旧 config、未使用实验文件
    ├── Drivers/              3 个 OpenCore 驱动
    ├── Kexts/                24 个被 config 引用的 kext bundle
    ├── Resources/            OpenCanopy 主题资源
    ├── OpenCore.efi
    └── config.plist
```

当前 `Kexts` 还保留 4 个未被配置引用的 WhateverXe 目录，用于版本对照和本机回滚。只启用上面列出的 0.9.0 兼容版。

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
| `SSDT-BATFULL-82NC.aml` | 启用 | BAT1 满电状态包装；配合 `-s0ixacnortc` 阻断 AC 周期性 DarkWake |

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

`Kernel → Add` 共 29 项。启用的 25 项包括 20 个顶层 kext 和 5 个内嵌插件，其余 4 项为禁用的备用驱动。

| Kext | 版本 | 用途与状态 |
| --- | --- | --- |
| Lilu | 1.7.2 | 内核补丁框架 |
| AMFIAnchor | 0.1.2 | 图形栈签名锚点 |
| AMFIAnchorInjector | 1.0.0 | WhateverXe 图形签名 CA |
| WhateverXe | 0.9.0 · 82NC Legacy eDP | Iris Xe、原生 eDP 速率设置、内屏 PLL、CSB12 和输入唤醒。二进制 SHA-256 `f0789ffa9edb8a2075479367bc79be8a9ee907a33ae96cace51078a131bb4506` |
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
| [`whateverxe-0.9.0-lenovo-82nc.patch`](../patches/whateverxe-0.9.0-lenovo-82nc.patch) | eDP 速率兼容开关、RenderWait、Panel WakePLL、CSB12 增强、InputWake 和 Tiger Lake `Wa_1409804808` |
| `patches/s0ixstandby-wifi-d0.patch` | Deep Idle 后把 CNVi PCI function 恢复至 D0 |
| `patches/tgldmic-halsiri.patch` | TGLDmic HAL / Siri 输入修复 |
| [`SSDT-BATFULL-82NC.dsl`](../acpi/SSDT-BATFULL-82NC.dsl) | 配合 ACPI `_BST → XBST` Patch，修正 82NC 电池满电状态 |

AirportItlwm PR #44 来自 GitHub Actions。`UPSTREAM.tsv` 与 `active-files.sha256` 记录其来源和哈希。

### config 关键配置

```text
SMBIOS: MacBookPro16,2
LauncherOption: Disabled
SecureBootModel: Disabled
csr-active-config: 03080000
PickerMode: External
PickerTimeout: 10s
```

以下是 12 月 16 日的启动参数。自定义驱动通过 `-wex-tgl-edp-legacy` 恢复原生速率设置，保留 `-nopsr`。本次未启用深睡快照参数 `-wex-tgl-s0-csb-resync`。

```text
ps2kbdonly=1 -allow3d -disablegfxfirmware -igfxdvmt -tgldmic
-nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -s0ixacnortc
-wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa
-nopsr -wex-tgl-edp-legacy
```

配置还会设置以下 NVRAM 值。

- `bluetoothExternalDongleFailed = 00`
- `bluetoothInternalControllerInfo = 16 bytes zero`
- `prev-lang:kbd = en-US:0`
- `run-efi-updater = No`

公开模板将 `MLB`、`SystemSerialNumber`、`SystemUUID` 留空，`ROM` 以 6 个零字节占位。

### 哈希与完整性

- 补全前，在仓库根目录用 `shasum -a 256 -c SHA256SUMS.txt` 校验清单内的分发文件。
- 补全后，在 `EFI/OC` 中用 `shasum -a 256 -c ../../active-files.sha256` 核对 37 项，包括 9 个 AML、24 个 kext 可执行文件、OpenCore 核心与 3 个驱动。这些哈希与 12 月 16 日的实机文件一致。个人配置、Resources 和 `BOOTx64.efi` 不在这 37 项中。
- `AirportItlwm` 外层 Actions ZIP：`62f0c2889466d6c9176e559adb7eaafff1437144b769e23cc98aa78eb7adb30a`
- `AirportItlwm` Mach-O：`bc35eda5579e83b087285a2e5a1c2b77839f9ce92e3c98f940d4aff259d3d80c`

### 清理记录

2026 年 12 月 1 日，原机将当时 42 个 kext 目录中的 18 个未引用项和 2 个 AML 移入 `Backups/Unused-20261201`。其中包括以下文件。

- 2 套 VoodooI2C WakeReset 实验构建
- 1 套 VoodooI2CHID WakeDiag 构建
- 15 套 WhateverXe 历史/实验构建
- 2 个未引用 ACPI 文件

旧 AirportItlwm `7204c69` 驱动保留在：

`EFI/OC/Backups/AirportItlwm.kext.7204c69-old`

---

## English

### Tested machine and public seed

On 2026-12-16 the reference Lenovo 82NC booted with `WhateverXe-0.9.0-82NC-LegacyEDP-1216.kext`. The internal AUO panel trained on the first attempt and came online at 2880 × 1800 and 90 Hz. After the same-day fix for periodic AC-DarkWakes near full charge, two Deep Idle sleep/wake cycles (207 s and 412 s) produced zero automatic DarkWakes and no new GPU Restarts. See the [0.9.0 eDP compatibility notes](whateverxe-0.9.0-edp.md) and [Deep Idle sleep/wake fix](s0ix-sleep-wake-fix.md#english). Display-only wake, overnight and long-term stability still need testing.

The layout below describes the reference machine. Run the [completion script](../scripts/complete-efi.py) to add one SSDT, nine top-level kexts and OpenCanopy resources to the [public EFI seed](../EFI/). Supply your own SMBIOS values and test the result on a spare USB drive. The seed excludes private backups and older driver copies.

### Reference EFI layout

```text
EFI/
├── BOOT/
│   └── BOOTx64.efi
└── OC/
    ├── ACPI/                 9 enabled SSDTs
    ├── Backups/              old drivers, configs and unused experiments
    ├── Drivers/              3 OpenCore drivers
    ├── Kexts/                24 config-referenced kext bundles
    ├── Resources/            OpenCanopy resources
    ├── OpenCore.efi
    └── config.plist
```

The local `Kexts` directory also contains four unreferenced WhateverXe directories for comparison and recovery. Only the 0.9.0 compatibility build is enabled.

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
| `SSDT-BATFULL-82NC.aml` | Enabled | BAT1 battery-full wrapper; with `-s0ixacnortc`, blocks periodic AC DarkWakes |

Backed-up ACPI files: `SSDT-PNLF.aml`, `SSDT-TPD0-82NC-GPIO.aml`.

### OpenCore drivers

| Driver | State | Purpose |
| --- | --- | --- |
| `OpenRuntime.efi` | Enabled | OpenCore runtime services |
| `OpenHfsPlus.efi` | Enabled | HFS+ filesystem access |
| `OpenCanopy.efi` | Enabled | Graphical boot picker |

### Enabled kexts

The 29 `Kernel → Add` entries cover 20 enabled top-level kexts, 5 enabled child plugins and 4 disabled fallback kexts.

| Kext | Version | Purpose / state |
| --- | --- | --- |
| Lilu | 1.7.2 | Kernel patching framework |
| AMFIAnchor | 0.1.2 | Graphics signing anchor |
| AMFIAnchorInjector | 1.0.0 | WhateverXe graphics signing CA |
| WhateverXe | 0.9.0 · 82NC Legacy eDP | Iris Xe, native eDP rate programming, panel PLL, CSB12 and input wake. Binary SHA-256 `f0789ffa9edb8a2075479367bc79be8a9ee907a33ae96cace51078a131bb4506` |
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
| [`whateverxe-0.9.0-lenovo-82nc.patch`](../patches/whateverxe-0.9.0-lenovo-82nc.patch) | Native eDP rate option, RenderWait, panel WakePLL, CSB12 extensions, InputWake and `Wa_1409804808` |
| `patches/s0ixstandby-wifi-d0.patch` | Return CNVi to D0 after Deep Idle |
| `patches/tgldmic-halsiri.patch` | TGLDmic HAL / Siri input fix |
| [`SSDT-BATFULL-82NC.dsl`](../acpi/SSDT-BATFULL-82NC.dsl) | BAT1 battery-full wrapper paired with the `_BST → XBST` ACPI patch |

AirportItlwm PR #44 comes from GitHub Actions. `UPSTREAM.tsv` and `active-files.sha256` pin the source and hash.

### Key config values

```text
SMBIOS: MacBookPro16,2
LauncherOption: Disabled
SecureBootModel: Disabled
csr-active-config: 03080000
PickerMode: External
PickerTimeout: 10s
```

The December 16 configuration enables native rate programming through `-wex-tgl-edp-legacy` in the custom build. It keeps `-nopsr` and leaves the optional sleep snapshot path `-wex-tgl-s0-csb-resync` off.

```text
ps2kbdonly=1 -allow3d -disablegfxfirmware -igfxdvmt -tgldmic
-nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -s0ixacnortc
-wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa
-nopsr -wex-tgl-edp-legacy
```

The template also sets these NVRAM values.

- `bluetoothExternalDongleFailed = 00`
- `bluetoothInternalControllerInfo = 16 zero bytes`
- `prev-lang:kbd = en-US:0`
- `run-efi-updater = No`

The public template leaves `MLB`, `SystemSerialNumber` and `SystemUUID` empty and uses six zero bytes as the `ROM` placeholder.

### Integrity

- Before assembly, run `shasum -a 256 -c SHA256SUMS.txt` in the repository root to check the listed distribution files.
- After assembly, run `shasum -a 256 -c ../../active-files.sha256` in `EFI/OC`. The manifest covers 9 AML files, 24 kext executables, `OpenCore.efi` and 3 drivers. All 37 matched the reference machine on 2026-12-16. This check excludes your personal config, Resources and `BOOTx64.efi`.
- AirportItlwm outer Actions ZIP: `62f0c2889466d6c9176e559adb7eaafff1437144b769e23cc98aa78eb7adb30a`
- AirportItlwm Mach-O: `bc35eda5579e83b087285a2e5a1c2b77839f9ce92e3c98f940d4aff259d3d80c`

### Cleanup record

On 2026-12-01 the reference machine had 42 kext directories. The following 18 unreferenced kext directories and two AML files were moved to `Backups/Unused-20261201`.

- 2 VoodooI2C WakeReset experimental builds
- 1 VoodooI2CHID WakeDiag build
- 15 historical/experimental WhateverXe builds
- 2 unused ACPI files

The old AirportItlwm `7204c69` driver remains at:

`EFI/OC/Backups/AirportItlwm.kext.7204c69-old`
