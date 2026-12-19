# 安装说明

本文档说明如何把 `stm32-dev-debug` 技能安装到你的 Claude Code 环境，并完成安装后的验证。

> 只想快速上手？直接看 [§2 快速安装](#2-快速安装推荐) 和 [§4 安装后验证](#4-安装后验证)。
> 需要团队分发、CI 集成或排查安装失败，见 [§6](#6-团队分发与持续集成) 与 [§8 常见安装问题](#8-常见安装问题)。

---

## 目录

- [1. 前置条件](#1-前置条件)
- [2. 快速安装（推荐）](#2-快速安装推荐)
- [3. 其他安装方式](#3-其他安装方式)
- [4. 安装后验证](#4-安装后验证)
- [5. 更新与版本管理](#5-更新与版本管理)
- [6. 团队分发与持续集成](#6-团队分发与持续集成)
- [7. 卸载](#7-卸载)
- [8. 常见安装问题](#8-常见安装问题)

---

## 1. 前置条件

### 1.1 必需

| 项 | 最低要求 | 检查方法 |
|----|----------|----------|
| Claude Code CLI | 已安装并可正常启动 | 终端执行 `claude --version` |
| Git | 任意近期版本 | `git --version` |
| Python | 3.8+（仅运行 `scripts/` 时需要） | `python --version` |

### 1.2 硬件与工具链（执行完整流程时需要）

| 项 | 说明 | 检查方法 |
|----|------|----------|
| SEGGER J-Link 软件包 | 提供 `JLink.exe` 与 `DeviceSupport` 设备列表 | `C:\Program Files\SEGGER\JLink\JLink.exe` 是否存在 |
| J-Link 调试器 | 硬件探针（OB / V11 等） | 插上后设备管理器中可见 J-Link |
| STM32 开发板 | 目标板 + SWD 4 线（SWDIO/SWCLK/GND/3V3） | — |
| STM32CubeIDE | 提供 `stm32cubeide.exe` 与 `arm-none-eabi` 工具链 | `C:\ST\stm32cubeide_<版本>\stm32cubeide.exe` 是否存在 |
| 串口工具 | 可选，用于下载后采集日志 | `pyserial`（`pip install pyserial`）或任意串口助手 |

### 1.3 一键环境自检

在任意目录执行下面这条命令，一次性检查 Python、Git、JLink、CubeIDE 是否就位：

```bash
python -c "import os,sys,glob;print('Python      :',sys.version.split()[0]);print('Git         :',os.popen('git --version').read().strip() or 'NOT FOUND');j=glob.glob(r'C:\Program Files*\SEGGER\JLink\JLink.exe');print('JLink.exe   :',j[0] if j else 'NOT FOUND');c=glob.glob(r'C:\ST\stm32cubeide_*\stm32cubeide.exe');print('CubeIDE     :',c[0] if c else 'NOT FOUND')"
```

输出示例：

```
Python      : 3.13.1
Git         : git version 2.47.1
JLink.exe   : C:\Program Files\SEGGER\JLink\JLink.exe
CubeIDE     : C:\ST\stm32cubeide_1.15.1\stm32cubeide.exe
```

> JLink / CubeIDE 未检测到不影响技能安装，只是暂时无法执行烧录与编译阶段。

---

## 2. 快速安装（推荐）

**git clone 到用户级技能目录** —— 全局可用，所有项目都能触发，且便于后续 `git pull` 更新。

### Windows

```bash
git clone https://github.com/LiXiaochen-git/stm32-dev-debug.git "C:\Users\<你的用户名>\.claude\skills\stm32-dev-debug"
```

### macOS / Linux

```bash
git clone https://github.com/LiXiaochen-git/stm32-dev-debug.git ~/.claude/skills/stm32-dev-debug
```

### 安装位置对照表

| 作用域 | 路径 | 生效范围 |
|--------|------|----------|
| 用户级（全局） | Windows：`C:\Users\<用户名>\.claude\skills\stm32-dev-debug`<br>macOS/Linux：`~/.claude/skills/stm32-dev-debug` | 该用户的所有项目 |
| 项目级 | `<项目根>/.claude/skills/stm32-dev-debug` | 仅该仓库 |

### 验证目录结构

安装后技能目录应包含：

```
~/.claude/skills/stm32-dev-debug/
├── SKILL.md                    # 必需：技能入口
├── README.md
├── INSTALL.md
├── assets/
│   ├── 开发输入确认-template.md
│   └── 测试计划-template.md
├── references/
│   ├── cubeide-headless-build.md
│   └── jlink-usage.md
└── scripts/
    ├── init_workspace.py
    └── jlink_flash.py
```

> `SKILL.md` 必须位于技能目录**根部**——Claude Code 依据该文件的 YAML frontmatter（`name` / `description`）识别技能。

---

## 3. 其他安装方式

### 3.1 直接复制（无 Git 环境）

已下载 ZIP 时，把整个 `stm32-dev-debug` 文件夹复制到目标目录即可：

```bash
# Windows
xcopy /E /I "下载路径\stm32-dev-debug" "C:\Users\<你的用户名>\.claude\skills\stm32-dev-debug"

# macOS / Linux
cp -r stm32-dev-debug ~/.claude/skills/
```

代价是无法用 `git pull` 更新（见 [§5](#5-更新与版本管理)）。

### 3.2 项目级安装（团队共享）

把技能目录提交进项目仓库，随代码一起分发：

```bash
cd <你的项目根目录>
mkdir -p .claude/skills
git clone https://github.com/LiXiaochen-git/stm32-dev-debug.git .claude/skills/stm32-dev-debug
rm -rf .claude/skills/stm32-dev-debug/.git   # 去掉嵌套 git 仓库
```

优点：新人 clone 项目即自动获得该技能，无需单独安装。适合内部团队。

### 3.3 作为 Plugin 分发（可选进阶）

本仓库当前是**独立技能仓库**形态。若要以 Claude Code Plugin 形式分发（可统一版本管理、支持 `/plugin` 开关），需要额外补齐插件结构：

```
.claude-plugin/plugin.json      # 插件清单
skills/stm32-dev-debug/         # 技能本体（把本仓库内容整体放进此目录）
```

可用 Claude Code 内置的 `plugin-authoring` 技能生成符合规范的清单文件。

> 日常使用不必走这条路——§2 的方式最省事。

---

## 4. 安装后验证

按顺序执行三步，全部通过即安装成功。

### 第 1 步：确认技能已被识别

启动 Claude Code，在会话中输入：

```
/skills
```

或在对话中直接说：

```
用 stm32-dev-debug 技能帮我搭建一个 STM32F103C8 的工程
```

Claude Code 加载本技能时，会读取 `SKILL.md` 并按阶段 0 开始创建工作区目录。

> 若未触发，检查 `SKILL.md` 的 YAML frontmatter 是否完整（`name` 与 `description` 必填），以及技能目录是否放在 `.claude/skills/` 下。

### 第 2 步：测试脚本可运行

```bash
# 帮助信息正常输出即表示脚本可执行
python ~/.claude/skills/stm32-dev-debug/scripts/jlink_flash.py --help
```

Windows 下若 `~/.claude/...` 路径不被 bash 识别，展开为实际路径：

```bash
python "C:\Users\<你的用户名>\.claude\skills\stm32-dev-debug\scripts\jlink_flash.py" --help
```

### 第 3 步：测试工作区初始化

```bash
python ~/.claude/skills/stm32-dev-debug/scripts/init_workspace.py /tmp/skill_smoke_test
```

> Git Bash / macOS / Linux 下 `~` 可直接展开。在 **Windows 的 cmd 或 PowerShell** 中 `~` 不生效，请改用完整路径：
>
> ```powershell
> python "C:\Users\<你的用户名>\.claude\skills\stm32-dev-debug\scripts\init_workspace.py" "D:\tmp\skill_smoke_test"
> ```

预期输出：

```
[init] created project root: /tmp/skill_smoke_test
[init] created: 01_docs/
[init] created: 02_tools/
[init] created: 03_code/
[init] created: 04_output/
[init] template copied: 01_docs/开发输入确认.md
[init] template copied: 01_docs/测试计划.md
[init] workspace ready: /tmp/skill_smoke_test
```

确认目录与文件就位后清理：

```bash
rm -rf /tmp/skill_smoke_test
```

> **Windows 控制台乱码说明**：若输出的中文文件名显示为 `��������ȷ��.md` 之类的乱码，属正常现象——Windows 控制台默认 GBK（CP936）码页无法渲染 UTF-8 中文，而磁盘上的**文件名实际是正确的**。需要正常显示可先执行 `chcp 65001` 切换到 UTF-8。

### 可选：实测烧录链路

若硬件就位，可做一次端到端自检：

```bash
python ~/.claude/skills/stm32-dev-debug/scripts/jlink_flash.py \
  --jlink-dir "C:\Program Files\SEGGER\JLink" \
  --device STM32F103C8 --interface SWD --speed 1000 \
  --file <你的.hex或.elf> --verify-only
```

`--verify-only` 只校验不烧录，无副作用。日志中同时出现 `Cortex-M... identified`、`Verifying... O.K.` 才算链路正常。

---

## 5. 更新与版本管理

### git 方式（推荐）

```bash
cd ~/.claude/skills/stm32-dev-debug
git pull
```

更新后建议重跑 [§4](#4-安装后验证) 的第 2、3 步确认脚本未受影响。

### 固定版本

```bash
# 查看可用版本
git tag -l

# 切换到指定版本
git checkout v1.0.0
```

### 查看当前版本

```bash
cd ~/.claude/skills/stm32-dev-debug
git log --oneline -1
```

---

## 6. 团队分发与持续集成

### 团队统一版本

在内部 Git 仓库中镜像本技能，并通过子模块或固定 commit 引入：

```bash
git submodule add https://github.com/LiXiaochen-git/stm32-dev-debug.git \
  .claude/skills/stm32-dev-debug
```

或用固定 commit 锁定版本，保证所有人环境一致：

```bash
git submodule update --init --recursive
```

### CI 中执行编译验证

技能脚本无第三方依赖，可直接在 CI 中运行：

```yaml
# .github/workflows/smoke.yml（示例）
- name: Verify skill scripts
  run: |
    python scripts/init_workspace.py "$RUNNER_TEMP/ws"
    python scripts/jlink_flash.py --help
```

### 建议提交到 `.gitignore` 的内容

技能本体应纳入版本管理；以下属于本地产物，**不要**提交：

```gitignore
# 工作区产物
04_output/
02_tools/flash_*.jlink
02_tools/flash_*.log
```

---

## 7. 卸载

### git 方式

```bash
cd ~/.claude/skills/stm32-dev-debug
cd ..
rm -rf stm32-dev-debug
```

### Windows

在资源管理器中删除 `C:\Users\<你的用户名>\.claude\skills\stm32-dev-debug` 即可。

卸载不影响已创建的 `01_docs/`…`04_output/` 工作区目录，需要时自行删除。

---

## 8. 常见安装问题

### 技能没有被触发

1. **目录层级不对** — 必须是 `.claude/skills/<技能名>/SKILL.md`，`SKILL.md` 不能多套一层目录。
2. **frontmatter 损坏** — `SKILL.md` 开头必须是完整的 YAML frontmatter，包含 `name` 和 `description`：

   ```yaml
   ---
   name: stm32-dev-debug
   description: STM32 MCU 嵌入式软件开发与调试全流程系统。……
   ---
   ```

3. **会话缓存** — 改动技能目录后重启 Claude Code 会话再试。
4. **描述未覆盖关键词** — `description` 字段决定何时自动加载，若未提及"JLink""烧录""STM32"等词，触发率会下降。

### `python` 命令不存在

Windows 上 Python 未加入 PATH，或安装了多个版本：

```bash
# 使用 py 启动器
py "C:\Users\<你的用户名>\.claude\skills\stm32-dev-debug\scripts\init_workspace.py" <项目根>

# 或指定完整路径
"C:\Python313\python.exe" "C:\Users\<你的用户名>\.claude\skills\stm32-dev-debug\scripts\init_workspace.py" <项目根>
```

### 路径中包含空格或中文

路径含空格是常见踩坑点（例如 `E:\GitRepository\AI\VS Code\...`）。**所有脚本与命令中的路径一律用双引号包裹**：

```bash
# 正确
python "E:\GitRepository\AI\VS Code\stm32-dev-debug\scripts\jlink_flash.py" --jlink-dir "C:\Program Files\SEGGER\JLink" --file "D:\my proj\app.hex"

# 错误：未加引号会被拆成多个参数
python E:\GitRepository\AI\VS Code\stm32-dev-debug\scripts\jlink_flash.py ...
```

Python 3.6+ 的 `subprocess` 在 Windows 上对含空格路径会自动加引号，无需额外处理；但**你自己在命令行里手敲时必须加引号**。

### `JLink.exe` 找不到

脚本会依次尝试：`--jlink-dir` 指定目录 → `C:\Program Files\SEGGER\JLink\` → `C:\Program Files (x86)\SEGGER\JLink\`。都找不到时：

- 确认 SEGGER J-Link 软件包已安装（仅安装驱动不算）
- 用 `--jlink-dir` 显式指定真实路径
- 注意 J-Link 的位数与目录版本后缀（如 `JLink_V790`）

### `Unknown device` 错误

`--device` 必须用 SEGGER 支持列表中的**精确名称**（`STM32F103C8` 而非 `STM32F103C8T6`）。查询方式：

```bash
# 列出安装目录下的设备支持文件
ls "C:\Program Files\SEGGER\JLink\DeviceSupport" | head -50
```

或用 JLink 交互式命令 `ShowEmuList` / 查看 SEGGER 官网器件列表。

### 下载失败（`Cannot connect`）

按 [references/jlink-usage.md](references/jlink-usage.md) 的排查顺序逐项检查：物理连线 → 降速到 1000/100 kHz → 供电 → 读保护 RDP → 复位策略 → 端口占用。

### Headless 编译报 JVM 崩溃 / workspace 被锁

`-data` 指向的 workspace 被图形版 CubeIDE 占用。改用独立目录：

```bash
-data "<项目根>/04_output/.build_workspace"
```

或先关闭图形版 IDE 再编译。详见 [references/cubeide-headless-build.md](references/cubeide-headless-build.md)。

---

## 相关文档

- [README.md](README.md) —— 技能总览、流水线各阶段详解、脚本与参考资料
- [SKILL.md](SKILL.md) —— 技能入口与 Claude 的行为定义
- [references/cubeide-headless-build.md](references/cubeide-headless-build.md) —— CubeIDE 命令行编译
- [references/jlink-usage.md](references/jlink-usage.md) —— JLink 用法与下载排查
