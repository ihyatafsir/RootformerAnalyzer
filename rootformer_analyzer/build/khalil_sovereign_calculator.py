# -*- coding: utf-8 -*-
"""khalil_sovereign_calculator.py -- Sound Al-Khalil Root & Permutation Calculator.

REPLACES the legacy build/khalil_root_calculator.py (audited in KHALIL_ROOT_AUDIT.md).
Source: Kitab al-'Ayn, al-Khalil b. Ahmad al-Farahidi (d. 175/791), recension of al-Layth.
Corpus edition: Dar al-Kutub al-'Ilmiyya (Beirut), md5 efa1424a7544c52499c01cdccbec8da6.

CORRECTS THE FIVE LEGACY DEFECTS:
  D1: Weak letter insertion was applied unconditionally to sound stems (yielding 72 candidates
      for sound 'كتب' instead of strictly 3! = 6, al-'Ayn :164).
      FIX: Taqlib (permutation, n!) is strictly separated from I'lal/Qalb (restoration).
  D2: Makhraj table had invented categories and misplaced letters (:158).
      FIX: Restored to authentic Farahidian phonetic taxonomy.
  D3: Fabricated co-occurrence prohibition ('share a makhraj => cannot co-occur') rejected
      genuine headwords 'نصر' (:28437) and 'عهد' (:752).
      FIX: :158 is descriptive; co-occurrence filters are limited to sourced prohibitions.
  D4: Q+K was only checked adjacently, but the source bans it word-wide (:19594).
      J+Q is banned adjacent but licensed with a separator (:19594).
      Foreign words ('الجوالق', 'القبج') form an explicit exception class (:19594).
      FIX: Exact two-tier constraint with foreign-word override.
  D5: LETTERS lacked hamza-bearing alifs (U+0623, U+0625, U+0622, U+0624, U+0626), rejecting
      'أخذ' (:17512) character-for-character.
      FIX: Hamza codepoints admitted and preserved.
"""

from typing import List, Set, Tuple, Optional, Dict, Any
import itertools
import re

# Consonant inventory including all hamza carrier variants (D5)
LETTERS: Set[str] = set('ابتثجحخدذرزسشصضطظعغفقكلمنهويءأإآؤئ')
HAMZA_MAP: Dict[str, str] = {'أ': 'ء', 'إ': 'ء', 'آ': 'ء', 'ؤ': 'ء', 'ئ': 'ء'}
DIAC_RE = re.compile(r'[\u064b-\u0652\u0670\u0640\u06d6-\u06ed]')
_DIAC_CHARS = ''.join(
    chr(c) for c in (
        list(range(0x064B, 0x0653))
        + [0x0670, 0x0640]
        + list(range(0x06D6, 0x06EE))
    )
)
_DIAC_TRANS = str.maketrans('', '', _DIAC_CHARS)
_NORM_TRANS = str.maketrans({**HAMZA_MAP, **{c: None for c in _DIAC_CHARS}})

# :158 The Jawf Hayyiz (حروف الجوف)
JAWF_LETTERS: Set[str] = set('اوي')

# Augmentation letters (huruf al-ziyadah)
AUGMENT_LETTERS: Set[str] = set('اويءسألتمنه')

# Weak radicals & Qalb transformations
WEAK_RADICALS: str = 'وي'
QALB_MAP: Dict[str, Tuple[str, ...]] = {
    'ا': ('و', 'ي'),
    'ى': ('و', 'ي'),
    'ئ': ('و', 'ي'),
    'ؤ': ('و',)
}

# Bounds from primary sources
BUILD_MAX: int = 5  # :35  «وليس للعرب بناء ... أكثر من خمسةِ أحرُف»
NOUN_MIN: int = 3   # :36  «الاسم لا يكون أقلَّ من ثلاثةِ أحرف»

# :19594 Phonotactic Co-Occurrence Rules
BAN_WORDWIDE: List[Tuple[str, str]] = [('ق', 'ك'), ('ك', 'ق')]
BAN_ADJACENT: List[Tuple[str, str]] = [('ج', 'ق'), ('ق', 'ج')]

# :19594 Foreign-word exception class («الكلمة معربة من كلام العجم»)
FOREIGN_LICIT: Set[str] = {'الجوالق', 'جوالق', 'القبج', 'قبج'}

# :74, :85, :86 Dhalq majority tendency (Warning / Tendency, NOT hard filter)
DHALQ_LETTERS: Set[str] = set('رلنفبم')
DHALQ_EXCEPTIONS: Set[str] = {
    'العسجد', 'عسجد',
    'القسطوس', 'قسطوس',
    'القداحس', 'قداحس',
    'الدعشوقة', 'دعشوق',
    'الهدعة', 'هدع'
}


def strip_diac(text: str) -> str:
    """Strip Arabic short vowels, tanwin, tatweel, and Quranic marks."""
    return text.translate(_DIAC_TRANS)


def normalise(text: str, keep_hamza_carrier: bool = False) -> str:
    """Normalise consonants while preserving radical integrity (D5)."""
    if keep_hamza_carrier:
        return text.translate(_DIAC_TRANS).strip()
    return text.translate(_NORM_TRANS).strip()


def minimal_building(stem: str) -> str:
    """:35 The bina' is at most 5 letters; excess is later material."""
    return stem[:BUILD_MAX] if len(stem) > BUILD_MAX else stem


def orbit(radicals: str) -> Set[str]:
    """:164 The permutation orbit (Taqalib): n! orders, deduplicated for geminates."""
    if len(radicals) == 3:
        a, b, c = radicals[0], radicals[1], radicals[2]
        return {
            a + b + c, a + c + b,
            b + a + c, b + c + a,
            c + a + b, c + b + a,
        }
    return {''.join(p) for p in itertools.permutations(radicals)}


def _licit_clean(clean: str) -> bool:
    """Fast boolean check matching licit(clean)[0] for already-stripped strings."""
    if clean in FOREIGN_LICIT:
        return True
    if 'ق' in clean and 'ك' in clean:
        return False
    if 'جق' in clean or 'قج' in clean:
        return False
    return True


def licit(root: str) -> Tuple[bool, str]:
    """
    Stage 4 Phonotactic Validation (:19594, :74, :85).
    Returns (is_licit, reason_or_warning).
    """
    clean = strip_diac(root)
    if clean in FOREIGN_LICIT:
        return True, 'foreign-word exception :19594'

    # (a) Q+K is forbidden word-wide (:19594)
    if 'ق' in clean and 'ك' in clean:
        return False, 'ق+ك forbidden word-wide :19594'

    # (b) J+Q is forbidden strictly when adjacent without separator (:19594)
    if 'جق' in clean:
        return False, 'ج+ق adjacent without separator :19594'
    if 'قج' in clean:
        return False, 'ق+ج adjacent without separator :19594'

    # (c) Dhalq tendency for quad/quinquiliterals (:74, :85, :86) - WARNING ONLY
    if len(clean) >= 4 and not (set(clean) & DHALQ_LETTERS) and clean not in DHALQ_EXCEPTIONS:
        return True, 'WARN: lacks dhalq letter (majority tendency :85)'

    return True, 'ok'


def is_possible(root: str) -> Tuple[bool, str]:
    """Compatibility wrapper matching legacy API."""
    return licit(root)


def calculate_roots(word: str, n: int = 3) -> Set[str]:
    """
    Al-Khalil 5-Stage Root Candidate Generation (Kitab al-'Ayn).
    
    Stages:
      1. Normalise & Minimal Building (<= 5 consonants).
      2. Taqlib: Permutation orbit of surface radicals (strictly n!).
      3. Qalb / Restoration:
         - Qalb: surface weak radical (alif/ya/hamza) branches to waw/ya.
         - Restoration: triggered ONLY when surface is DEFICIENT (|stem| < n).
      4. Phonotactic filter: apply primary source prohibitions (:19594).
    """
    s = minimal_building(normalise(word))
    candidates: Set[str] = set()

    # Stage 2: Permutation orbit of surface radicals (always n!)
    for r in orbit(s):
        if _licit_clean(r):
            candidates.add(r)

    # Stage 3a: QALB -- weak radical in root position branches to underlying waw/ya
    for i, c in enumerate(s):
        alternates = QALB_MAP.get(c, ())
        for w in alternates:
            branched = s[:i] + w + s[i + 1:]
            for r in orbit(branched):
                if _licit_clean(r):
                    candidates.add(r)

    # Stage 3b: RESTORATION -- ONLY when surface is DEFICIENT (|s| < n)
    if len(s) < n:
        gap = n - len(s)
        # Geminate doubling (e.g. مد -> مدد, رد -> ردد)
        if len(s) == 2:
            candidates.add(s + s[1])
        # Weak radical filling
        for combo in itertools.product(WEAK_RADICALS, repeat=gap):
            for pos in itertools.combinations(range(n), gap):
                base = list(s)
                for j, at in enumerate(sorted(pos)):
                    base.insert(at, combo[j])
                for r in orbit(''.join(base)):
                    if _licit_clean(r):
                        candidates.add(r)

    return candidates


def hadhf_bases(word: str, n: int = 3, max_delete: int = 2) -> List[Tuple[str, int]]:
    """AL-HADHF -- the ELISION stage of the calculator, as (base, cost) pairs.

    al-Khalil's generator is taqlib (orbit) + qalb (weak branching) + attestation.  It has no
    way to reach a root that left FEWER letters on the surface than it has radicals, because
    `calculate_roots` only ever permutes what is there.  al-HADHF supplies exactly that: the
    surface may carry k letters that are NOT radicals -- an elided radical (the ajwaf's عين,
    the mithal's فاء before the mudari', the naqis's لام, a dropped hamza) or, far more often,
    the wazn's own ZIYADA letters (the mnemonic sa-altumuniha) written on the surface but not
    part of the root.  Deleting 1 or 2 of them and then taking the ordinary orbit is how a
    five-letter surface (المَلَئِكَة) reaches a triliteral root (ملك) -- the QUADRILITERAL
    SHORTENING the triliteral orbit alone cannot do.

    Returns every (base, cost) with cost = the number of letters deleted, 0 <= cost <=
    max_delete, |base| >= n.  Normalisation is `normalise` only: `calculate_roots` still owns
    minimal_building, so a caller that iterates these with `calculate_roots` reproduces the
    old cost<=1 behaviour EXACTLY and merely adds the cost==2 level.
    """
    s = normalise(word)
    out: List[Tuple[str, int]] = [(s, 0)]
    for k in range(1, max_delete + 1):
        if len(s) - k < n:
            break
        for drop in itertools.combinations(range(len(s)), k):
            base = ''.join(c for i, c in enumerate(s) if i not in drop)
            if len(base) >= n:
                out.append((base, k))
    return out


def calculate_roots_hadhf(word: str, n: int = 3, max_delete: int = 2) -> Dict[str, int]:
    """`calculate_roots` composed with al-HADHF: {root: FEWEST deletions that reach it}.

    The cost is what al-haml 'ala al-asl minimises, so a root reachable both by permutation
    (cost 0) and by a deletion (cost 1-2) keeps the smaller cost.
    """
    out: Dict[str, int] = {}
    for base, cost in hadhf_bases(word, n, max_delete):
        for r in calculate_roots(base, n):
            if out.get(r, 99) > cost:
                out[r] = cost
    return out


def roundtrip_validate(
    surface: str,
    realiser: Any,
    candidate_patterns: Optional[List[str]] = None
) -> List[Tuple[str, str, str]]:
    """
    Closed-loop round-trip verification:
      Word -> Al-Khalil Candidates -> Tasrif Realiser -> Exact Surface Match
    Returns list of verified (root, wazn, vocalised_form) triples.
    """
    clean_surface = strip_diac(surface)
    cands = calculate_roots(clean_surface)
    
    # Standard morphological patterns if none specified
    if not candidate_patterns:
        candidate_patterns = [
            'فَعَلَ', 'فَعِلَ', 'فَعُلَ', 'فَعَّلَ', 'فَاعَلَ', 'أَفْعَلَ',
            'تَفَعَّلَ', 'تَفَاعَلَ', 'اِفْتَعَلَ', 'اِنْفَعَلَ', 'اِسْتَفْعَلَ',
            'فَعْل', 'فِعْل', 'فُعْل', 'فَعَل', 'فَعِل', 'فَعِيل', 'فَاعِل', 'مَفْعُول',
            'مِفْعَال', 'مِفْعَل', 'فُعُول', 'فِعَال'
        ]

    matches: List[Tuple[str, str, str]] = []
    for r in cands:
        for p in candidate_patterns:
            try:
                res = realiser.generate(r, p)
                gen_word = res[0] if isinstance(res, tuple) else res
                if strip_diac(gen_word) == clean_surface:
                    matches.append((r, p, gen_word))
            except Exception:
                continue

    return matches
