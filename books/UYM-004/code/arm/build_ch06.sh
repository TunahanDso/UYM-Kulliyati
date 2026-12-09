#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT
clang --version
ld.lld --version
flags=(--target=arm-none-eabi -mcpu=cortex-m4 -mthumb)
clang "${flags[@]}" -c ch05_startup.S -o "$out/startup.o"
clang "${flags[@]}" -ffreestanding -fno-builtin -fno-unwind-tables \
  -fno-asynchronous-unwind-tables -Os -Wall -Wextra -Werror \
  -c ch06_app.c -o "$out/app.o"
ld.lld -T ch06_memory.ld -Map="$out/app.map" "$out/startup.o" "$out/app.o" -o "$out/app.elf"
python3 ../../tools/check_ch06_elf.py "$out/app.elf"
readelf -h -S -l "$out/app.elf"
printf '.section .bss.overflow,"aw",%%nobits\n.space 131072\n' > "$out/overflow.S"
clang "${flags[@]}" -c "$out/overflow.S" -o "$out/overflow.o"
if ld.lld -T ch06_memory.ld "$out/startup.o" "$out/app.o" "$out/overflow.o" -o "$out/overflow.elf" >"$out/error.log" 2>&1; then
  echo 'unexpected link success' >&2
  exit 1
fi
grep -E 'RAM/stack overlap|overflowed|will not fit' "$out/error.log"
echo 'ch06: positive ELF and negative overflow tests PASS'
