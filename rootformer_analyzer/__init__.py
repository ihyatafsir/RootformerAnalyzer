#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RootformerAnalyzer v5.6.0 — Sovereign Basran-Andalusian Arabic Morphological, Lemmatizer & Contextual Sarfi Engine
==================================================================================================================
Quickstart:
    from rootformer_analyzer import RootformerAnalyzerV5, SarfiHomographDisambiguator

    analyzer = RootformerAnalyzerV5()
    print(analyzer.analyze("يستقيمون"))           # -> {'root': 'قوم', 'wazn': ..., 'abstain': False}
    print(analyzer.lemmatize("يستقيمون"))         # -> 'استقام'
    print(analyzer.analyze_sentence("قد من الله على محدث العالم"))

    sarfi = SarfiHomographDisambiguator()
    print(sarfi.disambiguate("ندعي أن محدث العالم خالق فاعل بالاختيار")["resolutions"])
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

__version__ = "5.6.0"

_PKG_DIR = Path(__file__).resolve().parent
os.environ.setdefault("ROOTFORMER_VALIDATED_SEG", "2")

for _sub in (
    str(_PKG_DIR),
    str(_PKG_DIR / "core"),
    str(_PKG_DIR / "src"),
    str(_PKG_DIR / "src" / "models"),
    str(_PKG_DIR / "build"),
    str(_PKG_DIR / "build" / "analyzer_tax"),
):
    if _sub not in sys.path:
        sys.path.insert(0, _sub)

from rootformer_analyzer.core.analyzer_v5 import RootformerAnalyzerV5, V5_CLOSED_PARTICLE_LATTICE  # noqa: E402
from rootformer_analyzer.core.analyzer_v4 import RootformerAnalyzerV4  # noqa: E402
from rootformer_analyzer.sarfi_homograph_disambiguator import SarfiHomographDisambiguator  # noqa: E402
from rootformer_analyzer.contextual import analyze_sentence_contextual, lemmatize_analysis  # noqa: E402
from rootformer_analyzer.layer0_proxy import FastHududLexicon, Layer0ArabicGrounder  # noqa: E402

__all__ = [
    "__version__",
    "RootformerAnalyzerV5",
    "RootformerAnalyzerV4",
    "SarfiHomographDisambiguator",
    "V5_CLOSED_PARTICLE_LATTICE",
    "FastHududLexicon",
    "Layer0ArabicGrounder",
    "lemmatize_analysis",
    "analyze_sentence_contextual",
]
