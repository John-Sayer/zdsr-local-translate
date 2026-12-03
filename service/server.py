#!/usr/bin/env python3
"""Local translation HTTP service for the ZDSR translation addin.

The addin sends plain text to POST /translate?src=AUTO&dst=CHS and speaks
the returned text. The service listens on 127.0.0.1 only and never sends
text to a remote server.

Two backends are supported:

* ``openai``       - any OpenAI-compatible chat endpoint (for example LM Studio)
* ``llama-server`` - a local llama.cpp server started by this service on demand
"""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(ROOT, "config.json")
GLOSSARY_PATH = os.path.join(ROOT, "glossary.txt")

DEFAULTS = {
    "port": 26610,
    "backend": "openai",
    "base_url": "http://127.0.0.1:1234",
    "model": "local-model",
    "api_key": "",
    "llama_server": "",
    "model_path": "",
    "internal_port": 26611,
    "context": 2048,
    "chunk_tokens": 700,
    "temperature": 0.2,
    "top_p": 0.6,
    "request_timeout": 120,
    "idle_minutes": 10,
    "preload": False,
}

LANG = {
    "CHS": "中文", "CHT": "繁体中文", "CHYUE": "粤语",
    "ENG": "英语", "JPN": "日语", "KOR": "韩语",
    "FRA": "法语", "DEU": "德语", "RUS": "俄语",
    "ESN": "西班牙语", "PTG": "葡萄牙语", "ITA": "意大利语",
    "TH": "泰语", "TRK": "土耳其语", "PLK": "波兰语",
}
LANG_EN = {
    "ENG": "English", "CHS": "Chinese", "CHT": "Traditional Chinese",
    "JPN": "Japanese", "KOR": "Korean", "FRA": "French", "DEU": "German",
    "RUS": "Russian", "ESN": "Spanish", "PTG": "Portuguese",
    "ITA": "Italian", "TH": "Thai", "TRK": "Turkish", "PLK": "Polish",
}

RETRY_DELAYS = (1, 2, 4, 8, 16)


def log(message: str) -> None:
    print(time.strftime("%Y-%m-%d %H:%M:%S"), message, flush=True)


def load_config() -> dict:
    cfg = dict(DEFAULTS)
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, encoding="utf-8") as f:
            cfg.update(json.load(f))
    return cfg


CFG = load_config()
CHUNK_TOKENS = int(CFG.get("chunk_tokens", 700))


class Backend:
    """A small OpenAI-compatible client with optional llama-server management."""

    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.kind = str(cfg.get("backend", "openai")).lower()
        self.base = str(cfg.get("base_url", "http://127.0.0.1:1234")).rstrip("/")
        self.model = str(cfg.get("model", "local-model"))
        self.api_key = str(cfg.get("api_key", ""))
        self.timeout = int(cfg.get("request_timeout", 120))
        self.last = 0.0
        self.proc = None
        self.lock = threading.Lock()
        self.pid_path = os.path.join(ROOT, "llama-server.pid")
        if self.kind == "llama-server":
            self.port = int(cfg.get("internal_port", 26611))
            self.base = f"http://127.0.0.1:{self.port}"
            self.context = int(cfg.get("context", 2048))
            self.idle = int(cfg.get("idle_minutes", 10))
            self.exe = str(cfg.get("llama_server", ""))
            self.model_path = str(cfg.get("model_path", ""))

    def ensure(self) -> None:
        if self.kind != "llama-server":
            return
        with self.lock:
            self.last = time.time()
            if self.proc and self.proc.poll() is None:
                return
            if not self.exe or not self.model_path:
                raise RuntimeError(
                    "llama-server backend requires llama_server and model_path in config.json"
                )
            cmd = [
                self.exe, "--host", "127.0.0.1", "--port", str(self.port),
                "-ngl", "99", "-np", "1", "--no-webui",
                "-m", self.model_path, "-c", str(self.context),
            ]
            log("starting llama-server")
            self.proc = subprocess.Popen(
                cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            try:
                with open(self.pid_path, "w", encoding="utf-8") as f:
                    f.write(str(self.proc.pid))
            except OSError:
                pass
            for _ in range(240):
                try:
                    with urllib.request.urlopen(self.base + "/health", timeout=1) as r:
                        if r.status == 200:
                            log("llama-server ready")
                            return
                except Exception:
                    pass
                if self.proc.poll() is not None:
                    raise RuntimeError("llama-server exited during startup")
                time.sleep(0.25)
            raise RuntimeError("llama-server startup timed out")

    def chat(self, messages: list, **kwargs) -> str:
        self.ensure()
        body = {"messages": messages, "stream": False}
        body["model"] = self.model if self.kind == "openai" else "local"
        body.update(kwargs)
        data = json.dumps(body).encode("utf-8")
        headers = {"Content-Type": "application/json", "Connection": "close"}
        if self.api_key:
            headers["Authorization"] = "Bearer " + self.api_key
        last_error = None
        for attempt, delay in enumerate(RETRY_DELAYS):
            req = urllib.request.Request(
                self.base + "/v1/chat/completions", data=data, headers=headers
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    payload = json.loads(r.read().decode("utf-8"))
                self.last = time.time()
                return payload["choices"][0]["message"]["content"].strip()
            except Exception as exc:  # connection reset, timeout, HTTP error
                last_error = exc
                if attempt < len(RETRY_DELAYS) - 1:
                    time.sleep(delay)
        raise RuntimeError(f"translation backend failed: {last_error}")

    def reap_if_idle(self) -> None:
        if self.kind != "llama-server" or not self.idle:
            return
        with self.lock:
            if self.proc and self.proc.poll() is None and time.time() - self.last > self.idle * 60:
                log("stopping idle llama-server")
                self.proc.terminate()
                self.proc = None
                try:
                    os.remove(self.pid_path)
                except OSError:
                    pass


_glossary = []
_glossary_mtime = 0.0


def glossary() -> list:
    global _glossary, _glossary_mtime
    try:
        mtime = os.path.getmtime(GLOSSARY_PATH)
    except OSError:
        return []
    if mtime != _glossary_mtime:
        _glossary_mtime = mtime
        _glossary = []
        with open(GLOSSARY_PATH, encoding="utf-8") as f:
            for line in f:
                if line.strip() and not line.startswith("#") and "\t" in line:
                    source, target = line.rstrip("\n").split("\t", 1)
                    _glossary.append((source.strip(), target.strip()))
    return _glossary


def _estimate_tokens(text: str) -> float:
    """Rough token estimate: CJK characters count 1, others count as 4 chars."""
    cjk = 0
    for ch in text:
        code = ord(ch)
        if 0x4E00 <= code <= 0x9FFF or 0x3040 <= code <= 0x30FF or 0xAC00 <= code <= 0xD7AF:
            cjk += 1
    return cjk + (len(text) - cjk) / 4.0


def _split_units(text: str):
    for line in text.splitlines(keepends=True):
        if _estimate_tokens(line) <= CHUNK_TOKENS:
            yield line
            continue
        for sentence in re.split(r"(?<=[。！？!?;；\.])\s*", line):
            if not sentence:
                continue
            if _estimate_tokens(sentence) <= CHUNK_TOKENS:
                yield sentence
                continue
            buf = ""
            for ch in sentence:
                if _estimate_tokens(buf + ch) > CHUNK_TOKENS and buf:
                    yield buf
                    buf = ""
                buf += ch
            if buf:
                yield buf


def _split_chunks(text: str) -> list:
    chunks, current = [], ""
    for unit in _split_units(text):
        if _estimate_tokens(current + unit) > CHUNK_TOKENS and current:
            chunks.append(current)
            current = ""
        current += unit
    if current:
        chunks.append(current)
    return chunks


def _make_prompt(chunk: str, target: str, hits: list, chinese: bool) -> str:
    if chinese:
        prompt = (
            f"将以下文本翻译为{target}，注意只需要输出翻译后的结果，不要额外解释：\n\n{chunk}"
        )
        if hits:
            prompt = (
                "参考下面的翻译：\n"
                + "\n".join(f"{a} 翻译成 {b}" for a, b in hits)
                + "\n\n"
                + prompt
            )
        return prompt
    return (
        f"Translate the following segment into {target}, "
        f"without additional explanation.\n\n{chunk}"
    )


def translate(text: str, src: str, dst: str) -> str:
    text = text.strip()
    if not text:
        return ""
    chinese = dst in ("CHS", "CHT", "CHYUE") or src in ("CHS", "CHT", "CHYUE")
    target = LANG.get(dst, "中文") if chinese else LANG_EN.get(dst, "English")
    chunks = _split_chunks(text)
    if len(chunks) > 1:
        log(f"long text: {len(chunks)} chunks ({len(text)} chars)")
    out = []
    for chunk in chunks:
        hits = [(a, b) for a, b in glossary() if a.lower() in chunk.lower()]
        prompt = _make_prompt(chunk, target, hits, chinese)
        out.append(
            BACKEND.chat(
                [{"role": "user", "content": prompt}],
                temperature=float(CFG.get("temperature", 0.2)),
                top_p=float(CFG.get("top_p", 0.6)),
                max_tokens=1024,
            )
        )
    return "\n".join(part for part in out if part)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def send_text(self, code: int, body: str) -> None:
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        # Close after each response. Keeping the connection open makes the
        # server read again after the client has gone, which shows up as a
        # ConnectionResetError (WinError 10054) on Windows.
        self.send_header("Connection", "close")
        self.close_connection = True
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if urlparse(self.path).path == "/health":
            self.send_text(200, "ok")
        else:
            self.send_text(404, "not found")

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/translate":
            self.send_text(404, "not found")
            return
        query = {k: v[0] for k, v in parse_qs(parsed.query).items()}
        length = int(self.headers.get("Content-Length", 0))
        text = self.rfile.read(length).decode("utf-8")
        start = time.perf_counter()
        try:
            result = translate(text, query.get("src", "AUTO"), query.get("dst", "CHS"))
            elapsed = (time.perf_counter() - start) * 1000
            log(
                f"translate {query.get('src', 'AUTO')}->{query.get('dst', 'CHS')} "
                f"{len(text)} chars {elapsed:.0f} ms"
            )
            self.send_text(200, result)
        except Exception as exc:
            log(f"error: {exc!r}")
            self.send_text(500, f"translation failed: {exc}")


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False

    def shutdown_request(self, request):
        # The server closes its side first; a half-close avoids most resets.
        try:
            request.shutdown(socket.SHUT_WR)
            request.settimeout(2)
            while request.recv(4096):
                pass
        except OSError:
            pass
        self.close_request(request)


BACKEND = None


def reaper() -> None:
    while True:
        time.sleep(30)
        if BACKEND:
            BACKEND.reap_if_idle()


def main() -> None:
    global BACKEND
    BACKEND = Backend(CFG)
    if CFG.get("preload"):
        threading.Thread(target=BACKEND.ensure, daemon=True).start()
    threading.Thread(target=reaper, daemon=True).start()
    port = int(CFG.get("port", 26610))
    log(f"listening on 127.0.0.1:{port}, backend={BACKEND.kind}")
    Server(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
