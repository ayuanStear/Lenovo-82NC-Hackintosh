# Lenovo 82NC：AX201 / AirportItlwm 扫描与自动重连

[简体中文](#简体中文) · [English](#english)

基线测试日期：2026-12-01

当前更新：2026-12-17/18（wakefix v2）

适用系统：macOS Sequoia 15.8.3（24H241）

适用网卡：Intel AX201 CNVi，PCI `8086:A0F0`，子系统 `8086:0074`

当前配置：AirportItlwm PR #44，合并提交 `59cec91` + 本机 `wakefix v2` 补丁，固件 API 77

> [!NOTE]
> PR #44 不是稳定版发布，而是针对 AX201 开机、唤醒和 Wi-Fi 开关慢重连的测试修复。当前配置已在实机通过 Wi-Fi 开关、`airportd` 重载和睡眠唤醒验证；最终 Auto-Join 配置写入后的完整冷启动仍应作为单独测试记录。
>
> **2026-12-17 · 82NC wakefix v2**　当前 `AirportItlwm.kext` 在 PR #44 基础上增加 `WEXWCLWakeFix = early-reset-v2`、wake hold 与更早的 `enableAdapter()`，用于修复快速 Deep Idle 唤醒后 IO80211 在驱动 ready 前扫描失败的问题。二进制 SHA-256 为 `b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de`，补丁和完整说明见 [wakefix v2](wifi-wakefix-v2.md)。

## 简体中文

### 现象

旧版 AirportItlwm `7204c69` 会出现：

- Wi-Fi 菜单扫描 8–15 秒；
- 第一次扫描后立刻再次扫描返回 `Resource busy`；
- 开机后长时间停在“正在查找网络”；
- Wi-Fi 关闭再开启后约 60 秒才恢复；
- 睡眠唤醒后扫描失败，随后重复全频段扫描；
- 驱动已连接，但 `networksetup -getairportnetwork` 和部分 CoreWLAN 查询仍返回失败。

实机修复前记录：

```text
完整扫描：8.98s
立即再次扫描：NSPOSIXErrorDomain Code=16 "Resource busy"
Wi-Fi 关闭/开启到网络可用：约 60s
```

### 两个独立根因

#### 1. AirportItlwm 的扫描和恢复时序

旧驱动的 AX201 固件为 API 68。macOS 在开机或唤醒时会先发出自动加入扫描，但驱动尚未报告可用，扫描以 `-536870212` 或 `-536870184` 快速失败。旧固件和快速加入路径还可能在全频段扫描上等待 7–14 秒，接近 macOS 的加入超时。

PR #44 的改动包括：

- AX201 QuZ 固件从 API 68 升级到 API 77；
- 开机、唤醒和 Wi-Fi 开关后，驱动更早报告可用；
- 自动加入先扫描已知 BSS 的信道，而不是无条件进行全频段扫描；
- 修复扫描中止、固件重启和后续扫描请求之间的竞争；
- 恢复连接状态下的 Wi-Fi 省电。

2026-12-17 的 **wakefix v2** 在 PR #44 基础上进一步恢复原生 `DRIVER_RESET_BEGIN → DRIVER_READY → DRIVER_STOPPED` 顺序，在 `setPowerStateOn` 之后尽早调用 `enableAdapter()` 启动 `iwx_init()`，并在 reset/ready 间隙暂存一个 scan/join 请求，避免 IO80211 在驱动 ready 前发起扫描。

#### 2. 手机热点被 macOS 关闭自动加入

当前网络是 Android 手机热点时，系统配置可能包含：

```text
PersonalHotspot = True
AutoJoinDisabled = True
```

这时驱动本身已正常，日志也会明确显示：

```text
Known network profile is disabled
disabled=yes, ph=yes
```

因此开机后只会扫描，不会自动连接。手动点选后，PR #44 的关联阶段约 0.5 秒完成。

### 仓库中的驱动变更

当前 2026-12-17/18 配置：

- 基线源码：PR #44 测试合并 `59cec91`（`90d4c8e` + `7204c69`）
- 本地补丁：`patches/airportitlwm-wakefix-v2.patch`
- WakeFix 模式：`early-reset-v2`（显式 wake hold、原生 reset/ready 顺序、更早调用 `enableAdapter()`）
- 当前二进制 SHA-256：`b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de`
- Mach-O UUID：`09AFE74E-3D5A-365F-8087-406710F17F59`
- 运行时报告：`itlwm: 2.4.0_59cec91 fw: 77.563a6e92.0`
- 当前 EFI 种子直接包含 `EFI/OC/Kexts/AirportItlwm.kext`；`UPSTREAM.tsv` 不再包含 AirportItlwm Actions 产物，`complete-efi.py` 仍按 `active-files.sha256` 校验种子中的驱动文件
- 完整说明：[Wi-Fi wakefix v2](wifi-wakefix-v2.md)

2026-12-01 PR #44 基线（不含 wakefix v2）：

- CI run：<https://github.com/laobamac/itlwm/actions/runs/41943992320>
- 外层 Actions ZIP SHA-256：`62f0c2889466d6c9176e559adb7eaafff1437144b769e23cc98aa78eb7adb30a`
- PR #44 基线 Mach-O SHA-256：`bc35eda5579e83b087285a2e5a1c2b77839f9ce92e3c98f940d4aff259d3d80c`

### 自动加入修复

推荐通过系统设置操作，便于 iCloud 同步：

1. 打开“系统设置 → Wi-Fi → 详细信息”；
2. 选中当前手机热点；
3. 打开“自动加入”；
4. 如果该热点曾被关闭，先删除旧记录再重新连接，确认设置可保存；
5. 不要只改本地 CoreWLAN 缓存；重启后 iCloud 可能恢复旧值。

`iplum`/AirportItlwm 的网络列表同时建议清理长期未使用的保存网络。若只通过 CoreWLAN 修改临时配置，重启后可能被 iCloud 恢复；应使用系统 Wi-Fi 设置或 `networksetup -removepreferredwirelessnetwork` 删除。

手机热点本身建议设为 **仅 WPA2**。WPA2/WPA3 transition 虽然可以连接，但在 Intel AirportItlwm 上仍有兼容差异。

### 实机验证

2026-12-18 当前 wakefix v2 单轮 Deep Idle 验证：

```text
WEXWCLWakeFix = early-reset-v2
WEXWCLWakeHold = No
WEXWCLWakeTrace = ...sleepOff...stopped...sleepOn...wakeEnable...resetBegin...scanHold...ready...resumeScan...scanStart...
```

当前驱动完成了完整的 `resetBegin → ready → resumeScan → scanStart` 唤醒轨迹，Deep Idle 唤醒后 Wi-Fi 完成 sleep D3 → wake D0 restore OK。仍需继续做多轮睡眠、过夜、仅电池和合盖唤醒验证。

2026-12-01 PR #44 基线（不含 wakefix v2）验证：

```text
Wi-Fi 关闭/开启并重载 airportd：
  网络恢复：10.2s
  关联阶段：0.502s

睡眠唤醒：
  14:06:01 唤醒
  14:06:06.034 开始关联
  14:06:06.492 关联成功
  唤醒后约 5s 网络可用
```

同时确认：

- 驱动：`fw: 77.563a6e92.0`
- Wi-Fi 省电标志：`ItlwmPMFlags = 3`
- 已保存网络：14 个，等待 iCloud 同步后未回滚
- 当前网络自动加入：`disabled=0`
- 网关：0% 丢包，约 2–4 ms

该基线唤醒最初仍有 4 次很短的驱动未就绪扫描失败，但自动加入随即重试成功；这个竞态正是 wakefix v2 要修复的问题。

### 已知限制

1. 完整“扫描所有网络”仍可能约 9 秒；PR #44 + wakefix v2 优化的是自动加入、重连和唤醒时序，不改变连接状态下的全扫描驻留上限。
2. `itlwm_scanout=360` 可进一步压低连接状态下全扫描时间，但该补丁尚未进入当前构建。
3. `awdl0` 不存在仍是 AirportItlwm 的已知限制；AirDrop、接力、通用剪贴板等连续互通功能可能不可用。
4. PR #44 是测试分支，不是稳定版；当前发布种子直接携带 wakefix v2 二进制，源码重建使用 [wakefix v2 补丁](../patches/airportitlwm-wakefix-v2.patch)。
5. 部分 CoreWLAN / `networksetup` 查询在已连接时仍可能失败；多轮唤醒和长睡眠场景仍需继续观察。

### 核对命令

```sh
system_profiler SPAirPortDataType | grep -E 'Firmware Version|Status|Transmit Rate'
kmutil showloaded --list-only | grep AirportItlwm
networksetup -listpreferredwirelessnetworks en0
ioreg -l -w0 | grep -E 'IO80211DriverVersion|ItlwmPMFlags'
log show --last boot --style compact --predicate 'process == "airportd" AND (eventMessage CONTAINS "Will associate" OR eventMessage CONTAINS "Join SUCCEEDED" OR eventMessage CONTAINS "Scan FAILED" OR eventMessage CONTAINS "disabled=yes")'
```

### 回滚

只回滚驱动时：

1. 保留当前 EFI 的 `config.plist` 和 ACPI；
2. 将 `AirportItlwm.kext` 替换回稳定版 `7204c69`；
3. 重启，确认 `fw: 68` 和网络连接正常；
4. 如果同时回退自动加入配置，重新打开手机热点的“自动加入”，不要只恢复旧 plist。

旧版驱动来源：

<https://github.com/laobamac/itlwm/releases/download/v2.4.0-alpha/AirportItlwm-Sequoia-v2.4.0-RELEASE-alpha-7204c69.zip>

---

## English

### Symptoms

With AirportItlwm `7204c69` on this AX201:

- Wi-Fi scans take roughly 8–15 seconds;
- an immediate second scan returns `Resource busy`;
- boot can remain in “searching for networks” for a long time;
- Wi-Fi off/on can take about 60 seconds to reconnect;
- wake produces a burst of failed scans followed by repeated full scans;
- some CoreWLAN and `networksetup` queries fail even while traffic works.

Observed before the driver change:

```text
full scan: 8.98s
immediate second scan: NSPOSIXErrorDomain Code=16 "Resource busy"
Wi-Fi off/on until usable: about 60s
```

### Two independent causes

#### 1. AirportItlwm scan and recovery timing

The old AX201 firmware was API 68. macOS issued auto-join scans before the driver reported itself available, so they failed immediately with `-536870212` or `-536870184`. The old fast-join path could also fall back to a 7–14 second full scan, close to macOS's join timeout.

PR #44 adds:

- AX201 QuZ firmware API 77;
- earlier driver availability around boot, wake and Wi-Fi power changes;
- known-BSS channel scans before a full scan;
- fixes for scan-abort, firmware-restart and pending-scan races;
- connected-state Wi-Fi power management.

**Wakefix v2** (December 17, 2026) builds on PR #44 by restoring native `DRIVER_RESET_BEGIN → DRIVER_READY → DRIVER_STOPPED` ordering, starting `iwx_init()` earlier via `enableAdapter()` after `setPowerStateOn`, and holding one scan/join request until READY so IO80211 cannot scan before the driver is available.

#### 2. macOS auto-join disabled for the personal hotspot

A phone hotspot can be stored as:

```text
PersonalHotspot = True
AutoJoinDisabled = True
```

The log then shows:

```text
Known network profile is disabled
disabled=yes, ph=yes
```

The driver can be working correctly while macOS never attempts the join. After manual selection, the PR #44 association phase completed in about 0.5 seconds.

### Driver revision in this repository

Current December 17–18, 2026 configuration:

- Baseline source: PR #44 test merge `59cec91` (`90d4c8e` + `7204c69`)
- Local patch: `patches/airportitlwm-wakefix-v2.patch`
- WakeFix mode: `early-reset-v2` (explicit wake hold, native reset/ready order, earlier `enableAdapter()`)
- Current binary SHA-256: `b64a133a8934cde976e5a403fea33f3d367513b946d494913ecc6fdbd6fc39de`
- Mach-O UUID: `09AFE74E-3D5A-365F-8087-406710F17F59`
- Runtime report: `itlwm: 2.4.0_59cec91 fw: 77.563a6e92.0`
- The EFI seed ships `EFI/OC/Kexts/AirportItlwm.kext` directly; `UPSTREAM.tsv` no longer contains the AirportItlwm Actions artifact, while `complete-efi.py` still verifies the seeded file through `active-files.sha256`
- Full notes: [Wi-Fi wakefix v2](wifi-wakefix-v2.md#english)

December 1, 2026 PR #44 baseline (without wakefix v2):

- CI run: <https://github.com/laobamac/itlwm/actions/runs/41943992320>
- Outer Actions ZIP SHA-256: `62f0c2889466d6c9176e559adb7eaafff1437144b769e23cc98aa78eb7adb30a`
- PR #44 baseline Mach-O SHA-256: `bc35eda5579e83b087285a2e5a1c2b77839f9ce92e3c98f940d4aff259d3d80c`

### Fix auto-join through macOS

Prefer System Settings so the change synchronizes with iCloud:

1. Open System Settings → Wi-Fi → Details;
2. select the phone hotspot;
3. turn on Auto-Join;
4. if a stale record was disabled, forget and rejoin it, then confirm the setting persists;
5. do not rely only on a temporary CoreWLAN cache change; iCloud can restore the old value after reboot.

Remove long-unused saved networks through the Wi-Fi settings panel or `networksetup -removepreferredwirelessnetwork`. The latter is more persistent than a temporary CoreWLAN configuration commit.

Set the phone hotspot to **WPA2 only** when possible. WPA2/WPA3 transition mode remains less compatible with Intel AirportItlwm.

### Validation

Current December 18 wakefix v2 Deep Idle result:

```text
WEXWCLWakeFix = early-reset-v2
WEXWCLWakeHold = No
WEXWCLWakeTrace = ...sleepOff...stopped...sleepOn...wakeEnable...resetBegin...scanHold...ready...resumeScan...scanStart...
```

The current driver completed the full `resetBegin → ready → resumeScan → scanStart` wake trace, and Wi-Fi reported sleep D3 → wake D0 restore OK after Deep Idle. Repeated sleep, overnight, battery-only and clamshell wake tests remain pending.

December 1, 2026 PR #44 baseline validation (without wakefix v2):

```text
Wi-Fi off/on after airportd reload:
  network usable: 10.2s
  association: 0.502s

sleep/wake:
  wake: 14:06:01
  association begins: 14:06:06.034
  association succeeds: 14:06:06.492
  network usable: about 5s after wake
```

Also verified:

- firmware `77.563a6e92.0`;
- `ItlwmPMFlags = 3`;
- 14 saved networks remained after iCloud synchronization;
- current network `disabled=0`;
- gateway 0% loss at about 2–4 ms.

That baseline still produced four short failed scans immediately after wake before auto-join retried; this is the race addressed by wakefix v2.

### Limitations

1. A full scan can still take about 9 seconds. PR #44 + wakefix v2 improve auto-join, reconnect and wake timing, not the connected full-scan dwell cap.
2. `itlwm_scanout=360` remains a separate, unmerged experiment.
3. `awdl0` is still missing; AirDrop, Continuity and Universal Clipboard may not work.
4. PR #44 is an experimental branch, not a stable release. The seed ships the wakefix v2 binary directly; source rebuilds use the [wakefix v2 patch](../patches/airportitlwm-wakefix-v2.patch).
5. Some CoreWLAN / `networksetup` queries may still fail while connected. Repeated wake and long-sleep scenarios still need observation.

### Checks

```sh
system_profiler SPAirPortDataType | grep -E 'Firmware Version|Status|Transmit Rate'
kmutil showloaded --list-only | grep AirportItlwm
networksetup -listpreferredwirelessnetworks en0
ioreg -l -w0 | grep -E 'IO80211DriverVersion|ItlwmPMFlags'
log show --last boot --style compact --predicate 'process == "airportd" AND (eventMessage CONTAINS "Will associate" OR eventMessage CONTAINS "Join SUCCEEDED" OR eventMessage CONTAINS "Scan FAILED" OR eventMessage CONTAINS "disabled=yes")'
```

### Rollback

1. Keep the current `config.plist` and ACPI set.
2. Replace only `AirportItlwm.kext` with the stable `7204c69` build.
3. Reboot and verify `fw: 68` and normal connectivity.
4. Re-enable Auto-Join if the hotspot profile was also changed.

Stable archive:

<https://github.com/laobamac/itlwm/releases/download/v2.4.0-alpha/AirportItlwm-Sequoia-v2.4.0-RELEASE-alpha-7204c69.zip>
