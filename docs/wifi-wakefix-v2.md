# AirportItlwm 2.4.0 PR #44 + 82NC wakefix v2

[简体中文](#简体中文) · [English](#english)

**日期：2026-12-17**
**网卡：Intel AX201 CNVi `8086:A0F0` / `8086:0074`**

## 简体中文

### 背景

PR #44（测试合并 `59cec91`）把 AX201 固件升级到 API 77，并修复开机/唤醒/开关 Wi-Fi 时长时间扫描的问题，但快速 Deep Idle 唤醒后仍有一个短窗口：IO80211 在驱动 `ready` 之前就发起 scan/join，于是产生一串 `Apple80211Scan Failed`，严重时 Wi-Fi 需要手动关开才能恢复。

### v2 修复思路

保留 PR #44 的全部扫描/固件改进，只修正 IO80211 与 WCL 的唤醒时序：

1. **恢复原生 reset/ready 顺序**
   - `DRIVER_RESET_BEGIN`：`ResetInterface(0)`，再发送 `DriverAvailable=1`
   - `DRIVER_READY`：清除 wake hold，`ResetInterface(1)`，再发送 `DriverAvailable=1`
   - `DRIVER_STOPPED`：清除 wake hold，`DriverAvailable=0`
   - 不在 `setPowerStateOn` 提前伪造可用状态
2. **更早启动固件初始化**：`setPowerStateOn` 在 `acknowledgeSetPowerState()` 后，如果 Wi-Fi 仍开启且接口未运行，立即调用 `enableAdapter()`，让 `iwx_init()` 按原生顺序完成恢复
3. **显式 `wclWakeHold`**：从 `DRIVER_RESET_BEGIN` 到 `DRIVER_READY` 期间，scan/join 请求只暂存一个，READY 后自动恢复；并发请求返回正常 busy
4. **诊断属性**：
   - `WEXWCLWakeFix = early-reset-v2`
   - `WEXWCLWakeHold`
   - `WEXWCLWakeTrace`

## 构建与文件

- 基线源码：`laobamac/itlwm` PR #44 测试合并 `59cec91394af3e43fe3e84f5a94fcf8378666492`
- 补丁：[`patches/airportitlwm-wakefix-v2.patch`](../patches/airportitlwm-wakefix-v2.patch)
- 当前 `AirportItlwm` 二进制 SHA-256：`b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de`
- Info.plist SHA-256（与 PR #44 原版一致）：`4628e59d1c4883d2d90bc39fe1aff60f59c9533a5f32597bc97cbca87b6f14ff`
- Mach-O UUID：`09AFE74E-3D5A-365F-8087-406710F17F59`
- 当前 EFI 种子直接包含编译好的 `AirportItlwm.kext`；源码重建步骤：

```sh
git clone https://github.com/laobamac/itlwm.git
git -C itlwm checkout 59cec91394af3e43fe3e84f5a94fcf8378666492
git -C itlwm apply /path/to/Lenovo-82NC-Hackintosh/patches/airportitlwm-wakefix-v2.patch
# 按 itlwm 的 Xcode 工程构建 AirportItlwm Sequoia scheme
```

## 验证

2026-12-18 当前启动中：

```text
WEXWCLWakeFix = early-reset-v2
WEXWCLWakeHold = No
WEXWCLWakeTrace = ...sleepOff...stopped...sleepOn...wakeEnable...resetBegin...scanHold...ready...resumeScan...scanStart...
```

Deep Idle 唤醒后能看到完整的 `resetBegin → ready → resumeScan → scanStart` 轨迹。仍然存在的上游限制：完整全频段扫描约 9 秒、`awdl0` 不可用、部分 CoreWLAN 查询失败。

若需回滚，只需把 `EFI/OC/Kexts/AirportItlwm.kext` 换回 PR #44 `bc35eda...` 或稳定版 `7204c69`，不要同时改 ACPI/GPU/其他 kext。

---

## English

**Date: December 17, 2026**
**Adapter: Intel AX201 CNVi `8086:A0F0` / `8086:0074`**

### Background

PR #44 (test merge `59cec91`) brought AX201 firmware API 77 and fixed long scans around boot, wake and Wi-Fi power changes, but fast Deep Idle wake still had a short race: IO80211 issued scan/join before the driver became ready, producing a burst of `Apple80211Scan Failed`; in bad cases Wi-Fi required a manual off/on.

### v2 change

Keep all PR #44 scan/firmware improvements and fix only the IO80211/WCL wake sequence:

1. **Native reset/ready ordering** — `DRIVER_RESET_BEGIN`: `ResetInterface(0)` then `DriverAvailable=1`; `DRIVER_READY`: clear the hold, `ResetInterface(1)`, `DriverAvailable=1`; `DRIVER_STOPPED`: clear the hold, `DriverAvailable=0`. Do not fake availability in `setPowerStateOn`.
2. **Earlier firmware init** — after `acknowledgeSetPowerState()`, if Wi-Fi is enabled and the interface is not running, call `enableAdapter()` immediately so `iwx_init()` starts the native reset/ready sequence.
3. **Explicit `wclWakeHold`** — while held, one scan/join request is saved and resumed after READY; concurrent requests still return busy.
4. **Diagnostics** — `WEXWCLWakeFix = early-reset-v2`, `WEXWCLWakeHold`, `WEXWCLWakeTrace`.

### Build and files

- Base: `laobamac/itlwm` PR #44 test merge `59cec91394af3e43fe3e84f5a94fcf8378666492`
- Patch: [`patches/airportitlwm-wakefix-v2.patch`](../patches/airportitlwm-wakefix-v2.patch)
- Binary SHA-256: `b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de`
- Info.plist SHA-256 (unchanged from PR #44): `4628e59d1c4883d2d90bc39fe1aff60f59c9533a5f32597bc97cbca87b6f14ff`
- Mach-O UUID: `09AFE74E-3D5A-365F-8087-406710F17F59`

The EFI seed now ships the compiled `AirportItlwm.kext` directly. To rebuild from source:

```sh
git clone https://github.com/laobamac/itlwm.git
git -C itlwm checkout 59cec91394af3e43fe3e84f5a94fcf8378666492
git -C itlwm apply /path/to/Lenovo-82NC-Hackintosh/patches/airportitlwm-wakefix-v2.patch
# Build the AirportItlwm Sequoia scheme with the itlwm Xcode project.
```

### Validation

The current boot on December 18 reports:

```text
WEXWCLWakeFix = early-reset-v2
WEXWCLWakeHold = No
WEXWCLWakeTrace = ...sleepOff...stopped...sleepOn...wakeEnable...resetBegin...scanHold...ready...resumeScan...scanStart...
```

Known upstream limits remain: full scans take about nine seconds, `awdl0` is unavailable and some CoreWLAN queries fail.

To roll back, replace only `EFI/OC/Kexts/AirportItlwm.kext` with PR #44 `bc35eda...` or stable `7204c69`; do not change ACPI, GPU or unrelated kexts at the same time.
