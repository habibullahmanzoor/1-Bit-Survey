#!/usr/bin/env bash
# Link score.cpp against the static libraries of the bitnet.cpp build used in Arm B
# (BitNet/build-static, including the squared-ReLU fix), with that build's flags.
set -euo pipefail
cd "$(dirname "$0")"
CXX="${CXX:-C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/Llvm/x64/bin/clang++.exe}"
SRC=../BitNet/3rdparty/llama.cpp
LIB=../BitNet/build-static/3rdparty/llama.cpp
"$CXX" -std=c++17 -O3 -DNDEBUG -D_DLL -D_MT -Xclang --dependent-lib=msvcrt \
  -I "$SRC/include" -I "$SRC/ggml/include" score.cpp -o gguf-score.exe -fuse-ld=lld-link \
  "$LIB/src/llama.lib" "$LIB/ggml/src/ggml.lib" "$LIB/ggml/src/ggml-cpu.lib" "$LIB/ggml/src/ggml-base.lib" \
  -lkernel32 -luser32 -ladvapi32 -loldnames
echo built gguf-score.exe
