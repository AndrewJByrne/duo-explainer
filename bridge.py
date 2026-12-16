#!/usr/bin/env python3
"""
Tiny local bridge for the Duo explainer. Runs in Termux, standard library only.

  * serves index.html (the TCP/TLS episode), debate.html (/debate), context.html (/context), tennis.html (/tennis) and duel.html (/duel)
  * appends the page's event log to logs/run-<time>.log (POST /log)
  * proxies /v1/*, /tokenize and /apply-template to llama-server (so the page and the model share one origin)
  * streams the Surface Duo hinge angle at /hinge as server-sent events,
    read from Termux:API's `termux-sensor`

Everything listens on 127.0.0.1 only. No network needed: run it in airplane mode.

  python bridge.py                      # defaults: port 8765, llama-server on 8080
  python bridge.py --sensor "Hinge"     # if your sensor has a different name
  python bridge.py --fake-hinge         # sweep the angle, for testing on a laptop
"""
import argparse, http.client, json, math, os, re, shutil, subprocess, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = {"angle": None}


def read_sensor(name, delay_ms):
    """Follow `termux-sensor` output. It prints a stream of pretty-printed JSON objects."""
    exe = shutil.which("termux-sensor")
    if not exe:
        print("[hinge] termux-sensor not found; the page will show a slider instead")
        return
    subprocess.run([exe, "-c"], capture_output=True)            # release any stale listener
    proc = subprocess.Popen([exe, "-s", name, "-d", str(delay_ms)], stdout=subprocess.PIPE, text=True, bufsize=1)
    print(f"[hinge] listening to sensor matching {name!r}")
    buf, depth = "", 0
    for line in proc.stdout:
        depth += line.count("{") - line.count("}")
        buf += line
        if depth == 0 and buf.strip():
            try:
                obj = json.loads(buf)
                for v in obj.values():
                    if isinstance(v, dict) and v.get("values"):
                        STATE["angle"] = float(v["values"][0])
            except ValueError:
                pass
            buf = ""


def fake_hinge():
    t0 = time.time()
    while True:
        STATE["angle"] = 125 + 55 * math.cos((time.time() - t0) / 6)
        time.sleep(0.1)


class Handler(BaseHTTPRequestHandler):
    llama = ("127.0.0.1", 8080)

    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        path = urlparse(self.path).path
        if path.startswith("/v1/"):
            return self.proxy()
        if path == "/hinge":
            return self.hinge()
        page = {"/": "index.html", "/index.html": "index.html", "/debate": "debate.html", "/debate.html": "debate.html", "/context": "context.html", "/context.html": "context.html", "/tennis": "tennis.html", "/tennis.html": "tennis.html", "/duel": "duel.html", "/duel.html": "duel.html", "/menu": "menu.html", "/menu.html": "menu.html", "/nav.js": "nav.js"}.get(path)
        if page:
            with open(os.path.join(HERE, page), "rb") as f:
                body = f.read()
            self.send_response(200)
            ctype = "application/javascript; charset=utf-8" if page.endswith(".js") else "text/html; charset=utf-8"
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404)

    def do_POST(self):
        path = urlparse(self.path).path
        if path.startswith("/v1/") or path in ("/tokenize", "/apply-template"):
            return self.proxy()
        if path == "/log":
            return self.save_log()
        self.send_error(404)

    def save_log(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if not 0 < length <= 10000:
                raise ValueError("bad length")
            entry = json.loads(self.rfile.read(length))
            run, line = str(entry["run"]), str(entry["line"])
            if not re.fullmatch(r"[A-Za-z0-9-]{1,60}", run):      # it becomes a file name
                raise ValueError("bad run id")
        except (ValueError, KeyError, TypeError):
            return self.send_error(400)
        os.makedirs(os.path.join(HERE, "logs"), exist_ok=True)
        with open(os.path.join(HERE, "logs", f"run-{run}.log"), "a", encoding="utf-8") as f:
            f.write(line.replace("\n", " ") + "\n")
        self.send_response(204)
        self.end_headers()

    def proxy(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        try:
            conn = http.client.HTTPConnection(*self.llama, timeout=120)
            conn.request(self.command, self.path, body=body, headers={"Content-Type": "application/json"})
            resp = conn.getresponse()
        except OSError as e:
            self.send_error(502, f"llama-server not reachable: {e}")
            return
        self.send_response(resp.status)
        self.send_header("Content-Type", resp.getheader("Content-Type", "application/json"))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            while True:
                chunk = resp.read1(4096)      # pass tokens through as soon as they exist
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            conn.close()

    def hinge(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        last, quiet = None, 0
        try:
            while True:
                a = STATE["angle"]
                if a is not None and (last is None or abs(a - last) >= 0.5):
                    self.wfile.write(f"data: {a:.1f}\n\n".encode())
                    self.wfile.flush()
                    last, quiet = a, 0
                else:
                    quiet += 1
                    if quiet >= 30:          # keep-alive every 3 s
                        self.wfile.write(b": ping\n\n")
                        self.wfile.flush()
                        quiet = 0
                time.sleep(0.1)
        except (BrokenPipeError, ConnectionResetError):
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--llama", default="127.0.0.1:8080", help="host:port of llama-server")
    ap.add_argument("--sensor", default="Hinge Angle", help="sensor name, or part of it")
    ap.add_argument("--delay", type=int, default=100, help="sensor delay in ms")
    ap.add_argument("--fake-hinge", action="store_true")
    a = ap.parse_args()
    host, port = a.llama.rsplit(":", 1)
    Handler.llama = (host, int(port))
    target = fake_hinge if a.fake_hinge else (lambda: read_sensor(a.sensor, a.delay))
    threading.Thread(target=target, daemon=True).start()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    srv.daemon_threads = True
    print(f"[bridge] open http://127.0.0.1:{a.port}/ in the browser (model at {a.llama})")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if shutil.which("termux-sensor"):
            subprocess.run(["termux-sensor", "-c"], capture_output=True)


if __name__ == "__main__":
    main()
