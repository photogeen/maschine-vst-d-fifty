#!/bin/sh
set -eu
python3 table.py
python3 params.py
mkdir -p target/mac/bin "SD/Native Instruments/VST/D-FIFTY.vst3/Contents/Resources"
ln -sfn "$PWD/SD/Native Instruments/VST/D-FIFTY.vst3/Contents/Resources" target/mac/Resources
for f in bridge.cpp;do
 clang++ -std=c++17 -Iupstream -DD5_HOST_BUILD -O2 -fPIC -fwrapv ${TESTFLAGS:-} -c "$f" -o "target/mac/$(basename "$f").o"
done
ar rcs target/mac/libdfifty.a target/mac/*.cpp.o
cargo build --locked --release --example probe --lib
cp target/release/libdfifty.dylib target/mac/bin/
target/release/examples/probe ./target/mac/bin/libdfifty.dylib "$@"
