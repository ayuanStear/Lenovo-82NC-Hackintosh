# Tiger Lake eDP Doze → Wake Phase 2 链路训练重试

[简体中文](#简体中文) · [English](#english)

**日期：2026-12-18**
**组件：WhateverXe 0.9.0 · 82NC XeGuC（`EA173271-1A25-30E8-B167-C8A08B7CCC41`）**

## 简体中文

### 现象

显示器进入 Doze 后，个别首次 Wake 会出现黑屏或“按了几次都没反应”。日志中不是 `GPU hang` 或 `GPURestart`，而是显示恢复路径先失败、随后重试成功：

```text
FB0: power state transition Doze --> Wake
FB0: Complete modeset
Phase 2 of link training failed - notifying AGDC to take display offline
FB0: Hardware mode set failed, err = 0xe00002bc
```

随后 WindowServer 持续记录：

```text
Attempting to get capabilities when none exist
```

### 根因

- 第一次唤醒时，DPCD `0x202` 返回 `77 17 80 00 00 40`：lane 0 已完成，lane 1 的 channel equalization 未完成；驱动尝试提高 `0x103` drive setting 后仍失败。
- 约 0.1 秒后重新训练，DPCD 恢复为 `77 77 81 00 00 00`，说明链路本身可训练，不是硬件损坏或固定信号完整性问题。
- `AppleIntelFramebuffer::setFramebufferPowerState` 在内部 modeset 失败时仍返回成功；此时 AGDC 已收到 `TrainingError` 并把显示离线，CoreDisplay 随后查不到 capabilities。
- 因此问题属于 **Doze → Wake 的首次 Phase 2 link training 瞬态失败**，不是 XeGuC Scheduler 3、Metal、S0ix 或系统内存问题。

### 修复

1. `wrapTGLPortTraining` 检测到带面板唤醒令牌的内部 eDP 训练返回失败时，记录 `tglPanelWakeFailedThread`。
2. `wrapTGLPanelWakePower` 在同一次 `setFramebufferPowerState` 返回给 WindowServer/CoreDisplay 之前，执行一次完整的 `Doze → Wake` 重放：
   - `native(framebuffer, 1)`
   - `native(framebuffer, 2)`
3. 第二次训练完成后才清除 `tglPanelWakeThread` 并返回，避免 CoreDisplay 在失败状态下清空显示 capabilities。
4. 命中重试时发布诊断属性 `WEXTGLPanelWakeRetry`，字段为：

```text
{version, oldState, requestedState, firstResult, firstFailed,
 offResult, retryResult, retryFailed, retryCount, reserved}
```

正常第一次训练成功时不会触发重放，也不会产生该属性。

### 验证

- 修复前实机日志：2026-12-18 11:11:12 首次 Doze → Wake 出现 `Phase 2` 失败、`FB0: Hardware mode set failed` 和随后约 15 秒 CoreDisplay capabilities 错误；第二次训练 DPCD `0x202 = 77 77 81`。
- 新二进制：
  - Mach-O UUID：`EA173271-1A25-30E8-B167-C8A08B7CCC41`
  - SHA-256：`9b0fc895691dc964cf085811c5000cde99fb90c880c76009746e1cf591b90727`
- 2026-12-18 13:11:04 → 13:15:38 的 274 秒 AC 睡眠实际唤醒：
  - `WakeTime = 0.936s`
  - `TGLQuietTrainingCalls`: 启动后 1，唤醒后 2
  - 无 `Phase 2 of link training failed`、`FB0: Hardware mode set failed`、`Attempting to get capabilities when none exist`
  - 仅记录 1 条 `Flip called without enabling VBL`，窗口与内屏正常恢复
  - 因首次训练已成功，`WEXTGLPanelWakeRetry` 未出现，符合预期
- 回归测试覆盖：首次训练失败后在同一 power transition 内执行 `{2,1,2}`；正常唤醒只执行 `{2}`；非当前线程的失败标记不会误触发重试；Doze 路径仍正常 armed。

### 仍需观察

- 该失败是偶现竞态；还需多轮显示器 Doze/Wake 和三到五次整机睡眠来观察 `WEXTGLPanelWakeRetry` 是否命中并成功恢复。
- 本次修复不改变真正的 S0ix/PC10 驻留：当前仍为 `PC10=0%`、`SLP_S0=0`、`CNVI` blocker。
- 唤醒时仍可能偶现单条 `Flip called without enabling VBL`、`scanline not advancing` 或 AUX timeout，但当前未伴随 GPU hang、模式设置失败或显示 capabilities 丢失。

### 回滚

恢复上一版 `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext`（SHA-256 `8c1d72756c1771b48691822eb7ad311b9279ef4d55aa826f3f7541116e029557`，UUID `E4EA746D-8896-3671-83BF-6048718A30B1`），或切回 GitHub 提交 `d81b93b`。不要只删除现有 boot-arg；现有 `-wex-tgl-panel-wake-pll` 同时负责 PLL 配置，因此应整体替换 kext。

---

## English

**Date: December 18, 2026**
**Component: WhateverXe 0.9.0 · 82NC XeGuC (`EA173271-1A25-30E8-B167-C8A08B7CCC41`)**

### Symptom

After display Doze, the first Wake occasionally left the screen black or unresponsive. The logs did not show a GPU hang or GPURestart; instead the first display recovery failed and a later retrain succeeded:

```text
FB0: power state transition Doze --> Wake
FB0: Complete modeset
Phase 2 of link training failed - notifying AGDC to take display offline
FB0: Hardware mode set failed, err = 0xe00002bc
```

WindowServer then repeatedly logged:

```text
Attempting to get capabilities when none exist
```

### Root cause

- On the first wake, DPCD `0x202` returned `77 17 80 00 00 40`: lane 0 completed but lane 1 did not finish channel equalization. Raising `0x103` drive settings did not fix it.
- Roughly 0.1 seconds later, a fresh training attempt read `77 77 81 00 00 00`; the link is trainable, so this is not a hardware fault or a permanently marginal signal.
- `AppleIntelFramebuffer::setFramebufferPowerState` can return success even when its nested modeset failed. AGDC had already received `TrainingError` and taken the display offline, so CoreDisplay lost the display capabilities.
- This is a transient **Doze → Wake Phase 2 link-training failure**, not an XeGuC Scheduler 3, Metal, S0ix or memory issue.

### Fix

1. When `wrapTGLPortTraining` sees a failed internal eDP training with an active panel-wake token, it records `tglPanelWakeFailedThread`.
2. Before `setFramebufferPowerState` returns to WindowServer/CoreDisplay, `wrapTGLPanelWakePower` replays one complete `Doze → Wake` sequence inside the same power transition:
   - `native(framebuffer, 1)`
   - `native(framebuffer, 2)`
3. The wake thread is released only after that retry finishes, preventing CoreDisplay from retaining an offline capability state.
4. A retry publishes `WEXTGLPanelWakeRetry`:

```text
{version, oldState, requestedState, firstResult, firstFailed,
 offResult, retryResult, retryFailed, retryCount, reserved}
```

A normal first attempt does not replay and does not publish the property.

### Validation

- Before the fix, the reference machine at 11:11:12 on December 18 logged `Phase 2` failure, `FB0: Hardware mode set failed`, and about 15 seconds of CoreDisplay capability errors; the next training attempt read DPCD `0x202 = 77 77 81`.
- New binary:
  - Mach-O UUID `EA173271-1A25-30E8-B167-C8A08B7CCC41`
  - SHA-256 `9b0fc895691dc964cf085811c5000cde99fb90c880c76009746e1cf591b90727`
- The 274-second AC sleep from 13:11:04 to 13:15:38 on December 18 measured `WakeTime = 0.936s`, with `TGLQuietTrainingCalls` increasing from 1 at boot to 2 after wake. There were no `Phase 2 of link training failed`, `FB0: Hardware mode set failed` or `Attempting to get capabilities when none exist` entries. One `Flip called without enabling VBL` warning appeared, but the display recovered normally.
- `WEXTGLPanelWakeRetry` remained absent because the first wake attempt succeeded, as expected.
- The regression fixture verifies `{2,1,2}` replay when the first wake training fails, `{2}` only for a normal wake, thread-local failure ownership, and normal Doze arming.

### Remaining validation

- The failure is intermittent; repeated display Doze/Wake and three to five full-system sleep cycles should be used to check whether `WEXTGLPanelWakeRetry` appears and recovers successfully.
- Real S0ix/PC10 residency is unchanged: `PC10=0%`, `SLP_S0=0`, with `CNVI` still listed as the blocker.
- Single `Flip called without enabling VBL`, `scanline not advancing` or AUX-timeout entries can still appear without a GPU hang, modeset failure or lost display capabilities.

### Rollback

Restore the previous `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext` (SHA-256 `8c1d72756c1771b48691822eb7ad311b9279ef4d55aa826f3f7541116e029557`, UUID `E4EA746D-8896-3671-83BF-6048718A30B1`) or GitHub commit `d81b93b`. Do not remove only a boot argument: `-wex-tgl-panel-wake-pll` also owns the required PLL programming path.
