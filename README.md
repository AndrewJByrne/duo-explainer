# Hello, over a bad line — episode 1 prototype

This is episode 1 of a series. The plan, the episode list and the reasons for the design
(including why the on-device model stays) are in [docs/PLAN.md](docs/PLAN.md).

A browser (left screen) and a server (right screen) open a TCP connection, run a TLS 1.3
handshake and exchange one encrypted request. Plain JavaScript runs the protocol, so the
facts are always right. A 0.8B model running on the phone voices each side and improvises
when things go wrong. The hinge angle sets network quality; tapping a packet drops it.

## Files
- `index.html`  the whole app (protocol engine, animation, narrator). No dependencies.
- `bridge.py`   local server for Termux: serves the page, proxies the model, streams the hinge angle.
- `setup-termux.sh`  one-time install on the Duo (needs the network once).
- `run-demo.sh`      start everything; works in airplane mode.

## On the Duo
1. Install **Termux** and **Termux:API** from F-Droid (the Play Store Termux is outdated).
2. Copy this folder to the phone, e.g. `~/duo-explainer` in Termux.
3. `bash setup-termux.sh` once. Note the `tg` number from llama-bench: that's tokens per second.
4. Airplane mode on. `bash run-demo.sh`.
5. In the browser, span the tab across both screens and go full screen. Hold it like a book.

`?gap=34` tells the page how wide the hinge is if the browser doesn't report screen segments.

## On a laptop (to try it without the Duo)
    llama-server -hf unsloth/Qwen3.5-0.8B-GGUF:Q4_0 --port 8080 --jinja   # or skip: it falls back to scripted lines
    python3 bridge.py            # add --fake-hinge to sweep the angle automatically
    open http://127.0.0.1:8765/?gap=34
Arrow keys or the slider set the hinge angle when there is no sensor.

## URL options
- `?scripted`  use the built-in lines instead of the model (the badge says so, in red)
- `?rate=0.2`  speed up the slow motion (default 0.083, i.e. 12x slower than real time)
- `?llm=http://host:port`  point at a different model server

## Honesty notes, for the video
- Time stops while a character speaks (the clock shows ⏸), so the model's speed never
  changes what the network does. When nothing is on the wire, time fast-forwards (⏩).
- Retransmission timers start at about 3x the current round trip and back off up to a cap
  of 2.4 s, so a failing connection gives up in seconds rather than the real minute or so.
- Each packet stands for one flight. The server's certificate flight is drawn as one packet.
- The badge shows the model name and measured tokens/s. If the model is missing or slow,
  the scripted lines take over and the badge turns red, so nothing is faked silently.
