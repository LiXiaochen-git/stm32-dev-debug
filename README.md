# stm32-dev-debug

> STM32 MCU 嵌入式软件开发与调试全流程技能 —— 把"写代码 → 编译 → 烧录 → 验证 → 修 bug"组织成一条**带门禁、可追溯、可闭环**的流水线。

本仓库是一个 [Claude Code Skill](https://docs.claude.com/en/docs/claude-code/skills)，当任务涉及 STM32 固件开发、嵌入式工程搭建、JLink 烧录、开发板功能测试或循环调试时，Claude 会自动加载本技能并按固定阶段推进。

---

## 目录

- [核心特性](#核心特性)
- [安装](#安装)
- [仓库结构](#仓库结构)
- [相关文档](#相关文档)
- [工作区目录结构](#工作区目录结构)
- [流水线总览](#流水线总览)
- [阶段详解](#阶段详解)
- [脚本说明](#脚本说明)
- [参考资料](#参考资料)
- [文档模板](#文档模板)
- [环境依赖](#环境依赖)
- [常见问题](#常见问题)

---

## 核心特性

| 特性 | 说明 |
|------|------|
| **输入门禁** | 开发输入（调试器路径、MCU 型号、原理图、数据手册、功能需求）未集齐并逐一验证前，绝不开始写代码 |
| **验证前置** | 写每个功能点的同时，就写下它的验证步骤、预期现象与判定标准；下载后按测试计划逐项对账 |
| **闭环调试** | 测试失败 → 定位 → 修改 → 重编译 → 重烧录 → 重测，循环直到全部通过，每一轮都留痕 |
| **可追溯归档** | 文档、代码、工具脚本、编译产物、测试记录全部落在约定目录，任何一轮调试都有据可查、回滚可依 |
| **客观判定** | 优先使用串口关键字断言、RTT 日志、GPIO 电平、JLink 内存回读等自动化手段，避免"肉眼看"式判定 |
| **失败可解释** | 连续 3 轮同一问题未收敛时停止并汇报已排除项，请求人工介入，而不是无限瞎试 |

---

## 安装

> 完整版安装说明（含更新、卸载、CI 集成、排错）见 **[INSTALL.md](INSTALL.md)**。

### 前置条件

| 项 | 要求 |
|----|------|
| Claude Code CLI | 已安装，`claude --version` 可用 |
| Git | 任意近期版本（用于克隆与更新） |
| Python | 3.8+（仅运行 `scripts/` 时需要） |
| SEGGER J-Link | 提供 `JLink.exe`（阶段 6 烧录） |
| STM32CubeIDE | 提供 `stm32cubeide.exe`（阶段 5 编译） |
| 硬件 | STM32 开发板 + J-Link 探针 + SWD 4 线 |

一键自检（一次检查 Python / Git / JLink / CubeIDE 是否就位）：

```bash
python -c "import os,sys,glob;print('Python      :',sys.version.split()[0]);print('Git         :',os.popen('git --version').read().strip() or 'NOT FOUND');j=glob.glob(r'C:\Program Files*\SEGGER\JLink\JLink.exe');print('JLink.exe   :',j[0] if j else 'NOT FOUND');c=glob.glob(r'C:\ST\stm32cubeide_*\stm32cubeide.exe');print('CubeIDE     :',c[0] if c else 'NOT FOUND')"
```

### 快速安装（推荐：git clone 到用户级，全局可用）

**Windows**

```bash
git clone https://github.com/LiXiaochen-git/stm32-dev-debug.git "C:\Users\<你的用户名>\.claude\skills\stm32-dev-debug"
```

**macOS / Linux**

```bash
git clone https://github.com/LiXiaochen-git/stm32-dev-debug.git ~/.claude/skills/stm32-dev-debug
```

### 安装位置对照

| 作用域 | 路径 | 生效范围 |
|--------|------|----------|
| 用户级（全局） | Windows：`C:\Users\<用户名>\.claude\skills\stm32-dev-debug`<br>macOS/Linux：`~/.claude/skills/stm32-dev-debug` | 该用户的所有项目 |
| 项目级 | `<项目根>/.claude/skills/stm32-dev-debug` | 仅该仓库（适合随代码分发给团队） |

安装后目录内必须保留 `SKILL.md`（技能入口与元信息），其所在目录即为 `<skill目录>`。Claude Code 依据该文件的 YAML frontmatter（`name` / `description`）识别技能。

### 安装后验证（三步）

**第 1 步 —— 确认技能被识别**：启动 Claude Code，输入 `/skills`，或直接说"用 stm32-dev-debug 技能帮我搭一个 STM32F103C8 的工程"。若未触发，检查 `SKILL.md` 的 frontmatter 是否完整、目录层级是否为 `.claude/skills/<技能名>/SKILL.md`。

**第 2 步 —— 脚本可运行**：

```bash
python ~/.claude/skills/stm32-dev-debug/scripts/jlink_flash.py --help
```

**第 3 步 —— 工作区初始化**：

```bash
python ~/.claude/skills/stm32-dev-debug/scripts/init_workspace.py /tmp/skill_smoke_test
```

预期创建 `01_docs/`…`04_output/` 四个目录并复制两份文档模板。确认后 `rm -rf /tmp/skill_smoke_test` 清理。

> **Windows 控制台乱码**：若输出中的中文文件名显示为乱码，属正常现象——控制台默认 GBK 码页无法渲染 UTF-8，磁盘上的文件名实际正确。需要正常显示可先执行 `chcp 65001`。
>
> **路径含空格**：所有路径一律用双引号包裹，例如 `python "E:\GitRepository\AI\VS Code\stm32-dev-debug\scripts\jlink_flash.py" --jlink-dir "C:\Program Files\SEGGER\JLink"`。

### 更新与卸载

```bash
# 更新
cd ~/.claude/skills/stm32-dev-debug && git pull

# 查看当前版本
git log --oneline -1

# 卸载：删除该目录即可
rm -rf ~/.claude/skills/stm32-dev-debug
```

卸载不影响已创建的 `01_docs/`…`04_output/` 工作区。

### 触发方式

技能会被以下场景自动触发：

- **触发词**：STM32、单片机开发、嵌入式开发、固件开发、JLink 下载、烧录、嵌入式调试、开发板测试
- **典型请求**：
  - "帮我给 STM32F103C8 做一个 LED 闪烁的工程并烧录到板子上"
  - "用 JLink 把这个固件下载到开发板，然后跑一遍功能测试"
  - "串口输出不对，帮我定位问题并修复"

---

## 仓库结构

```
stm32-dev-debug/
├── SKILL.md                          # 技能入口：元信息 + 流水线定义（Claude 的行为依据）
├── README.md                         # 本文档：总览 + 流水线详解 + 安装说明
├── INSTALL.md                        # 完整安装说明：安装、验证、更新、卸载、CI、排错
├── assets/                           # 文档模板（init_workspace.py 自动复制到工作区）
│   ├── 开发输入确认-template.md
│   └── 测试计划-template.md
├── references/                       # 按需查阅的深度参考文档
│   ├── cubeide-headless-build.md     # STM32CubeIDE 命令行编译与报错处理
│   └── jlink-usage.md                # JLink Commander 用法、下载失败排查、自动化验证
└── scripts/                          # 可执行工具脚本
    ├── init_workspace.py             # 创建结构化工作区与文档模板
    └── jlink_flash.py                # 生成并执行 JLink Commander 烧录脚本
```

---

## 工作区目录结构

技能在**用户指定的项目根目录**下创建如下结构（由 `init_workspace.py` 一键生成，已存在的目录与文件不会被覆盖）：

```
<项目根目录>/
├── 01_docs/          # 文档：需求、设计、原理图副本、数据手册索引、开发输入确认单、测试计划
├── 02_tools/         # 工具：JLink 下载脚本、烧录配置、辅助工具
├── 03_code/          # 代码：STM32CubeIDE 工程所在目录
└── 04_output/        # 输出物：.elf/.bin/.hex 编译产物、烧录记录、测试报告、调试日志
```

每个子目录在首次创建时会附带一份 `README.md`，说明该目录的用途。

---

## 流水线总览

```
[阶段0] 初始化目录
    ↓
[阶段1] 交互式确认开发输入 ←── 门禁：输入清单未集齐禁止进入阶段2
    ↓
[阶段2] 确认软件架构（FreeRTOS / 裸机）
    ↓
[阶段3] 工程搭建
    ↓
[阶段4] 代码开发 + 同步编写测试计划
    ↓
[阶段5] 编译生成可执行文件
    ↓
[阶段6] JLink 下载到目标板
    ↓
[阶段7] 功能验证 ──失败──→ 调试修改 ──→ 回到阶段5（循环）
    ↓ 通过
[阶段8] 归档交付
```

---

## 阶段详解

### 阶段 0：初始化目录

```bash
python <skill目录>/scripts/init_workspace.py <项目根目录>
```

创建四个子目录，并放入 `01_docs/开发输入确认.md` 与 `01_docs/测试计划.md` 模板。重复执行安全。

### 阶段 1：交互式确认开发输入（门禁）

逐项收集并**实际验证**下列输入（路径类输入须确认文件/可执行文件真实存在，否则视为未收集）：

| # | 输入项 | 说明 | 验证方式 |
|---|--------|------|----------|
| 1 | 调试器安装目录 | JLink 安装路径，如 `C:\Program Files\SEGGER\JLink` | 确认 `JLink.exe` 存在 |
| 2 | 调试器型号与接口 | 如 J-Link V11 / OB，SWD 或 JTAG，速率 | 用户确认 |
| 3 | MCU 型号 | 精确到 JLink device 名称，如 `STM32F103C8` | 与用户确认 |
| 4 | 硬件原理图 | 原理图文件（PDF/图片） | 文件存在 |
| 5 | MCU 数据手册 | datasheet / RM 参考手册 | 文件存在 |
| 6 | 外围器件数据手册 | 板上除 MCU 外用到的芯片（传感器、收发器、电源等）手册，可多项 | 文件存在 |
| 7 | 功能需求 | 本轮要实现的功能点，逐条列出 | 用户确认 |

**门禁规则**：第 1、3、7 项为硬性必备项；4、5、6 若确实无法提供，需用户明确豁免并记录在确认单中，同时告知用户"寄存器级问题只能靠经验推断"的风险。全部处理完毕并输出确认单摘要、得到"确认开始"后才进入阶段 2。

### 阶段 2：确认软件架构

向用户确认是否使用 **FreeRTOS**：

- 任务多、需要优先级调度、延时/队列/信号量语义 → 建议 FreeRTOS
- 简单轮询 / 中断驱动的裸机逻辑 → 建议裸机，减小体积与复杂度

Claude 给出建议，最终由用户拍板。选择 FreeRTOS 时进一步确认 RTOS 版本/来源（默认建议 STM32Cube 集成的 CMSIS-RTOS v2）、任务划分与优先级。结果写入 `01_docs/设计说明.md`。

### 阶段 3：工程搭建（STM32CubeIDE）

- 在 `03_code/` 下创建或导入 STM32CubeIDE 工程（默认用 CubeMX 生成 `.ioc` + 初始化代码）
- 配置外设：时钟树、GPIO、UART/SPI/I2C/CAN/TIM、中断优先级；FreeRTOS 时配置任务与堆大小（默认宁大勿小，16KB 起）
- 编码规范：驱动层 / 应用层模块化拆分，寄存器配置与器件手册逐项核对

### 阶段 4：代码开发 + 同步编写测试计划

- 按功能需求逐条实现；**每实现一个功能点，立刻在 `01_docs/测试计划.md` 中补一条验证项**（验证步骤、预期现象、判定标准、所需仪器/接线）
- 优先设计可自动化的验证：UART 打印关键状态、LED 心跳指示等
- 自检：至少零编译错误，关键宏与时钟配置同数据手册核对

### 阶段 5：编译生成可执行文件

```bash
stm32cubeide.exe --launcher.suppressErrors -nosplash \
  -application org.eclipse.cdt.managedbuilder.core.headlessbuild \
  -data <workspace目录> -import <工程目录> -cleanBuild <工程名>
```

产物（`.elf/.bin/.hex`）复制到 `04_output/`，文件名带时间戳以便回滚对比。**编译未通过禁止进入下载阶段。**

### 阶段 6：JLink 下载到目标板

```bash
python <skill目录>/scripts/jlink_flash.py --jlink-dir "<JLink安装目录>" \
  --device <MCU型号> --interface SWD --speed 4000 \
  --file <04_output下的 .hex 或 .elf>
```

下载成功后记录到 `04_output/烧录记录.md`：时间、固件版本、JLink 日志摘要。

### 阶段 7：功能验证与循环调试（核心闭环）

1. 按 `01_docs/测试计划.md` **逐项**验证，记录通过/失败、实际现象、证据（串口日志、测量值）
2. 有失败项 → 定位（串口打印/断点缩小范围，核对原理图与数据手册）→ 改代码 → 回到阶段 5 重新编译 → 阶段 6 重新下载 → 重测失败项并**回归已通过项**
3. 每轮在 `04_output/调试日志.md` 追加：失败现象、原因分析、修改内容、验证结果
4. 连续 3 轮同一问题未收敛 → 停下来向用户汇报已排除项与候选原因，请求人工介入（如示波器测量）
5. 全部通过 → 生成 `04_output/测试报告.md`

### 阶段 8：归档交付

归齐 `04_output/`（最终固件、测试报告、调试日志）与 `01_docs/`（确认单、设计说明、测试计划），并向用户汇报：功能实现情况、测试结果汇总、遗留问题与建议。

---

## 脚本说明

### `scripts/init_workspace.py`

创建结构化工作区与文档模板。

```bash
python scripts/init_workspace.py <项目根目录>
```

- 幂等：目录与文件已存在时不覆盖
- 输出每个新建目录与复制的模板路径
- 退出码 0 表示工作区就绪

### `scripts/jlink_flash.py`

生成 J-Link Commander 命令脚本并执行烧录。

```bash
python scripts/jlink_flash.py --jlink-dir "C:\Program Files\SEGGER\JLink" \
    --device STM32F103C8 --interface SWD --speed 4000 \
    --file build\app.hex \
    [--base-addr 0x08000000] [--output-dir 02_tools] [--verify-only]
```

| 参数 | 说明 |
|------|------|
| `--jlink-dir` | JLink 安装目录；未找到 `JLink.exe` 时回退查找 `C:\Program Files\SEGGER\JLink` 等常见路径 |
| `--device` | JLink device 名，必须精确（如 `STM32F103C8`） |
| `--interface` | `SWD`（默认）或 `JTAG` |
| `--speed` | 接口速率 kHz，默认 `4000` |
| `--file` | 固件路径，支持 `.hex` / `.elf` / `.bin` |
| `--base-addr` | `.bin` 必填，如 `0x08000000` |
| `--output-dir` | 保存生成的 `.jlink` 脚本与日志（带时间戳） |
| `--verify-only` | 只校验不烧录 |

- 退出码 `0` = 成功，`1` = 烧录失败，`2` = 参数/环境错误
- 完整 J-Link 日志打印到 stdout，便于上层解析错误
- 成功判定要求日志中同时出现 `Downloading`/`Verifying` 等标志，否则按失败处理

---

## 参考资料

### `references/cubeide-headless-build.md`

- `stm32cubeide.exe` 定位（`C:\ST\stm32cubeide_<版本>\`）
- Headless 编译参数详解：`-data`（须独立 workspace，避免与图形 IDE 抢占）、`-import`、`-cleanBuild`
- 编译产物定位与 `arm-none-eabi-objcopy` 生成 bin/hex
- 常见问题表：JVM 崩溃/workspace 锁定、`Import failed`、头文件找不到、编译通过但跑飞（向量表偏移）、undefined reference
- 构建成功判定：退出码 0 + `Build Finished` + 无 `error:`，不允许带 `warning: implicit declaration`

### `references/jlink-usage.md`

- JLink Commander 命令脚本模板与 `-device/-if/-speed/-autoconnect` 参数
- `-device` 名称必须与 SEGGER 支持列表一致（可查 `DeviceSupport` 目录）
- 下载失败排查顺序：物理连接 → 单独连接测试（降速至 1000/100 kHz）→ 供电 → 读保护 RDP → 复位策略 → 占用冲突
- 烧录成功的三条硬性判据：`Cortex-M... identified`、`Downloading/Programming`、`Verifying... O.K.`
- 四种自动化验证手段：串口日志（pyserial 断言）、JLink RTT、GPIO 电平、JLink 回读内存断言
- 调试纪律：一次只改一个疑点、固件版本可追溯、修复后全表回归

---

## 文档模板

| 模板 | 落地为 | 内容 |
|------|--------|------|
| `assets/开发输入确认-template.md` | `01_docs/开发输入确认.md` | 7 项输入表（含验证结果与勾选框）、豁免记录、功能需求清单、确认结论 |
| `assets/测试计划-template.md` | `01_docs/测试计划.md` | 环境信息、测试项表（ID/功能/步骤/预期/判定/结果）、自动化验证方式、回归要求 |

---

## 环境依赖

| 依赖 | 说明 |
|------|------|
| Python 3 | 运行 `scripts/` 下的脚本，无需第三方库 |
| SEGGER J-Link 软件包 | 提供 `JLink.exe`，含 `DeviceSupport` 设备列表 |
| STM32CubeIDE | 提供 `stm32cubeide.exe` 与 `arm-none-eabi` 工具链 |
| STM32 开发板 + J-Link 调试器 | 硬件；SWD 4 线（SWDIO/SWCLK/GND/3V3）+ 供电 |
| 串口工具 / pyserial | 可选，用于下载后自动化日志采集 |

---

## 常见问题

**Q：JLink 报 `Unknown device` 怎么办？**
`-device` 必须使用 SEGGER 支持列表中的精确名称（如 `STM32F103C8` 而不是 `STM32F103C8T6`），可在 JLink 安装目录的 `DeviceSupport` 中查询。

**Q：Headless 编译报 JVM 崩溃或 workspace 被锁？**
`-data` 指向的 workspace 正被图形版 CubeIDE 占用。改用独立目录（如 `<项目根>/04_output/.build_workspace`）或关闭 IDE。

**Q：烧录成功但板子跑飞？**
优先核对启动文件、向量表偏移（`SCB->VTOR`）、链接脚本 Flash 起始地址与 bootloader 偏移。

**Q：怎么自动判定"功能正常"而不是靠人眼看？**
在测试计划中把判定标准写成串口关键字断言、RTT 日志、GPIO 电平或 JLink 内存回读，脚本化执行并记录证据。

**Q：缺少数据手册 / 原理图能开工吗？**
可以，但需要用户明确豁免并记入确认单；此后寄存器级与引脚级判断只能依靠经验推断，风险须提前告知用户。

**Q：脚本能否重复执行？**
可以。`init_workspace.py` 幂等；`jlink_flash.py` 每次烧录生成带时间戳的脚本与日志，便于多版本对比与回滚。

**Q：安装后技能没有被触发？**
检查三点：目录层级是否为 `.claude/skills/<技能名>/SKILL.md`；`SKILL.md` 的 YAML frontmatter 是否包含 `name` 与 `description`；改动技能目录后是否重启了 Claude Code 会话。详细排查见 [INSTALL.md §8](INSTALL.md#8-常见安装问题)。

**Q：`python` 命令在 Windows 上找不到？**
用 `py` 启动器或指定完整路径：`py "C:\Users\<用户名>\.claude\skills\stm32-dev-debug\scripts\init_workspace.py" <项目根>`。

---

## 相关文档

| 文档 | 内容 |
|------|------|
| [README.md](README.md) | 技能总览、流水线各阶段详解、脚本与参考资料（本文） |
| [INSTALL.md](INSTALL.md) | 完整安装说明：前置条件、安装方式、三步验证、更新与卸载、团队分发与 CI、安装排错 |
| [SKILL.md](SKILL.md) | 技能入口与 Claude 的行为定义 |
| [references/cubeide-headless-build.md](references/cubeide-headless-build.md) | STM32CubeIDE 命令行编译与报错处理 |
| [references/jlink-usage.md](references/jlink-usage.md) | JLink Commander 用法、下载失败排查、自动化验证手段 |
