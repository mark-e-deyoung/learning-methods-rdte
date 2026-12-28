#!/usr/bin/env bash
set -euo pipefail
curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 --max-time 180 https://github.com/ggml-org/llama.cpp/releases/download/b13759/llama-b13759-bin-ubuntu-x64.tar.gz -o engine.tar.gz
echo '4971de8851e40a2cc83d5ef77eac2f8757a36dfe4aea43cddb50bfc48c9b08f9  engine.tar.gz' | sha256sum -c
mkdir engine
tar xzf engine.tar.gz --strip-components=1 -C engine
curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 --max-time 360 https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF/resolve/ebb2015119c907b064c512bf053e945850b5875f/qwen2.5-coder-0.5b-instruct-q4_k_m.gguf -o weights.gguf
echo '1d9614638d18024d0fbb36575a15f1302a3adf044df10345688ec4f6e1c4ff32  weights.gguf' | sha256sum -c
