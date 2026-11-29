# Lenovo 82NC · OpenCore 配置与维护手册

中文 · [English](README.en.md)

2026-11-29 实机快照。目标系统为 macOS Sequoia 15.8.3（24H241，Intel x86_64）与 OpenCore 1.0.8。本机从 U 盘启动验证。

## 机型和适用范围

| 项目 | 已记录配置 |
| --- | --- |
| 机器 / BIOS | Lenovo 82NC，FJCN75WW（2023-03-17） |
| CPU / 内存 | Core i5-11320H（Tiger Lake-H35，4 核 8 线程），16 GB |
| 核显 | Iris Xe 96 EU，PCI `8086:9A49`，revision `03`，本机启用 Metal 2 |
| 内屏 | eDP，2880 × 1800，UI 缩放 1440 × 900 @ 90 Hz |
| 键盘 / 触控板 | PS/2 键盘。ELAN I²C HID 触控板，`\_SB.PC00.I2C1.TPD0`，地址 `0x15` |
| 无线 / 音频 | Intel AX201，Realtek ALC287，Intel 数字麦克风 |
| OpenCore SMBIOS 类型 | `MacBookPro16,2` |

## 重建顺序

1. 使用对应 BIOS 的 Lenovo 82NC。准备 OpenCore **1.0.8 RELEASE** 的 `BOOTx64.efi`、`OpenCore.efi`、`OpenRuntime.efi`、`OpenCanopy.efi`、匹配的 `Resources` 和 `ocvalidate`，放入备用 U 盘。`OpenHfsPlus.efi` 使用同一份存档中的驱动。参见 [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) 和 [OcBinaryData](https://github.com/acidanthera/OcBinaryData)。
2. 将 [config.template.plist](config.template.plist) 复制为 `EFI/OC/config.plist`。为本机生成 `MLB`、`SystemSerialNumber`、`SystemUUID` 和 6 字节 `ROM`。模板保留了有效的 ACPI 原始匹配字节、驱动顺序、内核版本范围、设备属性、Quirks 与活跃引导参数。它已经筛去历史禁用项目和机器身份值。
3. 将下表中的 kext 置于 `EFI/OC/Kexts`，保持模板的 `BundlePath` 和顺序。带 `Contents/PlugIns` 的条目来自父 bundle。将对应机型的 AML 放入 `EFI/OC/ACPI`。本目录提供 [ACPI 源码](acpi/) 和 [原机文件哈希](active-files.sha256)。
4. 在目标 **Sequoia** 安装 WhateverXe-Graphics **0.4.5**，并保留它安装的系统侧 TGL 加速驱动与 AppleIntelTGLCompat。源码分支提供 OpenCore 注入的 WhateverXe。参见 [WhateverXe-Graphics 0.4.5](https://github.com/b00t0x/WhateverXe-Graphics/releases/tag/v0.4.5)。
5. 使用 `ocvalidate EFI/OC/config.plist`。从备用 U 盘启动，按下文依次验证冷启动、内屏、触控板、Metal 和睡眠唤醒。Windows 双启动优先通过固件已有的 Windows Boot Manager 项验证。把 U 盘方案部署到内部 EFI 后，需要单独做拔掉 U 盘的启动测试。

模板记录的 `SecureBootModel=Disabled` 和自定义 `csr-active-config` 属于本实验配置。目前系统的 kext 签名与文件系统保护处于放宽状态。模板适用于这套 WhateverXe-Graphics 安装方式。

### Enabled kext 和来源

同一行列出的子插件按表内顺序启用。完整加载次序见 plist。

| 组件 | 当前版本 | 作用与来源 |
| --- | --- | --- |
| Lilu | 1.7.2 | 补丁框架。[Lilu](https://github.com/acidanthera/Lilu) |
| AMFIAnchor / AMFIAnchorInjector | 0.1.2 / 1.0.0 | WhateverXe-Graphics 所需的加载组件。[AMFIAnchor](https://github.com/b00t0x/AMFIAnchor) |
| WhateverXe | 0.8.6，82NC RenderWait 构建 | Iris Xe 加速、内屏和输入唤醒。构建输出在 EFI 中使用 `WhateverXe-0.8.6-RenderWait-20261129.kext` |
| PC711Probe | 1.8.1 | 当前配置的 SK hynix PC711 SSD 匹配组件。发布包可执行文件与原机 SHA-256 一致。[PC711Probe v1.8.1](https://github.com/hrx114514x/PC711Probe/releases/tag/v1.8.1) |
| VirtualSMC / SMCBatteryManager | 1.3.8 | SMC 模拟与电池状态。[VirtualSMC](https://github.com/acidanthera/VirtualSMC) |
| CpuTscSync | 1.1.2 | CPU TSC 同步。[CpuTscSync](https://github.com/acidanthera/CpuTscSync) |
| VoodooPS2Controller / Keyboard / Mouse | 2.3.7 | PS/2 输入链。[VoodooPS2](https://github.com/acidanthera/VoodooPS2) |
| AirportItlwm | Sequoia 2.4.0 RELEASE alpha `7204c69` | AX201 Wi-Fi。发布包可执行文件与原机 SHA-256 一致。[Sequoia 发布包](https://github.com/laobamac/itlwm/releases/download/v2.4.0-alpha/AirportItlwm-Sequoia-v2.4.0-RELEASE-alpha-7204c69.zip) |
| BrightnessKeys | 1.0.3 | 亮度按键。[BrightnessKeys](https://github.com/acidanthera/BrightnessKeys) |
| AppleALC / TGLDmic | 1.9.8 / 0.5.0 | ALC287 音频、Intel 数字麦克风。[AppleALC](https://github.com/acidanthera/AppleALC) · [TGLDmic](https://github.com/labrouss/TGLDmic) |
| VoodooI2CServices / VoodooGPIO / VoodooI2C / VoodooInput / VoodooI2CHID | 1 / 1.1 / 2.9.1 / 1.1.7 / 1 | ELAN I²C HID 触控板，使用原版输入栈。[VoodooI2C](https://github.com/VoodooI2C/VoodooI2C) |
| ECEnabler | 1.0.6 | 电池所需的 EC 数据读取支持。[ECEnabler](https://github.com/1Revenger1/ECEnabler) |
| IntelBluetoothFirmware / IntelBTPatcher / BlueToolFixup | 2.4.0 / 2.4.0 / 2.7.2 | AX201 蓝牙组件。[IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) · [BrcmPatchRAM](https://github.com/acidanthera/BrcmPatchRAM) |
| S0ixStandby | 0.5.20，本机 D0 修订 | Deep Idle 与 Wi-Fi PCI 电源状态恢复。[S0ixStandby](https://github.com/labrouss/S0ixStandby) |

### 构建两份本机补丁

从本项目根目录执行下面的命令，替换 MacKernelSDK 和 Lilu 开发包路径。82NC 源码补丁应用于 WhateverXe 0.8.6 的固定提交。也可以直接检出 [已经应用补丁的 WhateverXe 源码提交](https://github.com/ayuanStear/WhateverXe/commit/007bc7afa44b71cb762ec20cd245996dca5721f4) 后构建。

```sh
git clone https://github.com/b00t0x/WhateverXe.git
git -C WhateverXe checkout --detach 30f6604585988a80a6cc5e469f17c8b4da1a27d2
git -C WhateverXe apply "$PWD/patches/whateverxe-0.8.6-lenovo-82nc.patch"
(
  cd WhateverXe
  python3 tools/build.py --release \
    --sdk /path/to/MacKernelSDK \
    --lilu /path/to/Lilu.kext \
    --output "$PWD/build/82nc"
)
```

将 `WhateverXe/build/82nc/WhateverXe.kext` 以模板规定名称复制到暂存的 EFI。原机加载的 Mach-O UUID 为 `583CB3D1-7E3A-3F48-8AA5-1456C51AB63C`。重编译的 UUID 与哈希可能因工具链和路径而变动。

在独立 S0ixStandby 检出中应用 [Wi-Fi D0 源码补丁](patches/s0ixstandby-wifi-d0.patch)。使用 Xcode 命令行工具和项目 Makefile 所需的 MacKernelSDK。

```sh
git clone https://github.com/labrouss/S0ixStandby.git
git -C S0ixStandby checkout --detach e9c15aa31a3315d518bb414240998629e2ce3e0d
git -C S0ixStandby apply --unidiff-zero "$PWD/patches/s0ixstandby-wifi-d0.patch"
make -C S0ixStandby SDK=/path/to/MacKernelSDK
```

将 `S0ixStandby/build/Release/S0ixStandby.kext` 复制到暂存的 EFI。可以从 `EFI/OC` 运行 `shasum -a 256 -c /path/to/active-files.sha256` 核对原机使用的文件。

## 补丁与配置

```text
ps2kbdonly=1 -allow3d -disablegfxfirmware -igfxdvmt -tgldmic -nodisplaysleepDC6 -noDC9 dc6config=0 -s0ixwifipm -wex-tgl-s0-csb-resync -wex-tgl-panel-wake-pll -wex-inputwake -wex-tgl-render-wait-wa
```

| 区域 | 改动 |
| --- | --- |
| Metal / DVMT | `-allow3d -disablegfxfirmware` 选择主机调度的加速路径。`-igfxdvmt` 与 60 MB framebuffer stolen memory 配置配合。保留三个显示电源参数 |
| 内屏 PLL | `-wex-tgl-panel-wake-pll` 在兼容的 eDP 恢复路径重新应用面板 PLL 配置。保留对实际观察到的显示 Doze/Wake 转换的处理 |
| 深睡 GPU 上下文 | `-wex-tgl-s0-csb-resync` 记录关中断前的 CSB 状态。唤醒时检查队列是否仍相同，再选择保留或受保护的重新初始化。现有组合保留该参数 |
| GPU 扫描线等待 | `-wex-tgl-render-wait-wa` 限定为物理 `8086:9A49` 与符合 ABI 的 Apple TGL 驱动，只在已取得 ForceWake 的渲染队列初始化、保留队列唤醒或 GPU 重置路径设置 `RING_PSMI_CTL 0x2050` 中的 `0x1080` 位。使用掩码写入和读取回验。参考 [i915 Tiger Lake workarounds](https://github.com/torvalds/linux/blob/v6.12/drivers/gpu/drm/i915/gt/intel_workarounds.c) 与 [WhateverXe XPS fork](https://github.com/jkbuha/WhateverXe) |
| 键盘和触控板 | `-wex-inputwake` 配合 `ps2kbdonly=1`，包含 PS/2 IRQ1 与 Tiger Lake-LP GPI0 唤醒。测试版本使用 pin16 在 Deep Idle 前配置 IOAPIC 路由和低电平输入，唤醒后还原 PADCFG。VoodooI2C/HID 保持原版，I²C1 `force-polling` 为 Data `01` |
| Wi-Fi | 本机 S0ixStandby 0.5.20 在 `-s0ixwifipm` 下使 CNVi 能从 D3 回到 D0。配置丢失时恢复 BAR 与 PCI command。最近一次 Deep Idle 报告记录了 D3 → D0 |
| 声卡 / 核显设备属性 | `PciRoot(0x0)/Pci(0x1F,0x3)` 的 `layout-id` 为 Data `15000000`。`PciRoot(0x0)/Pci(0x2,0x0)` 的 `framebuffer-patch-enable` 为 `01000000`，`framebuffer-stolenmem` 为 `0000C003` |

八个 SSDT 依次处理 XCPM、EC/USBX、RHUB、RTC、背光 PNLF、TPD0 资源表、PEPD 和 Deep Idle。模板还包含 14 条 BIOS 相关的 ACPI 匹配，处理缺失 ACPI scope、I²C/SPI 初始化、TPD0 的 `_CRS → XCRS` 和 PEPD 的 `_STA → XSTA`。这些匹配与对应 SSDT 需要一起应用。

使用 `iasl` 编译对应 DSL。ACPI 哈希表记录原机 AML。若哈希不同，检查工具版本和文件来源。`SSDT-PLUG-DRTNIA.aml` 优先使用匹配哈希的 [Dortania 预编译件](https://github.com/dortania/Getting-Started-With-ACPI/blob/master/extra-files/compiled/SSDT-PLUG-DRTNIA.aml)。

## 验证与功能状态

| 状态 | 功能和证据 |
| --- | --- |
| **已验证** | 从 U 盘启动。WhateverXe 构建 UUID 与引导参数匹配。内屏 2880 × 1800 @ 90 Hz，系统报告 Metal 2 |
| **已验证** | 用户确认触控板和内屏可用。电源日志记录了启用 RenderWait 后一次约 56 秒的插电 Deep Idle。用户确认此次恢复后触控板与内屏正常 |
| **已观测** | `WEXTGLRenderWaitReady`、`WEXTGLPanelWakePLLReady`、`TGLS0SleepHookRouted`、`TGLCSB12Routed` 与 `WEXInputWakeReady` 均为 Yes。两次保护位检查均读回 `0x1090`，此轮没有触发实际补写。Wi-Fi PCI 状态报告 D3 → D0 |
| **已加载，待功能测试** | 内置音频和麦克风设备可枚举。扬声器播放、耳机插孔、麦克风录音、蓝牙真实设备配对与音频链路，仍需分别测试。Wi-Fi 需补测重连延迟、吞吐及多次唤醒 |
| **未通过此前验证** | AWDL 接口曾缺失，AirDrop 等连续互通功能未建立。以往实测 SLP_S0 为零，真正的 S0ix 驻留和睡眠功耗仍未达到验证目标 |
| **待验证** | 唤醒后长期 Metal/UI 稳定性、新版的独立熄屏再亮屏循环、多轮过夜睡眠、仅电池、自动睡眠、合盖唤醒、触控板作为唯一唤醒源、显卡重置后的实际寄存器补写。旧版曾出现亮屏数分钟后 GPU 重置 |
| **待验证** | HDMI / 外接屏接入及睡眠恢复、Thunderbolt/USB4 热插拔、自动亮度、DRM 和长视频、AirPlay/Handoff/通用剪贴板、FileVault、恢复完整 SIP、拔掉 U 盘后的内部 EFI macOS/Windows 双启动 |

源码针对性测试覆盖保留 CSB 唤醒、寄存器掩码写入、归属校验、无效读回和现有 ForceWake 平衡。测试用到的部分 Apple 驱动回放需要特定版本的原始 Mach-O。EFI 模板已通过 OpenCore 1.0.8 `ocvalidate`。

## 给 agent 的核对和回滚

```sh
sysctl -n kern.bootargs
kmutil showloaded --list-only | grep -E 'WhateverXe|VoodooI2C|S0ixStandby'
system_profiler SPDisplaysDataType | grep -E 'Metal Support|Online|Resolution'
ioreg -l -w0 | grep -E 'WEXTGLRenderWait(Ready|Live)|WEXTGLPanelWakePLLReady|TGLS0SleepHookRouted|TGLCSB12Routed|WEXInputWakeReady|Wi-Fi PCI power state'
ioreg -l -w0 | grep -E 'TPD0|VoodooI2CHIDDevice|VoodooI2CPrecisionTouchpadHIDEventDriver'
pmset -g log | grep -E 'Entering Sleep|Wake from|Display is turned' | tail -30
ls -lt /Library/Logs/DiagnosticReports | grep -E 'gpuRestart|panic' | head
```

1. 冷启动检查内屏、触控板和 Metal 2。分别做一次显示器熄屏/亮屏与真实 Deep Idle。两次亮屏后各使用至少 15 分钟。记录 GPU 重置增量与用户实际体验。
2. 每次只改一个组件，保留一份可启动的 USB EFI。同一测试记录注明供电、唤醒方式、引导盘和 GPU 报告时间。
3. 首次出现黑屏或输入失效时恢复上一版 `config.plist` 以及它引用的原 kext。旧版回滚检查点是 `WhateverXe-0.8.6-PadCfgWake-20261129-165306.kext`。现有 U 盘的 `82NC-tools/render-wait-20261129/restore-config.bat` 可从 Windows 还原对应 plist。
4. 触控板冷启动回归时先核对 `TPD0 → VoodooI2CHID → AppleMultitouchDevice`。之前的 WakeReset VoodooI2C 实验包发生过冷启动控制器探测失败。
