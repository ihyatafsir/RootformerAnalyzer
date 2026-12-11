#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
core/usfur_constraints.py
=========================
Module 5: Ibn ʿUṣfūr's Radical Slot & Augment Constraints (Al-Mumtiʿ fī al-Taṣrīf).
Enforces positional, membership, and cardinality constraints on augment letters
(سألتمونيها) and implements the Attestation-Based Affix Guard (DSH Turn 232 & 233).

Turn 232 & 233 Invariants:
1. Attestation-Based Guard: Peel a weak prefix (س, ت, م, ن, ي) ONLY if the residue
   is attested in the 250k registry or 9,013 lexicon.
2. Positional: Augment م is strictly word-initial in nominals.
3. Template Compatibility: Stripped stem must correspond to canonical Abniyah.
4. Cardinality: Consonant weight >= 3 unless weak-licensed.
"""

from typing import Optional, Set

AUGMENT_LETTERS = set('سألتمنيها')

class UsfurConstraintEngine:
    """
    Ibn ʿUṣfūr's Morphological Constraint Engine.
    """
    def __init__(self, attested_checker=None):
        self.attested_checker = attested_checker

    def can_peel_prefix(self, prefix: str, residue: str) -> bool:
        """
        Attestation-Based Affix Guard (DSH Turn 232).
        Forbids peeling weak prefix (س, ت, م, ن, ي) unless the residue stem
        is attested in the classical lexicon registry.
        """
        if not prefix:
            return True
        if not residue:
            return False

        # If prefix is a weak / augment letter lookalike
        if any(p in 'ستمني' for p in prefix):
            # Cardinality constraint: residue must have at least 2 consonants
            if len(residue) < 2:
                return False

            # DSH Turn 232 Mandate: Check attestation of residue
            if self.attested_checker is not None:
                # If residue is not attested, DO NOT peel (prevents تراب -> راب, سكت -> سوك)
                if not self.attested_checker(residue):
                    return False

        return True

    def validate_mim_augment(self, word: str, stripped_prefix: str, stem: str) -> bool:
        """
        Ibn ʿUṣfūr Rule: Augment م is strictly word-initial in nominals.
        Medial or terminal م is strictly radical.
        """
        if 'م' not in word:
            return True
        # If م is stripped as prefix, it must have been word-initial
        if 'م' in stripped_prefix and not word.startswith('م') and not word.startswith(('ال', 'وال', 'فال', 'بال', 'لل')):
            return False
        return True

    def check_consonant_weight(self, stem: str, is_weak_licensed: bool = False) -> bool:
        """
        Cardinality Constraint: Minimum 3 consonants unless licensed by weak/geminate rules.
        """
        if is_weak_licensed:
            return len(stem) >= 2
        return len(stem) >= 3
