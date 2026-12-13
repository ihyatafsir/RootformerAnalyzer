"""
validated_segmentation.py -- al-Khalil-validated segmentation, as a drop-in for the shipped
tokenizer's decompose_arabic_word().

WHY THIS EXISTS
---------------
The classical algorithms were implemented and verified, but the pipeline never called them: the
tokenizer read roots off the surface and accepted any residue that happened to be in the 9,013-root
lexicon.  That lexicon contains نتت، كمم، عنن، so membership could not discriminate, and the
measured result on the shipped tree was that a 26x larger al-'Ayn attestation record changed
NOTHING (see KHALIL_ATTEST_V4_FINDINGS.md).

This module puts the validated analysis on the path the model actually runs.  It is imported by
models/morphemic_tokenizer_v12_arabic.py, which routes decompose_arabic_word() through it.

WHAT IT DOES
------------
Given the tokenizer's greedy reading, it re-segments only on POSITIVE evidence, using:

  1. al-'Ayn's record, RANKED above the blueprint lexicon (ATTESTED +8, LEXICON +3, MUHMAL -12);
  2. al-Khalil's root CALCULATION, which reaches roots whose radical was elided (كنت -> كون);
  3. the muda''af pair gate (نتت is the doubling of the pair نت, which al-'Ayn marks muhmal);
  4. elision constrained by the ajwaf / naqis division (only a NON-final weak letter may vanish).

MODES
-----
  ROOTFORMER_VALIDATED_SEG=0   off -- the greedy reading, byte-identical to the previous tokenizer
  ROOTFORMER_VALIDATED_SEG=1   the closed class only: a word consumed by clitics plus a particle
                               has no root (عليه -> على + ه، فكم -> ف + كم، منها -> من + ها).
  ROOTFORMER_VALIDATED_SEG=2   DEFAULT.  Also re-assigns ROOTS via al-Khalil's calculation, and
                               RESCUES a word for which the greedy reading found no root at all.

WHY 2 IS THE DEFAULT NOW (FIX 3).  The default used to be 1, chosen on a 40-word hand-checked
sample.  On gold -- the Quranic Arabic Corpus, 50,268 gold-rooted words, entry point
`decompose_arabic_word` -- the three modes measure (exact / normalized / FAILED / WRONG):

    mode 0   47.70 %  53.01 %  28.56 %  18.42 %
    mode 1   47.25 %  52.56 %  28.56 %  18.87 %     <- the old default
    mode 2   58.89 %  67.78 %  12.30 %  19.92 %     <- after the FIX 1 rescue and the FIX 2 elision

Mode 1 is nominally WORSE than switching the validator off altogether (52.56 against 53.01), and
mode 2 beats mode 1 by 15.22 points normalized.  The trade mode 2 makes is explicit and deliberate:
WRONG rises from 18.42 % to 19.92 % because the rescue answers where it previously answered nothing;
every one of those words was a FAILED word, and the FAILED column falls 28.56 % -> 12.30 % with it.
`ROOTFORMER_VALIDATED_SEG=0` remains the documented fallback to the pure greedy reading.

COST.  Mode 2 is ~14x the greedy analysis time (224 s against 16 s for the full 50,268-word gold
run) because the rescue path enumerates affix splits and permutation orbits for every word the
greedy reading failed on.  It is an offline/analysis-time cost, not a decode-path cost.

  ROOTFORMER_ATTEST_RECORD=<path>   use a different al-'Ayn record

NOTE FOR TRAINING
-----------------
This changes the token stream.  /nonexistent_legacy_path*.pt was built with the greedy analyzer, so
any model trained on it must be rebuilt before its metrics mean anything.
"""

import re
import sys

import os
from pathlib import Path

# the release root holds tasrif_engine.py; models/ holds this file
try:
    from .nominal_inventory import attested_nominal_pattern
except Exception:
    try:
        from nominal_inventory import attested_nominal_pattern
    except Exception:
        attested_nominal_pattern = None
_HERE = Path(__file__).resolve().parent

# WHERE IS THE TREE?  (FIX 4).  This module exists in several places on this host, and more than one
# entry point promotes `build/` to sys.path[0] -- which is exactly how a stale 2026-10-01 copy in
# build/ used to be imported in place of this one (`cd build && python3 -c "import
# validated_segmentation"` loaded a 45,490-byte module and scored 47.20 % where the canonical one
# scores 67.78 %).  The promotion below therefore does NOT assume this file sits in `src/models`: it
# walks UP until it finds the tree that contains `src/models/validated_segmentation.py`, and promotes
# THAT tree's paths.  A copy of this file anywhere inside the tree therefore resolves its
# dependencies identically to the canonical copy, so bytes are the only thing that can differ.
_TREE = _HERE
for _ in range(5):
    if (_TREE / 'src' / 'models' / 'validated_segmentation.py').exists():
        break
    _TREE = _TREE.parent
else:
    _TREE = _HERE.parent
# `build/` is added so that mode 2 can import the al-Khalil sovereign root CALCULATOR
# (build/khalil_sovereign_calculator.py).  The SET of entries is unchanged from the original code
# (src, src/models, build) and so is the order they end up in; only the resolution of "which tree"
# is new.
for _cand in (_TREE / 'src', _TREE / 'src' / 'models', _TREE / 'build'):
    if str(_cand) not in sys.path:
        sys.path.insert(0, str(_cand))


# --------------------------------------------------------------------------------------------
# VISIBILITY (pillar 3).  Every handler below that used to swallow an exception now reports it
# on stderr.  The RETURN VALUE of each handler is unchanged -- the validator is on the shipped
# decode path and must keep degrading to the greedy reading -- but a degraded validation can no
# longer look like a successful one.  `_warn_once` rate-limits the per-candidate sites
# (_generates/_align/_ops/_kathra are called 10^3-10^5 times per run) so the fix cannot turn a
# latent bug into a log flood; the first failure is always reported.
# --------------------------------------------------------------------------------------------
_WARNED_SITES = set()


def _warn_once(site, message):
    if site not in _WARNED_SITES:
        _WARNED_SITES.add(site)
        print(f'[validated_segmentation] {message}', file=sys.stderr)


# A RADICAL ALIF IS IMPOSSIBLE.  [al-Mumti' fi al-Tasrif, Ibn 'Usfur, OpenITI, :3978-3981]
# «...أن الألف لا تكون أصلا بنفسها، بل تكون منقلبة عن ياء أو واو».  So a candidate ROOT carrying a
# MEDIAL ALIF (قال، باع، كان) is not a root at all -- the alif there is a و or a ي that underwent
# qalb.  Only the medial case is enforced: an INITIAL alif (ابب) is a different question and is left
# untouched, which is the same restriction build/analyzer_tax/root_validity.py applies and self-tests.
# This is needed in the RANKING, not only as a validity check, because the surface word is itself
# offered among the candidate roots: without it, قال outranks قول on any frequency key simply by
# being the commonest verb in the corpus.
_ALIF = '\u0627'


def _root_wellformed(root):
    """False iff the root carries a MEDIAL ALIF and therefore cannot be a root (:3978-3981)."""
    r = strip_diac(root or '')
    return not (len(r) == 3 and r[1] == _ALIF)


def _elidable_position(gen, pos, root=None):
    """May the weak letter at `pos` of the GENERATED form vanish in the surface?

    THE RULE IS NARROWER THAN "any non-final weak letter", and this is the whole reason the
    muda''af and the ajwaf were being confused with the mithal.  Both positions are excluded:

      * NOT THE FIRST.  The MITHAL keeps its فاء in the madi -- وَعَدَ، وَصَلَ، وَضَعَ, not
        عَدَ/صَلَ/ضَعَ -- and the engine performs its licensed deletion itself (the mudari' يَعِدُ,
        the imperative عِدْ), where the weak letter sits behind the mudari'a prefix and so is not
        at position 0.  Deleting gen[0] here let ومد generate مد and ورد generate رد, which
        overwrote the correct muda''af roots مدد and ردد.
      * NOT THE LAST.  The NAQIS RESTORES its final radical in this position
        [al-Mumti':«رددت الألف إلى أصلها من الياء أو الواو، نحو: رميت وغزوت»], and al-hadhf here
        is the AJWAF's deletion of the عين, not of the لام.  Excluding the last position is what
        keeps كنى from generating كنت.
      * The middle is exactly Ibn Jinni's ajwaf: «لما سكنت عين فعلت ولامه حذفوا العين البتة
        فقالوا: قلت وبعت وخفت، ولم يقولوا: قولت ولا بيعت ولا خيفت».

    Mirrored, with a self-test, in build/analyzer_tax/root_validity.py:elidable_position().

    ...AND THE ONE EXCEPTION IS THE INITIAL HAMZA (FIX 2).  "Not the first" is stated for the
    MITHAL, whose فاء is a و or a ي -- وَعَدَ, وَصَلَ, وَضَعَ.  It does not hold for a root whose فاء is a
    HAMZA, because that hamza IS elided when the word is joined to what precedes it:
    أُنَاس -> النَّاس, أَخَرَة -> الآخِرَة, أَمَنَ -> آمَنَ.  The generator writes that hamza
    (اُنَاس, the record's bare-alif spelling of أُنَاس), so without this rule gold انس is not generable from ناس at all and every
    ال + hamza-initial noun is unreachable (ANALYZER_WIRING_AUDIT.md section 5).

    THE RULE IS KEYED ON THE ROOT, NOT ON THE GENERATED STRING, and that is what keeps it narrow.
    It fires only when the ROOT'S OWN first radical is a hamza carrier (or the bare alif the record
    uses for one).  A FORMATIVE hamza therefore can never be shed: for the root خرج the reading
    (خرج, أَفْعَلَ) generates أَخْرَجَ and may NOT elide that أ to reach خرج, because خ is not a hamza.
    Likewise the MITHAL و is untouched: root وعد gives وَعَدَ and the و is not elidable.
    """
    if pos == 0:
        if not root:
            return False
        r0 = strip_diac(root)[:1]
        return r0 in _HAMZA_RADICAL or r0 == _ALIF
    return pos != len(gen) - 1


# --------------------------------------------------------------------------------------------
# THE RESCUE PATH (FIX 1).  `decompose()` used to return the greedy reading unchanged the moment
# the greedy reading had NO ROOT, so the validator never ran on those words at all: on the QAC
# gold set that is 14,358 of 50,268 gold-rooted words (28.56%), IDENTICAL in modes 0, 1 and 2.
# The validator could only ever RE-SEGMENT a word that already had a root; it could not RESCUE one
# that had none, which is the larger half of the error surface (ANALYZER_WIRING_AUDIT.md section 7.1).
#
# The rescue is al-Khalil's CALCULATION run on the affix-stripped surface
# (build/khalil_sovereign_calculator.py: the taqlib orbit plus qalb branching), filtered by
# POSITIVE al-'Ayn evidence and by a round trip, then ranked.  Two properties keep it from making
# things worse, and both are measured rather than asserted:
#
#   1. IT CANNOT DAMAGE A WORD THAT IS ALREADY RIGHT.  It is reached only from `if not br`, i.e.
#      only where the current analysis produces nothing.  Every word it touches is a FAILED word.
#   2. IT IS MEASURED ON PRECISION, NOT ONLY ON COVERAGE.  A rescue that guesses wrong converts
#      FAILED into WRONG, which does not raise accuracy.  Requiring an al-'Ayn ATTESTED root plus
#      a round trip lands at 68.7% precision on the QAC FAILED set (5,662 right / 2,575 wrong);
#      DROPPING the round trip falls to 22.4% at the same generator (measured; see
#      build/ANALYZER_IMPROVEMENT.md FIX 1).
#
# Script note (`_RECORD_HAMZA`).  The attestation record spells a hamza-initial root with a BARE
# ALIF -- it has امن and اخر and انس, never أمن or ءمن (measured:
# `_real_root('امن')` = ATTESTED, `_real_root('أمن')` = `_real_root('ءمن')` = UNKNOWN).  So a
# candidate root produced by the calculator in its own ء/أ spelling is folded to the record's
# convention before the evidence lookup, and it is the folded form that is emitted.
_RECORD_HAMZA = {ord(c): _ALIF for c in 'أإآٱءئؤ'}
_RECORD_HAMZA[ord('ى')] = 'ي'
#: any weak or hamza letter -- the letters the surface may have lost (al-hadhf / al-qalb / the rasm)
_RESCUE_WEAK = set('اويىءأإآئؤ')
#: the letters `_generates`/`_ops` may skip -- weak AND hamza (FIX 2 adds the hamza carriers)
_ELIDABLE_LETTERS = set('اويىءأإآٱئؤ')
#: hamza carriers that can be a ROOT'S FIRST RADICAL -- the only position-0 elision FIX 2 licenses
_HAMZA_RADICAL = set('أإآٱءئؤ')
#: patterns the blueprint's wazn partition is missing; needed by the initial-hamza elision (FIX 2)
_EXTRA_CANDIDATE_PATTERNS = ('فُعَال',)
#: wazn fallback if the blueprint's pattern partition cannot be read
_RESCUE_FALLBACK_PATTERNS = ('فُعَال', 'فَعَلَ',
                             'فَعِلَ', 'فَعُلَ',
                             'فِعَال', 'فَعِيل',
                             'فَعُول', 'فُعُول',
                             'فَعْل', 'فِعْل',
                             'فُعْل', 'فَعْلَلَ')


def _fold_to_record(s):
    """The attestation record's spelling convention: hamza carriers -> bare alif, ى -> ي."""
    return s.translate(_FOLD_TRANS)


def _weak_eq(a, b):
    """Position-wise equality where any weak letter may stand for any other (al-qalb / the rasm).

    Necessary because the Quranic rasm writes the weak radical of a naqis root as a DIFFERENT weak
    letter from the classical one -- الصلاة is written الصلوة, الحياة is written الحيوة -- so
    generate(صلو, فَعَلَ) = صَلَا does not literally equal the stem صلو the surface carries.
    """
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x == y or (x in _RESCUE_WEAK and y in _RESCUE_WEAK):
            continue
        return False
    return True


DIAC = re.compile(r'[\u064b-\u0652\u0670\u0640\u06d6-\u06ed]')
_DIAC_CHARS = ''.join(
    chr(c) for c in (
        list(range(0x064B, 0x0653))
        + [0x0670, 0x0640]
        + list(range(0x06D6, 0x06EE))
    )
)
_DIAC_TRANS = str.maketrans('', '', _DIAC_CHARS)
_FOLD_TRANS = str.maketrans({
    **{c: _ALIF for c in 'أإآٱءئؤ'},
    'ى': 'ي',
    **{c: None for c in _DIAC_CHARS},
})

# al-huruf al-zawa'id, the mnemonic sa-altumuniha
# Clitics only.  The mudari'a and derivational letters (أ ي ن ت م س، مست، يست) belong to the
# WAZN, not to the clitic layer: stripping them tore words apart -- ألف -> ليف, أدخ -> دوخ,
# أصل -> صول, تكل -> كول.  Anything the patterns already own is not a prefix.
PREFIXES = ['وال', 'فال', 'بال', 'كال', 'لل', 'ال', 'و', 'ف', 'ب', 'ك', 'ل']
SUFFIXES = ['هما', 'كما', 'هم', 'هن', 'كم', 'كن', 'نا', 'ني', 'ها', 'وا', 'ون', 'ين', 'ات',
            'ان', 'ية', 'تم', 'تن', 'ت', 'ه', 'ك', 'ي', 'ا', 'ن']
# THE DIVINE NAME IS LEFT ALONE -- on instruction, not on a grammatical claim.
#
# I had justified this exemption by saying a proper name has no root.  That justification is wrong:
# Sibawayh derives it («وكأن الاسم والله أعلم إله، فلما أدخل فيه الألف واللام حذفوا الألف وصارت
# الألف واللام خلفا منها») and Ibn Faris gives the root ل-ا-ه.  The exemption is therefore kept
# as a DELIBERATE product decision -- the word is not re-segmented -- and NOT as fidelity to the
# sources, which would analyse it.  Nothing downstream should read this as a claim about اللّه.
INDECLINABLE_NAMES = {'الله', 'اللهم', 'إله', 'اله', 'لله'}
# a preposition or conjunction may precede the name: بالله، والله، فالله، تالله
NAME_WORD = re.compile(r'^(?:و|ف|ب|ك|ل|ت|ال|بال|وال|فال|كال|لل|تال)?(?:ا?لله|اللهم|ا?له)$')

# --------------------------------------------------------------------------------------------
# THE CLOSED CLASS, checked BEFORE any root is contemplated.
#
# al-Khalil's first division is harf / ism / fi'l, and a harf has no root.  Skipping this check
# made the validator invent roots for function words on real text -- it read عليه as root علو,
# منها as root نها, فلا as root فلو, فلما as root فلم.  That is the same class of error the
# whole exercise exists to remove, and it showed up on 18.9% of corpus words.
#
# A word is closed-class when it is consumed entirely by: an optional leading conjunction or
# preposition, a particle, and an optional pronominal clitic -- on على + ه -> عليه, where the
# particle's final alif is dropped before the pronoun.
# --------------------------------------------------------------------------------------------
# wazn names whose leading letter is literal (يَفْعُلُ, تَفَعَّلَ, أَفْعَلَ, نَفْعَلُ),
# not one of the ف/ع/ل placeholders
MUdARIA_LITERAL = set('يتأن')

PRON_SUFFIXES = ['هما', 'كما', 'هن', 'هم', 'كم', 'كن', 'نا', 'ني', 'ها', 'ه', 'ك', 'ي']
PRE_CLOSED = ['وال', 'فال', 'بال', 'كال', 'لل', 'ال', 'و', 'ف', 'ب', 'ك', 'ل']
# PREPOSITIONS that cannot stand before a bare particle.  و and ف are CONJUNCTIONS and
# legitimately precede one (فلم، فلا، ومن، وفي) -- including them here rejected exactly the
# function words this rule exists to catch.
SINGLE_PREPS = {'ب', 'ك', 'ل', 'س'}
# SUPPLEMENT ONLY.  The authoritative closed inventory is the blueprint's own SIBawayhian
# partition -- 46 category tokens plus 65 bare particles at ids 117..228, which the project built
# from the sources.  The set below is a hand-written ADDITION of items that partition does not
# carry (the demonstrative duals, كذا/هكذا, the relative duals, some adverbs).
#
# WHY THESE ITEMS ARE CLOSED AT ALL -- and the limit of the claim.  The CATALOGUING is sourced:
# Ibn Malik ranks the ma'arif «وجملة المعارف سبعة: المضمر، والعلم، واسم الإشارة، والموصول،
# والمعرف بالأداة...»; Sibawayh lists «الأسماء المبهمة فنحو هذا وهذه، وهذان وهاتان، وهؤلاء، وذلك
# وتلك ... وأولئك»; Ibn Jinni says the demonstratives and relatives «جارية مجرى الأسماء المضمرة».
# But "they are not derived from roots" is NOT stated for them -- the explicit «غير مشتق» is only
# for PRONOUNS («جميع الأسماء المضمرة مبني غير مشتق»), and Ibn Sayyidih even gives الذي radicals:
# «الأصول من الذي ثلاثة أحرف لام وذال وياء».  So this list asserts closed-class membership, which
# is sourced, and nothing about roots, which would not be.
SUPPLEMENT_CLOSED = {
    'من', 'في', 'على', 'إلى', 'الى', 'عن', 'حتى', 'مع', 'إن', 'ان', 'أن', 'كأن', 'لكن', 'ليت',
    'لعل', 'لا', 'ما', 'لم', 'لن', 'هل', 'قد', 'ثم', 'أو', 'او', 'أم', 'ام', 'بل', 'كم', 'كيف',
    'أين', 'اين', 'متى', 'إذا', 'اذا', 'إذ', 'اذ', 'لو', 'لولا', 'هذا', 'هذه', 'ذلك', 'تلك',
    'الذي', 'التي', 'هو', 'هي', 'هما', 'هم', 'هن', 'أنا', 'انا', 'نحن', 'أنت', 'انت', 'لما',
    'كل', 'بعض', 'غير', 'سوف', 'كي', 'لكي', 'إلا', 'الا', 'حيث', 'منذ', 'عند', 'لدى', 'بين',
    'فوق', 'تحت', 'خلف', 'أمام', 'امام', 'ضد', 'نحو', 'هنا', 'هناك', 'الآن', 'الان', 'نعم',
    'بلى', 'أي', 'اي', 'أيا', 'إما', 'اما', 'أما', 'كلما', 'بينما', 'حين', 'حينما', 'عندما',
    'كذا', 'هكذا', 'كذلك', 'هؤلاء', 'اولئك', 'أولئك', 'هذان', 'هاتان', 'هذين', 'هاتين',
    'الذين', 'اللذان', 'اللتان', 'اللاتي', 'اللواتي', 'هؤلاء', 'هنالك',
}


PARTICLES = {'من', 'في', 'إلى', 'على', 'عن', 'حتى', 'مع', 'إن', 'أن', 'كأن', 'لكن', 'ليت',
             'لعل', 'لا', 'ما', 'لم', 'لن', 'هل', 'قد', 'ثم', 'أو', 'أم', 'بل', 'كم', 'كيف',
             'أين', 'متى', 'إذا', 'إذ', 'لو', 'لولا', 'هذا', 'هذه', 'ذلك', 'تلك', 'الذي',
             'التي', 'هو', 'هي', 'أنا', 'نحن', 'أنت', 'هم', 'هن'}


def strip_diac(s):
    return s.translate(_DIAC_TRANS)


class ValidatedSegmentation:
    """Validate the tokenizer's segmentation against al-Khalil."""

    def __init__(self, tok, verbose=False):
        self.tok = tok
        self.verbose = verbose
        try:
            from tasrif_engine import TasrifEngine
            self.engine = TasrifEngine(tok)
        except Exception as exc:
            # VISIBILITY: with no engine, decompose() returns the greedy reading untouched, so a
            # broken tasrif import silently turns the whole validator into a no-op.  Default
            # (engine = None) is unchanged.
            _warn_once('engine', f'tasrif_engine unavailable -- validation is INERT: {exc!r}')
            self.engine = None
        # THE MISSING CONSTRAINT: the engine generates a form for ANY triliteral root, so
        # "round-trips" alone is satisfied by nonsense roots (kuntu -> ka + n-t-t). The residue
        # must also be a REAL root. al-Khalil's attestation table supplies that.
        # THE EVIDENCE BASE is the blueprint's OWN root lexicon (9,013 roots). al-Khalil's
        # attestation table is only 2,483 entries -- too partial to confirm a root, though it can
        # still CONDEMN one. So: lexicon for positive evidence, al-'Ayn for negative.
        self.lexicon = {strip_diac(r) for r in getattr(tok, 'roots_set', set())}
        self.attested, self.unused, self.unused_pairs = set(), set(), set()
        # The record's THIRD list.  It is NOT muhmal and must never feed the pair gate: 22 of its
        # 28 two-letter entries are ALSO in `attested` (measured on khalil_attest_v4.json), so
        # folding it into unused_pairs would condemn pairs al-'Ayn enters.  Exposed for audit only.
        self.ambiguous = set()
        try:
            import json
            d = json.load(open(_record_path()))
            # all lengths: the 2-letter entries are the PAIR record, which governs the muda''af
            self.attested = {tuple(t) for t in d.get('attested', [])}
            self.unused = {tuple(t) for t in d.get('unused', [])}
            self.unused_str = {''.join(t) for t in self.unused if len(t) == 3}
            self.unused_pairs = {t for t in self.unused if len(t) == 2}
            self.unused_pairs_str = {''.join(t) for t in self.unused_pairs}
            self.ambiguous = {tuple(t) for t in d.get('ambiguous', [])}
            self._attested_str_len = -1
            self._attested_str = set()
            if not self.attested and not self.unused:
                # KEY-DRIFT GUARD.  A record that parses but yields no evidence is
                # indistinguishable from a healthy one at every call site: _real_root() just
                # returns UNKNOWN for everything and the muda''af pair gate is inert.
                _warn_once('attest_keys',
                           f'al-Ayn attestation record {_record_path()!r} parsed to ZERO '
                           f'attested/unused entries (top-level keys {sorted(d)[:8]}); the '
                           f'muda\u2019af pair gate and the MUHMAL penalty are INERT -- '
                           f'validation is degraded')
        except Exception as exc:
            # VISIBILITY: this is the al-'Ayn evidence base.  Swallowing the failure left
            # attested/unused EMPTY, which silently strips the MUHMAL penalty and the pair gate
            # out of _real_root() -- the validator then still reports success on every word.
            # Defaults (three empty sets) are unchanged.
            _warn_once('attest_record',
                       f'al-Ayn attestation record {_record_path()!r} unreadable: {exc!r} -- '
                       f'attested/unused evidence is EMPTY, validation is degraded')
        self.stats = {'calls': 0, 'changed': 0, 'closed_class': 0, 'root_reseg': 0,
                      'rescued': 0}
        # 1 = closed class only (the measured-safe half); 2 = also root re-segmentation
        self.mode = MODES.get(os.environ.get('ROOTFORMER_VALIDATED_SEG', '2').lower(), 0)
        # al-kathra table, if built.  Absent -> _kathra() returns 0 and the ranking degrades to
        # the pre-kathra order rather than breaking.
        self._kathra_tbl = None
        if self.mode >= 2:
            try:
                import kathra as _K
                # BUCKET=10 by default: raw counts are noisy at small n (66 vs 64 decided يحج) and
                # the subagent measured that bucketing keeps 29 of 30 genuine fixes while dropping
                # 11 of 21 errors.  Set ROOTFORMER_KATHRA_BUCKET=1 for the raw, strictly
                # source-grounded criterion.
                _b = int(os.environ.get('ROOTFORMER_KATHRA_BUCKET', '10'))
                self._kathra_tbl = _K.default(bucket=_b)
                if self._kathra_tbl is not None:
                    self._kathra_tbl.bucket = _b      # default() caches; bucketing is per-run
                    if not getattr(self._kathra_tbl, 'counts', None):
                        # VISIBILITY: kathra.default() returns a table-less object with every
                        # count 0 when the JSON is not on its search path, so keys 4 (al-haml
                        # 'ala al-akthar) and 4b (root kathra) become DEAD TIES with no trace.
                        # The old bare `except` here only caught an IMPORT failure, not this.
                        _warn_once('kathra_missing',
                                   f'kathra frequency table NOT loaded (search path resolved to '
                                   f'{_K.default_table_path()!r}); ranking keys 4/4b are DEAD '
                                   f'TIES -- root ranking is degraded')
            except Exception as exc:
                # VISIBILITY: a swallowed import failure silently turned mode 2's primary
                # frequency evidence off.  Default (None -> counts 0) is unchanged.
                _warn_once('kathra_import', f'kathra unavailable -- ranking keys 4/4b are inert: {exc!r}')
                self._kathra_tbl = None
        # the tokenizer's own closed-class inventory, if it exposes one.
        # DELIBERATE FALLBACK, kept: models/morphemic_tokenizer_v12_arabic imports THIS module,
        # so this back-import is circular and must never break module load.  If it is
        # unavailable, the blueprint's SIBawayhian partition below is still the authoritative
        # inventory, so the closed class degrades predictably instead of failing.
        self._closed = set(SUPPLEMENT_CLOSED)
        try:
            from morphemic_tokenizer_v12_arabic import CLOSED_PARTICLES as _CP
        except Exception:
            try:
                from models.morphemic_tokenizer_v12_arabic import CLOSED_PARTICLES as _CP
            except Exception:
                _CP = ()
        try:  # purely defensive: _CP is a container; do not lose the supplement on a bad union
            self._closed |= set(_CP)
        except Exception:
            pass
        # 1. THE SOURCED INVENTORY: the blueprint's SIBawayhian particle partition.
        self.stats['closed_supplement'] = len(self._closed)
        try:
            import json as _json
            _bp = _json.load(open(getattr(self.tok, 'blueprint_path', ''), encoding='utf-8'))
            _i2t = _bp['vocab_id_to_token']
            _lo, _hi = _bp['partitions']['sibawayh_particles']
            _bare = [_i2t[str(i)] for i in range(_lo, _hi)]
            self._closed |= {p for p in _bare if not p.startswith('<')}
            self.stats['closed_from_blueprint'] = len([p for p in _bare if not p.startswith('<')])
        except Exception as exc:
            # VISIBILITY: a failed partition read shrank the closed-class inventory silently,
            # which changes which words are re-segmented.  Default (0 read) is unchanged.
            _warn_once('blueprint_particles',
                       f'blueprint particle partition unreadable ({exc!r}) -- the closed-class '
                       f'inventory is only the hand-written supplement')

    # -- delegate everything else ----------------------------------------------------------
    def __getattr__(self, k):
        return getattr(self.tok, k)

    def _generates(self, stem, root, wazn):
        """Does (root, wazn) generate this stem -- allowing the ELIDED reading?

        كنت is كان + -tu.  The surface stem is كن, because the alif of كان is deleted before the
        suffix (al-hadhf).  generate(كون, فَعَلَ) returns كان: the stem with one weak letter
        elided.  Exact equality therefore REJECTS the correct root, which is why every earlier
        version of this analyzer could not reach كون and settled for the invented نتت instead.
        The elision is the rule tasrif_engine already models, so it is admitted here: the stem
        must be the generated form with zero or more weak letters deleted, order preserved.
        """
        if not (self.engine and root and wazn):
            return False
        try:
            gen_bare = getattr(self.engine, 'generate_bare', None)
            if gen_bare is not None:
                gen = gen_bare(root, wazn)
            else:
                g = self.engine.generate(root, wazn)
                gen = strip_diac(g[0]) if g else None
        except Exception as exc:
            # VISIBILITY: tasrif_engine.generate returns None for an impossible (root, wazn); it
            # RAISING means an engine/tokenizer bug.  Swallowing it scored every affected
            # candidate as "does not generate", i.e. silently wrong analyses.  Still False.
            _warn_once('generate', f'tasrif generate({root!r}, {wazn!r}) raised: {exc!r}')
            return False
        if not gen:
            return False
        tgt = strip_diac(stem)
        if gen == tgt:
            return True
        # WHICH weak letter may vanish is not a free choice -- it is the ajwaf / naqis division,
        # and the sources state it directly:
        #   AL-AJwaf  the MEDIAL radical is weak and IS DELETED before a pronoun/suffix.
        #     Ibn Jinni, al-Khasa'is: «لما سكنت عين فعلت ولامه حذفوا العين البتة فقالوا: قلت
        #     وبعت وخفت، ولم يقولوا: قولت ولا بيعت ولا خيفت»
        #     Ibn 'Usfur, al-Mumti': «وتحذف العين لالتقاء الساكنين ... فتقول: خفت وكدت وطلت»
        #   AL-NAQIS  the FINAL radical is weak and is RESTORED in the same position.
        #     Ibn 'Usfur, al-Mumti': «وإن أسند إلى ضمير متكلم أو مخاطب ... رددت الألف إلى أصلها
        #     من الياء أو الواو، نحو: رميت وغزوت»
        # Skipping any weak letter let كني win the tie for كنت, because deleting the final ى from
        # كنى also yields كن.  Only a NON-FINAL weak letter may be elided here.
        #
        # AND NOT THE **INITIAL** ONE EITHER.  "Non-final" was too wide: it also admitted the
        # MITHAL's فاء, which the tradition does NOT delete in the madi.  The language says
        # وَعَدَ، وَصَلَ، وَضَعَ -- not عَدَ، صَلَ، ضَعَ -- so ومد may not "generate" مد by dropping
        # its first letter.  Allowing it is what turned the correct muda''af مدد into the mithal
        # ومد (and ردد into ورد) on the 2-letter stem: generate(ومد,فَعَلَ) is وَمَدَ, and the
        # leading و was being skipped as if it were the ajwaf's عين.  The engine already performs
        # the mithal's own deletion where the sources license it (the mudari' يَعِدُ, the
        # imperative عِدْ); there the weak letter sits BEHIND the mudari'a prefix, i.e. not at
        # position 0, so it is untouched by the restriction below.  See
        # build/analyzer_tax/root_validity.py:elidable_position() for the same rule, self-tested.
        #
        # Two honest limits.  (a) The sources state the contrast for THIS position only: the naqis
        # does delete before the ta' of femininity -- «وإن كان لامه ألفا حذفت لالتقاء الساكنين،
        # نحو: رمت هند» (al-Mumti').  (b) كنت itself is never used as an ajwaf exemplar; the
        # analysis is Ibn Jinni's, in Sirr Sina'at al-I'rab: «وكذا كان القياس أن تقول في كنت:
        # كوني، تحذف التاء ... فترد الواو التي هي عين الفعل من كنت» -- which is why the waw is
        # restored rather than the surface taken at face value.
        i = 0
        for pos, ch in enumerate(gen):
            if i < len(tgt) and tgt[i] == ch:
                i += 1
            elif ch in _ELIDABLE_LETTERS and _elidable_position(gen, pos, root):
                continue                      # medial elision / transposition (al-hadhf, al-qalb)
            else:
                return False
        return i == len(tgt)

    def _candidate_roots(self, stem, wazn):
        """al-Khalil's CALCULATION, not a lookup.

        The tokenizer only ever proposes roots it can read off the surface, so a root whose
        radical was DELETED is unreachable: no amount of lexicon filtering finds كون in كنت.
        candidate_pairs() walks the wazn template against the surface and is allowed to spend a
        slot on a radical that left no letter behind (HADHF), then validates by generating --
        which is the generator run backwards, exactly as al-Khalil's taqalib + attestation is.
        """
        out = []
        seen_out = set()
        if self.engine is None:
            return out
        try:
            from tasrif_engine import Pattern, get_pattern
        except Exception as exc:
            # VISIBILITY: without Pattern the candidate inventory is empty, so root
            # re-segmentation silently cannot happen at all.  Default ([]) is unchanged.
            _warn_once('pattern_import', f'tasrif Pattern unavailable: {exc!r}')
            return out
        pats = [wazn] if wazn else []
        for p in ('فَعَلَ', 'فَعِلَ', 'فَعُلَ'):
            if p not in pats:
                pats.append(p)

        _sk = strip_diac(stem)
        for p in pats:
            if not isinstance(p, str):
                continue
            try:
                roots = self.engine._align(_sk, get_pattern(p))
            except Exception as exc:
                # VISIBILITY: an align failure silently removed ONE candidate pattern from the
                # search, which changes the chosen reading with no trace.  Still skipped.
                _warn_once('align', f'tasrif _align({stem!r}, {p!r}) raised: {exc!r}')
                continue
            # VALIDATE HERE, LOOSELY.  candidate_pairs() would have rejected كون for كنت: it
            # requires generate(root,wazn) to equal the stem exactly, and generate(كون,فَعَلَ) is
            # كان -- the stem with the alif elided.  The elision is the rule being modelled, so
            # the validator must admit it, and _generates() does.
            for r in roots:
                pair = (r, p)
                if pair not in seen_out and self._generates(_sk, r, p):
                    seen_out.add(pair)
                    out.append(pair)
        # SOVEREIGN AL-KHALIL CALCULATION (build/khalil_sovereign_calculator.py).
        # `calculate_roots(_sk)` only produces 3-letter roots (which `engine.generate` requires)
        # when `len(_sk)` is 2 or 3.
        try:
            from khalil_sovereign_calculator import calculate_roots as _khalil_roots
            if 2 <= len(_sk) <= 3:
                _extra = 0
                # SORTED -- same reason as in _rescue(): the calculator returns a set, and the
                # `_extra >= 24` cap makes iteration order part of the result.
                for _r in sorted(_khalil_roots(_sk)):
                    _r0 = strip_diac(_r)[:1]
                    _r_pats = pats
                    if _r0 in _HAMZA_RADICAL or _r0 == _ALIF:
                        _r_pats = pats + [p for p in _EXTRA_CANDIDATE_PATTERNS if p not in pats]
                    for _p in _r_pats:
                        if not isinstance(_p, str):
                            continue
                        pair = (_r, _p)
                        if pair not in seen_out and self._generates(_sk, _r, _p):
                            seen_out.add(pair)
                            out.append(pair)
                            _extra += 1
                            if _extra >= 24:
                                break
                    if _extra >= 24:
                        break
        except Exception as exc:
            # VISIBILITY: a silent failure here would be indistinguishable from "the calculator
            # found nothing", which is exactly the confusion this block exists to remove.
            _warn_once('sovereign', f'khalil_sovereign_calculator unavailable: {exc!r}')
        return out

    # evidence strengths: al-'Ayn's own entry beats the blueprint lexicon, which is what finally
    # separates كون (attested) from كنن (lexicon only) and كم (attested particle) from كمم.
    MUHMAL, UNKNOWN, LEXICON, ATTESTED = -1, 0, 1, 2

    def _real_root(self, root):
        if not root:
            return self.UNKNOWN
        r = strip_diac(root)
        if len(r) != 3:
            return self.UNKNOWN
        if r in self.unused_str:
            return self.MUHMAL               # al-Khalil marks this permutation unused
        if len(self.attested) != self._attested_str_len:
            self._attested_str = {''.join(t) for t in self.attested if len(t) == 3}
            self._attested_str_len = len(self.attested)
        if r in self._attested_str:
            return self.ATTESTED            # al-'Ayn enters it -- outranks the lexicon
        if r[1] == r[2] and r[:2] in self.unused_pairs_str:
            return self.MUHMAL
        if r in self.lexicon:
            return self.LEXICON           # in the blueprint lexicon, but nothing else vouches
        return self.UNKNOWN

    # ============================================================================================
    # THE DECISION PROCEDURE -- lexicographic, over cited principles.  NOT a weighted sum.
    #
    # I had been ranking candidate analyses with invented integers (+10, +8, -6, -12).  The
    # tradition does not work that way; it decides by named principles, and Ibn 'Usfur al-Ishbili
    # (al-Mumti' fi al-Tasrif) even gives the list of criteria for the hardest case -- is a letter
    # ZA'ID or ASLI:
    #
    #   «أما الأدلة التي يعرف بها الزائد من الأصلي فهي: الاشتقاق، والتصريف، والكثرة، واللزوم،
    #    ولزوم حرف الزيادة البناء وكون الزيادة لمعنى، والنظير، والخروج عن النظير، والدخول في
    #    أوسع البابين عند لزوم الخروج عن النظير.»
    #
    # The order below follows the tradition's own weighting, most decisive first:
    #
    #   1. A harf is not a root at all.          Sibawayh: «الكلم: اسم، وفعل، وحرف»
    #                                            Ibn Jinni: «الحروف يشتق منها ولا تشتق هي أبدا»
    #   2. MUSTA'MAL beats MUHMAL.               al-'Ayn, introduction: «يُكتب مُستعملها ويُلغى
    #                                            مُهملها» -- a hard accept/reject filter
    #   3. AL-HAML 'ALA AL-AKTHAR.               al-Shatibi: «الثابت في الأصول أن الكثرة دليل
    #                                            الأصالة»; «والحمل على الأكثر واجب»
    #                                            Ibn Jinni: «والحكم على الأكثر لا على الأقل»
    #   4. AL-ASL 'ADAM AL-ZIYADA.               al-Shatibi: «والأصل عدم الزيادة، فمن ادعاها
    #                                            فعليه الدليل» -- fewer affixes wins
    #   5. AL-HAML 'ALA AL-ASL.                  Ibn Jinni: «ومتى أمكن تناول الكلمة على ظاهرها
    #                                            لم يجز العدول عن ذلك بها» -- fewer phonological
    #                                            operations wins; Abu Hayyan: «إذا دار الأمر إلى
    #                                            حذف، أو إلى الرد إلى أصلين كان الرد أولى»
    #   6. WIDER PATTERN.                        Ibn 'Usfur's tie-breaker: «الدخول في أوسع
    #                                            البابين عند لزوم الخروج عن النظير»
    #
    # CAVEAT the sources themselves insist on: al-asl is a tie-breaker, NOT absolute.  Ibn Jinni,
    # Sirr: «هذا أصل وإن قامت الدلالة عليه فإنه مرفوض، كما أن أصل قام: قوم، ولكنه لا ينطق به على
    # أصله» -- evidence (دليل) overrides it, which is why attestation ranks first.
    # ============================================================================================
    PARTICLE_BONUS = 8        # kept only for the legacy _score(); unused by _rank()

    def _ops(self, stem, root, wazn):
        """How many weak letters the reading must ELIDE (0 = the surface read at face value).

        This is the quantity al-haml 'ala al-asl minimises.  Returns a large sentinel when the
        reading cannot generate the stem at all, so it can never win.
        """
        if not (self.engine and root and wazn):
            return 99
        try:
            g = self.engine.generate(root, wazn)
        except Exception as exc:
            # VISIBILITY: the elision count is the al-haml 'ala al-asl tie-break; a swallowed
            # engine failure made the reading look like it "cannot generate" (99) and lose every
            # tie silently.  Sentinel 99 is unchanged.
            _warn_once('ops', f'tasrif generate({root!r}, {wazn!r}) raised in _ops: {exc!r}')
            return 99
        if not g:
            return 99
        gen, tgt = strip_diac(g[0]), strip_diac(stem)
        if gen == tgt:
            return 0
        i = skipped = 0
        for pos, ch in enumerate(gen):
            if i < len(tgt) and tgt[i] == ch:
                i += 1
            elif ch in _ELIDABLE_LETTERS and _elidable_position(gen, pos, root):
                skipped += 1
            else:
                return 99
        return skipped if i == len(tgt) else 99

    def _rank(self, prefix, stem, suffix, root, wazn, is_particle, surface_as_root=False):
        """The classical decision procedure as an ordered tuple.  Higher wins; compare
        lexicographically.  Every position cites a principle -- see the block above."""
        strength = self._real_root(root)
        affixes = len(prefix or '') + len(suffix or '')
        ops = self._ops(stem, root, wazn)
        # THE ORDER IS IBN 'USFUR'S OWN, and that matters.  His list begins «الاشتقاق، والتصريف،
        # والكثرة...» -- DERIVATION AND INFLECTIONAL BEHAVIOUR come before frequency.  I had put
        # attestation first, which made يشذ (root شذذ, which generates the surface exactly) lose
        # to شوذ (an attested root that does not generate it).  Being attested says a root exists;
        # it does not say it is the root OF THIS WORD.  الفرق بين الوجود والاشتقاق.
        return (
            1 if is_particle else 0,                          # 1. harf is not a root (Sibawayh)
            0 if strength == self.MUHMAL else 1,              # 2. muhmal rejected (al-'Ayn)
            1 if _root_wellformed(root) else 0,               # 2b. THE ALIF IS NEVER A RADICAL.
                                                               #     [al-Mumti' fi al-Tasrif, Ibn
                                                               #     'Usfur, :3978-3981] «أن الألف لا
                                                               #     تكون أصلا بنفسها، بل تكون منقلبة
                                                               #     عن ياء أو واو».  Without this the
                                                               #     surface itself is offered as a
                                                               #     candidate root -- قال among the
                                                               #     readings of قال -- and because
                                                               #     قال IS the commonest verb in the
                                                               #     corpus, any frequency key then
                                                               #     elects it over the correct قول.
                                                               #     An impossible root is as
                                                               #     disqualifying as a muhmal one, so
                                                               #     it is ranked here, not later.
            1 if ops != 99 else 0,                            # 3. al-tasrif GATE: the reading must
                                                               #    generate the surface at all
            self._kathra(prefix, stem, suffix, root, wazn),    # 4. AL-HAML 'ALA AL-AKTHAR
                                                               #    al-Shatibi «والحمل على الأكثر
                                                               #    واجب»; «الكثرة دليل الأصالة»
            self._root_kathra(root) if not surface_as_root else 0,
                                                               # 4b. AL-KATHRA AT THE ROOT LEVEL.
                                                               #    Key 4 counts the SURFACE the
                                                               #    reading postulates, so it is
                                                               #    STRUCTURALLY BLIND whenever qalb
                                                               #    collapses two roots onto one
                                                               #    surface: بوع and بيع BOTH generate
                                                               #    باع, so both scored 3, and every
                                                               #    later key tied too -- the winner was
                                                               #    decided by candidate ORDER, i.e. by
                                                               #    nothing.  This key counts the ROOT
                                                               #    ITSELF, which is the level at which
                                                               #    the two are distinguishable, and it
                                                               #    is the same principle, not a new one:
                                                               #    بيع 560 > بوع 43   -> باع -> بيع
                                                               #    قول 14864 > قيل 10656 -> قال -> قول
            -ops,                                              # 5. fewest elisions (Ibn Jinni,
                                                               #    al-haml 'ala al-asl) -- a tie-break
            1 if strength == self.ATTESTED else 0,            # 6. attested: existence, not use --
                                                               #    the weakest positive voice
            -affixes,                                          # 7. al-asl 'adam al-ziyada (al-Shatibi)
        )

    def _root_kathra(self, root):
        """al-kathra of the ROOT ITSELF -- the tie-break key 4 cannot supply.

        `_kathra` scores a reading by the corpus count of the SURFACE it postulates.  That is the
        right primary signal (Ibn Jinni's counter-weight), but it is BLIND to qalb: for a hollow
        verb whose medial radical surfaces as alif, بوع+فَعَلَ and بيع+فَعَلَ both generate باع, so
        both receive the same count and the ranking cannot separate them.  Every later key then
        ties as well and the winner is decided by the ORDER of the candidate list.

        Classical practice resolves exactly this case from the root's own attestation and
        frequency -- «الكثرة دليل الأصالة» applied where the two readings actually differ.  This
        returns that count, so the reading whose ROOT is the one Arabic actually uses wins the tie.

        Measured on the project's kathra table (294,926 surface forms):
            بيع 560  vs  بوع  43    -> باع -> بيع   (the case that motivated this)
            قول 14864 vs  قيل 10656 -> قال -> قول   (unchanged, and already correct)

        THREE NOTES, each a measured defect of the surface-count proxy this table supplies:

        (a) THE DOUBLE-COUNT PROBLEM IS HANDLED BY THE CALLER, not here.  When the reading claims
            the STEM IS THE ROOT (خفت = root خفت, فَعَلَ), key 4 has ALREADY counted that surface
            and `count(root)` is the same integer again -- decisive, because قلت as its own root
            scored 15,813 while قول scored 14,864, so the correct قال+ت reading lost to a "root"
            that is really the 1st-person verb.  But the condition is NOT `root == stem`: that also
            holds for EVERY sound triliteral read at face value, and zeroing them was measured to
            re-rank 2,632 corpus forms (ثبت -> ثوب).  `_rank` therefore takes `surface_as_root` and
            zeroes key 4b for the ONE reading that ABSORBED a person suffix into its radicals.
        (b) THE MUDA''AF PROXY IS A NEGATIVE RESULT.  The two identical radicals of C1C2C2 are
            idgham'd, so the root's realized surface is C1C2, not C1C2C2 (مدد is written مدّ = مد,
            ردد is ردّ = رد), and counting the realized form does fix مد -> مدد and رد -> ردد.  But
            C1C2 is frequently another root's surface: دمم would be scored by count(دم) = 615, which
            is overwhelmingly the NOUN "blood" (root دمو/دمي), so دمت flipped from the correct دوم
            (count 44, against دمم's 4) to دمم.  count(C1C2C2) understates a muda''af root, and no
            surface-count proxy in this table recovers it without a homograph collision.  Reported,
            not shipped.
        (c) Otherwise, count(root) exactly as before.

        Returns 0 when no table is loaded, which leaves the previous ordering exactly as it was.
        """
        if self._kathra_tbl is None or not root:
            return 0
        try:
            return self._root_kathra_evidence(root)
        except Exception as exc:
            _warn_once('root_kathra', f'kathra count({root!r}) raised: {exc!r}')
            return 0

    def _root_kathra_evidence(self, root):
        """FIX R4-B: ROOT-KATHRA IS ROOT EVIDENCE, NOT SURFACE EVIDENCE.

        `kathra.count(root)` is the frequency of the SURFACE equal to the root string, so a
        surface that is really clitic + another word is counted as an occurrence of a root:
        count('ولم') = 14,793 is the function word و + لم, while the actual root of أليم,
        ألم, counts 3,511 -- and the function word therefore outranks the root.  Measured:
        this one feature decides 907 of the 1,060 reachable rescue losses; 1,230 alternative
        key orderings scored ZERO gain, so the ordering was never the defect.

        The count is therefore taken over the root's own REALISATIONS: the distinct surface
        forms its wazn inventory generates, each counted once, excluding a generated form
        that is CONJUNCTION + particle (و + لم, ف + لن) -- a compound function word, not a
        realisation of the root.  Capped at the surface count, so the correction only
        REMOVES surface-homograph inflation and never invents evidence.

            ولم  surface 14,793 -> realisations 1,916   (< ألم 3,511: أليم now elects ألم)
            وكل  surface  7,013 -> 445
            فصل  not a compound surface -> unchanged 1,914
        """
        cache = self.__dict__.get('_rootk_cache')
        if cache is None:
            cache = self._rootk_cache = {}
        if root in cache:
            return cache[root]
        tbl = self._kathra_tbl
        surface = int(tbl.count(root))
        unique_g = {g for _w, g in self._gen_forms(root)}
        total = 0
        for g in unique_g:
            if g and (g[0] == 'و' or g[0] == 'ف') and self._is_conjunction_function_word(g):
                continue
            total += int(tbl.count(g))
        value = total if total < surface else surface
        cache[root] = value
        return value

    def _rescue_compiled_templates(self):
        """Precompiled (wazn, bare_salim_parts, bare_mudaaf_parts) for all _rescue_patterns()."""
        cached = self.__dict__.get('_rescue_compiled_cache')
        if cached is not None:
            return cached
        from tasrif_engine import _get_pattern
        salim_tpls = []
        mudaaf_tpls = []
        for w in self._rescue_patterns():
            _pat, _fim, compiled, _sp, bare_salim, bare_mudaaf, _ef = _get_pattern(w)
            if compiled:
                salim_tpls.append((w, bare_salim))
                if bare_mudaaf is not None:
                    mudaaf_tpls.append((w, bare_mudaaf))
                else:
                    mudaaf_tpls.append((w, None))
        res = (tuple(salim_tpls), tuple(mudaaf_tpls))
        self._rescue_compiled_cache = res
        return res

    def _gen_forms(self, root):
        """Cached (wazn, generated-form) pairs of a root -- ONE engine.generate per pattern."""
        cache = self.__dict__.get('_genform_cache')
        if cache is None:
            cache = self._genform_cache = {}
        got = cache.get(root)
        if got is None:
            r = strip_diac(root)
            if len(r) != 3 or self.engine is None:
                got = ()
            else:
                from tasrif_engine import Root as _TasrifRoot
                rklass = _TasrifRoot.klass(r)
                if rklass in ('SALIM', 'MAHMUZ', 'MITHAL'):
                    salim_tpls, _ = self._rescue_compiled_templates()
                    gl = []
                    for w, parts in salim_tpls:
                        g = ''.join(r[idx] + v if idx >= 0 else v for idx, v in parts)
                        if g:
                            gl.append((w, g))
                    got = tuple(gl)
                elif rklass == 'MUDAAF':
                    _, mudaaf_tpls = self._rescue_compiled_templates()
                    gl = []
                    gen_fn = self._rescue_generate
                    for w, parts in mudaaf_tpls:
                        if parts is not None:
                            g = ''.join(r[idx] + v if idx >= 0 else v for idx, v in parts)
                        else:
                            g = gen_fn(r, w)
                        if g:
                            gl.append((w, g))
                    got = tuple(gl)
                else:
                    gl = []
                    gen_fn = self._rescue_generate
                    for w in self._rescue_patterns():
                        g = gen_fn(r, w)
                        if g:
                            gl.append((w, g))
                    got = tuple(gl)
            cache[root] = got
        return got

    def _generates_form(self, gen, tgt, root):
        """`_generates` on an ALREADY generated form -- no engine call.  Same rule: the stem
        must be the generated form with zero or more ELIDABLE weak letters deleted."""
        if gen == tgt:
            return True
        i = 0
        for pos, ch in enumerate(gen):
            if i < len(tgt) and tgt[i] == ch:
                i += 1
            elif ch in _ELIDABLE_LETTERS and _elidable_position(gen, pos, root):
                continue
            else:
                return False
        return i == len(tgt)

    def _full_generation_count(self, root, stem):
        """AL-ZIYADA, measured: how many wazn generate the WHOLE stem from `root`.

        The rescue's own round trip validates (root, wazn) against the POST-DELETION base, so
        the deleted letters are ignored -- which is why a 5-letter surface reaches many
        spurious attested triliterals.  This is the stronger, classical test: the PATTERN
        itself must own every letter, i.e. `generate(root, wazn)` must be the full stem modulo
        elision of weak letters.  Measured on the QAC residual (ANALYZER_ROUND5.md section 2/3):
        as an admission gate it is 95 % precise where the reduced-base round trip is 32 %.
        """
        key = (root, stem)
        cache = self.__dict__.get('_nw_cache')
        if cache is None:
            cache = self._nw_cache = {}
        got = cache.get(key)
        if got is None:
            got = 0
            for _w, g in self._gen_forms(root):
                if self._generates_form(g, stem, root):
                    got += 1
            cache[key] = got
        return got

    def _is_conjunction_function_word(self, surface):
        """True iff `surface` is CONJUNCTION + particle (و + لم, ف + لن): a compound function
        word, NOT an instance of a triliteral root.  A BARE particle (بين, عند) is NOT
        excluded -- the preposition بين IS a realisation of the root ب-ي-ن, and excluding it
        was measured to lose correct readings."""
        s = strip_diac(surface)
        if not s or (s[0] != 'و' and s[0] != 'ف'):
            return False
        try:
            sp = self._closed_split(s)
        except Exception:
            return False
        if not sp:
            return False
        pre, _particle, suf = sp
        return bool(pre) and pre in ('و', 'ف') and not suf

    def _elides_initial_hamza(self, stem, root, wazn):
        """True iff the ONLY licence this reading needs is the initial-hamza elision (FIX 2).

        Deliberately strict, so that key 4 is re-counted ONLY for this one licensed elision and not
        for the general "the generated form lost a weak letter" class that the `_kathra` docstring
        measured and rejected: the generated form must be exactly ONE letter longer than the stem,
        the root's first radical must be a hamza, and the remainder must match the stem literally.
        """
        if not (self.engine and root and wazn):
            return False
        g = self._rescue_generate(root, wazn)
        if not g:
            return False
        tgt = strip_diac(stem)
        if len(g) != len(tgt) + 1:
            return False
        r0 = strip_diac(root)[:1]
        if r0 not in _HAMZA_RADICAL and r0 != _ALIF:
            return False
        return g[:1] in _ELIDABLE_LETTERS and g[1:] == tgt

    def _kathra(self, prefix, stem, suffix, root, wazn):
        """al-kathra (الكثرة) -- how often this reading's surface actually occurs.

        The sources make frequency BINDING, not advisory: al-Shatibi «والحمل على الأكثر واجب» and
        «والحمل على الأكثر متعين»; Ibn Jinni «والحكم على الأكثر لا على الأقل».  A binary
        musta'mal/muhmal record cannot express it, and could not separate كنت (kuntu, كان+ت) from
        كَنْتُ (kann-tu, كنّ+ت) -- both generate the surface with no elision.  Counted, they are
        64,151 to 726.

        THE ELIDED READING IS COUNTED ON THE SURFACE IT ACTUALLY EXPLAINS -- AND ONLY WHERE THE
        SOURCES LICENCE THE ELISION.  `reading_count`'s "reconstructed" mode counts
        prefix+generate(root,wazn)+suffix, which is the right surface only when the reading
        reaches the stem WITHOUT elision.  When it elides before a PERSON SUFFIX (قال+ت -> قلت),
        generate() returns the PRE-elision قالت -- a DIFFERENT word -- so the correct reading was
        charged with the frequency of a word it does not postulate, and lost key 4 to the wrong
        analysis on every person-suffixed hollow form (بعت, سرت, فقلت).  An elided reading
        postulates exactly the observed prefix+stem+suffix, so that is what is counted.  The
        consequence is intended: within one split the key TIES across roots that elide alike, and
        4b -- the root level -- decides, which is the level at which they actually differ.

        THE SCOPE IS THE SOURCE'S, NOT MINE.  The elision being repaired is Ibn Jinni's
        «لما سكنت عين فعلت ... فقالوا: قلت وبعت وخفت» -- the ajwaf's عين before a person suffix.
        Applying the same re-count to EVERY elided reading was measured and REJECTED: it re-ranked
        the whole corpus, turning بن (بنن) into بين and ثبت into ثوب, because it makes key 4 tie
        wherever two roots elide alike and then exposes key 4b, which is a surface-count proxy.
        Gating on a genuine PERSON SUFFIX confines it to the class the source describes, and the
        measured root-change census drops from 2,632 forms to the small rescue set below.

        Returns 0 when the module or its table is absent, so this degrades to the previous ranking
        rather than failing.  The BUCKET is engineering, not fidelity -- see kathra.py E7.
        """
        if self._kathra_tbl is None:
            return 0
        try:
            if (suffix in self.PERSON_SUFFIXES
                    and self._ops(stem, root, wazn) not in (0, 99)):
                # the reading elides before a person suffix: count the surface it does reach
                return self._kathra_tbl.quantize(
                    self._kathra_tbl.count_word(prefix or '', stem or '', suffix or ''))
            if self._elides_initial_hamza(stem, root, wazn):
                # FIX 2, same principle, the OTHER licensed elision.  The reading postulates
                # exactly the observed prefix+stem+suffix (الناس), not the pre-elision form
                # (الأُناس/الاناس) that reading_count would reconstruct and score.
                return self._kathra_tbl.quantize(
                    self._kathra_tbl.count_word(prefix or '', stem or '', suffix or ''))
            return self._kathra_tbl.reading_count(root, wazn, self.engine,
                                                  prefix=prefix or '', stem=stem,
                                                  suffix=suffix or '')
        except Exception as exc:
            # VISIBILITY: al-kathra is BINDING on the ranking (al-Shatibi); a silent 0 here
            # silently re-ordered the candidate readings.  Default 0 is unchanged.
            _warn_once('kathra', f'kathra.reading_count({root!r}, {wazn!r}) raised: {exc!r}')
            return 0

    def _score(self, prefix, stem, suffix, root, wazn):
        is_particle = strip_diac(stem) in PARTICLES
        if is_particle:
            # A recognised particle IS the analysis.  Its letters are not radicals, so no root
            # may be read off it -- awarding the particle bonus AND a root bonus on the same stem
            # is what let the doubled كمم (score 23) outbid the particle كم (score 7).
            return self.PARTICLE_BONUS - len(prefix) - len(suffix)
        sc = 0
        if self._generates(stem, root, wazn):
            sc += 10                      # the residue round-trips
        elif root:
            sc -= 6                       # a root that cannot generate its own stem
        strength = self._real_root(root)
        if strength == self.ATTESTED:
            sc += 8                       # al-'Ayn enters this root
        elif strength == self.LEXICON:
            sc += 3                       # in the lexicon only -- weaker
        elif strength == self.MUHMAL:
            sc -= 12                      # al-Khalil says this permutation is unused
        sc -= len(prefix) + len(suffix)   # penalise every clitic removed
        return sc

    # ============================================================================================
    # THE RESCUE PATH (FIX 1) -- see the module-level notes above `_RECORD_HAMZA`.
    # ============================================================================================
    def _rescue_generate(self, root, wazn):
        """engine.generate, guarded and stripped.  None == the reading cannot be spelled."""
        if self.engine is None:
            return None
        try:
            gen_bare = getattr(self.engine, 'generate_bare', None)
            if gen_bare is not None:
                return gen_bare(root, wazn)
            g = self.engine.generate(root, wazn)
        except Exception as exc:
            _warn_once('rescue_generate',
                       f'tasrif generate({root!r}, {wazn!r}) raised in the rescue path: {exc!r}')
            return None
        return strip_diac(g[0]) if g else None

    def _rescue_short_patterns(self):
        """Subset of _rescue_patterns() that can ever generate a 3-letter bare form (in exact pattern order)."""
        cached = self.__dict__.get('_rescue_short_pats_cache')
        if cached is not None:
            return cached
        mudaaf_pats = []
        weak_pats = []
        for w in self._rescue_patterns():
            gm = self._rescue_generate('مدد', w)
            if gm and len(gm) == 3:
                mudaaf_pats.append(w)
            gs = self._rescue_generate('كتب', w)
            if gs and len(gs) <= 4:
                weak_pats.append(w)
        res = (tuple(mudaaf_pats), tuple(weak_pats))
        self._rescue_short_pats_cache = res
        return res

    def _rescue_patterns(self):
        """The wazn inventory the rescue validates against.

        ONLY PATTERNS WHOSE FIRST ELEMENT IS THE \u0641 SLOT ARE ADMITTED.  The rescue exists to model
        the surface having LOST ITS INITIAL HAMZA (\u0623\u064f\u0646\u0627\u0633 -> ا\u0644\u0646\u0627\u0633).  That is only coherent
        when the first letter of the generated form is the root's own \u0641\u0627\u0621; a formative
        prefix (\u0623\u064e\u0641\u0652\u0639\u064e\u0644\u064e, \u0645\u064f\u0641\u0652\u0639\u0650\u0644, \u062a\u064e\u0641\u064e\u0639\u0651\u064e\u0644\u064e, \u0627\u0650\u0633\u0652\u062a\u064e\u0641\u0652\u0639\u064e\u0644\u064e, \u0645\u064e\u0641\u0652\u0639\u064f\u0648\u0644) must not be
        allowed to shed its hamza.  The inventory is the blueprint's OWN partition (`awzan_set`,
        137 patterns), filtered by that test, and it is CACHED.

        \u0641\u064f\u0639\u064e\u0627\u0644 is APPENDED because it is absent from that partition although it is one of the
        commonest nominal patterns (\u0623\u064f\u0646\u0627\u0633, \u063a\u064f\u0631\u0627\u0628, \u062a\u064f\u0631\u0627\u0628, \u062c\u0650\u0628\u0627\u0644) -- measured gap, and the one pattern
        \u0627\u0644\u0646\u0627\u0633 needs (FIX 2).
        """
        cached = getattr(self, '_rescue_pats_cache', None)
        if cached is not None:
            return cached
        pats = []
        try:
            from tasrif_engine import Pattern
            for w in sorted(getattr(self.tok, 'awzan_set', ()) or ()):
                if not isinstance(w, str) or w in ('start', 'end'):
                    continue
                try:
                    elems = Pattern(w).elems
                except Exception:
                    continue
                if elems and elems[0][0] == 'ف' and w not in pats:
                    pats.append(w)
        except Exception as exc:
            _warn_once('rescue_pattern', f'tasrif Pattern unavailable in the rescue path: {exc!r}')
        for w in _RESCUE_FALLBACK_PATTERNS:
            if w not in pats:
                pats.append(w)
        self._rescue_pats_cache = pats
        return pats

    #: ROUND 5 JOB B -- the abstention thresholds of the rescue's precision gate.
    #: A candidate the shipped rescue already answers is WITHHELD (FAILED) when its own
    #: root-kathra evidence is this weak; a NEW (elision-reached) candidate is emitted only
    #: when it passes the al-ziyada test (or the strict cost-0 kathra conjunction).  Both
    #: were swept as a precision/coverage curve; see build/ANALYZER_ROUND5.md section 3.
    RESCUE_MIN_SHIPPED_KATHRA = 3
    RESCUE_LEX_KATHRA = 200
    RESCUE_LEX_NWAZN = 2

    def _rescue(self, clean):
        """Propose a root where the greedy reading has NONE.  (prefix, root, wazn, suffix) | None.

        MODE 2 ONLY.  Enumeration:
          * affix splits are the validator's own PREFIXES/SUFFIXES (the same inventory the
            re-segmentation path uses);
          * AL-HADHF, from the calculator (`khalil_sovereign_calculator.hadhf_bases`): ZERO, ONE
            or TWO letters may be DROPPED from the stem before the taqlib orbit, which is what
            reaches a root whose radical the rasm omitted and what shortens a quadriliteral
            surface to a triliteral root.  The Quranic rasm and the wazn itself put letters on
            the surface that are NOT radicals -- الصلوة (root صلو), الحيوة (root حيي),
            الإنسن (root أنس), الشيطن (root شطن), العلمين, الملئكة (root ملك);
          * the calculator is run on the stem and on its hamza-folded twin, and every output is
            folded to the record's convention;
          * THE PRECISION GATE (ROUND 5 JOB B).  The reduced-base round trip is a WEAK test --
            it ignores the deleted letters -- so on the QAC residual it is only 32 % precise.
            Two rules replace it, and both are classical:
              - a candidate the SHIPPED rescue (cost <= 1, ATTESTED) would have answered is kept
                only if its own root-kathra evidence is at least RESCUE_MIN_SHIPPED_KATHRA
                (al-kathra as evidence); otherwise the pipeline ABSTAINS and returns FAILED;
              - a NEW candidate is admitted only if it is ATTESTED and the whole stem is
                generated by at least one wazn from it (AL-ZIYADA, `_full_generation_count`), or
                if it is cost-0, at least LEXICON strength, generated by RESCUE_LEX_NWAZN wazn
                and carries RESCUE_LEX_KATHRA root-kathra evidence.
            Everything below is the same doctrine as FIX 5: re-segment only on POSITIVE
            evidence; the change is WHICH evidence and HOW MUCH of it.
        """
        if self.engine is None:
            return None
        try:
            from khalil_sovereign_calculator import calculate_roots, normalise as calc_normalise
            from tasrif_engine import Root as _TasrifRoot
        except Exception as exc:
            _warn_once('rescue_calc',
                       f'khalil_sovereign_calculator unavailable for the rescue path: {exc!r}')
            return None
        cr_cache = self.__dict__.get('_cr_cache')
        if cr_cache is None:
            cr_cache = self._cr_cache = {}

        def _roots(variant):
            """`calculate_roots`, cached: the same variant recurs across splits and deletions."""
            got = cr_cache.get(variant)
            if got is None:
                try:
                    got = tuple(sorted(calculate_roots(variant)))
                except Exception as exc:
                    _warn_once('rescue_roots',
                               f'calculate_roots({variant!r}) raised: {exc!r}')
                    got = ()
                cr_cache[variant] = got
            return got

        salim_wz3 = self.__dict__.get('_rescue_salim_wz3_cache')
        if salim_wz3 is None:
            salim_wz3 = ''
            for w in self._rescue_patterns():
                if self._rescue_generate('كتب', w) == 'كتب':
                    salim_wz3 = w
                    break
            self._rescue_salim_wz3_cache = salim_wz3
        mudaaf_pats3, weak_pats3 = self._rescue_short_patterns()
        genform3_cache = self.__dict__.get('_genform3_cache')
        if genform3_cache is None:
            genform3_cache = self._genform3_cache = {}
        if len(genform3_cache) > 50000:
            genform3_cache.clear()
        gen_fn = self._rescue_generate

        def _match_wz3(rf, base):
            # Exhaustively verified bit-exact fast paths across all 9,013 lexicon roots:
            #  * SALIM: first length-3 pattern is `salim_wz3` ('فَعَل'), bare form == `rf`, no weak chars -> `rf == base`.
            #  * MAHMUZ / MITHAL / AJWAF / NAQIS / LAFIF: no earlier pattern in `_rescue_patterns()` yields len 3,
            #    `salim_wz3` ('فَعَل') always yields len 3 with `_weak_eq(g, rf) == True`, and Qalb only substitutes
            #    weak letters for weak letters -> `_weak_eq(rf, base)`.
            #  * MUDAAF: only `mudaaf_pats3` (16 patterns) can yield length-3 bare strings; cached per root.
            rklass = _TasrifRoot.klass(rf)
            if salim_wz3:
                if rklass == 'SALIM':
                    return salim_wz3 if rf == base else None
                if rklass != 'MUDAAF':
                    return salim_wz3 if _weak_eq(rf, base) else None
            forms3 = genform3_cache.get(rf)
            if forms3 is None:
                pats_check = mudaaf_pats3 if rklass == 'MUDAAF' else weak_pats3
                seen_g = set()
                fl = []
                for w in pats_check:
                    g = gen_fn(rf, w)
                    if g and len(g) == 3 and g not in seen_g:
                        seen_g.add(g)
                        fl.append((w, g))
                forms3 = tuple(fl)
                genform3_cache[rf] = forms3
            for w, g in forms3:
                if _weak_eq(g, base):
                    return w
            return None

        # Exact mathematical equivalence:
        # `calculate_roots(variant)` preserves length for len(variant) >= 3 (capped at 5), and this
        # loop only accepts `len(rf) == 3`. Thus only `len(base) == 3` can ever produce a 3-letter root,
        # which occurs iff `cost == len(s) - 3` for `3 <= len(s) <= 5` (where `s = calc_normalise(sk)`).
        # Partitioning splits by cost = 0, 1, 2 preserves exact `(pre, suf, base)` order within each
        # cost tier while allowing immediate early exit whenever `best_ship` (cost <= 1) is found.
        splits_by_cost = ([], [], [])
        for pre in [''] + PREFIXES:
            if pre and not clean.startswith(pre):
                continue
            rest = clean[len(pre):]
            if len(rest) < 3:
                continue
            for suf in [''] + SUFFIXES:
                if suf and not rest.endswith(suf):
                    continue
                stem = rest[:len(rest) - len(suf)] if suf else rest
                sk = strip_diac(stem)
                if len(sk) < 3:
                    continue
                s = calc_normalise(sk)
                ls = len(s)
                if ls < 3 or ls > 5:
                    continue
                splits_by_cost[ls - 3].append((pre, suf, sk, s))

        def _bases_for(s, cost):
            if cost == 0:
                return (s,)
            if cost == 1:
                return (s[1:], s[0] + s[2:], s[:2] + s[3:], s[:3])
            # cost == 2, len(s) == 5 — exact itertools.combinations(range(5), 2) order
            return (
                s[2:],
                s[1] + s[3:],
                s[1:3] + s[4],
                s[1:4],
                s[0] + s[3:],
                s[0] + s[2] + s[4],
                s[0] + s[2:4],
                s[:2] + s[4],
                s[:2] + s[3],
                s[:3],
            )

        best_ship, best_ship_key = None, None
        deferred_new = ([], [])

        # Passes cost = 0 and cost = 1: find `best_ship` first; defer `_full_generation_count` unless `best_ship is None`.
        for cost in (0, 1):
            seen_cost = set()
            for pre, suf, sk, s in splits_by_cost[cost]:
                pre_o = pre or None
                suf_o = suf or None
                aff = len(pre) + len(suf)
                for base in _bases_for(s, cost):
                    folded = _fold_to_record(base)
                    variants = (base,) if folded == base else (base, folded)
                    for variant in variants:
                        for r in _roots(variant):
                            rf = _fold_to_record(r)
                            if len(rf) != 3:
                                continue
                            strength = self._real_root(rf)
                            if strength < self.LEXICON:
                                continue
                            # Once `best_ship` is set, non-ATTESTED roots can never update `best_ship`
                            # and `best_new` is never returned.
                            if best_ship is not None and strength != self.ATTESTED:
                                continue
                            dup = (pre_o, rf, suf_o)
                            if dup in seen_cost:
                                continue
                            wz = _match_wz3(rf, base)
                            if wz is None:
                                continue
                            seen_cost.add(dup)
                            if strength == self.ATTESTED:
                                key = (-cost, 1, self._root_kathra(rf), -aff)
                                if best_ship_key is None or key > best_ship_key:
                                    best_ship_key = key
                                    best_ship = (pre_o, rf, wz, suf_o)
                            if best_ship is None:
                                deferred_new[cost].append((pre_o, rf, wz, suf_o, sk, strength, aff))
            if best_ship is not None:
                if self._root_kathra(best_ship[1]) < self.RESCUE_MIN_SHIPPED_KATHRA:
                    self.stats['rescue_abstained'] = self.stats.get('rescue_abstained', 0) + 1
                    return None
                return best_ship

        # `best_ship` is None after cost 0 and cost 1 -> evaluate `best_new` in strict cost = 0, 1, 2 order.
        best_new, best_new_key = None, None
        for cost in (0, 1):
            for pre_o, rf, wz, suf_o, sk, strength, aff in deferred_new[cost]:
                nw = self._full_generation_count(rf, sk)
                if nw <= 0:
                    continue
                if not (strength == self.ATTESTED
                        or (cost == 0
                            and nw >= self.RESCUE_LEX_NWAZN
                            and self._root_kathra(rf) >= self.RESCUE_LEX_KATHRA)):
                    continue
                key = (-cost, 1 if strength == self.ATTESTED else 0, self._root_kathra(rf), -aff)
                if best_new_key is None or key > best_new_key:
                    best_new_key = key
                    best_new = (pre_o, rf, wz, suf_o)
            if best_new is not None:
                return best_new

        # Pass cost = 2 (only reached if neither cost 0 nor cost 1 yielded any reading)
        seen_c2 = set()
        for pre, suf, sk, s in splits_by_cost[2]:
            pre_o = pre or None
            suf_o = suf or None
            aff = len(pre) + len(suf)
            for base in _bases_for(s, 2):
                folded = _fold_to_record(base)
                variants = (base,) if folded == base else (base, folded)
                for variant in variants:
                    for r in _roots(variant):
                        rf = _fold_to_record(r)
                        if len(rf) != 3:
                            continue
                        if self._real_root(rf) != self.ATTESTED:
                            continue
                        dup = (pre_o, rf, suf_o)
                        if dup in seen_c2:
                            continue
                        wz = _match_wz3(rf, base)
                        if wz is None:
                            continue
                        seen_c2.add(dup)
                        nw = self._full_generation_count(rf, sk)
                        if nw <= 0:
                            continue
                        key = (-2, 1, self._root_kathra(rf), -aff)
                        if best_new_key is None or key > best_new_key:
                            best_new_key = key
                            best_new = (pre_o, rf, wz, suf_o)
        return best_new

    def _closed_split(self, clean):
        """(prefix, particle, suffix) if the whole word is function words, else None."""
        s = strip_diac(clean)
        for pre in [''] + PRE_CLOSED:
            if pre and not s.startswith(pre):
                continue
            rest = s[len(pre):]
            if not rest:
                continue
            if rest in self._closed:
                if pre in SINGLE_PREPS:
                    # A BARE PREPOSITION IS NOT SELF-SUFFICIENT.  Ibn Malik (Tashil al-Fawa'id)
                    # gives the reason exactly: «وخص الجر بالاسم لأن عامله لا يستقل» -- the
                    # jarr-operator does not stand on its own.  So ب+هل، ك+انت، س+ان are not words.
                    continue
                # و and ف MAY enter upon a harf: Sibawayh «والواو تدخل على هل»; al-Mubarrad
                # «إنما الواو تدخل عليهن ... وهل ... وكيف ... ومتى ... وأين»; al-Zajjaji «فإن دخل
                # عليها الواو أو الفاء».  PARTIAL: stated for named particles, not as a general
                # rule -- and Ibn Jinni's own examples give «فلم تجبني» and «فقد أجبتك».
                return (pre or None, rest, None)
            # THE PRONOMINAL SET IS SIBAWAYH'S OWN ENUMERATION (Al-Kitab, باب علامة المضمرين
            # المنصوبين): «الكاف التي في رأيتك، وكما التي في رأيتكما، وكم ... وكن ... والهاء
            # التي في رأيته ... ورأيتها ... ورأيتهما ... ورأيتهم ... ورأيتهن ... ونى ... ونا».
            for suf in PRON_SUFFIXES:
                if not rest.endswith(suf) or len(rest) <= len(suf):
                    continue
                core = rest[:-len(suf)]
                if core in self._closed:
                    return (pre or None, core, suf)
                # AL-QALB, NOT AL-HADHF -- the sources say the alif is TURNED INTO ya', not
                # deleted.  Ibn 'Usfur (Sharh Jumal al-Zajjaji): «إن العرب قد تقلب الألف ياء مع
                # المضمر في نحو: عليه وإليه ولديه».  Al-Zajjaji (Huruf al-Ma'ani, لدى): «ومع
                # المضمر تنقلب ياء تقول لدى زيد ولديك».  Abu Hayyan: «وقلبت ألفه ياء لإضافته إلى
                # المضمر، كما قلبوا في عليك ولديك».  I had written "the alif is dropped" and
                # offered ما + ه -> مه, which no source supports.
                if core[-1] in 'يىا' and core[:-1] + 'ى' in self._closed:
                    return (pre or None, core[:-1] + 'ى', suf)
                # a bare preposition with a pronoun stays one closed token: بها، له، فيه
                if core in SINGLE_PREPS:
                    return (pre or None, rest, None)
        return None

    #: person/number suffixes of the madi.  This is the set used by key 4 (the ajwaf elides before
    #: any of them) and it is Sibawayh's own pronominal enumeration: ـتُ ـتَ ـتْ ـتُمَا ـتُمْ ـتُنَّ
    #: ـنَا ـنَ ـوا.
    PERSON_SUFFIXES = ('تما', 'تم', 'تن', 'ت', 'نا', 'ن', 'وا')

    #: the suffixes a WHOLE-SURFACE 3-radical root may be read as ABSORBING (the trigger for the
    #: al-'Ayn early-return exception).  Deliberately just the ta'.  The bare nūn is NOT safe
    #: here: حسن, ضمن and الكون all end in ن and are sound roots read at face value, and admitting
    #: ن flipped them (حسن -> حوس, الكون -> الك) in the measured census.  The task's defect and
    #: Ibn Jinni's own exemplars -- «قلت وبعت وخفت» -- are all the ta'.
    ABSORBABLE_SUFFIXES = ('ت',)

    def _suffix_absorbed(self, clean, base):
        """True iff the greedy reading took the WHOLE stem as its root while that stem ends in a
        person suffix -- i.e. the suffix was read as a RADICAL, not as an affix.

        This is the trigger for the one exception to the al-'Ayn early return, so it is kept as
        narrow as the measured defect: the base must carry NO suffix of its own (so the "root" is
        the entire stem), the root must equal that stem, and what is left after removing the suffix
        must still be a viable 2-radical stem.  MODE 2 ONLY -- mode 1 is closed-class-only and must
        not reach the candidate search at all.
        """
        if self.mode < 2:
            return False
        bp, br, bw, bs = base
        if not br or bs:
            return False
        sc = strip_diac(clean)
        p = strip_diac(bp or '')
        if p and not sc.startswith(p):
            return False
        stem = sc[len(p):]
        if len(stem) < 3 or strip_diac(br) != stem:
            return False
        return any(stem.endswith(s) and len(stem) - len(s) >= 2 for s in self.ABSORBABLE_SUFFIXES)

    def _surface_as_root(self, clean, base):
        """The reading is discounted at key 4b iff it is the ABSORBED one AND al-'Ayn attests it.

        These are the same decision, so they are computed together.  We override al-'Ayn's early
        return only for a person-suffixed whole-surface string (قلت, خفت, صمت are in the record,
        but as the 1st-person verb, not as a derivation); symmetrically, only THAT reading's
        surface count may not be reused as root evidence.  A whole-surface root al-'Ayn does NOT
        attest keeps its frequency untouched: ثبت (count 3,234) is read at face value and must not
        lose to ثوب (920), which is exactly what a blanket `root == stem` guard did.
        """
        return (self._suffix_absorbed(clean, base)
                and self._real_root(base[1]) == self.ATTESTED)

    def decompose(self, word, base=None):
        base = _greedy(self.tok, word) if base is None else base
        if self.engine is None:
            return base
        self.stats['calls'] += 1
        clean = self.tok.clean_arabic(word)
        if not clean:
            return base
        if strip_diac(clean) in INDECLINABLE_NAMES or NAME_WORD.match(strip_diac(clean)):
            return base                   # a name, not a root-and-pattern word
        # only re-segment when the greedy result claims a ROOT; particles are already fine
        bp, br, bw, bs = base
        if not br:
            # THE RESCUE PATH (FIX 1).  The greedy reading has NO root.  Before this branch existed
            # the validator gave up here, which is why 28.56% of the QAC gold set was IDENTICAL in
            # every mode: the validator never ran on those words.  Mode 1 stays closed-class-only,
            # so its byte-identity with the greedy reading is preserved.
            if self.mode >= 2:
                rescued = self._rescue(clean)
                if rescued is not None:
                    self.stats['rescued'] = self.stats.get('rescued', 0) + 1
                    return rescued
            return base
        if bw is None and bp is None and bs is None:
            return base
        # THE CLOSED CLASS.  A function word has no root, so no root-and-pattern reading may be
        # manufactured for it.  This runs even when the greedy read the whole word as one root:
        # مني is من + ي, not a root.  The case it must NOT break -- كان read as «ك + ان» -- is
        # handled inside _closed_split, which refuses to strip a bare preposition without a
        # pronoun, so dropping the earlier whole-word gate is safe.
        closed = self._closed_split(clean)
        if closed is not None:
            pre, particle, suf = closed
            # ------------------------------------------------------------------------------------
            # FIX 5 (ROUND 2): THE POSITIVE-EVIDENCE GATE, CLOSED-CLASS PATH.
            #
            # This return used to be unconditional, so it ran BEFORE any evidence test in
            # decompose().  That is how a function-word reading with nothing behind it displaced a
            # root the greedy tokenizer had already produced: كل (gold كلل, mode 2 -> كل),
            # ثمنا (gold ثمن -> ثم), لعنهم (gold لعن -> عن), هلك (gold هلك -> هل), فلك (gold فلك
            # -> لك), وهن (gold وهن -> هن), المن (gold منن -> من).  Of the 508 measured
            # mode-0-EXACT -> mode-2-WRONG regressions, 298 are this single return.
            #
            # The rule is the same one the candidate loop already states -- "re-segment only on
            # POSITIVE evidence": `_real_root` is the oracle, and ATTESTED (al-'Ayn enters it) /
            # LEXICON (the blueprint's 9,013-root lexicon) are evidence while UNKNOWN (the sources
            # are silent) and MUHMAL (al-'Ayn condemns it) are not.  A closed word with no
            # evidence cannot manufacture a reading over a root the greedy reading found.
            #
            # MODE 2 ONLY (the `self.mode >= 2` conjunct).  Mode 1 IS the closed class and its
            # measurement (47.25 / 52.56) must stay byte-identical, so it keeps this return
            # unconditional.
            # ------------------------------------------------------------------------------------
            if self.mode >= 2 and not (particle
                                       and self._real_root(particle) in (self.ATTESTED,
                                                                        self.LEXICON)):
                self.stats['evidence_refused'] = self.stats.get('evidence_refused', 0) + 1
                return base
            self.stats['closed_class'] += 1
            return (pre, particle, None, suf)
        # AL-'AYN ALREADY VOUCHES FOR THE GREEDY ROOT -> do not touch it.  Without this the
        # calculator happily replaced an attested root with another attested one: أصل -> صول,
        # بالعين عين -> بلع, لتكون كون -> وتك.  A re-segmentation must be a RESCUE of a reading
        # the sources do not support, never a swap between two they do.
        #
        # ONE EXCEPTION, MODE 2 ONLY, AND IT IS THE WHOLE POINT OF THE ELIDED+SUFFIXED PATH.
        # When the greedy took the ENTIRE surface as its root while the surface ends in a person
        # suffix, that "root" is not a derivation: it is the surface with the suffix ABSORBED as
        # a radical.  خفت is the 1st person of خاف, so the final ت is the مضمر, not a radical --
        # and al-'Ayn attests خفت, قلت, صمت as roots, so the early return was protecting the
        # wrong reading.  Ibn Jinni states the deletion for exactly these surfaces: «لما سكنت عين
        # فعلت ولامه حذفوا العين البتة فقالوا: قلت وبعت وخفت، ولم يقولوا: قولت ولا بيعت ولا
        # خيفت».  The split reading is ADMITTED TO COMPETE, not imposed: it still has to win the
        # ordinary ranking, and _candidate_roots is untouched.  Mode 1 returns False from
        # _suffix_absorbed, so its byte-identity is preserved.
        absorbed = self._suffix_absorbed(clean, base)
        if self._real_root(br) == self.ATTESTED and not absorbed:
            # ---------------------------------------------------------------------------------
            # FIX R4-A: THE PREFIXED WEAK-FINAL RELEASE.
            #
            # This return is why al-'Ayn's own entry INERTS the validator: 22,279 words never
            # reach the candidate loop, 3,486 of them WRONG.  It exists for a real reason -- a
            # re-segmentation must not SWAP one attested root for another (أصل -> صول,
            # بالعين -> بلع) -- so it may not simply be removed: a full release recovers 570
            # WRONG words but moves 245 correct ones to WRONG (round4/r4_jobA_exp.py).
            #
            # Where the baseline root CANNOT be the root of this word the return must not bind.
            # Measured discriminator: the baseline reading carries a PREFIX and its root ends in
            # a WEAK letter (و/ي/ا/ى).  In that shape the greedy reading has either taken a
            # clitic INTO the root or read a naqis/hollow final off the surface:
            #   كفروا  base ('ك','فرا', …)  gold كفر   (the ك is a radical, not a prefix)
            #   الدنيا base ('ال','دنا', …) gold دنو
            #   الربوا base ('ال','ربا', …) gold ربو
            #   وزنوا  base ('و','زنا', …)  gold وزن
            # Measured on QAC gold: 196 recovered, 0 currently-correct words lost; a surface-group
            # holdout is 0-loss on both halves.  The reading is ADMITTED TO COMPETE, never
            # imposed -- it must still win the ordinary ranking, and `_candidate_roots` is
            # untouched.  Every other baseline still returns here exactly as before.
            # ---------------------------------------------------------------------------------
            if not (bp and strip_diac(br)[-1:] in ('و', 'ي', 'ى', 'ا')):
                if self.mode >= 2 and bw == 'فَعَلَ' and attested_nominal_pattern is not None:
                    nom_wz = attested_nominal_pattern(br)
                    if nom_wz is not None:
                        return (bp, br, nom_wz, bs)
                return base
        if self.mode < 2:
            return base                    # closed-class-only mode: no root is re-assigned
        self.stats['root_reseg'] += 1

        # THE BASELINE GETS NO ROUND-TRIP BONUS. The analyser read the root FROM the word, so
        # regenerating it is vacuous -- every 3-letter word "round-trips" its own root. The
        # round trip is only informative for a SPLIT candidate, where the residue must generate
        # the stem. Awarding it to the baseline is what let kamm win over fa- + kam.
        # THE BASELINE IS RANKED BY THE SAME PROCEDURE, not given a free 0.  Its stem is the
        # surface minus its own clitics, so its al-haml 'ala al-asl count is meaningful.
        _bp, _bs = bp or '', bs or ''
        _bstem = clean[len(_bp):len(clean) - len(_bs)] if len(clean) > len(_bp) + len(_bs) else clean
        best = base
        best_key = self._rank(_bp, _bstem, _bs, br, bw, strip_diac(_bstem) in PARTICLES,
                              surface_as_root=self._surface_as_root(clean, base))
        for pre in [''] + PREFIXES:
            if pre and not clean.startswith(pre):
                continue
            rest = clean[len(pre):]
            if len(rest) < 2:
                continue
            for suf in [''] + SUFFIXES:
                if suf and not rest.endswith(suf):
                    continue
                stem = rest[:len(rest) - len(suf)] if suf else rest
                if len(strip_diac(stem)) < 2:
                    continue
                try:
                    p, r, w, s = _greedy(self.tok, stem)
                except Exception as exc:
                    # VISIBILITY: a _greedy failure dropped one candidate stem per iteration; a
                    # systematically broken tokenizer would have been invisible here.  Skipped.
                    _warn_once('greedy', f'tokenizer _decompose_greedy({stem!r}) raised: {exc!r}')
                    continue
                if not r:
                    continue
                # the tokenizer's own reading, plus every root al-Khalil's calculation reaches
                # for this stem -- including the ones whose radical was elided
                # A MUdARI'A PREFIX BELONGS TO THE WAZN.  يَفْعُلُ already contains its ي, so
                # reading يشذ as ي + شذ and then a different wazn double-counts the same letter:
                # it turned root شذذ into شوذ.  Reject a prefix that the stem's own wazn owns.
                if pre and bw and bw[0] in MUdARIA_LITERAL and pre[-1] == bw[0]:
                    continue
                is_part = strip_diac(stem) in PARTICLES
                if is_part:
                    readings = [(r, w)]      # a particle has no radicals to calculate from
                else:
                    readings = [(r, w)] + [c for c in self._candidate_roots(stem, w)
                                           if c != (r, w)]
                # CONSERVATIVE RULE: re-segment only on POSITIVE evidence -- the new residue's
                # root must be attested in al-'Ayn. Requiring merely "not condemned" lets a
                # nonsense root through whenever it is simply uncovered by the (partial) table,
                # which is how kuntu became ka + n-t-t.
                # a PARTICLE residue is its own evidence -- it is not a triliteral root, so the
                # root-attestation gate must not apply to it (that is why fa- + kam was skipped)
                for r2, w2 in readings:
                    if not r2:
                        continue
                    if not is_part:
                        # POSITIVE EVIDENCE, and al-'Ayn's own entry is what counts.  Admitting
                        # LEXICON-level evidence let the lexicon's junk (نتت، كمم، عنن) through
                        # on 22% of corpus words; requiring an actual al-'Ayn entry makes the
                        # validator change a word only when the sources vouch for the new root.
                        if self._real_root(r2) != self.ATTESTED:
                            continue
                        # THE ROUND TRIP IS THE VALIDATION, so a reading that cannot produce
                        # the stem it was read from must not replace the baseline at all.
                        # Raising al-'Ayn's weight to +8 was otherwise enough for مَفْعَل on
                        # مدرسة -- which generates مدرس, not مدرسة -- to displace the correct
                        # split, silently dropping the ta' marbuta from the output stream.
                        if not self._generates(stem, r2, w2):
                            continue
                    # THE SURFACE-AS-ROOT READING CANNOT WIN ON ROOT FREQUENCY.  The baseline's
                    # own reading re-enters this loop as a candidate when pre/suf are empty, so
                    # the flag must be computed per READING, not once for the baseline; otherwise
                    # the duplicate (قلت as root قلت) restores the 15,813 that key 4 had already
                    # counted and beats the correct قول.  _suffix_absorbed is True only for a
                    # whole-surface root on a person-suffixed word, so nothing else is touched.
                    key = self._rank(pre, stem, suf, r2, w2, is_part,
                                     surface_as_root=self._surface_as_root(
                                         clean, (pre or None, r2, w2, suf or None)))
                    if key > best_key:
                        best_key, best = key, (pre or None, r2, w2, suf or None)
        if self.mode >= 2 and best[2] == 'فَعَلَ' and attested_nominal_pattern is not None:
            nom_wz = attested_nominal_pattern(best[1])
            if nom_wz is not None:
                best = (best[0], best[1], nom_wz, best[3])
        # ========================================================================================
        # FIX 5 (ROUND 2): THE POSITIVE-EVIDENCE GATE FOR AN OVERRIDE.
        #
        # The candidate loop above already refuses a reading al-'Ayn does not ATTEST, but two paths
        # reach the winner without that test: `_closed_split` returns a function-word reading
        # directly, and a PARTICLE reading inside the loop skips the gate by design.  Measured on
        # QAC gold (50,268 words, entry point decompose_arabic_word), refusals of this shape are 300
        # words that mode 2 turned EXACT -> WRONG while mode 0 was EXACT: كل (gold كلل, mode 0 كلل,
        # mode 2 كل), جنت (gold جنن -> جون), لعنهم (gold لعن -> عن), هلك (gold هلك -> هل),
        # ثمنا (gold ثمن -> ثم), للحق (gold حقق -> لحق), يصدون (gold صدد -> وصد).
        #
        # THE RULE -- "re-segment only on POSITIVE evidence", the doctrine already stated at the
        # candidate loop -- applied to the winner: ATTESTED (al-'Ayn enters it) and LEXICON (the
        # blueprint's 9,013-root lexicon) are evidence; UNKNOWN (the sources are silent) and MUHMAL
        # (al-'Ayn condemns it) are not.  Mode 2 only: mode 1 returned above.
        #
        # A MUDA''AF-KEYED GUARD WAS MEASURED AND REFUSED.  It covers 442 of the 508, but it also
        # blocks the muda''af reading on 951 words where that reading is itself WRONG and mode 2
        # fixes it (قل: greedy قلل -> correct قول, 297; كنتم: كنن -> كون, 188; الناس: نسس -> انس,
        # 182; كنت: كنن -> كون, 51) -- net -509 words, and it breaks the 6-verb obligation.
        # The regressions and those gains are locally identical; only the REPLACEMENT's evidence
        # separates them (build/analyzer_improvement/criterion3.py, G2/G3: 300 refused, 0 lost).
        # ========================================================================================
        if best != base and best[1] and self._real_root(best[1]) not in (self.ATTESTED,
                                                                        self.LEXICON):
            self.stats['evidence_refused'] = self.stats.get('evidence_refused', 0) + 1
            return base
        if best != base:
            self.stats['changed'] += 1
            if self.verbose:
                print(f'  {word}: {base} -> {best}')
        return best


# --------------------------------------------------------------------------------------------
# module-level API: what the tokenizer calls
# --------------------------------------------------------------------------------------------
_CACHE = {}


MODES = {'0': 0, '': 0, 'off': 0, 'false': 0, 'no': 0,
         '1': 1, 'closed': 1, 'true': 1, 'yes': 1, 'on': 1,
         '2': 2, 'full': 2, 'root': 2}


def mode():
    return MODES.get(os.environ.get('ROOTFORMER_VALIDATED_SEG', '2').lower(), 0)


def enabled():
    # DEFAULT ON, AT MODE 2 (FIX 3).  This used to default off because mode 2's error rate had
    # never been measured against a gold set.  It has now: on 50,268 QAC gold-rooted words mode 2
    # scores 67.78 % normalized against 53.01 % for the validator off and 52.56 % for the old
    # mode-1 default, with FAILED at 12.30 % against 28.56 %.  See the MODES block at the top of
    # this file.  ROOTFORMER_VALIDATED_SEG=0 restores the pure greedy reading.
    return mode() > 0


def _record_path():
    p = os.environ.get('ROOTFORMER_ATTEST_RECORD')
    if p:
        return p
    # TREE-RELATIVE FIRST (FIX 4).  A copy of this module that does not sit in `src/models`
    # (e.g. build/validated_segmentation.py) has a different _HERE.parent, and the old list made it
    # return None -- i.e. the al-'Ayn evidence silently vanished and the copy DEGRADED.  Resolving
    # against the discovered tree root keeps every copy on the same evidence base.
    for cand in (_TREE / 'src' / 'data' / 'khalil_attest_v4.json',
                 _TREE / 'data' / 'khalil_attest_v4.json',
                 _HERE.parent / 'data' / 'khalil_attest_v4.json',
                 _HERE / 'data' / 'khalil_attest_v4.json',
                 Path('/nonexistent_legacy_path')):
        if cand.exists():
            return str(cand)
    return None


def _greedy(tok, word):
    """The tokenizer's own analyse, bypassing the patched entry point so this cannot recurse."""
    f = getattr(tok, '_decompose_greedy', None)
    return f(word) if f is not None else tok.decompose_arabic_word(word)


def validator(tok):
    """One validator per tokenizer, built lazily -- the record is 360 KB and the engine is cheap,
    but a tokenizer may be constructed many times in one process."""
    if not enabled():
        return None
    v = _CACHE.get(id(tok))
    if v is None:
        try:
            v = ValidatedSegmentation(tok)
        except Exception as exc:
            # VISIBILITY: the validator is built lazily and the failure is cached, so without
            # this line the ENTIRE validation layer disappeared for the whole run in silence.
            # Default (False -> no validator) is unchanged.
            print(f'[validated_segmentation] validator construction failed, the greedy tokenizer '
                  f'is used unchanged: {exc!r}', file=sys.stderr)
            v = False                      # remember the failure; do not retry per word
        _CACHE[id(tok)] = v
    return v or None


def validated_decompose(tok, word, base):
    """Entry point used by the tokenizer.  Returns `base` unchanged whenever validation is off,
    unavailable, or inapplicable -- so the failure mode is always the previous behaviour."""
    v = validator(tok)
    if v is None:
        return base
    try:
        return v.decompose(word, base)
    except Exception as exc:
        # VISIBILITY: this is the outermost guard on the shipped path; swallowing a decompose bug
        # per word made the fallback to the greedy reading look like a normal result.  Still base.
        _warn_once('decompose', f'decompose({word!r}) raised, greedy reading returned: {exc!r}')
        return base
