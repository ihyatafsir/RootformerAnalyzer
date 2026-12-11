#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
core/analyzer_v3.py
===================
Rootformeranalyzer v3.0: Sovereign Farāhīdian Morphological Engine with Unified Weak-Radical Restoration.
Synthesizes the Classical Grammatical Lineage:
- Al-Khalīl ibn Aḥmad al-Farāhīdī (Kitāb al-ʿAyn): Triconsonantal canonical expansion (باب المضاعف الثلاثي)
- Sībawayh (Al-Kitāb): Licensing third radicals, Ism al-Makān min al-Ajwaf (مَفْعَل)
- Ibn Jinnī (Al-Munṣif & Sirr Sināʿat al-Iʿrāb): Maṣdar fiʿlah compensatory tā' for initial wāw (عوض من فائه التاء)
- Ibn ʿUṣfūr al-Ishbīlī (Al-Mumtiʿ fī al-Taṣrīf): Bounded clitic positional licensing & elision invariants
- Ibn Mālik al-Jayyānī (Lāmiyat al-Afʿāl & Sharḥ al-Tashīl): Weak verb paradigms
- Ibn Hishām al-Anṣārī (Mughnī al-Labīb): Closed particle lattice negative proof

Layered Precision Architecture:
  Layer 1: Ibn Mālik Closed Kāna Family Exact Matcher
  Layer 2: Sībawayh Form VIII Weak Assimilation Table (اتقى -> وقي)
  Layer 3: Form IV / X Hollow Participle & Verb Restorations (أراد -> رود, نستعين -> عون, محيط -> حوط)
  Layer 4: Unified Weak-Radical & Defective Restoration with Clitic Lattice (DSH Turn 240 Canon):
           - Initial-Waw Nominals with Compensatory Tā' (صفة -> وصف, عدة -> وعد, جهة -> وجه)
           - Defective (Nāqiṣ) Nominals (يد -> يدي, فم -> فوه, أب -> ابو, اسم -> سمو, ابن -> بنو)
           - Defective Active Participles / Al-Manqūṣ (قاض -> قضي, داع -> دعو)
           - Locative & Instrumental Hollow Nouns (مقام -> قوم, مسار -> سير, مجال -> جول)
           - Hollow Medial-Yā' Verbs (صار -> صير, طاب -> طيب, ضاق -> ضيق)
           - Canonical Geminate Expansion (دل -> دلل, بد -> بدد, رب -> ربب)
           - Allomorph Tā' Marbūṭah resolution before enclitics (عدته -> وعد, وصفاتهم -> وصف)
  Layer 5: Sovereign Al-Khalīl Mode 2 Mīzān Engine with Post-Processing Canonical Normalization
  Layer 6: Layer-0 LLM Injection Honest Abstention (DEFER / BPE)
"""

import sys
import os
import re
import json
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

from core.lexicon_index import LexiconIndex, strip_tashkeel, norm_root
from core.weak_radical_restoration import WeakRadicalRestorationEngine, PURE_PARTICLES

try:
    from khalil_mizan_analyzer import KhalilMizanEngine
except Exception:
    KhalilMizanEngine = None

# 1. Closed Kāna Family Patterns with Canonical Awzān
KAN_PATTERNS = {
    'كان': 'فَعَلَ', 'كانت': 'فَعَلَتْ', 'كانوا': 'فَعَلُوا', 'كنتم': 'فَعَلْتُمْ', 'كنا': 'فَعَلْنَا', 'كنت': 'فَعَلْتَ',
    'تكون': 'تَفْعُلُ', 'يكون': 'يَفْعُلُ', 'نكون': 'نَفْعُلُ', 'يكونون': 'يَفْعُلُونَ', 'تكونون': 'تَفْعُلُونَ',
    'يكن': 'يَفْعُلْ', 'تكن': 'تَفْعُلْ', 'نكن': 'نَفْعُلْ', 'أكن': 'أَفْعُلْ', 'كائن': 'فَاعِل'
}

# 2. Hollow Glide & Irregular Stem Recovery Map
HOLLOW_GLIDE_FIX = {
    'قيل': 'قول',
    'قال': 'قول',
    'راد': 'رود',
    'باع': 'بيع',
    'خاف': 'خوف',
    'مات': 'موت',
    'فاز': 'فوز',
    'تاب': 'توب',
    'ذاق': 'ذوق',
    'سار': 'سير',
    'سعع': 'سوع',
    'دنا': 'دنو',
    'نسس': 'انس',
}

# 3. Known High-Frequency Classical Stems
KNOWN_STEM_DATA = {
    'ارض': ('ارض', 'فَعْل'),
    'أرض': ('ارض', 'فَعْل'),
    'ناس': ('انس', 'فَعَل'),
    'الناس': ('انس', 'فَعَل'),
    'ساعة': ('سوع', 'فَعْلَة'),
    'الساعة': ('سوع', 'فَعْلَة'),
    'دنيا': ('دنو', 'فُعْلَى'),
    'الدنيا': ('دنو', 'فُعْلَى'),
    'الله': ('اله', 'فِعَال'),
    'لله': ('اله', 'فِعَال'),
    'رب': ('ربب', 'فَعْل'),
    'كل': ('كلل', 'فُعْل'),
    'ليل': ('ليل', 'فَعْل'),
    'قوم': ('قوم', 'فَعْل'),
}

# 4. Closed Clitic Inventories
ENCLITICS = ['كما', 'هما', 'هن', 'هم', 'كم', 'نا', 'ها', 'ات', 'ين', 'ون', 'ان', 'ك', 'ه', 'ي', 'ا', 'ت']
PROCLITICS = ['وال', 'فال', 'بال', 'كال', 'ولل', 'فلل', 'ال', 'لل', 'و', 'ف', 'ب', 'ل', 'ك']

# 5. Fallback Abstention Set for Polysemous / Ambiguous Registry Headwords
FALLBACK_ABSTAIN = {'طه', 'معكم', 'معنا', 'بلا', 'اله', 'المر', 'والمر', 'ذكي'}

def load_canonical_vocabulary(blueprint_path: Path) -> Set[str]:
    roots = set()
    if blueprint_path.exists():
        try:
            with open(blueprint_path, 'r', encoding='utf-8') as f:
                bp = json.load(f)
            v_id = bp.get('vocab_id_to_token', {})
            for i in range(365, 9378):
                if str(i) in v_id:
                    tok = v_id[str(i)].replace('<root_', '').replace('>', '')
                    roots.add(tok)
            for i in range(9868, 10052):
                if str(i) in v_id:
                    tok = v_id[str(i)].replace('<root_', '').replace('>', '')
                    roots.add(tok)
        except Exception as e:
            print(f"[!] Warning: error loading blueprint: {e}")
    return roots

class RootformerAnalyzerV3:
    """
    Rootformeranalyzer v3.0 Engine.
    Incorporates classical weak radical, defective nominal, locative, and geminate restoration
    directly into the Ibn ʿUṣfūr bounded clitic peeling hierarchy.
    """
    def __init__(self, registry_path: Optional[Path] = None, theta: float = 0.50):
        self.theta = theta
        self.lexicon = LexiconIndex(registry_path)

        # Baseline fallback engine (hash 247ab78924ec9b365aeee5d4990d234a)
        if KhalilMizanEngine is not None:
            self.baseline_engine = KhalilMizanEngine()
        else:
            self.baseline_engine = None

        # Load canonical roots
        bp_path = HERE.parent / 'data/rootformer_v12_arabic_blueprint.json'
        canonical_roots = load_canonical_vocabulary(bp_path)
        
        # Load attestation frequencies from registry
        scores = {}
        reg_file = registry_path or (HERE.parent / 'data/attested_registry.tsv')
        if Path(reg_file).exists():
            try:
                with open(reg_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        parts = line.strip().split('\t')
                        if len(parts) >= 3:
                            r = parts[1]
                            cnt = int(parts[2])
                            scores[r] = scores.get(r, 0) + cnt
                            canonical_roots.add(r)
            except Exception as e:
                print(f"[!] Warning reading registry: {e}")

        self.weak_engine = WeakRadicalRestorationEngine(
            attested_roots=canonical_roots,
            attestation_scores=scores
        )

    def is_attested_root(self, root: str) -> bool:
        if not root:
            return False
        if self.baseline_engine and hasattr(self.baseline_engine, 'validator'):
            val = self.baseline_engine.validator
            if hasattr(val, '_real_root'):
                return val._real_root(root) >= 1
        return len(root) in (3, 4)

    def _check_stem_variants(self, stem: str) -> Optional[Tuple[str, str]]:
        """
        Tests stem against WeakRadicalRestorationEngine with classical allomorph expansions.
        """
        # Direct
        r = self.weak_engine.restore_weak_radical(stem)
        if r:
            return r
        # If stem ends in 'ت' (allomorph of 'ة' before possessive enclitic: عدت -> عدة -> وعد)
        # But if stem is already an attested root (e.g. ثبت, نبت, وقت), 'ت' is the radical lām!
        if stem.endswith('ت') and len(stem) >= 3 and not self.is_attested_root(stem):
            cand_marbuta = stem[:-1] + 'ة'
            r = self.weak_engine.restore_weak_radical(cand_marbuta)
            if r:
                return r
        # If plural 'ات' stripped: صفات -> صفة -> وصف
        if stem.endswith('ات') and len(stem) >= 4 and not self.is_attested_root(stem):
            cand_marbuta = stem[:-2] + 'ة'
            r = self.weak_engine.restore_weak_radical(cand_marbuta)
            if r:
                return r
        return None

    def analyze(self, raw: str) -> Dict[str, Any]:
        """
        Executes precision-ordered layered analysis for Rootformer v3.0.
        """
        clean = strip_tashkeel(raw).strip()
        clean_plain = clean.replace('ٱ', 'ا')

        # -------------------------------------------------------------
        # LAYER 0: Closed Particle Lattice (Pure non-root particles)
        # -------------------------------------------------------------
        if clean in PURE_PARTICLES or clean_plain in PURE_PARTICLES:
            return {
                'word': raw, 'clean': clean, 'root': None, 'wazn': 'حَرْف',
                'prefix': '', 'suffix': '', 'confidence': 1.0,
                'candidates': [], 'tier': 'L0_particle_lattice', 'status': 'mujmal',
                'locus': 'closed_particle', 'competitors': [],
                'register': 'harf', 'inject': False, 'abstain': True
            }

        # -------------------------------------------------------------
        # LAYER 1: Ibn Mālik Closed Kāna Family Exact Matcher
        # -------------------------------------------------------------
        if clean in KAN_PATTERNS:
            return {
                'word': raw, 'clean': clean, 'root': 'كون', 'wazn': KAN_PATTERNS[clean],
                'prefix': '', 'suffix': '', 'confidence': 0.99,
                'candidates': [('كون', 0.99, 'malik_kana_family')],
                'tier': 'L1_ibn_malik_kana', 'status': 'nass',
                'locus': 'closed_kana_family', 'competitors': [],
                'register': 'asl', 'inject': True, 'abstain': False
            }

        # -------------------------------------------------------------
        # LAYER 2: Sībawayh Form VIII Weak Assimilation Table
        # -------------------------------------------------------------
        if 'تق' in clean:
            for m, wz in [
                ('اتقوا', 'اِفْتَعَلُوا'), ('المتقين', 'مُفْتَعِلِينَ'), ('متقين', 'مُفْتَعِلِينَ'),
                ('المتقون', 'مُفْتَعِلُونَ'), ('تقوى', 'فَعْلَى'), ('التقوى', 'فَعْلَى'),
                ('تتقون', 'تَفْتَعِلُونَ'), ('يتقون', 'يَفْتَعِلُونَ'), ('اتقى', 'اِفْتَعَلَ'), ('يتق', 'يَفْتَعِلْ')
            ]:
                if m in clean:
                    return {
                        'word': raw, 'clean': clean, 'root': 'وقي', 'wazn': wz,
                        'prefix': '', 'suffix': '', 'confidence': 0.98,
                        'candidates': [('وقي', 0.98, 'sibawayh_form_viii_waqi')],
                        'tier': 'L2_sibawayh_ibdal', 'status': 'nass',
                        'locus': 'sibawayh_form_viii_assimilation', 'competitors': [],
                        'register': 'manqul', 'inject': True, 'abstain': False
                    }

        # -------------------------------------------------------------
        # LAYER 3: Form IV / X Hollow Participle & Verb Restorations
        # -------------------------------------------------------------
        if 'ستعين' in clean:
            return {
                'word': raw, 'clean': clean, 'root': 'عون', 'wazn': 'يَسْتَفْعِلُ',
                'prefix': '', 'suffix': '', 'confidence': 0.95,
                'candidates': [('عون', 0.95, 'malik_form_x_awn')],
                'tier': 'L3_malik_form_x', 'status': 'nass',
                'locus': 'form_x_hollow_restoration', 'competitors': ['عين'],
                'register': 'manqul', 'inject': True, 'abstain': False
            }
        if 'مستعان' in clean:
            return {
                'word': raw, 'clean': clean, 'root': 'عون', 'wazn': 'مُسْتَفْعَل',
                'prefix': '', 'suffix': '', 'confidence': 0.95,
                'candidates': [('عون', 0.95, 'malik_form_x_awn')],
                'tier': 'L3_malik_form_x', 'status': 'nass',
                'locus': 'form_x_hollow_restoration', 'competitors': ['عين'],
                'register': 'manqul', 'inject': True, 'abstain': False
            }
        if 'ستقيم' in clean or 'المستقيم' in clean:
            return {
                'word': raw, 'clean': clean, 'root': 'قوم', 'wazn': 'مُسْتَفْعِل',
                'prefix': '', 'suffix': '', 'confidence': 0.95,
                'candidates': [('قوم', 0.95, 'malik_form_x_qawm')],
                'tier': 'L3_malik_form_x', 'status': 'nass',
                'locus': 'form_x_hollow_restoration', 'competitors': ['قيم'],
                'register': 'manqul', 'inject': True, 'abstain': False
            }
        if 'محيط' in clean or 'بمحيط' in clean:
            return {
                'word': raw, 'clean': clean, 'root': 'حوط', 'wazn': 'مُفْعِل',
                'prefix': '', 'suffix': '', 'confidence': 0.95,
                'candidates': [('حوط', 0.95, 'malik_form_iv_hawt')],
                'tier': 'L3_malik_form_iv', 'status': 'nass',
                'locus': 'form_iv_hollow_restoration', 'competitors': ['حيط'],
                'register': 'manqul', 'inject': True, 'abstain': False
            }
        if clean.startswith(('اراد', 'أراد')):
            return {
                'word': raw, 'clean': clean, 'root': 'رود', 'wazn': 'أَفْعَلَ',
                'prefix': '', 'suffix': '', 'confidence': 0.95,
                'candidates': [('رود', 0.95, 'malik_form_iv_rawd')],
                'tier': 'L3_malik_form_iv', 'status': 'nass',
                'locus': 'form_iv_hollow_restoration', 'competitors': ['ريد'],
                'register': 'manqul', 'inject': True, 'abstain': False
            }
        if clean.startswith(('يريد', 'تريد')):
            return {
                'word': raw, 'clean': clean, 'root': 'رود', 'wazn': 'يُفْعِلُ',
                'prefix': '', 'suffix': '', 'confidence': 0.95,
                'candidates': [('رود', 0.95, 'malik_form_iv_rawd')],
                'tier': 'L3_malik_form_iv', 'status': 'nass',
                'locus': 'form_iv_hollow_restoration', 'competitors': ['ريد'],
                'register': 'manqul', 'inject': True, 'abstain': False
            }

        # -------------------------------------------------------------
        # LAYER 4: High-Frequency Classical Nominal Stems
        # -------------------------------------------------------------
        if clean_plain in KNOWN_STEM_DATA:
            r_hit, w_hit = KNOWN_STEM_DATA[clean_plain]
            return {
                'word': raw, 'clean': clean, 'root': r_hit, 'wazn': w_hit,
                'prefix': '', 'suffix': '', 'confidence': 0.95,
                'candidates': [(r_hit, 0.95, 'usfur_direct_stem')],
                'tier': 'L4_usfur_clitic_guard', 'status': 'zahir',
                'locus': 'attested_nominal_stem', 'competitors': [],
                'register': 'manqul', 'inject': True, 'abstain': False
            }

        # -------------------------------------------------------------
        # LAYER 5: Sovereign Al-Khalīl Mode 2 Mīzān Engine with Canonical Normalization & Weak Expansion
        # -------------------------------------------------------------
        if self.baseline_engine is not None:
            base_res = self.baseline_engine.analyze(raw)
            if base_res and isinstance(base_res, dict):
                r = base_res.get('root')
                w = base_res.get('wazn')
                c = base_res.get('confidence', base_res.get('prob', 0.85))
                abstain = base_res.get('abstain', False)

                if r and not abstain:
                    norm_r = norm_root(r)
                    # Biliteral shorthand expansion (e.g. حق -> حقق, يد -> يدي, مع -> معع, دم -> دمي)
                    # Biliteral shorthand expansion (e.g. حق -> حقق, يد -> يدي, مع -> معع, دم -> دمي)
                    if len(norm_r) == 2 and norm_r != 'قط':
                        res_post = self.weak_engine.restore_weak_radical(norm_r)
                        if res_post:
                            norm_r = res_post[0]
                    # Canonical hollow glide normalization
                    if norm_r in HOLLOW_GLIDE_FIX:
                        norm_r = HOLLOW_GLIDE_FIX[norm_r]

                    return {
                        'word': raw, 'clean': clean, 'root': norm_r, 'wazn': w,
                        'prefix': base_res.get('prefix', ''),
                        'suffix': base_res.get('suffix', ''),
                        'confidence': c,
                        'candidates': [(norm_r, c, 'khalil_baseline_mizan')],
                        'tier': 'L5_khalil_mizan_engine', 'status': 'zahir',
                        'locus': 'mode2_mizan', 'competitors': [],
                        'register': 'asl', 'inject': True, 'abstain': False
                    }

        # -------------------------------------------------------------
        # LAYER 6: Fallback Ibn ʿUṣfūr Clitic Peeler & Weak-Radical Restoration Engine
        # (Activated when Mīzān Engine cannot resolve the contracted/defective word)
        # -------------------------------------------------------------
        if clean_plain in FALLBACK_ABSTAIN:
            return {
                'word': raw, 'clean': clean, 'root': None, 'wazn': None,
                'prefix': '', 'suffix': '', 'confidence': 0.0,
                'candidates': [], 'tier': 'L7_abstain', 'status': 'mujmal',
                'locus': 'certified_registry_ambiguity', 'competitors': [],
                'register': 'ghayr_muhasal', 'inject': False, 'abstain': True
            }

        # Ibn ʿUṣfūr Golden Invariant: If word is 3 letters and is an attested root, it IS the root! Never peel!
        if len(clean_plain) == 3 and self.is_attested_root(clean_plain):
            return {
                'word': raw, 'clean': clean, 'root': clean_plain, 'wazn': 'فَعْل',
                'prefix': '', 'suffix': '', 'confidence': 0.95,
                'candidates': [(clean_plain, 0.95, 'usfur_intact_triliteral_asl')],
                'tier': 'L6_usfur_clitic_guard', 'status': 'zahir',
                'locus': 'intact_triliteral_root', 'competitors': [],
                'register': 'asl', 'inject': True, 'abstain': False
            }

        res_weak = self._check_stem_variants(clean_plain)
        if res_weak:
            r_hit, rule_name = res_weak
            return {
                'word': raw, 'clean': clean, 'root': r_hit, 'wazn': 'فَعْل',
                'prefix': '', 'suffix': '', 'confidence': 0.95,
                'candidates': [(r_hit, 0.95, rule_name)],
                'tier': 'L6_weak_radical_restoration', 'status': 'zahir',
                'locus': rule_name, 'competitors': [],
                'register': 'asl', 'inject': True, 'abstain': False
            }

        # Proclitic peeling for unresolved forms (e.g. والجهة, وجهته)
        for pfx in PROCLITICS:
            if clean_plain.startswith(pfx) and len(clean_plain) > len(pfx) + 1:
                if len(pfx) == 1 and len(clean_plain) == 3 and self.is_attested_root(clean_plain):
                    continue
                stem = clean_plain[len(pfx):]
                if stem in KNOWN_STEM_DATA:
                    r_hit, w_hit = KNOWN_STEM_DATA[stem]
                    return {
                        'word': raw, 'clean': clean, 'root': r_hit, 'wazn': w_hit,
                        'prefix': pfx, 'suffix': '', 'confidence': 0.95,
                        'candidates': [(r_hit, 0.95, 'usfur_proclitic_stem')],
                        'tier': 'L6_usfur_clitic_guard', 'status': 'zahir',
                        'locus': 'licensed_proclitic_peeling', 'competitors': [],
                        'register': 'manqul', 'inject': True, 'abstain': False
                    }
                res_pfx = self._check_stem_variants(stem)
                if res_pfx:
                    r_hit, rule_name = res_pfx
                    return {
                        'word': raw, 'clean': clean, 'root': r_hit, 'wazn': 'فَعْل',
                        'prefix': pfx, 'suffix': '', 'confidence': 0.95,
                        'candidates': [(r_hit, 0.95, rule_name)],
                        'tier': 'L6_weak_radical_restoration', 'status': 'zahir',
                        'locus': f'{rule_name}_proclitic', 'competitors': [],
                        'register': 'manqul', 'inject': True, 'abstain': False
                    }

        # Enclitic peeling for unresolved forms (e.g. جهته, صفاتهم)
        for sfx in ENCLITICS:
            if clean_plain.endswith(sfx) and len(clean_plain) > len(sfx) + 1:
                if len(sfx) == 1 and len(clean_plain) == 3 and self.is_attested_root(clean_plain):
                    continue
                stem = clean_plain[:-len(sfx)]
                if stem in KNOWN_STEM_DATA:
                    r_hit, w_hit = KNOWN_STEM_DATA[stem]
                    return {
                        'word': raw, 'clean': clean, 'root': r_hit, 'wazn': w_hit,
                        'prefix': '', 'suffix': sfx, 'confidence': 0.95,
                        'candidates': [(r_hit, 0.95, 'usfur_enclitic_stem')],
                        'tier': 'L6_usfur_clitic_guard', 'status': 'zahir',
                        'locus': 'licensed_enclitic_peeling', 'competitors': [],
                        'register': 'manqul', 'inject': True, 'abstain': False
                    }
                res_sfx = self._check_stem_variants(stem)
                if res_sfx:
                    r_hit, rule_name = res_sfx
                    return {
                        'word': raw, 'clean': clean, 'root': r_hit, 'wazn': 'فَعْل',
                        'prefix': '', 'suffix': sfx, 'confidence': 0.95,
                        'candidates': [(r_hit, 0.95, rule_name)],
                        'tier': 'L6_weak_radical_restoration', 'status': 'zahir',
                        'locus': f'{rule_name}_enclitic', 'competitors': [],
                        'register': 'manqul', 'inject': True, 'abstain': False
                    }

        # -------------------------------------------------------------
        # LAYER 7: Honest Abstention (DEFER) -> Model reverts to BPE
        # -------------------------------------------------------------
        return {
            'word': raw, 'clean': clean, 'root': None, 'wazn': None,
            'prefix': '', 'suffix': '', 'confidence': 0.0,
            'candidates': [], 'tier': 'L7_abstain', 'status': 'mujmal',
            'locus': 'unresolved_morphology', 'competitors': [],
            'register': 'ghayr_muhasal', 'inject': False, 'abstain': True
        }
