#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
core/lexicon_index.py
=====================
Module 1: The 250k Attested Classical Lexicon Index for Rootformeranalyzer v2.0.
Compiles verified (surface_form -> root) tuples from Kitāb al-ʿAyn, Lisān al-ʿArab,
and Asās al-Balāghah into an immutable O(1) hash table.

Turn 232 & 233 Mandates:
1. Particles excluded by construction (closed-class words carry no root).
2. Multi-candidate sets and confidence scoring retained.
3. Immutable O(1) lookup preceding heuristic affix search.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

TASHKEEL_RE = re.compile(r'[\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E8\u06EA-\u06ED]')
_TASHKEEL_TRANS = str.maketrans('', '', ''.join(
    chr(c) for c in (
        list(range(0x064B, 0x0660))
        + [0x0670]
        + list(range(0x06D6, 0x06DD))
        + list(range(0x06DF, 0x06E9))
        + list(range(0x06EA, 0x06EE))
    )
))
_NORM_ROOT_TRANS = str.maketrans({'إ': 'ا', 'أ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ء': 'ا', 'ى': 'ي', 'ة': 'ه'})

# Closed particle set to exclude by construction from root lexicon (DSH Turn 232 Q1)
CLOSED_PARTICLES = frozenset([
    'من', 'عن', 'في', 'على', 'الي', 'إلى', 'حتى', 'كي', 'لكن', 'لكنّ',
    'لا', 'ما', 'لم', 'لن', 'إن', 'إنّ', 'أن', 'أنّ', 'هل', 'بل', 'لو',
    'ثم', 'أو', 'أم', 'إلا', 'غير', 'سوى', 'ليس', 'كأن', 'لعل', 'ليت',
    'إذ', 'إذا', 'حيث', 'لولا', 'لوما', 'أما', 'إما'
])

def strip_tashkeel(text: str) -> str:
    if not text:
        return ""
    return text.translate(_TASHKEEL_TRANS)

def norm_root(r: str) -> str:
    if not r:
        return ""
    return r.translate(_NORM_ROOT_TRANS)

class LexiconIndex:
    """
    Immutable O(1) Attested Classical Lexicon Index.
    """
    def __init__(self, registry_path: Optional[Path] = None):
        if registry_path is None:
            registry_path = Path(__file__).resolve().parent.parent / "data" / "attested_registry.tsv"
        self.registry_path = Path(registry_path)
        self._table: Dict[str, List[Tuple[str, int, str]]] = {}
        self._load()

    def _load(self):
        if not self.registry_path.exists():
            raise FileNotFoundError(f"Attested registry not found at {self.registry_path}")

        loaded = 0
        skipped_particles = 0
        with open(self.registry_path, 'r', encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split('\t')
                if len(parts) < 2:
                    continue
                surface = strip_tashkeel(parts[0])
                root = parts[1].strip()
                count = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 1
                source = parts[3] if len(parts) >= 4 else "classical_lexicon"

                # Turn 232 Mandate: Exclude particles by construction
                if surface in CLOSED_PARTICLES:
                    skipped_particles += 1
                    continue

                if surface not in self._table:
                    self._table[surface] = []
                self._table[surface].append((root, count, source))
                loaded += 1

    def lookup(self, surface: str) -> Optional[Tuple[str, float, List[Tuple[str, float, str]]]]:
        """
        Looks up surface form in O(1).
        Returns:
            Tuple of (top_root, confidence, list_of_all_candidates) or None.
        """
        clean = strip_tashkeel(surface.strip())
        if not clean or clean in CLOSED_PARTICLES:
            return None

        candidates = self._table.get(clean)
        if not candidates:
            return None

        total_weight = sum(c[1] for c in candidates)
        if total_weight <= 0:
            total_weight = len(candidates)

        scored = [(c[0], c[1] / total_weight, c[2]) for c in candidates]
        scored.sort(key=lambda x: x[1], reverse=True)
        top_root = scored[0][0]
        top_conf = scored[0][1]

        return (top_root, top_conf, scored)

    def contains(self, surface: str) -> bool:
        clean = strip_tashkeel(surface.strip())
        return clean in self._table

    def __len__(self) -> int:
        return len(self._table)
