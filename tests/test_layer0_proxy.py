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


def test_contextual_mode_lemmas_and_nahw_cues():
    g = Layer0ArabicGrounder(enable_contextual=True)
    hdr, meta = g.build_grounding_header("قد من الله على العباد، وهذا المعنى المختلف فيه واضح")
    assert meta["injected"] is True and meta["contextual"] is True
    assert "Root/Wazn/Lemma:" in hdr
    assert "VERB (root=منن" in hdr
    assert "PASSIVE participle" in hdr


def test_sarfi_only_surgical_mode_and_24_thread_concurrency():
    import concurrent.futures
    from rootformer_analyzer.layer0_proxy import HighConcurrencyLayer0HTTPServer

    g_surg = Layer0ArabicGrounder(sarfi_only=True)
    hdr_plain, m_plain = g_surg.build_grounding_header("ذهب زيد إلى المسجد وكتب رسالة")
    assert hdr_plain == "" and m_plain["injected"] is False
    hdr_sarfi, m_sarfi = g_surg.build_grounding_header("المؤثر فيه هو الأثر المفعول الحادث")
    assert m_sarfi["injected"] is True and "PASSIVE participle" in hdr_sarfi and "Root/Wazn:" not in hdr_sarfi

    class FastMock(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            return

        def do_POST(self):
            _ = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            resp = b'{"choices":[{"message":{"role":"assistant","content":"ok"}}]}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

    up = HighConcurrencyLayer0HTTPServer(("127.0.0.1", 0), FastMock)
    threading.Thread(target=up.serve_forever, daemon=True).start()
    g_ctx = Layer0ArabicGrounder(enable_contextual=True)
    prx = HighConcurrencyLayer0HTTPServer(("127.0.0.1", 0), make_proxy_handler(f"http://127.0.0.1:{up.server_address[1]}", g_ctx))
    threading.Thread(target=prx.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{prx.server_address[1]}/v1/chat/completions"
        payload = json.dumps({"model": "m", "messages": [{"role": "user", "content": "قد من الله على محدث العالم"}]}).encode()

        def _req(_i):
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read().decode())

        with concurrent.futures.ThreadPoolExecutor(max_workers=24) as ex:
            outs = list(ex.map(_req, range(24)))
        assert len(outs) == 24
        assert all(o["rootformer_layer0"]["injected"] is True for o in outs)
    finally:
        prx.shutdown()
        up.shutdown()


