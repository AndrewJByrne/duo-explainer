#!/data/data/com.termux/files/usr/bin/bash
# Start the model and the bridge, then open the page. Run from this folder. Airplane mode is fine.
cd "$(dirname "$0")"
termux-wake-lock 2>/dev/null || true
llama-server -m ~/models/qwen3.5-0.8b-q4_0.gguf -c 2048 -t 4 --host 127.0.0.1 --port 8080 --jinja > llama.log 2>&1 &
LLAMA=$!
python bridge.py &
BRIDGE=$!
trap 'kill $LLAMA $BRIDGE 2>/dev/null; termux-wake-unlock 2>/dev/null' EXIT
echo "loading the model..."
until curl -s 127.0.0.1:8080/health | grep -q ok; do sleep 1; done
echo "model ready, opening the page"
termux-open-url "http://127.0.0.1:8765/debate?gap=34"
wait $BRIDGE
