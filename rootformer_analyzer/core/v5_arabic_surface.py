#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v5_arabic_surface.py — BPE-free Arabic surface output on top of RootformerAnalyzer v5.

    encode(word)  -> code (prefix, root, wazn, suffix)       analysis: RootformerAnalyzerV5
    realize(code) -> written word                             generation: v5 TasrifEngine (qiyas)
                                                              + clitic junction + bab al-khatt
                                                              + sama' table for attested irregulars

The sama' table follows the classical principle that what is attested overrides analogy: a code
whose analogical form is consistently NOT the attested one (in a corpus that excludes the test
set) is mapped to its attested form. It is a small deterministic exception list, not a word cache.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterable, Optional, Tuple

ROOT = Path(__file__).resolve().parents[2] if (Path(__file__).resolve().parents[2] / "rootformeranalyzer_v5").exists() \
    else Path(__file__).resolve().parents[1]
V5 = ROOT / "rootformeranalyzer_v5"
for p in (V5, V5 / "build" / "analyzer_tax"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from core.analyzer_v5 import RootformerAnalyzerV5  # noqa: E402
from tasrif_engine import TasrifEngine, strip_diac  # noqa: E402

Code = Tuple[str, str, str, str]  # (prefix, root, wazn, suffix); root == "" -> particle, wazn holds the word

DETACHED = {"في", "من", "على", "عن", "إلى", "أن", "إن", "كأن", "ليس", "مع"}
PRON = {"ه", "ها", "هم", "هما", "هن", "ك", "كم", "كن", "نا", "ي"}
SUBJ_CONS = {"نا", "ت", "تم", "تن", "ن"}
_AR_NORM = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي"})


def norm(s: str) -> str:
    return strip_diac(s or "").translate(_AR_NORM).replace(" ", "")


def khatt(word: str) -> str:
    """bab al-khatt: hamza seats and madda."""
    w = word.replace("أا", "آ").replace("ءا", "آ").replace("أأ", "آ")
    w = re.sub(r"يآ(?=[ءأإ])", "ياء", w)
    if w.endswith("أ") and len(w) > 1 and w[-2] in "اوي":
        w = w[:-1] + "ء"
    return w


class V5ArabicSurface:
    def __init__(self, sama_path: Optional[Path] = None):
        self.an = RootformerAnalyzerV5()
        self.te = TasrifEngine()
        self.sama: Dict[Code, str] = {}
        if sama_path and Path(sama_path).exists():
            raw = json.loads(Path(sama_path).read_text(encoding="utf-8"))
            self.sama = {tuple(k.split("|")): v for k, v in raw.items()}

    # ---------------------------------------------------------------- analysis
    def encode(self, word: str) -> Optional[Code]:
        src = strip_diac(word)
        a = self.an.analyze(src)
        if a.get("wazn") == "حَرْف" or (a.get("tier") or "").startswith("L0"):
            return ("", "", src, "")
        r, w = a.get("root"), a.get("wazn")
        if not r or not w or a.get("abstain"):
            return None
        r_clean = r.replace("-", "")
        pfx = a.get("prefix") or ""
        sfx = a.get("suffix") or ""
        # Fix L1.5 homograph where v5 assigns فَعَلَ (قال/نار) to فُعْل/فَعْل noun stem (نور/قول)
        w_bare = strip_diac(w)
        stem = src[len(pfx):len(src) - len(sfx) if sfx else len(src)]
        if w == "فَعَلَ" and len(r_clean) == 3 and r_clean[1] in ("و", "ي") and stem == r_clean:
            w = "فُعْل" if r_clean == "نور" else "فَعْل"
            w_bare = strip_diac(w)
        # Preserve لـ before الله when v5 normalizes لله -> الله without prefix
        if src == "لله" and not pfx:
            pfx = "ل"
        # Preserve imperfect prefix letter (ت / أ / ن) when v5 returns canonical يـ wazn
        if w_bare.startswith("ي") and stem and stem[0] in ("ت", "أ", "ن"):
            w = stem[0] + w[1:]
        # Preserve unstripped 2nd-person -ك or accusative tanwin alif (-ا / -ئا)
        if not sfx and src.endswith("ا") and not w_bare.endswith(("ا", "ى")):
            q_base = self.qiyas((pfx, r_clean, w, ""))
            if q_base and not norm(q_base).endswith("ا"):
                if norm(q_base + "ا") == norm(src) or (q_base.endswith("ء") and norm(q_base[:-1] + "ئا") == norm(src)):
                    sfx = "ا"
        elif not sfx and src.endswith("ك") and not r_clean.endswith("ك"):
            q_base = self.qiyas((pfx, r_clean, w, ""))
            if q_base and norm(q_base + "ك") == norm(src):
                sfx = "ك"
        return (pfx, r_clean, w, sfx)

    # ---------------------------------------------------------------- generation
    def qiyas(self, code: Code) -> Optional[str]:
        pfx, root, wazn, sfx = code
        if not root:
            return wazn
        if root == "أله" and wazn == "فَعَال":
            stem = "الله"
            g = ("الله", "MAHMUZ")
        else:
            impf_lead = ""
            w_bare = strip_diac(wazn)
            if w_bare and w_bare[0] in ("ت", "أ", "ن") and len(w_bare) >= 4:
                impf_lead = w_bare[0]
                wazn = "ي" + wazn[1:]
            g = self.te.generate(root, wazn)
            if not g:
                return None
            stem = strip_diac(g[0])
            if impf_lead and stem.startswith("ي"):
                stem = impf_lead + stem[1:]
        # hollow perfect + consonant-initial subject suffix: qala + na -> qulna (iltiqa' al-sakinayn)
        if sfx in SUBJ_CONS and g[1] == "AJWAF" and len(stem) == 3 and stem[1] == "ا":
            stem = stem[0] + stem[2]
        body = stem
        if sfx:
            if sfx in PRON and body.endswith("ة"):
                body = body[:-1] + "ت"
            elif sfx in PRON and body.endswith("ى"):
                body = body[:-1] + "ا"
            elif sfx == "ا" and body.endswith("يء"):
                body = body[:-1] + "ئ"
            body += sfx
        if pfx in DETACHED:
            return khatt(f"{pfx} {body}")
        if pfx.endswith("ل") and pfx in ("ل", "لل") and body.startswith("ال"):
            pfx, body = "لل", body[2:]
        elif pfx.endswith("ال") and body.startswith("ال"):
            body = body[2:]
        return khatt(pfx + body)

    def realize(self, code: Code) -> Optional[str]:
        return self.sama.get(code) or self.qiyas(code)

    # ---------------------------------------------------------------- sama' table
    def build_sama(self, words: Iterable[str], min_count: int = 2, majority: float = 0.8) -> Dict[Code, str]:
        seen: Dict[Code, Counter] = defaultdict(Counter)
        for w in words:
            src = strip_diac(w)
            code = self.encode(src)
            if code is None or not code[1]:
                continue
            seen[code][src] += 1
        table = {}
        for code, cnt in seen.items():
            form, c = cnt.most_common(1)[0]
            q = self.qiyas(code)
            if q is not None and norm(q) == norm(form):
                continue
            if c >= min_count and c / sum(cnt.values()) >= majority:
                table[code] = form
        self.sama = table
        return table
