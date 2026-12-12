# Duo explainer: plan

This is the project plan behind this repo. It explains what the explainer is, why it is
built the way it is, and which episodes come next. It is copied from the original
feasibility and build plan (10 December 2026).

## The idea

A series of short explainer episodes that run on a Microsoft Surface Duo:

- **One party per screen.** Two screens give two parties a screen each, for example a
  browser on the left and a server on the right.
- **The hinge is a knob.** The hinge angle sets a physical quantity, such as network
  quality in episode 1. Fully open is a clean line; folding it makes things worse.
- **It runs offline.** Everything runs on the phone in airplane mode, which is what makes
  the AI part believable on camera. Show the airplane icon in the first shot.

## Why it is built this way

- **Plain code owns the facts.** A small state machine in `index.html` runs the protocol
  (for episode 1: SYN, SYN-ACK, ClientHello, ServerHello with the encrypted certificate
  flight, Finished + GET, 200 OK, ACK). It handles loss, retransmission timers with
  backoff, duplicates and timeouts. The facts are always right because code, not the
  model, decides them.
- **A small on-device model only narrates.** Each event becomes a short fact sheet (what is
  being sent, why, current delay and loss), and the model voices it in character: an
  impatient client and a weary server. It is told never to invent numbers.
- **The model voices are the main hook.** A model voicing each side live, on a 2019 phone,
  in airplane mode, is what makes the video interesting. Keep the model code
  (`bridge.py`'s proxy and the narrator in `index.html`). Do not remove it or demote it.
- **A safety net for a live demo.** If the model is missing or slow, the scripted lines take
  over and the badge turns red, so nothing is faked silently. Scripted lines are the
  fallback, not the main version.
- **Tap a packet to drop it.** Lost packets vanish into the hinge gap.

## Runtime and model

- **Runtime: llama.cpp in Termux.** One-line install (`pkg install llama-cpp`). It ships
  `llama-server` with an OpenAI-style streaming API, and its ARM CPU kernels support the
  Snapdragon 855's Cortex-A76 dot-product instructions. MLC (OpenCL on the Adreno 640) and
  ExecuTorch are possible but need an Android build and give little on a GPU this old.
  The 855's Hexagon NPU has no usable path for modern LLMs.
- **Model: Qwen3.5 0.8B, Q4_0 (about 0.5 GB).** Newest model in its size class, non-thinking
  by default, follows a persona prompt well enough. Fallback: Qwen3 0.6B if it is too slow.
  Avoid 1.5B and up: a Snapdragon 865 benchmark shows about 4 tokens/s for a 1.5B model,
  too slow to talk over.
- **Expected speed (estimate until llama-bench runs on the device):** roughly 8 to 20
  tokens/s at 4 threads. A 25-word line is about 35 tokens, so 2 to 5 seconds a line. That
  is fine because the clock pauses while a character speaks, and the words stream in as
  they are generated, which shows it is live. Expect thermal throttling after several
  minutes; film in short takes.
- **Screens:** in Chrome, the page reads the two screen rectangles from the Viewport
  Segments API when available, and otherwise uses a fixed 34 px hinge gap (`?gap=34`).
  A native app would use Jetpack WindowManager.
- **Hinge:** the Duo exposes a standard Android sensor named "Hinge Angle" (0 to 360
  degrees). Termux:API's `termux-sensor` can read it, and `bridge.py` streams it to the
  page. Check it with `termux-sensor -l`. If it is missing, the page falls back to a
  slider, and a small native wrapper app is the fix.

## Episodes

Each episode is a new step table plus a few rules. The narrator, layout, hinge and
animation are shared.

| # | Episode | Screens | What the hinge controls | Status |
|---|---------|---------|-------------------------|--------|
| 1 | TCP + TLS 1.3 handshake, one encrypted request | Browser / server | Network quality: fully open is a clean 60 ms line, around 100 degrees is about 400 ms round trips and a third of packets lost, under 25 degrees the link is down and the client gives up | Built (this repo); tested on a laptop with a stand-in model, not yet on the Duo |
| 2 | CPU and GPU: a kernel launch and memory copy | CPU / GPU | PCIe bandwidth; dropping a sync shows a race | Next. The NVIDIA-flavoured one and the best second act |
| 3 | Speculative decoding | Draft model / verifier | The draft model's accuracy | Planned. About AI, made with AI |
| 4 | Token budget | Chat client / inference server | Context window filling up, old turns evicted | Planned |
| 5 | OAuth sign-in and streaming chat | Client / server | (same engine) | Idea |

Why episode 1 is the handshake: it is the easiest to read in a 30-second clip, everyone
has heard of it, and it is where the hinge-as-network idea pays off most. You fold the
phone and watch the two sides argue about lost packets.

## Next steps

1. **Day 1 on the Duo (about 1 hour):** install Termux and Termux:API from F-Droid, run
   `setup-termux.sh`, note the tokens/s, check the hinge sensor, run `run-demo.sh` in
   airplane mode.
2. **Tune:** adjust line length, slow-motion rate and the persona prompts from real output.
   If speed is under about 8 tokens/s, switch to Qwen3 0.6B or cap lines at 20 words.
3. **Film:** start flat, connect cleanly, run it again while folding to about 100 degrees,
   tap a packet, then close it to show the timeout. Show the airplane icon in the first shot.
4. **Episode 2 (CPU and GPU)** on the same engine.
5. **Optional:** wrap it in a small Android app (WebView, hinge sensor, llama.cpp) so it
   starts from an icon, and add the Brev demo as an online second act.

## Risks

- **Speed and heat:** short lines, a paused clock and a cool phone between takes.
- **A 0.8B model saying something wrong:** it only rephrases facts the code gives it; the
  red badge and scripted lines cover failures.
- **The browser on Android 11:** if current Chrome won't install or update, the fallback
  layout still works, and a WebView wrapper is the fix.
- **The hinge sensor might not be visible to Termux:** the slider is the fallback and a
  native wrapper is the fix.

## Sources

- Microsoft, [Surface Duo hinge sensor](https://learn.microsoft.com/en-us/dual-screen/android/api-reference/hinge-sensor)
- Unsloth, [Qwen3.5 0.8B GGUF](https://huggingface.co/unsloth/Qwen3.5-0.8B-GGUF)
- [llama.cpp in Termux](https://jonathansblog.co.uk/running-local-llms-on-android-with-llama-cpp-in-termux)
- [Per-chip llama.cpp benchmarks, Snapdragon 865](https://huggingface.co/datasets/dispatchAI/per-chip-benchmark-matrix)
