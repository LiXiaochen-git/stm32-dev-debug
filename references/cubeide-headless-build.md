# STM32CubeIDE 命令行（Headless）编译指南

STM32CubeIDE 基于 Eclipse CDT，支持无界面命令行编译，适合自动化构建。

## 定位 stm32cubeide.exe

Windows 默认安装路径通常为：

```
C:\ST\stm32cubeide_<版本>\stm32cubeide.exe
例如：C:\ST\stm32cubeide_1.15.1\stm32cubeide.exe
```

若找不到，用 Glob/搜索在 `C:\ST\`、`C:\Program Files\STMicroelectronics\` 下查找 `stm32cubeide.exe`；仍找不到时请用户提供安装目录（此项应记录在开发输入确认单中）。

## Headless 编译命令

```bash
"<stm32cubeide.exe 路径>" --launcher.suppressErrors -nosplash \
  -application org.eclipse.cdt.managedbuilder.core.headlessbuild \
  -data "<workspace目录>" \
  -import "<工程目录>" \
  -cleanBuild "<工程名>"
```

参数说明：

- `-data`：Eclipse workspace 目录。**必须独立于用户日常 workspace**，建议用 `<项目根>/04_output/.build_workspace`，避免占用用户 IDE 的 workspace（被占用时会启动失败）。
- `-import`：首次构建时导入工程（`03_code/` 下含 `.project` 的目录）；已导入过可省略。
- `-cleanBuild`：清理后全量构建，取值为工程名（`.project` 里的 `<name>`，通常与目录同名）。也可用 `-build` 做增量构建。
- 多配置工程可用 `工程名/配置名` 指定，如 `MyProj/Debug`。

## 编译产物定位

产物在工程目录的构建输出子目录中：

```
03_code/<工程>/<配置如 Debug>/<工程名>.elf
03_code/<工程>/<配置如 Debug>/<工程名>.bin / .hex   （需在工程属性中开启生成，或用 arm-none-eabi-objcopy 转换）
```

用 objcopy 生成 bin/hex（GCC 工具链随 CubeIDE 附带）：

```bash
"<CubeIDE插件目录>\com.st.stm32cube.ide.mcu.externaltools.make.win32_*\tools\bin\arm-none-eabi-objcopy.exe" -O binary app.elf app.bin
```

更简单的做法：在 CubeIDE 工程属性 → C/C++ Build → Settings → Tool Settings → Build Steps 中添加 objcopy 后处理。产物一律复制到 `04_output/`，文件名带时间戳：`app_20260101_1530.elf`。

## 常见问题

| 现象 | 处理 |
|------|------|
| JVM 崩溃 / workspace 锁定 | `-data` 指向的 workspace 被图形 IDE 占用；换独立 workspace 或关闭 IDE |
| `Import failed` | 工程目录缺 `.project`；确认用 CubeIDE 导出的工程结构，或先用 CubeMX 生成 |
| 头文件找不到 | `.ioc` 改动后未重新生成代码；在 CubeMX 中 Generate Code，或检查 Include paths |
| 编译通过但烧录后跑飞 | 核对启动文件、向量表偏移（VTOR/SCB->VTOR）、链接脚本 Flash 起始地址与 bootloader 偏移 |
| undefined reference | 检查源文件是否加入构建、外设 HAL 驱动是否勾选 |

## 构建成功的判定

以命令退出码 0 且输出中出现 `Build Finished`、无 `error:` 为准；警告建议逐个消除，不允许带 `warning: implicit declaration`（通常是 HAL 句柄/头文件问题，运行期表现为诡异行为）。
