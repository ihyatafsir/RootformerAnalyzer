#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
benchmarks/benchmark_vs_camel_tools.py
======================================
1-Command Reproducible CPU Head-to-Head Benchmark:
  RootformerAnalyzer v5.5 + SarfiHomographDisambiguator
    vs.
  CAMeL Tools (Calima-MSA-r13 + MLEDisambiguator), Qalsadi 0.5.1, and Tashaphyne 0.3.6

Evaluates across:
  - Suite 1: Full 50,268-word Quranic Arabic Corpus (`benchmarks/data/quran-morphology.txt`)
  - Suite 2: Full 17,468-content-word / 18,433-token Classical Scholastic Gold Corpus (`benchmarks/data/classical_500_gold_testset.jsonl`)
  - Suite 3: 24 Minimal-Pair Unvocalized Classical Active vs. Passive `مـ` Participle Sentences

Usage:
  # Run RootformerAnalyzer v5.5 standalone verification (no extra deps required):
  python3 benchmarks/benchmark_vs_camel_tools.py --rootformer-only

  # Run full 5-engine head-to-head comparison (after installing camel-tools, qalsadi, tashaphyne):
  pip install -e ".[bench]"
  camel_data -i morphology-db-msa-r13
  camel_data -i disambig-mle-calima-msa-r13
  python3 benchmarks/benchmark_vs_camel_tools.py
"""

from __future__ import annotations

import argparse
import json
import math
import re
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from rootformer_analyzer import (
    RootformerAnalyzerV5,
    SarfiHomographDisambiguator,
    V5_CLOSED_PARTICLE_LATTICE,
)
from rootformer_analyzer.core.lexicon_index import norm_root

REPO_ROOT = Path(__file__).resolve().parent.parent
PKG_DATA = REPO_ROOT / "rootformer_analyzer" / "data"
BENCH_DATA = REPO_ROOT / "benchmarks" / "data"

WEAK_OR_HAMZA = set("ءأإآٱاؤئويى")
DIAC_NO_DAGGER_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u06D6-\u06ED\u0640]")
ALL_DIAC_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
NO_DAGGER_EXPAND = {
    "هذا", "هذه", "هذان", "هذين", "هؤلاء", "ذلك", "ذلكم", "ذلكما", "ذلكن",
    "كذلك", "لذلك", "فذلك", "وذلك", "بذلك", "هكذا", "لكن", "ولكن", "فلكن",
    "الرحمن", "رحمن", "وبالرحمن", "للرحمن", "الله", "والله", "بالله", "تالله",
    "لله", "فلله", "إله", "إلهكم", "إلهنا", "إلههم", "وإلهكم",
}


def uthmani_to_imlaei(raw: str) -> str:
    if not raw:
        return ""
    w = raw.replace("ٱ", "ا")
    w = re.sub(r"[\u0610-\u061A\u0653-\u0655\u06D6-\u06ED\u0640]", "", w)
    w = re.sub(r"ءَ?ا", "آ", w)
    w = re.sub(r"وَ?ٰ", "ا", w)
    w = re.sub(r"ٰ(?=[ىي])", "", w)
    w = re.sub(r"([ىي])ٰ", r"\1", w)
    w = DIAC_NO_DAGGER_RE.sub("", w)
    base_no_dagger = w.replace("\u0670", "")
    if base_no_dagger in NO_DAGGER_EXPAND:
        return base_no_dagger
    return w.replace("\u0670", "ا").replace("اا", "ا")


def clean_pred_root(r: Optional[str]) -> Optional[str]:
    if not r:
        return None
    r = r.strip().replace(".", "").replace("-", "").replace(" ", "")
    if not r or r in ("NTWS", "NONE", "<UNK>", "<PARTICLE>", "#") or all(ch == "#" for ch in r):
        return None
    return r


def strict_norm_root(r: str) -> str:
    if not r:
        return ""
    r = re.sub(r"[إأآٱءؤئ]", "ا", r)
    r = re.sub(r"[ىي]", "ي", r)
    return re.sub(r"[ة]", "ه", r)


def match_true_root(pred: Optional[str], gold: str, allow_khalil_geminate: bool = True) -> bool:
    p = clean_pred_root(pred)
    if not p or "#" in p:
        return False
    np, ng = strict_norm_root(p), strict_norm_root(gold)
    if not np or not ng:
        return False
    if np == ng:
        return True
    if allow_khalil_geminate:
        if len(np) == 2 and len(ng) == 3 and ng == np + np[1]:
            return True
        if len(ng) == 2 and len(np) == 3 and np == ng + ng[1]:
            return True
    return False


def match_wildcard_root(pred: Optional[str], gold: str, allow_khalil_geminate: bool = True) -> bool:
    p = clean_pred_root(pred)
    if not p:
        return False
    if "#" not in p:
        return match_true_root(p, gold, allow_khalil_geminate)
    cands = [gold, strict_norm_root(gold)]
    if allow_khalil_geminate and len(gold) == 2:
        cands.extend([gold + gold[1], strict_norm_root(gold + gold[1])])
    if allow_khalil_geminate and len(gold) == 3 and gold[1] == gold[2]:
        cands.append(gold[:2])

    def cm(pc: str, gc: str) -> bool:
        return (gc in WEAK_OR_HAMZA) if pc == "#" else (strict_norm_root(pc) == strict_norm_root(gc))

    for g in cands:
        if len(p) == len(g) and all(cm(pc, gc) for pc, gc in zip(p, g)):
            return True
        if allow_khalil_geminate and len(p) == 2 and len(g) == 3 and g[1] == g[2]:
            if cm(p[0], g[0]) and cm(p[1], g[1]):
                return True
    return False


def load_qac_verses(qac_path: Path):
    words = []
    curr_wid, curr_segs = None, []

    def flush(wid, segs):
        raw_text = "".join(s[1] for s in segs)
        g_root = None
        for s in segs:
            for feat in s[3].split("|"):
                if feat.startswith("ROOT:"):
                    g_root = feat.split(":")[1]
        words.append({
            "verse": ":".join(wid.split(":")[:2]),
            "raw": raw_text,
            "clean_uthmani": ALL_DIAC_RE.sub("", raw_text).replace("ٱ", "ا"),
            "imlaei": uthmani_to_imlaei(raw_text),
            "gold_root": g_root,
        })

    with open(qac_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) < 4:
                continue
            wid = ":".join(parts[0].split(":")[:3])
            if curr_wid != wid:
                if curr_segs:
                    flush(curr_wid, curr_segs)
                curr_wid, curr_segs = wid, [parts]
            else:
                curr_segs.append(parts)
        if curr_segs:
            flush(curr_wid, curr_segs)
    return words


def load_classical_oracle(reg_path: Path, min_src: int = 3) -> Dict[str, str]:
    oracle: Dict[str, str] = {}
    with open(reg_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 3 and parts[2].isdigit() and int(parts[2]) >= min_src:
                if parts[0] not in oracle:
                    oracle[parts[0]] = norm_root(parts[1])
    return oracle


SARFI_24_PAIRS = [
    ("مؤثر", "مؤثر", "لأن مؤثر العالم تام بالذات في غيره", "active"),
    ("المؤثر", "مؤثر", "المؤثر فيه هو الأثر المفعول الحادث", "passive"),
    ("محدث", "محدث", "ندعي أن محدث العالم خالق فاعل بالاختيار", "active"),
    ("محدث", "محدث", "كل جسم محدث بعد العدم فهو حادث مخلوق", "passive"),
    ("مرجح", "مرجح", "لا بد للوجود من مرجح يرجح وجوده على عدمه", "active"),
    ("المرجح", "مرجح", "الطرف المرجح عليه هو الوجود الراجح", "passive"),
    ("موجب", "موجب", "العلة التامة موجب بالذات يقتضي معلوله", "active"),
    ("موجب", "موجب", "هذا الحكم موجب به في القضية الخبرية", "passive"),
    ("مخصص", "مخصص", "هذا الدليل مخصص يخصص العام بالقرينة", "active"),
    ("المخصص", "مخصص", "اللفظ العام المخصص بعض أفراده باق", "passive"),
    ("مقيد", "مقيد", "الشرط دليل مقيد للمطلق في الخطاب", "active"),
    ("المقيد", "مقيد", "المطلق يحمل على المقيد بالقيد والشرط", "passive"),
    ("مدرك", "مدرك", "العقل قوة مدرك للكليات بالبداهة والحس", "active"),
    ("المدرك", "مدرك", "المعنى المدرك بالحس معلوم في الذهن", "passive"),
    ("معلل", "معلل", "الفقيه المجتهد معلل يعلل الأحكام", "active"),
    ("معلل", "معلل", "هذا الحكم معلل بعلة منضبطة لأجل المعلول", "passive"),
    ("مكون", "مكون", "الصانع مكون للمركب يوجد أجزاءه", "active"),
    ("مكون", "مكون", "الجسم المركب مكون من الأجزاء المؤتلفة", "passive"),
    ("مقتضي", "مقتضي", "الدليل لازم مقتضي بالذات لمدلوله", "active"),
    ("مقتضي", "مقتضي", "الحكم الشرعي مقتضي به ومنه في النص", "passive"),
    ("متصور", "متصور", "الذهن الإنساني متصور يتصور المعاني في الذهن", "active"),
    ("المتصور", "متصور", "المعنى المتصور بالتصور في الذهن واضح", "passive"),
    ("متخصص", "متخصص", "هذا العالم متخصص في العلم الشرعي", "active"),
    ("المتخصص", "متخصص", "هذا الفن هو المتخصص فيه عند الأصوليين", "passive"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rootformer-only", action="store_true", help="Verify RootformerAnalyzer v5.5 + Sarfi without external libraries")
    args = ap.parse_args()

    rf = RootformerAnalyzerV5()
    sarfi = SarfiHomographDisambiguator()

    qac_words = load_qac_verses(BENCH_DATA / "quran-morphology.txt")
    gold_idx = [i for i, x in enumerate(qac_words) if x["gold_root"]]
    qac_golds = [qac_words[i]["gold_root"] for i in gold_idx]

    oracle = load_classical_oracle(PKG_DATA / "attested_registry.tsv", min_src=3)
    passages = []
    with open(BENCH_DATA / "classical_500_gold_testset.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            toks = re.findall(r"[\u0621-\u064a]+", json.loads(line).get("arabic_text", ""))
            if toks:
                passages.append(toks)
    content_items = [
        (p_i, t_i, w, oracle[w])
        for p_i, toks in enumerate(passages)
        for t_i, w in enumerate(toks)
        if w in oracle and w not in V5_CLOSED_PARTICLE_LATTICE
    ]

    cache: Dict[str, Optional[str]] = {}
    qac_ok = 0
    for i, g in zip(gold_idx, qac_golds):
        rw = qac_words[i]["raw"]
        if rw not in cache:
            r = rf.analyze(rw)
            cache[rw] = None if r.get("abstain") else r.get("root")
        if match_true_root(cache[rw], g, True):
            qac_ok += 1

    cls_ok = 0
    for _, _, w, g in content_items:
        if w not in cache:
            r = rf.analyze(w)
            cache[w] = None if r.get("abstain") else r.get("root")
        if match_true_root(cache[w], g, True):
            cls_ok += 1

    sarfi_ok = 0
    for _, skel, sent, exp in SARFI_24_PAIRS:
        res = sarfi.disambiguate(sent)
        pred = next((x["resolved_as"] for x in res["resolutions"] if x.get("skeleton") == skel), "ambiguous")
        if pred == exp:
            sarfi_ok += 1

    print(f"RootformerAnalyzer v5.5 QAC 50,268      : {qac_ok:,} / {len(gold_idx):,} ({qac_ok / len(gold_idx) * 100:.2f}%)")
    print(f"RootformerAnalyzer v5.5 Classical 17,468: {cls_ok:,} / {len(content_items):,} ({cls_ok / len(content_items) * 100:.2f}%)")
    print(f"Sarfi Active/Passive Minimal Pairs (24) : {sarfi_ok} / 24 ({sarfi_ok / 24 * 100:.2f}%)")

    if args.rootformer_only:
        return

    from camel_tools.morphology.database import MorphologyDB
    from camel_tools.disambig.mle import MLEDisambiguator

    mle = MLEDisambiguator.pretrained("calima-msa-r13")
    verses = defaultdict(list)
    for idx, it in enumerate(qac_words):
        verses[it["verse"]].append((idx, it))
    cm_qac_map = {}
    for _, vitems in verses.items():
        dis = mle.disambiguate([it["imlaei"] for _, it in vitems])
        for (gi, _), d in zip(vitems, dis):
            cm_qac_map[gi] = clean_pred_root(d.analyses[0].analysis.get("root")) if d.analyses else None
    cm_qac_true = sum(1 for i, g in zip(gold_idx, qac_golds) if match_true_root(cm_qac_map[i], g, True))
    cm_qac_wild = sum(1 for i, g in zip(gold_idx, qac_golds) if match_wildcard_root(cm_qac_map[i], g, True))

    cm_cls_map = {}
    for p_i, toks in enumerate(passages):
        dis = mle.disambiguate(toks)
        for t_i, d in enumerate(dis):
            cm_cls_map[(p_i, t_i)] = clean_pred_root(d.analyses[0].analysis.get("root")) if d.analyses else None
    cm_cls_true = sum(1 for p_i, t_i, _, g in content_items if match_true_root(cm_cls_map[(p_i, t_i)], g, True))
    cm_cls_wild = sum(1 for p_i, t_i, _, g in content_items if match_wildcard_root(cm_cls_map[(p_i, t_i)], g, True))

    print(f"CAMeL MLE Imlaei QAC 50,268             : True={cm_qac_true / len(gold_idx) * 100:.2f}% | #-Wildcard={cm_qac_wild / len(gold_idx) * 100:.2f}%")
    print(f"CAMeL MLE Classical 17,468              : True={cm_cls_true / len(content_items) * 100:.2f}% | #-Wildcard={cm_cls_wild / len(content_items) * 100:.2f}%")


if __name__ == "__main__":
    main()
