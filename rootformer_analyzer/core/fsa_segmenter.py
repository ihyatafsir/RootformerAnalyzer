#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
core/fsa_segmenter.py
=====================
Layer A: Finite-State Automaton (FSA) for Clitic & Affix Segmentation.
Implements the concatenative and regular layer of Classical Arabic morphology
(DSH Turn 233 Q2 Verdict).

Handles:
- Proclitics: Conjunctions (و، ف), Prepositions (ب، ل، ك), Future marker (س), Definite Article (ال، لل).
- Enclitics: Pronominal suffixes (ه، ها، هم، هن، هما، ك، كم، كن، كما، ي، نا، ني), Plural/Dual suffixes (ون، ين، ان، ات، وا), Feminine marker (ة).
"""

from typing import List, Tuple, Optional, Set

PROCLITIC_PATTERNS = [
    # 3-element clitic sequences
    ('وبال', 'و+ب+ال'),
    ('فبال', 'ف+ب+ال'),
    ('وكال', 'و+ك+ال'),
    ('فكال', 'ف+ك+ال'),
    ('ولل', 'و+ل+ل'),
    ('فلل', 'ف+ل+ل'),
    ('فس', 'ف+س'),
    ('وس', 'و+س'),
    # 2-element clitic sequences
    ('بال', 'ب+ال'),
    ('كال', 'ك+ال'),
    ('وال', 'و+ال'),
    ('فال', 'ف+ال'),
    ('لل', 'ل+ل'),
    # 1-element proclitics
    ('ال', 'ال'),
    ('و', 'و'),
    ('ف', 'ف'),
    ('ب', 'ب'),
    ('ل', 'ل'),
    ('ك', 'ك'),
    ('س', 'س'),
]

ENCLITIC_PATTERNS = [
    # Multi-letter suffixes (longest match first)
    ('هم', 'هم'),
    ('هن', 'هن'),
    ('هما', 'هما'),
    ('كم', 'كم'),
    ('كن', 'كن'),
    ('كما', 'كما'),
    ('نا', 'نا'),
    ('ني', 'ني'),
    ('وا', 'وا'),
    ('ون', 'ون'),
    ('ين', 'ين'),
    ('ان', 'ان'),
    ('ات', 'ات'),
    ('ها', 'ها'),
    ('تم', 'تم'),
    ('تن', 'تن'),
    # Single-letter suffixes
    ('ه', 'ه'),
    ('ك', 'ك'),
    ('ي', 'ي'),
    ('ت', 'ت'),
    ('ة', 'ة'),
]

class FSASegmenter:
    """
    Finite-State Automaton for Arabic Clitic Segmentation.
    """
    def __init__(self, attested_checker=None):
        self.attested_checker = attested_checker

    def segment_candidates(self, surface: str) -> List[Tuple[str, str, str]]:
        """
        Generates candidate (prefix, stem, suffix) decompositions.
        Guarantees that bare stem candidate is included.
        """
        s = surface.strip()
        if not s:
            return []

        candidates = []
        # Candidate 0: No affixes stripped
        candidates.append(('', s, ''))

        # Peel proclitics
        proclitic_splits = [('', s)]
        for pref, pref_tag in PROCLITIC_PATTERNS:
            if s.startswith(pref) and len(s) > len(pref) + 1:
                stem_rem = s[len(pref):]
                proclitic_splits.append((pref, stem_rem))

        # For each proclitic split, peel enclitics
        for pref, stem_c in proclitic_splits:
            if len(stem_c) >= 3:
                candidates.append((pref, stem_c, ''))
            for suff, suff_tag in ENCLITIC_PATTERNS:
                if stem_c.endswith(suff) and len(stem_c) > len(suff) + 1:
                    inner_stem = stem_c[:-len(suff)]
                    if len(inner_stem) >= 2:
                        candidates.append((pref, inner_stem, suff))

        # Deduplicate while preserving order
        seen = set()
        unique_cands = []
        for c in candidates:
            if c not in seen:
                seen.add(c)
                unique_cands.append(c)

        return unique_cands
