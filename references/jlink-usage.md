# JLink 下载与自动化验证指南

## JLink Commander 基本用法

烧录通过 `JLink.exe`（Windows）+ 命令脚本完成，本技能的 `scripts/jlink_flash.py` 已封装。脚本内容模板：

```
si SWD          # 接口：SWD 或 JTAG
s 4000          # 速率 kHz
connect
r               # 复位
h               # 挂起
loadfile app.hex          # 烧录 hex/elf；bin 需带基址 loadfile app.bin 0x08000000
sleep 100
r               # 复位
g               # 运行
qc              # 退出
```

调用方式：

```bash
"JLink.exe" -device STM32F103C8 -if SWD -speed 4000 -autoconnect 1 -CommandFile flash.jlink
```

- `-device` 必须用 SEGGER 支持列表中的精确名称（如 `STM32F103C8`、`STM32F407VE`），写错会报 `Unknown device`。可在 JLink 安装目录的 `DeviceSupport` 或 SEGGER 官网查询。
- 烧录 `.bin` 必须给加载基址（通常 `0x08000000`，有 bootloader 时按链接脚本偏移）。

## 下载失败排查顺序

1. **物理连接**：SWD 4 线（SWDIO/SWCLK/GND/3V3）是否接好；仅 USB 供电的开发板确认电源灯亮。
2. **连接测试**：单独跑 `JLink.exe -device <型号> -if SWD -speed 1000`，观察 `Cortex-Mxx identified` 是否出现。降速（1000kHz 甚至 100kHz）可排除杜邦线过长/接触不良。
3. **供电**：3.3V 电流不足、板载稳压问题会导致识别间歇性失败。
4. **读保护 (RDP)**：`ERROR: Could not ... protected` 时，需在脚本中执行解锁：`unlock K0`（部分型号）或用 STM32CubeProgrammer 全片擦除解除保护（会清空固件，先与用户确认）。
5. **复位策略**：bootloader 占用 SWD 或低功耗模式导致连不上时，在命令行加 `-AutoConnect 1` 且脚本用 `connect` 前先 `RSetType 2`（under reset），或手动按住板上 RESET 在 `connect` 瞬间松开。
6. **占用冲突**：STM32CubeProgrammer / 另一个 JLink 会话 / IDE 调试会话占用时，先关闭。

## 烧录成功的判定

日志中必须同时出现：

- `Cortex-M... identified`（目标识别）
- `Downloading ...` 或 `Programming...`
- `Verifying...` 后跟 `O.K.`（校验通过）

三者缺一即视为失败，不得进入功能验证阶段。

## 下载后的自动化验证手段

不依赖人工观察的验证方式（写入测试计划优先采用）：

1. **串口日志**：工程在关键节点打印状态（如 `[BOOT] heap ok`、`[TEST] sensor id=0xXX`）。PC 端用 Python `pyserial` 采集，脚本断言关键字出现即判通过。串口参数记录在测试计划中（波特率、COM 口）。
2. **RTT 实时传输**：JLink 自带 RTT，比串口快且不占外设。`JLink.exe` 脚本加 `exec SetRTTAddr 0x20000000`（或读 map 文件中 `_SEGGER_RTT` 地址），配合 `JLinkRTTClient.exe` 采集。
3. **LED/GPIO 电平**：功能项通过/失败用 GPIO 拉高表示，配合万用表/逻辑分析仪或回读。
4. **JLink 回读内存断言**：烧录脚本可追加 `mem32 <地址>, <个数>` 读全局结果变量，日志中直接判定。

## 调试循环的纪律

- 每轮修改必须可归因：一次只改一个疑点，改前在 `04_output/调试日志.md` 记录假设，改后记录验证结果。
- 固件版本可追溯：每次编译产物带时间戳存 `04_output/`，调试日志引用对应文件名。
- 回归：修复失败项后，必须重跑**全部**测试项，防止修复引入回归。
