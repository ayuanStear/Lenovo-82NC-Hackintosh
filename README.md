# Lenovo 82NC Hackintosh EFI · Core i5-11320H · 16 GB · 512 GB SK hynix PC711

[![OpenCore](https://img.shields.io/badge/OpenCore-1.0.8-1ac3d4)](https://github.com/acidanthera/OpenCorePkg)
[![macOS](https://img.shields.io/badge/macOS-Sequoia%2015-fcd297)](https://www.apple.com/macos/macos-sequoia/)
[![Last Commit](https://img.shields.io/github/last-commit/ayuanStear/Lenovo-82NC-Hackintosh.svg?color=orange&label=最近提交)](https://github.com/ayuanStear/Lenovo-82NC-Hackintosh/commits/main/)
[![Status](https://img.shields.io/badge/status-experimental-orange)](docs/efi-inventory.md)

中文 · [English](README.en.md)

2026-12-18 实机状态记录。目标系统为 macOS Sequoia 15.8.3（24H241，Intel x86_64），OpenCore 1.0.8，SMBIOS `MacBookPro16,2`。本仓库记录 Lenovo 82NC 的 EFI、ACPI、驱动、补丁、版本、配置、验证证据和已知问题，并提供脱敏 EFI 种子与联网补全脚本。

> 本配置针对下列 Lenovo 82NC 硬件、BIOS 和系统侧驱动。首次使用前请阅读 [EFI 清单](docs/efi-inventory.md)，生成自己的 SMBIOS，并保留可启动 U 盘。

> [!IMPORTANT]
> **仓库提供脱敏 EFI 种子。** 请先运行 `python3 scripts/complete-efi.py` 补齐上游文件，再按下文校验。补全后的公开组合尚未整体验证启动。下文的实测结果分别对应当时的 U 盘或内部 EFI。
>
> **2026-12-18 · XeGuC Scheduler 3 修复页面极卡、闪屏与 GPU Hang**
>
> 旧配置使用 `-disablegfxfirmware` 强制 Apple Host Scheduler，Tiger Lake 核显会在 batch / `PIPE_CONTROL` 中发生 RCS GPU Hang，随后 Metal 中止、WindowServer 等待 GPU 恢复约 8–9 秒，表现为页面极卡、闪屏和整个界面冻结。当前模板改为 `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext` + `XeGuC 0.2.0` + `XeGuCFirmware 0.1.0`（Intel `tgl_guc_70.bin` 70.49.5，Scheduler 3），并移除 `-disablegfxfirmware`、`-wex-tgl-gpurec`、`-wex-tgl-stampfix`。首个实机观察窗口记录约 56 万次调度提交、`stalls=0`、GPU hang / GPURestart / Metal `00000813` / WindowServer watchdog 均为 0，Deep Idle 唤醒 `0.965s`。详见 [XeGuC Scheduler 3 修复记录](docs/xeguc-scheduler3-gpu-fix.md)。
>
> **2026-12-18 · LPSS、合盖、电源键与 Wi-Fi 唤醒修复**
>
> `S0ixStandby 0.10.6` 加入 `-s0ixlpssd3`、`-s0ixtpmidle`、`-s0ixpwrbtnwake`、`-s0ixd3` 和本地 Wi-Fi D0 唤醒补丁；`SSDT-LIDWAKE.aml` 为 `LID0` 添加 Darwin 专用的 EC GPE `0x6e` `_PRW`。Deep Idle 唤醒后三个 LPSS I²C 控制器从 D3 恢复，Wi-Fi 记录 sleep D3 → wake D0 restore OK。`AirportItlwm` 升级为 PR #44 + 82NC wakefix v2，修复 IO80211/WCL 唤醒时 scan/join 早于 driver ready 的竞态。真正的 S0ix 驻留仍未达标：`PC10=0%`、`SLP_S0 residency=0`，`CNVI` 仍是 halt blocker。详见 [输入/电源/LPSS 唤醒修复](docs/s0ix-input-wake-fixes.md) 与 [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md)。
>
> **2026-12-18 · eDP Doze → Wake Phase 2 训练失败重试**
>
> 显示器 Doze 后首次亮屏偶现 `Phase 2 of link training failed` 与 `FB0: Hardware mode set failed`，但随后第二次训练可恢复；此时 AGDC 已将显示离线、CoreDisplay 丢失 capabilities，表现为黑屏且按键多次无反应。修正版 WhateverXe 在检测到失败后，于同一次 `setFramebufferPowerState` 内重放 `Doze → Wake`（`native(1)` 后 `native(2)`），并只在命中时记录 `WEXTGLPanelWakeRetry`。实机 274 秒 AC 睡眠唤醒 `0.936s`，无 Phase 2 失败、硬件模式设置失败或 capabilities 丢失。详见 [eDP Phase 2 唤醒重试](docs/tgl-panel-wake-phase2-retry.md)。
>
> **2026-12-16 · 历史修复**
>
> AC 接近满电时 EC 停在满电阈值之前，macOS 每 4–5 分钟自动 DarkWake，反复恢复 TGL 核显后才进一步暴露 RCS Hang；现在由 `-s0ixacnortc`、[SSDT-BATFULL-82NC.aml](EFI/OC/ACPI/SSDT-BATFULL-82NC.aml) 和 BAT1 `_BST → XBST` 阻断该 DarkWake 链。82NC 的 AUO 内屏仍使用 [`-wex-tgl-edp-legacy`](docs/whateverxe-0.9.0-edp.md) 与 WhateverXe Graphics 0.4.6 恢复 2880 × 1800 @ 90 Hz。历史记录见 [Deep Idle 睡醒修复](docs/s0ix-sleep-wake-fix.md) 与 [eDP 兼容修复](docs/whateverxe-0.9.0-edp.md)。

## 当前状态

12 月 18 日复测了 XeGuC Scheduler 3、显示恢复、Deep Idle/LPSS/Wi-Fi 唤醒和文件完整性。其余功能沿用下方各日期的实测记录。

### 可正常工作

- [x] Intel Core i5-11320H / 16 GB 内存识别
- [x] Iris Xe `8086:9A49` 使用 Metal 2，内屏 2880 × 1800，UI 1440 × 900 @ 90 Hz
- [x] XeGuC 0.2.0 / GuC 70.49.5 / Scheduler 3：`XeGuC = Swapped70`、`G15Sched4 = Requested3`、`G15Guc70 = External`
- [x] 2026-12-18 首个观察窗口无 GPU hang、GPURestart、Metal `00000813` 或 WindowServer watchdog；调度提交约 56 万次，`stalls=0`
- [x] 2026-12-18 Deep Idle 唤醒 `0.965s`，LPSS 三个 I²C 控制器完成 D3 → D0，Wi-Fi 完成 sleep D3 → wake D0 restore OK
- [x] PS/2 键盘与 ELAN I²C HID 触控板链路；电池、AC 供电与 SK hynix PC711 NVMe 识别
- [x] 内置摄像头、内建音频与 TGLDmic 输入/输出设备枚举
- [x] Intel AX201 Wi-Fi 连接；PR #44 + wakefix v2 记录完整 `resetBegin → ready → resumeScan → scanStart` 唤醒轨迹
- [x] Intel AX201 Bluetooth controller 检测
- [x] 2026-12-16 历史两轮 AC Deep Idle（207 秒、412 秒）无自动 DarkWake、无新增 GPU Restart
- [x] WhateverXe 的 RenderWait、Panel WakePLL、CSB12、InputWake、POSH 关闭/修复与 `Wa_1409804808` 标志均已就绪
- [x] eDP Doze → Wake 首次 Phase 2 训练失败重试：2026-12-18 实机 274 秒 AC 睡眠唤醒 `0.936s`，无 Phase 2 / Hardware mode set failed / CoreDisplay capabilities 丢失
- [ ] 合盖开盖、电源键、触控板作为唯一唤醒源、多轮过夜与仅电池唤醒仍需继续实测
- [ ] 扬声器、耳机、麦克风录音和蓝牙音频仍需真实设备测试
- [ ] FaceTime、iMessage、App Store、Apple Music/TV 等 iServices 未验证

### 已修复或阶段性修复

| 问题 | 当前结果 | 证据 |
| --- | --- | --- |
| 页面极卡、闪屏、整个 UI 冻结 / GPU Hang | 切换为 XeGuC 0.2.0 + GuC 70.49.5 + Scheduler 3，移除 host scheduler 参数 `-disablegfxfirmware` 及实验性 `-wex-tgl-gpurec` / `-wex-tgl-stampfix`；详见 [XeGuC 修复](docs/xeguc-scheduler3-gpu-fix.md) | 约 56 万次提交、8670 次 watchdog 扫描、`CAT/context/engine/stamp = 0`，无 GPU hang / GPURestart / Metal `00000813` / WindowServer watchdog |
| AC 满电附近每 4–5 分钟 DarkWake | `-s0ixacnortc` 阻断 AC RTC maintenance wake；[SSDT-BATFULL-82NC.aml](EFI/OC/ACPI/SSDT-BATFULL-82NC.aml) 修正 3479/3479 满电状态 | 历史两轮 AC Deep Idle（207/412 秒）零自动 DarkWake，唤醒 0.815/0.833 秒 |
| Deep Idle 唤醒偶发 11–14 秒与 I²C-HID 超时 | S0ixStandby 0.10.6 `-s0ixlpssd3` 在 halt 前将 LPSS I²C 放入 D3hot 并优先恢复 | 2026-12-18 唤醒 `0.965s`；00:15.0 / 00:15.1 / 00:15.3 均记录 D3 → D0 |
| 合盖后开盖无法唤醒 | 新增 [SSDT-LIDWAKE.aml](EFI/OC/ACPI/SSDT-LIDWAKE.aml)，为 `\_SB.PC00.LPCB.H_EC.LID0` 添加仅 Darwin 生效的 `_PRW → EC GPE 0x6e` | AML 已启用并通过结构检查；多轮合盖/开盖仍待实测 |
| 电源键唤醒路径未验证 | 加入 `-s0ixpwrbtnwake`；S0ixStandby 识别 `\_SB.PWRB`、`_PRW GPE 0x43` 和 FADT low-power S0 idle | 已配置；真实合盖/睡眠下的电源键唤醒仍需实测 |
| 睡眠时 CNVi 留在 D3、唤醒时未及时回 D0 | S0ixStandby 0.10.6 本地补丁记录 PCI 配置头，在 wake action 主动写 D0 并恢复 BAR/command | 10:38:48 记录 sleep D3 → wake D0 restore OK |
| AX201 唤醒时 scan/join 早于 driver ready | AirportItlwm PR #44 + [wakefix v2](patches/airportitlwm-wakefix-v2.patch) 恢复原生 reset/ready 顺序、提前 `enableAdapter()` 并加入显式 wake hold | `WEXWCLWakeFix = early-reset-v2`，唤醒轨迹完整，`WEXWCLWakeHold = No` |
| 手机热点不自动加入 / iCloud 恢复旧网络 | macOS 曾将热点保存为 `PersonalHotspot=True` + `AutoJoinDisabled=True`；已重新启用并用 `networksetup` 持久清理 | `disabled=0`；保存网络由 32 个降至 14 个 |
| 0.9.0 启动后内屏黑屏 | [定制 eDP 参数](docs/whateverxe-0.9.0-edp.md) 恢复原生速率写入，保留 DP 通道对齐检查 | 本机首轮升级出现 5 次第一阶段训练失败，启用兼容模式后一次训练成功 |
| 内屏 PSR/VBL 熄屏唤醒卡死 | `-nopsr` + WhateverXe RenderWait / `Wa_1409804808` | 12 月 1 日单轮 14 分 36 秒无新增 VBL 超时或 GPU reset |

## 已知异常与未修复问题

1. **AWDL 不可用。** `awdl0` 接口不存在，AirDrop、Handoff、Universal Clipboard、Continuity Camera 等连续互通功能不可依赖。
2. **完整 Wi-Fi 扫描仍慢。** 当前 AirportItlwm 全扫描约 9 秒，紧接着第二次扫描返回 `Resource busy`。`itlwm_scanout=360` 尚未合并，未包含在当前构建中。
3. **部分 CoreWLAN/网络查询失败。** 已连接时代码仍可能报告 `Failed to query current SSID/BSSID`，或让 `networksetup -getairportnetwork` 返回未关联。
4. **S0ix 驻留仍未达标。** 当前 `Last halt C-state percent` 为 `PC8=99%, PC10=0%`，`SLP_S0 residency=0 us`，最后一次 halt blocker 为 `CNVI`。Deep Idle 唤醒时间、LPSS D3 和 Wi-Fi D0 已明显改善，但真正的 PC10/SLP_S0 驻留尚未解决。
5. **显示恢复仍有少量警告。** 当前启动仍见到少量 `Wait for VBL timed out`、`scanline not advancing`、`AUX timeout` 和 `Flip called without enabling VBL`；它们没有伴随 GPU hang / GPURestart，但可能造成短暂显示异常，需要继续复测。
6. **G15 Metal ad-hoc 补丁未安装。** 该层会重签名 `/Library/GPUBundles` 内 bundle，而本机通过 AMFIAnchor 信任固定 CA，直接 ad-hoc 签名可能导致 bundle 无法加载；复杂 Metal / Compute 负载仍待单独验证。
7. **长期 GPU 稳定性仍需更多轮测试。** 2026-12-18 首窗和一次 Deep Idle 未出现 GPU hang/GPURestart/watchdog；多轮睡眠、过夜、仅电池、合盖和长时间高负载仍未验证。
8. **iServices 未验证。** AirportItlwm 作为 `en0` 时，iMessage、FaceTime、App Store 等可能受网络设备属性和 Apple 服务限制影响。
9. **WPA2/WPA3 transition 仍可能不稳定。** 手机热点建议设为仅 WPA2；WPA3-only 未验证。
10. **OpenCore 核心为 DEBUG。** 当前 `BOOTx64.efi` / `OpenCore.efi` 是 OpenCore 1.0.8 DEBUG，而 OpenCanopy 是 RELEASE；这不是纯 RELEASE 发行包。
11. **历史发布包。** `82nc-2026.12.01` 早于 `-nopsr`、PR #44 Wi-Fi、0.9.0 eDP 和 XeGuC 更新，请从 `main` 获取当前配套文件。
12. **SSDT-LIDWAKE 有 EC 唤醒副作用。** 由于 `LID0` 使用 EC GPE `0x6e`，电池、AC、充电或温度等 EC 事件也可能触发唤醒；这是无原生 `LID0._PRW` 时的权衡。

## 未完成验证

- 多轮冷启动、熄屏恢复、多轮睡眠、过夜、仅电池、合盖开盖与自动睡眠
- 合盖开盖、电源键、触控板作为唯一唤醒源，以及真实合盖状态下的唤醒
- 复杂 Metal / Compute、预览、长视频/DRM、外接显示器热插拔与睡眠恢复
- 实际 S0ix/PC10 驻留和电池续航
- Auto-Join 最终配置写入后的真实冷启动耗时与 Wi-Fi 吞吐
- 扬声器、耳机插孔、麦克风录音、蓝牙耳机配对和音频链路
- Thunderbolt/USB4 热插拔、USB 端口映射与热插拔、自动亮度
- FileVault、完整 SIP、Recovery、内部 EFI 无 U 盘双启动
- FaceTime、iMessage、App Store、AirDrop、Handoff、Sidecar

## EFI 一览

| 项目 | 当前值 |
| --- | --- |
| OpenCore | 1.0.8，DEBUG 核心 + RELEASE OpenCanopy |
| 系统 | macOS Sequoia 15.8.3（24H241） |
| SMBIOS | `MacBookPro16,2` |
| Kext | 31 条 Kernel Add，启用 27 条（22 个顶层包 + 5 个子插件），禁用 4 个 fallback |
| ACPI | 10 个启用 SSDT |
| OpenCore 驱动 | `OpenRuntime.efi`、`OpenHfsPlus.efi`、`OpenCanopy.efi` |
| 禁用 fallback | WhateverGreen、NVMeFix、USBToolBox、UTBDefault |
| 显卡 | [WhateverXe 0.9.0 82NC XeGuC](docs/xeguc-scheduler3-gpu-fix.md) + `XeGuC 0.2.0` + `XeGuCFirmware 0.1.0`（GuC 70.49.5，Scheduler 3）+ WhateverXe Graphics 0.4.6 |
| 本地补丁 | WhateverXe G15/XeGuC/82NC、eDP Doze/Wake Phase 2 重试、AirportItlwm wakefix v2、S0ixStandby 0.10.6 Wi-Fi D0、TGLDmic HAL/Siri、SSDT-BATFULL、SSDT-LIDWAKE、ACPI `_BST → XBST` |
| AirportItlwm | 2.4.0 PR #44 `59cec91` + wakefix v2，`fw: 77.563a6e92.0`，binary SHA-256 `b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de` |
| 活动文件哈希 | 40 项，`active-files.sha256` 与当前启动分区一致 |
| 本机备份 | 内部 EFI 另存旧驱动供回滚，公开种子只提供当前选用的 WhateverXe 与 wakefix 组件 |
| 详细清单 | [EFI 清单与配置](docs/efi-inventory.md) · [XeGuC Scheduler 3](docs/xeguc-scheduler3-gpu-fix.md) · [eDP Phase 2 唤醒重试](docs/tgl-panel-wake-phase2-retry.md) · [输入/电源/LPSS 唤醒](docs/s0ix-input-wake-fixes.md) · [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md) · [Deep Idle 历史修复](docs/s0ix-sleep-wake-fix.md) |

## 硬件配置

| 项目 | 已记录配置 |
| --- | --- |
| 机器 / BIOS | Lenovo 82NC，FJCN75WW（2023-03-17） |
| CPU | Core i5-11320H（Tiger Lake-H35，4 核 8 线程） |
| 内存 | 16 GB |
| 硬盘 | 512 GB SK hynix PC711 / HFS512GDE9X084N，PCIe NVMe |
| 核显 | Iris Xe 96 EU，PCI `8086:9A49`，revision `03`，本机启用 Metal 2 |
| 内屏 | AUO eDP，2880 × 1800，UI 缩放 1440 × 900 @ 90 Hz |
| 键盘 / 触控板 | PS/2 键盘。ELAN I²C HID 触控板，`\_SB.PC00.I2C1.TPD0`，地址 `0x15` |
| 无线 / 音频 | Intel AX201，Realtek ALC287，Intel 数字麦克风 |
| OpenCore SMBIOS 类型 | `MacBookPro16,2`（仿冒标识，不是物理机型） |


### 兼容范围

| 范围 | 说明 |
| --- | --- |
| 最匹配 | Lenovo 82NC，BIOS FJCN75WW，i5-11320H，Iris Xe 96 EU，AX201 A0F0 |
| 可参考 | 同为 82NC 但屏幕、触控板、Wi-Fi 模块或 BIOS 版本不同的机器；必须重新核对 ACPI、USB 和 PCI 路径 |
| 不建议直接套用 | 其他 Lenovo 型号、不同 GPU、不同 EC、不同无线网卡，或未安装 WhateverXe-Graphics 系统侧组件的 Sequoia |

EFI 中的设备路径、`_CRS → XCRS`、PEPD、PNLF、TPD0、CNVi 和音频 layout 都是针对这台机器记录的；不能把它们当成同系列通用配置。

## 下载与补全 EFI

[下载当前 main 分支 ZIP](https://github.com/ayuanStear/Lenovo-82NC-Hackintosh/archive/refs/heads/main.zip) · [浏览旧发布 82nc-2026.12.01](https://github.com/ayuanStear/Lenovo-82NC-Hackintosh/releases/tag/82nc-2026.12.01)

> **升级已有 EFI** 请先备份自己的 `config.plist` 和驱动。确认当前选中的包是 `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext`，保留自己的 SMBIOS，并同步 `Kernel → Add` 顺序、`XeGuC.kext`、`XeGuCFirmware.kext`、`AirportItlwm.kext`、`S0ixStandby.kext` 和 `SSDT-LIDWAKE.aml`。新显卡路线使用 `-xeguc-modo3 -xeguc-nogucrc -xeguc-prio`，不要与 `-disablegfxfirmware`、`-wex-tgl-gpurec` 或 `-wex-tgl-stampfix` 混用。

**首次组装** 请在解压后的 `main` 目录或仓库根目录执行以下命令。

```sh
shasum -a 256 -c SHA256SUMS.txt
python3 scripts/complete-efi.py
```

[`scripts/complete-efi.py`](scripts/complete-efi.py) 会按 [`UPSTREAM.tsv`](UPSTREAM.tsv) 取得固定来源的 OcBinaryData Resources、XeGuC 0.2.0 官方 release ZIP，以及缺失的上游 PC711Probe、Intel Bluetooth、BlueToolFixup、ECEnabler、VoodooPS2、VoodooI2C 和 Dortania `SSDT-PLUG-DRTNIA.aml`。OpenCanopy 资源固定到 [OcBinaryData `640e7e9240938f2529e725351e1e1150dc3569db`](https://github.com/acidanthera/OcBinaryData/tree/640e7e9240938f2529e725351e1e1150dc3569db/Resources)，由用户运行脚本取得，不在仓库中重新分发。

AirportItlwm PR #44 + 82NC wakefix v2 与 S0ixStandby 0.10.6 本地补丁版直接随 EFI 种子分发；`UPSTREAM.tsv` 不再通过 `nightly.link` 下载 AirportItlwm Actions 产物。源码重建分别使用 [AirportItlwm wakefix v2 补丁](patches/airportitlwm-wakefix-v2.patch) 与 [S0ixStandby Wi-Fi D0 补丁](patches/s0ixstandby-wifi-d0.patch)。详见 [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md)。

目标输入栈使用 [VoodooI2C 上游提交 `927797d`](https://github.com/VoodooI2C/VoodooI2C/commit/927797d) 的构建，**不是稳定版 2.9.1**。[`UPSTREAM.tsv`](UPSTREAM.tsv) 固定到 Dortania build-repo 的 [`VoodooI2C-927797d/release.zip`](https://github.com/dortania/build-repo/releases/download/VoodooI2C-927797d/release.zip)，由补全脚本取得并校验。只有补全结果中存在该构建，并且下文的组装后哈希检查全部通过，才可视为组成了此配置档案。

## 仓库 EFI 的内容与来源

| 内容 | 来源与验证边界 |
| --- | --- |
| [`EFI/BOOT/BOOTx64.efi`](EFI/BOOT/BOOTx64.efi)、[`EFI/OC/OpenCore.efi`](EFI/OC/OpenCore.efi)、[`OpenRuntime.efi`](EFI/OC/Drivers/OpenRuntime.efi) | 来自本机先前保存的 EFI staging。文件中的构建标识为 OpenCore 1.0.8 **DEBUG** 核心，而不是 RELEASE 核心 |
| [`OpenCanopy.efi`](EFI/OC/Drivers/OpenCanopy.efi) 与 Resources | OpenCanopy 来自 OpenCore 1.0.8 **RELEASE**；Resources 由补全脚本从上方固定的 OcBinaryData 提交下载 |
| [Kexts](EFI/OC/Kexts/) 与 [ACPI](EFI/OC/ACPI/) | 种子含 WhateverXe 0.9.0 82NC XeGuC、AirportItlwm wakefix v2、S0ixStandby 0.10.6、SSDT-BATFULL 与 SSDT-LIDWAKE 等组件；`XeGuC.kext` / `XeGuCFirmware.kext` 由补全脚本从官方 0.2.0 ZIP 取得。补全后用 [active-files.sha256](active-files.sha256) 核对 40 项 |
| [`EFI/OC/config.plist`](EFI/OC/config.plist) | 从 [config.template.plist](config.template.plist) 生成的公开脱敏配置。它不是包含原机身份值的私有配置 |
| TGLDmic 系统侧包 | [`downloads/TGLDmic-0.5.0-Siri-Fix.pkg`](downloads/TGLDmic-0.5.0-Siri-Fix.pkg) 是未签名、仅安装 HAL 的包；源码变更见 [`patches/tgldmic-halsiri.patch`](patches/tgldmic-halsiri.patch) |
| 源码与校验材料 | [ACPI DSL](acpi/)、[EFI 清单](docs/efi-inventory.md)、[XeGuC Scheduler 3](docs/xeguc-scheduler3-gpu-fix.md)、[输入/电源/LPSS 唤醒](docs/s0ix-input-wake-fixes.md)、[Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md)、[WhateverXe 补丁](patches/whateverxe-0.9.0-lenovo-82nc.patch)、[AirportItlwm 补丁](patches/airportitlwm-wakefix-v2.patch)、[S0ixStandby 补丁](patches/s0ixstandby-wifi-d0.patch)、[SHA256SUMS.txt](SHA256SUMS.txt) 与相关许可证 |

DEBUG 核心和 RELEASE OpenCanopy 的组合用于保留已找到文件的来源，不应被理解为一套上游官方的纯 RELEASE 包。若要改成全套 OpenCore RELEASE，请同时替换 `BOOTx64.efi`、`OpenCore.efi`、OpenCore 驱动与 Resources，重新运行 `ocvalidate`，并重新完成 USB 启动测试。

## 使用前必须生成自己的 SMBIOS

公开配置已删除原机的 `MLB`、`SystemSerialNumber`、`SystemUUID` 和 `ROM`。首次启动前必须为自己的电脑生成一组**唯一**身份值，并写入 `EFI/OC/config.plist`：

1. 保留 `SystemProductName=MacBookPro16,2`，使用 OpenCorePkg 的 `macserial`、GenSMBIOS 或其他可信工具生成匹配的 `MLB` 与 `SystemSerialNumber`。
2. 生成新的 `SystemUUID`，并为 `ROM` 使用本机唯一的 6 字节值。不要复制本仓库维护者或其他机器的值。
3. 填写后再次运行 `ocvalidate`。不要将已填写身份值的 `config.plist`、NVRAM 导出或系统日志提交到公开仓库。

空白/零值模板仅用于分发，不能作为多人共用身份直接投入日常使用。

## macOS 系统侧前置条件（EFI 不包含）

只复制 EFI 不能复现当前的 Iris Xe 加速和数字麦克风环境。目标 macOS 还需要单独安装：

1. [WhateverXe-Graphics 0.4.6](https://github.com/b00t0x/WhateverXe-Graphics/releases)：安装系统侧 TGL 图形驱动、`AppleIntelTGLCompat` 和相关 GPU bundles。
2. TGLDmic：除 EFI 中的 kext 外，还需要系统侧 HAL 音频驱动。本项目提供的 [`TGLDmic-0.5.0-Siri-Fix.pkg`](downloads/TGLDmic-0.5.0-Siri-Fix.pkg) 为**未签名、仅 HAL** 的安装包，安装时会重启 CoreAudio；它不会替代 EFI 中的 TGLDmic kext。安装前先用 [SHA256SUMS.txt](SHA256SUMS.txt) 核对，并审阅 [HAL/Siri 补丁](patches/tgldmic-halsiri.patch) 与 [TGLDmic 上游](https://github.com/labrouss/TGLDmic)。

WhateverXe-Graphics 安装到 `/Library/Extensions`、`/Library/GPUBundles` 等位置的 Apple TGL 专有二进制不在本仓库重新分发。请从上游项目获取，并按其说明处理 SIP、Authenticated Root 和缓存更新。缺少这些系统侧组件时，EFI 中的 WhateverXe/TGLDmic 条目本身不足以提供相同功能。

可用以下命令检查本机曾使用的安装包记录；包名或版本随上游更新时应以对应发布说明为准：

```sh
pkgutil --pkg-info org.b00t0x.WhateverXe.Common
pkgutil --pkg-info org.b00t0x.WhateverXe.Sequoia
pkgutil --pkg-info com.labrouss.TGLDmic.driver.pkg
```

## 发布种子与组装后校验

`SHA256SUMS.txt` 用于核对组装前的种子文件。运行补全脚本后，再用 `active-files.sha256` 核对 2026-12-18 基线的 40 项文件。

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

写入自己的 SMBIOS 后，`config.plist` 的哈希会改变。此时请重新运行 `ocvalidate`。哈希和配置校验只检查文件一致性与结构，仍需用 U 盘测试启动。

## 使用与手动重建顺序

1. 使用对应 BIOS 的 Lenovo 82NC。下载 `main` 分支 ZIP 或检出该分支，先验证 `SHA256SUMS.txt`，再运行 `python3 scripts/complete-efi.py`；不要把未补全的 [EFI](EFI/) 复制到启动盘。若选择从 [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) 手动改为纯 RELEASE，应成套使用同一版本的 `BOOTx64.efi`、`OpenCore.efi`、`OpenRuntime.efi`、`OpenCanopy.efi` 和匹配 Resources，不要只替换其中一个核心文件。
2. 按上文生成唯一 SMBIOS。模板保留了有效的 ACPI 原始匹配字节、驱动顺序、内核版本范围、设备属性、Quirks 与活跃引导参数，但已移除机器身份值。
3. 保持 plist 中的 `BundlePath` 和加载顺序。带 `Contents/PlugIns` 的条目来自父 bundle；AML 放在 `EFI/OC/ACPI`。可用 [ACPI 源码](acpi/) 和 [启用文件哈希](active-files.sha256)复核。
4. 确认补全结果包含 XeGuC 0.2.0、XeGuCFirmware 0.1.0 与目标 `927797d` VoodooI2C 构建，完成上文列出的系统侧前置条件，并运行组装后 40 项哈希、`plutil` 和 `ocvalidate` 校验。
5. 只从备用 U 盘首次启动，依次验证冷启动、内屏、触控板、Metal、音频、XeGuC Scheduler 3 和睡眠唤醒。Windows 双启动优先通过固件已有的 Windows Boot Manager 项验证。确认稳定前不要覆盖唯一可启动的内部 EFI；部署后还需单独测试拔掉 U 盘的双系统启动。

模板记录的 `SecureBootModel=Disabled` 和自定义 `csr-active-config` 属于本实验配置。目前系统的 kext 签名与文件系统保护处于放宽状态。模板适用于这套 WhateverXe-Graphics 安装方式。

### Enabled kext 和来源

同一行列出的子插件按表内顺序启用。完整加载次序见 plist；当前顺序为 `Lilu → AMFIAnchor → AMFIAnchorInjector → WhateverXe → XeGuC → XeGuCFirmware → PC711Probe → ...`。

| 组件 | 当前版本 | 作用与来源 |
| --- | --- | --- |
| Lilu | 1.7.2 | 补丁框架。[Lilu](https://github.com/acidanthera/Lilu) |
| AMFIAnchor / AMFIAnchorInjector | 0.1.2 / 1.0.0 | WhateverXe-Graphics 所需的签名锚点与 codeless provider。[AMFIAnchor](https://github.com/b00t0x/AMFIAnchor) |
| WhateverXe | 0.9.0 · 82NC XeGuC | `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext`。含 XeGuC 支持、原生 eDP、Panel WakePLL、InputWake、RenderWait、`Wa_1409804808`、CSB12、POSH 修复与 Doze/Wake Phase 2 重试。二进制 SHA-256 为 `9b0fc895691dc964cf085811c5000cde99fb90c880c76009746e1cf591b90727` |
| XeGuC | 0.2.0 | GuC 70 驱动层、Scheduler 3、SLPC、Context/Engine Reset 和睡眠恢复；由补全脚本从官方 release ZIP 取得。二进制 SHA-256 为 `8ed854d2c1164eb2147223adf08ed7c4e41008f6be55b817c5d352761c840636` |
| XeGuCFirmware | 0.1.0 | Intel `tgl_guc_70.bin` 70.49.5；由补全脚本从同一 release ZIP 取得。二进制 SHA-256 为 `81bdc2b493d7537d713d8cc5c5b64c61090f5f91b7ca64b6901f3e742b496ac5` |
| PC711Probe | 1.8.1 | 当前配置的 SK hynix PC711 SSD 匹配组件，由补全脚本取得；组装后可用原机 SHA-256 核对。[PC711Probe v1.8.1](https://github.com/hrx114514x/PC711Probe/releases/tag/v1.8.1) |
| VirtualSMC / SMCBatteryManager | 1.3.8 | SMC 模拟与电池状态。[VirtualSMC](https://github.com/acidanthera/VirtualSMC) |
| CpuTscSync | 1.1.2 | CPU TSC 同步。[CpuTscSync](https://github.com/acidanthera/CpuTscSync) |
| VoodooPS2Controller / Keyboard / Mouse | 2.3.7 | PS/2 输入链，由补全脚本取得。[VoodooPS2](https://github.com/acidanthera/VoodooPS2) |
| AirportItlwm | Sequoia 2.4.0 PR #44 alpha，合并 `59cec91` + wakefix v2 | AX201 Wi-Fi，EFI 种子直接包含本地 wakefix v2 二进制（`fw: 77.563a6e92.0`）；Mach-O SHA-256 为 `b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de`。PR #44 为测试分支，不是稳定版。[修复记录](docs/wifi-wakefix-v2.md) |
| BrightnessKeys | 1.0.3 | 亮度按键。[BrightnessKeys](https://github.com/acidanthera/BrightnessKeys) |
| AppleALC / TGLDmic | 1.9.8 / 0.5.0 | ALC287 音频、Intel 数字麦克风。[AppleALC](https://github.com/acidanthera/AppleALC) · [TGLDmic](https://github.com/labrouss/TGLDmic) |
| VoodooI2CServices / VoodooGPIO / VoodooI2C / VoodooInput / VoodooI2CHID | `CFBundleShortVersionString=2.9.1`，Dortania `927797d` 构建 | ELAN I²C HID 触控板目标输入栈，由补全脚本从清单固定的 [Dortania 构建制品](https://github.com/dortania/build-repo/releases/download/VoodooI2C-927797d/release.zip)取得。版本号虽显示 2.9.1，但不要替换为稳定版 2.9.1 release 二进制。[VoodooI2C `927797d`](https://github.com/VoodooI2C/VoodooI2C/commit/927797d) |
| ECEnabler | 1.0.6 | 电池所需的 EC 数据读取支持，由补全脚本取得。[ECEnabler](https://github.com/1Revenger1/ECEnabler) |
| IntelBluetoothFirmware / IntelBTPatcher / BlueToolFixup | 2.4.0 / 2.4.0 / 2.7.2 | AX201 蓝牙组件，由补全脚本取得。[IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) · [BrcmPatchRAM](https://github.com/acidanthera/BrcmPatchRAM) |
| S0ixStandby | 0.10.6 + 本地 Wi-Fi D0 补丁 | Deep Idle、LPSS/TPM/PCI D3、电源键和 Wi-Fi 唤醒。二进制 SHA-256 为 `d1fdc42a699e88c3c56a8f4190d61b77dd88bd8fcec3eb8e71c9cb16bd0ed753`。[S0ixStandby](https://github.com/labrouss/S0ixStandby) |

### 构建本机补丁 kext

**WhateverXe。** 从项目根目录执行，替换 MacKernelSDK 和 Lilu 开发包路径。本仓库补丁基于上游 0.9.0 提交 `6a92835`，同时包含 G15/XeGuC 支持与 82NC eDP、WakePLL、InputWake、RenderWait、CSB12、POSH 修复。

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

将 `WhateverXe/build/82nc/WhateverXe.kext` 放入暂存的 `EFI/OC/Kexts`，按模板改名为 `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext`。仓库提供的实测二进制 Mach-O UUID 为 `EA173271-1A25-30E8-B167-C8A08B7CCC41`，SHA-256 为 `9b0fc895691dc964cf085811c5000cde99fb90c880c76009746e1cf591b90727`；自行编译后 UUID 和哈希可能变化。

**XeGuC / XeGuCFirmware。** 直接使用 [XeGuC 0.2.0 release](https://github.com/rodgod-rr/XeGuC/releases/tag/v0.2.0) 中的 `XeGuC.kext` 与 `XeGuCFirmware.kext`，或让 `complete-efi.py` 按 `UPSTREAM.tsv` 下载并校验 ZIP SHA-256 `b56670a62196298cdc6e9b933b84a42b960909e04d5d89c6b90a84b51f502b2e`。不要与 host scheduler 参数混用。

**AirportItlwm wakefix v2。** 基于 `laobamac/itlwm` PR #44 测试合并 `59cec91394af3e43fe3e84f5a94fcf8378666492` 应用 [补丁](patches/airportitlwm-wakefix-v2.patch)，再按工程构建 AirportItlwm Sequoia scheme。当前实测二进制 SHA-256 为 `b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de`。完整步骤见 [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md)。

**S0ixStandby 0.10.6 Wi-Fi D0 补丁。** 使用 0.10.6 对应的上游快照（当前补丁不是面向旧 0.5.20 提交 `e9c15aa`），在独立检出中应用 [Wi-Fi D0 源码补丁](patches/s0ixstandby-wifi-d0.patch) 后构建：

```sh
git -C S0ixStandby apply --unidiff-zero "$PWD/patches/s0ixstandby-wifi-d0.patch"
make -C S0ixStandby SDK=/path/to/MacKernelSDK
```

将 `S0ixStandby/build/Release/S0ixStandby.kext` 复制到暂存的 EFI。从 `EFI/OC` 运行 `shasum -a 256 -c /path/to/active-files.sha256` 可对照 2026-12-18 基线；实测二进制 SHA-256 为 `d1fdc42a699e88c3c56a8f4190d61b77dd88bd8fcec3eb8e71c9cb16bd0ed753`。

当前 `config.plist` 包含 31 个 Kernel Add 条目，其中 27 个启用（22 个顶层包 + 5 个子插件）、4 个禁用 fallback。`LauncherOption=Disabled`，并写入蓝牙初始化数据、`prev-lang:kbd=en-US:0` 和 `run-efi-updater=No`。完整清单见 [EFI 清单与配置](docs/efi-inventory.md)。

## 补丁与配置

```text
ps2kbdonly=1 -allow3d -igfxdvmt -tgldmic -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -s0ixtpmidle -s0ixacnortc -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa -nopsr -wex-tgl-edp-legacy -s0ixlpssd3 -wex-tgl-no-posh -s0ixpwrbtnwake -s0ixd3 -wex-g15-kbdwake-off -xeguc-modo3 -xeguc-nogucrc -xeguc-prio
```

| 区域 | 改动 |
| --- | --- |
| Metal / DVMT / XeGuC | `-allow3d -igfxdvmt` 配合 60 MB framebuffer stolen memory 配置；`-xeguc-modo3 -xeguc-nogucrc -xeguc-prio` 选择 XeGuC GuC 70 Scheduler 3。当前路线必须移除 `-disablegfxfirmware`、`-wex-tgl-gpurec` 和 `-wex-tgl-stampfix`；`Kernel → Add` 中 XeGuC / XeGuCFirmware 位于 WhateverXe 之后 |
| 内屏链路速率 | `-wex-tgl-edp-legacy` 在 Tiger Lake 上恢复原生探测和速率写入，保留 DP 重试和通道对齐检查。此开关按平台生效，不会自动识别面板型号 |
| 内屏 PLL | `-wex-tgl-panel-wake-pll` 在兼容的 eDP 恢复路径重新应用面板 PLL 配置，包括已观察到的显示 Doze/Wake 转换 |
| 深睡 GPU 上下文 | 当前保留 CSB12 增强并使用受保护的重新初始化。代码仍支持深睡快照参数 `-wex-tgl-s0-csb-resync`，本次验证和模板均关闭该选项；`-wex-tgl-no-posh` 关闭 POSH 路径并保留上下文修复 |
| GPU 扫描线等待 | `-wex-tgl-render-wait-wa` 限定为物理 `8086:9A49` 与符合 ABI 的 Apple TGL 驱动，只在已取得 ForceWake 的渲染队列初始化、保留队列唤醒或 GPU 重置路径设置 `RING_PSMI_CTL 0x2050` 中的 `0x1080` 位。使用掩码写入和读取回验。参考 [i915 Tiger Lake workarounds](https://github.com/torvalds/linux/blob/v6.12/drivers/gpu/drm/i915/gt/intel_workarounds.c) 与 [WhateverXe XPS fork](https://github.com/jkbuha/WhateverXe) |
| PSR / VBL | `-nopsr` 禁用 AppleIntelTGLGraphicsFramebuffer 的 Panel Self Refresh。熄屏/亮屏后曾出现 `startFrame == endFrame` 的 VBL 超时，并演变为 `WAIT_ON_SCANLINE`；12 月 1 日禁用 PSR 后单轮 14 分 36 秒观察中未再出现新增 VBL 超时或 GPU 重置。详见 [PSR / VBL 修复记录](docs/psr-vbl-wake-fix.md) |
| 键盘和触控板 | `-wex-inputwake` 配合 `ps2kbdonly=1`，包含 PS/2 IRQ1 与 Tiger Lake-LP GPI0 唤醒；`-wex-g15-kbdwake-off` 关闭 G15 层重复的 ACPI 键盘/触控板唤醒钩子，避免覆盖 82NC 已验证路由。VoodooI2C/HID 保持 `927797d` 原厂构建，I²C1 `force-polling` 为 Data `01` |
| S0ix / LPSS / 电源键 | S0ixStandby 0.10.6 使用 `-s0ixlpssd3` 在 halt 前把 LPSS I²C 放入 D3hot 并优先恢复；`-s0ixtpmidle` 主动释放 TPM idle，`-s0ixpwrbtnwake` 配置电源键路径，`-s0ixd3` 让无驱动 endpoint 进入 D3hot 并清除 PME_En。`-s0ixacnortc` 继续阻断 AC RTC maintenance wake |
| Wi-Fi | S0ixStandby 0.10.6 本地补丁在 wake action 主动恢复 CNVi D0、BAR 与 PCI command；AirportItlwm PR #44 + wakefix v2 恢复原生 reset/ready 顺序并提前初始化固件。Deep Idle 报告记录 sleep D3 → wake D0 restore OK |
| 声卡 / 核显设备属性 | `PciRoot(0x0)/Pci(0x1F,0x3)` 的 `layout-id` 为 Data `15000000`。`PciRoot(0x0)/Pci(0x2,0x0)` 的 `framebuffer-patch-enable` 为 `01000000`，`framebuffer-stolenmem` 为 `0000C003` |

十个 SSDT 依次处理 XCPM、EC/USBX、RHUB、RTC、背光 PNLF、TPD0 资源表、PEPD、Deep Idle、BAT1 满电状态和 LID0 唤醒。`SSDT-LIDWAKE.aml` 为 `\_SB.PC00.LPCB.H_EC.LID0` 添加 Darwin 专用 `_PRW → EC GPE 0x6e`，副作用是其他 EC 事件也可能唤醒机器。模板还包含 15 条 BIOS 相关的 ACPI 匹配，处理缺失 ACPI scope、I²C/SPI 初始化、TPD0 的 `_CRS → XCRS`、PEPD 的 `_STA → XSTA` 和 BAT1 的 `_BST → XBST`。这些匹配与对应 SSDT 需要一起应用。

使用 `iasl` 编译对应 DSL。ACPI 哈希表记录原机 AML。若哈希不同，检查工具版本和文件来源。`SSDT-PLUG-DRTNIA.aml` 优先使用匹配哈希的 [Dortania 预编译件](https://github.com/dortania/Getting-Started-With-ACPI/blob/master/extra-files/compiled/SSDT-PLUG-DRTNIA.aml)。

## 验证与功能状态

| 状态 | 功能和证据 |
| --- | --- |
| **公开种子 · 待启动验证** | 必须先补全上游文件，包括 XeGuC 0.2.0 与目标 `927797d` VoodooI2C 构建。以下实机记录不能代替补全目录的启动测试 |
| **2026-12-18 · XeGuC Scheduler 3 首窗** | 10:29:43 重启后加载 XeGuC 0.2.0 / GuC 70.49.5，`XeGuC = Swapped70`、`G15Sched4 = Requested3`、`G15Guc70 = External`。约 56 万次提交、2719 次 liveness check（not-ready=0）、8670 次 watchdog 扫描（stalls=0）；CAT/context/engine/stamp 全为 0，无 GPU hang / GPURestart / Metal `00000813` / WindowServer watchdog |
| **2026-12-18 · Deep Idle / LPSS / Wi-Fi 唤醒** | 10:38:31 → 10:38:48，`WakeTime = 0.965s`；LPSS 三个 I²C 控制器 D3 恢复成功，Wi-Fi sleep D3 → wake D0 restore OK；`G15Guc70E7` 记录 2 次 XeGuC 内部完整恢复，最后 trigger=7（唤醒时 GuC 未 READY），恢复后 `C000=0x8002f0ec`，无 UI 冻结或 watchdog |
| **2026-12-18 · 显示与 eDP** | `TGLPOSHOff=Yes`、`TGLPOSHRepairReady=Yes`，内屏 2880 × 1800 @ 90 Hz、Metal 2；启动日志仍有少量 VBL / scanline / AUX / flip 警告，但无 GPU hang / GPURestart |
| **2026-12-18 · eDP Phase 2 Doze/Wake 重试** | 修正版 WhateverXe 于 13:07:50 重启加载；13:11:04 → 13:15:38 完成 274 秒 AC 睡眠唤醒，`WakeTime = 0.936s`，无 `Phase 2 of link training failed`、`FB0: Hardware mode set failed` 或 `Attempting to get capabilities when none exist`。本次首次训练成功，故 `WEXTGLPanelWakeRetry` 未触发 |
| **2026-12-16 · Deep Idle 历史修复** | 两次 AC Deep Idle（207/412 秒）无自动 DarkWake；唤醒 0.815/0.833 秒，无新增 GPU Restart、watchdog 或 panic。详见 [Deep Idle 睡醒修复](docs/s0ix-sleep-wake-fix.md) |
| **2026-12-16 · 驱动状态** | RenderWait、Panel WakePLL、InputWake、CSB12 和 `TGLPushConstantHoldWorkaroundReady`（`Wa_1409804808`）均已就绪；该轮只验证加载与内屏启动 |
| **2026-12-01 · 旧版单轮熄屏验证** | 在 `-nopsr` 生效的旧版 EFI 上完成一次内屏熄屏/亮屏。亮屏后观察 14 分 36 秒：新增 `Wait for VBL timed out` 0、新增 GPU 进度/硬件错误 0、新增 `Kernel_*.gpuRestart` 0 |
| **2026-12-01 · Wi-Fi 分项验证** | AirportItlwm PR #44 已加载为 `fw: 77.563a6e92.0`。Wi-Fi 关闭/开启并重载 `airportd` 后 10.2 秒恢复，关联 0.502 秒；该结果属于 wakefix v2 之前的基线 |
| **已加载，待功能测试** | 内置音频和麦克风设备可枚举。扬声器播放、耳机插孔、麦克风录音、蓝牙真实设备配对与音频链路，仍需分别测试 |
| **未通过验证** | AWDL 接口缺失，AirDrop 等连续互通功能未建立；真实 S0ix 驻留仍未达标，`PC10=0%`、`SLP_S0 residency=0`、`CNVI` blocker 仍存在 |
| **待验证** | 多轮睡眠/过夜/仅电池/合盖开盖、电源键、触控板作为唯一唤醒源、长时间 Metal 与重 Compute、显示残留警告是否造成短暂异常；G15 Metal ad-hoc 补丁未安装 |
| **待验证** | HDMI / 外接屏接入及睡眠恢复、Thunderbolt/USB4 热插拔、自动亮度、DRM 和长视频、AirPlay/Handoff/通用剪贴板、FileVault、恢复完整 SIP、拔掉 U 盘后的内部 EFI macOS/Windows 双启动 |

源码针对性测试覆盖 XeGuC 调度顺序、watchdog 计数、GuC 内部恢复、CSB 唤醒、寄存器掩码写入、归属校验、无效读回和现有 ForceWake 平衡；部分 Apple 驱动回放需要特定版本的原始 Mach-O。[config.template.plist](config.template.plist) 已通过 OpenCore 1.0.8 `ocvalidate`；这项结构校验不代表仓库重建 EFI 已完成实机启动测试。

## 更新记录

### 2026-12-18 — XeGuC 0.2.0 / GuC 70 / Scheduler 3 修复 GPU 卡顿与闪屏

- 旧 host scheduler 路径下，RCS 在 batch / `PIPE_CONTROL` 中卡死，随后出现 `GPURestartEnqueued`、Metal `00000813` 和 WindowServer 8–9 秒恢复等待；`-wex-tgl-gpurec` / `-wex-tgl-stampfix` 只改善挂起后的恢复，没有消除首次 hang。
- 启用 `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext`、`XeGuC 0.2.0`、`XeGuCFirmware 0.1.0`（GuC 70.49.5）与 `xeguc-modo3` Scheduler 3，移除 `-disablegfxfirmware`、`-wex-tgl-gpurec`、`-wex-tgl-stampfix`。
- 首窗约 56 万次提交、`stalls=0`，无 GPU hang / GPURestart / Metal `00000813` / WindowServer watchdog；Deep Idle 唤醒 `0.965s`。详见 [XeGuC Scheduler 3 修复](docs/xeguc-scheduler3-gpu-fix.md)。

### 2026-12-18 — 合盖/电源键/LPSS 唤醒与 Wi-Fi wakefix v2

- `S0ixStandby` 更新为 0.10.6 + 本地 Wi-Fi D0 补丁；加入 `-s0ixlpssd3`、`-s0ixtpmidle`、`-s0ixpwrbtnwake`、`-s0ixd3`、`-wex-g15-kbdwake-off` 与 `SSDT-LIDWAKE.aml`。
- Deep Idle 唤醒后 LPSS 三个 I²C 控制器与 Wi-Fi 均完成 D3 → D0；合盖开盖和电源键路径已配置，仍需多轮实测。
- AirportItlwm 更新为 PR #44 + 82NC wakefix v2，恢复原生 reset/ready 顺序并加入显式 wake hold，当前唤醒轨迹完整。
- 真正 S0ix 驻留仍未达标：`PC10=0%`、`SLP_S0 residency=0`，`CNVI` 仍是 blocker。详见 [输入/电源/LPSS 唤醒修复](docs/s0ix-input-wake-fixes.md) 与 [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md)。

### 2026-12-18 — eDP Doze → Wake Phase 2 链路训练重试

- 显示器 Doze 后首次亮屏时，Phase 2 链路训练偶现失败（DPCD `0x202 = 77 17 80`），约 0.1 秒后的第二次训练恢复到 `77 77 81`；但第一次失败已让 AGDC 将显示离线，CoreDisplay 随后丢失 capabilities。
- 修正版在 `setFramebufferPowerState` 返回前检测失败，并在同一次唤醒内重放 `Doze → Wake` 完成第二次训练；命中时发布 `WEXTGLPanelWakeRetry`。
- 2026-12-18 13:15:38 实机睡眠唤醒 `0.936s`，无 Phase 2 / 硬件模式设置失败 / capabilities 丢失。详见 [eDP Phase 2 唤醒重试](docs/tgl-panel-wake-phase2-retry.md)。

### 2026-12-16 — Deep Idle 睡醒后 GPU Hang 修复

- AC 满电附近电池未报满导致每 4–5 分钟自动 DarkWake；修复前一次睡眠周期产生 33 次 DarkWake，反复恢复 TGL 核显后触发 RCS GPU Hang。
- 模板加入 `-s0ixacnortc`、`SSDT-BATFULL-82NC.aml` 和 BAT1 `_BST → XBST` ACPI Patch。
- 两轮 AC Deep Idle（207/412 秒）无自动 DarkWake，唤醒 0.815/0.833 秒，无新增 GPU Restart、watchdog 或 panic。详见 [Deep Idle 睡醒修复与验收](docs/s0ix-sleep-wake-fix.md)。

### 2026-12-16 — WhateverXe 0.9.0 与 AUO 内屏启动

- 升级至 WhateverXe 0.9.0 定制版，配套系统组件为 WhateverXe Graphics 0.4.6。
- 在保留 `-nopsr` 的基础上加入 `-wex-tgl-edp-legacy`，移除原模板中的 `-wex-tgl-s0-csb-resync`，对齐本次启动参数。
- 更新二进制、源码补丁、配置模板和文件哈希。详见 [eDP 修复与重启验收](docs/whateverxe-0.9.0-edp.md)。

### 2026-12-01 — AX201 Wi-Fi、EFI 清理与状态文档

- AirportItlwm 切换为 PR #44 GitHub Actions 构建（`90d4c8e` + `7204c69`，测试合并 `59cec91`），固件 `77.563a6e92.0`。
- 修复手机热点 `AutoJoinDisabled` 配置；Wi-Fi 开关后 10.2 秒恢复，睡眠唤醒后约 5 秒恢复。
- 保存网络由 32 个持久清理到 14 个。
- 实际 EFI 的 42 个 kext 目录整理为 24 个引用目录；18 个实验构建和 2 个 ACPI 文件移入 Backups。
- 新增 [EFI 清单与配置](docs/efi-inventory.md) 和 [AX201 / AirportItlwm 修复记录](docs/wifi-ax201-sequoia.md)。

### 2026-12-01 — PSR / VBL 与 WhateverXe

- 加入 `-nopsr` 和包含 `Wa_1409804808` 的 WhateverXe RenderWait 构建。
- 内屏熄屏/亮屏后单轮观察 14 分 36 秒，无新增 VBL 超时或 GPU reset。
- 详见 [PSR / VBL 修复记录](docs/psr-vbl-wake-fix.md)。

### 2026-11-29

- 记录第一版可启动 USB EFI、内屏、触控板、Metal 2、Deep Idle 与 Wi-Fi D0 实验。

## 常见问题

### 为什么睡眠唤醒后会卡顿、闪屏或 GPU Hang？

先运行以下只读检查：

```sh
python3 scripts/check-xeguc.py
python3 scripts/check-display.py
python3 scripts/check-sleep-fix.py
```

这条故障链曾由两个问题叠加：host scheduler 下 RCS 在 batch / `PIPE_CONTROL` 中卡死，表现为页面极卡、闪屏和 WindowServer 8–9 秒恢复；AC 接近满电时的 EC 状态误判又导致每 4–5 分钟 DarkWake，反复恢复 GPU 后放大问题。当前分别由 XeGuC Scheduler 3 与 `-s0ixacnortc` + BATFULL SSDT 处理。若唤醒后出现黑屏或多次按键无反应但无 GPU hang，检查 `Phase 2 of link training failed` 与 `WEXTGLPanelWakeRetry`，详见 [eDP Phase 2 唤醒重试](docs/tgl-panel-wake-phase2-retry.md)。不要同时使用 `-disablegfxfirmware` / `-wex-tgl-gpurec` / `-wex-tgl-stampfix` 与 XeGuC。详见 [XeGuC 修复](docs/xeguc-scheduler3-gpu-fix.md) 和 [Deep Idle 睡醒修复](docs/s0ix-sleep-wake-fix.md)。

### Wi-Fi 扫描到了但不会自动连接？

先检查“系统设置 → Wi-Fi → 详细信息 → 自动加入”。手机热点可能被 macOS 保存为 `PersonalHotspot=True` 和 `AutoJoinDisabled=True`，此时驱动正常也不会自动加入。临时 CoreWLAN 缓存修改可能被 iCloud 恢复，应使用系统设置或 `networksetup`。

### AirDrop、Handoff、通用剪贴板为什么不可用？

当前 AirportItlwm 没有 `awdl0` 接口；这是尚未修复的驱动限制，不是 Wi-Fi 上网故障。

### 为什么完整扫描仍然要 9 秒？

当前构建优化了自动加入、重连与深睡唤醒时序，但没有包含尚未合并的 `itlwm_scanout=360` 全扫描驻留补丁。紧接着第二次扫描返回 `Resource busy` 也是已知现象。

### 补全脚本下载失败怎么办？

`complete-efi.py` 从 GitHub Release、raw 与 codeload 下载固定 SHA-256 的文件，网络代理或临时 5xx 可能导致失败。脚本已带重试；也可先按 [`UPSTREAM.tsv`](UPSTREAM.tsv) 中的文件名准备归档，再运行：

```sh
python3 scripts/complete-efi.py --archives /path/to/archives
```

### Release ZIP 为什么不等于当前 main？

历史资产 `82nc-2026.12.01` 早于 `-nopsr`、PR #44 Wi-Fi、0.9.0 eDP、XeGuC Scheduler 3、S0ixStandby 0.10.6 和 wakefix v2。请使用 `main` 中配套的 kext、[配置模板](config.template.plist)、[EFI 清单](docs/efi-inventory.md) 和更新文档。

### 这份 EFI 能直接给别人用吗？

不能。必须生成不同 SMBIOS，按硬件修改 ACPI/PCI 路径，并安装对应的 WhateverXe-Graphics、TGLDmic 系统侧组件。不要把含真实 `MLB`、序列号、UUID、ROM 的 config 上传到公开仓库。

## 启动检查与回滚

在本机分别运行 `python3 scripts/check-xeguc.py`、`python3 scripts/check-display.py` 和 `python3 scripts/check-sleep-fix.py`，可快速核对 XeGuC Scheduler 3、内屏链路、eDP Doze/Wake Phase 2 重试、LPSS/Wi-Fi 唤醒与启动错误。下方命令可用于分项排查。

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

启动检查中，`WEXTGLTrainingRateReady=No` 与 `WEXTGLLegacyRateRequested=Yes` 同时出现符合预期，表示已选用原生速率写入；`XeGuC = Swapped70`、`G15Sched4 = Requested3` 和 `G15Guc70E7` 各失败计数为 0 是当前 GPU 路线预期结果；`WEXTGLPanelWakeRetry` 仅在首次 Phase 2 训练失败并触发内部重放时出现。请同时核对显示模式、实际画面和当前启动日志。

1. 冷启动检查内屏、触控板和 Metal 2。分别做一次显示器熄屏/亮屏、真实 Deep Idle、合盖开盖和电源键唤醒。每次亮屏后至少使用 15 分钟，记录 GPU 重置增量与用户实际体验。
2. 每次只改一个组件，保留一份可启动的 USB EFI。同一测试记录注明供电、唤醒方式、引导盘和 GPU 报告时间。
3. 若升级后黑屏，从可启动 U 盘或 Windows 挂载目标 EFI，恢复升级前自己备份的 `EFI/OC/config.plist` 和匹配的 WhateverXe 包。核对 `BundlePath` 指向已存在的旧包后再重启。单独删除 `-wex-tgl-edp-legacy` 会恢复上游速率选择，可能再次黑屏。旧版 PSR 实验的回退见 [PSR / VBL 记录](docs/psr-vbl-wake-fix.md)。
4. 触控板冷启动回归时先核对 `TPD0 → VoodooI2CHID → AppleMultitouchDevice`。当前配置使用原厂 Dortania `927797d` 构建，不要换回会写 LPSS resets 的实验 VoodooI2C。
5. Wi-Fi 回滚只需替换 `AirportItlwm.kext`，不要同时改 ACPI、显卡或其他 kext。若手机热点不自动加入，先在“系统设置 → Wi-Fi → 详细信息”确认自动加入已开启；只改临时 CoreWLAN 缓存可能在重启后被 iCloud 恢复。详见 [Wi-Fi wakefix v2](docs/wifi-wakefix-v2.md)。
6. 若要回滚 XeGuC，恢复旧 `config.plist` 中选择的旧 WhateverXe LegacyEDP 包，并从 `Kernel → Add` 移除 `XeGuC.kext` / `XeGuCFirmware.kext` 或让旧配置控制顺序；同时恢复旧 host scheduler 参数。不要把 XeGuC 与 `-disablegfxfirmware`、`-wex-tgl-gpurec`、`-wex-tgl-stampfix` 混用。详见 [XeGuC 回滚步骤](docs/xeguc-scheduler3-gpu-fix.md)。
7. 若 `SSDT-LIDWAKE` 导致不需要的 EC 事件唤醒，可先移除该 AML 与 ACPI 列表项并重新验证合盖唤醒；电源键与 LPSS D3 参数可单独测试，不要一次同时回滚多个组件。
