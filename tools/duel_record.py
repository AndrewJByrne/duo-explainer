#!/usr/bin/env python3
"""Record a board for each preset question in duel.html, for when no model is running.

  python3 tools/duel_record.py duel.html      # needs llama-server on 127.0.0.1:8080

It asks each question 100 times, the same way the page does (same system prompt, random
temperature from 0.2 up to 0.75, the hinge half open), and writes the raw answers into the
page. The page tallies them with the same rules it uses for live answers, and labels the
board "recorded earlier".
"""
import datetime, json, random, re, sys, urllib.request as u
from concurrent.futures import ThreadPoolExecutor

API = "http://127.0.0.1:8080/v1/chat/completions"
page = sys.argv[1]
html = open(page, encoding="utf-8").read()
SYSTEM = re.search(r'const SYSTEM = "([^"]*)";', html).group(1)
block = html[html.index("const QUESTIONS = ["):]
QUESTIONS = re.findall(r'^\s*"([^"]+)",\s*$', block[: block.index("];")], re.M)

def ask(q, temp):
    body = {"messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}],
            "max_tokens": 8, "temperature": temp, "top_p": 1, "top_k": 0, "cache_prompt": True,
            "chat_template_kwargs": {"enable_thinking": False}}
    r = json.load(u.urlopen(u.Request(API, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=60))
    return r["choices"][0]["message"]["content"] or ""

model = json.load(u.urlopen(API.replace("chat/completions", "models"), timeout=10))["data"][0]["id"].split("/")[-1]
when = f"{model}, {datetime.date.today().isoformat()}"
out = {}
for q in QUESTIONS:
    temps = [round(random.uniform(0.2, 0.75), 2) for _ in range(100)]
    with ThreadPoolExecutor(4) as ex:
        out[q] = {"when": when, "answers": list(ex.map(lambda t: ask(q, t), temps))}
    print(f"recorded {q}")

start = html.index("const RECORDED = ") + len("const RECORDED = ")
end = html.index(";\n", start)
html = html[:start] + json.dumps(out, ensure_ascii=False) + html[end:]
open(page, "w", encoding="utf-8").write(html)
print("wrote", page)
