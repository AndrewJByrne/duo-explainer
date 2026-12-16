# Duo explainer

Two demos on one engine. The plan, the episode list and the reasons for the design
(including why the on-device model stays) are in [docs/PLAN.md](docs/PLAN.md).

## Debate: the main demo  (`/debate`)
One tiny local model (the same Qwen 0.8B llama-server the TCP episode uses) plays **both
sides** of a friendly debate, one persona per screen, offline. Pick one of six topics; the
sides take six turns, each replying to what the other just said. **The hinge angle sets the
heat**: nearly shut is calm, polite and dry, fully open is fiery and theatrical (the
temperature rises a little too). **Snap the hinge shut** and each side gives a one-line
closing statement, then a "Debate over" card appears. Both sides share one model instance
with two system prompts. Playful only: no insults, profanity, real people, companies or politics.
If llama-server isn't running, a short scripted exchange plays and the badge turns red.

Topics: command line vs IDE, write it yourself vs let the AI write it, local AI vs cloud AI
(default), ship it now vs polish it first, paper notebook vs note-taking app, cat vs dog.

## Context window: what does the model remember?  (`/context`)
A preset chat (no typing) plays in as coloured token tiles; its first line says the dog is
called **Biscuit**. **The hinge sets the context window**, from 80 tokens shut to 400 open
(shrunk to fit a phone; real models hold 100,000 or more). Like a chat app, the page keeps
the newest messages that fit and drops the oldest. The right screen shows the tokens sent
with each reply, split into what you can see and the hidden system prompt and formatting,
and what the chat costs at a labelled example rate. Then tap **Ask: what's my dog's name?**:
the model answers live with only what's in the window. Open, it says Biscuit; folded, it
makes up a name (Bella and Buddy in testing). Every count comes from the model's own
tokenizer and is checked against what the model reports. Without a model, it shows
recorded answers and says so.

## Switching between demos

Open `/menu` to see every demo and pick one. Each demo page has a small ☰ button at the top
centre that goes back to the menu. Pages marked "model" use llama-server when it is running
and fall back to recorded or scripted content (with a badge) when it is not.

## Duel: we asked the model 100 times  (`/duel`)
Pick a question (or type one on a laptop). The page asks the on-device model the same
question 100 times, 4 at a time, each with a random temperature, and tallies the answers
into a top-five board on the left screen, hidden. On the right screen you get ten answer
tiles to tap: its top five, up to two it said less often, and at least three it never said
at all. A top-five tile flips its slot on the board; anything else is a strike, and three
strikes end the round. **The hinge sets how adventurous the model is**: folded,
temperatures stay low and one answer dominates; open, they go up to 1.1 and the answers
spread out. Answers that mean the same thing ("brush teeth", "brushing teeth", "brush my
teeth") are merged by plain rules, not by the model. Without a model it plays boards
recorded earlier (`tools/duel_record.py`) and says so. Edit `QUESTIONS` in `duel.html` to
use your own: each has a list of plausible non-answers, and any the model actually said
are dropped. For a question you type, the model suggests the non-answers.

## Duo Tennis  (`/tennis`)  ·  no AI
Retro Pong for one player and two thumbs. Hold the Duo like a book: your left thumb steers
the left paddle, your right thumb the right one, and you rally the ball between them across
the hinge, which is the net. Touch or tap anywhere on a screen's outer half and that paddle
glides to your thumb. The ball speeds up with every hit; one miss ends the rally, and your
best is kept. Shut the hinge to pause. On a laptop the mouse steers whichever side it's over,
W/S and the arrow keys work too, and Space serves. `?demo` plays itself, `?mute` silences it.

## TCP + TLS handshake: episode 1  (`/`)
A browser (left screen) and a server (right screen) open a TCP connection, run a TLS 1.3
handshake and exchange one encrypted request. Plain JavaScript runs the protocol, so the
facts are always right. A 0.8B model running on the phone voices each side and improvises
when things go wrong. The hinge angle sets network quality; tapping a packet drops it.

## Files
- `debate.html` the debate demo (topics, heat, one model for both sides). No dependencies.
- `context.html` the context-window demo (tokens, cost, the model forgetting). No dependencies.
- `duel.html` Duel: the model asked 100 times, you guess its top five.
- `tools/duel_record.py` records fallback boards for Duel's questions with llama-server.
- `tennis.html` Duo Tennis, a two-thumb retro rally. No AI, no dependencies.
- `tools/context_data.py` re-measures the context demo's token counts with llama-server; re-run it if you change the chat or the model.
- `index.html`  the TCP/TLS episode (protocol engine, animation, narrator). No dependencies.
- `bridge.py`   local server for Termux: serves the page, proxies the model, streams the hinge angle.
- `setup-termux.sh`  one-time install on the Duo (needs the network once).
- `run-demo.sh`      start everything; works in airplane mode.

## On the Duo
1. Install **Termux** and **Termux:API** from F-Droid (the Play Store Termux is outdated).
2. Copy this folder to the phone, e.g. `~/duo-explainer` in Termux.
3. `bash setup-termux.sh` once. Note the `tg` number from llama-bench: that's tokens per second.
4. Airplane mode on. `bash run-demo.sh` (it opens the debate; the TCP episode is at `/`).
5. In the browser, span the tab across both screens and go full screen. Hold it like a book.
6. Pick a topic, start, open the hinge for heat, and snap it shut to end.

`?gap=34` tells the page how wide the hinge is if the browser doesn't report screen segments.

## On a laptop (to try it without the Duo)
1. Scripted first, no model needed:

       python3 bridge.py                   # the slider and arrow keys act as the hinge
       # (or add --fake-hinge to sweep it on its own; it never stops moving, so pages keep changing)
       open http://127.0.0.1:8765/debate?scripted&gap=34

2. Then with the model:

       llama-server -hf unsloth/Qwen3.5-0.8B-GGUF:Q4_0 --port 8080 --jinja
       open http://127.0.0.1:8765/debate?gap=34       # the badge turns green and shows tokens/s
       open http://127.0.0.1:8765/context?gap=34      # the context-window demo

With no sensor the slider appears. Arrow keys move the hinge, **Home snaps it shut** (ends the
debate) and **End opens it fully**; in `--fake-hinge` mode the sweep never closes by itself, so
use Home, the slider or the "End debate" button. Keys 1 to 6 pick a topic.
Each run is logged to `logs/run-<time>.log`: for the debate, the system prompts, each turn's
heat and temperature, the prompt, what was said and whether it came from the model or the script.

## URL options
Debate (`/debate`): `?topic=1..6` (default 3), `?scripted`, `?gap=34`, `?llm=http://host:port`.

Context (`/context`): `?price=3` (example US dollars per million tokens), `?scripted`, `?gap=34`, `?llm=...`.
Keys: arrows move the hinge, Home shuts it, End opens it, A asks the question.

TCP episode (`/`):
- `?guided`  step by step: a guide explains each packet, and you send it or lose it (no random loss, no model: all text is handwritten)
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
