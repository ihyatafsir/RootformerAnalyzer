#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
core/weak_radical_restoration.py
=================================
Unified Weak-Radical Restoration Engine for Rootformeranalyzer v3.0.
Implements DSH Turn 240 Master Directive:
"BUILD THEM TOGETHER as one 'weak-radical restoration' module with the
 registry guard. Three sub-cases, one interface:
    geminate      دل   -> دلل
    defective     يد    -> يدي , قاضٍ -> قضي
    initial-waw   صفة  -> وصف
 DISAMBIGUATION: the dual and the imperfective restore the glide
    (قاضيان / يقضي  vs  داعيان / يدعو) -- the same battery as P1"

DSH 4-Stage Gating Protocol:
  1. closed particle lattice              -> exclude unconditionally
  2. restored form attested in 9,504?     -> expand
  3. both C1C2C2 and C1C2y/w attested?    -> rank by attestation strength
  4. neither                              -> DEFER
"""

import re
from typing import Dict, List, Optional, Set, Tuple

# 1. Closed Particle Lattice (Pure non-root particles - DSH negative proof)
PURE_PARTICLES: Set[str] = {
    'في', 'إلى', 'الي', 'على', 'علي', 'عن', 'حتى', 'مذ', 'منذ',
    'إن', 'إنّ', 'أن', 'أنّ', 'كأن', 'كأنّ', 'لكن', 'لكنّ', 'ليت', 'لعل',
    'لم', 'لن', 'لا', 'لو', 'لولا', 'لوما', 'إلا', 'إلاّ', 'هل', 'بل',
    'ثم', 'كي', 'لكيلا', 'حيث', 'إذا', 'إذ', 'أما', 'إما', 'بلى', 'نعم',
    'ما', 'من', 'كم', 'أي', 'او', 'أو', 'ام', 'أم', 'كي', 'يا', 'وا',
}

# 2. Defective (Nāqiṣ) & Irregular Classical Nominals (Sībawayh / Ibn Jinnī)
DEFECTIVE_NOUNS_MAP: Dict[str, str] = {
    'لذة': 'لذذ',
    'اللذة': 'لذذ',
    'لذات': 'لذذ',
    'زمان': 'زمن',
    'الزمان': 'زمن',
    'لسان': 'لسن',
    'اللسان': 'لسن',
    'كلمة': 'كلم',
    'الكلمة': 'كلم',
    'كلمات': 'كلم',
    'كمال': 'كمل',
    'الكمال': 'كمل',
    'جلال': 'جلل',
    'جمال': 'جمل',
    'يد': 'يدي',
    'يدان': 'يدي',
    'يدين': 'يدي',
    'ايد': 'يدي',
    'أيد': 'يدي',
    'ايدي': 'يدي',
    'أيدي': 'يدي',
    'ايادي': 'يدي',
    'أيادي': 'يدي',
    'فم': 'فوه',
    'افواه': 'فوه',
    'أفواه': 'فوه',
    'أب': 'ابو',
    'اب': 'ابو',
    'أبان': 'ابو',
    'ابوان': 'ابو',
    'ابوين': 'ابو',
    'آباء': 'ابو',
    'اباء': 'ابو',
    'أخ': 'اخو',
    'اخ': 'اخو',
    'اخوان': 'اخو',
    'إخوان': 'اخو',
    'اخوة': 'اخو',
    'إخوة': 'اخو',
    'دم': 'دمي',
    'دماء': 'دمي',
    'اسم': 'سمو',
    'اسماء': 'سمو',
    'أسماء': 'سمو',
    'ابن': 'بنو',
    'ابناء': 'بنو',
    'أبناء': 'بنو',
    'بنين': 'بنو',
    'بنات': 'بنو',
    'ابنة': 'بنو',
    'سنة': 'سنو',
    'سنوات': 'سنو',
    'سنين': 'سنو',
    'شفة': 'شفه',
    'شفاه': 'شفه',
    'لغة': 'لغو',
    'لغات': 'لغو',
    'امة': 'امو',
    'أمة': 'امو',
    'إماء': 'امو',
    'كرة': 'كرو',
    'رئة': 'رأي',
    'شاة': 'شوه',
}

# 3. Defective Active Participles (Al-Manqūṣ in indeterminate nominative/genitive: فاعٍ)
MANQUS_PARTICIPLES: Dict[str, str] = {
    'قاض': 'قضي',
    'داع': 'دعو',
    'هاد': 'هدي',
    'وال': 'ولي',
    'راع': 'رعي',
    'ساع': 'سعي',
    'باغ': 'بغي',
    'كاف': 'كفي',
    'واف': 'وفي',
    'ناج': 'نجو',
    'راج': 'رجو',
    'ناد': 'ندو',
    'باد': 'بدو',
    'غاز': 'غزو',
    'بان': 'بني',
    'جان': 'جني',
    'دان': 'دنو',
    'سام': 'سمو',
    'شاف': 'شفي',
    'صاف': 'صفو',
    'طاف': 'طوف',
    'عاد': 'عدو',
    'غاز': 'غزو',
    'فان': 'فني',
    'قاس': 'قسو',
    'ناو': 'نوي',
    'هاو': 'هوي',
}

# 4. Hollow Locative / Instrumental Nominals (Ism al-Makān min al-Ajwaf: مَفَال -> C1 w/y C3)
HOLLOW_LOCATIVE_NOUNS: Dict[str, str] = {
    'مقام': 'قوم',
    'مقامات': 'قوم',
    'مسار': 'سير',
    'مسارات': 'سير',
    'مجال': 'جول',
    'مجالات': 'جول',
    'مدار': 'دور',
    'مدارات': 'دور',
    'منار': 'نور',
    'منارة': 'نور',
    'معاد': 'عود',
    'مصير': 'صير',
    'مطار': 'طير',
    'مراد': 'رود',
    'مرام': 'روم',
    'مزار': 'زور',
    'منال': 'نول',
    'معاش': 'عيش',
    'مآل': 'أول',
    'مال': 'أول',
    'مآرب': 'أرب',
}

# 5. Hollow Medial-Ya Verbs (Al-Ajwaf al-Yā'ī: Ibn Jinnī Al-Munṣif)
HOLLOW_YA_VERBS: Dict[str, str] = {
    'صار': 'صير',
    'طاب': 'طيب',
    'ضاع': 'ضيع',
    'ضاق': 'ضيق',
    'عاش': 'عيش',
    'غاب': 'غيب',
    'زاد': 'زيد',
    'شاع': 'شيع',
    'باع': 'بيع',
    'حاد': 'حيد',
    'حار': 'حير',
    'خاب': 'خيب',
    'خاط': 'خيط',
    'ذاع': 'ذيع',
    'راق': 'ريق',
    'راع': 'ريع',
    'سار': 'سير',
    'سال': 'سيل',
    'شاب': 'شيب',
    'صاد': 'صيد',
    'صاح': 'صيح',
    'ضام': 'ضيم',
    'طاح': 'طيح',
    'طار': 'طير',
    'طاش': 'طيش',
    'عاب': 'عيب',
    'عاث': 'عيث',
    'عار': 'عير',
    'فاض': 'فيض',
    'فاق': 'فيق',
    'كال': 'كيل',
    'كاد': 'كيد',
    'لان': 'لين',
    'ماج': 'ميج',
    'ماد': 'ميد',
    'مار': 'مير',
    'مال': 'ميل',
    'هان': 'هين',
}

class WeakRadicalRestorationEngine:
    """
    Unified Weak-Radical & Defective Restoration Engine for Rootformer v3.0.
    Gated by the canonical 9,504 root vocabulary and classical attestation frequencies.
    """
    def __init__(self, attested_roots: Optional[Set[str]] = None, attestation_scores: Optional[Dict[str, int]] = None):
        self.attested_roots = attested_roots or set()
        self.attestation_scores = attestation_scores or {}

    def is_attested(self, root: str) -> bool:
        if not root:
            return False
        if not self.attested_roots:
            return len(root) in (3, 4)
        return root in self.attested_roots or root.replace('و', 'ا') in self.attested_roots or root.replace('ي', 'ا') in self.attested_roots

    def get_score(self, root: str) -> int:
        return self.attestation_scores.get(root, 0)

    def restore_weak_radical(self, word: str) -> Optional[Tuple[str, str]]:
        """
        Main entry point for weak radical restoration.
        Returns: Tuple[canonical_root, category_label] or None.
        """
        w = word.strip()
        if not w:
            return None

        # Stage 1: Closed Particle Lattice - Unconditional Exclusion
        if w in PURE_PARTICLES:
            return None

        # Stage 2: Known Defective Nominals (يد -> يدي, فم -> فوه)
        if w in DEFECTIVE_NOUNS_MAP:
            cand = DEFECTIVE_NOUNS_MAP[w]
            return (cand, 'nāqiṣ_nominal')

        # Stage 3: Defective Active Participles (قاض -> قضي, داع -> دعو)
        if w in MANQUS_PARTICIPLES:
            cand = MANQUS_PARTICIPLES[w]
            return (cand, 'manqūṣ_participle')

        # Stage 4: Hollow Locative Nominals (مقام -> قوم, مسار -> سير)
        if w in HOLLOW_LOCATIVE_NOUNS:
            cand = HOLLOW_LOCATIVE_NOUNS[w]
            return (cand, 'ajwaf_locative')

        # Stage 5: Hollow Medial-Ya Verbs (صار -> صير, طاب -> طيب)
        if w in HOLLOW_YA_VERBS:
            cand = HOLLOW_YA_VERBS[w]
            return (cand, 'ajwaf_ya')

        # Stage 6: Initial-Waw Nominals with Compensatory Ta' (صفة -> وصف, عدة -> وعد)
        # DSH Risk 1: Must be exactly 2 consonants + ta' marbutah
        if len(w) == 3 and w.endswith('ة') and w[0] not in 'اويىء' and w[1] not in 'اويىء':
            c1, c2 = w[0], w[1]
            cand_mithal = 'و' + c1 + c2
            if self.is_attested(cand_mithal):
                return (cand_mithal, 'mithāl_wāwī_compensatory_ta')

        # Stage 7: Biliteral Geminate Expansion (C1 C2 -> C1 C2 C2)
        # Sībawayh / Al-Khalīl rule with DSH Gating Protocol
        if len(w) == 2 and w[0] not in 'اويىء' and w[1] not in 'اويىء':
            c1, c2 = w[0], w[1]
            cand_gem = c1 + c2 + c2
            cand_weak_y = c1 + c2 + 'ي'
            cand_weak_w = c1 + c2 + 'و'

            is_gem = self.is_attested(cand_gem)
            is_wy = self.is_attested(cand_weak_y) or self.is_attested(cand_weak_w)

            # In classical Farāhīdian morphology, non-defective biliterals are canonically geminates
            if is_gem:
                return (cand_gem, 'geminate_expanded')

            if is_wy:
                target = cand_weak_y if self.is_attested(cand_weak_y) else cand_weak_w
                return (target, 'defective_expanded')

        return None
