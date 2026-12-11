#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Standalone unit & regression tests for rootformer-analyzer v5.5.0."""

from rootformer_analyzer import (
    RootformerAnalyzerV5,
    SarfiHomographDisambiguator,
    __version__,
)


def test_version():
    assert __version__ == "5.5.0"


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
    def norm(r: str) -> str:
        for ch in "أإآءؤئ":
            r = r.replace(ch, "ا")
        return r.replace("ى", "ي")

    for word, expected_root in cases.items():
        res = an.analyze(word)
        assert not res.get("abstain"), f"Unexpected abstention on {word}: {res}"
        pred = res.get("root", "")
        assert norm(pred) == norm(expected_root), f"Mismatch on {word}: got {pred}, expected {expected_root}"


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
