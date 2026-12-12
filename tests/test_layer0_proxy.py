#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for `rootformer_analyzer.layer0_proxy`."""

from __future__ import annotations

import json
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

from rootformer_analyzer.layer0_proxy import (
    Layer0ArabicGrounder,
    make_proxy_handler,
    should_inject_arabic_layer0,
)


def test_code_and_khalilswe_bypass():
    g = Layer0ArabicGrounder()
    code_msgs = [{"role": "user", "content": "def add(a, b): return a + b"}]
    out, meta = g.enrich_messages(code_msgs)
    assert out is code_msgs and meta["injected"] is False and meta["latency_ms"] == 0.0

    swe_msgs = [
        {"role": "system", "content": "You are KhalilSWE v4.5"},
        {"role": "user", "content": "=== PROTECTED ROOT FRAME [AK-05] ===\nالعالم حادث"},
    ]
    assert should_inject_arabic_layer0(swe_msgs)[0] is False


def test_sarfi_hudud_and_sub5ms_latency():
    g = Layer0ArabicGrounder()
    g.build_grounding_header("المؤثر فيه هو الأثر المفعول الحادث")
    hdr, meta = g.build_grounding_header("المؤثر فيه هو الأثر المفعول الحادث")
    assert meta["injected"] is True and meta["latency_ms"] < 5.0
    assert "PASSIVE participle" in hdr

    kalam = "العالم حادث، وقد نصب الشارع الأمارة دليلا مخصصا للعام عند الأصوليين."
    hdr2, _ = g.build_grounding_header(kalam)
    assert "universal expression" in hdr2
    assert "مُخَصِّص" in hdr2


def test_http_proxy_roundtrip():
    seen = {}

    class MockUp(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            return

        def do_POST(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            seen["raw"] = raw
            resp = b'{"choices":[{"message":{"role":"assistant","content":"ok"}}]}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

    up = HTTPServer(("127.0.0.1", 0), MockUp)
    threading.Thread(target=up.serve_forever, daemon=True).start()
    prx = HTTPServer(("127.0.0.1", 0), make_proxy_handler(f"http://127.0.0.1:{up.server_address[1]}", Layer0ArabicGrounder()))
    threading.Thread(target=prx.serve_forever, daemon=True).start()
    try:
        body = json.dumps({"model": "m", "messages": [{"role": "user", "content": "المؤثر فيه هو الأثر المفعول الحادث"}]}).encode()
        req = urllib.request.Request(f"http://127.0.0.1:{prx.server_address[1]}/v1/chat/completions", data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read().decode())
        assert d["rootformer_layer0"]["injected"] is True
        assert "PASSIVE participle" in json.loads(seen["raw"].decode())["messages"][0]["content"]
    finally:
        prx.shutdown()
        up.shutdown()
