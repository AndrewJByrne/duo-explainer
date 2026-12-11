#!/data/data/com.termux/files/usr/bin/bash
# One-time setup on the Surface Duo, inside Termux (install Termux and Termux:API from F-Droid).
# Needs the network once, to fetch packages and the model. After that, everything runs offline.
set -e
pkg update -y
pkg install -y python llama-cpp termux-api
mkdir -p ~/models
# Qwen3.5 0.8B, 4-bit (about 0.5 GB). Q4_0 is the quantisation llama.cpp runs fastest on ARM CPUs.
curl -L -o ~/models/qwen3.5-0.8b-q4_0.gguf \
  "https://huggingface.co/unsloth/Qwen3.5-0.8B-GGUF/resolve/main/Qwen3.5-0.8B-Q4_0.gguf"
# Check the hinge sensor is visible to Termux:API (look for "Hinge Angle"):
termux-sensor -l | grep -i hinge || echo "No hinge sensor listed: the page will show a slider instead."
# Measure the model on this phone (generation speed is the 'tg' row):
llama-bench -m ~/models/qwen3.5-0.8b-q4_0.gguf -t 4 -p 256 -n 64
