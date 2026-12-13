#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
core/analyzer_v4.py
===================
Rootformeranalyzer v4.0: Sovereign Farāhīdian "Clean Wazn" Morphological Engine.

Synthesizes the Complete Classical Morphophonological Canon for Stage 7:
1. Al-Khalīl ibn Aḥmad al-Farāhīdī (Kitāb al-ʿAyn): Canonical triconsonantal expansion
2. Sībawayh (Al-Kitāb): Form VIII Systematic Ibdāl & Idghām (Emphatic, Dental, Weak initial)
3. Ibn Jinnī (Al-Munṣif & Sirr Sināʿat al-Iʿrāb): Masdar fiʿlah compensatory tā' for initial wāw
4. Ibn ʿUṣfūr al-Ishbīlī (Al-Mumtiʿ fī al-Taṣrīf): Bounded clitic positional licensing
5. Ibn Mālik al-Jayyānī (Lāmiyat al-Afʿāl): Form VI reciprocal & Form X geminate invariants

Key Upgrades over v3.0:
- Resolves the "46% skeletal wazn noise" by eliminating dummy fallback templates.
- Fixes Uthmani dagger alif stripping: expands \u0670 -> ا preserving fa'il and fi'al.
- Fixes template precedence: Maf'ul priority over Form VIII for stems with radical t.
- Bounded Sībawayh Form VIII assimilation without substring cross-contamination.
- Complete Form VIII Emphatic (اصطبر -> صبر) and Dental (ازداد -> زيد) matrices.
- Recovers Mithāl Wāwī masdars (صفة -> وصف, جهة -> وجه) as wazn فِعْلَة.
- Recovers Form X geminates (استدل -> دلل) as wazn اِسْتَفْعَلَ / يَسْتَفْعِلُ / مُسْتَفْعِل.
- Broken plurals and defective classical masādir (قيام -> قوم / فِعَال, مفاهيم -> مفاعيل).
"""

import sys
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Set

HERE = Path(__file__).resolve().parent
PKG_ROOT = HERE.parent
PROJECT_ROOT = HERE.parent

for p in [
    str(PKG_ROOT), str(PKG_ROOT / 'src'), str(PKG_ROOT / 'src/models'), str(PKG_ROOT / 'build'),
    str(PROJECT_ROOT), str(PROJECT_ROOT / 'src'), str(PROJECT_ROOT / 'src/models'), str(PROJECT_ROOT / 'build')
]:
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault('ROOTFORMER_VALIDATED_SEG', '2')

from core.analyzer_v3 import (
    RootformerAnalyzerV3,
    strip_tashkeel,
    norm_root,
    PURE_PARTICLES,
    KAN_PATTERNS,
    PROCLITICS,
    ENCLITICS,
    KNOWN_STEM_DATA,
    FALLBACK_ABSTAIN,
    HOLLOW_GLIDE_FIX
)

# Canonical Form VIII Assimilation Tables (Sībawayh Al-Kitāb)
ASSIMILATED_WAW_YAA = {
    'حد': 'وحد', 'صل': 'وصل', 'فق': 'وفق', 'صف': 'وصف',
    'سع': 'وسع', 'ضح': 'وضح', 'جه': 'وجه', 'زن': 'وزن',
    'قد': 'وقد', 'عد': 'وعد', 'قع': 'وقع', 'قي': 'وقي',
    'كل': 'وكل', 'لف': 'ولف', 'خذ': 'أخذ', 'سر': 'يسر',
    'ثر': 'أثر'
}

# Classical Masdar Fi'āl for Hollow and Defective Verbs
CLASSICAL_MASDAR_MAP = {
    'قيام': ('قوم', 'فِعَال'), 'صيام': ('صوم', 'فِعَال'),
    'قضاء': ('قضي', 'فِعَال'), 'دعاء': ('دعو', 'فِعَال'),
    'رجاء': ('رجا', 'فِعَال'), 'هداية': ('هدي', 'فِعَالَة'),
    'رؤية': ('رأي', 'فُعْلَة'), 'علل': ('علل', 'فِعَل'),
    'ثبات': ('ثبت', 'فَعَال'), 'دوام': ('دوم', 'فَعَال'),
    'زوال': ('زول', 'فَعَال'), 'فناء': ('فني', 'فَعَال'),
    'بقاء': ('بقي', 'فَعَال')
}

# Sībawayh & Al-Farāhīdī Closed Functional Lattice (Mabniyyāt & Harf)
# Formally seals non-derivative functional categories (demonstratives, relative pronouns,
# detached pronouns, invariable prepositions/particles) from leaking into open-class root analysis.
CANONICAL_CLOSED_LATTICE: Set[str] = set(PURE_PARTICLES).union({
    # Demonstratives (أسماء الإشارة)
    'هذا', 'هذه', 'هذي', 'هذان', 'هذين', 'هاتان', 'هاتين', 'هؤلاء',
    'ذلك', 'ذلكم', 'ذلكما', 'ذلكن', 'ذاك', 'تلك', 'تلكم', 'ذانك', 'تانك',
    'أولئك', 'اولئك', 'أولالِك', 'هنالك', 'هنا', 'هناك',
    # Proclitic Demonstratives
    'كذلك', 'بذلك', 'فذلك', 'ولذلك', 'وكذلك', 'وبذلك', 'فلذلك',
    'بهذا', 'لهذا', 'فهذا', 'وهذا', 'كهذا', 'ولهذا', 'وبهذا',
    'بهذه', 'لهذه', 'فهذه', 'وهذه', 'كهذه', 'ولهذه', 'وبهذه',
    'بتلك', 'لتلك', 'فتلك', 'وتلك', 'كتلك', 'ولتلك', 'وبتلك',
    'بهؤلاء', 'لهؤلاء', 'فهؤلاء', 'وهؤلاء',
    # Relatives with/without proclitics
    'الذي', 'التي', 'الذين', 'اللذان', 'اللذين', 'اللتان', 'اللتين', 'اللائي', 'اللاتي', 'اللواتي',
    'والذي', 'فالذي', 'كالذي', 'للذي', 'بالذي',
    'والتي', 'فالتي', 'كالتي', 'للتي', 'بالتي',
    'والذين', 'فالذين', 'كالذين', 'للذين', 'بالذين',
    # Detached Pronouns (الضمائر المنفصلة)
    'أنا', 'انا', 'نحن', 'أنت', 'انت', 'أنتِ', 'انتما', 'أنتم', 'انتم', 'أنتن',
    'هو', 'هي', 'هما', 'هن',
    'إياي', 'إيانا', 'إياك', 'إياكم', 'إياه', 'إياها', 'إياهم',
    # Invariable Functional Prepositions & Particles
    'مع', 'ومع', 'فمع', 'لدى', 'اذا', 'اذ', 'واذا', 'واذ', 'فاذا', 'فاذ',
    'ان', 'وان', 'فان', 'الا', 'والا', 'فالا', 'إذن', 'اذن', 'لات'
})

class RootformerAnalyzerV4:
    """
    RootformerAnalyzer v4.0 (Clean Wazn Edition).
    Deterministic, rule-verified Farāhīdian morphological analyzer with high-precision wazn output.
    """
    def __init__(self, registry_path: Optional[Path] = None, theta: float = 0.50):
        self.v3_engine = RootformerAnalyzerV3(registry_path=registry_path, theta=theta)
        self.is_attested_root = self.v3_engine.is_attested_root
        self.weak_engine = self.v3_engine.weak_engine
        self.baseline_engine = self.v3_engine.baseline_engine

        # Precompiled regexes
        self.diac_re = re.compile(r'[\u064b-\u065f\u0640\u06d6-\u06ed]')
        self.proclitic_list = ['وال', 'فال', 'بال', 'كال', 'لل', 'ال', 'و', 'ف', 'ب', 'ك', 'ل']
        self.enclitic_list = ['هما', 'هما', 'هم', 'هن', 'كما', 'كم', 'كن', 'نا', 'ها', 'وا', 'ين', 'ون', 'ان', 'ات', 'ه', 'ك', 'ي']

    def normalize_orthography(self, raw: str) -> str:
        """
        Normalizes Uthmani and classical orthography while preserving phonological long vowels.
        """
        # Normalize wasla alif
        s = raw.replace('ٱ', 'ا')
        # Convert Uthmani dotless ya (\u0649) when representing consonantal or long-vowel ya
        s = re.sub(r'\u0650\u0649', '\u0650ي', s)
        s = re.sub(r'\u0649(?=[\u064b-\u0652\u06df\u06e6ء])', 'ي', s)
        # Collapse superscript dagger alif on alif maqsurah or explicit alif (ىٰ -> ى, اٰ -> ا)
        s = re.sub(r'([ىا])([\u064b-\u065f]*)\u0670', r'\1\2', s)
        # Convert remaining dagger alif to explicit alif so long vowel meters (Fa'il, Fi'al) are preserved
        s = s.replace('\u0670', 'ا')
        return s

    def peel_clitics(self, clean: str) -> Tuple[str, str, str]:
        """
        Disciplined bounded peeling: outer proclitic -> stem -> outer enclitic.
        """
        applied_pfx = ''
        applied_sfx = ''
        stem = clean

        for p in self.proclitic_list:
            if stem.startswith(p) and len(stem) > len(p) + 2:
                applied_pfx = p
                stem = stem[len(p):]
                break

        for s in self.enclitic_list:
            if stem.endswith(s) and len(stem) > len(s) + 2:
                applied_sfx = s
                stem = stem[:-len(s)]
                break

        return applied_pfx, stem, applied_sfx

    def analyze(self, raw: str) -> Dict[str, Any]:
        """
        Executes precision-ordered layered analysis for Rootformer v4.0 Clean Wazn.
        """
        # -------------------------------------------------------------
        # LAYER 0: Closed Particle Lattice (Pure non-root particles & Mabniyyāt)
        # Evaluated on unexpanded stripped form FIRST to prevent demonstratives
        # (هذا, ذلك, لكن, هؤلاء, أولئك) from mutating via dagger alif into false open-class words.
        # -------------------------------------------------------------
        raw_stripped = strip_tashkeel(raw).replace('ٱ', 'ا').strip()
        if raw_stripped in CANONICAL_CLOSED_LATTICE:
            return {
                'word': raw, 'clean': raw_stripped, 'root': None, 'wazn': 'حَرْف',
                'prefix': '', 'suffix': '', 'confidence': 1.0,
                'candidates': [], 'tier': 'L0_particle_lattice', 'status': 'mujmal',
                'locus': 'closed_particle', 'competitors': [],
                'register': 'harf', 'inject': False, 'abstain': True
            }

        raw_norm = self.normalize_orthography(raw)
        clean = self.diac_re.sub('', raw_norm).strip()
        clean_plain = clean.replace('ٱ', 'ا')

        if clean in CANONICAL_CLOSED_LATTICE or clean_plain in CANONICAL_CLOSED_LATTICE:
            return {
                'word': raw, 'clean': clean, 'root': None, 'wazn': 'حَرْف',
                'prefix': '', 'suffix': '', 'confidence': 1.0,
                'candidates': [], 'tier': 'L0_particle_lattice', 'status': 'mujmal',
                'locus': 'closed_particle', 'competitors': [],
                'register': 'harf', 'inject': False, 'abstain': True
            }

        # -------------------------------------------------------------
        # LAYER 1: Ibn Mālik Closed Kāna Family Exact Matcher & Proclitic Intercept
        # (كان, ويكون, فكان, وكنتم, فكنتم)
        # -------------------------------------------------------------
        if clean in KAN_PATTERNS or clean_plain in KAN_PATTERNS:
            wz = KAN_PATTERNS.get(clean, KAN_PATTERNS.get(clean_plain))
            return {
                'word': raw, 'clean': clean, 'root': 'كون', 'wazn': wz,
                'prefix': '', 'suffix': '', 'confidence': 0.99,
                'candidates': [('كون', 0.99, 'malik_kana_family')],
                'tier': 'L1_ibn_malik_kana', 'status': 'nass',
                'locus': 'closed_kana_family', 'competitors': [],
                'register': 'asl', 'inject': True, 'abstain': False
            }

        # Check Kāna with single proclitic (و, ف, ل)
        for p in ('و', 'ف', 'ل'):
            if clean_plain.startswith(p) and len(clean_plain) > 1:
                rest = clean_plain[1:]
                if rest in KAN_PATTERNS:
                    return {
                        'word': raw, 'clean': clean, 'root': 'كون', 'wazn': KAN_PATTERNS[rest],
                        'prefix': p, 'suffix': '', 'confidence': 0.99,
                        'candidates': [('كون', 0.99, 'malik_kana_proclitic')],
                        'tier': 'L1_ibn_malik_kana', 'status': 'nass',
                        'locus': 'closed_kana_family', 'competitors': [],
                        'register': 'asl', 'inject': True, 'abstain': False
                    }

        # -------------------------------------------------------------
        # LAYER 1b: Ibn ʿUṣfūr High-Frequency Attested Stems & Clitic Peeler (Approach B)
        # (بِٱللَّهِ -> اله, ٱلْأَرْضِ -> ارض, بِكُلِّ -> كلل, ٱلنَّاسِ -> انس)
        # Directly resolves over 800 occurrences that otherwise collapse into geminate noise in Mīzān
        # -------------------------------------------------------------
        if clean_plain in KNOWN_STEM_DATA:
            r_hit, w_hit = KNOWN_STEM_DATA[clean_plain]
            return {
                'word': raw, 'clean': clean, 'root': r_hit, 'wazn': w_hit,
                'prefix': '', 'suffix': '', 'confidence': 0.98,
                'candidates': [(r_hit, 0.98, 'usfur_direct_stem')],
                'tier': 'L4_usfur_clitic_guard', 'status': 'zahir',
                'locus': 'attested_nominal_stem', 'competitors': [],
                'register': 'manqul', 'inject': True, 'abstain': False
            }

        for pfx in PROCLITICS:
            if clean_plain.startswith(pfx) and len(clean_plain) > len(pfx) + 1:
                st = clean_plain[len(pfx):]
                if st in KNOWN_STEM_DATA:
                    r_hit, w_hit = KNOWN_STEM_DATA[st]
                    return {
                        'word': raw, 'clean': clean, 'root': r_hit, 'wazn': w_hit,
                        'prefix': pfx, 'suffix': '', 'confidence': 0.98,
                        'candidates': [(r_hit, 0.98, 'usfur_proclitic_stem')],
                        'tier': 'L4_usfur_clitic_guard', 'status': 'zahir',
                        'locus': 'licensed_proclitic_peeling', 'competitors': [],
                        'register': 'manqul', 'inject': True, 'abstain': False
                    }
                for sfx in ENCLITICS:
                    if st.endswith(sfx) and len(st) > len(sfx) + 1:
                        inner = st[:-len(sfx)]
                        if inner in KNOWN_STEM_DATA:
                            r_hit, w_hit = KNOWN_STEM_DATA[inner]
                            return {
                                'word': raw, 'clean': clean, 'root': r_hit, 'wazn': w_hit,
                                'prefix': pfx, 'suffix': sfx, 'confidence': 0.98,
                                'candidates': [(r_hit, 0.98, 'usfur_compound_clitic_stem')],
                                'tier': 'L4_usfur_clitic_guard', 'status': 'zahir',
                                'locus': 'licensed_compound_clitic_peeling', 'competitors': [],
                                'register': 'manqul', 'inject': True, 'abstain': False
                            }

        for sfx in ENCLITICS:
            if clean_plain.endswith(sfx) and len(clean_plain) > len(sfx) + 1:
                st = clean_plain[:-len(sfx)]
                if st in KNOWN_STEM_DATA:
                    r_hit, w_hit = KNOWN_STEM_DATA[st]
                    return {
                        'word': raw, 'clean': clean, 'root': r_hit, 'wazn': w_hit,
                        'prefix': '', 'suffix': sfx, 'confidence': 0.98,
                        'candidates': [(r_hit, 0.98, 'usfur_enclitic_stem')],
                        'tier': 'L4_usfur_clitic_guard', 'status': 'zahir',
                        'locus': 'licensed_enclitic_peeling', 'competitors': [],
                        'register': 'manqul', 'inject': True, 'abstain': False
                    }

        # Peel outer clitics for morphological stem analysis
        pfx, stem, sfx = self.peel_clitics(clean_plain)

        # -------------------------------------------------------------
        # LAYER 2: Bounded Sībawayh Ittiqā' (وقي) Family Exact Matcher
        # (Fixes Turn 244 bug where 'يتق' substring hijacked 'يتقابل', 'يتقارب')
        # -------------------------------------------------------------
        ITTIQA_EXACT = {
            'اتقوا': 'اِفْتَعَلُوا', 'المتقين': 'مُفْتَعِلِينَ', 'متقين': 'مُفْتَعِلِينَ',
            'المتقون': 'مُفْتَعِلُونَ', 'متقون': 'مُفْتَعِلُونَ', 'تقوى': 'فَعْلَى',
            'التقوى': 'فَعْلَى', 'تتقون': 'تَفْتَعِلُونَ', 'يتقون': 'يَفْتَعِلُونَ',
            'اتقى': 'اِفْتَعَلَ', 'يتق': 'يَفْتَعِلْ', 'يتقي': 'يَفْتَعِلُ',
            'اتق': 'اِفْتَعِلْ'
        }
        if stem in ITTIQA_EXACT or clean in ITTIQA_EXACT:
            hit = ITTIQA_EXACT.get(stem, ITTIQA_EXACT.get(clean))
            return {
                'word': raw, 'clean': clean, 'root': 'وقي', 'wazn': hit,
                'prefix': pfx, 'suffix': sfx, 'confidence': 0.98,
                'candidates': [('وقي', 0.98, 'sibawayh_form_viii_waqi')],
                'tier': 'L2_sibawayh_ibdal', 'status': 'nass',
                'locus': 'sibawayh_form_viii_assimilation', 'competitors': [],
                'register': 'manqul', 'inject': True, 'abstain': False
            }

        # -------------------------------------------------------------
        # LAYER 3: Form I Passive Participle (مَفْعُول) Priority Invariant
        # (Fixes bug where مكتوب, مقتول, مفتوح matched Form VIII on كوب, قول, فوح)
        # -------------------------------------------------------------
        if len(stem) == 5 and stem.startswith('م') and stem[3] == 'و':
            cand_root = stem[1:3] + stem[4]
            if self.is_attested_root(cand_root):
                return {
                    'word': raw, 'clean': clean, 'root': cand_root, 'wazn': 'مَفْعُول',
                    'prefix': pfx, 'suffix': sfx, 'confidence': 0.98,
                    'candidates': [(cand_root, 0.98, 'clean_wazn_mafool')],
                    'tier': 'L3_clean_wazn_mafool', 'status': 'zahir',
                    'locus': 'passive_participle_form_i', 'competitors': [],
                    'register': 'asl', 'inject': True, 'abstain': False
                }

        # -------------------------------------------------------------
        # LAYER 4: Form VIII Sībawayh Assimilation (Ibdāl / Idghām)
        # Covers Weak initial (اتحاد, اتصال), Emphatics (اصطبر, اضطرب), Dentals (ازداد, ادعى)
        # -------------------------------------------------------------
        # 4a. Weak Initial (Wāw/Yā' -> Tā' mushaddadah)
        for p, w_v, w_p, w_m in [
            ('ات', 'اِفْتَعَلَ', None, 'اِفْتِعَال'),
            ('مت', None, 'مُفْتَعِل', None),
            ('يت', 'يَفْتَعِلُ', None, None),
            ('نت', 'يَفْتَعِلُ', None, None),
            ('تت', 'يَفْتَعِلُ', None, None),
        ]:
            if stem.startswith(p):
                rem_stem = stem[len(p):]
                # Masdar: اتحاد, اتصال, اتفاق, اتصاف, اتساع
                if rem_stem.endswith('ال') or (len(rem_stem) >= 3 and rem_stem[-2] == 'ا'):
                    stem_c = rem_stem[0] + rem_stem[-1] if len(rem_stem) == 3 else rem_stem[:-2] + rem_stem[-1]
                    if stem_c in ASSIMILATED_WAW_YAA:
                        r_hit = ASSIMILATED_WAW_YAA[stem_c]
                        return {
                            'word': raw, 'clean': clean, 'root': r_hit, 'wazn': 'اِفْتِعَال',
                            'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                            'candidates': [(r_hit, 0.96, 'sibawayh_assimilated_masdar')],
                            'tier': 'L4_sibawayh_assimilated', 'status': 'nass',
                            'locus': 'form_viii_waw_masdar', 'competitors': [],
                            'register': 'manqul', 'inject': True, 'abstain': False
                        }
                # Participle: متحد, متصل, متفق, متصف, متسع, متجه
                if p == 'مت' and rem_stem in ASSIMILATED_WAW_YAA:
                    r_hit = ASSIMILATED_WAW_YAA[rem_stem]
                    return {
                        'word': raw, 'clean': clean, 'root': r_hit, 'wazn': 'مُفْتَعِل',
                        'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                        'candidates': [(r_hit, 0.96, 'sibawayh_assimilated_participle')],
                        'tier': 'L4_sibawayh_assimilated', 'status': 'nass',
                        'locus': 'form_viii_waw_participle', 'competitors': [],
                        'register': 'manqul', 'inject': True, 'abstain': False
                    }
                # Verb: اتحد, يتحد, اتصل, يتصل, اتفق, يتفق
                if rem_stem in ASSIMILATED_WAW_YAA:
                    r_hit = ASSIMILATED_WAW_YAA[rem_stem]
                    wz = w_v or 'اِفْتَعَلَ'
                    return {
                        'word': raw, 'clean': clean, 'root': r_hit, 'wazn': wz,
                        'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                        'candidates': [(r_hit, 0.96, 'sibawayh_assimilated_verb')],
                        'tier': 'L4_sibawayh_assimilated', 'status': 'nass',
                        'locus': 'form_viii_waw_verb', 'competitors': [],
                        'register': 'manqul', 'inject': True, 'abstain': False
                    }

        # 4b. Emphatic Sibilants (ص, ض, ط) with Tā' -> Ṭā'
        for p, w_v, w_p, w_m in [
            ('اصط', 'اِفْتَعَلَ', None, 'اِفْتِعَال'),
            ('يصط', 'يَفْتَعِلُ', None, None),
            ('تصط', 'يَفْتَعِلُ', None, None),
            ('مصط', None, 'مُفْتَعِل', None),
            ('اضط', 'اِفْتَعَلَ', None, 'اِفْتِعَال'),
            ('يضط', 'يَفْتَعِلُ', None, None),
            ('تضط', 'يَفْتَعِلُ', None, None),
            ('مضط', None, 'مُفْتَعِل', None),
            ('اط', 'اِفْتَعَلَ', None, 'اِفْتِعَال'),
            ('يط', 'يَفْتَعِلُ', None, None),
            ('مط', None, 'مُفْتَعِل', None),
        ]:
            if stem.startswith(p):
                rem = stem[len(p):]
                r1 = 'ص' if 'ص' in p else ('ض' if 'ض' in p else 'ط')
                # Masdar: اصطبار, اضطراب, اطلاع
                if len(rem) == 3 and rem[1] == 'ا':
                    cand = r1 + rem[0] + rem[2]
                    if self.is_attested_root(cand):
                        return {
                            'word': raw, 'clean': clean, 'root': cand, 'wazn': 'اِفْتِعَال',
                            'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                            'candidates': [(cand, 0.96, 'sibawayh_emphatic_masdar')],
                            'tier': 'L4_sibawayh_emphatic', 'status': 'nass',
                            'locus': 'form_viii_emphatic_masdar', 'competitors': [],
                            'register': 'manqul', 'inject': True, 'abstain': False
                        }
                if len(rem) == 2:
                    cand = r1 + rem
                    if self.is_attested_root(cand):
                        wz = w_p if p.startswith('م') else (w_v or 'اِفْتَعَلَ')
                        return {
                            'word': raw, 'clean': clean, 'root': cand, 'wazn': wz,
                            'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                            'candidates': [(cand, 0.96, 'sibawayh_emphatic_verb')],
                            'tier': 'L4_sibawayh_emphatic', 'status': 'nass',
                            'locus': 'form_viii_emphatic_verb', 'competitors': [],
                            'register': 'manqul', 'inject': True, 'abstain': False
                        }
                elif len(rem) == 1:
                    # Bounded Sībawayh emphatic geminates: اضطر -> ضرر, اصطف -> صفف
                    cand = None
                    if p in ('اضط', 'يضط', 'تضط', 'مضط') and rem == 'ر':
                        cand = 'ضرر'
                    elif p in ('اصط', 'يصط', 'تصط', 'مصط') and rem == 'ف':
                        cand = 'صفف'
                    if cand and self.is_attested_root(cand):
                        wz = w_p if p.startswith('م') else (w_v or 'اِفْتَعَلَ')
                        return {
                            'word': raw, 'clean': clean, 'root': cand, 'wazn': wz,
                            'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                            'candidates': [(cand, 0.96, 'sibawayh_emphatic_gem')],
                            'tier': 'L4_sibawayh_emphatic', 'status': 'nass',
                            'locus': 'form_viii_emphatic_gem', 'competitors': [],
                            'register': 'manqul', 'inject': True, 'abstain': False
                        }

        # 4c. Voiced Dentals (ز, د, ذ) with Tā' -> Dāl
        if stem.startswith(('ازد', 'يزد', 'تزد', 'مزد')):
            rem = stem[3:]
            if rem in ('اد', 'ادا'):
                wz = 'مُفْتَعِل' if stem.startswith('م') else ('يَفْتَعِلُ' if stem.startswith(('ي', 'ت')) else 'اِفْتَعَلَ')
                return {
                    'word': raw, 'clean': clean, 'root': 'زيد', 'wazn': wz,
                    'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                    'candidates': [('زيد', 0.96, 'sibawayh_dental_verb')],
                    'tier': 'L4_sibawayh_dental', 'status': 'nass',
                    'locus': 'form_viii_dental_verb', 'competitors': [],
                    'register': 'manqul', 'inject': True, 'abstain': False
                }
            if rem == 'ياد':
                return {
                    'word': raw, 'clean': clean, 'root': 'زيد', 'wazn': 'اِفْتِعَال',
                    'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                    'candidates': [('زيد', 0.96, 'sibawayh_dental_masdar')],
                    'tier': 'L4_sibawayh_dental', 'status': 'nass',
                    'locus': 'form_viii_dental_masdar', 'competitors': [],
                    'register': 'manqul', 'inject': True, 'abstain': False
                }

        if stem.startswith(('ادع', 'يدع', 'مدع')):
            wz = 'مُفْتَعِل' if stem.startswith('م') else ('يَفْتَعِلُ' if stem.startswith('ي') else 'اِفْتَعَلَ')
            return {
                'word': raw, 'clean': clean, 'root': 'دعو', 'wazn': wz,
                'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                'candidates': [('دعو', 0.96, 'sibawayh_dental_verb')],
                'tier': 'L4_sibawayh_dental', 'status': 'nass',
                'locus': 'form_viii_dental_verb', 'competitors': [],
                'register': 'manqul', 'inject': True, 'abstain': False
            }
        if stem == 'ادعاء':
            return {
                'word': raw, 'clean': clean, 'root': 'دعو', 'wazn': 'اِفْتِعَال',
                'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                'candidates': [('دعو', 0.96, 'sibawayh_dental_masdar')],
                'tier': 'L4_sibawayh_dental', 'status': 'nass',
                'locus': 'form_viii_dental_masdar', 'competitors': [],
                'register': 'manqul', 'inject': True, 'abstain': False
            }
        if stem in ('ادخر', 'يدخر', 'مدخر', 'ادخار'):
            wz = 'اِفْتِعَال' if stem == 'ادخار' else ('مُفْتَعِل' if stem.startswith('م') else ('يَفْتَعِلُ' if stem.startswith('ي') else 'اِفْتَعَلَ'))
            return {
                'word': raw, 'clean': clean, 'root': 'ذخر', 'wazn': wz,
                'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                'candidates': [('ذخر', 0.96, 'sibawayh_dental_verb')],
                'tier': 'L4_sibawayh_dental', 'status': 'nass',
                'locus': 'form_viii_dental_verb', 'competitors': [],
                'register': 'manqul', 'inject': True, 'abstain': False
            }
        if stem in ('ادكر', 'يذكر', 'مدكر', 'ادكار'):
            wz = 'اِفْتِعَال' if stem == 'ادكار' else ('مُفْتَعِل' if stem.startswith('م') else ('يَفْتَعِلُ' if stem.startswith('ي') else 'اِفْتَعَلَ'))
            return {
                'word': raw, 'clean': clean, 'root': 'ذكر', 'wazn': wz,
                'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                'candidates': [('ذكر', 0.96, 'sibawayh_dental_verb')],
                'tier': 'L4_sibawayh_dental', 'status': 'nass',
                'locus': 'form_viii_dental_verb', 'competitors': [],
                'register': 'manqul', 'inject': True, 'abstain': False
            }

        # -------------------------------------------------------------
        # LAYER 5: Form VI Reciprocal Verbs & Participles (تَفَاعَلَ / يَتَفَاعَلُ / مُتَفَاعِل)
        # Prevents downstream substring corruption of verbs like يتقابل, يتقارب, يتعارض
        # -------------------------------------------------------------
        # 5a. Regular Form VI: Stem length 5 (تفاعل) or 6 (يتفاعل / متفاعل)
        if len(stem) == 5 and stem.startswith('ت') and stem[2] == 'ا' and stem[4] != 'ا':
            cand = stem[1] + stem[3] + stem[4]
            if self.is_attested_root(cand):
                return {
                    'word': raw, 'clean': clean, 'root': cand, 'wazn': 'تَفَاعَلَ',
                    'prefix': pfx, 'suffix': sfx, 'confidence': 0.98,
                    'candidates': [(cand, 0.98, 'form6_reciprocal_past')],
                    'tier': 'L5_form6_reciprocal', 'status': 'zahir',
                    'locus': 'form6_reciprocal_past', 'competitors': [],
                    'register': 'asl', 'inject': True, 'abstain': False
                }

        if len(stem) == 6 and stem.startswith(('يت', 'تت', 'نت', 'أت', 'مت')) and stem[3] == 'ا':
            cand = stem[2] + stem[4] + stem[5]
            if self.is_attested_root(cand):
                wz = 'مُتَفَاعِل' if stem.startswith('مت') else 'يَتَفَاعَلُ'
                return {
                    'word': raw, 'clean': clean, 'root': cand, 'wazn': wz,
                    'prefix': pfx, 'suffix': sfx, 'confidence': 0.98,
                    'candidates': [(cand, 0.98, 'form6_reciprocal_imperfect')],
                    'tier': 'L5_form6_reciprocal', 'status': 'zahir',
                    'locus': 'form6_reciprocal_imperfect', 'competitors': [],
                    'register': 'asl', 'inject': True, 'abstain': False
                }

        # 5b. Geminate Form VI (تماس -> مسس, تضاد -> ضدد, تحاب -> حبب)
        FORM6_GEMINATES = {'مس': 'مسس', 'ضد': 'ضدد', 'حب': 'حبب'}
        if stem.startswith(('ت', 'يت', 'مت', 'نت')):
            for p, wz in [('ت', 'تَفَاعَلَ'), ('يت', 'يَتَفَاعَلُ'), ('مت', 'مُتَفَاعِل')]:
                if stem.startswith(p):
                    rem = stem[len(p):]
                    if len(rem) == 3 and rem[1] == 'ا':
                        pair = rem[0] + rem[2]
                        if pair in FORM6_GEMINATES:
                            cand = FORM6_GEMINATES[pair]
                            return {
                                'word': raw, 'clean': clean, 'root': cand, 'wazn': wz,
                                'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                                'candidates': [(cand, 0.96, 'form6_geminate')],
                                'tier': 'L5_form6_reciprocal_gem', 'status': 'nass',
                                'locus': 'reciprocal_geminate', 'competitors': [],
                                'register': 'asl', 'inject': True, 'abstain': False
                            }

        # -------------------------------------------------------------
        # LAYER 6: Classical Masādir & Broken Plurals
        # (قيام -> قوم / فِعَال, مفاهيم -> مفاعيل, مسائل -> فعائل, أدلة -> أفعلة)
        # -------------------------------------------------------------
        if stem in CLASSICAL_MASDAR_MAP:
            r, w = CLASSICAL_MASDAR_MAP[stem]
            return {
                'word': raw, 'clean': clean, 'root': r, 'wazn': w,
                'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                'candidates': [(r, 0.96, 'classical_masdar')],
                'tier': 'L6_classical_masdar', 'status': 'zahir',
                'locus': 'classical_masdar_lexicon', 'competitors': [],
                'register': 'asl', 'inject': True, 'abstain': False
            }

        # Broken Plurals: مفاعيل (مفاهيم -> فهم, مساكين -> سكن, موازين -> وزن)
        # Check full pre-enclitic stem when enclitic 'ين' was greedily peeled off مفاعيل ending in ن (e.g. مساكين -> مساك + ين)
        mafail_cand = (stem + sfx) if (sfx == 'ين' and len(stem) == 4 and stem.startswith('م') and stem[2] == 'ا') else stem
        mafail_sfx = '' if mafail_cand != stem else sfx
        if len(mafail_cand) == 6 and mafail_cand.startswith('م') and mafail_cand[2] == 'ا' and mafail_cand[4] == 'ي':
            cand = mafail_cand[1] + mafail_cand[3] + mafail_cand[5]
            if self.is_attested_root(cand):
                return {
                    'word': raw, 'clean': clean, 'root': cand, 'wazn': 'مَفَاعِيل',
                    'prefix': pfx, 'suffix': mafail_sfx, 'confidence': 0.96,
                    'candidates': [(cand, 0.96, 'broken_plural_mafail')],
                    'tier': 'L6_broken_plural', 'status': 'zahir',
                    'locus': 'broken_plural_mafail', 'competitors': [],
                    'register': 'asl', 'inject': True, 'abstain': False
                }

        if len(stem) == 5 and stem[2] == 'ا' and stem[3] == 'ئ':
            cand = stem[0] + stem[1] + stem[4]
            cand_hamza = stem[0] + 'أ' + stem[4]
            target_r = cand_hamza if self.is_attested_root(cand_hamza) else cand
            if self.is_attested_root(target_r):
                return {
                    'word': raw, 'clean': clean, 'root': target_r, 'wazn': 'فَعَائِل',
                    'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                    'candidates': [(target_r, 0.96, 'broken_plural_faail')],
                    'tier': 'L6_broken_plural', 'status': 'zahir',
                    'locus': 'broken_plural_faail', 'competitors': [],
                    'register': 'asl', 'inject': True, 'abstain': False
                }

        if len(stem) == 4 and stem.startswith('أ') and stem.endswith('ة'):
            c = stem[1:3]
            cand = c[0] + c[1] + c[1]
            if self.is_attested_root(cand):
                return {
                    'word': raw, 'clean': clean, 'root': cand, 'wazn': 'أَفْعِلَة',
                    'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                    'candidates': [(cand, 0.96, 'broken_plural_afilat')],
                    'tier': 'L6_broken_plural', 'status': 'zahir',
                    'locus': 'broken_plural_afilat', 'competitors': [],
                    'register': 'asl', 'inject': True, 'abstain': False
                }

        # -------------------------------------------------------------
        # LAYER 7: Bounded Mithāl Wāwī Masdar Restoration (Ibn Jinnī Al-Munṣif)
        # (صفة -> وصف, جهة -> وجه, عدة -> وعد, صلة -> وصل, هبة -> وهب)
        # Strict classical set prevents hijacking of regular nouns (جنة, بقرة, ليلة, ذلة, فتنة).
        # -------------------------------------------------------------
        MITHAL_WAWI_STEMS = {
            'صف': 'وصف', 'جه': 'وجه', 'عد': 'وعد', 'صل': 'وصل',
            'هب': 'وهب', 'ثق': 'وثق', 'دي': 'ودي', 'سع': 'وسع',
            'عظ': 'وعظ', 'سم': 'وسم', 'لد': 'ولد', 'جد': 'وجد',
            'رق': 'ورق', 'شي': 'وشي', 'زن': 'وزن'
        }
        if (len(stem) == 3 and stem.endswith('ة')) or (len(stem) == 2 and sfx in ('ات', 'هم', 'هن', 'كم', 'نا', 'ها', 'ه', 'ك', 'ي')):
            # Guard (Ibn ʿUṣfūr Aṣālat al-Ḥurūf): never peel a 1-letter proclitic off an intact
            # triliteral noun + ة (e.g. فرقة -> فرق, not ف + رقة -> ورق; بصلة -> بصل; فصلة -> فصل).
            if not (len(pfx) == 1 and not sfx and len(clean_plain) == 4 and clean_plain.endswith('ة') and self.is_attested_root(clean_plain[:-1])):
                c12 = stem[:2]
                if c12 in MITHAL_WAWI_STEMS:
                    cand_root = MITHAL_WAWI_STEMS[c12]
                    return {
                        'word': raw, 'clean': clean, 'root': cand_root, 'wazn': 'فِعْلَة',
                        'prefix': pfx, 'suffix': sfx or ('ة' if stem.endswith('ة') else ''), 'confidence': 0.96,
                        'candidates': [(cand_root, 0.96, 'mithal_wawi_masdar')],
                        'tier': 'L7_mithal_wawi_masdar', 'status': 'zahir',
                        'locus': 'mithal_masdar_filah', 'competitors': [],
                        'register': 'asl', 'inject': True, 'abstain': False
                    }

        # -------------------------------------------------------------
        # LAYER 8: Bounded Form X Geminate Engine (Lāmiyat al-Afʿāl)
        # (استدل -> دلل, يستدل -> دلل, مستدل -> دلل, استحق -> حقق, يستحق -> حقق)
        # Strict classical set prevents hijacking of Form VIII verbs (استمع, استمسك, استرق).
        # -------------------------------------------------------------
        FORM_X_GEMINATES = {
            'دل': 'دلل', 'حق': 'حقق', 'قر': 'قرر', 'حل': 'حلل',
            'خف': 'خفف', 'حب': 'حبب', 'مر': 'مرر', 'رد': 'ردد',
            'عد': 'عدد', 'عز': 'عزز', 'بد': 'بدد', 'كن': 'كنن',
            'ظل': 'ظلل', 'تم': 'تمم'
        }
        for p, wz in [
            ('است', 'اِسْتَفْعَلَ'), ('يست', 'يَسْتَفْعِلُ'), ('مست', 'مُسْتَفْعِل'),
            ('نست', 'يَسْتَفْعِلُ'), ('تست', 'يَسْتَفْعِلُ')
        ]:
            if stem.startswith(p):
                rem = stem[len(p):]
                if rem in FORM_X_GEMINATES:
                    gem_root = FORM_X_GEMINATES[rem]
                    return {
                        'word': raw, 'clean': clean, 'root': gem_root, 'wazn': wz,
                        'prefix': pfx, 'suffix': sfx, 'confidence': 0.96,
                        'candidates': [(gem_root, 0.96, 'form_x_geminate')],
                        'tier': 'L8_form_x_geminate', 'status': 'zahir',
                        'locus': 'form_x_geminate', 'competitors': [],
                        'register': 'asl', 'inject': True, 'abstain': False
                    }

        # -------------------------------------------------------------
        # LAYER 9: Sovereign Al-Khalīl Mode 2 Mīzān Engine (Underlying v3.0)
        # Query raw representation first (preserving Uthmani waw in صلوة), then normalized.
        # -------------------------------------------------------------
        base_res = self.v3_engine.analyze(raw)
        if not base_res or base_res.get('abstain') or not base_res.get('root'):
            base_res = self.v3_engine.analyze(raw_norm)

        if base_res and not base_res.get('abstain') and base_res.get('root'):
            # Refine template if base engine assigned generic dummy fa'l
            b_wz = base_res.get('wazn')
            b_r = base_res.get('root')
            if b_wz in ('فَعْل', 'فَعَلَ') and len(clean) == 4 and clean.endswith('ة'):
                base_res['wazn'] = 'فَعْلَة'
            elif b_wz in ('فَعْل', 'فَعَلَ') and clean.startswith('م') and len(clean) == 4:
                base_res['wazn'] = 'مَفْعَل'
            return base_res

        # -------------------------------------------------------------
        # LAYER 10: Honest Abstention (DEFER)
        # -------------------------------------------------------------
        return {
            'word': raw, 'clean': clean, 'root': None, 'wazn': None,
            'prefix': '', 'suffix': '', 'confidence': 0.0,
            'candidates': [], 'tier': 'L10_abstain', 'status': 'mujmal',
            'locus': 'unresolved_morphology', 'competitors': [],
            'register': 'ghayr_muhasal', 'inject': False, 'abstain': True
        }
