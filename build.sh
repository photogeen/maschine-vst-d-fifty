#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 params.py
python3 table.py
dest="SD/Native Instruments/VST/D-FIFTY.vst3/Contents"
mkdir -p "$dest/x86_64-linux" "$dest/Resources/ROMs" "$dest/Resources/Banks"
mkdir -p target/engine
for f in bridge.cpp;do
 ./zigcc -std=gnu++17 -fno-exceptions -fno-rtti -Iupstream -DD5_HOST_BUILD -O3 -fPIC -fvisibility=hidden -fwrapv -c "$f" -o "target/engine/$(basename "$f").o"
done
zig ar rcs target/engine/libdfifty.a target/engine/*.cpp.o
export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER="$PWD/zigcc"
cargo build --locked --release --target x86_64-unknown-linux-gnu --lib --example probe
cp target/x86_64-unknown-linux-gnu/release/libdfifty.so "$dest/x86_64-linux/D-FIFTY.so"
