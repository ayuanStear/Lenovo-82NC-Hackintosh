# XeGuC 0.2.0 · GuC 70 · Scheduler 3 修复记录

[简体中文](#简体中文) · [English](#english)

## 简体中文

**日期：2026-12-18**
**状态：已写入 EFI 并在联想 82NC 实机重启；短时观察通过，长期稳定性和重 Compute 仍待验证。**

### 症状与根因

此前“页面很卡、闪屏、整个 UI 冻结”的日志不是普通 UI 或睡眠显示问题，而是 Tiger Lake 核显 `8086:9A49` 的 RCS GPU hang：

```text
IOAccelEventMachineFast2::checkGPUProgress() - Signaling hardware error
GPURestartEnqueued
GPU hang:
RCS Ring is: busy - in a batch buffer <-- Appears hung
WindowServer (Metal) ... Internal Error (00000813:Internal Error)
WindowServer ... regained readiness after 8.0–9.0s
```

RCS 卡在 batch / `PIPE_CONTROL`，CCS、BCS、VCS 等其余引擎为空闲；Metal 命令缓冲被中止，WindowServer 等待 GPU reset 恢复约 8–9 秒，期间就是冻结、卡顿与闪屏。

原配置使用 `-disablegfxfirmware` 强制 Apple Host Scheduler。之前实验性的：

```text
-wex-tgl-gpurec
-wex-tgl-stampfix
```

只改善了“挂起后的恢复路径”，没有消除首次 RCS hang。

### 当前修复

当前模板改为 firmware scheduler 路线：

1. 安装 [XeGuC 0.2.0](https://github.com/rodgod-rr/XeGuC/releases/tag/v0.2.0)，由 `XeGuCFirmware 0.1.0` 提供 Intel `tgl_guc_70.bin`（70.49.5）。
2. `XeGuC` 在运行时替换 Apple 驱动的内置 GuC 33，并启用 Scheduler 3（`IGGuC`）。
3. WhateverXe 升级为支持 XeGuC 的 82NC 定制构建，仍保留：
   - 原生 eDP rate 与 `-wex-tgl-edp-legacy`
   - Panel WakePLL、InputWake、RenderWait、CSB12
   - POSH 关闭与上下文修复
   - `Wa_1409804808` / TGL Push Constant Hold 修复
4. 当前完整启动参数：

```text
ps2kbdonly=1 -allow3d -igfxdvmt -tgldmic -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -s0ixtpmidle -s0ixacnortc -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa -nopsr -wex-tgl-edp-legacy -s0ixlpssd3 -wex-tgl-no-posh -s0ixpwrbtnwake -s0ixd3 -wex-g15-kbdwake-off -xeguc-modo3 -xeguc-nogucrc -xeguc-prio
```

与 XeGuC 路线冲突的参数已移除：

```text
-disablegfxfirmware
-wex-tgl-gpurec
-wex-tgl-stampfix
```

`-wex-g15-kbdwake-off` 用来关闭 G15 支持层自带的 ACPI 键盘/触控板唤醒钩子，避免与 82NC 已验证的 `-wex-inputwake` 重复路由 `AppleACPIPlatform` 的睡眠方法。

5. `Kernel → Add` 顺序为：

```text
Lilu.kext
AMFIAnchor.kext
AMFIAnchorInjector.kext
WhateverXe-0.9.0-82NC-XeGuC-20261218.kext
XeGuC.kext
XeGuCFirmware.kext
```

### 磁盘与来源

本次没有修改 macOS 系统侧的 `AppleIntelTGLGraphics.kext`、`AppleIntelTGLGraphicsFramebuffer.kext` 或 `/Library/GPUBundles` 文件；当前本机仍为 WhateverXe Graphics 0.4.6 的 `AppleIntelTGLGraphics 16.0.32`。XeGuC 对固定偏移逐字节校验后再在内存中打补丁，本机所有校验位点均已匹配。

- WhateverXe 二进制约：`9b0fc895691dc964cf085811c5000cde99fb90c880c76009746e1cf591b90727`
- XeGuC 0.2.0：`8ed854d2c1164eb2147223adf08ed7c4e41008f6be55b817c5d352761c840636`
- XeGuCFirmware 0.1.0：`81bdc2b493d7537d713d8cc5c5b64c61090f5f91b7ca64b6901f3e742b496ac5`
- 上游对 AppleIntelTGLGraphics 的补丁条件在本机 16.0.32 上逐字节核对通过
- XeGuC 发布 ZIP 的 SHA-256 由 `UPSTREAM.tsv` 固定为 `b56670a62196298cdc6e9b933b84a42b960909e04d5d89c6b90a84b51f502b2e`

### 2026-12-18 实机观察

2026-12-18 10:29:43 重启后，截至约 10:53：

- `XeGuC = "Swapped70 70.49.5 (wait 0 ms)"`
- `G15Sched4 = "Requested3"`
- `G15Guc70 = "External"`
- `G15XeGuCSeen = Yes`
- `TGLPOSHOff = Yes`
- `TGLPOSHRepairReady = Yes`
- 调度提交约 56 万次；GuC liveness check 2719 次，`not-ready = 0`
- `G15M3Vigia`：8670 次扫描，`stalls = 0`
- `G15Guc70E7`：`CAT = 0`、`CONTEXT_RESET = 0`、`ENGINE_FAILURE = 0`、`stamp_timeouts = 0`
- 本次启动日志中 `GPU hang / GPURestart / Metal 00000813 / WindowServer watchdog = 0`
- 10:38:31 进入一次 Deep Idle，10:38:48 唤醒，`WakeTime = 0.965s`，无新增 GPU Restart。`G15Guc70E7` 记录 2 次 XeGuC 内部完整恢复，最后一次触发原因为 `7`（唤醒时 GuC 尚未 READY）；恢复完成后 GuC 状态 `0x8002f0ec`，系统未卡死、无 WindowServer watchdog

运行以下只读脚本核对当前启动：

```sh
python3 scripts/check-xeguc.py
python3 scripts/check-display.py
python3 scripts/check-sleep-fix.py
```

### 仍待观察

- 长时间运行、多轮睡眠/唤醒、过夜、仅电池和合盖场景仍需继续观察。
- 本次启动仍见到显示电源路径的少量 `Wait for VBL timed out`、`scanline not advancing`、`AUX timeout` 和 `Flip called without enabling VBL`；它们没有伴随 GPU hang / GPURestart，但可能造成短暂显示异常，需要继续复测。
- 未安装 WhateverXe Graphics G15 Metal ad-hoc 补丁。该层会重签名 `/Library/GPUBundles` 内 bundle，而本机使用 AMFIAnchor 信任固定 CA；直接 ad-hoc 签名可能导致图形 bundle 无法加载。若重 Compute / Preview 仍触发 CAT，可另行处理签名兼容方案。
- `-nopsr`、`-wex-tgl-panel-wake-pll`、`-wex-tgl-edp-legacy`、`-wex-inputwake` 等 82NC 既有修复仍保留。

### 回滚

1. 从 EFI `OC/Backups` 或版本历史中恢复升级前的 `config.plist`。旧配置包含 `-disablegfxfirmware`，并且 `Kernel → Add` 仍指向旧的 82NC Legacy eDP WhateverXe。
2. 保留旧的 WhateverXe 包在 `EFI/OC/Kexts`；旧配置不引用 `XeGuC.kext` 和 `XeGuCFirmware.kext` 时，它们不会加载。
3. 若只测试 XeGuC 开关，始终保持 `-disablegfxfirmware`、`-wex-tgl-gpurec`、`-wex-tgl-stampfix` 与 XeGuC 互斥。

---

## English

**Date: December 18, 2026**
**Status: written to EFI and booted on the Lenovo 82NC; short observation passed, long-term and heavy-compute validation remain.**

### Symptom and root cause

The previous page stutter, flicker and full UI freezes were not plain UI or display-power problems. They were Tiger Lake `8086:9A49` RCS GPU hangs:

```text
IOAccelEventMachineFast2::checkGPUProgress() - Signaling hardware error
GPURestartEnqueued
GPU hang:
RCS Ring is: busy - in a batch buffer <-- Appears hung
WindowServer (Metal) ... Internal Error (00000813:Internal Error)
WindowServer ... regained readiness after 8.0–9.0s
```

The RCS stopped in a batch/`PIPE_CONTROL` while CCS, BCS and VCS were idle. Metal command buffers were aborted and WindowServer waited 8–9 seconds for GPU recovery, which appeared as freezes, stutter and flicker.

The old profile forced Apple's Host Scheduler with `-disablegfxfirmware`. The experimental `-wex-tgl-gpurec` and `-wex-tgl-stampfix` options improved recovery after a hang but did not prevent the first RCS hang.

### Current fix

The profile now uses the firmware scheduler path:

1. Install [XeGuC 0.2.0](https://github.com/rodgod-rr/XeGuC/releases/tag/v0.2.0) and `XeGuCFirmware 0.1.0`, which carries Intel `tgl_guc_70.bin` 70.49.5.
2. XeGuC replaces Apple's embedded GuC 33 at runtime and enables Scheduler 3 (`IGGuC`).
3. WhateverXe is updated to the XeGuC-capable 82NC build while keeping native eDP rate programming, Panel WakePLL, InputWake, RenderWait, CSB12, POSH repair and `Wa_1409804808`.
4. Complete boot arguments:

```text
ps2kbdonly=1 -allow3d -igfxdvmt -tgldmic -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -s0ixtpmidle -s0ixacnortc -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa -nopsr -wex-tgl-edp-legacy -s0ixlpssd3 -wex-tgl-no-posh -s0ixpwrbtnwake -s0ixd3 -wex-g15-kbdwake-off -xeguc-modo3 -xeguc-nogucrc -xeguc-prio
```

Removed because they conflict with XeGuC:

```text
-disablegfxfirmware
-wex-tgl-gpurec
-wex-tgl-stampfix
```

`-wex-g15-kbdwake-off` disables the G15 layer's ACPI keyboard/touchpad wake hook so it does not duplicate the already-tested 82NC `-wex-inputwake` route on `AppleACPIPlatform`.

5. `Kernel → Add` order:

```text
Lilu.kext
AMFIAnchor.kext
AMFIAnchorInjector.kext
WhateverXe-0.9.0-82NC-XeGuC-20261218.kext
XeGuC.kext
XeGuCFirmware.kext
```

### Provenance and files

This change does not modify the macOS-side `AppleIntelTGLGraphics.kext`, `AppleIntelTGLGraphicsFramebuffer.kext` or `/Library/GPUBundles` files. The reference machine keeps WhateverXe Graphics 0.4.6 `AppleIntelTGLGraphics 16.0.32`. XeGuC checks every fixed offset byte-for-byte before patching in memory; every site matched on this machine.

- WhateverXe binary SHA-256: `9b0fc895691dc964cf085811c5000cde99fb90c880c76009746e1cf591b90727`
- XeGuC 0.2.0 SHA-256: `8ed854d2c1164eb2147223adf08ed7c4e41008f6be55b817c5d352761c840636`
- XeGuCFirmware 0.1.0 SHA-256: `81bdc2b493d7537d713d8cc5c5b64c61090f5f91b7ca64b6901f3e742b496ac5`
- Upstream XeGuC ZIP SHA-256 pinned in `UPSTREAM.tsv`: `b56670a62196298cdc6e9b933b84a42b960909e04d5d89c6b90a84b51f502b2e`

### Reference boot observation (December 18, 2026)

After the 10:29:43 reboot, through about 10:53:

- `XeGuC = "Swapped70 70.49.5 (wait 0 ms)"`
- `G15Sched4 = "Requested3"`
- `G15Guc70 = "External"`
- `G15XeGuCSeen = Yes`
- `TGLPOSHOff = Yes`
- `TGLPOSHRepairReady = Yes`
- roughly 560k scheduler submissions; 2,719 GuC liveness checks with `not-ready = 0`
- `G15M3Vigia`: 8,670 scans, `stalls = 0`
- `G15Guc70E7`: `CAT = 0`, `CONTEXT_RESET = 0`, `ENGINE_FAILURE = 0`, `stamp_timeouts = 0`
- zero `GPU hang / GPURestart / Metal 00000813 / WindowServer watchdog` entries in the boot log
- one Deep Idle cycle 10:38:31 → 10:38:48, `WakeTime = 0.965s`, no new `gpuRestart`; `G15Guc70E7` recorded two internal XeGuC full recoveries with last trigger `7` (GuC not READY on wake) and recovered to GuC status `0x8002f0ec` without UI freeze or watchdog

Run the read-only checks on the booted Mac:

```sh
python3 scripts/check-xeguc.py
python3 scripts/check-display.py
python3 scripts/check-sleep-fix.py
```

### Remaining validation

- Long runs, repeated sleep/wake, overnight, battery-only and clamshell scenarios still need observation.
- The boot log still contained a few display-power warnings (`Wait for VBL timed out`, `scanline not advancing`, `AUX timeout`, `Flip called without enabling VBL`) without a GPU hang or GPURestart; brief display artifacts remain under investigation.
- The WhateverXe Graphics G15 Metal ad-hoc patches are not installed because they re-sign bundles in `/Library/GPUBundles`, while this machine trusts a fixed CA through AMFIAnchor. Heavy compute/preview workloads remain a separate validation item.
- Existing 82NC fixes (`-nopsr`, `-wex-tgl-panel-wake-pll`, `-wex-tgl-edp-legacy`, `-wex-inputwake`) are retained.

### Rollback

1. Restore the pre-change `config.plist` from EFI `OC/Backups` or version control. The old config contains `-disablegfxfirmware` and selects the previous 82NC Legacy eDP WhateverXe bundle.
2. Keep the old WhateverXe bundle in `EFI/OC/Kexts`; if the restored config does not list `XeGuC.kext` and `XeGuCFirmware.kext`, they will not load.
3. Never combine XeGuC with `-disablegfxfirmware`, `-wex-tgl-gpurec` or `-wex-tgl-stampfix`.
