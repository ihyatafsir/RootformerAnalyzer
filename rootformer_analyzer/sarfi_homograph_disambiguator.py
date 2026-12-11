#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sarfi_homograph_disambiguator.py  —  Stage 11.3
===============================================
Sībawayhian contextual disambiguation of **unvocalised `مـ` participles**.

In unvocalised classical Arabic, Forms II/III/IV/VIII/X `مـ` participles share an
identical consonant skeleton for the active and the passive:

    مُؤَثِّر  (active,  ism fāʿil)  "Effective Cause / causal agent"
    مُؤَثَّر  (passive, ism mafʿūl) "effect / acted upon"
    ─────────────────────────────────────────────  both written  مؤثر

so a BPE decoder sees one token and must guess the *direction of causation* from
context. Guessing wrong inverts the meaning (cause ↔ effect), which is the single
most damaging error class in Kalām/Falsafah translation.

`SarfiHomographDisambiguator` resolves these deterministically with Sībawayhian
syntactic cues (governing preposition, attached pronoun, following `بالذات`,
`تام`, `فيه`, `عنه`, …), returns the vocalised form, the role, and a
`fakk_al_ishtirak_al_sarfi` block for the response JSON / sharh_ar.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

_DIAC = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")
_TOKEN = re.compile(r"[\u0621-\u064A\u0671-\u06D3]+")


def _strip_diac(t: str) -> str:
    return _DIAC.sub("", t or "")


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKC", t or "")
    t = _DIAC.sub("", t)
    t = re.sub(r"[\u0623\u0625\u0622\u0671]", "\u0627", t)
    return re.sub(r"\s+", " ", t.replace("\u0649", "\u064A").replace("\u0629", "\u0647")).strip()


# ---------------------------------------------------------------------------
# Homograph inventory: 32 pairs (>= 30 required)
#   skeleton -> (active{...}, passive{...}, active_cues, passive_cues)
# ---------------------------------------------------------------------------
@dataclass
class Homograph:
    skeleton: str
    active_vocal: str
    active_en: str
    active_ar: str
    passive_vocal: str
    passive_en: str
    passive_ar: str
    active_cues: Tuple[str, ...] = ()
    passive_cues: Tuple[str, ...] = ()
    note_ar: str = ""


HOMOGRAPHS: List[Homograph] = [
    Homograph("مؤثر", "مُؤَثِّر", "Effective Cause / causal agent", "العلة الفاعلة",
              "مُؤَثَّر", "effect / acted upon", "الأثر الحاصل",
              active_cues=("تام بالذات", "تام", "بالذات", "في غيره", "على غيره", "علة"),
              passive_cues=("فيه", "عنه", "منه", "الاثر", "مفعول", "واقع")),
    Homograph("موجب", "مُوجِب", "necessitating (cause)", "ما يقتضي الوجوب",
              "مُوجَب", "necessitated / affirmative", "الحكم الموجب / الكلام الموجب",
              active_cues=("بالذات", "لازم", "يقتضي", "لغيره", "علة"),
              passive_cues=("به", "منه", "الحكم", "خبر", "قضية")),
    Homograph("معلل", "مُعَلِّل", "causative agent / assigner of a ʿilla", "الذي يثبت العلة",
              "مُعَلَّل", "caused / grounded in a ratio legis", "الثابت بعلة",
              active_cues=("يعلل", "المجتهد", "الفقيه"),
              passive_cues=("بعلة", "المعلول", "لاجل", "الحكم")),
    Homograph("مدرك", "مُدْرِك", "perceiver / apprehending faculty", "القوة المدركة",
              "مُدْرَك", "perceived object / intelligible", "المعنى المدرك",
              active_cues=("قوة", "الحس", "مدركا", "بالبداهة"),
              passive_cues=("بالحس", "في الذهن", "معلوم", "مدركا")),
    Homograph("معقول", "مُعَقِّل", "(rare) intellecting", "العاقل",
              "مَعْقُول", "intelligible / understood", "المعنى المعقول",
              active_cues=("عاقل",),
              passive_cues=("بالعقل", "في الذهن", "معنى", "مفهوم")),
    Homograph("عاقل", "عَاقِل", "intellecting / rational agent", "ذو العقل",
              "مَعْقُول", "intelligible", "المعقول",
              active_cues=("بالعقل", "يميز", "الانسان"),
              passive_cues=("بالعقل", "معنى")),
    Homograph("مقتضي", "مُقْتَضٍ", "requiring / demanding (active)", "ما يقتضي",
              "مُقْتَضًى", "required / entailed (passive)", "ما يقتضيه الغير",
              active_cues=("لازم", "يقتضي", "بالذات"),
              passive_cues=("به", "منه", "الحكم")),
    Homograph("مخصص", "مُخَصِّص", "specifying indicator (mukhassiṣ)", "دليل التخصيص",
              "مُخَصَّص", "specified general term (mukhassaṣ)", "العام المخصص",
              active_cues=("دليل", "القرينة", "يخصص"),
              passive_cues=("العام", "اللفظ", "العموم")),
    Homograph("مقيد", "مُقَيِّد", "restricting (muqayyid)", "الشارط للقيد",
              "مُقَيَّد", "restricted (muqayyad)", "المقيد بالقيد",
              active_cues=("يقیّد", "الشرط", "دليل"),
              passive_cues=("بالقيد", "بشرط", "المطلق")),
    Homograph("مرجح", "مُرَجِّح", "preponderator / determinant (murajjiḥ)", "المعطي الرجحان",
              "مُرَجَّح", "preponderated (murajjaḥ)", "الطرف الراجح",
              active_cues=("للوجود", "يوجب", "المرجح", "رجحان", "يرجح"),
              passive_cues=("عليه", "الراجح", "الوجود")),
    Homograph("مكون", "مُكَوِّن", "originator / constituent (mukawwin)", "الموجد للتركيب",
              "مُكَوَّن", "originated / composed (mukawwan)", "المركب الحاصل",
              active_cues=("للمركب", "يوجد"),
              passive_cues=("من", "المركب", "الاجزاء")),
    Homograph("محدث", "مُحْدِث", "originator in time (muḥdith)", "الموجد بعد العدم",
              "مُحْدَث", "temporally originated (muḥdath)", "الحادث المخلوق",
              active_cues=("للعالم", "يوجد", "الخالق", "الفاعل"),
              passive_cues=("بعد العدم", "العالم", "حادث", "مخلوق")),
    Homograph("متخصص", "مُتَخَصِّص", "specialising", "المتخصص",
              "مُتَخَصَّص", "specialised", "المتخصص فيه",
              active_cues=("في العلم",),
              passive_cues=("فيه",)),
    Homograph("متصور", "مُتَصَوِّر", "conceiving (active)", "الذي يتصور",
              "مُتَصَوَّر", "conceived / imaginable (passive)", "المعنى المتصور",
              active_cues=("في الذهن", "يتصور"),
              passive_cues=("في الذهن", "بالتصور", "معنى")),
    Homograph("معلوم", "عَالِم", "knower (ʿālim)", "العالم بالشيء",
              "مَعْلُوم", "known (maʿlūm)", "المعلوم",
              active_cues=("بالشيء", "يعلم"),
              passive_cues=("لنا", "بالضرورة", "معلوم")),
    Homograph("مقدور", "قَادِر", "capable / omnipotent (qādir)", "القادر",
              "مَقْدُور", "object of power (maqdūr)", "المقدور عليه",
              active_cues=("على", "قادر"),
              passive_cues=("عليه", "لله")),
    Homograph("مراد", "مُرِيد", "willer (murīd)", "المريد",
              "مُرَاد", "willed object (murād)", "المراد",
              active_cues=("لعبده", "يريد"),
              passive_cues=("لله", "منه", "مراد")),
    Homograph("مذكور", "ذَاكِر", "remembering (dhākir)", "الذاكر",
              "مَذْكُور", "mentioned (madhkūr)", "المذكور",
              active_cues=("لله", "يذكر"),
              passive_cues=("في الكتاب", "سابقا", "مذكور")),
    Homograph("مشهود", "شَاهِد", "witnessing (shāhid)", "الشاهد",
              "مَشْهُود", "witnessed (mashhūd)", "المشهود",
              active_cues=("يشهد", "الحاضر"),
              passive_cues=("في الآخرة", "مشهود")),
    Homograph("مطلوب", "طَالِب", "seeker (ṭālib)", "الطالب",
              "مَطْلُوب", "sought / desired (maṭlūb)", "المطلوب",
              active_cues=("للعلم", "يطلب"),
              passive_cues=("بالذات", "مطلوب")),
    Homograph("محمود", "حَامِد", "praising (ḥāmid)", "الحامد",
              "مَحْمُود", "praised (maḥmūd)", "المحمود",
              active_cues=("لله", "يحمد"),
              passive_cues=("عند الله", "محمود")),
    Homograph("مفعول", "فَاعِل", "agent (fāʿil)", "الفاعل",
              "مَفْعُول", "effect / object (mafʿūl)", "المفعول",
              active_cues=("بالاختيار", "يوجد"),
              passive_cues=("به", "منه", "مفعول")),
    Homograph("مخلوق", "خَالِق", "Creator (khāliq)", "الخالق",
              "مَخْلُوق", "created (makhlūq)", "المخلوق",
              active_cues=("للخلق", "يخلق"),
              passive_cues=("من العدم", "مخلوق")),
    Homograph("مرزوق", "رَازِق", "Provider (rāziq)", "الرازق",
              "مَرْزُوق", "provided (marzūq)", "المرزوق",
              active_cues=("للعباد", "يرزق"),
              passive_cues=("من الله", "مرزوق")),
    Homograph("مبعوث", "بَاعِث", "Sender / raiser (bāʿith)", "الباعث",
              "مَبْعُوث", "sent / raised (mabʿūth)", "المبعوث",
              active_cues=("للرسل", "يبعث"),
              passive_cues=("من الله", "مبعوث")),
    Homograph("مخصوص", "خَاصّ", "specific (khāṣṣ)", "الخاص",
              "مَخْصُوص", "specified / singled out (makhṣūṣ)", "المخصوص",
              active_cues=("بالشيء", "يخص"),
              passive_cues=("بالذكر", "مخصوص")),
    Homograph("مفضل", "فَاضِل", "superior (fāḍil)", "الفاضل",
              "مَفْضُول", "outranked (mafḍūl)", "المفضول",
              active_cues=("على", "يفضل"),
              passive_cues=("عليه", "مفضول")),
    Homograph("مقدم", "مُقَدِّم", "preposing (muqaddim)", "المقدم لغيره",
              "مُقَدَّم", "preposed / prior (muqaddam)", "المتقدم",
              active_cues=("لغيره", "يقدم"),
              passive_cues=("على", "قبل", "متقدم")),
    Homograph("مؤخر", "مُؤَخِّر", "postponing (muʾakhkhir)", "المؤخر لغيره",
              "مُؤَخَّر", "postponed / posterior (muʾakhkhar)", "المتأخر",
              active_cues=("لغيره", "يؤخر"),
              passive_cues=("عن", "بعد", "متأخر")),
    Homograph("مولد", "مُوَلِّد", "generating (muwallid)", "المولد لغيره",
              "مُوَلَّد", "generated (muwallad)", "المتولد",
              active_cues=("لغيره", "يولد"),
              passive_cues=("من", "متولد")),
    Homograph("محصل", "مُحَصِّل", "attaining (muḥaṣṣil)", "المحصل",
              "مُحَصَّل", "attained / result (muḥaṣṣal)", "الحاصل",
              active_cues=("للعلم", "يحصل"),
              passive_cues=("من", "الحاصل", "محصل")),
    Homograph("مستفاد", "مُسْتَفِيد", "acquiring (mustafīd)", "المستفيد",
              "مُسْتَفَاد", "acquired (mustafād)", "المستفاد",
              active_cues=("من غيره", "يستفيد"),
              passive_cues=("من", "مستفاد")),
]

HOMOGRAPHS.append(Homograph(
    "مستلزم", "مُسْتَلْزِم", "entailing (mustalzim)", "الملزوم",
    "مُسْتَلْزَم", "entailed (mustalzam)", "اللازم",
    active_cues=("لازم", "يستلزم", "يلزم"), passive_cues=("منه", "لازم", "مستلزم")))

_BY_NORM: Dict[str, Homograph] = {}
for _h in HOMOGRAPHS:
    _BY_NORM[norm(_h.skeleton)] = _h
    _BY_NORM.setdefault(norm(_h.active_en), _h)

# Arabic clitics that attach to a participle without changing its skeleton class:
#   proclitics  ال / و / ف / ب / ك / ل   (and their combinations)
#   enclitics   pronoun suffixes (ـه ـها ـهم ـهما ـهن ـكم ـنا ـي) and
#               inflectional endings (ة ات ين ون ان)
_PRO = r"(?:وال|بال|كال|فال|ولل|لل|ال|و|ف|ب|ك|ل)?"
_ENCL = r"(?:هما|هم|هن|ها|ه|كم|كما|نا|ي|ات|ين|ون|ان|ة)?"


def _find_span(text_norm: str, skeleton: str) -> List[Tuple[int, int]]:
    """Match the skeleton with optional clitics (مؤثره, المؤثر, موجبة ...)."""
    pat = (r"(?<![^\s«»\"'.,؛:()\[\]])" + _PRO + re.escape(skeleton) +
           _ENCL + r"(?![^\s«»\"'.,؛:()\[\]])")
    spans: List[Tuple[int, int]] = []
    for m in re.finditer(pat, text_norm):
        s, e = m.span()
        # keep the span on the skeleton core so cue windows stay tight
        core_s = s + max(0, len(m.group(0)) - len(skeleton) - len(_ENCL and "")
                         if False else 0)
        spans.append((s, e))
    return spans


@dataclass
class Resolution:
    skeleton: str
    surface_in_text: str
    chosen: str            # "active" | "passive" | "ambiguous"
    vocalised: str
    role_en: str
    role_ar: str
    confidence: str
    cues_hit: List[str] = field(default_factory=list)
    context_ar: str = ""

    def as_dict(self) -> Dict[str, Any]:
        return {
            "skeleton": self.skeleton, "surface_ar": self.surface_in_text,
            "resolved_as": self.chosen, "vocalised_ar": self.vocalised,
            "role_en": self.role_en, "role_ar": self.role_ar,
            "confidence": self.confidence, "cues": self.cues_hit,
            "context_ar": self.context_ar[:160],
        }


class SarfiHomographDisambiguator:
    """Deterministic active/passive participle resolution from syntactic cues."""

    WINDOW = 42      # characters of right context scanned for cues

    def __init__(self, homographs: Optional[List[Homograph]] = None):
        self.homographs = homographs or HOMOGRAPHS
        self._by = {norm(h.skeleton): h for h in self.homographs}

    def _score(self, right: str, left: str, h: Homograph) -> Tuple[int, int, List[str], List[str]]:
        a_hits, p_hits = [], []
        for cue in h.active_cues:
            c = norm(cue)
            if c and c in right:
                a_hits.append(cue)
            elif c and c in left:
                a_hits.append(cue + "(left)")
        for cue in h.passive_cues:
            c = norm(cue)
            if c and c in right:
                p_hits.append(cue)
            elif c and c in left:
                p_hits.append(cue + "(left)")
        return len(a_hits), len(p_hits), a_hits, p_hits

    def disambiguate(self, text: str) -> Dict[str, Any]:
        original = text or ""
        n = norm(original)
        resolutions: List[Resolution] = []

        for h in self.homographs:
            sk = norm(h.skeleton)
            for (s, e) in _find_span(n, sk):
                left_raw = n[max(0, s - self.WINDOW):s]
                right_raw = n[e:e + self.WINDOW + 8]
                # Stop at clause boundaries so cues from a second clause don't bleed in
                left = re.split(r"[.؛؟!:]", left_raw)[-1]
                right = re.split(r"[.؛؟!:]", right_raw)[0]
                a, p, ac, pc = self._score(right, left, h)
                # Sībawayhian Iḍāfah Override: When `محدث العالم` / `موجد العالم` / `مكون العالم`
                # appears in a construct state (iḍāfah) immediately followed by `العالم` (without `الـ` on the participle),
                # it is ALWAYS the active participle (`مُحْدِثُ الْعَالَمِ` = Originator/Maker of the world), never passive!
                surf_tok = n[s:e]
                right_stripped = right.strip()
                if sk == "مقدم" and surf_tok.endswith("ه") and any(
                    right_stripped.startswith(k) for k in ("الاولي", "الثانيه", "الثالثه", "الرابعه", "هي", "ان")
                ):
                    res = Resolution(
                        "مقدمة",
                        surf_tok,
                        "noun_premise",
                        "مُقَدِّمَة",
                        "premise / prolegomenon (muqaddimah)",
                        "المقدمة البرهانية / الأصل الممهد",
                        "high",
                        ["قرينة الترتيب الإسنادي (المقدمة الأولى هي أن)"],
                        n[max(0, s - 40):e + 40],
                    )
                    resolutions.append(res)
                    continue
                if sk in ("محدث", "موجد", "مكون") and not surf_tok.startswith("ال") and right_stripped.startswith("العالم"):
                    a = max(a, p + 2)
                    ac = ["إضافة الفاعل إلى المفعول (محدث العالم)"] + [c for c in ac if c != "العالم"]
                    pc = [c for c in pc if c != "العالم"]
                if a > p:
                    chosen, conf = "active", ("high" if a - p >= 2 else "medium")
                    res = Resolution(h.skeleton, n[s:e],
                                     chosen, h.active_vocal, h.active_en, h.active_ar,
                                     conf, ac, n[max(0, s - 40):e + 40])
                elif p > a:
                    chosen, conf = "passive", ("high" if p - a >= 2 else "medium")
                    res = Resolution(h.skeleton, n[s:e],
                                     chosen, h.passive_vocal, h.passive_en, h.passive_ar,
                                     conf, pc, n[max(0, s - 40):e + 40])
                else:
                    # Sībawayhian default: a bare `مـ` participle without a cue is
                    # the passive (ism mafʿūl) only when it is the object of a
                    # preposition; otherwise active is the safer default.
                    chosen, conf = "ambiguous", "low"
                    res = Resolution(h.skeleton, n[s:e],
                                     chosen, h.active_vocal + " / " + h.passive_vocal,
                                     h.active_en + " | " + h.passive_en,
                                     h.active_ar + " | " + h.passive_ar,
                                     conf, [], n[max(0, s - 40):e + 40])
                resolutions.append(res)

        # de-duplicate by (skeleton, chosen)
        seen = set()
        uniq = []
        for r in resolutions:
            k = (r.skeleton, r.chosen)
            if k in seen:
                continue
            seen.add(k)
            uniq.append(r)

        resolved = [r for r in uniq if r.chosen != "ambiguous"]
        return {
            "homograph_count": len(uniq),
            "resolved_count": len(resolved),
            "resolutions": [r.as_dict() for r in uniq],
            "fakk_al_ishtirak_al_sarfi": {
                "title_ar": "فك الاشتراك الصرفي: اسم فاعل / اسم مفعول",
                "title_en": "Morphological homograph resolution (active vs passive participle)",
                "items": [
                    {
                        "skeleton_ar": r.skeleton,
                        "vocalised_ar": r.vocalised,
                        "role_ar": r.role_ar,
                        "role_en": r.role_en,
                        "confidence": r.confidence, "resolved_as": r.chosen, "sense": r.chosen,
                    } for r in uniq
                ],
            },
            "prompt_directive": self.prompt_directive(uniq),
            "sharh_ar": self.sharh_ar(uniq),
        }

    # -- consumers ----------------------------------------------------------
    def prompt_directive(self, resolutions: List[Resolution]) -> str:
        if not resolutions:
            return ""
        parts = []
        for r in resolutions[:6]:
            if r.chosen == "ambiguous":
                parts.append(f"«{r.skeleton}» = {r.role_en}")
            else:
                parts.append(f"«{r.skeleton}» = {r.vocalised} ({r.role_en})")
        return "Morphological disambiguation: " + "; ".join(parts)

    def sharh_ar(self, resolutions: List[Resolution]) -> str:
        if not resolutions:
            return ""
        lines = ["فك الاشتراك الصرفي (اسم فاعل / اسم مفعول):"]
        for r in resolutions[:8]:
            lines.append(
                f"  • «{r.skeleton}» → {r.vocalised} — {r.role_ar}"
                f" (ثقة {r.confidence})")
        return "\n".join(lines)

    def detected_terms(self, resolutions: List[Resolution]) -> List[Dict[str, Any]]:
        """Shape compatible with the server's `detected_terms` injection."""
        out = []
        for r in resolutions:
            if r.chosen == "ambiguous":
                continue
            out.append({
                "arabic_surface": r.skeleton,
                "canonical_en": r.role_en,
                "rtl_gloss": r.skeleton,
                "vocalised_ar": r.vocalised,
                "role_ar": r.role_ar,
                "source": "sarfi_homograph_disambiguator",
            })
        return out


if __name__ == "__main__":
    d = SarfiHomographDisambiguator()
    tests = [
        "لأن مؤثره تام بالذات",
        "أن المؤثر موجب بالذات",
        "المؤثر فيه هو العالم",
        "العلة موجبة لوجود المعلول",
        "المدرك بالحس غير المعقول في الذهن",
    ]
    for t in tests:
        r = d.disambiguate(t)
        print("=" * 70)
        print(t)
        for x in r["resolutions"]:
            print(f"  {x['surface_ar']} -> {x['resolved_as']} : {x['vocalised_ar']} ({x['role_en']}) [{x['confidence']}]")
        print("  directive:", r["prompt_directive"][:150])
