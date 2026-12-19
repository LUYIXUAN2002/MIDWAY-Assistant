#!/bin/sh
# Build the Windows x64 launcher on x86-64 Linux with GCC, GNU binutils and Python 3.
set -eu
cd "$(dirname "$0")"
python3 build.py
as data.s -o data.o
gcc -O2 -ffreestanding -mabi=ms -fshort-wchar -mno-red-zone -fno-asynchronous-unwind-tables -fno-ident -fno-stack-protector -c launcher.c
ld -mi386pep --subsystem windows --entry entry --section-start .idata=0x140006000 --section-start .rsrc=0x140007000 -o "MIDWAY Assistant.exe" launcher.o data.o
