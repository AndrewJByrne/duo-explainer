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
animation are shared. Every episode follows the same pattern: two parties, one per
screen, exchange messages; plain code decides what happens; the model voices each side
from a fact sheet; the hinge changes one physical quantity; tapping a message breaks it.

<<<<<<< HEAD
| # | Episode | Left screen / right screen | Hinge controls | Status |
|---|---------|----------------------------|----------------|--------|
| 1 | TCP + TLS 1.3 handshake | Browser / web server | Network delay and loss | Built, not yet run on the Duo |
| 2 | CPU and GPU | CPU (host) / GPU (device) | PCIe bandwidth | Next |
| 3 | Speculative decoding | Draft model / verifier model | Draft accuracy | Planned |
| 4 | Token budget | Chat client / inference server | Context window size (proposal) | Planned |
| 5 | OAuth sign-in and streaming chat | App / auth and API server | Network quality (proposal) | Idea |
=======
| # | Episode | Screens | What the hinge controls | Status |
|---|---------|---------|-------------------------|--------|
| 1 | TCP + TLS 1.3 handshake, one encrypted request | Browser / server | Network quality: fully open is a clean 60 ms line, around 100 degrees is about 400 ms round trips and a third of packets lost, under 25 degrees the link is down and the client gives up | Built (this repo); tested on a laptop with a stand-in model, not yet on the Duo |
| 2 | CPU and GPU: a kernel launch and memory copy | CPU / GPU | PCIe bandwidth; dropping a sync shows a race | Next. The NVIDIA-flavoured one and the best second act |
| 3 | Speculative decoding | Draft model / verifier | The draft model's accuracy | Planned. About AI, made with AI |
| 4 | Token budget | Chat client / inference server | Context window filling up, old turns evicted | Prototype built: `context.html` |
| 5 | OAuth sign-in and streaming chat | Client / server | (same engine) | Idea |
>>>>>>> demos-debate-context-duel-tennis

**How to read the details below.** Episode 1 describes what is built in `index.html`. For
episodes 2 to 5, the original plan gave only the topic, the two parties and what the hinge
controls, plus the notes quoted in each section. Everything else in those sections is
marked **(proposal)**: it is a suggested design, not something already agreed.

### Episode 1: TCP + TLS 1.3 handshake (built)

**What it teaches.** How a browser opens a secure connection: TCP's three-way handshake,
then a TLS 1.3 handshake that agrees on a secret in one round trip, then one encrypted
request and response. What packet loss and delay do to it: retransmission, backoff,
duplicates and, in the end, giving up.

**Screens.** Left: the client, a web browser on a phone. Right: the server, example.com
on port 443. Each screen shows its TCP and TLS state (for example `SYN-SENT`,
`ESTABLISHED`, `WAIT Finished`, `CONNECTED`).

**Hinge.** Network quality. Fully open is a clean 60 ms line. Around 100 degrees gives
about 400 ms round trips and about a third of packets lost. Under 25 degrees the link is
down and the client gives up.

**Tap a packet.** It is dropped and vanishes into the hinge gap. The sender's
retransmission timer (about 3x the current round trip, backing off to a cap of 2.4 s)
fires and it resends. If a reply was lost, the other side sees a duplicate, discards it
and re-ACKs.

**Step table** (`STEPS` in `index.html`; each packet stands for one flight):

| # | From | Message | What it carries | Why |
|---|------|---------|-----------------|-----|
| 1 | Client | SYN | Port 443, the client's random starting sequence number | TCP carries no data until both sides agree on sequence numbers |
| 2 | Server | SYN-ACK | Acknowledges the client's number, carries the server's own | Each direction needs its own sequence numbers |
| 3 | Client | ACK + ClientHello | Completes TCP; lists cipher suites and the client's half of an X25519 key exchange | Sending the key share up front lets TLS 1.3 finish in one round trip |
| 4 | Server | ServerHello + encrypted Certificate, CertificateVerify, Finished | The server's key share; then, already encrypted, its certificate, proof it holds the private key, and its Finished | With both key shares, each side computes the same secret, so the rest is encrypted |
| 5 | Client | Finished + GET / | Sent after checking the certificate and signature; the first encrypted request follows at once | Finished proves neither handshake was tampered with |
| 6 | Server | 200 OK | Encrypted response, "hello from the other screen" | The request is answered |
| 7 | Client | ACK | Acknowledges the response | Done |

**What the model narrates.** One or two sentences, at most 30 words, in first person,
addressed to the other side. The client is quick and a little impatient; the server is
calm, precise and a little weary; both have dry wit. Each line comes from a fact sheet
(what is being sent, why, current delay and loss), and the model is told never to invent
numbers or protocol details. Lost packets, duplicates, timeouts and giving up each get
their own lines.

### Episode 2: CPU and GPU (next)

From the original plan: a kernel launch and memory copy. The hinge becomes PCIe
bandwidth, and dropping a sync shows a race. This is the NVIDIA-flavoured one and the
best second act.

**What it teaches (proposal).** A GPU is a separate computer with its own memory. Data
has to be copied across PCIe before and after the work, a kernel launch returns at once
(it only queues work), and the CPU must synchronise before it reads the result. The
lesson: copies often cost more than the compute, and a missing sync is a race.

**Screens (proposal).** Left: the CPU, holding an array in host memory (say a million
numbers to square). Right: the GPU, with its own memory and a grid of blocks that light
up as they run. The PCIe link is drawn across the hinge.

**Hinge (from the plan).** PCIe bandwidth. Proposal for the scale: fully open is roughly
PCIe 4.0 x16 (about 32 GB/s); folding steps down through narrower or older links to
about 1 GB/s. Copies stretch visibly while the kernel's run time stays the same, so the
audience sees the copy dominate.

**Tap or drop (from the plan: dropping a sync shows a race).** Proposal: tapping the sync
message removes it. The CPU then reads the result buffer while the kernel is still
running and gets a mix of new and stale values, shown in red. A second tap target could
drop the copy back, so the CPU reads an untouched buffer.

**Step table (proposal):**

| # | From | Message | What happens |
|---|------|---------|--------------|
| 1 | CPU | Allocate | Reserve memory on the GPU for input and output |
| 2 | CPU | Copy host to device | Send the array across PCIe; time depends on the hinge |
| 3 | CPU | Launch kernel | Queue the kernel with its grid and block sizes; the call returns immediately |
| 4 | GPU | Kernel runs | Thousands of threads square their elements in parallel |
| 5 | CPU | Copy device to host | Queued behind the kernel on the same stream |
| 6 | CPU | Synchronise | Wait until the GPU says the stream is finished |
| 7 | GPU | Done | The CPU may now read the result safely |

**What the model narrates (proposal).** The CPU is a busy organiser who hates waiting and
does one thing at a time very quickly. The GPU speaks as a crowd of workers that is
enormously fast in bulk but useless until the data arrives. Fact sheets give sizes,
bandwidth, copy time and kernel time, so the model can say "the copy took longer than the
work" without making up the numbers.

### Episode 3: Speculative decoding (planned)

From the original plan: a draft model on one screen proposes tokens and the verifier on
the other accepts or rejects them. The hinge sets the draft's accuracy. This one is about
AI, made with AI.

**What it teaches (proposal).** Large models are slow because they produce one token per
forward pass. A small, fast draft model guesses several tokens ahead, and the large model
checks all of them in a single pass. It keeps the longest correct prefix, adds one token
of its own, and throws away the rest. The output is exactly what the large model would
have written alone. Only the speed changes, and the speedup depends on how often the
draft guesses right.

**Screens (proposal).** Left: the draft model, small and quick, writing grey tokens ahead.
Right: the verifier, large and slow, stamping each token green (accepted) or red
(rejected). A shared sentence grows across both screens, with a running tokens-per-pass
counter.

**Hinge (from the plan).** The draft's accuracy. Proposal: fully open gives about 90%
acceptance, so most passes keep 3 or 4 tokens. Folding drops it towards 0%, where every
draft is rejected and speculative decoding is slower than no draft at all.

**Tap a token (proposal).** Tapping a drafted token corrupts it. The verifier rejects it
and everything after it, the rollback is animated, and the verifier's own token takes its
place.

**Step table (proposal), repeated until the sentence is done:**

| # | From | Message | What happens |
|---|------|---------|--------------|
| 1 | Draft | Propose k tokens | The draft guesses, for example, 4 tokens ahead |
| 2 | Verifier | Verify in one pass | The large model scores all 4 positions at once |
| 3 | Verifier | Accept prefix | Keep tokens up to the first one it disagrees with |
| 4 | Verifier | Correct or bonus token | Add its own token at the first rejected position, or one extra if all were accepted |
| 5 | Draft | Resync | Discard rejected guesses and continue from the verified text |

To keep the facts right, the target sentence and the verifier's choices are fixed in the
step table, and the hinge decides only whether each draft guess matches (proposal).

**What the model narrates (proposal).** The draft is eager and overconfident; the
verifier is strict and unhurried. Fact sheets give tokens proposed, accepted, rejected,
the acceptance rate and the effective speedup. This episode also explains the main hook
of the series: the narrator is itself a small model running on the phone.

### Episode 4: Token budget (planned)

From the original plan: a chat client and an inference server, with the context window
filling up and old turns being evicted.

**What it teaches (proposal).** A model has no memory between messages. The client re-sends
the whole conversation every time, the server turns it into tokens, and only a fixed
number fit in the context window. When the conversation is too long, something has to
go: usually the oldest turns, while the system prompt stays pinned. The model then
"forgets" what was in them.

**Screens (proposal).** Left: the chat client, with the conversation as message bubbles.
Right: the inference server, with the context window drawn as a row of token slots
(scaled down, for example 64 slots), and the system prompt pinned at the start.

**Hinge (proposal).** Context window size. Fully open is a roomy window; folding shrinks
it, so older turns fall out sooner.

**Tap a turn (proposal).** Tapping a turn pins it so it is never evicted, which shows the
trade-off: pinned turns leave less room for everything else. A planted fact early on (for
example, the user's name) lets the audience see the model forget it once its turn is
evicted.

**Step table (proposal), one round per user message:**

| # | From | Message | What happens |
|---|------|---------|--------------|
| 1 | Client | Send conversation | The whole history plus the new message |
| 2 | Server | Tokenise | Count the tokens and fill the slots |
| 3 | Server | Over budget? | If it does not fit, evict the oldest unpinned turns until it does |
| 4 | Server | Generate | Stream the reply, which also takes slots |
| 5 | Client | Show reply | Append it to the conversation |

**What the model narrates (proposal).** The client is chatty and keeps adding messages;
the server is a tidy, slightly anxious bookkeeper counting slots. Fact sheets give tokens
used, tokens left and which turns were evicted.

### Episode 5: OAuth sign-in and streaming chat (idea)

From the original plan: OAuth sign-in and streaming chat, using the same engine. Nothing
else was specified, so this whole section is a proposal.

**What it teaches (proposal).** How an app gets permission to call an API for you without
ever seeing your password: the OAuth 2.0 authorisation code flow with PKCE. Then how a
chat reply streams back a few tokens at a time over one long response, rather than
arriving all at once.

**Screens (proposal).** Left: the app on the phone. Right: the server side, which switches
between the authorisation server (sign-in and tokens) and the chat API. Two parties per
screen keeps the series' layout, at the cost of merging the two servers.

**Hinge (proposal).** Network quality, as in episode 1, reusing that engine. On a bad line
the sign-in redirects slow down and the stream stutters.

**Tap a message (proposal).** Tapping the access token expires it, so the next API call
gets a 401 and the app uses its refresh token to get a new one. Tapping a stream chunk
drops it, which shows why streams carry sequence numbers or are resumed.

**Step table (proposal):**

| # | From | Message | What happens |
|---|------|---------|--------------|
| 1 | App | Authorise request | Redirect to the auth server with client ID, scope and a PKCE code challenge |
| 2 | Auth server | Sign-in and consent | The user signs in and approves the scope |
| 3 | Auth server | Redirect with code | A one-time authorisation code comes back to the app |
| 4 | App | Exchange code | Send the code plus the PKCE verifier |
| 5 | Auth server | Tokens | Access token (short-lived) and refresh token |
| 6 | App | Chat request | Call the API with `Authorization: Bearer` and the token |
| 7 | API | Streamed reply | Server-sent events, a few tokens per chunk, then done |

**What the model narrates (proposal).** The app is polite but impatient to get going; the
auth server is a careful doorkeeper who checks everything twice. Fact sheets give which
token is being used, its expiry and the chunk counts.

### Why episode 1 is the handshake

It is the easiest to read in a 30-second clip, everyone has heard of it, and it is where
the hinge-as-network idea pays off most. You fold the phone and watch the two sides argue
about lost packets.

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
