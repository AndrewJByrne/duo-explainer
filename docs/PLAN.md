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

## Debate mode (main demo)

**This is the main demo, made for a single LinkedIn clip.** It uses the same on-device model
and the same hinge idea as episode 1, but is easier to follow in 30 seconds: no protocol
knowledge needed, and the model's voices are the whole show. It lives in `debate.html`,
served at `/debate`. The TCP/TLS episode is unchanged at `/`.

**Concept.** One tiny local model (the Qwen 0.8B that `llama-server` already serves) plays
both sides of a friendly debate, one persona per screen, offline. Both sides share one model
instance and use two system prompts, never two copies of the model. Turns alternate A, B, A, B
for 6 turns. Each turn is one or two sentences and has to reply to what the other side just said.

**Topics** (exactly six; side A on the left screen, side B on the right):

1. Command line vs IDE: a terminal purist vs an IDE power user
2. Write it yourself vs Let the AI write it: a hand-coding craftsperson vs a vibe coder
3. Local AI vs Cloud AI: a tiny on-device model vs a giant datacenter model (**default**)
4. Ship it now vs Polish it first: a scrappy founder vs a meticulous senior engineer
5. Paper notebook vs Note-taking app: a 1986 engineering student vs a 2026 one
6. Cat vs Dog as the best coding companion: each animal speaks for itself

**Hinge mapping.** The hinge angle sets the heat, from 0 to 10 (0 at 25 degrees and below,
10 at 165 and above). The heat goes into every turn's prompt as a short description (from
"calm, polite and dry" up to "fiery, dramatic and theatrical, but still friendly") and the
sampling temperature rises from 0.6 to 0.9 as the hinge opens. **Snapping the hinge shut**
(below 25 degrees, after it has been open) ends the debate: each side gives a one-line closing
statement, then a "Debate over" card appears. With no sensor, the slider, Home key or the
"End debate" button do the same. If all 6 turns finish first, the page waits for the snap.

**Guardrails.** Playful only: no insults, no profanity, no real people, no companies or
brands, no politics. This is written into both system prompts, and a small word filter on the
output swaps a bad line for the scripted one (and labels it) as a backstop. A 0.8B model can
still slip, so check real output before filming.

**Safety net.** If `llama-server` isn't running, a short scripted exchange plays for the chosen
topic and the badge turns red. If the model fails or is too slow on one turn, that turn
alone uses its scripted line, is labelled "scripted line", and the badge counts it. The
scripted exchange doesn't react to the heat.

**Filming.** Show the airplane icon first, pick topic 3, start with the hinge about half open
so it begins civil, open it fully as it heats up, then snap it shut for the closing words.
Each run is logged in `logs/` so the transcript and the model-or-script source of every line can be checked.

## Context window demo

Lives in `context.html`, served at `/context`. It shows tokens, cost and context together,
and the hinge sets the **context window**. A preset 14-message chat (no live typing) plays in
as token tiles; the first message says the dog is called Biscuit. The page keeps the newest
messages that fit the window, as many chat apps do, and the model answers "what's my dog's
name?" live with only what fits.

- **Why it suits a 0.8B model:** code does the counting and trimming; the model only answers
  one short question from its context. In testing it said "Biscuit" every time the name was in
  the window, and invented a name ("Bella", "Buddy") every time it wasn't.
- **Realistic:** counts come from the model's own tokenizer and chat template, are re-checked
  at start-up, and match the prompt size the model reports (337, 311 and 152 tokens in testing).
  The hidden overhead is shown: 43 tokens for the system prompt and question, plus 5 per message.
- **Labelled simplifications:** the window is shrunk from 100,000+ tokens to 80 to 400; the hinge
  sets the app's budget, not the server's fixed limit; some products summarise or search old
  messages instead of dropping them; prices are an example rate (`?price=`), not a quote.
- **On the Duo:** the full chat is about 340 tokens, so each answer means a few seconds of
  prompt processing at most. Measure it on the device.
- This is the core of episode 4 (token budget) below.

## Duel (we asked the model 100 times)

Lives in `duel.html`, served at `/duel`. A survey-style game, deliberately not named after
the TV show: the phone asks the model the same question 100 times and the player guesses
its top five answers by tapping tiles on the right screen (no typing, so no typos on
camera).

- **Why it suits a 0.8B model:** naming the most common answer is what a language model
  does, and its quirks are the fun. In testing it said "sand" was the top thing people
  take to the beach, and answered "cat" to "name a pet that isn't a cat or a dog" (small
  models often ignore "not").
- **The hinge** sets the top of the random temperature range (0.4 folded, 1.1 open). In
  testing, folded gave 7 different answers to the pet question and open gave 13.
- **Speed:** 100 answers took 17 to 19 s on the laptop, 4 at a time. Measure it on the Duo;
  expect it to be several times slower. Recorded boards are the fallback and are labelled.
- **Merging** uses plain rules (plurals, -ing, dropping "my" and "the"); the board shows the
  forms it merged. Long or empty answers count as garbled and are left off the board.
- **The tiles:** ten per round: the top five, up to two answers it gave less often than
  fifth place (wrong, but it did say them), and at least three it never said. Non-answers
  come from a handwritten list per question, filtered against everything the model said;
  for a typed question the model is asked once for plausible answers instead. When the
  round ends every tile shows its real count.

## Duo Tennis (side clip, no AI)

Lives in `tennis.html`, served at `/tennis`. A retro Pong rally for one player holding the
Duo like a book: each thumb steers the paddle on its own screen, and the ball crosses the
hinge, which doubles as the net (it is hidden in the gap for a moment, as if passing under
it). The score is the length of the rally; the ball speeds up 6% per hit. Shutting the
hinge pauses. It does not use the model, so it is a fun side clip about the hardware, not
part of the AI series. To check on the Duo: two thumbs touching both screens at once, and
whether the paddles sit clear of the thumbs.

## Episodes

Each episode is a new step table plus a few rules. The narrator, layout, hinge and
animation are shared.

| # | Episode | Screens | What the hinge controls | Status |
|---|---------|---------|-------------------------|--------|
| 1 | TCP + TLS 1.3 handshake, one encrypted request | Browser / server | Network quality: fully open is a clean 60 ms line, around 100 degrees is about 400 ms round trips and a third of packets lost, under 25 degrees the link is down and the client gives up | Built (this repo); tested on a laptop with a stand-in model, not yet on the Duo |
| 2 | CPU and GPU: a kernel launch and memory copy | CPU / GPU | PCIe bandwidth; dropping a sync shows a race | Next. The NVIDIA-flavoured one and the best second act |
| 3 | Speculative decoding | Draft model / verifier | The draft model's accuracy | Planned. About AI, made with AI |
| 4 | Token budget | Chat client / inference server | Context window filling up, old turns evicted | Prototype built: `context.html` |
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
