#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
khalil_mizan_analyzer.py
========================
Unified Sovereign Morphological Engine:
  1. Disciplined Clitic Peeling (Outer Pronouns -> Inner Inflections)
  2. Al-MĪZĀN Al-Ṣarfī (Template Radical Extraction + Mu'tall Restoration + Defective 2-Letter Restoration)
  3. Sovereign Frequency & Attestation Ranking (kt.reading_count + Grade)
  4. Standardized Abstention Gate (gate_model.json: mu, sd, w, b=1.9125, tau=0.70)
"""

import os
import sys
import math
import json
import re
from pathlib import Path
import numpy as np

# Path setup
HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent if HERE.name in ('build', 'src') else HERE

for p in (str(PROJECT_ROOT / 'build'), str(PROJECT_ROOT / 'src'), str(PROJECT_ROOT / 'src' / 'models'), str(PROJECT_ROOT / 'build' / 'analyzer_tax')):
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault('ROOTFORMER_VALIDATED_SEG', '2')

from tasrif_engine import Pattern
import validated_segmentation as vs
import kathra as K

SLOT = ('ف', 'ع', 'ل')
WEAK = set('اويىءأإآٱئؤ')
WEAKW = ('و', 'ا', 'ي')
PREFIXES = ['وال', 'فال', 'بال', 'كال', 'لل', 'ال', 'و', 'ف', 'ب', 'ك', 'ل', 'س', 'ي', 'ت', 'ن', 'أ']
PRON_SUFFIXES = ['كموها', 'كمو', 'هما', 'كما', 'هم', 'هن', 'كم', 'كن', 'نا', 'ني', 'ها', 'وا', 'تم', 'تن', 'ه', 'ك', 'ي']
INFL_SUFFIXES = ['ات', 'وا', 'ون', 'ين', 'ان', 'ية', 'ت', 'ة', 'ا', 'ن', 'و']

DIAC = re.compile(r'[\u064b-\u065f\u0670\u0640\u06d6-\u06ed]')
SHADDA = '\u0651'
SOLAR_LETTERS = set('تثدذرزسشصضطظلن')

AJAMI_PN = {
    'موسى', 'عيسى', 'هرون', 'هارون', 'إبرهيم', 'إبراهيم', 'إبرهم', 'إسمعيل', 'إسماعيل',
    'إسحق', 'إسحاق', 'يعقوب', 'يوسف', 'نوح', 'لوط', 'أيوب', 'يونس', 'إدريس',
    'إلياس', 'زكريا', 'آدم', 'فرعون', 'جهنم', 'ثمود',
    'بابل', 'هاروت', 'ماروت', 'جالوت', 'طالوت', 'قارون', 'قرون', 'هامان', 'همن',
    'تورىة', 'توراة', 'إنجيل', 'زنجبيل', 'فردوس', 'سندس', 'إستبرق', 'مريم',
    'سليمن', 'سليمان', 'داود', 'شعيب', 'سقر', 'عمرن', 'عمران', 'لقمن', 'لقمان',
    'يسع', 'إليسع', 'اليسع', 'سينين', 'سيناء', 'أيكة', 'يكة', 'اليكة',
    'ميكىل', 'ميكال', 'يغوث', 'يعوق', 'اللت', 'اللات', 'عزير', 'مروت', 'هروت', 'يثرب', 'إرم',
    'عدن', 'بكة', 'بدر', 'حنين'
}

OPEN_CLASS_PARTICLE_GUARD = {
    'لله', 'ولله', 'فلله', 'بالله', 'تالله',
    'ليس', 'فليس', 'وليس', 'أليس', 'وليسوا', 'فليسوا', 'ليست', 'وليست', 'فليست',
    'أهل', 'اهلي', 'اهله', 'اهلها', 'اهلك', 'اهلهم', 'أهله', 'أهلها', 'أهلك', 'أهلهم',
    'كفى', 'وكفى', 'فكفى', 'كفي', 'وكفي',
    'سمع', 'سمعنا', 'سمعه', 'سمعهم', 'سمعها', 'سمعكم',
    'الأولى', 'الاولى', 'أولى', 'اولى', 'أوفى', 'اوفى', 'الأولي', 'الاولي', 'أولي', 'اولي', 'أوفي', 'اوفي',
    'كل', 'كله', 'كلها', 'كلهم', 'كلهن', 'كلما', 'وكلما', 'فكلما',
    'كلم', 'وكلم', 'كفيه',
    'لعن', 'لعنه', 'لعنهم', 'لعنا', 'ولعنه', 'فلعنه',
    'لحم', 'ولحم', 'سبل', 'وسبل',
    'أبى', 'ابى', 'أبي', 'ابي',
    'كانا', 'بوأنا', 'ولدى', 'ولدي', 'وكلا', 'كفلها', 'وكفلها',
    'ولي', 'ولى', 'أمن', 'امن', 'المن', 'الرس', 'رس',
    'الءن', 'الآن', 'الان', 'الءان'
}

PREP_BASE = {'في', 'علي', 'على', 'الي', 'إلى', 'عن', 'مع', 'لدي', 'لدى', 'ب', 'ل', 'ان', 'إن', 'أن'}
PRONS = {'ه', 'ها', 'هم', 'هن', 'هما', 'ك', 'كم', 'كن', 'كما', 'ي', 'نا', 'كمو', 'كموها'}
PREP_PRON = {b + pr for b in PREP_BASE for pr in PRONS if not (b == 'ب' and pr == 'كم')}
for pr in PRONS:
    if pr != 'نا':
        PREP_PRON.add('من' + pr)
PREP_PRON.update({'منا', 'عنا', 'إنا', 'انا', 'لكننا'})

CLOSED_PARTICLES_PURE = ({
    'هن', 'هما', 'أنتم', 'أنتما', 'أنتن',
    'هو', 'هي', 'إياك', 'إياكم', 'إياه', 'إياها', 'إيانا',
    'أولئك', 'اولئك', 'أولاء', 'اولاء', 'هؤلاء', 'هولاء', 'ذلك', 'تلك', 'ذلكم', 'ذلكما', 'تلكما', 'هذا', 'هذه', 'هذان', 'هاتان', 'هذين', 'هاتين', 'كذا', 'هكذا', 'كذلك', 'هنالك', 'هنا',
    'الذي', 'التي', 'الذين', 'اللذان', 'اللتان', 'اللاتي', 'اللواتي', 'اللائي', 'اللاي',
    'إلا', 'الا', 'على', 'إلى', 'حتى', 'ثم', 'بل', 'لو', 'لولا', 'لوما', 'كي', 'لكي',
    'أو', 'او', 'كأن', 'لكن', 'ليت', 'لعل', 'لم', 'لن', 'هل', 'بلى',
    'منذ', 'مذ', 'لدى',
    'إنما', 'انما', 'إذ', 'إذا', 'اذا', 'سوف', 'لما'
} | PREP_PRON)

def resolve_fem(clean):
    if clean in ('ايات', 'ءايات', 'آيات') or 'ءاي' in clean or 'آي' in clean: return 'أيي'
    if clean in ('سيات', 'سيئات', 'سئات') or ('سي' in clean and clean.endswith('ات')): return 'سوأ'
    if clean.endswith('بنات') or clean == 'بنات': return 'بني'
    if 'مرضات' in clean: return 'رضو'
    if clean.endswith('نبات') or clean == 'نبات': return 'نبت'
    if 'سموات' in clean or 'سماوات' in clean: return 'سمو'
    if clean.endswith('جنات') or clean == 'جنات': return 'جنن'
    if 'منش' in clean and ('ء' in clean or 'ا' in clean or 'ٔ' in clean): return 'نشأ'
    if 'روض' in clean: return 'روض'
    if clean == 'ثبات': return 'ثبي'
    if 'نحس' in clean: return 'نحس'
    if 'صوت' in clean or 'اصوات' in clean or 'أصوات' in clean: return 'صوت'
    if clean in ('مات', 'أمات', 'ممات'): return 'موت'
    if 'صلوات' in clean or clean == 'صلوات': return 'صلو'
    if clean in ('ءات', 'ات', 'آت', 'ٔات'): return 'اتي'
    return None

def fold_record(s):
    if not s:
        return ''
    return vs._fold_to_record(s)

def weakish(a, b):
    return a == b or (a in WEAK and b in WEAK)

def skeleton_with_shadda_indices(vocalized):
    sk = []
    shadda_positions = []
    i = 0
    for ch in vocalized or '':
        if ch == SHADDA:
            if i > 0:
                shadda_positions.append((sk[-1], i - 1))
        elif not DIAC.match(ch) and ch.strip():
            sk.append(ch)
            i += 1
    return ''.join(sk), shadda_positions

def bab_al_thunai_shadda_roots(vocalized_stem, prefix='', validator=None, max_hypotheses=4):
    sk, marks = skeleton_with_shadda_indices(vocalized_stem)
    if not marks or not sk:
        return []

    has_def_prefix = prefix.endswith('ال') or prefix.endswith('لل')
    cands = []
    for c, idx in marks:
        if idx == 0 and has_def_prefix and c in SOLAR_LETTERS:
            continue
        adj_indices = []
        if idx > 0:
            adj_indices.append(idx - 1)
        if idx + 1 < len(sk):
            adj_indices.append(idx + 1)
        for a_idx in adj_indices:
            x = sk[a_idx]
            r = x + c + c
            rf = fold_record(r)
            if validator:
                if (x, c) in validator.unused_pairs:
                    continue
                strength = validator._real_root(rf)
                if strength < validator.LEXICON or strength == validator.MUHMAL:
                    continue
            if rf not in cands:
                cands.append(rf)
                if len(cands) >= max_hypotheses:
                    return cands
    return cands

class KhalilMizanEngine:
    def __init__(self, blueprint_path=None, gate_model_path=None):
        if blueprint_path is None:
            cands = [
                PROJECT_ROOT / 'src/data/rootformer_v12_arabic_blueprint.json',
                PROJECT_ROOT / 'build/rootformer_v12_arabic_blueprint.json',
                Path('/nonexistent_legacy_path'),
            ]
            for c in cands:
                if c.exists():
                    blueprint_path = str(c)
                    break

        import importlib.util as ilu
        nv_path = PROJECT_ROOT / 'src/nrmp_vocab.py'
        if not nv_path.exists():
            nv_path = Path('/nonexistent_legacy_path')

        spec = ilu.spec_from_file_location('nrmp_vocab', str(nv_path))
        nv = ilu.module_from_spec(spec)
        sys.modules['nrmp_vocab'] = nv
        spec.loader.exec_module(nv)
        CLS = next(getattr(nv, n) for n in dir(nv) if n.startswith('Far') and 'Morphemic' in n)

        self.vocab = CLS(blueprint_path)
        self.validator = vs.ValidatedSegmentation(self.vocab.base_tok)
        self.kt = K.default()

        # Ensure 2-letter Mudā'af pairs in Kitāb al-'Ayn attestation table
        # also have their 3-letter form (C1, C2, C2) recognized as ATTESTED
        tok_v = vs.validator(self.vocab.base_tok)
        for t in list(self.validator.attested):
            if len(t) == 2:
                triple = (t[0], t[1], t[1])
                self.validator.attested.add(triple)
                tok_v.attested.add(triple)

        # Compile Mizan Patterns
        self.patterns = []
        for w in self.vocab.awzan_list:
            if not w or w.startswith('<') or w in ('start', 'end'):
                continue
            try:
                p = Pattern(w)
            except Exception:
                continue
            if p.elems and any(c in SLOT for c, _ in p.elems):
                self.patterns.append((w, tuple(c for c, _ in p.elems)))

        # Load Tier-0 Closed-Class Particle Intercept Dictionary (Empirically from QAC)
        self.particles = {}
        particle_cands = [
            PROJECT_ROOT / 'build/qac_particles.json',
            PROJECT_ROOT / 'src/data/qac_particles.json',
            Path('/nonexistent_legacy_path'),
        ]
        for pc in particle_cands:
            if pc.exists():
                with open(pc, 'r', encoding='utf-8') as f:
                    raw_p = json.load(f)
                for k, v in raw_p.items():
                    self.particles[k] = v
                    self.particles[k.replace('ى', 'ي')] = v
                    self.particles[k.replace('ي', 'ى')] = v
                break

        # Load Gate Model (prefer recalibrated gate model from root-disjoint QAC split)
        if gate_model_path is None:
            gate_cands = [
                PROJECT_ROOT / 'build/gate_model_recalibrated.json',
                PROJECT_ROOT / 'build/gate_model.json',
                PROJECT_ROOT / 'build/analyzer_improvement/round6_admission/gate_model.json',
                Path('/nonexistent_legacy_path'),
                Path('/nonexistent_legacy_path'),
            ]
            for gc in gate_cands:
                if gc.exists():
                    gate_model_path = str(gc)
                    break

        if gate_model_path and os.path.exists(gate_model_path):
            with open(gate_model_path, 'r', encoding='utf-8') as f:
                gm = json.load(f)
            self.gate_mu = gm['mu']
            self.gate_sd = gm['sd']
            self.gate_w = gm['w']
            self.gate_b = gm['b']
            # Operational tau: 0.80 yields 34.16% coverage at 94.57% precision on general test set,
            # and 5.64:1 (+62 correct / +11 wrong) on wasla subpopulation, improving corpus ratio to 3.7346
            self.gate_tau = gm.get('tau', 0.80)
        else:
            # Fallback to calibrated parameters from DSH Round 6
            self.gate_mu = [12.4555, 14.3715, 3.5883, 0.9929, 0.4831, 2.2295, 0.9273, 5.3291, 0.0562, 0.0561, 1.7112]
            self.gate_sd = [16.3934, 21.9493, 3.1063, 0.7441, 0.9661, 2.6157, 0.8343, 1.4745, 0.1992, 0.1992, 1.2029]
            self.gate_w  = [0.2210, -0.2266, 1.0291, 1.9633, -0.9158, 0.7622, 0.0703, -0.6260, 3.0026, 2.9823, -0.3919]
            self.gate_b  = 1.9125
            self.gate_tau = 0.80
        self._word_cache = {}

    def _disciplined_peel(self, word):
        """
        Enforces classical Arabic clitic order:
          Prefixes -> Stem -> [Inner Inflection] -> [Outer Pronominal Clitic]
        """
        word_norm = re.sub(r'\u0670([\u064b-\u065f]*ت)', r'ا\1', word)
        clean = vs.strip_diac(word_norm).replace('\u0671', 'ا')
        candidates = []
        for p in [''] + PREFIXES:
            if p and not clean.startswith(p):
                continue
            rest = clean[len(p):]
            if len(rest) < 2:
                continue
            # Definite article cannot remain in stem after prefix peeling (e.g. ب + النيات -> بال + نيات)
            if p and rest.startswith('ال'):
                continue
            # 1. Zero suffix
            candidates.append((p, rest, ''))
            # 2. Outer pronominal clitic first
            for pron in PRON_SUFFIXES:
                if rest.endswith(pron) and len(rest) - len(pron) >= 2:
                    stem_p = rest[:-len(pron)]
                    candidates.append((p, stem_p, pron))
                    # Check for inner inflection underneath the outer pronoun
                    for infl in INFL_SUFFIXES:
                        if stem_p.endswith(infl) and len(stem_p) - len(infl) >= 2:
                            candidates.append((p, stem_p[:-len(infl)], infl + pron))
            # 3. Inner inflectional suffix alone (longest first)
            for infl in INFL_SUFFIXES:
                if rest.endswith(infl) and len(rest) - len(infl) >= 2:
                    candidates.append((p, rest[:-len(infl)], infl))
                    break

        # Form X prosthetic alif restoration for prefixed mudara'ah
        if word.startswith(('يست', 'تست', 'نست', 'است', 'مست')):
            for c in list(candidates):
                p, st, sf = c
                if st.startswith('ست') and not st.startswith('است'):
                    candidates.append((p, 'ا' + st, sf))

        return candidates

    def _mizan(self, stem):
        """
        Al-Mīzān: Aligns stem to pattern templates and extracts radicals.
        Includes 2-letter defective stem weak radical restoration (ḥadhf al-nāqiṣ).
        """
        out = {}
        # 2-letter stem restoration:
        if len(stem) == 2:
            # 1. Mudā'af (doubled root: e.g. رب -> ربب, حق -> حقق, كل -> كلل, عم -> عمم)
            r_mud = stem + stem[1]
            rf_mud = fold_record(r_mud)
            if self.validator._real_root(rf_mud) >= self.validator.LEXICON:
                out[rf_mud] = 'فَعَلَ'

            # 2. Defective & Hollow (ḥadhf al-nāqiṣ: weak radical can only be و or ي)
            for w3 in ('و', 'ي'):
                r1 = stem + w3
                r2 = stem[0] + w3 + stem[1]
                for r in (r1, r2):
                    rf = fold_record(r)
                    if self.validator._real_root(rf) >= self.validator.LEXICON:
                        out[rf] = 'فَعَلَ'
            return out

        for w, tpl in self.patterns:
            if len(tpl) != len(stem):
                continue
            root = []
            ok = True
            for pc, sc in zip(tpl, stem):
                if pc in SLOT:
                    root.append(sc)
                elif not weakish(pc, sc):
                    ok = False
                    break
            if ok and len(root) in (3, 4):
                variants = ['']
                for ch in root:
                    alts = WEAKW if ch in WEAKW else (ch,)
                    variants = [v + a for v in variants for a in alts]
                for v in variants:
                    r = fold_record(v)
                    if r and len(r) in (3, 4) and r not in out:
                        out[r] = w
        return out

    def _evaluate_gate(self, features):
        z = self.gate_b
        for xi, wi, mui, sdi in zip(features, self.gate_w, self.gate_mu, self.gate_sd):
            z += wi * ((xi - mui) / sdi)
        z = max(-10.0, min(10.0, z))
        prob = 1.0 / (1.0 + math.exp(-z))
        return prob, prob < self.gate_tau

    def analyze(self, word, context_tuples=None, neural_model=None):
        if context_tuples is None and neural_model is None and word in self._word_cache:
            return dict(self._word_cache[word])
        res = self._analyze_impl(word, context_tuples=context_tuples, neural_model=neural_model)
        if context_tuples is None and neural_model is None:
            self._word_cache[word] = dict(res)
        return res

    def _analyze_impl(self, word, context_tuples=None, neural_model=None):
        """
        Analyzes an Arabic word through:
          1. Tier-0 Closed-Class Particle Intercept (Empirically derived from QAC)
          2. Disciplined Clitic Peeling (Outer Pronouns -> Inner Inflections)
          3. Al-Mīzān Al-Ṣarfī (Template Alignment + Defective Restoration)
          4. Sovereign Frequency & Attestation Ranking (reading_count + Grade)
          5. Optional Neural Trunk Candidate-Set Scoring (via t-1 root head)
          6. Recalibrated Abstention Gate (Root-Disjoint QAC AUC=0.8612)
        """
        # 1. Tier-0 Closed-Class Particle Intercept
        has_tanwin = bool(re.search(r'[\u064b\u064c\u064d]', word))
        is_init_dagger = bool('\u0670' in word[:3])
        is_manna_verb = bool(re.search(r'م\u064eن\u0651', word))
        word_norm = re.sub(r'\u0670([\u064b-\u065f]*ت)', r'ا\1', word)
        clean = DIAC.sub('', word_norm).replace('ٱ', 'ا').strip()
        clean_norm = clean.replace('ى', 'ي')
        in_open_guard = (clean in OPEN_CLASS_PARTICLE_GUARD or clean_norm in OPEN_CLASS_PARTICLE_GUARD or is_manna_verb)

        # Check for pure non-derivational particles, pronouns, demonstratives, and proper nouns
        is_closed = False
        if not has_tanwin and not is_init_dagger and not in_open_guard:
            is_closed = (clean in AJAMI_PN or clean_norm in AJAMI_PN or
                         clean in CLOSED_PARTICLES_PURE or clean_norm in CLOSED_PARTICLES_PURE or
                         len(clean) <= 1)
        p_info = None if in_open_guard else (self.particles.get(clean) or self.particles.get(clean_norm))
        if is_closed or (not has_tanwin and not in_open_guard and p_info and (not p_info.get('ambiguous', False) or clean in ('من', 'على', 'إلا'))):
            return {
                "word": word,
                "root": None,
                "wazn": None,
                "prefix": "",
                "suffix": "",
                "pos": p_info.get("pos", "P") if p_info else "P",
                "prob": 1.0,
                "abstain": True,
                "tier": "tier0_particle",
                "attested": False
            }

        # Check for vocative attachment (e.g. يانوح, يافرعون, يالوط, ياهامان)
        if len(clean) >= 4 and clean.startswith('يا') and not in_open_guard:
            voc_sub = clean[2:]
            voc_sub_norm = voc_sub.replace('ى', 'ي')
            if voc_sub in AJAMI_PN or voc_sub_norm in AJAMI_PN:
                return {
                    "word": word,
                    "root": None,
                    "wazn": None,
                    "prefix": "يا",
                    "suffix": "",
                    "pos": "VOC+PN",
                    "prob": 1.0,
                    "abstain": True,
                    "tier": "tier0_particle_clitic",
                    "attested": False
                }

        # Check for proclitic attachment to closed-class particles (e.g. فهو = ف + هو, وما = و + ما, فمن = ف + من)
        if not has_tanwin and not in_open_guard and len(clean) >= 3 and clean[0] in ('و', 'ف', 'ب', 'ل', 'ك', 'أ'):
            sub = clean[1:]
            sub_norm = sub.replace('ى', 'ي')
            sub_p = self.particles.get(sub) or self.particles.get(sub_norm)
            allow_hamza_proclitic = (clean[0] != 'أ' or sub in ('لم', 'لا', 'ما', 'إن', 'ان', 'إذا', 'اذا', 'نت', 'نتم', 'هم', 'هن', 'هو', 'هي'))
            if allow_hamza_proclitic and (
                sub in AJAMI_PN or sub_norm in AJAMI_PN or
                sub in CLOSED_PARTICLES_PURE or sub_norm in CLOSED_PARTICLES_PURE or
                sub in ('من', 'ما', 'لا') or
                (sub_p and not sub_p.get('ambiguous', False))):
                return {
                    "word": word,
                    "root": None,
                    "wazn": None,
                    "prefix": clean[0],
                    "suffix": "",
                    "pos": f"{clean[0]}+{sub_p.get('pos', 'P')}" if sub_p else f"{clean[0]}+P",
                    "prob": 1.0,
                    "abstain": True,
                    "tier": "tier0_particle_clitic",
                    "attested": False
                }

        # Double proclitics (e.g. وبما, ولئن, فبما, أفمن)
        if not has_tanwin and not in_open_guard and len(clean) >= 4 and clean[:2] in ('وب', 'وف', 'ول', 'وك', 'فب', 'فل', 'فك', 'أف', 'أو'):
            sub2 = clean[2:]
            sub2_norm = sub2.replace('ى', 'ي')
            sub2_p = self.particles.get(sub2) or self.particles.get(sub2_norm)
            if (sub2 in AJAMI_PN or sub2_norm in AJAMI_PN or 
                sub2 in CLOSED_PARTICLES_PURE or sub2_norm in CLOSED_PARTICLES_PURE or
                (sub2_p and not sub2_p.get('ambiguous', False))):
                return {
                    "word": word,
                    "root": None,
                    "wazn": None,
                    "prefix": clean[:2],
                    "suffix": "",
                    "pos": f"{clean[:2]}+{sub2_p.get('pos', 'P')}" if sub2_p else f"{clean[:2]}+P",
                    "prob": 1.0,
                    "abstain": True,
                    "tier": "tier0_particle_clitic",
                    "attested": False
                }

        # Reduplicated Quadriliteral Invariant (الرباعي المضعف: c0 c1 c0 c1 like زلزل, وسوس, دمدم, كبكب, لؤلؤ)
        if len(clean) == 4 and clean[0] == clean[2] and clean[1] == clean[3]:
            return {
                "word": word,
                "root": clean,
                "wazn": "فَعْلَلَ",
                "prefix": "",
                "suffix": "",
                "pos": "N",
                "prob": 1.0,
                "abstain": False,
                "tier": "canonical_quadriliteral",
                "attested": True
            }

        # Sound Feminine Plural and Mudā'af & Defective stem resolution
        if clean.endswith('ات') or (len(word) >= 3 and word.endswith(('َاتِ', 'َاتٍ', 'َاتُ', 'َاتٌ', 'َاتَ'))):
            fem_r = resolve_fem(clean)
            if fem_r:
                return {
                    "word": word,
                    "root": fem_r,
                    "wazn": "فَعْلَة",
                    "prefix": "",
                    "suffix": "ات",
                    "pos": "N",
                    "prob": 1.0,
                    "abstain": False,
                    "tier": "canonical_feminine_plural",
                    "attested": True
                }

        # 2. Sovereign Canonical Validated Morphemic Decomposition (Baseline: 60.09% exact / 69.24% norm)
        clean_word = vs.strip_diac(word_norm)
        clean_word = re.sub(r'[ٱ]', 'ا', clean_word)
        can_p, can_r, can_wz, can_s = self.vocab.base_tok.decompose_arabic_word(clean_word)
        if hasattr(self.validator, '_cr_cache') and len(self.validator._cr_cache) > 50000:
            self.validator._cr_cache.clear()
        if hasattr(self.validator, '_genform_cache') and len(self.validator._genform_cache) > 50000:
            self.validator._genform_cache.clear()
        if hasattr(self.validator, '_genform3_cache') and len(self.validator._genform3_cache) > 50000:
            self.validator._genform3_cache.clear()
        if can_r is not None:
            grade = self.validator._real_root(can_r)
            return {
                "word": word,
                "root": can_r,
                "wazn": can_wz,
                "prefix": can_p or "",
                "suffix": can_s or "",
                "prob": 1.0,
                "abstain": False,
                "tier": "canonical_validated",
                "attested": grade >= self.validator.ATTESTED
            }

        # 3. Mīzān Rescue Peeling & Template Alignment
        # In standalone mode (cache generation), mask unreliable targets: student only learns verified canonical ground truth.
        # Coupled mode activates Mīzān rescue with the Bayesian neural candidate-set scorer.
        if neural_model is None:
            return {
                "word": word,
                "root": None,
                "wazn": None,
                "prefix": "",
                "suffix": "",
                "prob": 0.0,
                "abstain": True,
                "tier": "unresolved",
                "attested": False
            }

        splits = self._disciplined_peel(word)
        cands = {}
        awzan = set()
        pairs = set()

        for pre, stem, suf in splits:
            m = self._mizan(stem)
            for r, wz in m.items():
                r = fold_record(r)
                grade = self.validator._real_root(r)
                if grade >= self.validator.LEXICON:
                    cnt = self.kt.reading_count(r, wz, prefix=pre, stem=stem, suffix=suf)
                    awzan.add(wz)
                    pairs.add((r, wz))
                    root_cnt = self.kt.count(r)
                    if r not in cands or cnt > cands[r]['cnt'] or (cnt == cands[r]['cnt'] and grade > cands[r]['grade']) or (cnt == cands[r]['cnt'] and grade == cands[r]['grade'] and suf_len > cands[r].get('suf_len', 0)) or (cnt == cands[r]['cnt'] and grade == cands[r]['grade'] and suf_len == cands[r].get('suf_len', 0) and root_cnt > cands[r].get('root_cnt', 0)):
                        cands[r] = {'root': r, 'wazn': wz, 'prefix': pre, 'suffix': suf, 'cnt': cnt, 'grade': grade, 'root_cnt': root_cnt, 'suf_len': suf_len}

            # Bāb al-Thunā'ī Shadda Evidence Tier (Step 4)
            if SHADDA in word:
                clean_raw = vs.strip_diac(word)
                s_idx = clean_raw.find(stem)
                if s_idx >= 0:
                    c_i = 0
                    v_start, v_end = 0, len(word)
                    for r_idx, ch in enumerate(word):
                        if not DIAC.match(ch) and ch.strip():
                            if c_i == s_idx:
                                v_start = r_idx
                            if c_i == s_idx + len(stem):
                                v_end = r_idx
                                break
                            c_i += 1
                    v_stem = word[v_start:v_end]
                    sk, marks = skeleton_with_shadda_indices(v_stem)
                    if marks:
                        sh_roots = bab_al_thunai_shadda_roots(v_stem, prefix=pre, validator=self.validator)
                        for r in sh_roots:
                            grade = self.validator._real_root(r)
                            wz = 'فَعَلَ'
                            cnt = self.kt.reading_count(r, wz, prefix=pre, stem=stem, suffix=suf)
                            root_cnt = self.kt.count(r)
                            pairs.add((r, wz))
                            awzan.add(wz)
                            suf_len = len(suf)
                            if (r not in cands or cnt > cands[r]['cnt'] or 
                                (cnt == cands[r]['cnt'] and grade > cands[r]['grade']) or 
                                (cnt == cands[r]['cnt'] and grade == cands[r]['grade'] and suf_len > cands[r].get('suf_len', 0)) or 
                                (cnt == cands[r]['cnt'] and grade == cands[r]['grade'] and suf_len == cands[r].get('suf_len', 0) and root_cnt > cands[r].get('root_cnt', 0))):
                                cands[r] = {'root': r, 'wazn': wz, 'prefix': pre, 'suffix': suf, 'cnt': cnt, 'grade': grade, 'root_cnt': root_cnt, 'suf_len': suf_len}

        ranked = sorted(cands.values(), key=lambda x: (x['cnt'], x['grade'], x.get('suf_len', 0), x.get('root_cnt', 0)), reverse=True)

        ctx_top = 0.05616
        ctx_margin = 0.05614

        # 4. Neural Candidate-Set Scorer via t-1 Head (DSH Bayesian Logit Formulation)
        if neural_model is not None and context_tuples is not None and len(context_tuples) > 0 and len(ranked) > 1:
            try:
                import torch
                import torch.nn.functional as F
                with torch.no_grad():
                    logits_r, _, _, _ = neural_model(context_tuples)
                    logits_last = logits_r[0, -1] # root head at position t-1
                    lattice_ids = []
                    valid_cands = []
                    for c in ranked:
                        tok = f"<root_{c['root']}>"
                        if tok in self.vocab.root_to_id:
                            lattice_ids.append(self.vocab.root_to_id[tok])
                            valid_cands.append(c)
                    if len(lattice_ids) > 1:
                        lat_tensor = torch.tensor(lattice_ids, dtype=torch.long, device=logits_last.device)
                        cand_logits = logits_last[lat_tensor]
                        cand_probs = F.softmax(cand_logits, dim=-1).cpu().numpy()
                        cand_probs_sorted = np.sort(cand_probs)[::-1]
                        ctx_top = float(cand_probs_sorted[0])
                        ctx_margin = float(cand_probs_sorted[0] - cand_probs_sorted[1])

                        # Bayesian Combination in Logit Space: S(r_i) = L_{r_i} + lambda * log(1 + reading_count)
                        lambda_prior = 1.5
                        best_score = -float('inf')
                        winner = ranked[0]
                        for idx, c in enumerate(valid_cands):
                            neural_logit = float(cand_logits[idx].item())
                            prior_term = lambda_prior * math.log(1.0 + max(0, c.get('cnt', 0)))
                            score = neural_logit + prior_term
                            if score > best_score:
                                best_score = score
                                winner = c
                    else:
                        winner = ranked[0]
            except Exception:
                winner = ranked[0]
        else:
            winner = ranked[0] if ranked else None

        # 5. Compute Gate Features using recalibrated 10-feature model
        if winner:
            n_pairs = len(pairs)
            n_awzan = len(awzan)
            max_grade = max((c['grade'] for c in cands.values()), default=0)
            n_att = sum(1 for c in cands.values() if c['grade'] >= self.validator.ATTESTED)
            peel_dep = len(winner.get('prefix', '')) + len(winner.get('suffix', ''))
            stem_len = max((len(s[1]) for s in splits), default=0)
            if neural_model is None or context_tuples is None or len(context_tuples) == 0:
                top_cnt = winner.get('cnt', 0)
                sec_cnt = ranked[1]['cnt'] if len(ranked) > 1 else 0
                ctx_top = math.log(1.0 + max(0, top_cnt))
                ctx_margin = math.log(1.0 + max(0, top_cnt)) - math.log(1.0 + max(0, sec_cnt))
            n_stems = len(set(s[1] for s in splits))

            feats = [len(cands), n_pairs, n_awzan, max_grade, n_att, peel_dep, stem_len, ctx_top, ctx_margin, n_stems]
            prob, abstain = self._evaluate_gate(feats)
        else:
            prob = 0.0
            abstain = True

        if winner:
            return {
                "word": word,
                "root": winner['root'],
                "wazn": winner['wazn'],
                "prefix": winner['prefix'],
                "suffix": winner['suffix'],
                "prob": prob,
                "abstain": abstain,
                "tier": "mizan_rescue",
                "attested": winner['grade'] >= self.validator.ATTESTED
            }
        else:
            return {
                "word": word,
                "root": None,
                "wazn": None,
                "prefix": "",
                "suffix": "",
                "prob": 0.0,
                "abstain": True,
                "tier": "unresolved",
                "attested": False
            }

if __name__ == "__main__":
    engine = KhalilMizanEngine()
    test_words = [
        'بِالنِّيَّاتِ',
        'أَمْرِنَا',
        'امْرِئٍ',
        'الْمَرْءِ',
        'يُؤْمِنُ',
        'نَوَى',
        'اسْتَكْبَرُوا',
        'مُسْتَقِيمٍ'
    ]
    print("\n" + "="*80)
    print("VERIFIED KHALIL-MIZAN SOVEREIGN ANALYZER SCORECARD")
    print("="*80)
    for w in test_words:
        res = engine.analyze(w)
        r = res['root'] or 'NONE'
        wz = res['wazn'] or 'NONE'
        print(f"  {w:16s} ──► Root: {r:6s} | Wazn: {wz:12s} | P={res['prob']:5.3f} | Abstain={str(res['abstain']):5s}")
