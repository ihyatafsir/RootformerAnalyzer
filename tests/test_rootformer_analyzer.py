#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Standalone unit, regression, API & speed tests for rootformer-analyzer v5.6.0."""

import json
import subprocess
import sys
import time

from rootformer_analyzer import (
    RootformerAnalyzerV5,
    SarfiHomographDisambiguator,
    __version__,
)


def _norm(r: str) -> str:
    for ch in "أإآءؤئ":
        r = r.replace(ch, "ا")
    return r.replace("ى", "ي")


def test_version():
    assert __version__ == "5.6.1"


def test_hollow_weak_hamzated_and_geminate_roots():
    an = RootformerAnalyzerV5()
    cases = {
        "قلت": "قول",
        "بعت": "بيع",
        "استقام": "قوم",
        "يستقيمون": "قوم",
        "الشيطان": "شطن",
        "الحيوة": "حيي",
        "الصلوة": "صلو",
        "أجزائه": "جزأ",
        "قرأ": "قرأ",
        "سأل": "سأل",
        "مررت": "مرر",
        "مرت": "مرر",
        "الأولى": "أول",
    }
    for word, expected_root in cases.items():
        res = an.analyze(word)
        assert not res.get("abstain"), f"Unexpected abstention on {word}: {res}"
        pred = res.get("root", "")
        assert _norm(pred) == _norm(expected_root), f"Mismatch on {word}: got {pred}, expected {expected_root}"


def test_v56_basran_andalusian_upgrades():
    an = RootformerAnalyzerV5()
    cases = {
        # Bug fixes (Lām Shamsiyyah, anchored مَنَّ, Aṣālat al-Ḥurūf, Form VIII lām-fāʾ, broken plurals)
        "ٱلدِّينِ": "دين",
        "ءَامَنَّا": "أمن",
        "كمال": "كمل",
        "كماله": "كمل",
        "مالك": "ملك",
        "التفات": "لفت",
        "وَٱلْمَسَٰكِينِ": "سكن",
        "فهمت": "فهم",
        "وردت": "ورد",
        "فرقة": "فرق",
        "بَرِىٓءٌ": "برأ",
        "بَيْنِى": "بين",
        # General Basran-Andalusian morphophonological rules
        "ملكوت": "ملك",
        "الطاغوت": "طغي",
        "الموت": "موت",
        "ميثاق": "وثق",
        "موقع": "وقع",
        "موقوتا": "وقت",
        "يعالج": "علج",
        "يغادر": "غدر",
        "يتسلسل": "سلسل",
        "أَنزَلْنَٰهُ": "نزل",
        "أَرْسَلْنَٰكَ": "رسل",
        "أَشْرَكُوا۟": "شرك",
        "ٱسْتَكْبَرُوا۟": "كبر",
        "ٱخْتَلَفُوا۟": "خلف",
        "يَهْتَدُونَ": "هدي",
        "فَلْيَتَوَكَّلِ": "وكل",
        "وَلْيَعْلَمَ": "علم",
        "يُبَيِّنُ": "بين",
        "ظَنُّوا۟": "ظنن",
        "ضَلُّوا۟": "ضلل",
        "كَسَبُوا۟": "كسب",
        "ٱسْجُدُوا۟": "سجد",
        "تَجِدُوا۟": "وجد",
        "يَرْجُونَ": "رجو",
        "تَبْدُوا۟": "بدو",
        "نُؤْمِنُ": "أمن",
        "نَفْسًا": "نفس",
        "أَزْوَٰجًا": "زوج",
        "ثواب": "ثوب",
        "قوام": "قوم",
        "رءوف": "رأف",
        "رءوسهم": "رأس",
        "تَٱللَّهِ": "أله",
        "أَلَيْسَ": "ليس",
        "وَقُل": "قول",
        "يَكُ": "كون",
        "ندعي": "دعو",
    }
    for word, expected_root in cases.items():
        res = an.analyze(word)
        assert not res.get("abstain"), f"Unexpected abstention on {word}: {res}"
        pred = res.get("root", "")
        assert _norm(pred) == _norm(expected_root), f"Mismatch on {word}: got {pred}, expected {expected_root}"


def test_lemmatize_and_lemmatize_text():
    an = RootformerAnalyzerV5()
    expected = {
        "قلت": ("قال", "V"),
        "بعت": ("باع", "V"),
        "يستقيمون": ("استقام", "V"),
        "استكبروا": ("استكبر", "V"),
        "أَنزَلْنَٰهُ": ("أنزل", "V"),
        "يعالج": ("عالج", "V"),
        "اختلفوا": ("اختلف", "V"),
        "يهتدون": ("اهتدى", "V"),
        "فليتوكل": ("توكل", "V"),
        "نؤمن": ("آمن", "V"),
        "ندعي": ("ادعى", "V"),
        "الصلوة": ("صلاة", "N"),
        "الحيوة": ("حياة", "N"),
        "أجزائه": ("أجزاء", "N"),
        "ملكوت": ("ملكوت", "N"),
        "التفات": ("التفات", "N"),
        "المؤمنون": ("مؤمن", "N"),
        "وللكافرين": ("كافر", "N"),
        "في": ("في", "P"),
    }
    for word, (exp_lem, exp_pos) in expected.items():
        lem, pos = an.lemmatize(word, return_pos=True)
        assert lem == exp_lem, f"Lemma mismatch on {word}: got {lem!r}, expected {exp_lem!r}"
        assert pos == exp_pos, f"POS mismatch on {word}: got {pos!r}, expected {exp_pos!r}"
        assert an.lemmatize(word) == exp_lem

    lemmas = an.lemmatize_text("يستقيمون في الصلاة")
    assert lemmas == ["استقام", "في", "صلاة"]


def test_analyze_sentence_contextual_and_sarfi():
    an = RootformerAnalyzerV5()

    # Verbal governor `قد` disambiguates `من` -> verb مَنَّ (root منن, V), and does not treat `من` as prep for `الله`
    s1 = an.analyze_sentence("قد من الله على المؤمنين")
    toks1 = {t["clean"]: t for t in s1["tokens"]}
    assert toks1["من"]["root"] == "منن"
    assert toks1["من"]["pos"] == "V"
    assert toks1["الله"]["root"] == "أله"
    assert toks1["الله"]["pos"] == "N"
    assert toks1["المؤمنين"]["lemma"] == "مؤمن"

    # Nominal vs. verbal context disambiguation on identical bare skeleton `علم`
    s2 = an.analyze_sentence("في علم الأصول قد علم المجتهد الحكم")
    assert s2["tokens"][1]["clean"] == "علم" and s2["tokens"][1]["pos"] == "N"
    assert s2["tokens"][4]["clean"] == "علم" and s2["tokens"][4]["pos"] == "V"

    # Sarfi active/passive voice integrated directly into token analyses
    s3 = an.analyze_sentence("ندعي أن محدث العالم خالق فاعل بالاختيار")
    muhdith = next(t for t in s3["tokens"] if t["clean"] == "محدث")
    assert muhdith["sarfi"]["resolved_as"] == "active"

    s4 = an.analyze_sentence("المؤثر فيه هو الأثر المفعول الحادث")
    muaththar = next(t for t in s4["tokens"] if t["clean"] == "المؤثر")
    assert muaththar["sarfi"]["resolved_as"] == "passive"

    # Generic Sībawayhian prepositional taʿalluq passive voice on non-lexicon مـ participle
    s5 = an.analyze_sentence("هذا المصطلح مستعمل فيه عند المتكلمين")
    mustamal = next(t for t in s5["tokens"] if t["clean"] == "مستعمل")
    assert mustamal["sarfi"]["resolved_as"] == "passive"


def test_sarfi_active_vs_passive_minimal_pairs():
    sarfi = SarfiHomographDisambiguator()

    r_act = sarfi.disambiguate("ندعي أن محدث العالم خالق فاعل بالاختيار")
    assert any(x["skeleton"] == "محدث" and x["resolved_as"] == "active" for x in r_act["resolutions"])

    r_pas = sarfi.disambiguate("كل جسم محدث بعد العدم فهو حادث مخلوق")
    assert any(x["skeleton"] == "محدث" and x["resolved_as"] == "passive" for x in r_pas["resolutions"])

    r_act2 = sarfi.disambiguate("لأن مؤثر العالم تام بالذات في غيره")
    assert any(x["skeleton"] == "مؤثر" and x["resolved_as"] == "active" for x in r_act2["resolutions"])

    r_pas2 = sarfi.disambiguate("المؤثر فيه هو الأثر المفعول الحادث")
    assert any(x["skeleton"] == "مؤثر" and x["resolved_as"] == "passive" for x in r_pas2["resolutions"])


def test_cli_sentence_and_lemmatize():
    res_l = subprocess.run(
        [sys.executable, "-m", "rootformer_analyzer.cli", "--lemmatize", "يستقيمون في الصلاة"],
        capture_output=True, text=True, check=True,
    )
    data_l = json.loads(res_l.stdout)
    assert data_l["version"] == __version__
    assert [x["lemma"] for x in data_l["lemmas"]] == ["استقام", "في", "صلاة"]

    res_s = subprocess.run(
        [sys.executable, "-m", "rootformer_analyzer.cli", "--sentence", "قد من الله على المؤمنين"],
        capture_output=True, text=True, check=True,
    )
    data_s = json.loads(res_s.stdout)
    assert data_s["tokens"][1]["root"] == "منن"
    assert data_s["tokens"][1]["pos"] == "V"


def test_strict_uncached_speed_floor():
    an = RootformerAnalyzerV5()
    sample = [
        "يستقيمون", "استكبروا", "أنزلناه", "أرسلناك", "يعالج", "ملكوت", "التفات",
        "المساكين", "ميثاق", "موقع", "القائمين", "المؤمنون", "الشيطان", "أجزائه",
        "اختلفوا", "يهتدون", "فليتوكل", "وليعلم", "كسبوا", "اسجدوا", "تجدوا",
        "يرجون", "ظنوا", "ضلوا", "نؤمن", "كمال", "مالك", "فهمت", "وردت", "فرقة",
    ]
    t0 = time.perf_counter()
    for w in sample:
        an.analyze(w)
    dt = time.perf_counter() - t0
    assert (len(sample) / max(dt, 1e-6)) > 200.0, f"Unexpectedly slow cold throughput: {len(sample)/dt:.1f} w/s"
