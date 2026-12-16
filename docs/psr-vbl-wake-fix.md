# Lenovo 82NC：PSR / VBL 熄屏唤醒卡屏修复

[简体中文](#简体中文) · [English](#english)

测试日期：2026-12-01

适用机器：Lenovo 82NC，Intel Iris Xe `8086:9A49` revision `03`

适用系统：macOS Sequoia 15.8.3（24H241）

**历史验证**　2026 年 12 月 1 日的 0.8.6 构建启用 `-nopsr` 后，在一轮熄屏恢复测试中未出现持续 VBL 超时或 GPU 重置。

## 简体中文

> **使用 0.9.0 的读者**　本文记录 0.8.6 熄屏后画面卡住的调查。若是开机进入 macOS 时内屏不亮，请先看 [0.9.0 内屏链路训练说明](whateverxe-0.9.0-edp.md)。12 月 16 日实机启动验证使用 `-nopsr` 和 `-wex-tgl-edp-legacy`，未开启 `-wex-tgl-s0-csb-resync`。新版仍需单独测试熄屏恢复与整机睡眠唤醒。

### 现象

画面在“熄屏再亮屏”后可能卡住。相关日志顺序通常为：

```text
FB0: Flip called without enabling VBL
FB0: Wait for VBL timed out
Wait for vblank did not wait for frame change startFrame = N --> endFrame = N
scanline not advancing
```

如果持续发生，WindowServer 的提交会停在扫描线等待，随后出现 GPU 重置。历史报告的典型现场为：

```text
LastContextSwitchReason: ELEMENT_SWITCH | WAIT_ON_SCANLINE
```

这说明 RCS 已经没有可执行的命令，但某个渲染上下文仍在等显示侧的扫描线/VBL 事件。

### 根因判断

这台机器在冷启动后、首次整机睡眠之前也记录过 VBL 超时。

AppleIntelTGLGraphicsFramebuffer 支持 PSR（Panel Self Refresh）。PSR 激活时，面板使用自身刷新，pipe 的 frame counter 可以停止推进；而 macOS 的 `hwWaitForVBlank` 路径仍可能在等待 frame counter 变化。

因此当前最符合证据的解释是：

1. PSR 使 pipe A 的帧计数暂停；
2. flip 或 WindowServer 提交等待 scanline / VBL；
3. PSR 退出与等待路径发生竞态，事件没有及时到达；
4. 上下文停在 `WAIT_ON_SCANLINE`，最终发展为卡屏或 GPU 重置。

### 修复

历史测试在 0.8.6 原有启动参数末尾追加了这一项。当前配置已经包含它。

```text
-nopsr
```

以下完整参数用于复现 12 月 1 日的测试。新安装请使用 [EFI 清单](efi-inventory.md) 中与当前驱动配套的配置。

```text
ps2kbdonly=1 -allow3d -disablegfxfirmware -igfxdvmt -tgldmic -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -wex-tgl-s0-csb-resync -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa -nopsr
```

`-nopsr` 是 AppleIntelTGLGraphicsFramebuffer 自带参数。它关闭 PSR，但不会关闭背光、eDP 链路、显示 pipe 或 Metal。

0.8.6 测试版和当前 0.9.0 兼容版都保留了 Tiger Lake `Wa_1409804808`。它在 `ROW_CHICKEN2 (0xE4F4)` 的掩码写入中加入 `GEN12_PUSH_CONST_DEREF_HOLD_DIS` bit 8，用于渲染上下文恢复。本次熄屏复测针对的是 `-nopsr`。

### 实机验证

2026 年 12 月 1 日，原机使用当时的 0.8.6 配置完成了以下测试。

- 启动参数确认包含 `-nopsr`；
- 13:44:35 主动熄屏；
- 13:44:43 重新亮屏；
- 亮屏后连续观察 14 分 36 秒；
- 新增 `Wait for VBL timed out`：0；
- 新增 `GPUProgress` / `hardware error`：0；
- 新增 `Kernel_*.gpuRestart`：0；
- 熄屏时记录 1 条 `scanline not advancing`，唤醒时记录 1 条 `Flip called without enabling VBL`，但没有形成连续超时。

本次测试已经跨过旧配置中亮屏约 13 分钟后开始 GPU 重置的时间点。结论是：在“内屏熄屏/亮屏”这一原始触发场景中，`-nopsr` 有效。

### 未验证范围

- 完整整机睡眠/唤醒；
- 多轮过夜睡眠、电池供电睡眠、合盖唤醒；
- 更长时间的 Metal / UI 稳定性；
- 关闭 PSR 后的功耗变化。

单次通过不等于所有 GPU hang 都已解决。此次修复针对的是已观察到的 PSR / VBL / `WAIT_ON_SCANLINE` 链路。

### 核对命令

```sh
sysctl -n kern.bootargs | grep -- '-nopsr'
ioreg -l -w0 | grep -E 'TGLPushConstantHoldWorkaroundReady|TGLAcceleratorAdmissionReady'
system_profiler SPDisplaysDataType | grep -E 'Metal Support|Resolution|Online'
log show --last 20m --style compact --predicate 'process == "kernel" AND (eventMessage CONTAINS "Wait for VBL timed out" OR eventMessage CONTAINS "scanline not advancing" OR eventMessage CONTAINS "Flip called without enabling VBL")'
ls -lt /Library/Logs/DiagnosticReports | grep 'Kernel_.*gpuRestart' | head
```

### 回滚

仅回退 PSR 实验时，保留当前 eDP 参数与驱动。

1. 从 `config.plist` 的 `boot-args` 中删除 `-nopsr`；
2. 保留原来的 WhateverXe 二进制；
3. 重启后确认内屏和 Metal 正常。

如果出现黑屏或显示异常，恢复写入前的完整 `config.plist` 备份。不要同时替换 kext、ACPI 或其他 OpenCore 设置。

### 历史文件哈希

以下记录对应 2026 年 12 月 1 日的提交 `aaee389`。校验当前版本时请使用 [SHA256SUMS.txt](../SHA256SUMS.txt)。

```text
WhateverXe binary:
79985c106048bcf8dbcc2928f8aa40276ee1e332aba98b8c632a6110ede725c9

Repository sanitized EFI config:
481cd624840628025908c9ce2ebfabc1b80d0b7607924bf9ed8191839bf97bc4
```

---

## English

> **For 0.9.0 users**　This page records a display-wake freeze on the December 1 build of 0.8.6. If the panel goes dark during macOS startup, see the [0.9.0 eDP link training notes](whateverxe-0.9.0-edp.md). The December 16 boot test used `-nopsr` and `-wex-tgl-edp-legacy` with `-wex-tgl-s0-csb-resync` off. Display wake and full-system sleep still need separate tests on 0.9.0.

### Symptom

The internal display can freeze after display sleep and wake. The usual sequence is:

```text
FB0: Flip called without enabling VBL
FB0: Wait for VBL timed out
Wait for vblank did not wait for frame change startFrame = N --> endFrame = N
scanline not advancing
```

A sustained failure leaves WindowServer waiting on scanline progress and can progress to a GPU reset. Historical reports identify:

```text
LastContextSwitchReason: ELEMENT_SWITCH | WAIT_ON_SCANLINE
```

The RCS ring is already idle, but a render context is still waiting for a display scanline/VBL event.

### Root cause assessment

The reference machine also logged VBL timeouts after a cold boot, before the first full-system sleep.

AppleIntelTGLGraphicsFramebuffer supports Panel Self Refresh (PSR). While PSR is active, the panel refreshes from its own buffer and the pipe frame counter can stop advancing. Apple's `hwWaitForVBlank` path can still wait for a frame-counter change.

The evidence therefore points to this chain:

1. PSR pauses the pipe-A frame counter;
2. a flip or WindowServer submission waits for scanline/VBL progress;
3. the PSR-exit and wait paths race, so the event is missed;
4. a context remains in `WAIT_ON_SCANLINE`, producing the freeze or GPU reset.

### Fix

The 0.8.6 test added the following argument. The current configuration already includes it.

```text
-nopsr
```

The following string reproduces the December 1 test. For a new installation, use the current settings in the [EFI inventory](efi-inventory.md#english).

```text
ps2kbdonly=1 -allow3d -disablegfxfirmware -igfxdvmt -tgldmic -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -wex-tgl-s0-csb-resync -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa -nopsr
```

`-nopsr` is a native AppleIntelTGLGraphicsFramebuffer option. It disables PSR without disabling the backlight, eDP link, display pipe or Metal.

The tested 0.8.6 build and the current 0.9.0 build both include Tiger Lake `Wa_1409804808`. It adds bit 8 (`GEN12_PUSH_CONST_DEREF_HOLD_DIS`) to the masked `ROW_CHICKEN2 (0xE4F4)` write during render context restoration. The display-wake test focused on `-nopsr`.

### Hardware validation

The reference machine ran the following test on 2026-12-01 with the 0.8.6 configuration.

- boot arguments contained `-nopsr`;
- display was turned off at 13:44:35;
- display was turned on at 13:44:43;
- the system was observed for 14 minutes 36 seconds after wake;
- new `Wait for VBL timed out`: 0;
- new `GPUProgress` / `hardware error`: 0;
- new `Kernel_*.gpuRestart`: 0;
- one `scanline not advancing` was logged at display-off and one `Flip called without enabling VBL` at wake, but they did not cascade.

This test crossed the point at which the older configuration began producing GPU resets, about 13 minutes after wake. `-nopsr` is effective for the tested display-off/on scenario.

### Not yet validated

- full-system sleep and wake;
- repeated overnight, battery-only and lid-close sleep;
- longer Metal/UI stability;
- power-consumption impact from disabling PSR.

One passing run does not prove that every GPU hang is solved. This change addresses the observed PSR / VBL / `WAIT_ON_SCANLINE` path.

### Verification

```sh
sysctl -n kern.bootargs | grep -- '-nopsr'
ioreg -l -w0 | grep -E 'TGLPushConstantHoldWorkaroundReady|TGLAcceleratorAdmissionReady'
system_profiler SPDisplaysDataType | grep -E 'Metal Support|Resolution|Online'
log show --last 20m --style compact --predicate 'process == "kernel" AND (eventMessage CONTAINS "Wait for VBL timed out" OR eventMessage CONTAINS "scanline not advancing" OR eventMessage CONTAINS "Flip called without enabling VBL")'
ls -lt /Library/Logs/DiagnosticReports | grep 'Kernel_.*gpuRestart' | head
```

### Rollback

To revert only the PSR experiment, keep the eDP settings and driver in place.

1. remove `-nopsr` from `boot-args` in `config.plist`;
2. keep the current WhateverXe binary;
3. reboot and confirm the internal display and Metal still work.

If the display does not light up, restore the complete `config.plist` backup taken before the change. Do not replace the kext, ACPI files or other OpenCore settings at the same time.

The [historical hashes](#历史文件哈希) above refer to commit `aaee389`. Check the current distribution against [SHA256SUMS.txt](../SHA256SUMS.txt).
