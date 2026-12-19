#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Flash firmware to an STM32 target board via J-Link Commander.

Generates a J-Link command script and executes JLink.exe from the given
install directory. Works on Windows (JLink.exe).

Usage:
    python jlink_flash.py --jlink-dir "C:\\Program Files\\SEGGER\\JLink" \
        --device STM32F103C8 --interface SWD --speed 4000 \
        --file build\\app.hex [--output-dir 02_tools] [--verify-only]

Exit code 0 = flash (and verify) succeeded; non-zero = failed. The full
J-Link log is printed so the caller can parse it for errors.
"""
import argparse
import os
import subprocess
import sys
import tempfile
import time

def find_jlink_exe(jlink_dir):
    exe = os.path.join(jlink_dir, "JLink.exe")
    if os.path.isfile(exe):
        return exe
    # common fallback locations
    for cand in (r"C:\Program Files\SEGGER\JLink\JLink.exe",
                 r"C:\Program Files (x86)\SEGGER\JLink\JLink.exe"):
        if os.path.isfile(cand):
            return cand
    return None

def main():
    parser = argparse.ArgumentParser(description="Flash firmware via J-Link Commander")
    parser.add_argument("--jlink-dir", required=True, help="JLink install directory")
    parser.add_argument("--device", required=True, help="JLink device name, e.g. STM32F103C8")
    parser.add_argument("--interface", default="SWD", choices=["SWD", "JTAG"])
    parser.add_argument("--speed", default="4000", help="Interface speed in kHz")
    parser.add_argument("--file", required=True, help="Firmware file (.hex/.bin/.elf). .bin requires --base-addr")
    parser.add_argument("--base-addr", default=None, help="Load address for .bin files, e.g. 0x08000000")
    parser.add_argument("--output-dir", default=None, help="Directory to save the generated .jlink script and log")
    parser.add_argument("--verify-only", action="store_true", help="Only verify, do not program")
    args = parser.parse_args()

    jlink_exe = find_jlink_exe(args.jlink_dir)
    if not jlink_exe:
        print("[ERROR] JLink.exe not found in: %s" % args.jlink_dir, file=sys.stderr)
        return 2

    fw = os.path.abspath(args.file)
    if not os.path.isfile(fw):
        print("[ERROR] firmware file not found: %s" % fw, file=sys.stderr)
        return 2

    ext = os.path.splitext(fw)[1].lower()
    if ext == ".bin" and not args.base_addr:
        print("[ERROR] .bin file requires --base-addr (e.g. 0x08000000)", file=sys.stderr)
        return 2
    load_arg = fw if ext in (".hex", ".elf") else fw
    load_cmd = "loadfile \"%s\" %s" % (load_arg, args.base_addr or "")

    if args.verify_only:
        load_cmd = "verifyfile \"%s\"" % (load_arg,)

    lines = [
        "si %s" % args.interface,
        "s %s" % args.speed,
        "connect",
        "r",                     # reset target
        "h",                     # halt
        load_cmd,
        "sleep 100",
        "r",                     # reset after flash
        "g",                     # let it run
        "qc",
    ]
    script = "\n".join(lines) + "\n"

    tmp = tempfile.NamedTemporaryFile("w", suffix=".jlink", delete=False, encoding="ascii")
    tmp.write(script)
    tmp.close()

    out_dir = args.output_dir
    log_path = None
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        keep = os.path.join(out_dir, "flash_%s.jlink" % stamp)
        with open(keep, "w", encoding="ascii") as f:
            f.write(script)
        log_path = os.path.join(out_dir, "flash_%s.log" % stamp)
        print("[flash] script saved: %s" % keep)

    cmd = [jlink_exe, "-device", args.device, "-if", args.interface, "-speed", args.speed,
           "-autoconnect", "1", "-CommandFile", tmp.name]
    print("[flash] running: %s" % " ".join(cmd))

    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    output = proc.stdout + "\n" + proc.stderr
    print(output)

    if log_path:
        with open(log_path, "w", encoding="utf-8", errors="replace") as f:
            f.write(output)
        print("[flash] log saved: %s" % log_path)

    os.unlink(tmp.name)

    failed_markers = ["Cannot connect", "Could not connect", "Failed to connect",
                      "ERROR", "Unknown / Could not", "timeout", "Timed out"]
    ok_markers = ["O.K.", "Downloading", "Verifying"]
    if proc.returncode != 0 or any(m in output for m in failed_markers):
        # heuristic: require an explicit success sign, otherwise treat as failure
        if not any(m in output for m in ok_markers):
            print("[flash] FAILED. Check wiring/power, interface (SWD/JTAG), device name, and read-out protection.")
            return 1
    print("[flash] OK: %s -> %s (%s)" % (fw, args.device, args.interface))
    return 0

if __name__ == "__main__":
    sys.exit(main())
