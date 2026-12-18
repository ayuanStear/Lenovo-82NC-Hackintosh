# Lenovo 82NC：Deep Idle 睡醒后 GPU Hang / 界面卡死修复

[简体中文](#简体中文) · [English](#english)

- 验证日期：2026-12-16
- 机器：Lenovo 82NC，i5-11320H，Intel Iris Xe `8086:9A49`
- 系统：macOS Sequoia 15.8.3（24H241）
- 相关组件：WhateverXe 0.9.0 82NC LegacyEDP、WhateverXe Graphics 0.4.6、S0ixStandby 0.5.20、OpenCore 1.0.8

> **2026-12-17/18 后续更新：** 本页保留 2026-12-16 的 BATFULL / AC RTC DarkWake 根因与验收记录。当前 EFI 还包含 S0ixStandby 0.10.6、`-s0ixlpssd3`、`-s0ixpwrbtnwake`、`SSDT-LIDWAKE`、AirportItlwm wakefix v2 和 XeGuC Scheduler 3；完整状态见 [输入/电源/LPSS 唤醒修复](s0ix-input-wake-fixes.md)、[Wi-Fi wakefix v2](wifi-wakefix-v2.md) 与 [XeGuC Scheduler 3 修复](xeguc-scheduler3-gpu-fix.md)。真正 S0ix 驻留仍未达标（`PC10=0%`、`SLP_S0=0`，`CNVI` 仍是 blocker）。

## 简体中文

### 现象

睡眠或显示熄屏后唤醒，系统一开始可能正常，但随后出现周期性卡顿、整个界面无法操作，最终产生 `Kernel_*.gpuRestart`、`WindowServer` 看门狗超时或内核 panic。修复前，2026-12-16 上午 09:44–09:55 有连续 GPU Reset，09:56 出现 WindowServer 看门狗超时；13:43–13:49 再次连续 Reset，14:08:35 在 `WhateverXe` / `AppleIntelTGLGraphics` 的 GPU 路径 panic，Panicked task 为 `WindowServer`。

### 根因

这不是内存、磁盘、CPU 性能或散热问题，而是 **AC 接近满电时的电池状态误判引发高频 DarkWake，反复恢复 Tiger Lake GPU/framebuffer 后触发 RCS Ring 死锁**。

`S0ixStandby` 在本机记录到：

```text
Battery full state = stuck: on AC, not charging, 3420/3479, FullyCharged No
```

EC 在接近满电时停止充电，剩余容量停在约 `3420/3479`，但 macOS 认为电池既未充满也不是正在充电，因而约每 4–5 分钟自动 DarkWake 一次。修复前一次长睡眠周期记录了 **33 次 DarkWake**。每次 DarkWake 都经历 Deep Idle 恢复；反复恢复后，Tiger Lake RCS Ring 停在 `WAIT_ON_SCANLINE` / `WAIT_ON_SEMAPHORE`，`WindowServer` 等不到 GPU 完成信号，界面失去响应并最终触发 watchdog 或 panic。

### 修复内容

公开模板和 `EFI/OC/config.plist` 现在包含以下三项，同时保持现有 WhateverXe 0.9.0 LegacyEDP、`-nopsr`、RenderWait、InputWake、Panel WakePLL 和 DC6/DC9 规避参数不变。

1. 启动参数加入 `-s0ixacnortc`：在 AC 供电的 Deep Idle 期间清除和阻断 RTC 维护唤醒；按键/触控板和电源键手动唤醒不受影响，电池供电不阻断。完整 `boot-args`：

   ```text
   ps2kbdonly=1 -allow3d -disablegfxfirmware -igfxdvmt -tgldmic
   -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -s0ixacnortc
   -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa
   -nopsr -wex-tgl-edp-legacy
   ```

2. 新增 [SSDT-BATFULL-82NC.aml](../EFI/OC/ACPI/SSDT-BATFULL-82NC.aml)（源码：[SSDT-BATFULL-82NC.dsl](../acpi/SSDT-BATFULL-82NC.dsl)）：包装 `\_SB.PC00.LPCB.H_EC.BAT1._BST`。仅当 macOS、AC 接入、电池既未充电也未放电、剩余容量在 `_BIF[0x02]` 上次满充容量的 3% 以内时，把剩余容量按满充容量返回，使 `SMCBatteryManager` 正确报告 `FullyCharged = Yes`。本机只有 `_BIF`，没有 `_BIX`；`_BIF[1]` 是设计容量（约 3950），`_BIF[0x02]` 才是上次满充容量（约 3479）。

3. `ACPI → Patch` 新增 DSDT 重命名，只对 BAT1 的 `_BST` 生效：

   | 字段 | 值 |
   | --- | --- |
   | Comment | `82NC BAT1 _BST -> XBST for SSDT-BATFULL` |
   | TableSignature / TableLength | `DSDT` / 329902 |
   | OemTableId | `CB-01\0\0\0` |
   | Find | `14 49 0A 5F 42 53 54 08` |
   | Replace | `14 49 0A 58 42 53 54 08` |
   | Count | 1 |

   该补丁依赖本机 BIOS 的 DSDT；修改过 BIOS 或用于其他 82NC 前，必须重新从自己的 DSDT 用 `find-bst.py` 生成唯一的 `_BST → XBST` 匹配。补丁未匹配时 SSDT 会因重复 `_BST` 不生效，不会单独造成损坏。

### 实机验证

2026-12-16 14:57 重启后，EFI 与日志确认：

- `-s0ixacnortc` 已加载，`AC RTC wake block = armed: PM1_EN at I/O 0x1802 (RTC_EN now clear)`。
- `SSDT 0x0000000045425000 000150 (v02 S0IX BATFULL)` 被 `AppleACPIPlatform` 加载。
- `S0ixStandby Battery full state = ok: on AC, fully charged`。
- `AppleSmartBattery`：`3479/3479`、`FullyCharged = Yes`、`IsCharging = No`、`ExternalConnected = Yes`。

两轮 AC 插电 Deep Idle：

| 轮次 | 入睡 | 唤醒 | 睡眠时长 | 期间 DarkWake | 唤醒耗时 | 结果 |
| --- | --- | --- | ---: | ---: | ---: | --- |
| 1 | 15:05:18 | 15:08:45 | 207 秒 | 0 | 0.815 秒 | `Sleep count = 1`，GPU reset 66 us，engines ready `0x3` |
| 2 | 15:15:09 | 15:22:01 | 412 秒（6 分 52 秒） | 0 | 0.833 秒 | `Sleep count = 2`，GPU reset 45 us，engines ready `0x3` |

两轮唤醒后均没有新增 `Kernel_*.gpuRestart`、WindowServer 看门狗或 panic 报告。第二轮的 6 分 52 秒已经跨过修复前约 4–5 分钟的自动 DarkWake 周期，期间没有发生 DarkWake。

### 适用范围与限制

- 本修复消除的是本机已复现的“AC 满电附近周期性 DarkWake → GPU 恢复循环 → GPU Hang/界面卡死”触发链。
- 它不改变 WhateverXe 的图形加速实现，也不修复 S0ix 实际驻留：`S0ixStandby` 仍记录 `SLP_S0 residency = 0 us`，CSE、CNVI 等仍可能是深层 S0ix blocker。
- 过夜、仅电池、合盖唤醒、多轮连续唤醒、外接屏和长时间高负载仍需要继续验证。
- `-s0ixacnortc` 只针对 AC 睡眠阻断 RTC 维护唤醒；如果依赖 AC 睡眠期间的定时 RTC 唤醒，需要自行评估该取舍。
- 该 SSDT 与 DSDT 补丁针对 Lenovo 82NC（本机 BIOS FJCN75WW）的 `\_SB.PC00.LPCB.H_EC.BAT1` 和 DSDT 布局，不可直接套用到其他机型。

### 在本机检查

```sh
python3 scripts/check-sleep-fix.py
```

脚本只读检查启动参数、S0ixStandby 状态、电池满电状态和本次启动后的 GPU/WindowServer 错误报告。退出码 0 表示全部匹配；1 表示存在未匹配项；2 表示信息不足。

---

## English

> **December 17–18 follow-up:** This page preserves the December 16 BATFULL / AC RTC DarkWake root cause and validation record. The current EFI also includes S0ixStandby 0.10.6, `-s0ixlpssd3`, `-s0ixpwrbtnwake`, `SSDT-LIDWAKE`, AirportItlwm wakefix v2 and XeGuC Scheduler 3; see [input/power/LPSS wake fixes](s0ix-input-wake-fixes.md#english), [Wi-Fi wakefix v2](wifi-wakefix-v2.md#english) and [XeGuC Scheduler 3 fixes](xeguc-scheduler3-gpu-fix.md#english). Real S0ix residency is still not achieved (`PC10=0%`, `SLP_S0=0`, `CNVI` remains the blocker).

### Symptom

After system sleep or display sleep, wake could appear normal briefly, then suffer periodic stutter, a completely unresponsive UI, `Kernel_*.gpuRestart` reports, WindowServer watchdog timeouts or a kernel panic. Before the fix on December 16, 2026, 09:44–09:55 produced repeated GPU resets, 09:56 produced a WindowServer watchdog timeout, 13:43–13:49 produced another reset cluster, and 14:08:35 panicked in the `WhateverXe` / `AppleIntelTGLGraphics` GPU path with `WindowServer` as the panicked task.

### Cause

This was not memory, disk, CPU performance or thermal pressure. **Near-full battery on AC was misreported as neither charging nor full, causing DarkWake every 4–5 minutes; repeated Tiger Lake GPU/framebuffer resume cycles then left the RCS Ring wedged.**

S0ixStandby recorded:

```text
Battery full state = stuck: on AC, not charging, 3420/3479, FullyCharged No
```

The EC stopped charging just short of full while macOS considered the battery neither charging nor full, so it issued automatic DarkWakes every 4–5 minutes. One pre-fix sleep cycle logged **33 DarkWakes**. Each wake resumed the Tiger Lake display/GPU path; eventually the RCS Ring stalled at `WAIT_ON_SCANLINE` / `WAIT_ON_SEMAPHORE`, WindowServer waited forever for GPU completion, and the UI froze or the watchdog panicked.

### Fix

The template and `EFI/OC/config.plist` now add the following while keeping the tested WhateverXe 0.9.0 LegacyEDP, `-nopsr`, RenderWait, InputWake, Panel WakePLL and DC6/DC9 arguments unchanged.

1. Add `-s0ixacnortc` to `boot-args` to clear/block RTC maintenance wakeups during AC Deep Idle. Manual power-button/HID wake is unaffected and battery mode is not blocked.

2. Add [SSDT-BATFULL-82NC.aml](../EFI/OC/ACPI/SSDT-BATFULL-82NC.aml) (source: [SSDT-BATFULL-82NC.dsl](../acpi/SSDT-BATFULL-82NC.dsl)): wrap `\_SB.PC00.LPCB.H_EC.BAT1._BST`. Under Darwin, when AC is connected, the battery is neither charging nor discharging and remaining capacity is within 3% of `_BIF[0x02]` (last full charge capacity), return the last full capacity as remaining so `SMCBatteryManager` reports `FullyCharged = Yes`. This 82NC has only `_BIF`, not `_BIX`; `_BIF[1]` is design capacity (~3950) while `_BIF[0x02]` is last full capacity (~3479).

3. Add a DSDT rename in `ACPI → Patch`, scoped to BAT1 `_BST`: `14 49 0A 5F 42 53 54 08` → `14 49 0A 58 42 53 54 08`, `DSDT`, length 329902, OEM table ID `CB-01\0\0\0`, count 1. The rename is tied to this BIOS DSDT; regenerate it from your own DSDT with `find-bst.py` before using the SSDT on a different BIOS or machine.

### Validation

After the 14:57 reboot on December 16, 2026:

- `-s0ixacnortc` was loaded and `AC RTC wake block` reported `armed: PM1_EN at I/O 0x1802 (RTC_EN now clear)`.
- `AppleACPIPlatform` loaded `SSDT ... (v02 S0IX BATFULL)`.
- S0ixStandby reported `Battery full state = ok: on AC, fully charged`.
- `AppleSmartBattery` reported `3479/3479`, `FullyCharged = Yes`, `IsCharging = No`, `ExternalConnected = Yes`.

Two AC Deep Idle cycles:

| Cycle | Sleep | Wake | Duration | DarkWakes during sleep | Wake time | Result |
| --- | --- | --- | ---: | ---: | ---: | --- |
| 1 | 15:05:18 | 15:08:45 | 207 s | 0 | 0.815 s | `Sleep count = 1`, GPU reset 66 us, engines ready `0x3` |
| 2 | 15:15:09 | 15:22:01 | 412 s (6m52s) | 0 | 0.833 s | `Sleep count = 2`, GPU reset 45 us, engines ready `0x3` |

Neither wake produced a new `Kernel_*.gpuRestart`, WindowServer watchdog or panic report. The 6m52s second sleep crossed the old 4–5 minute automatic DarkWake interval with zero DarkWakes.

### Scope and limits

- This removes the reproduced AC near-full periodic-DarkWake → repeated GPU resume → GPU Hang/UI freeze chain.
- It does not change WhateverXe acceleration or fix real S0ix residency: S0ixStandby still logs `SLP_S0 residency = 0 us`, and CSE/CNVI remain potential deep-sleep blockers.
- Overnight, battery-only, clamshell wake, repeated wake cycles, external displays and prolonged heavy loads still need further validation.
- `-s0ixacnortc` blocks RTC maintenance wakeups during AC sleep. If scheduled RTC wake on AC is required, evaluate that tradeoff.
- The SSDT and DSDT rename target the Lenovo 82NC reference BIOS (FJCN75WW) `\_SB.PC00.LPCB.H_EC.BAT1` DSDT layout; do not apply them blindly to another model.

Run `python3 scripts/check-sleep-fix.py` on the reference laptop for a read-only check of the boot argument, S0ixStandby state, battery-full state and post-boot GPU/WindowServer failure reports.
