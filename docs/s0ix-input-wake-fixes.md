# 82NC Deep Idle：LPSS D3、Lid/Power Button 与 Wi-Fi D0 唤醒修复

[简体中文](#简体中文) · [English](#english)

**日期：2026-12-17（2026-12-18 复测）**
**范围：S0ixStandby 0.10.6、SSDT-LIDWAKE、Boot-args 和原厂 VoodooI2C 2.9.1；不修改 WhateverXe 的 GPU 调度。**

## 简体中文

### 1. 本轮修复内容

| 问题 | 修复 | 当前状态 |
| --- | --- | --- |
| Deep Idle 唤醒偶发 11–14 秒、触控板 I²C-HID 超时 | 使用 S0ixStandby 0.10.6 的 `-s0ixlpssd3`，睡眠前把 LPSS I²C 放入 D3hot，唤醒最开始恢复 D3→D0、配置头和私有寄存器 | 2026-12-18 Deep Idle 唤醒 `0.965s`，LPSS 三个 I²C 控制器记录为 `D3 at the sleep action, D3 during the halt` |
| 合盖后开盖无法唤醒 | 新增本机专用 `SSDT-LIDWAKE.aml`，为 `\_SB.PC00.LPCB.H_EC.LID0` 添加 `_PRW → EC GPE 0x6e`，只在 Darwin 下生效 | 已启用；多轮合盖/开盖仍建议继续验证 |
| 电源键唤醒路径未验证 | 加入 `-s0ixpwrbtnwake`；S0ixStandby 识别 `\_SB.PWRB`、`_PRW GPE 0x43`、FADT low-power S0 idle | 已配置，仍需在真实合盖/睡眠状态测试 |
| 无驱动 PCI function 留在 D0 阻止 PC10 | 加入 `-s0ixd3`，无驱动 endpoint 在 Deep Idle 期间进入 D3hot，并在唤醒时恢复 D0；0.10.6 还会清除 PME_En | 已启用，5 个 driverless endpoint 记录进入 D3hot |
| TPM 可能阻止 PC10 | 加入 `-s0ixtpmidle`，PTT/CRB 场景主动进入 idle | 本机 TPM CRB 启动日志显示 locality relinquish |
| 睡眠时 CNVi Wi-Fi 留在 D3、唤醒时未及时回 D0 | 本地 S0ixStandby 0.10.6 补丁 `patches/s0ixstandby-wifi-d0.patch`：记录 PCI 配置头，在 wake action 主动写 PMCSR D0 并恢复 BAR/command | 10:38:48 唤醒记录 `Wi-Fi PCI power state = at sleep action D3 (0x000b), wake restore D0 (0x0008), now D0 (0x0008), D0 restore OK` |

当前主要启动参数：

```text
-s0ixwifipm -s0ixtpmidle -s0ixacnortc -s0ixlpssd3 -s0ixpwrbtnwake -s0ixd3
```

其他保留参数：`-s0ixacnortc`（阻断 AC 下 RTC maintenance wake）、`-s0ixd3`、`-s0ixwifipm`。

### 2. VoodooI2C 版本

S0ixStandby 的 `-s0ixlpssd3` 会保存/恢复 LPSS resets。此前本地实验性 VoodooI2C 修改会在睡眠时写 LPSS resets，两者叠加会互相覆盖。因此当前 EFI 使用原厂 2.9.1（Dortania `927797d` 构建，二进制 SHA-256 `6d3a60417f5b2cd19f588d4cb5bd6eee753af177b2acc8cf0cea5cd01a225648`），不使用自定义 WakeReset VoodooI2C。

### 3. S0ixStandby 0.10.6

- 版本：`0.10.6`（上游未发布 main 快照 + 本地 Wi-Fi D0 wake patch）
- 二进制 SHA-256：`d1fdc42a699e88c3c56a8f4190d61b77dd88bd8fcec3eb8e71c9cb16bd0ed753`
- 补丁：`patches/s0ixstandby-wifi-d0.patch`
- 该补丁保存 Wi-Fi PCI `configRead32(0x00..0x3c)`，在 `wifiWake()` 检查 PMCSR，必要时写回 D0 并等待 10 ms，若 BAR/command 丢失则恢复配置头。

### 4. SSDT-LIDWAKE 风险

`SSDT-LIDWAKE.aml` 把 EC GPE `0x6e` 作为 LID0 `_PRW`。副作用是电池、AC、充电、温度等 EC 事件也可能触发唤醒；这是 LID0 没有原生 `_PRW` 时的权衡。`SSDT-LIDWAKE.dsl` 仅针对本机 BIOS/ACPI 路径，不能直接套用到其他型号。

### 5. 2026-12-18 验证结果

2026-12-18 10:38:31 进入一次软件触发 Deep Idle，10:38:48 唤醒（17 秒睡眠）：

- `WakeTime: 0.965 sec`
- 唤醒原因：`Wake from Deep Idle [CDNVA] : due to XDCI/HID Activity Using AC`
- 无新增 `Kernel_*.gpuRestart`、WindowServer watchdog 或 panic
- `S0ixStandby Sleep count = 1`，`GPU reset done in 80 us (engines ready 0x3)`
- `LPSS PCI PM`: 00:15.0 / 00:15.1 / 00:15.3 均记录 D3 睡眠与恢复
- `Wi-Fi PCI power state`: sleep D3 → wake D0 restore OK

### 6. 仍未解决

本机 `Last halt C-state percent` 仍为 `PC8 = 99%, PC10 = 0%`，`SLP_S0 residency = 0 us`，`Last SLP_S0 blockers at halt = ("CNVI")`。也就是说：

- **Deep Idle 睡眠/唤醒和 WakeTime 已明显改善；真正的 S0ix/PC10 驻留还没有达到。**
- CNVi（无线网卡）仍是 halt 时保持供电的主要 blocker。
- 过夜、仅电池、合盖打开、电源键、触控板作为唯一唤醒源仍需多轮验证。

只读检查：

```sh
python3 scripts/check-sleep-fix.py
```

---

## English

**Date: December 17, 2026 (retested December 18, 2026)**
**Scope: S0ixStandby 0.10.6, SSDT-LIDWAKE, boot arguments and stock VoodooI2C 2.9.1; does not change WhateverXe GPU scheduling.**

### 1. Fixes

| Problem | Fix | Current state |
| --- | --- | --- |
| Occasional 11–14 s wake and I²C-HID touchpad timeouts after Deep Idle | `-s0ixlpssd3` in S0ixStandby 0.10.6 puts LPSS I²C controllers into D3hot before the halt and restores D3→D0, config header and private registers first on wake | December 18 Deep Idle wake took `0.965s`; all three LPSS controllers recorded D3 at sleep/halt |
| Clamshell close/open did not wake the machine | Machine-specific `SSDT-LIDWAKE.aml` adds `_PRW → EC GPE 0x6e` to `\_SB.PC00.LPCB.H_EC.LID0`, Darwin-only | Enabled; more lid-open cycles still recommended |
| Power-button wake unverified | `-s0ixpwrbtnwake`; S0ixStandby reports `\_SB.PWRB`, `_PRW GPE 0x43`, FADT low-power S0 idle | Configured; real hardware sleep/power-button test still pending |
| Driverless PCI functions held in D0 | `-s0ixd3` puts driverless endpoints into D3hot for the halt and restores D0 on wake; 0.10.6 clears PME_En | Enabled; 5 driverless endpoints recorded in D3hot |
| TPM may block PC10 | `-s0ixtpmidle` handles PTT/CRB idle | Boot log records CRB locality relinquish |
| CNVi Wi-Fi stayed in D3 or failed to return to D0 on wake | Local S0ixStandby 0.10.6 patch `patches/s0ixstandby-wifi-d0.patch` snapshots PCI config and forces PMCSR D0/restores BARs on wake | Wake at 10:38:48 reported `Wi-Fi PCI power state = at sleep action D3 (0x000b), wake restore D0 (0x0008), now D0 (0x0008), D0 restore OK` |

Primary boot arguments:

```text
-s0ixwifipm -s0ixtpmidle -s0ixacnortc -s0ixlpssd3 -s0ixpwrbtnwake -s0ixd3
```

### 2. VoodooI2C

The local `-s0ixlpssd3` path saves/restores LPSS resets. Earlier experimental VoodooI2C changes wrote LPSS resets during sleep and could conflict, so the profile uses the original 2.9.1 build (Dortania `927797d`, SHA-256 `6d3a60417f5b2cd19f588d4cb5bd6eee753af177b2acc8cf0cea5cd01a225648`).

### 3. S0ixStandby 0.10.6

- Version: `0.10.6` (unreleased upstream main snapshot + local Wi-Fi D0 wake patch)
- Binary SHA-256: `d1fdc42a699e88c3c56a8f4190d61b77dd88bd8fcec3eb8e71c9cb16bd0ed753`
- Patch: `patches/s0ixstandby-wifi-d0.patch`
- The patch snapshots Wi-Fi PCI config, checks PMCSR in `wifiWake()`, writes D0 with a 10 ms delay when needed, and restores BAR/command if lost.

### 4. SSDT-LIDWAKE tradeoff

`SSDT-LIDWAKE.aml` maps EC GPE `0x6e` to LID0 `_PRW`. Any EC event (battery, AC, charging, thermal) can then wake the machine; this is the tradeoff when LID0 has no native `_PRW`. The DSL targets this 82NC BIOS/ACPI path and must not be copied blindly to another model.

### 5. December 18 validation

A software-triggered Deep Idle cycle slept at 10:38:31 and woke at 10:38:48:

- `WakeTime: 0.965 sec`
- `Wake from Deep Idle [CDNVA] : due to XDCI/HID Activity Using AC`
- No new `Kernel_*.gpuRestart`, WindowServer watchdog or panic
- `S0ixStandby Sleep count = 1`, `GPU reset done in 80 us (engines ready 0x3)`
- `LPSS PCI PM`: 00:15.0 / 00:15.1 / 00:15.3 all recorded D3 sleep and restore
- `Wi-Fi PCI power state`: sleep D3 → wake D0 restore OK

### 6. Still unresolved

The machine still reports `Last halt C-state percent = PC8 99%, PC10 0%`, `SLP_S0 residency = 0 us`, and `Last SLP_S0 blockers at halt = ("CNVI")`. Deep Idle wake time and input/Wi-Fi recovery improved, but real S0ix/PC10 residency has not been reached. CNVi remains the main halt blocker; overnight, battery-only, lid/power-button and touchpad-only wake still need repeated validation.

Run:

```sh
python3 scripts/check-sleep-fix.py
```
