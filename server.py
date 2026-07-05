#!/usr/bin/env python3
"""Multiplayer AI-founder tier list. Zero dependencies (Python stdlib only).

Realtime sync via Server-Sent Events: every client holds an open /events
stream; moves arrive as POST /move and are broadcast to everyone.
"""
import json
import os
import queue
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ROOT = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(ROOT, "state.json")
PORT = int(os.environ.get("PORT", "3000"))

TIERS = ["S", "A", "B", "C", "D", "F", "pool"]

FOUNDERS = [
    "altman", "elon", "dario", "demis", "ilya", "mira", "greg", "zuck",
    "jensen", "mustafa", "wang", "mensch", "liang", "clem", "noam",
    "emad", "aidan",
]

_lock = threading.Lock()
_clients = {}  # client_id -> {"q": Queue, "name": str, "color": str}
_next_client_id = 0


def _default_state():
    return {t: [] for t in TIERS[:-1]} | {"pool": list(FOUNDERS)}


def _load_state():
    try:
        with open(STATE_FILE) as f:
            raw = json.load(f)
        state = {t: [] for t in TIERS}
        seen = set()
        for tier in TIERS:
            for fid in raw.get(tier, []):
                if fid in FOUNDERS and fid not in seen:
                    state[tier].append(fid)
                    seen.add(fid)
        # anyone missing from the saved file goes back to the pool
        state["pool"].extend(f for f in FOUNDERS if f not in seen)
        return state
    except (OSError, ValueError):
        return _default_state()


_state = _load_state()


def _save_state():
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(_state, f)
    os.replace(tmp, STATE_FILE)


def _broadcast(msg):
    data = json.dumps(msg)
    for c in list(_clients.values()):
        c["q"].put(data)


def _users_msg():
    return {"type": "users",
            "users": [{"name": c["name"], "color": c["color"]}
                      for c in _clients.values()]}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        pass  # keep the console quiet

    def _send_file(self, name, ctype):
        try:
            with open(os.path.join(ROOT, name), "rb") as f:
                body = f.read()
        except OSError:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, obj, status=200):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._send_file("index.html", "text/html; charset=utf-8")
        elif path == "/events":
            self._sse()
        else:
            self.send_error(404)

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/move":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            msg = json.loads(self.rfile.read(length))
            fid, tier = msg["id"], msg["tier"]
            index = int(msg.get("index", 0))
            by = str(msg.get("by", "someone"))[:24]
        except (ValueError, KeyError, TypeError):
            self._send_json({"error": "bad request"}, 400)
            return
        if fid not in FOUNDERS or tier not in TIERS:
            self._send_json({"error": "unknown id or tier"}, 400)
            return
        with _lock:
            for t in TIERS:
                if fid in _state[t]:
                    _state[t].remove(fid)
            index = max(0, min(index, len(_state[tier])))
            _state[tier].insert(index, fid)
            _save_state()
            _broadcast({"type": "state", "tiers": _state,
                        "by": by, "moved": fid, "to": tier})
        self._send_json({"ok": True})

    def _sse(self):
        global _next_client_id
        qs = parse_qs(urlparse(self.path).query)
        name = qs.get("name", ["Anon"])[0][:24] or "Anon"
        color = qs.get("color", ["#999999"])[0][:16]
        q = queue.Queue()

        with _lock:
            _next_client_id += 1
            cid = _next_client_id
            _clients[cid] = {"q": q, "name": name, "color": color}

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()

        try:
            with _lock:
                hello = json.dumps({"type": "state", "tiers": _state})
                self.wfile.write(("data: %s\n\n" % hello).encode())
                self.wfile.flush()
                _broadcast(_users_msg())
            while True:
                try:
                    data = q.get(timeout=15)
                    self.wfile.write(("data: %s\n\n" % data).encode())
                except queue.Empty:
                    self.wfile.write(b": ping\n\n")  # heartbeat
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            with _lock:
                _clients.pop(cid, None)
                _broadcast(_users_msg())


def main():
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    server.daemon_threads = True
    print("Tier list live at http://localhost:%d" % PORT)
    print("Others on your network can join via your LAN IP on port %d" % PORT)
    server.serve_forever()


if __name__ == "__main__":
    main()
