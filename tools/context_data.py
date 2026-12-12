#!/usr/bin/env python3
"""Tokenize the preset chat in context.html with the running llama-server, and write the counts into the page.

  python3 tools/context_data.py context.html     # needs llama-server on 127.0.0.1:8080

It measures each message's tokens and the hidden formatting the chat template adds, and
checks that the counts add up exactly to what the template produces for the whole chat.
Re-run it if you change the chat, the system prompt, the question or the model.
"""
import json, sys, urllib.request as u
API = "http://127.0.0.1:8080"
def post(path, body):
    return json.load(u.urlopen(u.Request(API + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=30))
def pieces(t): return [p["piece"] for p in post("/tokenize", {"content": t, "with_pieces": True})["tokens"]]
def ntok(t): return len(post("/tokenize", {"content": t})["tokens"])
def tmpl(msgs): return post("/apply-template", {"messages": msgs, "chat_template_kwargs": {"enable_thinking": False}})["prompt"]

SYS = "You are a helpful assistant. Answer briefly."
Q = "Remind me, what is my dog's name? Answer in a few words."
CHAT = [
 ("user", "Hi! Quick intro: my dog is called Biscuit, and I'm planning a weekend trip."),
 ("assistant", "Nice to meet you both! Where are you thinking of going?"),
 ("user", "Somewhere by the sea, about two hours' drive, with dog-friendly walks."),
 ("assistant", "A coastal town works well. Look for beaches that allow dogs out of season, and cliff paths."),
 ("user", "The forecast says rain. What should I pack?"),
 ("assistant", "A waterproof jacket, spare socks, a towel for the car and a warm layer for the evenings."),
 ("user", "Any tips for finding a place to stay?"),
 ("assistant", "Filter for pet-friendly listings, check for a cleaning fee, and ask whether dogs can stay alone in the room."),
 ("user", "What about food on the road?"),
 ("assistant", "Bring water and a bowl, some snacks, and plan a stop every ninety minutes for a stretch."),
 ("user", "Is it worth booking dinner in advance?"),
 ("assistant", "On a weekend, yes. Pubs with gardens are often dog-friendly, but call ahead to check."),
 ("user", "Last thing: any idea for a rainy afternoon?"),
 ("assistant", "Try a covered market, a seaside cafe, or a long walk in good boots. The beach is lovely in the rain."),
]
sysm = {"role": "system", "content": SYS}; qm = {"role": "user", "content": Q}
base = ntok(tmpl([sysm, qm]))
msgs = []
for role, text in CHAT:
    m = {"role": role, "content": text}
    one = ntok(tmpl([sysm, m, qm])) - base
    msgs.append({"role": role, "text": text, "pieces": pieces(text), "cost": one})
# check additivity: full template vs base + sum(costs)
full = ntok(tmpl([sysm] + [{"role": m["role"], "content": m["text"]} for m in msgs] + [qm]))
est = base + sum(m["cost"] for m in msgs)
out = {"system": SYS, "question": Q, "qtokens": ntok(Q), "base": base, "messages": msgs}
# write the numbers into context.html, between "const DATA = " and the end of that line
page = sys.argv[1]
html = open(page, encoding="utf-8").read()
start = html.index("const DATA = ") + len("const DATA = ")
end = html.index(";\n", start)
html = html[:start] + json.dumps(out, ensure_ascii=False) + html[end:]
open(page, "w", encoding="utf-8").write(html)
print("wrote", page)
print("base (system + question + formatting):", base)
print("per message [text tokens -> total with formatting]:", [(len(m["pieces"]), m["cost"]) for m in msgs])
print("full template:", full, " additive estimate:", est, " text-only tokens:", sum(len(m["pieces"]) for m in msgs) + ntok(Q))
print("Biscuit pieces:", [p for p in msgs[0]["pieces"]])
