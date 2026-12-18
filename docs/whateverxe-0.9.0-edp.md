# WhateverXe 0.9.0 · 82NC 内屏启动 / Internal panel startup

[简体中文](#简体中文) · [English](#english) · [驱动源码补丁 / Source patch](../patches/whateverxe-0.9.0-lenovo-82nc.patch)

## 简体中文

**这台 82NC 需要配套的定制驱动和 `-wex-tgl-edp-legacy`。** 官方 0.9.0 没有这个开关。2026-12-18 起当前 EFI 使用合入 XeGuC/GuC 70 Scheduler 3 支持的 82NC 构建，本页记录的 eDP 选项、标志和内屏结果保持不变；GPU 调度改动见 [XeGuC Scheduler 3 修复](xeguc-scheduler3-gpu-fix.md)。2026 年 12 月 16 日，实机重启后内屏一次训练成功，macOS 报告 2880 × 1800、90 Hz、30 位色和 Metal 2。2026-12-18 的修正版进一步加入 Doze → Wake 首次 Phase 2 训练失败重试：检测到面板训练失败后，在同一次 `setFramebufferPowerState` 内重放一次 `Doze → Wake`，详见 [eDP Phase 2 唤醒重试](tgl-panel-wake-phase2-retry.md)。

### 已有 EFI 如何升级

1. 先在备用 U 盘上操作。保存自己能正常启动的完整 EFI，保留原来的驱动和与之匹配的配置。
2. 确认系统侧安装了 WhateverXe Graphics 0.4.6。将[本仓库驱动](../EFI/OC/Kexts/WhateverXe-0.9.0-82NC-XeGuC-20261218.kext/)放入 `EFI/OC/Kexts/`。按[公开模板](../config.template.plist)修改 `Kernel → Add` 中唯一启用的 WhateverXe 条目，保持在 Lilu 之后，保留自己的 SMBIOS。当前 XeGuC 路线还必须启用 `XeGuC.kext` 与 `XeGuCFirmware.kext`，并排在 WhateverXe 之后；不要把它们与旧 host scheduler 参数混用。
3. 在 `boot-args` 中保留 `-nopsr` 并追加 `-wex-tgl-edp-legacy`；当前模板同时使用 `-wex-tgl-no-posh` 与 `-xeguc-modo3 -xeguc-nogucrc -xeguc-prio`。本次配置移除了旧模板的实验参数 `-wex-tgl-s0-csb-resync`，CSB12 仍启用。用 OpenCore 1.0.8 的 `ocvalidate` 校验后再试启动。首次组装按[项目说明](../README.md)补齐其余组件。
4. 如仍黑屏，从备用引导盘或 Windows 恢复升级前备份的配置和驱动。单独删除兼容参数会重新启用上游速率表路径。

### 如何判断兼容路径已生效

重启进入 macOS 后，从仓库根目录运行只读检查。脚本不挂载 EFI，也不输出完整启动参数或原始系统日志。

```sh
python3 scripts/check-display.py
```

脚本对照下方实测记录检查已加载的构建、开关、内屏显示模式、DPCD 通信与本次启动日志。退出码 0 表示匹配，1 表示有差异，2 表示信息不足。自行编译产生的 UUID、不同面板或刷新率都可能导致差异。请同时确认实际画面。

| 启动时的驱动日志 | 0.9.0 首次移植 | 0.8.7 回滚 | 0.9.0 兼容版 |
| --- | ---: | ---: | ---: |
| 第一阶段链路训练失败 | 5 | 0 | 0 |
| FB0 硬件模式设置失败 | 5 | 0 | 0 |
| FB0 未启用 | 37 | 0 | 0 |

三列分别来自同一天三次启动的首轮显示初始化。首次移植采用上游速率表逻辑，驱动报告时钟恢复失败并将内屏下线。兼容版让 Tiger Lake 驱动沿用原生能力探测和速率写入，保留上游的 DP 通信重试与通道对齐检查。开关对 Tiger Lake 生效，不按屏幕型号自动选择，也不锁定速率。

在本机 AUO 面板上，修复版与回滚版都向 `0x100` 写入并读回 `14 84`，即四通道、每通道 5.4 Gbit/s。`0x202` 状态由 `11 11 80` 变为 `77 77 81`。首次失败时缺少完整寄存器记录，无法锁定具体失败的写入。开机后前三分钟未新增 GPU 重置或 WindowServer 异常报告，仍记录了四次扫描线未推进。熄屏恢复、整机睡眠和长期稳定性需单独复测。[旧版 PSR/VBL 记录](psr-vbl-wake-fix.md)针对另一个问题。

## English

**Use the patched kext together with `-wex-tgl-edp-legacy`.** Upstream 0.9.0 does not recognize this option. Since December 18, 2026 the current EFI uses the 82NC build merged with XeGuC / GuC 70 Scheduler 3 support. The eDP option, flags and panel results below are unchanged; see [XeGuC Scheduler 3 notes](xeguc-scheduler3-gpu-fix.md) for the GPU scheduling change. On December 16, 2026, the AUO panel on the reference Lenovo 82NC trained on the first attempt. macOS reported 2880 × 1800 at 90 Hz, 30-bit color and Metal 2. The December 18, 2026 revision adds a Doze → Wake Phase 2 training retry: after a failed panel training attempt it replays `Doze → Wake` inside the same `setFramebufferPowerState` call; see [eDP Phase 2 wake retry](tgl-panel-wake-phase2-retry.md#english).

### Upgrade an existing EFI

1. Work on a spare USB drive. Keep a bootable backup of your EFI with the matching driver and configuration.
2. Check that WhateverXe Graphics 0.4.6 is installed in macOS. Copy the [custom kext](../EFI/OC/Kexts/WhateverXe-0.9.0-82NC-XeGuC-20261218.kext/) to `EFI/OC/Kexts/`. Follow the [template](../config.template.plist) to update the single enabled WhateverXe entry under `Kernel → Add`, after Lilu. Keep your own SMBIOS values. The current XeGuC route also requires `XeGuC.kext` and `XeGuCFirmware.kext` after WhateverXe; do not mix them with host-scheduler arguments.
3. Keep `-nopsr` and add `-wex-tgl-edp-legacy` to `boot-args`; the current template also uses `-wex-tgl-no-posh` and `-xeguc-modo3 -xeguc-nogucrc -xeguc-prio`. The tested configuration drops the experimental `-wex-tgl-s0-csb-resync` option from the older template. CSB12 stays enabled. Validate with OpenCore 1.0.8's `ocvalidate`. For a fresh assembly, follow the [English README](../README.en.md).
4. If the screen stays dark, restore the saved configuration and kext together from a rescue drive or Windows. Removing only the argument restores the upstream rate-table path.

### Verify the running driver

Run `python3 scripts/check-display.py` from the repository root in macOS. This read-only check reports the loaded build, option, display mode, DPCD sequence and error counts for the current boot. It leaves the EFI unmounted and omits full boot arguments and raw system logs. Exit codes are 0 for a match, 1 for a difference and 2 for an incomplete check. A local rebuild, different refresh rate or another panel can differ from the reference. Check the actual picture as well.

| Initial display setup | First 0.9.0 port | 0.8.7 rollback | Patched 0.9.0 |
| --- | ---: | ---: | ---: |
| Phase 1 training failures | 5 | 0 | 0 |
| FB0 hardware mode failures | 5 | 0 | 0 |
| FB0 disabled messages | 37 | 0 | 0 |

The three boots used the same laptop. The initial port used upstream rate selection and reported clock recovery failures before taking the panel offline. The option keeps the native capability probe and rate writes on Tiger Lake while retaining DP retries and lane alignment checks. It does not force a fixed speed or detect a specific panel.

Both working builds wrote and read back `14 84` at `0x100` for four 5.4 Gbit/s lanes. Status at `0x202` progressed from `11 11 80` to `77 77 81`. The failed boot lacks a complete DPCD trace, so the exact failing transaction is unknown. The first three minutes after the fix showed four scanline warnings and no new GPU reset or WindowServer reports. Display wake, system sleep and long-term stability need separate tests. The earlier [PSR/VBL investigation](psr-vbl-wake-fix.md) covers a separate symptom.

## 构建标识 / Build reference

| Item | Value |
| --- | --- |
| Platform | 82NC · Iris Xe 8086:9A49 · Sequoia 15.8.3 (24H241) · OpenCore 1.0.8 |
| [Upstream 0.9.0](https://github.com/b00t0x/WhateverXe/releases/tag/0.9.0) | `6a928354b034fa6f43eafba795d0293a6d8ea37c` |
| BundlePath | `WhateverXe-0.9.0-82NC-XeGuC-20261218.kext` |
| Mach-O UUID | `EA173271-1A25-30E8-B167-C8A08B7CCC41` |
| Executable SHA-256 | `9b0fc895691dc964cf085811c5000cde99fb90c880c76009746e1cf591b90727` |
| IORegistry | `WEXTGLLegacyRateRequested=Yes` · `WEXTGLTrainingRateReady=No` · `WEXDPChannelEqualizationReady=Yes` |
