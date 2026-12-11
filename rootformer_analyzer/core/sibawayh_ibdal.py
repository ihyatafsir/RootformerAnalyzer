#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
core/sibawayh_ibdal.py
======================
Module 4: Sībawayh's Systematic Ibdāl & Idghām Transformation Matrices (Al-Kitāb).
Implements canonical phonological restorations for Form VIII (افتعل) assimilations,
geminate un-peeling (تضعيف), and weak glide transformations.

Turn 232 & 233 Mandates:
1. Reconstruct underlying radical tuples before template matching.
2. Resolve Form VIII assimilations for weak initial (اتقى -> وقي), emphatic (اصطبر -> صبر),
   and dental (ازداد -> زيد).
3. Handle geminate un-assimilation (ردّ -> ردد).
"""

import re
from typing import List, Optional, Tuple, Set

EMPHATICS = set('صضطظ')
DENTALS = set('دذز')

class SibawayhIbdalEngine:
    """
    Sībawayh's Phonological Transformation Engine.
    """
    def __init__(self, attested_checker=None):
        self.attested_checker = attested_checker

    def reconstruct_form_viii(self, stem: str) -> List[Tuple[str, str, str]]:
        """
        Reconstructs underlying Form VIII (افتعل / يفتعل / مفتعل) roots.
        Returns list of (root, wazn, explanation).
        """
        results = []
        s = stem.strip()
        
        # 1. Weak Glide Assimilation: اتقى / يتصل / متزن
        # Patterns: (ا|ي|ت|م|ن) + ت + C2 + C3 (or تّ mushaddadah)
        # Surface has 'ت' preceded by augment or initial 'ات'
        if s.startswith('ات') and len(s) >= 4:
            rem = s[2:]  # remaining consonants
            if len(rem) >= 2:
                c2 = rem[0]
                c3 = rem[1:] if len(rem) > 1 else ''
                # Possible initial weak radicals: و, ي, ء
                for r1 in ['و', 'ي', 'أ']:
                    candidate_root = r1 + c2 + (c3[0] if c3 else '')
                    if len(candidate_root) == 3:
                        results.append((candidate_root, 'اِفْتَعَلَ', f'form_viii_weak_{r1}'))

        # 2. Emphatic Sibilant Assimilation: اصطبر / اضطرب / اطلع / اظطلم
        # Pattern: (ا)? + [صضطظ] + ط + C2 + (C3)?
        prefix_offset = 1 if s.startswith(('ا', 'ي', 'ت', 'م', 'ن')) else 0
        if len(s) >= prefix_offset + 3:
            c1 = s[prefix_offset]
            c_inf = s[prefix_offset + 1]
            if c1 in EMPHATICS and c_inf == 'ط':
                rem = s[prefix_offset + 2:]
                if rem:
                    candidate_root = c1 + rem
                    if len(candidate_root) == 3:
                        results.append((candidate_root, 'اِفْتَعَلَ', 'form_viii_emphatic_ta'))

        # 3. Voiced Dental Assimilation: ازداد / ادعى / ادكر
        # Pattern: (ا)? + [زدذ] + د + C2 + (C3)?
        if len(s) >= prefix_offset + 3:
            c1 = s[prefix_offset]
            c_inf = s[prefix_offset + 1]
            if c1 in DENTALS and c_inf == 'د':
                rem = s[prefix_offset + 2:]
                if rem:
                    candidate_root = c1 + rem
                    if len(candidate_root) == 3:
                        results.append((candidate_root, 'اِفْتَعَلَ', 'form_viii_dental_dal'))

        # Special Assimilation: ادعى -> دعو, ادكر -> ذكر
        if s.startswith('ادّ') or s.startswith('اد'):
            rem = s[2:]
            if len(rem) >= 2:
                # Could be د-C2-C3 or ذ-C2-C3
                for r1 in ['د', 'ذ']:
                    cand = r1 + rem[:2]
                    if len(cand) == 3:
                        results.append((cand, 'اِفْتَعَلَ', 'form_viii_assimilated_dal'))

        return results

    def unassimilate_geminate(self, stem: str) -> List[Tuple[str, str]]:
        """
        Un-assimilates geminates: رد -> ردد, ظلت -> ظلل, رددت -> ردد.
        """
        results = []
        s = stem.strip()
        
        # Biliteral consonant stem: e.g. رد, مد, قل, حق
        if len(s) == 2:
            c1, c2 = s[0], s[1]
            gem_root = c1 + c2 + c2
            results.append((gem_root, 'فَعَلَ'))
            
        # Stem with suffix marker: e.g. ظلت (ظ-ل-ل with pronoun ت)
        if len(s) == 3 and s.endswith(('ت', 'ن')):
            c1, c2 = s[0], s[1]
            gem_root = c1 + c2 + c2
            results.append((gem_root, 'فَعِلَ'))

        # Explicit geminate dissolved: e.g. ردد
        if len(s) == 3 and s[1] == s[2]:
            results.append((s, 'فَعَلَ'))

        return results
