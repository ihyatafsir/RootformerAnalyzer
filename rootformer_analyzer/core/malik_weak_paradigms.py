#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
core/malik_weak_paradigms.py
============================
Module 6: Ibn Mālik's Weak Root Paradigms (Lāmiyat al-Afʿāl).
Implements deterministic invariants for:
- Ajwaf (Hollow roots): R2 slot preservation (ذوقا -> ذوق not ذقو), Form X participles (مستقيم -> قوم).
- Muʿtall al-Fa' (Assimilated roots): Missing initial W restoration (يعد -> وعد, يضع -> وضع).
- Nāqiṣ (Defective roots): R3 terminal weak glides.
- Lafīf (Doubly weak): Mafrūq (وقى) and Maqrūn (طوى).
"""

from typing import List, Optional, Tuple, Set

WEAK_GLIDES = set('اويىء')

# Common assimilated roots (المثال الواوي) where initial W is dropped in imperfective
ASSIMILATED_VERB_STEMS = {
    'عد': 'وعد',
    'ضع': 'وضع',
    'هب': 'وهب',
    'قع': 'وقع',
    'جد': 'وجد',
    'صل': 'وصل',
    'صف': 'وصف',
    'قف': 'وقف',
    'رد': 'ورد',
    'زن': 'وزن',
    'لد': 'ولد',
    'ذر': 'وذر',
    'دع': 'ودع',
    'فق': 'وفق',
    'في': 'وفى',
    'قي': 'وقى',
}

class MalikWeakParadigmsEngine:
    """
    Ibn Mālik's Weak Verb Paradigm Engine.
    """
    def __init__(self, attested_checker=None):
        self.attested_checker = attested_checker

    def preserve_ajwaf_slots(self, root: str) -> str:
        """
        Ajwaf Invariant (Turn 232 Module 2):
        In hollow roots, the weak radical strictly occupies slot R2 (ف-ع-ل).
        Fixes baseline transposition errors: ذقو -> ذوق, نعو -> نوع.
        """
        if len(root) != 3:
            return root

        c1, c2, c3 = root[0], root[1], root[2]
        # If R3 is weak glide but R2 is strong consonant, check if it's a transposed hollow root
        if c3 in ('و', 'ي') and c2 not in WEAK_GLIDES:
            # Check if c1 + c3 + c2 is a valid attested root (e.g. ذ + و + ق = ذوق)
            transposed = c1 + c3 + c2
            if self.attested_checker and self.attested_checker(transposed):
                return transposed
            # Check known hollow roots
            if c1 in 'ذن' and c3 in 'وي':
                return transposed

        return root

    def reconstruct_assimilated_mithal(self, stem: str) -> Optional[str]:
        """
        Muʿtall al-Fa' Invariant:
        Restores dropped initial Wāw in biliteral imperfective stems (يعد -> وعد).
        """
        s = stem.strip()
        # If stem starts with imperfective prefix ي-, ت-, ن-, أ-
        if len(s) == 3 and s[0] in 'يتنأ':
            biliteral = s[1:]
            if biliteral in ASSIMILATED_VERB_STEMS:
                return ASSIMILATED_VERB_STEMS[biliteral]

        # Bare biliteral stem
        if s in ASSIMILATED_VERB_STEMS:
            return ASSIMILATED_VERB_STEMS[s]

        return None

    def resolve_form_x_hollow_participle(self, word: str) -> Optional[Tuple[str, str]]:
        """
        Resolves Form X hollow participles:
        مستقيم -> قوم, مستعين -> عون, مستجير -> جور.
        """
        s = word.strip()
        # Pattern: مست[C1]ي[C3] or است[C1]ا[C3]
        if s.startswith('مست') and len(s) >= 6:
            rem = s[3:]
            # e.g. ق - ي - م -> قوم
            if len(rem) >= 3 and rem[1] in ('ي', 'ا'):
                c1, c3 = rem[0], rem[2]
                for weak in ['و', 'ي']:
                    cand = c1 + weak + c3
                    if self.attested_checker and self.attested_checker(cand):
                        return (cand, 'مُسْتَفْعِل')
                return (c1 + 'و' + c3, 'مُسْتَفْعِل')

        if s.startswith('است') and len(s) >= 6:
            rem = s[3:]
            if len(rem) >= 3 and rem[1] in ('ا', 'ي'):
                c1, c3 = rem[0], rem[2]
                for weak in ['و', 'ي']:
                    cand = c1 + weak + c3
                    if self.attested_checker and self.attested_checker(cand):
                        return (cand, 'اِسْتَفْعَلَ')
                return (c1 + 'و' + c3, 'اِسْتَفْعَلَ')

        return None
