#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
rootformer_analyzer.contextual
==============================
Clean-room Apache-2.0 Khalīlian Lemmatizer & Contextual Sentence Analyzer (v5.6).

Architectural Inspiration (clean-room, zero GPL code or external database data):
  - Single-best dictionary lemmatization (`lemmatize`, `lemmatize_text`) inspired by the
    single-lemma selection workflow highlighted by Taha Zerrouki's open-source `Qalsadi.Lemmatizer`.
  - Multi-layer contextual disambiguation (`analyze_sentence`) combining:
      1. `RootformerAnalyzerV5` (Basran-Andalusian root, wazn & clitic morphology),
      2. `SarfiHomographDisambiguator` (Sībawayhian active/passive `مـ` participle voice), and
      3. Lightweight Classical *Naḥw* syntactic governance cues (*Qarāʾin al-Naḥw*: verbal
         particles `قد/لم/لن/سوف`, nominal governors `في/من/على/إلى/عن/الـ/tanwīn`, *iḍāfah*,
         and prepositional *taʿalluq*) — inspired by the layered design of Taha Zerrouki's
         open-source `Mishkal` while remaining 100% Apache-2.0 and sub-millisecond on CPU.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple, Union

from tasrif_engine import TasrifEngine, strip_diac

_ARABIC_WORD_RE = re.compile(r"[\u0621-\u064A\u0671-\u06D3\u064B-\u065F\u0670]+")
_NORM_TRANS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه"})

# Sībawayh / Ibn Hishām syntactic governors for contextual POS & homograph disambiguation
VERBAL_GOVERNORS = frozenset({
    "قد", "وقد", "لقد", "ولقد", "فقد",
    "لم", "ولم", "فلم", "ألم", "أولم",
    "لن", "ولن", "فلن",
    "سوف", "وسوف", "فسوف",
    "لما", "ولما", "فلما",
    "كي", "لكي", "كيلا", "لكيلا",
    "ألا", "لئلا",
})

NOMINAL_GOVERNORS = frozenset({
    "في", "وفي", "ففي",
    "من", "ومن", "فمن",
    "على", "وعلى", "فعلى",
    "إلى", "الى", "وإلى", "والى", "فإلى",
    "عن", "وعن", "فعن",
    "مع", "ومع", "فمع",
    "عند", "وعند", "فعند",
    "لدى", "بين", "فوق", "تحت", "أمام", "خلف", "نحو", "دون", "بدون", "سوى", "غير", "مثل",
    "كل", "وكل", "فكل", "بكل", "لكل", "بعض",
    "ذو", "ذي", "ذات", "أولو", "أولي",
    "هذا", "هذه", "ذلك", "تلك", "هؤلاء", "أولئك",
    "يا", "أيا", "هيا",
    "إن", "وإن", "فإن", "أن", "لأن", "كأن", "لكن", "لعل", "ليت",
})

PASSIVE_TAALLUQ_PREPS = frozenset({
    "فيه", "فيها", "فيهم",
    "عليه", "عليها", "عليهم",
    "به", "بها", "بهم",
    "منه", "منها", "منهم",
    "عنه", "عنها", "عنهم",
    "إليه", "اليه", "إليها", "إليهم",
})

# Contextual particle/open-class homographs resolved by governing syntax
CONTEXTUAL_HOMOGRAPHS: Dict[str, Dict[str, Tuple[str, str, str]]] = {
    # surface_bare -> { "V": (root, wazn, lemma), "N": (root, wazn, lemma) }
    "من": {"V": ("منن", "فَعَلَ", "من")},
    "قد": {"V": ("قدد", "فَعَلَ", "قد")},
    "أم": {"N": ("أمم", "فُعْل", "أم")},
    "ام": {"N": ("أمم", "فُعْل", "أم")},
    "ان": {"V": ("أنن", "فَعَلَ", "أن")},
    "أن": {"V": ("أنن", "فَعَلَ", "أن")},
    "عن": {"V": ("عنن", "فَعَلَ", "عن")},
    "قل": {"V": ("قول", "فُلْ", "قال")},
}

# Definite/prepositional proclitics that unambiguously certify a nominal host
_NOMINAL_PFX = frozenset({"ال", "وال", "فال", "بال", "كال", "ولل", "فلل", "لل", "ب", "وب", "ك"})
_VERBAL_SFX = frozenset({
    "وا", "تما", "تم", "تن", "ت",
    "تموه", "تموها", "تموهم",
    "ناه", "ناها", "ناك", "ناهم", "ناكم", "ناهما",
    "وه", "وها", "وهم", "وكم", "وك",
    "ته", "تها", "تهم", "تكم", "تك",
    "ونك", "ونه", "ونها", "ونهم", "ونكم", "وني",
})

_VERBAL_WAZN_PREFIXES = (
    "استفعل", "يستفعل", "تستفعل", "نستفعل", "أستفعل",
    "افتعل", "يفتعل", "تفتعل", "نفتعل", "أفتعل", "افتع", "يفتع", "تفتع",
    "انفعل", "ينفعل", "تنفعل", "ننفعل", "أنفعل",
    "تفاعل", "يتفاعل", "تتفاعل", "نتفاعل", "أتفاعل",
    "تفعلل", "يتفعلل", "تتفعلل",
    "تفعل", "يتفعل", "تتفعل", "نتفعل", "أتفعل",
    "أفعل", "يفعل", "تفعل", "نفعل", "افعل",
    "فاعل", "يفاعل", "تفاعل", "نفاعل", "أفاعل",
    "فعلل", "يفعلل",
    "فعل", "يفع", "تفع", "نفع", "أفع", "افع", "فل",
)

# Canonical nominal/participle wazn skeletons (never treated as finite verbs)
_NOMINAL_WAZN_EXACT = frozenset({
    "فعل", "فعال", "فعالة", "فعيل", "فعيلة", "فعول", "فعولة",
    "فاعل", "فاعلة", "فاعلات", "فاعلون", "فاعلين", "فاعي", "فاع", "فواعل",
    "فعلة", "فعلات", "فعلين", "فعلى", "فعلاء", "فعائل", "فعاليل", "فعاويل",
    "فعلان", "فعوان", "فعلي", "فيعال", "فياعيل", "فيعل", "فيعول", "فيعلة", "فيعلات",
    "فعلوت", "فلعوت", "فاعوت",
    "مفعل", "مفعلة", "مفاعيل", "مفاعل", "مفعال", "مفعول", "مفعولات",
    "مفعلل", "مفاعل", "مفاعلة", "مفتعل", "مفتعلين", "مفتعلون", "مفتعي", "مفتعى",
    "مستفعل", "مستفعلون", "مستفعلين", "منفعل", "متفعل", "متفاعل", "متفاعلان", "متفاعي",
    "أفعال", "أفعلة", "أفعل", "أفعلون", "أفعلين", "أفعلاء", "أفاعيل", "أفاعل", "أفعول", "أفعولة",
    "تفعيل", "تفعلة", "تفعلات", "تفعال", "تفاعل", "تفعي",
    "إفعال", "إفعالة", "افتعال", "انفعال", "استفعال", "استفعالة",
    "فعة", "افع", "فعين", "فعون", "فعي", "فعلول",
})

# Verb wazn vowelized signatures for Form I vs II vs III vs IV etc.
_PARTICIPLE_WAZN_PREFIXES = ("مُ", "مَ", "مِ")


def _khatt(s: str) -> str:
    """Minimal bāb al-khaṭṭ normalization for generated lemmas."""
    w = s.replace("أا", "آ").replace("ءا", "آ").replace("أأ", "آ").replace("اا", "آ")
    if w.endswith("أ") and len(w) > 1 and w[-2] in "اوي":
        w = w[:-1] + "ء"
    return w


def _classify_wazn_and_form(
    wazn: Optional[str],
    prefix: str,
    suffix: str,
    clean: str,
    raw: str,
) -> Tuple[str, Optional[str]]:
    """
    Determines `(morph_pos, canonical_verb_form_pattern)` from Khalīlian `(wazn, prefix, suffix)`.
    `morph_pos` is one of `"V"`, `"N"`, `"P"`, `"UNK"`.
    """
    if not wazn:
        return "UNK", None
    if wazn == "حَرْف":
        return "P", None

    # Definite article, prepositional proclitic, or tanwīn unambiguously marks a nominal!
    has_tanwin = ("\u064b" in raw) or ("\u064c" in raw) or ("\u064d" in raw)
    if has_tanwin or prefix in _NOMINAL_PFX:
        return "N", None

    w_bare = strip_diac(wazn)

    # Active/passive participles & locatives start with م
    if w_bare.startswith("م"):
        return "N", None

    # Maṣādir & intensive -ūt nominals (never finite verbs)
    if w_bare in (
        "إفعال", "إفعالة", "افتعال", "انفعال", "استفعال", "استفعالة",
        "تفعيل", "تفعلة", "تفعلات", "تفعال", "مفاعلة",
        "فعلوت", "فلعوت", "فاعوت",
    ):
        return "N", None

    # Distinguish verb `فَعَلَ / فَعِلَ / فَعُلَ / فُعِلَ / فَعَّلَ / فَاعَلَ` (ending with a short vowel or sukūn, or having verbal suffix)
    # from nominal `فَعْل / فِعْل / فُعْل / فَعَل / فَاعِل` (ending bare without final verbal fatha/damma/sukun)!
    last_char = wazn[-1] if wazn else ""
    has_verb_ending = last_char in ("\u064e", "\u064f", "\u0652") or w_bare.endswith(("وا", "ون", "نا", "تم", "تن", "تا", "ت"))

    # Form X verbs
    if w_bare.startswith(("استفع", "يستفع", "تستفع", "نستفع", "أستفع")):
        return "V", "اِسْتَفْعَلَ"

    # Form VIII verbs
    if w_bare.startswith(("افتعل", "يفتعل", "تفتعل", "نفتعل", "أفتعل", "افتع", "يفتع", "تفتع")):
        if w_bare != "افتعال":
            return "V", "اِفْتَعَلَ"

    # Form VII verbs
    if w_bare.startswith(("انفعل", "ينفعل", "تنفعل", "ننفعل", "أنفعل")):
        if w_bare != "انفعال":
            return "V", "اِنْفَعَلَ"

    # Form VI verbs (`تَفَاعَلَ / يَتَفَاعَلُ`, NOT maṣdar `تَفَاعُل`)
    if w_bare.startswith(("يتفاعل", "تتفاعل", "نتفاعل", "أتفاعل")) or (
        w_bare.startswith("تفاعل") and (has_verb_ending or suffix in _VERBAL_SFX)
    ):
        return "V", "تَفَاعَلَ"

    # Quadriliteral Form II (`يَتَفَعْلَلُ / تَفَعْلَلَ`)
    if w_bare.startswith(("يتفعلل", "تتفعلل", "تفعلل")):
        return "V", "تَفَعْلَلَ"

    # Form V verbs (`تَفَعَّلَ / يَتَفَعَّلُ`, NOT maṣdar `تَفَعُّل`)
    if w_bare.startswith(("يتفع", "تتفع", "نتفع", "أتفع")) or (
        w_bare.startswith("تفعل") and ("\u0651\u064e" in wazn or has_verb_ending or suffix in _VERBAL_SFX)
    ):
        return "V", "تَفَعَّلَ"

    # Form IV verbs (`أَفْعَلَ / أُفْعِلَ / يُفْعِلُ / تُفْعِلُ / نُفْعِلُ / أَفْعِلْ`)
    if (
        w_bare.startswith("أفع") and (has_verb_ending or suffix in _VERBAL_SFX)
    ) or (
        wazn.startswith(("يُفْع", "تُفْع", "نُفْع", "أُفْع"))
    ):
        return "V", "أَفْعَلَ"

    # Form III verbs (`فَاعَلَ / يُفَاعِلُ`, NOT active participle `فَاعِل`)
    if w_bare.startswith(("يفاعل", "تفاعل", "نفاعل", "أفاعل")) and w_bare[0] != "ت":
        return "V", "فَاعَلَ"
    if wazn.startswith("فَاعَل") and (has_verb_ending or suffix in _VERBAL_SFX):
        return "V", "فَاعَلَ"

    # Form II verbs (`فَعَّلَ / يُفَعِّلُ / تُفَعِّلُ`)
    if ("\u0651" in wazn) and (
        wazn.startswith(("فَعَّل", "يُفَعِّ", "تُفَعِّ", "نُفَعِّ", "أُفَعِّ", "فُعِّل"))
    ):
        return "V", "فَعَّلَ"

    # Form I imperfect/imperative verbs
    if w_bare.startswith(("يفع", "تفع", "نفع", "أفع", "افع", "فل")) and w_bare not in _NOMINAL_WAZN_EXACT:
        return "V", "فَعَلَ"

    # Form I past verbs (`فَعَلَ / فَعِلَ / فَعُلَ / فُعِلَ / فَعَلُوا / فَعَلْتَ / ...`)
    if w_bare.startswith("فعل") and (has_verb_ending or suffix in _VERBAL_SFX):
        if not (w_bare == "فعل" and wazn in ("فَعْل", "فِعْل", "فُعْل", "فَعَل", "فَعِل", "فُعَل")):
            return "V", "فَعَلَ"
    if w_bare == "فعلل" and has_verb_ending:
        return "V", "فَعْلَلَ"

    if w_bare in _NOMINAL_WAZN_EXACT:
        return "N", None

    # Fallback: verbal suffix -> verb Form I, else nominal
    if suffix in _VERBAL_SFX:
        return "V", "فَعَلَ"
    return "N", None


def _generate_verb_lemma(root: str, form_pattern: str, te: TasrifEngine, clean_stem: str = "") -> str:
    """Generates canonical unvocalized 3ms past verb lemma from `(root, form_pattern)`."""
    r = strip_diac(root).replace("-", "")
    if not r:
        return clean_stem
    # Well-known irregular Form I/IV/VIII classical verb stems where surface assimilation applies
    if form_pattern == "فَعَلَ":
        if r == "ليس":
            return "ليس"
        if r == "رأي":
            return "رأى"
        if r == "شيأ":
            return "شاء"
        if r == "جيأ":
            return "جاء"
        if r == "سوأ":
            return "ساء"
        if r == "أتي":
            return "أتى"
        if r == "حيي":
            return "حيي"
        if r == "أبي":
            return "أبى"
        if r == "عسي":
            return "عسى"
        if r == "بأس" and clean_stem.startswith("بئس"):
            return "بئس"
    if form_pattern == "أَفْعَلَ":
        if r == "أمن":
            return "آمن"
        if r == "أتي":
            return "آتى"
        if len(r) == 3 and r[1] in ("و", "ي"):
            # Hollow Form IV past: أقام, أراد, أجاب, أبان, أفاد, أحاط, أطاع, أشار, أزال, أطال, أمات, أهان
            return _khatt("أ" + r[0] + "ا" + r[2])
        if len(r) == 3 and r[2] in ("و", "ي"):
            return _khatt("أ" + r[0] + r[1] + "ى")
        if len(r) == 3 and r[1] == r[2]:
            return _khatt("أ" + r[0] + r[1])
        if len(r) == 3:
            return _khatt("أ" + r)
    if form_pattern == "فَعَّلَ" and len(r) == 3:
        if r[2] in ("و", "ي"):
            return _khatt(r[0] + r[1] + "ى")
        return _khatt(r)
    if form_pattern == "فَاعَلَ" and len(r) == 3:
        if r[2] in ("و", "ي"):
            return _khatt(r[0] + "ا" + r[1] + "ى")
        if r[1] == r[2]:
            return _khatt(r[0] + "ا" + r[1])
        return _khatt(r[0] + "ا" + r[1] + r[2])
    if form_pattern == "تَفَعَّلَ" and len(r) == 3:
        if r[2] in ("و", "ي"):
            return _khatt("ت" + r[0] + r[1] + "ى")
        return _khatt("ت" + r)
    if form_pattern == "تَفَاعَلَ" and len(r) == 3:
        if r[2] in ("و", "ي"):
            return _khatt("ت" + r[0] + "ا" + r[1] + "ى")
        if r[1] == "أ":
            return _khatt("ت" + r[0] + "اء" + r[2])
        if r[1] == r[2]:
            return _khatt("ت" + r[0] + "ا" + r[1])
        return _khatt("ت" + r[0] + "ا" + r[1] + r[2])
    if form_pattern == "اِنْفَعَلَ" and len(r) == 3:
        if r[1] in ("و", "ي"):
            return _khatt("ان" + r[0] + "ا" + r[2])
        if r[2] in ("و", "ي"):
            return _khatt("ان" + r[0] + r[1] + "ى")
        if r[1] == r[2]:
            return _khatt("ان" + r[0] + r[1])
        return _khatt("ان" + r)
    if form_pattern == "اِفْتَعَلَ" and len(r) == 3:
        # Sībawayh Form VIII assimilation (و/ي/أ -> ات, ص/ض -> اصط/اضط, ز/د -> ازد/اد)
        c1, c2, c3 = r[0], r[1], r[2]
        if c1 in ("و", "ي") or r == "أخذ":
            lead = "ات"
        elif c1 in ("ص", "ض"):
            lead = "ا" + c1 + "ط"
        elif c1 == "ط":
            lead = "اط"
        elif c1 == "ز":
            lead = "ازد"
        elif c1 in ("د", "ذ"):
            lead = "اد"
        else:
            lead = "ا" + c1 + "ت"
        if c2 in ("و", "ي") and c3 not in ("و", "ي"):
            return _khatt(lead + "ا" + c3)
        if c3 in ("و", "ي"):
            return _khatt(lead + c2 + "ى")
        if c2 == c3:
            return _khatt(lead + c2)
        return _khatt(lead + c2 + c3)
    if form_pattern == "اِسْتَفْعَلَ" and len(r) == 3:
        if r[1] in ("و", "ي"):
            return _khatt("است" + r[0] + "ا" + r[2])
        if r[2] in ("و", "ي"):
            return _khatt("است" + r[0] + r[1] + "ى")
        if r[1] == r[2]:
            return _khatt("است" + r[0] + r[1])
        return _khatt("است" + r)
    if form_pattern == "تَفَعْلَلَ" and len(r) == 4:
        return "ت" + r
    if form_pattern == "فَعْلَلَ" and len(r) == 4:
        return r

    # Default: generate via TasrifEngine (Form I and any remaining triliteral patterns)
    if len(r) == 3:
        gen = te.generate_bare(r, form_pattern)
        if gen:
            return _khatt(gen)
    return clean_stem or r


def _extract_nominal_lemma(clean: str, prefix: str, suffix: str, root: str, wazn: Optional[str]) -> str:
    """Derives the canonical bare singular/citation nominal lemma from `(clean, prefix, suffix, root, wazn)`."""
    if not clean:
        return ""
    stem = clean
    w_bare = strip_diac(wazn or "")
    if prefix and stem.startswith(prefix) and len(stem) > len(prefix):
        stem = stem[len(prefix):]
    elif stem.startswith(("وال", "فال", "بال", "كال", "ولل", "فلل")) and len(stem) >= 5:
        stem = stem[3:]
    elif stem.startswith(("ال", "لل")) and len(stem) >= 4:
        # Guard Form VIII maṣdar/verb with radical ل (التفات, التزام, التماس -> لفت, لزم, لمس)
        if not (stem.startswith("الت") and w_bare in ("افتعال", "افتعل") and len(stem) <= 6):
            stem = stem[2:]

    if suffix and stem.endswith(suffix) and len(stem) > len(suffix):
        stem = stem[:-len(suffix)]

    # Restore hamza seat before enclitic (أجزائ -> أجزاء, ابتدائ -> ابتداء, أبنائ -> أبناء)
    if stem.endswith(("ئ", "ؤ")) and len(stem) >= 3 and stem[-2] == "ا":
        stem = stem[:-1] + "ء"

    # Restore tāʾ marbūṭah allomorph before possessive pronoun (حياتهم -> حيوة/حياة, مشيئته -> مشيئة, نعمته -> نعمة)
    if suffix and stem.endswith("ت") and w_bare.endswith("ة"):
        stem = stem[:-1] + "ة"

    # Normalize Uthmānī wāw-for-alif citation spellings to standard Imlāʾī lemma
    if stem == "صلوة":
        return "صلاة"
    if stem == "حيوة":
        return "حياة"
    if stem == "زكوة":
        return "زكاة"
    if stem == "مشكوة":
        return "مشكاة"
    if stem == "غدوة":
        return "غداة"
    if stem == "نجوة":
        return "نجاة"

    # Strip sound plural endings from participles/adjectives (`مؤمنون -> مؤمن`, `كافرين -> كافر`, `قائمين -> قائم`, `مؤمنات -> مؤمنة`)
    if w_bare.endswith(("ون", "ين")) and len(stem) >= 5 and stem.endswith(("ون", "ين")):
        stem = stem[:-2]
    elif w_bare.endswith("ات") and len(stem) >= 5 and stem.endswith("ات"):
        if stem == "صلوات":
            return "صلاة"
        if stem == "آيات" or stem == "ءايات":
            return "آية"
        stem = stem[:-2] + "ة"

    # Strip trailing accusative tanwīn alif if still present
    if stem.endswith("ا") and suffix == "ا" and len(stem) >= 4:
        stem = stem[:-1]

    # Special canonical Divine Name
    if root == "أله" and w_bare == "فعال" and clean in ("الله", "لله", "والله", "بالله", "تالله", "فلله", "اللهم"):
        return "الله"

    return stem or clean


def lemmatize_analysis(
    analyzer: Any,
    word: str,
    res: Optional[Dict[str, Any]] = None,
    te: Optional[TasrifEngine] = None,
    return_pos: bool = False,
) -> Union[str, Tuple[str, str]]:
    """
    Derives the canonical Arabic dictionary lemma (and optional POS tag) from a
    `RootformerAnalyzerV5.analyze(word)` result using Khalīlian `(root, wazn)` + `TasrifEngine`.
    """
    if res is None:
        res = analyzer.analyze(word)
    clean = res.get("clean") or strip_diac(word or "").replace("ٱ", "ا").strip()
    root = res.get("root")
    wazn = res.get("wazn")
    pfx = res.get("prefix") or ""
    sfx = res.get("suffix") or ""

    if wazn == "حَرْف" or (res.get("tier") or "").startswith("L0"):
        return (clean, "P") if return_pos else clean
    if res.get("abstain") or not root:
        return (clean, "UNK") if return_pos else clean

    pos, form_pat = _classify_wazn_and_form(wazn, pfx, sfx, clean, word)
    if pos == "UNK" and root and not res.get("abstain"):
        pos = "N"
    if pos == "V" and form_pat:
        engine = te or getattr(analyzer, "_lemma_tasrif", None)
        if engine is None:
            engine = TasrifEngine()
            setattr(analyzer, "_lemma_tasrif", engine)
        stem = clean
        if pfx and stem.startswith(pfx):
            stem = stem[len(pfx):]
        if sfx and stem.endswith(sfx):
            stem = stem[:-len(sfx)]
        lemma = _generate_verb_lemma(root, form_pat, engine, stem)
        return (lemma, "V") if return_pos else lemma

    lemma = _extract_nominal_lemma(clean, pfx, sfx, root, wazn)
    return (lemma, pos) if return_pos else lemma


def analyze_sentence_contextual(
    analyzer: Any,
    text: str,
    sarfi_disambiguator: Optional[Any] = None,
) -> Dict[str, Any]:
    """
    Multi-layer contextual Arabic sentence analysis combining:
      1. `RootformerAnalyzerV5` morphological analysis + Khalīlian lemmatization
      2. `SarfiHomographDisambiguator` active/passive `مـ` participle voice resolution
      3. Classical *Qarāʾin al-Naḥw* syntactic governance (verbal vs. nominal context cues,
         *iḍāfah*, prepositional *taʿalluq*, and homograph re-resolution)
    """
    raw_text = text or ""
    tokens_raw = _ARABIC_WORD_RE.findall(raw_text)

    if sarfi_disambiguator is None:
        sarfi_disambiguator = getattr(analyzer, "_sarfi_disambiguator", None)
        if sarfi_disambiguator is None:
            from rootformer_analyzer.sarfi_homograph_disambiguator import SarfiHomographDisambiguator
            sarfi_disambiguator = SarfiHomographDisambiguator()
            setattr(analyzer, "_sarfi_disambiguator", sarfi_disambiguator)

    sarfi_out = sarfi_disambiguator.disambiguate(raw_text) if tokens_raw else {"resolutions": []}
    sarfi_by_norm: Dict[str, Dict[str, Any]] = {}
    for item in sarfi_out.get("resolutions", []):
        surf_n = strip_diac(item.get("surface_ar", "")).translate(_NORM_TRANS)
        if surf_n and surf_n not in sarfi_by_norm:
            sarfi_by_norm[surf_n] = item

    engine = getattr(analyzer, "_lemma_tasrif", None)
    if engine is None:
        engine = TasrifEngine()
        setattr(analyzer, "_lemma_tasrif", engine)

    # Pass 1: Isolated morphological analysis + lemmatization
    analyses: List[Dict[str, Any]] = []
    cleans: List[str] = []
    for tok in tokens_raw:
        res = analyzer.analyze(tok)
        lemma, mpos = lemmatize_analysis(analyzer, tok, res=res, te=engine, return_pos=True)
        clean = res.get("clean") or strip_diac(tok).replace("ٱ", "ا").strip()
        cleans.append(clean)
        analyses.append({
            "word": tok,
            "clean": clean,
            "root": res.get("root"),
            "wazn": res.get("wazn"),
            "lemma": lemma,
            "pos": mpos,
            "morph_pos": mpos,
            "context_rule": None,
            "prefix": res.get("prefix") or "",
            "suffix": res.get("suffix") or "",
            "abstain": bool(res.get("abstain")),
            "tier": res.get("tier"),
            "sarfi": None,
        })

    # Pass 2: Contextual syntactic & Sarfi disambiguation
    n = len(analyses)
    for i, entry in enumerate(analyses):
        prev_c = cleans[i - 1] if i > 0 else ""
        next_c = cleans[i + 1] if i + 1 < n else ""
        cur_c = cleans[i]
        cur_norm = cur_c.translate(_NORM_TRANS)

        # (a) Attach Sarfi active/passive resolution when matched
        if cur_norm in sarfi_by_norm:
            s_hit = sarfi_by_norm[cur_norm]
            entry["sarfi"] = s_hit
            if s_hit.get("resolved_as") in ("active", "passive", "noun_premise"):
                entry["pos"] = "N"
                entry["context_rule"] = f"sarfi_{s_hit['resolved_as']}"

        # (b) Verbal syntactic governor immediately preceding (`قد / لم / لن / سوف / كي ...`)
        if prev_c in VERBAL_GOVERNORS:
            if cur_c in CONTEXTUAL_HOMOGRAPHS and "V" in CONTEXTUAL_HOMOGRAPHS[cur_c]:
                r_c, w_c, l_c = CONTEXTUAL_HOMOGRAPHS[cur_c]["V"]
                entry["root"] = r_c
                entry["wazn"] = w_c
                entry["lemma"] = l_c
                entry["abstain"] = False
                entry["pos"] = "V"
                entry["context_rule"] = f"verbal_governor_homograph:{prev_c}"
            elif entry["pos"] != "P" and not entry["prefix"] in _NOMINAL_PFX:
                entry["pos"] = "V"
                if entry["root"] and entry["morph_pos"] != "V":
                    # Re-derive verbal lemma when context certifies verb (e.g. `قد علم` -> `علم` V)
                    entry["lemma"] = _generate_verb_lemma(entry["root"], "فَعَلَ", engine, cur_c)
                entry["context_rule"] = entry["context_rule"] or f"verbal_governor:{prev_c}"

        # (c) Nominal syntactic governor immediately preceding (`في / من / على / إلى / عن / كل / يا ...`)
        # Guard: if the preceding token (e.g. `من` in `قد من الله`) was itself resolved as a verb `V`,
        # it is no longer acting as a nominal preposition!
        elif prev_c in NOMINAL_GOVERNORS and (i == 0 or analyses[i - 1]["pos"] != "V"):
            if cur_c in CONTEXTUAL_HOMOGRAPHS and "N" in CONTEXTUAL_HOMOGRAPHS[cur_c]:
                r_c, w_c, l_c = CONTEXTUAL_HOMOGRAPHS[cur_c]["N"]
                entry["root"] = r_c
                entry["wazn"] = w_c
                entry["lemma"] = l_c
                entry["abstain"] = False
                entry["pos"] = "N"
                entry["context_rule"] = f"nominal_governor_homograph:{prev_c}"
            elif entry["pos"] != "P" and entry["sarfi"] is None:
                entry["pos"] = "N"
                entry["context_rule"] = entry["context_rule"] or f"nominal_governor:{prev_c}"

        # (d) Generic Sībawayhian `مـ` participle voice cue for non-lexicon participles
        if entry["sarfi"] is None and entry["pos"] == "N" and (entry["wazn"] or "").startswith("مُ"):
            if next_c in PASSIVE_TAALLUQ_PREPS:
                entry["sarfi"] = {
                    "skeleton": cur_c,
                    "surface_ar": entry["word"],
                    "resolved_as": "passive",
                    "confidence": "medium",
                    "cues": [f"prepositional_taalluq:{next_c}"],
                }
                entry["context_rule"] = f"taalluq_passive:{next_c}"
            elif not cur_c.startswith("ال") and next_c.startswith("ال") and len(next_c) >= 4:
                entry["sarfi"] = {
                    "skeleton": cur_c,
                    "surface_ar": entry["word"],
                    "resolved_as": "active",
                    "confidence": "low",
                    "cues": [f"idafah_construct:{next_c}"],
                }
                entry["context_rule"] = f"idafah_active:{next_c}"

    return {
        "text": raw_text,
        "tokens": analyses,
        "lemmas": [t["lemma"] for t in analyses],
        "roots": [t["root"] for t in analyses],
        "sarfi_homographs": sarfi_out.get("resolutions", []),
    }
