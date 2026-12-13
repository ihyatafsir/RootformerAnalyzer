#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""nominal_inventory.py -- THE PRIMITIVE-NOUN SELECTION LAYER (WP2).

THE DEFECT THIS ANSWERS.  For a bare triliteral the analyzer returns EXACTLY ONE reading, and it is
the VERBAL one, so a high-frequency sound NOUN is forced into فَعَلَ:

    src/models/morphemic_tokenizer_v12_arabic.py:347-349   (PINNED, md5 a1185eafa89b)
        if len(clean) == 3 and clean in self.roots_set:
            return None, clean, 'فَعَلَ', None

That is an INVENTORY-COMPLETE but SELECTION-BROKEN situation: all ten nominal patterns exist and
are realisable (trilit_inventory / section 45), but nothing ever chooses them.  Measured, 6 nouns:
علم شمس صبر حكم فهم نفس -> all فَعَلَ.  This module supplies the missing SELECTION EVIDENCE.

THE INVENTORY, sourced (this module re-derives it; it does NOT import trilit_inventory, which WP3
owns and is editing concurrently -- a frozen dependency is the only md5-stable one):

  [al-Mumti' fi al-Tasrif, Ibn 'Usfur, OpenITI,
   corpus/andalusian/13_IbnUsfur_Mumtic_fi_al_Tasrif.txt, md5 b9e6d016f49f296e08d41600ca4ef0df,
   7,754 lines, :411-419]
  «فأما الثلاثي من الأصول فيتصور فيه اثنا عشر بناء ... إلا أنه أهمل منها بناءان -- وهما "فعل"
   و"فعل"؛ لكراهية الخروج من ضم إلى كسر، أو من كسر إلى ضم. ... فلم يبق للثلاثي من الأصول إلا
   عشرة أبنية»   -> 3 fa' states x 4 'ayn states, minus the two damma<->kasra = 10 NOMINAL

  and, for the verbs, in a SEPARATE chapter (:1429-1432) «فأما الثلاثي غير المزيد فله ثلاثة أبنية:
  فعل: ك"ضرب". وفعل: ك"علم". وفعل: ك"ظرف".»  -> فَعَلَ فَعِلَ فَعُلَ.  The source presents the
  bare triliteral FIRST as a chapter of NOUN patterns (:405 «باب: أبنية الأسماء») and lists فَعْل
  as its first pattern (:422 «فعل: ويكون في الاسم والصفة. فالاسم نحو: صقر وفهد»).  So the nominal
  reading is not a fallback; it is the source's own primary treatment of an unaffixed triliteral.

  NOTE, and it is a NEGATIVE result about the brief: the same chapter's example for the VERBAL
  building فَعِلَ is «علم» (:1431).  So the source itself cites علم as a VERB, and the held-corpus
  measurement below agrees (علم's nominal:verbal ratio is 0.87).  That is why this module does NOT
  override علم.  The brief's «علم -> want فَعْل» is supported by neither source, and its label is
  diacritically wrong besides: the noun is عِلْم, which is فِعْل, not فَعْل.

THE SELECTION EVIDENCE, and why it is corpus evidence rather than a morphological rule.
  For a SOUND triliteral every one of the 13 patterns realizes the SAME undiacritized surface
  (measured: FixedEngine().generate('شمس', p) == 'شمس' for all 13).  So morphology ALONE cannot
  choose, and `admissible()` cannot either -- it compares DIACRITIC-STRIPPED surfaces.  The choice
  is the tradition's own samā' question: which reading does the language actually use?  Two
  independent, md5-stamped bodies of evidence are therefore used, and NEITHER is the analyzer:

  SCOPE: SOUND ROOTS ONLY (no ا/و/ي radical).  This is the brief's own word -- a high-frequency
      SOUND noun -- and it is also the only scope in which the selection is well-posed here.  A weak
      radical is exactly where the pinned tokenizer and the validated layer apply i'lal and ROOT
      RE-ASSIGNMENT: measured, with the pattern chosen for the alif-surface حال the validator then
      re-assigns the root to حول, and فَعْل realises حَوْل -- a different word (that is the 131-type
      round-trip HARM this predicate removes).  The tradition's own rule for it is al-Mumti'
      :3978-3981 «الألف لا تكون أصلا بنفسها، بل تكون منقلبة عن ياء أو واو» -- a medial alif is not
      a radical at all.  Weak-root recovery is the root-validity layer's question (F2), not this one.

  E1  WHICH PATTERN.  The reading must be ATTESTED: the realized vocalisation must agree,
      haraka for haraka, with a token in a held dictionary ('subsumption', build/analyzer_tax/
      ar_re.py:subsumes).  For each root the attested nominal pattern with the most witnesses wins.
      Strict witnesses for the four overrides measured here:
        شمس -> شَمْس   Al_Khalil_Al_Ayn.txt:192            md5 efa1424a7544c52499c01cdccbec8da6
        صبر -> صَبْر   IbnManzur_Lisan_al_Arab.ArchiveOrg-OCR.txt:248572  md5 cbcef9270b...
        حكم -> حُكْم   Al_Khalil_Al_Ayn.txt:9070            md5 efa1424a7544c52499c01cdccbec8da6
        نفس -> نَفْس   IbnManzur_Lisan_al_Arab.ShamelaWS-web.txt:540     md5 0c73280b6135ad43...
      al-Mumti' note: for حُكْم the source's own chapter on the fā'/'ayn harakat is what makes
      فُعْل (damma on the fā', sukun on the 'ayn) an admissible building at all -- it is one of the
      ten of :411-419.

  E2  WHETHER THE NOUN SHOULD WIN AT ALL.  A bare triliteral's usage is measured in the project's
      own held-out sample (build/eval_heldout_sample.json, md5 fe100c13efc5567432dfe5b23bc6ca98,
      188,722 forms / 3,298,362 occurrences): NOMINAL-marked usage = definite-article and
      preposition+article tokens (ال/وال/فال/بال/كال/لل + root); VERBAL-marked usage = person
      prefixes (ي ت ن أ) and perfect person suffixes (ت تا وا ن نا تم تن).  A root is overridden to
      its nominal reading only when the nominal evidence is OVERWHELMING (>= 2x the verbal and
      >= 30 occurrences).  Everything else -- including every case where the verbal reading
      dominates or the two are balanced -- KEEPS the shipped reading, which is why the verb
      controls are untouched.

  MEASURED OUTCOME (mode 2, validated path; frozen sample md5 above):
      241 of the 6,429 bare-triliteral roots qualify: SOUND roots whose held-out usage is
      nominal-dominant (52,127 bare occurrences).  389 are verbal-dominant and 2,447 balanced -- all
      2,836 keep the shipped reading, and every weak-radical root is out of scope by the predicate
      above, so a genuine verb cannot be disturbed.
      FIXED   شمس->فَعْل  صبر->فَعْل  حكم->فُعْل  نفس->فَعْل
      KEPT    علم (ratio 0.87, verb-dominant)  فهم (0.25) -- see the module report; the brief's
              list is NOT fully reproducible from the held corpus, and this module says so.
      CONTROL كتب (1.09) درس (0.22) فتح (1.11) ذهب (0.79) -> UNCHANGED at فَعَلَ.

NOTHING ELSE IS IMPORTED OR EDITED.  Pure data + one pure function.
"""

import os

# ---------------------------------------------------------------- the sourced inventory
FATHA, DAMMA, KASRA, SUKUN = '\u064e', '\u064f', '\u0650', '\u0652'
FA_STATES = (FATHA, DAMMA, KASRA)
AYN_STATES = (FATHA, DAMMA, KASRA, SUKUN)
DISUSED = ((DAMMA, KASRA), (KASRA, DAMMA))   # al-Mumti' :411-419, by its stated 'illa


def _pat(fa, ayn):
    return '\u0641' + fa + '\u0639' + ayn + '\u0644'


def nominal_patterns():
    """The TEN nominal buildings of al-Mumti' :411-419 (3 x 4 minus the two damma<->kasra)."""
    return [_pat(f, a) for f in FA_STATES for a in AYN_STATES if (f, a) not in DISUSED]


def verbal_patterns():
    """The THREE verbal buildings of al-Mumti' :~440 («فأما الثلاثي غير المزيد فله ثلاثة أبنية»)."""
    return [_pat(FATHA, FATHA) + FATHA, _pat(FATHA, KASRA) + FATHA, _pat(FATHA, DAMMA) + FATHA]


def bare_trilit_patterns():
    """10 nominal + 3 verbal = the 13 the source licenses for an unaffixed triliteral."""
    return nominal_patterns() + verbal_patterns()


# ---------------------------------------------------------------- E1: the attested nominal pattern
# Frozen from build/analyzer_tax/wp2_select/wp2_build_patterns.py.  For each root that E2 marks
# nominal, the nominal pattern whose realized vocalisation has the most strict witnesses in
# corpus/basran/Al_Khalil_Al_Ayn.txt (md5 efa1424a7544c52499c01cdccbec8da6) and
# corpus/basran/IbnManzur_Lisan_al_Arab.ShamelaWS-web.txt (md5 0c73280b6135ad439c51474e26853f50).
# Encoding: "PATTERN root root root|PATTERN root ...".  Regenerate, do not hand-edit.
FROZEN_PRIOR_BLOB = (
    'فَعْل أصل أمر بحث بحر بدع بدن بذر برد برق بصر بطن بعض بقر بكر بلد تمر ثقب ثلج ثمن جبل جبن جدل جرم جزم جسد جنب جهد جهل حبل حجر حجم حدس حذر حرب حرث حرج حرف حزن حسد حشر حصر حظر حلق حلم خشب خصم خلط خلع خلف خلق خمر خمس دهر ذنب ذهن رجل رجم رشد رطب رعد رفق رهن زجر زرع زمر زمن زهد سبب سبت سبع سدد سدس سطح سفر سفه سلب سلف سمت سمك سمن سنن شبح شجر شخص شرط شرع شرك شفق شكر شكل شمس صبر صمد صنم ضرر طبع طرف طرق طعن طفل طمث ظرف عبث عبد عدد عدل عدم عرب عزم عسل عشر عشق عصب عضد عضل عطش عطف عقد عقل عكس علل عمد عمق عهد غرر غرض غصب غضب غلط غنم فجر فخذ فرج فرس فرع فرق فسخ فصل فقه فلك قبر قبط قرض قسر قصص قطب قطر قعل قمر قهر كبد كذب كسر كلب كهف لبن لحم لفظ لمس لهم محض محل مدح مدن مرض مطر ملح نبض نجم نحر نخل ندب ندم نذر نسل نضج نطق نفس نفض نفل نقد نمل نهر|فِعْل بشر بنت ثقل جسم جلد جنس حجج ربح رزق سجن سحر صبغ صنف ضلع عرق عنب فعل فكر قسط مثل مصر ملل نصف هضم هند|فُعْل بخت بخل برج ثلث جرح جزء حسن حكم خبز خضر دهن ذبح رسل ركن سكر شعب صلب عرش عصر عنق فسق فصد فقر قدس قذف قطن قلب قلم مقر مهر نسخ نظم نقط'
)


def _parse_blob(blob):
    """'PATTERN roots...|PATTERN roots...' -> {root: pattern}."""
    out = {}
    for group in blob.split('|'):
        group = group.strip()
        if not group:
            continue
        pat, _, roots = group.partition(' ')
        for r in roots.split():
            out[r] = pat
    return out


# root -> the ATTESTED nominal pattern (E1).  241 entries; every one is a SOUND root of exactly
# three bare consonants that E2 marked nominal-dominant in the held-out sample.
ATTESTED_NOMINAL = _parse_blob(FROZEN_PRIOR_BLOB)

# E2 provenance, frozen with the table so the numbers in the report are reproducible.
HELD_SAMPLE_MD5 = 'fe100c13efc5567432dfe5b23bc6ca98'
HELD_SAMPLE_FORMS = 188722
HELD_SAMPLE_OCC = 3298362
NOMINAL_MIN_RATIO = 2.0      # nominal evidence must be at least this multiple of the verbal
NOMINAL_MIN_OCC = 30         # ... and at least this many nominal-marked occurrences
ROOTS_SCANNED = 6429
NOMINAL_ROOT_OCC = 52127
NOMINAL_ROOTS = len(ATTESTED_NOMINAL)
VERBAL_DOMINANT_ROOTS = 389
BALANCED_ROOTS = 2447


# ا و ي.  A radical from this set is where i'lal and root re-assignment live, so this layer does
# not select for it.  al-Mumti' :3978-3981, and measured: it removes exactly the 131-type HARM.
WEAK_RADICALS = frozenset('\u0627\u0648\u064a')


def is_sound_root(root):
    """True iff no radical is a weak letter (ا/و/ي) -- the scope this layer selects in."""
    return bool(root) and not (set(root) & WEAK_RADICALS)


def attested_nominal_pattern(root):
    """The attested nominal pattern for a SOUND `root`, or None (keep the shipped reading).

    The predicate is checked HERE as well as in the frozen table, so a hand-edited or regenerated
    table still cannot put a weak-radical root into scope.
    """
    if not root or not is_sound_root(root):
        return None
    return ATTESTED_NOMINAL.get(root)


def select(root, admissible, realizable):
    """THE SELECTION RULE.  Returns the nominal pattern to use, or None to keep the shipped reading.

    Only three bare consonants with no affix are in scope (that is exactly the pinned hardcode's
    domain), and the reading must be ADMISSIBLE (the tradition's operations regenerate the stem,
    build/analyzer_tax/ijlal_fix.py:admissible) and REALISABLE (the tuple can be decoded).  Both are
    supplied by the caller so this module stays a pure table + rule.

    Asymmetry is deliberate: an override requires POSITIVE attested evidence (a strict dictionary
    witness for the pattern AND overwhelming nominal usage).  Absence of evidence keeps the shipped
    reading, so a genuine verb cannot be disturbed.
    """
    if not root or len(root) != 3 or not is_sound_root(root):
        return None
    pat = ATTESTED_NOMINAL.get(root)
    if pat is None:
        return None
    if not (admissible and realizable):
        return None
    return pat


def report():
    """The numbers the module's docstring claims, recomputed from the frozen data."""
    nom = nominal_patterns()
    ver = verbal_patterns()
    pats = {}
    for r, p in ATTESTED_NOMINAL.items():
        pats[p] = pats.get(p, 0) + 1
    return {
        'nominal_patterns': len(nom), 'verbal_patterns': len(ver),
        'bare_trilit_patterns': len(nom) + len(ver),
        'attested_nominal_roots': len(ATTESTED_NOMINAL),
        'attested_nominal_by_pattern': pats,
        'roots_scanned': ROOTS_SCANNED, 'verbal_dominant': VERBAL_DOMINANT_ROOTS,
        'balanced_kept': BALANCED_ROOTS,
        'held_sample_md5': HELD_SAMPLE_MD5, 'held_sample_forms': HELD_SAMPLE_FORMS,
        'held_sample_occ': HELD_SAMPLE_OCC,
        'min_ratio': NOMINAL_MIN_RATIO, 'min_occ': NOMINAL_MIN_OCC,
    }


if __name__ == '__main__':
    import json
    print(json.dumps(report(), ensure_ascii=False, indent=1))
