# Lenovo 82NC：AX201 / AirportItlwm 扫描与自动重连

[简体中文](#简体中文) · [English](#english)

测试日期：2026-12-01

适用系统：macOS Sequoia 15.8.3（24H241）

适用网卡：Intel AX201 CNVi，PCI `8086:A0F0`，子系统 `8086:0074`

当前配置：AirportItlwm PR #44，合并提交 `59cec91`，固件 API 77

> [!NOTE]
> PR #44 不是稳定版发布，而是针对 AX201 开机、唤醒和 Wi-Fi 开关慢重连的测试修复。当前配置已在实机通过 Wi-Fi 开关、`airportd` 重载和睡眠唤醒验证；最终 Auto-Join 配置写入后的完整冷启动仍应作为单独测试记录。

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

- 基线主线：`7204c69`
- PR head：`90d4c8e`
- GitHub 测试合并提交：`59cec91`
- CI run：<https://github.com/laobamac/itlwm/actions/runs/41943992320>
- 外层 Actions ZIP SHA-256：`62f0c2889466d6c9176e559adb7eaafff1437144b769e23cc98aa78eb7adb30a`
- `AirportItlwm` Mach-O SHA-256：`bc35eda5579e83b087285a2e5a1c2b77839f9ce92e3c98f940d4aff259d3d80c`
- 实机报告：`itlwm: 2.4.0_59cec91 fw: 77.563a6e92.0`

`scripts/complete-efi.py` 现在支持 GitHub Actions 外层 ZIP 内的嵌套 kext ZIP；`UPSTREAM.tsv` 固定外层 ZIP 的 SHA-256，解包后由 `active-files.sha256` 校验驱动二进制。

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

修复后：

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

唤醒最初仍有 4 次很短的驱动未就绪扫描失败，但自动加入随即重试成功。用户侧网络在约 5 秒恢复。

### 已知限制

1. 完整“扫描所有网络”仍可能约 9 秒；PR #44 优化的是自动加入路径，不改变连接状态下的全扫描驻留上限。
2. `itlwm_scanout=360` 可进一步压低连接状态下全扫描时间，但该补丁尚未进入当前构建。
3. `awdl0` 不存在仍是 AirportItlwm 的已知限制；AirDrop、接力、通用剪贴板等连续互通功能可能不可用。
4. PR #44 是测试构建。GitHub Actions 构建产物有时效，过期后需要从同一分支重新构建或使用本地 `--archives` 提供已下载的 `AirportItlwm-pr44.zip`。
5. 通过 `nightly.link` 下载 GitHub Actions 产物时，服务可能短暂返回 500；补全脚本已增加 `--retry-all-errors` 重试。仍失败时，从相同 CI run 人工下载外层 ZIP 后执行：

```sh
python3 scripts/complete-efi.py --archives /path/to/archive-directory
```

目录中的文件名必须为 `AirportItlwm-pr44.zip`，并保持 `UPSTREAM.tsv` 记录的 SHA-256 不变。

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

- Main baseline: `7204c69`
- PR head: `90d4c8e`
- GitHub test merge: `59cec91`
- CI run: <https://github.com/laobamac/itlwm/actions/runs/41943992320>
- Outer Actions ZIP SHA-256: `62f0c2889466d6c9176e559adb7eaafff1437144b769e23cc98aa78eb7adb30a`
- AirportItlwm Mach-O SHA-256: `bc35eda5579e83b087285a2e5a1c2b77839f9ce92e3c98f940d4aff259d3d80c`
- Runtime report: `itlwm: 2.4.0_59cec91 fw: 77.563a6e92.0`

`scripts/complete-efi.py` now handles the nested kext ZIP inside the Actions artifact. `UPSTREAM.tsv` pins the outer ZIP and `active-files.sha256` verifies the extracted Mach-O.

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

Four short scans still failed immediately after wake while the driver was becoming available. Auto-join retried and the user-visible network returned in about five seconds.

### Limitations

1. A full scan can still take about 9 seconds. PR #44 improves the join path, not the connected full-scan dwell cap.
2. `itlwm_scanout=360` is a separate, unmerged experiment.
3. `awdl0` is still missing; AirDrop, Continuity and Universal Clipboard may not work.
4. PR #44 is an experimental build. GitHub Actions artifacts expire; rebuild the branch or provide a previously downloaded archive.
5. If `nightly.link` returns a transient 500, retry or download the same Actions artifact manually and run:

```sh
python3 scripts/complete-efi.py --archives /path/to/archive-directory
```

The file must be named `AirportItlwm-pr44.zip` and match the SHA-256 in `UPSTREAM.tsv`.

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
