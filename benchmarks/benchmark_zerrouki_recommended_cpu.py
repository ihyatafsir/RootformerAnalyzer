#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
benchmark_zerrouki_recommended_cpu.py
=====================================
Rigorous, 100% apples-to-apples CPU evaluation of the exact tools and modules
recommended by Taha Zerrouki (author of PyArabic, Qalsadi, Tashaphyne, Mishkal):

  1. `Qalsadi v0.5.1 Analex()[0]`      (previous unranked first-candidate baseline)
  2. `Qalsadi v0.5.1 Lemmatizer`       (Taha's recommended single-best selector)
  3. `Qalsadi v0.5.1 Analex (MaxFreq)` (frequency-ranked single-best selector)
  4. `Qalsadi v0.5.1 Any-Cand Oracle`  (Arramooz upper-bound candidate recall)
  5. `Mishkal v0.4.1`                  (full contextual morphological + Sylajone
                                        syntactic + Asmai semantic + Maskouk
                                        collocation disambiguator & diacritizer)

Evaluated on the EXACT same 3 suites as `arabic_tools_head_to_head_results.json`:
  - Suite 1: Full Quranic Arabic Corpus (QAC: 50,268 root-bearing words in full verse context)
  - Suite 2: Full Classical Scholastic Gold (17,468 content words across 500 passages)
  - Suite 3: 24 Unvocalized Classical Active vs. Passive `مـ` Participle Minimal Pairs
"""

from __future__ import annotations

import json
import multiprocessing as mp
import re
import sys
import time
import warnings
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

warnings.filterwarnings("ignore")

import pyarabic.araby as araby
import qalsadi.analex
import qalsadi.lemmatizer
import mishkal.tashkeel

REPO_ROOT = Path("/root/rootformer")
RF_PKG = REPO_ROOT / "RootformerAnalyzer_pkg"
BENCH_DATA = RF_PKG / "benchmarks" / "data"
PKG_DATA = RF_PKG / "rootformer_analyzer" / "data"
OUT_JSON = REPO_ROOT / "stage15.2" / "data" / "zerrouki_lemmatizer_mishkal_eval.json"

sys.path.insert(0, str(RF_PKG))
from rootformer_analyzer import V5_CLOSED_PARTICLE_LATTICE  # noqa: E402
from rootformer_analyzer.core.lexicon_index import norm_root  # noqa: E402

WEAK_OR_HAMZA = set("ءأإآٱاؤئويى")
DIAC_NO_DAGGER_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u06D6-\u06ED\u0640]")
ALL_DIAC_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
NO_DAGGER_EXPAND = {
    "هذا", "هذه", "هذان", "هذين", "هؤلاء", "ذلك", "ذلكم", "ذلكما", "ذلكن",
    "كذلك", "لذلك", "فذلك", "وذلك", "بذلك", "هكذا", "لكن", "ولكن", "فلكن",
    "الرحمن", "رحمن", "وبالرحمن", "للرحمن", "الله", "والله", "بالله", "تالله",
    "لله", "فلله", "إله", "إلهكم", "إلهنا", "إلههم", "وإلهكم",
}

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
    np_, ng = strict_norm_root(p), strict_norm_root(gold)
    if not np_ or not ng:
        return False
    if np_ == ng:
        return True
    if allow_khalil_geminate:
        if len(np_) == 2 and len(ng) == 3 and ng == np_ + np_[1]:
            return True
        if len(ng) == 2 and len(np_) == 3 and np_ == ng + ng[1]:
            return True
    return False


def summarize_predictions(preds: List[Optional[str]], golds: List[str], wps: float) -> Dict[str, Any]:
    n = len(golds)
    true_ok = abstain = true_wrong = 0
    weak_tot = weak_ok = hamza_tot = hamza_ok = gem_tot = gem_ok = sound_tot = sound_ok = 0

    for pred, gold in zip(preds, golds):
        cp = clean_pred_root(pred)
        is_weak = any(c in "ويى" for c in gold)
        is_hamza = any(c in "ءأإآؤئ" for c in gold)
        is_gem = (len(gold) == 3 and gold[1] == gold[2]) or len(gold) == 2
        is_sound = not (is_weak or is_hamza or is_gem)

        if is_weak: weak_tot += 1
        if is_hamza: hamza_tot += 1
        if is_gem: gem_tot += 1
        if is_sound: sound_tot += 1

        if not cp:
            abstain += 1
            continue

        if match_true_root(cp, gold, True):
            true_ok += 1
            if is_weak: weak_ok += 1
            if is_hamza: hamza_ok += 1
            if is_gem: gem_ok += 1
            if is_sound: sound_ok += 1
        else:
            true_wrong += 1

    predicted = n - abstain
    return {
        "total": n,
        "predicted": predicted,
        "abstain": abstain,
        "abstain_pct": round(abstain / max(1, n) * 100, 2),
        "true_root_correct": true_ok,
        "true_root_acc_pct": round(true_ok / max(1, n) * 100, 2),
        "true_gated_prec_pct": round(true_ok / max(1, predicted) * 100, 2),
        "true_wrong": true_wrong,
        "true_qr": round(true_ok / max(1, true_wrong), 2),
        "by_class": {
            "sound": {"total": sound_tot, "true_pct": round(sound_ok / max(1, sound_tot) * 100, 2)},
            "weak_waw_ya": {"total": weak_tot, "true_pct": round(weak_ok / max(1, weak_tot) * 100, 2)},
            "hamzated": {"total": hamza_tot, "true_pct": round(hamza_ok / max(1, hamza_tot) * 100, 2)},
            "geminate": {"total": gem_tot, "true_pct": round(gem_ok / max(1, gem_tot) * 100, 2)},
        },
        "single_core_words_per_sec": round(wps, 1),
    }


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


def chunk_list(lst: List[Any], k: int) -> List[List[Any]]:
    if not lst:
        return []
    sz = max(1, (len(lst) + k - 1) // k)
    return [lst[i : i + sz] for i in range(0, len(lst), sz)]


# --- Multiprocessing workers ---
_W_AN = None
_W_LEM = None
_W_MISH = None


def _init_qalsadi():
    global _W_AN, _W_LEM
    warnings.filterwarnings("ignore")
    _W_AN = qalsadi.analex.Analex()
    _W_LEM = qalsadi.lemmatizer.Lemmatizer()


def _qalsadi_worker(words: List[str]) -> Dict[str, Tuple[Optional[str], Optional[str], Optional[str], List[str]]]:
    """Returns per word: (raw0_root, lemmatizer_root, maxfreq_root, all_roots)."""
    out = {}
    for w in words:
        try:
            cands = _W_AN.check_word(w)
            all_roots = []
            cands_with_root = []
            for c in cands:
                cr = clean_pred_root(getattr(c, "root", None))
                if cr:
                    cands_with_root.append((c, cr))
                    if cr not in all_roots:
                        all_roots.append(cr)

            raw0 = all_roots[0] if all_roots else None
            maxfreq = max(cands_with_root, key=lambda x: getattr(x[0], "freq", 0))[1] if cands_with_root else None

            # Official Qalsadi.Lemmatizer selection
            sn_list = _W_LEM.analyze([cands]) if cands else []
            chosen_lem = sn_list[0].get_lemma() if sn_list else ""
            lem_root = None
            if chosen_lem and cands_with_root:
                matching = [
                    (c, cr) for c, cr in cands_with_root
                    if araby.strip_tashkeel(getattr(c, "lemma", "") or "") == chosen_lem
                ]
                if matching:
                    lem_root = max(matching, key=lambda x: getattr(x[0], "freq", 0))[1]
                else:
                    # Fallback if Lemmatizer chose a stopword/form without root: check if chosen_lem is stopword
                    # If stopword chosen by Lemmatizer, keep None (abstain) just like Rootformer on particles!
                    _, pos_type = sn_list[0].get_lemma(return_pos=True)
                    lem_root = None if pos_type == "stopword" else maxfreq
            out[w] = (raw0, lem_root, maxfreq, all_roots)
        except Exception:
            out[w] = (None, None, None, [])
    return out


def _init_mishkal():
    global _W_MISH
    warnings.filterwarnings("ignore")
    _W_MISH = mishkal.tashkeel.TashkeelClass()
    _W_MISH.set_limit(10000)


def _mishkal_analyze_tokens(voc: mishkal.tashkeel.TashkeelClass, tokens: List[str]) -> List[Optional[str]]:
    """Run Mishkal's authentic contextual pipeline (pre_tashkeel + stat_tashkeel + full_stemmer + reduce + choose)."""
    if not tokens:
        return []
    text = " ".join(tokens)
    try:
        t = voc.pre_tashkeel(text)
        if voc.get_enabled_stat_tashkeel():
            t = voc.stat_tashkeel(t)
        detailled_syntax, synodelist = voc.full_stemmer(t)

        prev_idx = False
        prev_case_idx = False
        prev_rel = False
        prev = None
        for ci, (wcl, csyn) in enumerate(zip(detailled_syntax, synodelist)):
            pre_n = synodelist[ci - 1] if ci > 0 else None
            nxt_n = synodelist[ci + 1] if ci + 1 < len(detailled_syntax) else None
            if prev_idx and prev_case_idx:
                prev = detailled_syntax[prev_idx][prev_case_idx]
            voc._TashkeelClass__reduce_cases(wcl, csyn, prev, pre_n, nxt_n)

        chosen_pairs: List[Tuple[str, Optional[str]]] = []
        for ci, (wcl, csyn) in enumerate(zip(detailled_syntax, synodelist)):
            pre_n = synodelist[ci - 1] if ci > 0 else None
            nxt_n = synodelist[ci + 1] if ci + 1 < len(detailled_syntax) else None
            if prev_idx and prev_case_idx:
                prev = detailled_syntax[prev_idx][prev_case_idx]
            c_idx = voc._TashkeelClass__choose_tashkeel(wcl, csyn, prev, pre_n, nxt_n, prev_rel)
            prev_rel = prev.get_next_relation(c_idx) if prev else False
            cur = wcl[c_idx]
            prev_idx = ci
            prev_case_idx = c_idx
            prev = cur
            surf = araby.strip_tashkeel(cur.get_word() or "")
            chosen_pairs.append((surf, clean_pred_root(cur.get_root())))

        # Align chosen_pairs back to input tokens robustly
        if len(chosen_pairs) == len(tokens):
            return [r for _, r in chosen_pairs]
        aligned: List[Optional[str]] = []
        j = 0
        for tok in tokens:
            t_clean = araby.strip_tashkeel(tok)
            found = None
            for k in range(j, min(len(chosen_pairs), j + 4)):
                if chosen_pairs[k][0] == t_clean:
                    found = chosen_pairs[k][1]
                    j = k + 1
                    break
            aligned.append(found)
        return aligned
    except Exception:
        return [None] * len(tokens)


def _mishkal_worker(batch: List[Tuple[Any, List[str]]]) -> List[Tuple[Any, List[Optional[str]]]]:
    res = []
    for key, toks in batch:
        res.append((key, _mishkal_analyze_tokens(_W_MISH, toks)))
    return res


def run_suite3_mishkal() -> Dict[str, Any]:
    voc = mishkal.tashkeel.TashkeelClass()
    details = []
    ok = 0
    t0 = time.time()
    for surf, skel, sent, exp in SARFI_24_PAIRS:
        out = voc.tashkeel(sent).strip()
        match_tok = ""
        for tk in out.split():
            if araby.strip_tashkeel(tk) == surf:
                match_tok = tk
                break
        letters, marks = araby.separate(match_tok)
        penult_mark = marks[-2] if len(marks) >= 2 else ""
        if araby.KASRA in penult_mark:
            pred = "active"
        elif araby.FATHA in penult_mark:
            pred = "passive"
        else:
            pred = "unvocalized"
        hit = (pred == exp)
        if hit:
            ok += 1
        details.append({
            "sentence": sent,
            "target": surf,
            "expected": exp,
            "mishkal_pred": pred,
            "mishkal_tok": match_tok,
            "mishkal_full": out,
            "correct": hit,
        })
    return {
        "total": len(SARFI_24_PAIRS),
        "mishkal_correct": ok,
        "mishkal_pct": round(ok / len(SARFI_24_PAIRS) * 100.0, 2),
        "elapsed_sec": round(time.time() - t0, 2),
        "details": details,
    }


def main():
    t_start = time.time()
    print("=== [1/4] Suite 3: Mishkal v0.4.1 on Sarfi-24 Minimal Pairs ===", flush=True)
    s3 = run_suite3_mishkal()
    print(f"    -> Mishkal Sarfi-24: {s3['mishkal_correct']}/24 ({s3['mishkal_pct']}%) in {s3['elapsed_sec']}s", flush=True)

    # Load QAC (50,268) & Classical (17,468)
    qac_words = load_qac_verses(BENCH_DATA / "quran-morphology.txt")
    gold_indices = [i for i, x in enumerate(qac_words) if x["gold_root"]]
    qac_golds = [qac_words[i]["gold_root"] for i in gold_indices]
    verses_by_id = defaultdict(list)
    for idx, item in enumerate(qac_words):
        verses_by_id[item["verse"]].append((idx, item))
    verse_list = list(verses_by_id.items())

    oracle = load_classical_oracle(PKG_DATA / "attested_registry.tsv", min_src=3)
    passages_tokens: List[List[str]] = []
    with open(BENCH_DATA / "classical_500_gold_testset.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            toks = re.findall(r"[\u0621-\u064a]+", json.loads(line).get("arabic_text", ""))
            if toks:
                passages_tokens.append(toks)
    content_items = [
        (p_i, t_i, w, oracle[w])
        for p_i, toks in enumerate(passages_tokens)
        for t_i, w in enumerate(toks)
        if w in oracle and w not in V5_CLOSED_PARTICLE_LATTICE
    ]
    cls_golds = [x[3] for x in content_items]
    print(f"[+] Loaded QAC={len(gold_indices):,} gold words ({len(verse_list):,} verses) | Classical={len(content_items):,} content words ({len(passages_tokens)} passages)", flush=True)

    # Single-core throughput measurements (honest uncached)
    print("=== [2/4] Measuring Single-Core Uncached Speeds (Qalsadi Lemmatizer & Mishkal) ===", flush=True)
    lem_single = qalsadi.lemmatizer.Lemmatizer()
    t0 = time.time()
    for i in gold_indices[:500]:
        lem_single.lemmatize(qac_words[i]["imlaei"])
    wps_lem = 500.0 / max(time.time() - t0, 1e-6)

    mish_single = mishkal.tashkeel.TashkeelClass()
    mish_single.set_limit(10000)
    t0 = time.time()
    mish_toks = 0
    for _, vitems in verse_list[:80]:
        toks = [it["imlaei"] for _, it in vitems]
        _mishkal_analyze_tokens(mish_single, toks)
        mish_toks += len(toks)
    wps_mish = mish_toks / max(time.time() - t0, 1e-6)
    print(f"    -> Single-Core Speeds: Qalsadi.Lemmatizer={wps_lem:.1f} w/s | Mishkal={wps_mish:.1f} w/s", flush=True)

    # Evaluate Qalsadi variants across all unique word types (10 cores)
    print("=== [3/4] Running Qalsadi (Analex[0], Lemmatizer, MaxFreq, Oracle) on 10 CPU cores ===", flush=True)
    unique_words = sorted({qac_words[i]["imlaei"] for i in gold_indices} | {x[2] for x in content_items})
    ctx = mp.get_context("fork")
    with ctx.Pool(processes=10, initializer=_init_qalsadi) as pool:
        qal_parts = pool.map(_qalsadi_worker, chunk_list(unique_words, 40))
    qal_map: Dict[str, Tuple[Optional[str], Optional[str], Optional[str], List[str]]] = {}
    for part in qal_parts:
        qal_map.update(part)

    def eval_qal_suite(words_seq: List[str], golds_seq: List[str]) -> Dict[str, Any]:
        p_raw0, p_lem, p_maxf, p_ora = [], [], [], []
        for w, g in zip(words_seq, golds_seq):
            r0, rlem, rmf, r_all = qal_map[w]
            p_raw0.append(r0)
            p_lem.append(rlem)
            p_maxf.append(rmf)
            hit_ora = next((r for r in r_all if match_true_root(r, g, True)), r0)
            p_ora.append(hit_ora)
        return {
            "qalsadi_analex_idx0": summarize_predictions(p_raw0, golds_seq, wps_lem),
            "qalsadi_lemmatizer": summarize_predictions(p_lem, golds_seq, wps_lem),
            "qalsadi_max_freq": summarize_predictions(p_maxf, golds_seq, wps_lem),
            "qalsadi_oracle": summarize_predictions(p_ora, golds_seq, wps_lem),
        }

    qac_qal = eval_qal_suite([qac_words[i]["imlaei"] for i in gold_indices], qac_golds)
    cls_qal = eval_qal_suite([x[2] for x in content_items], cls_golds)
    print(
        f"    -> QAC 50,268   : idx0={qac_qal['qalsadi_analex_idx0']['true_root_acc_pct']}% | "
        f"Lemmatizer={qac_qal['qalsadi_lemmatizer']['true_root_acc_pct']}% | "
        f"MaxFreq={qac_qal['qalsadi_max_freq']['true_root_acc_pct']}% | "
        f"Oracle={qac_qal['qalsadi_oracle']['true_root_acc_pct']}%",
        flush=True,
    )
    print(
        f"    -> Classical 17k: idx0={cls_qal['qalsadi_analex_idx0']['true_root_acc_pct']}% | "
        f"Lemmatizer={cls_qal['qalsadi_lemmatizer']['true_root_acc_pct']}% | "
        f"MaxFreq={cls_qal['qalsadi_max_freq']['true_root_acc_pct']}% | "
        f"Oracle={cls_qal['qalsadi_oracle']['true_root_acc_pct']}%",
        flush=True,
    )

    # Evaluate Mishkal in full verse & passage context on 10 CPU cores!
    print("=== [4/4] Running Mishkal v0.4.1 (Full Contextual) on QAC 6,236 Verses + Classical 500 Passages (10 cores) ===", flush=True)
    qac_tasks = [(vid, [it["imlaei"] for _, it in vitems]) for vid, vitems in verse_list]
    cls_tasks = [(p_i, toks) for p_i, toks in enumerate(passages_tokens)]

    t_m = time.time()
    with ctx.Pool(processes=10, initializer=_init_mishkal) as pool:
        qac_mish_batches = pool.map(_mishkal_worker, chunk_list(qac_tasks, 60))
        cls_mish_batches = pool.map(_mishkal_worker, chunk_list(cls_tasks, 30))
    print(f"    -> Mishkal parallel finish in {time.time() - t_m:.1f}s", flush=True)

    mish_qac_map: Dict[int, Optional[str]] = {}
    for batch in qac_mish_batches:
        for vid, roots in batch:
            for (gidx, _), r in zip(verses_by_id[vid], roots):
                mish_qac_map[gidx] = r
    mish_qac_preds = [mish_qac_map.get(i) for i in gold_indices]
    mish_qac_sum = summarize_predictions(mish_qac_preds, qac_golds, wps_mish)

    mish_cls_map: Dict[Tuple[int, int], Optional[str]] = {}
    for batch in cls_mish_batches:
        for p_i, roots in batch:
            for t_i, r in enumerate(roots):
                mish_cls_map[(p_i, t_i)] = r
    mish_cls_preds = [mish_cls_map.get((x[0], x[1])) for x in content_items]
    mish_cls_sum = summarize_predictions(mish_cls_preds, cls_golds, wps_mish)

    print(
        f"    -> Mishkal QAC 50,268   : {mish_qac_sum['true_root_acc_pct']}% (gated prec={mish_qac_sum['true_gated_prec_pct']}%, QR={mish_qac_sum['true_qr']}, abstain={mish_qac_sum['abstain_pct']}%)",
        flush=True,
    )
    print(
        f"    -> Mishkal Classical 17k: {mish_cls_sum['true_root_acc_pct']}% (gated prec={mish_cls_sum['true_gated_prec_pct']}%, QR={mish_cls_sum['true_qr']}, abstain={mish_cls_sum['abstain_pct']}%)",
        flush=True,
    )

    out = {
        "versions": {
            "qalsadi": "0.5.1",
            "mishkal": "0.4.1",
            "arramooz_pysqlite": "0.4.2",
            "sylajone": "0.3.1",
            "asmai": "0.1",
        },
        "suite1_qac_50268": {**qac_qal, "mishkal_contextual": mish_qac_sum},
        "suite2_classical_17468": {**cls_qal, "mishkal_contextual": mish_cls_sum},
        "suite3_sarfi_24": s3,
        "total_wall_sec": round(time.time() - t_start, 2),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"SAVED -> {OUT_JSON} (total {out['total_wall_sec']}s)", flush=True)


if __name__ == "__main__":
    main()
