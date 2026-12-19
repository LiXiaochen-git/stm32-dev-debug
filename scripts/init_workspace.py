#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Initialize a structured STM32 development workspace.

Creates the standard four-directory layout:
    01_docs/   documents (requirements, design, schematics copy, datasheet index)
    02_tools/  tools (JLink scripts, flashing configs, utilities)
    03_code/   code (STM32CubeIDE projects)
    04_output/ build artifacts (.elf/.bin/.hex), test reports, debug logs

Also copies document templates into 01_docs/. Existing files are never overwritten.

Usage:
    python init_workspace.py <project_root>
"""
import argparse
import os
import shutil
import sys

TEMPLATES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

DIRS = ["01_docs", "02_tools", "03_code", "04_output"]

TEMPLATES = {
    "开发输入确认-template.md": os.path.join("01_docs", "开发输入确认.md"),
    "测试计划-template.md": os.path.join("01_docs", "测试计划.md"),
}

README = {
    "02_tools": "存放调试器脚本、烧录配置、辅助工具。JLink 烧录脚本由 jlink_flash.py 生成到此处。",
    "03_code": "存放 STM32CubeIDE 工程（.ioc 与工程文件）。",
    "04_output": "存放编译产物（.elf/.bin/.hex，建议带时间戳归档）、烧录记录、测试报告、调试日志。",
}


def main():
    parser = argparse.ArgumentParser(description="Create structured STM32 dev workspace")
    parser.add_argument("project_root", help="Project root directory")
    args = parser.parse_args()

    root = os.path.abspath(args.project_root)
    if not os.path.isdir(root):
        os.makedirs(root, exist_ok=True)
        print(f"[init] created project root: {root}")

    created = []
    for d in DIRS:
        path = os.path.join(root, d)
        if not os.path.isdir(path):
            os.makedirs(path, exist_ok=True)
            created.append(d)
            print(f"[init] created: {d}/")
        if d in README:
            readme = os.path.join(path, "README.md")
            if not os.path.exists(readme):
                with open(readme, "w", encoding="utf-8") as f:
                    f.write(f"# {d}\n\n{README[d]}\n")

    for src_name, dst_rel in TEMPLATES.items():
        src = os.path.join(TEMPLATES_DIR, src_name)
        dst = os.path.join(root, dst_rel)
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.copyfile(src, dst)
            print(f"[init] template copied: {dst_rel}")

    if not created:
        print("[init] all directories already exist, nothing to do.")
    print(f"[init] workspace ready: {root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
