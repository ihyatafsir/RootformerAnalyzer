#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
rootformer_analyzer.layer0_proxy
================================
Zero-PyTorch, `<5 ms` CPU Layer-0 Khalīlian, Sībawayhian & Classical *Ḥudūd*
OpenAI-Compatible Proxy for any local/remote LLM (`llama-server`, `vLLM`, `Ollama`).

Benchmarked on `24 GB` GPU (`llama-server`):
  - `enver/rootformer-omni-v25-arabic-code-27b-GGUF` (`Q4_K_M`): `Ṣarfī-24` `18/24 (75.0%) -> 23/24 (95.8%)` (`+20.8 pp`)
  - `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` (`IQ3_XXS`):       `Ṣarfī-24` `17/24 (70.8%) -> 20/24 (83.3%)` (`+12.5 pp`)
  - Pure English / code / `KhalilSWE` prompts bypass completely (`0.0 ms` overhead, `0.000` coding drift).

CLI Usage:
    rootformer-layer0-proxy --upstream http://127.0.0.1:8000 --port 8001
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import threading
import time
import unicodedata
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from rootformer_analyzer.core.analyzer_v5 import RootformerAnalyzerV5
from rootformer_analyzer.sarfi_homograph_disambiguator import SarfiHomographDisambiguator

PKG_DATA_DIR = Path(__file__).resolve().parent / "data"
ARABIC_WORD_RE = re.compile(r"[\u0621-\u064A]{2,}")
ARABIC_TOK_RE = re.compile(r"[\u0621-\u064A\u0671-\u06D3]+")
DIAC_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")
CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
TANWIN_FATH_ALIF_RE = re.compile(r"(م[\u0621-\u064A]{3,6})ا(?=\s|[،.؛:!؟]|$)")
_PREFIX_STRIPS = ("وال", "فال", "بال", "كال", "لل", "و", "ف")


def _norm_hudud(t: str) -> str:
    t = unicodedata.normalize("NFKC", t or "")
    t = DIAC_RE.sub("", t)
    t = re.sub(r"[\u0623\u0625\u0622\u0671]", "\u0627", t)
    t = t.replace("\u0649", "\u064A").replace("\u0629", "\u0647")
    return re.sub(r"\s+", " ", t).strip()


class FastHududLexicon:
    """O(N) sliding word-ngram hash index over the bundled Classical *Ḥudūd* & *Murakkabāt* lexicon."""

    def __init__(self, lexicon_path: Optional[Path] = None) -> None:
        if lexicon_path is None:
            lexicon_path = PKG_DATA_DIR / "murakkabat_and_gharib_lexicon.json"
        self.by_variant: Dict[str, Dict[str, Any]] = {}
        self.max_ngram = 1
        if not lexicon_path.exists():
            return
        data = json.loads(lexicon_path.read_text(encoding="utf-8"))
        for e in data.get("entries", []):
            for v in list(e.get("variants", [])) + [e.get("surface", "")]:
                n = _norm_hudud(v)
                if len(n) >= 3 and n not in self.by_variant:
                    self.by_variant[n] = e
                    wc = n.count(" ") + 1
                    if wc > self.max_ngram:
                        self.max_ngram = min(6, wc)

    @staticmethod
    def _first_word_candidates(w0: str) -> List[str]:
        cands = [w0]
        for p in _PREFIX_STRIPS:
            if w0.startswith(p) and len(w0) >= len(p) + 2:
                rest = w0[len(p):]
                cands.append(rest)
                if p in ("وال", "فال", "بال", "كال", "لل"):
                    cands.append("ال" + rest)
        return cands

    def unpack(self, text: str) -> List[Dict[str, Any]]:
        if not self.by_variant:
            return []
        toks = ARABIC_TOK_RE.findall(_norm_hudud(text))
        n = len(toks)
        consumed = [False] * n
        hits: List[Dict[str, Any]] = []
        seen_surfaces = set()

        for k in range(min(self.max_ngram, n), 0, -1):
            for i in range(0, n - k + 1):
                if any(consumed[i : i + k]):
                    continue
                tail = (" " + " ".join(toks[i + 1 : i + k])) if k > 1 else ""
                matched_ent = None
                for w0 in self._first_word_candidates(toks[i]):
                    cand = w0 + tail
                    if len(cand) >= 3 and cand in self.by_variant:
                        matched_ent = self.by_variant[cand]
                        break
                if matched_ent is not None:
                    for j in range(i, i + k):
                        consumed[j] = True
                    surf = matched_ent.get("surface", "")
                    if surf not in seen_surfaces:
                        seen_surfaces.add(surf)
                        hits.append(matched_ent)
        hits.sort(key=lambda x: -len(x.get("surface", "")))
        return hits


def should_inject_arabic_layer0(messages: List[Dict[str, Any]]) -> Tuple[bool, int, str]:
    """Never injects on KhalilSWE / coding tool frames or messages with `< 2` Arabic words outside code fences."""
    if not messages:
        return False, -1, ""
    for m in messages[:2]:
        c = str(m.get("content", ""))
        if "=== PROTECTED ROOT FRAME [AK-05]" in c or "You are KhalilSWE" in c:
            return False, -1, ""

    for idx in range(len(messages) - 1, -1, -1):
        msg = messages[idx]
        if msg.get("role") != "user":
            continue
        raw = msg.get("content", "")
        if not isinstance(raw, str) or "[ROOTFORMER LAYER-0" in raw:
            return False, -1, ""
        stripped = CODE_FENCE_RE.sub(" ", raw)
        if len(ARABIC_WORD_RE.findall(stripped)) >= 2:
            return True, idx, stripped
        return False, -1, ""
    return False, -1, ""


class Layer0ArabicGrounder:
    """Pure-CPU (`<5 ms` on sentences, zero-PyTorch) Khalīlian + Sībawayhian + 6-Pillar *Ḥudūd* Grounder."""

    def __init__(
        self,
        enable_hudud: bool = True,
        lexicon_path: Optional[Path] = None,
        enable_contextual: bool = False,
        sarfi_only: bool = False,
    ) -> None:
        self._lock = threading.Lock()
        self.rf_v5 = RootformerAnalyzerV5()
        self.sarfi = SarfiHomographDisambiguator()
        self.hudud_lex: Optional[FastHududLexicon] = (
            FastHududLexicon(lexicon_path) if (enable_hudud and not sarfi_only) else None
        )
        self.enable_contextual = bool(enable_contextual)
        self.sarfi_only = bool(sarfi_only)
        # Warm up contextual engine eagerly so concurrent requests never race lazy init
        if self.enable_contextual:
            self.rf_v5.analyze_sentence("محدث العالم", sarfi_disambiguator=self.sarfi)

    def build_grounding_header(
        self,
        text: str,
        max_terms: int = 10,
        max_morph_tokens: int = 14,
        max_context_cues: int = 6,
    ) -> Tuple[str, Dict[str, Any]]:
        with self._lock:
            return self._build_grounding_header_unlocked(
                text,
                max_terms=max_terms,
                max_morph_tokens=max_morph_tokens,
                max_context_cues=max_context_cues,
            )

    def _build_grounding_header_unlocked(
        self,
        text: str,
        max_terms: int = 10,
        max_morph_tokens: int = 14,
        max_context_cues: int = 6,
    ) -> Tuple[str, Dict[str, Any]]:
        t0 = time.perf_counter()
        norm_for_sarfi = TANWIN_FATH_ALIF_RE.sub(r"\1", text)
        s_res = self.sarfi.disambiguate(norm_for_sarfi)

        sarfi_lines: List[str] = []
        seen_sarfi = set()
        seen_sarfi_surfaces = set()
        for r in s_res.get("resolutions", []):
            surf = r.get("surface_ar") or r.get("skeleton") or ""
            voc = r.get("vocalised_ar") or ""
            voice = r.get("resolved_as") or ""
            role_en = r.get("role_en") or ""
            key = (surf, voc, voice)
            if surf and key not in seen_sarfi:
                seen_sarfi.add(key)
                seen_sarfi_surfaces.add(surf)
                tag = "ACTIVE participle (ism fāʿil)" if voice == "active" else "PASSIVE participle (ism mafʿūl)"
                sarfi_lines.append(f"- «{surf}» -> `{voc}` = {tag} ({role_en})")

        term_lines: List[str] = []
        if self.hudud_lex is not None and not self.sarfi_only:
            for t in self.hudud_lex.unpack(text)[:max_terms]:
                surf = t.get("surface", "")
                rt = t.get("root", "—")
                g_en = str(t.get("gloss_en", "")).split(".")[0].strip()[:115]
                if surf and g_en:
                    term_lines.append(f"- «{surf}» (root={rt}): {g_en}")

        morph_items: List[str] = []
        ctx_lines: List[str] = []
        seen_words = set()
        if self.sarfi_only:
            pass
        elif self.enable_contextual:
            # Cap full-sentence analysis window on very long passages for low CPU latency
            raw_toks = ARABIC_TOK_RE.findall(norm_for_sarfi)
            ctx_text = " ".join(raw_toks[:140]) if len(raw_toks) > 140 else norm_for_sarfi
            s_ctx = self.rf_v5.analyze_sentence(ctx_text, sarfi_disambiguator=self.sarfi)
            seen_ctx = set()
            for tok in s_ctx.get("tokens", []):
                w = tok.get("word") or ""
                clean = tok.get("clean") or w
                rule = tok.get("context_rule") or ""
                if len(ctx_lines) < max_context_cues and rule:
                    if rule.startswith("verbal_governor_homograph:"):
                        gov = rule.split(":", 1)[1]
                        ckey = ("vh", clean, gov)
                        if ckey not in seen_ctx:
                            seen_ctx.add(ckey)
                            ctx_lines.append(
                                f"- «{w}» after «{gov}» -> VERB (root={tok.get('root')}, lemma={tok.get('lemma')})"
                            )
                    elif rule.startswith("nominal_governor_homograph:"):
                        gov = rule.split(":", 1)[1]
                        ckey = ("nh", clean, gov)
                        if ckey not in seen_ctx:
                            seen_ctx.add(ckey)
                            ctx_lines.append(
                                f"- «{w}» after «{gov}» -> NOUN (root={tok.get('root')}, lemma={tok.get('lemma')})"
                            )
                    elif rule.startswith("taalluq_passive:") and w not in seen_sarfi_surfaces:
                        prep = rule.split(":", 1)[1]
                        ckey = ("tp", clean, prep)
                        if ckey not in seen_ctx:
                            seen_ctx.add(ckey)
                            ctx_lines.append(
                                f"- «{w} {prep}» -> PASSIVE participle (ism mafʿūl via prepositional taʿalluq)"
                            )
                if len(morph_items) < max_morph_tokens and len(clean) >= 3 and clean not in seen_words:
                    seen_words.add(clean)
                    if not tok.get("abstain") and tok.get("root"):
                        lem = tok.get("lemma") or clean
                        pos = tok.get("pos") or "-"
                        morph_items.append(f"{w}({tok['root']}/{tok.get('wazn') or '-'}/{lem}:{pos})")
        else:
            for w in ARABIC_WORD_RE.findall(text):
                if w in seen_words or len(w) < 3:
                    continue
                seen_words.add(w)
                ar = self.rf_v5.analyze(w)
                if not ar.get("abstain") and ar.get("root"):
                    morph_items.append(f"{w}({ar['root']}/{ar.get('wazn') or '-'})")
                    if len(morph_items) >= max_morph_tokens:
                        break

        sections = ["[ROOTFORMER LAYER-0 KHALĪLIAN & SĪBAWAYHIAN GROUNDING]"]
        if sarfi_lines:
            sections.append("Contextual *Ṣarfī* Voice:\n" + "\n".join(sarfi_lines))
        if ctx_lines:
            sections.append("Contextual *Naḥw* Disambiguation:\n" + "\n".join(ctx_lines))
        if term_lines:
            sections.append("Classical Scholastic *Ḥudūd* & Polysemy Locks:\n" + "\n".join(term_lines))
        if morph_items:
            lbl = "Root/Wazn/Lemma: " if self.enable_contextual else "Root/Wazn: "
            sections.append(lbl + ", ".join(morph_items))

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        meta = {
            "injected": len(sections) > 1,
            "latency_ms": elapsed_ms,
            "sarfi_count": len(sarfi_lines),
            "context_count": len(ctx_lines),
            "terms_count": len(term_lines),
            "morph_count": len(morph_items),
            "contextual": self.enable_contextual,
            "sarfi_only": self.sarfi_only,
        }
        return ("\n".join(sections) if len(sections) > 1 else ""), meta

    def enrich_messages(self, messages: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        ok, idx, ar_text = should_inject_arabic_layer0(messages)
        if not ok or idx < 0:
            return messages, {"injected": False, "latency_ms": 0.0, "reason": "non_arabic_or_code_bypass"}
        header, meta = self.build_grounding_header(ar_text)
        if not header:
            return messages, meta
        out = copy.deepcopy(messages)
        out[idx]["content"] = header + "\n\n" + str(out[idx]["content"])
        return out, meta


def make_proxy_handler(upstream_base: str, grounder: Layer0ArabicGrounder):
    upstream = upstream_base.rstrip("/")

    class Layer0ProxyHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def do_GET(self) -> None:
            if self.path == "/health":
                try:
                    with urllib.request.urlopen(f"{upstream}/health", timeout=5) as r:
                        body, code = r.read(), r.status
                except Exception as e:
                    body = json.dumps({"status": "upstream_unreachable", "detail": str(e)}).encode("utf-8")
                    code = 502
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            req = urllib.request.Request(f"{upstream}{self.path}", method="GET")
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    body = r.read()
                    self.send_response(r.status)
                    self.send_header("Content-Type", r.headers.get("Content-Type", "application/json"))
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
            except urllib.error.HTTPError as e:
                err = e.read()
                self.send_response(e.code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(err)))
                self.end_headers()
                self.wfile.write(err)

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length)
            l0_meta: Optional[Dict[str, Any]] = None
            is_stream = False
            forward_bytes = raw_body

            if self.path.startswith("/v1/chat/completions"):
                try:
                    payload = json.loads(raw_body.decode("utf-8"))
                    is_stream = bool(payload.get("stream", False))
                    msgs = payload.get("messages")
                    if isinstance(msgs, list):
                        new_msgs, l0_meta = grounder.enrich_messages(msgs)
                        if l0_meta.get("injected"):
                            payload["messages"] = new_msgs
                            forward_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                except Exception:
                    forward_bytes = raw_body

            headers = {"Content-Type": "application/json"}
            auth = self.headers.get("Authorization")
            if auth:
                headers["Authorization"] = auth

            req = urllib.request.Request(f"{upstream}{self.path}", data=forward_bytes, headers=headers, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=900) as resp:
                    if is_stream:
                        self.send_response(resp.status)
                        self.send_header("Content-Type", resp.headers.get("Content-Type", "text/event-stream"))
                        self.send_header("Cache-Control", "no-cache")
                        self.close_connection = True
                        self.end_headers()
                        while True:
                            chunk = resp.read(4096)
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            self.wfile.flush()
                        return

                    resp_bytes = resp.read()
                    if l0_meta is not None:
                        try:
                            obj = json.loads(resp_bytes.decode("utf-8"))
                            obj["rootformer_layer0"] = l0_meta
                            resp_bytes = json.dumps(obj, ensure_ascii=False).encode("utf-8")
                        except Exception:
                            pass
                    self.send_response(resp.status)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(resp_bytes)))
                    self.end_headers()
                    self.wfile.write(resp_bytes)
            except urllib.error.HTTPError as e:
                err = e.read()
                self.send_response(e.code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(err)))
                self.end_headers()
                self.wfile.write(err)

    return Layer0ProxyHandler


class HighConcurrencyLayer0HTTPServer(ThreadingHTTPServer):
    """High-backlog HTTP server suitable for concurrent vLLM batch clients (avoids listen(5) resets)."""

    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 128


def main() -> None:
    ap = argparse.ArgumentParser(description="Rootformer <5ms Layer-0 Arabic OpenAI Proxy")
    ap.add_argument("--upstream", default="http://127.0.0.1:8000", help="Upstream llama-server / vLLM / Ollama base URL")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8001)
    ap.add_argument("--no-hudud", action="store_true", help="Disable Classical Hudud termbase (Sarfi + Root/Wazn only)")
    ap.add_argument("--contextual", action="store_true", help="Enable v5.6 contextual analyze_sentence() lemmas & Nahw cues")
    ap.add_argument("--sarfi-only", action="store_true", help="Surgical mode: inject ONLY when contextual Sarfi voice homographs fire")
    args = ap.parse_args()

    t0 = time.perf_counter()
    grounder = Layer0ArabicGrounder(
        enable_hudud=not args.no_hudud,
        enable_contextual=args.contextual,
        sarfi_only=args.sarfi_only,
    )
    boot_s = time.perf_counter() - t0
    srv = HighConcurrencyLayer0HTTPServer((args.host, args.port), make_proxy_handler(args.upstream, grounder))
    print(
        f"[Rootformer Layer-0 Proxy] Ready on http://{args.host}:{args.port}/v1 -> {args.upstream} "
        f"(boot={boot_s:.2f}s, hudud={grounder.hudud_lex is not None}, contextual={grounder.enable_contextual}, sarfi_only={grounder.sarfi_only})",
        flush=True,
    )
    srv.serve_forever()


if __name__ == "__main__":
    main()
