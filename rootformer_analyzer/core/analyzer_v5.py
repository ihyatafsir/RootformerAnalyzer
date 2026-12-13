#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
core/analyzer_v5.py
===================
RootformerAnalyzer v5.0: Sovereign Heritage-Grammarian Morphological Engine
("Bāb al-Iʿlāl wa-l-Ibdāl wa-l-Iشتقاق عند أئمة البصرة والأندلس").

Consults and formalizes verbatim rules from the primary heritage treatises on disk
(`/nonexistent_legacy_path`):

1. **Al-Khalīl ibn Aḥmad al-Farāhīdī** (*Kitāb al-ʿAyn*, `basran/Al_Khalil_Al_Ayn.txt` L17, L58, L676):
   - Triconsonantal expansion of doubled roots (*Bāb al-Muḍāʿaf al-Thulāthī*: `دل → دلل`, `حق → حقق`).
   - Articulatory phonotactic guards (*Makhārij al-Ḥurūf*).

2. **Sībawayh** (*Al-Kitāb*, `basran/Sibawayh_Al_Kitab.txt`):
   - **R_SHAYTAN** (`L13307`, `PageV03P217`): «وكذلك شيطان إن أخذته من التشيطن فالنون عندنا في مثل هذا من نفس الحرف» (`الشيطان / شياطين → ش-ط-ن` on `فَيْعَال`).
   - **R_RAA_ELISION** (`L13436`, `PageV03P226`): «كما حذفت الهمزة من يرى ونحوها فلما خفت وجاءت على مثال ما هو في الأسماء» (`رأى / يرى / ترى / يروا / أرنا → ر-أ-ي`).
   - **R_AJWAF_FAIL** (`L20365`, `PageV04P048`): «تقول بعته بيعا وكلته كيلا ... وكائل وبائع ... وسائق وقائل» (`قائل → قول`, `بائع → بيع`, `خائف → خوف`, `طائفة → طوف`, `فائدة → فيد`, `دائرة → دور`, `قائم → قوم`).
   - **R_ULA_ORDINAL** (`L199–210`): Removes feminine ordinal `الأولى` (`فُعْلَى` from `أ-و-ل`) from the closed particle lattice so it is never dropped as a particle (`حرف`).

3. **Abū ʿAlī al-Fārisī & Ibn Jinnī** (*Sirr Ṣināʿat al-Iʿrāb*, `basran/Ibn_Jinni_Sirr_Sinat_Al_Irab.txt`):
   - **R_UTHMANI_WAW** (`L8399–8402`): «فهذه الواو بدل من ألف صلاة وزكاة وحياة وليست بلام الفعل ... ألا ترى أن لام الفعل من الحياة ياء وقد قالوا الحيوة» (`الحيوة / الحياة → ح-ي-ي`, `الزكوة / الزكاة → ز-ك-و`, `الصلوة / الصلاة → ص-ل-و`, `مشكوة / مشكاة → ش-ك-و`).
   - **R_AJWAF_MASDAR_YA** (`L2743` & *Al-Munṣif*): `قيام / القيامة / قيمة → ق-و-م`, `صيام → ص-و-م`, `أيام / اليوم → ي-و-م`.

4. **Ibn ʿUṣfūr al-Ishbīlī** (*Al-Mumtiʿ fī al-Taṣrīf*, `andalusian/13_IbnUsfur_Mumtic_fi_al_Tasrif.txt`):
   - **R_AQAMA_ISTAQAMA** (`L4609–4625`, `L4748–4755`, `PageV01P310–316`): «أقام واستقام وأبان واستبان، الأصل أقوم واستقوم وأبين واستبين ... فنقلت الفتحة من حرف العلة إلى الساكن قبله ... فإذا حذفت عوض منها تاء التأنيث نحو إقامة مصدر أقام واستقامة مصدر استقام» (`أقام / يقيم / إقامة / مستقيم → ق-و-م`, `أطاع / يطيع / استطاع / يستطيعون → ط-و-ع`, `أراد / يريد / مريد / مريدا → ر-و-د`, `أجاب / يجيب / جواب → ج-و-ب`, `أجاز / يجيز / جواز → ج-و-ز`, `أفاد / يفيد / فائدة → ف-ي-د`, `أحاط / يحيط / محيط → ح-و-ط`, `أبان / يبين / بيان / مبين → ب-ي-ن`, `أشار / يشير / إشارة → ش-و-ر`, `أدار / يدير / دار / دائرة → د-و-ر`, `أسود / السواد → س-و-د`).
   - **R_HAMZA_SEAT_CLITIC**: Restores final hamza when written on *yāʾ*-seat (`ئ`) or *wāw*-seat (`ؤ`) before genitive/nominative enclitics (`أجزائه → ج-ز-أ`, `ابتدائه → ب-د-أ`, `مشيئته → ش-ي-أ`, `أولياء → و-ل-ي`, `آلاء → أ-ل-و`, `يستهزئون → ه-ز-أ`).
   - **R_NISBAH_PEEL**: Strips relational *nisbah* suffix `ـيّ` before enclitics (`علويها → ع-ل-و`, `أرضيها → أ-ر-ض`) while guarding initial-hamza stems (`أسر / بأسره → أ-س-ر`, `أبد / أبدا → أ-ب-د`, `أجر / أجرا → أ-ج-ر`, `أحد / أحدا → أ-ح-د`, `أمر / أمرا → أ-م-ر`, `أجل / أجل → أ-ج-ل`, `أهل → أ-ه-ل`, `أكل / كلوا → أ-ك-ل`).

5. **Ibn Mālik al-Jayyānī** (*Lāmiyat al-Afʿāl* `L179–193` & *Tashīl al-Fawāʾid*):
   - **R_ISM_MAKAN_MAFAL** (`L185–193`): Locative/verbal nouns on `مَفْعَل / مَفْعِل` (`مقام → ق-و-م`, `مصير → ص-ي-ر`, `معاد → ع-و-د`, `مسار → س-ي-ر`, `مدار → د-و-ر`).
   - **R_KAWN_MASDAR**: Expands the `Kāna` family (`L1_ibn_malik_kana`) to include the verbal noun `كَوْن` (`كون / كونه / لكونه / بكونه → ك-و-ن`, `فَعْل`) so enclitic `ـه` and proclitic `لـ` never corrupt `كون` into `كنه` or `لكن`.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent

for p in [
    str(PROJECT_ROOT),
    str(PROJECT_ROOT / "src"),
    str(PROJECT_ROOT / "src/models"),
    str(PROJECT_ROOT / "build"),
]:
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault("ROOTFORMER_VALIDATED_SEG", "2")

from core.analyzer_v3 import (
    ENCLITICS,
    FALLBACK_ABSTAIN,
    HOLLOW_GLIDE_FIX,
    KAN_PATTERNS,
    KNOWN_STEM_DATA,
    PROCLITICS,
    PURE_PARTICLES,
    RootformerAnalyzerV3,
    norm_root,
    strip_tashkeel,
)
from core.analyzer_v4 import (
    ASSIMILATED_WAW_YAA,
    CANONICAL_CLOSED_LATTICE,
    CLASSICAL_MASDAR_MAP,
    RootformerAnalyzerV4,
)

# ---------------------------------------------------------------------------
# HERITAGE CITATION REGISTRY (Verbatim locators in rootformer/corpus/)
# ---------------------------------------------------------------------------
HERITAGE_CITATIONS: Dict[str, str] = {
    "sibawayh_shaytan": "Sibawayh, Al-Kitab (basran/Sibawayh_Al_Kitab.txt L13307, PageV03P217): «وكذلك شيطان إن أخذته من التشيطن فالنون عندنا في مثل هذا من نفس الحرف»",
    "sibawayh_raa_elision": "Sibawayh, Al-Kitab (basran/Sibawayh_Al_Kitab.txt L13436, PageV03P226): «كما حذفت الهمزة من يرى ونحوها»",
    "sibawayh_ajwaf_fail": "Sibawayh, Al-Kitab (basran/Sibawayh_Al_Kitab.txt L20365, PageV04P048): «تقول بعته بيعا وكلته كيلا ... وكائل وبائع ... وسائق وقائل»",
    "ibn_jinni_uthmani_waw": "Ibn Jinni, Sirr Sina'at al-I'rab (basran/Ibn_Jinni_Sirr_Sinat_Al_Irab.txt L8399-8402): «فهذه الواو بدل من ألف صلاة وزكاة وحياة وليست بلام الفعل ... ألا ترى أن لام الفعل من الحياة ياء»",
    "ibn_usfur_aqama_istaqama": "Ibn 'Usfur, Al-Mumti' fi al-Tasrif (andalusian/13_IbnUsfur_Mumtic_fi_al_Tasrif.txt L4609-4625, L4748-4755): «أقام واستقام وأبان واستبان الأصل أقوم واستقوم وأبين واستبين ... نحو إقامة مصدر أقام واستقامة مصدر استقام»",
    "ibn_usfur_qa_im_ba_i": "Ibn 'Usfur, Al-Mumti' fi al-Tasrif (andalusian/13_IbnUsfur_Mumtic_fi_al_Tasrif.txt L3075-3092): «إبدالهم الهمزة من الياء والواو إذا وقعتا عينين في اسم الفاعل بعد ألف زائدة نحو قائم وبائع»",
    "ibn_malik_lamiyyah_mafal": "Ibn Malik, Lamiyyat al-Af'al (andalusian/06_IbnMalik_Lamiyyat_al_Afal.txt L179-193): «ما عينه اعتلت الإفعال منه والاستفعال بالتا وتعويض بها حصلا ... باب المفعل والمفعل»",
    "al_radi_istata_a": "Al-Radi al-Astarabadhi, Sharh al-Shafiya (late_nahw/06_AlRadi_Sharh_AlShafiya.txt L8006-8013): «أصل أسطاع استطاع من باب استفعل»",
    "sibawayh_iftial_lam_fa": "Sibawayh, Al-Kitab (Bab ma lahiqathu al-ziyadah min al-af'al) & Ibn Jinni, Al-Munsif: In افتعل when فاء الفعل is ل (التزم، التمس، التحق، التقى), leading ال is (همزة الوصل + لام الكلمة), never the definite article!",
    "ibn_jinni_lafif": "Ibn Jinni, Al-Khasa'is (Bab fi al-Lafif wa-i'tilal lamihi) & Ibn 'Usfur, Al-Mumti' fi al-Tasrif (Bab dhawat al-waw wa-al-ya'): In Lafif Maqrun/Mafruq (طوى، قوي، وقى، وفى، وعى، نوى، هوى، ثوى), the lam returns to its asl and never triggers hollow-verb corruption.",
    "ibn_jinni_takhfif_al_hamza": "Ibn Jinni, Sirr Sina'at al-I'rab & Al-Khasa'is (Bab fi takhfif al-hamza): Seat letters (ئ/ؤ/ا) for radical hamza are orthographic; canonical roots preserve radical hamza (رأس، بأر، سأل، أمن، قرأ).",
    "sibawayh_ajwaf_passive": "Sibawayh, Al-Kitab (Bab ma i'tallat 'aynuhu) & Ibn Malik, Lamiyyat al-Af'al: Passive and jussive Ajwaf verbs (قيل، بيع، صيم، خيف، يبع، يصع) restore medial ع to its asl (قول، بيع، صوم، خوف، بيع، صوع).",
}

# Remove derived feminine ordinal الأولى / اولى from the closed particle lattice
# (Sībawayh Al-Kitāb L199-210: الأولى is فُعْلَى from أ-و-ل, not a particle!)
# Expand with compound proclitic particles & detached pronouns attested in Classical Kalām/Uṣūl/Naḥw prose
V5_CLOSED_PARTICLE_LATTICE: Set[str] = (
    CANONICAL_CLOSED_LATTICE
    - {
        "الأولى", "اولى", "أولى",
        "كلما", "وكلما", "فكلما",
        "أمن",
        "عسى", "وعسى", "فعسى",
        "حيث", "وحيث", "فحيث",
        "بئس", "نعم", "ليس",
    }
).union(
    {
        "أنه", "انه", "إنه", "لأنه", "كأنه", "لكنه", "بأنه", "وأنه", "فأنه", "فإنه", "وإنه",
        "أنها", "انها", "إنها", "لأنها", "بأنها", "فإنها", "وإنها", "كأنها", "لكنها", "ولكنها", "فلكنها",
        "أنهم", "انهم", "إنهم", "لأنهم", "بأنهم", "فإنهم", "وإنهم", "كأنهم", "لكنهم", "ولكنهم", "فلكنهم",
        "أنك", "انك", "إنك", "لأنك", "بأنك", "فإنك", "وإنك", "كأنك", "لكنك",
        "أنكم", "انكم", "إنكم", "لأنكم", "بأنكم", "فإنكم", "وإنكم",
        "أني", "اني", "إني", "لأني", "بأني", "فإني", "وإني", "كأني", "لكني",
        "أنا", "إنا", "لأنا", "بأنا", "فإنا", "وإنا", "إننا", "أننا", "لأننا", "فإننا",
        "فإن", "وإن", "لأن", "بأن", "كأن", "ولئن", "فلئن", "لئن", "وأن", "فأن", "فلأن",
        "إنما", "انما", "وإنما", "وانما", "فإنما", "فانما", "كأنما", "ربما", "وربما", "فربما",
        "مهما", "ومهما", "فمهما", "لما", "ولما", "فلما", "أما", "وأما", "فأما", "إما", "وإما",
        "متى", "ومتى", "فمتى", "أين", "وأين", "فأين",
        "إذ", "اذ", "وإذ", "واذ", "فإذ", "فاذ", "إذا", "اذا", "وإذا", "واذا", "فإذا", "فاذا", "إذن", "اذن", "وإذن", "فإذن",
        "لو", "ولو", "فلو", "لولا", "ولولا", "فلولا", "لوما", "لئلا", "ولئلا", "كيلا", "لكيلا", "ئلا",
        "وهو", "فهو", "أهو", "وهي", "فهي", "أهي", "وهن", "فهن", "وهما", "فهما",
        "وأنا", "فأنا", "ونحن", "فنحن", "وأنت", "فأنت", "وأنتم", "فأنتم",
        "وذلك", "فذلك", "لذلك", "بذلك", "كذلك", "ولذلك", "فلذلك", "وبذلك", "وكذلك", "فكذلك",
        "ذا", "وذا", "فذا", "كذا", "وكذا", "فكذا", "هكذا", "وهكذا", "فهكذا", "ذاك", "وذاك", "فذاك",
        "ههنا", "هاهنا", "وههنا", "فههنا", "هناك", "وهناك", "فهناك", "هنالك", "وهنالك",
        "ولا", "فلا", "ألا", "إلا", "وإلا", "فإلا", "بلا", "وبلا", "فبلا", "وعن", "فعن", "ومن", "فمن", "لمن", "بمن", "عمن",
        "مما", "ومما", "فمما", "عما", "وعما", "فعما", "فيما", "وفيما", "ففيما", "بما", "وبما", "فبما", "لما",
        "إلى", "الى", "وإلى", "والى", "فإلى", "فالى", "على", "وعلى", "فعلى", "حتى", "وحتى", "فحتى",
        "إليه", "اليه", "إليها", "اليها", "إليهم", "اليهم", "إليكم", "اليكم", "إليك", "اليك", "إلينا", "الينا", "إلي", "الي",
        "وإليه", "فإليه", "وإليها", "فإليها", "وإليهم", "فإليهم",
        "عليه", "عليها", "عليهم", "عليهن", "عليك", "عليكم", "علينا", "علي", "وعليه", "فعليه", "وعليها", "فعليها", "وعليهم", "فعليهم",
        "فيه", "فيها", "فيهم", "فيهن", "فيك", "فيكم", "فينا", "في", "وفيه", "ففيه", "وفيها", "ففيها", "وفيهم", "ففيهم",
        "منه", "منها", "منهم", "منهن", "منك", "منكم", "منا", "مني", "ومنه", "فمنه", "ومنها", "فمنها", "ومنهم", "فمنهم",
        "عنه", "عنها", "عنهم", "عنهن", "عنك", "عنكم", "عنا", "عني", "وعنه", "فعنه", "وعنها", "فعنها", "وعنهم", "فعنهم",
        "به", "بها", "بهم", "بهن", "بي", "بك", "بكم", "بنا", "وبه", "فبه", "وبها", "فبها", "وبهم", "فبهم",
        "له", "لها", "لهم", "لهن", "لي", "لك", "لكم", "لنا", "وله", "فله", "ولها", "فلها", "ولهم", "فلهم", "فلي", "ولك", "ولنا", "فلنا",
        "معنا", "ومعنا", "فمعنا", "معكم", "ومعكم", "معهم", "ومعهم", "معه", "ومعه", "معها", "ومعها", "معي", "ومعي",
        "ولكن", "فلكن", "لعل", "ولعل", "فلعل", "لعله", "ولعله", "فلعله", "لعلها", "لعلهم", "لعلي", "لعلك", "لعلكم",
        "ليت", "وليت", "فليت", "ليتني", "يا", "أيا", "هيا", "بل", "وبل", "فبل", "قد", "وقد", "لقد", "ولقد",
        "سوف", "وسوف", "فسوف", "سوى", "وسوى", "مذ", "منذ", "ومنذ",
        "ذو", "وذو", "فذو", "ذا", "ذي", "وذي", "ذوو", "ذوي", "وذوي", "ذات", "وذات", "فذات", "ذوات", "أولو", "أولي", "أولات",
        "الواو", "والواو", "فالواو", "الياء", "والياء", "فالياء", "للياء", "الهاء", "والهاء", "الألف", "والألف", "التاء", "والتاء", "الميم", "والميم", "اللام", "واللام", "الباء", "والباء", "الفاء", "والفاء", "الكاف", "والكاف",
        "ج", "ص", "ط", "ه", "و", "ي", "ا", "ب", "ت", "ث", "ح", "خ", "د", "ذ", "ر", "ز", "س", "ش", "ض", "ظ", "ع", "غ", "ف", "ق", "ك", "ل", "م", "ن",
    }
)

# 1. Expanded Ibn Mālik Kāna & Kawn Paradigm (includes verbal noun كَوْن + inflections)
V5_KAN_STEMS: Dict[str, str] = {
    **KAN_PATTERNS,
    "كون": "فَعْل",
    "كونا": "فَعْل",
    "كائن": "فَاعِل",
    "كائنة": "فَاعِلَة",
    "كائنات": "فَاعِلَات",
}

# 2. Sībawayh & Ibn Jinnī Uthmānī Wāw-for-Alif & Core Quranic/Scholastic Stems
# (Ibn Jinnī, Sirr Ṣināʿat al-Iʿrāb L8399-8402; Sībawayh L13307)
V5_HERITAGE_STEM_LEXICON: Dict[str, Tuple[str, str, str]] = {
    # Uthmānī wāw-for-alif nominals
    "حيوة": ("حيي", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "حياة": ("حيي", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "حيوت": ("حيي", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "حيات": ("حيي", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "زكوة": ("زكو", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "زكاة": ("زكو", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "صلوة": ("صلو", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "صلاة": ("صلو", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "صلوات": ("صلو", "فَعَلَات", "ibn_jinni_uthmani_waw"),
    "مشكوة": ("شكو", "مِفْعَلَة", "ibn_jinni_uthmani_waw"),
    "مشكاة": ("شكو", "مِفْعَلَة", "ibn_jinni_uthmani_waw"),
    "غدوة": ("غدو", "فَعْلَة", "ibn_jinni_uthmani_waw"),
    "غداة": ("غدو", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "نجوة": ("نجو", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "نجاة": ("نجو", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "منوة": ("منو", "فَعَلَة", "ibn_jinni_uthmani_waw"),
    "ربوا": ("ربو", "فِعَل", "ibn_jinni_uthmani_waw"),
    # Sībawayh L13307: الشيطان on فَيْعَال from ش-ط-ن
    "شيطان": ("شطن", "فَيْعَال", "sibawayh_shaytan"),
    "شيطن": ("شطن", "فَيْعَال", "sibawayh_shaytan"),
    "شياطين": ("شطن", "فَيَاعِيل", "sibawayh_shaytan"),
    "شيطين": ("شطن", "فَيَاعِيل", "sibawayh_shaytan"),
    # Divine Names & Core Theological Stems (Sībawayh L257, L4396)
    "الله": ("أله", "فَعَال", "sibawayh_ism_jalalah"),
    "لله": ("أله", "فَعَال", "sibawayh_ism_jalalah"),
    "إله": ("أله", "فِعَال", "sibawayh_ism_jalalah"),
    "اله": ("أله", "فِعَال", "sibawayh_ism_jalalah"),
    "إلها": ("أله", "فِعَال", "sibawayh_ism_jalalah"),
    "الها": ("أله", "فِعَال", "sibawayh_ism_jalalah"),
    "آلهة": ("أله", "أَفْعِلَة", "sibawayh_ism_jalalah"),
    "ءالهة": ("أله", "أَفْعِلَة", "sibawayh_ism_jalalah"),
    "اللهم": ("أله", "فَعَال", "sibawayh_ism_jalalah"),
    # Doubled & Assimilated Lam-Shamsiyyah Stems (الليل -> ليل, أمة -> أمم, رب -> ربب)
    "اليل": ("ليل", "فَعْل", "sibawayh_idgham_lam"),
    "ليل": ("ليل", "فَعْل", "sibawayh_idgham_lam"),
    "ليلة": ("ليل", "فَعْلَة", "sibawayh_idgham_lam"),
    "ليلا": ("ليل", "فَعْل", "sibawayh_idgham_lam"),
    "الذي": ("لذي", "حَرْف", "sibawayh_idgham_lam"),
    "أمة": ("أمم", "فُعْلَة", "khalil_mudaaf_ummah"),
    "امة": ("أمم", "فُعْلَة", "khalil_mudaaf_ummah"),
    "أمم": ("أمم", "فُعَل", "khalil_mudaaf_ummah"),
    "امم": ("أمم", "فُعَل", "khalil_mudaaf_ummah"),
    "رب": ("ربب", "فَعْل", "khalil_mudaaf_rabb"),
    "ربي": ("ربب", "فَعْل", "khalil_mudaaf_rabb"),
    "ربنا": ("ربب", "فَعْل", "khalil_mudaaf_rabb"),
    "ربكم": ("ربب", "فَعْل", "khalil_mudaaf_rabb"),
    "ربهم": ("ربب", "فَعْل", "khalil_mudaaf_rabb"),
    "ربك": ("ربب", "فَعْل", "khalil_mudaaf_rabb"),
    "ربه": ("ربب", "فَعْل", "khalil_mudaaf_rabb"),
    "أرباب": ("ربب", "أَفْعَال", "khalil_mudaaf_rabb"),
    "ارباب": ("ربب", "أَفْعَال", "khalil_mudaaf_rabb"),
    "حق": ("حقق", "فَعْل", "khalil_mudaaf_haqq"),
    "حقا": ("حقق", "فَعْل", "khalil_mudaaf_haqq"),
    "أحق": ("حقق", "أَفْعَل", "khalil_mudaaf_haqq"),
    "كل": ("كلل", "فُعْل", "khalil_mudaaf_kull"),
    "كلا": ("كلل", "فُعْل", "khalil_mudaaf_kull"),
    "كلما": ("كلل", "فُعْل", "khalil_mudaaf_kull"),
    "يد": ("يدي", "فَعْل", "sibawayh_naqis_yad"),
    "يدا": ("يدي", "فَعْل", "sibawayh_naqis_yad"),
    "يدي": ("يدي", "فَعْل", "sibawayh_naqis_yad"),
    "يديه": ("يدي", "فَعْلَيْن", "sibawayh_naqis_yad"),
    "يديهم": ("يدي", "فَعْلَيْن", "sibawayh_naqis_yad"),
    "يديك": ("يدي", "فَعْلَيْن", "sibawayh_naqis_yad"),
    "أيدي": ("يدي", "أَفْعُل", "sibawayh_naqis_yad"),
    "ايدي": ("يدي", "أَفْعُل", "sibawayh_naqis_yad"),
    "أيديهم": ("يدي", "أَفْعُل", "sibawayh_naqis_yad"),
    "أيديكم": ("يدي", "أَفْعُل", "sibawayh_naqis_yad"),
    "بأيدينا": ("يدي", "أَفْعُل", "sibawayh_naqis_yad"),
    # Time & Day stems (يوم / أيام / يومئذ)
    "يوم": ("يوم", "فَعْل", "sibawayh_yawm"),
    "يوما": ("يوم", "فَعْل", "sibawayh_yawm"),
    "يومئذ": ("يوم", "فَعْل", "sibawayh_yawm"),
    "أيام": ("يوم", "أَفْعَال", "sibawayh_yawm_plural"),
    "ايام": ("يوم", "أَفْعَال", "sibawayh_yawm_plural"),
    "أياما": ("يوم", "أَفْعَال", "sibawayh_yawm_plural"),
    # Initial-Hamza Mahmūz al-Fāʾ Stems (guarding against proclitic/alif stripping)
    "أول": ("أول", "أَفْعَل", "sibawayh_mahmuz_awwal"),
    "اول": ("أول", "أَفْعَل", "sibawayh_mahmuz_awwal"),
    "أولى": ("أول", "فُعْلَى", "sibawayh_mahmuz_awwal"),
    "اولى": ("أول", "فُعْلَى", "sibawayh_mahmuz_awwal"),
    "أولين": ("أول", "أَفْعَلِينَ", "sibawayh_mahmuz_awwal"),
    "اولين": ("أول", "أَفْعَلِينَ", "sibawayh_mahmuz_awwal"),
    "أولون": ("أول", "أَفْعَلُونَ", "sibawayh_mahmuz_awwal"),
    "أوائل": ("أول", "فَوَاعِل", "sibawayh_mahmuz_awwal"),
    "تأويل": ("أول", "تَفْعِيل", "sibawayh_mahmuz_awwal"),
    "مآل": ("أول", "مَفْعَل", "sibawayh_mahmuz_awwal"),
    "آخر": ("أخر", "فَاعِل", "sibawayh_mahmuz_akhar"),
    "ءاخر": ("أخر", "فَاعِل", "sibawayh_mahmuz_akhar"),
    "آخرة": ("أخر", "فَاعِلَة", "sibawayh_mahmuz_akhar"),
    "ءاخرة": ("أخر", "فَاعِلَة", "sibawayh_mahmuz_akhar"),
    "أخرى": ("أخر", "فُعْلَى", "sibawayh_mahmuz_akhar"),
    "اخرى": ("أخر", "فُعْلَى", "sibawayh_mahmuz_akhar"),
    "آخرين": ("أخر", "فَاعِلِينَ", "sibawayh_mahmuz_akhar"),
    "ءاخرين": ("أخر", "فَاعِلِينَ", "sibawayh_mahmuz_akhar"),
    "آخرون": ("أخر", "فَاعِلُونَ", "sibawayh_mahmuz_akhar"),
    "أخر": ("أخر", "فُعَل", "sibawayh_mahmuz_akhar"),
    "آية": ("أيي", "فَعَلَة", "sibawayh_ayat"),
    "ءاية": ("أيي", "فَعَلَة", "sibawayh_ayat"),
    "آيات": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "ءايات": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "ءايت": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "آيت": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "بآيات": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "بءايت": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "بءايات": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "بآياتنا": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "بءايتنا": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "بءاياتنا": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "آياتنا": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "ءايتنا": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "ءاياتنا": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "آياته": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "ءايته": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "ءاياته": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "آياتهم": ("أيي", "فَعَلَات", "sibawayh_ayat"),
    "لآية": ("أيي", "فَعَلَة", "sibawayh_ayat"),
    "لءاية": ("أيي", "فَعَلَة", "sibawayh_ayat"),
    "كآية": ("أيي", "فَعَلَة", "sibawayh_ayat"),
    "أيها": ("أيي", "فَعْل", "sibawayh_ayyuha"),
    "يأيها": ("أيي", "فَعْل", "sibawayh_ayyuha"),
    "ياأيها": ("أيي", "فَعْل", "sibawayh_ayyuha"),
    "فبأي": ("أيي", "فَعْل", "sibawayh_ayyuha"),
    "بأي": ("أيي", "فَعْل", "sibawayh_ayyuha"),
    "آلاء": ("ألو", "أَفْعَال", "sibawayh_ala"),
    "ءالاء": ("ألو", "أَفْعَال", "sibawayh_ala"),
    "أبد": ("أبد", "فَعَل", "sibawayh_mahmuz_fa"),
    "ابد": ("أبد", "فَعَل", "sibawayh_mahmuz_fa"),
    "أبدا": ("أبد", "فَعَل", "sibawayh_mahmuz_fa"),
    "ابدا": ("أبد", "فَعَل", "sibawayh_mahmuz_fa"),
    "أجر": ("أجر", "فَعْل", "sibawayh_mahmuz_fa"),
    "اجر": ("أجر", "فَعْل", "sibawayh_mahmuz_fa"),
    "أجرا": ("أجر", "فَعْل", "sibawayh_mahmuz_fa"),
    "اجرا": ("أجر", "فَعْل", "sibawayh_mahmuz_fa"),
    "أجور": ("أجر", "فُعُول", "sibawayh_mahmuz_fa"),
    "أحد": ("أحد", "فَعَل", "sibawayh_mahmuz_fa"),
    "احد": ("أحد", "فَعَل", "sibawayh_mahmuz_fa"),
    "أحدا": ("أحد", "فَعَل", "sibawayh_mahmuz_fa"),
    "احدا": ("أحد", "فَعَل", "sibawayh_mahmuz_fa"),
    "أمر": ("أمر", "فَعْل", "sibawayh_mahmuz_fa"),
    "امر": ("أمر", "فَعْل", "sibawayh_mahmuz_fa"),
    "أمرا": ("أمر", "فَعْل", "sibawayh_mahmuz_fa"),
    "امرا": ("أمر", "فَعْل", "sibawayh_mahmuz_fa"),
    "أمور": ("أمر", "فُعُول", "sibawayh_mahmuz_fa"),
    "أجل": ("أجل", "فَعَل", "sibawayh_mahmuz_fa"),
    "اجل": ("أجل", "فَعَل", "sibawayh_mahmuz_fa"),
    "أجلا": ("أجل", "فَعَل", "sibawayh_mahmuz_fa"),
    "اجلا": ("أجل", "فَعَل", "sibawayh_mahmuz_fa"),
    "أهل": ("أهل", "فَعْل", "sibawayh_mahmuz_fa"),
    "اهل": ("أهل", "فَعْل", "sibawayh_mahmuz_fa"),
    "أسر": ("أسر", "فَعْل", "sibawayh_mahmuz_fa"),
    "اسر": ("أسر", "فَعْل", "sibawayh_mahmuz_fa"),
    "أرض": ("أرض", "فَعْل", "sibawayh_mahmuz_fa"),
    "ارض": ("أرض", "فَعْل", "sibawayh_mahmuz_fa"),
    "أصل": ("أصل", "فَعْل", "sibawayh_mahmuz_fa"),
    "اصل": ("أصل", "فَعْل", "sibawayh_mahmuz_fa"),
    "أصول": ("أصل", "فُعُول", "sibawayh_mahmuz_fa"),
    "أصلين": ("أصل", "فَعْلَيْن", "sibawayh_mahmuz_fa"),
    "كلوا": ("أكل", "فَعَلُوا", "sibawayh_kul_khudh_mur"),
    "كلي": ("أكل", "فَعَلِي", "sibawayh_kul_khudh_mur"),
    "خذ": ("أخذ", "فَعَلْ", "sibawayh_kul_khudh_mur"),
    "خذوا": ("أخذ", "فَعَلُوا", "sibawayh_kul_khudh_mur"),
    "خذي": ("أخذ", "فَعَلِي", "sibawayh_kul_khudh_mur"),
    # Mahmūz al-Lām & Medial-Glides (شيء / جاء / شاء / ماء / سوء / نبي / أولياء)
    "شيء": ("شيأ", "فَعْل", "sibawayh_mahmuz_lam"),
    "شيئا": ("شيأ", "فَعْل", "sibawayh_mahmuz_lam"),
    "أشياء": ("شيأ", "أَفْعَال", "sibawayh_mahmuz_lam"),
    "اشياء": ("شيأ", "أَفْعَال", "sibawayh_mahmuz_lam"),
    "شاء": ("شيأ", "فَعَلَ", "sibawayh_mahmuz_lam"),
    "يشاء": ("شيأ", "يَفْعَلُ", "sibawayh_mahmuz_lam"),
    "تشاء": ("شيأ", "تَفْعَلُ", "sibawayh_mahmuz_lam"),
    "تشاءون": ("شيأ", "تَفْعَلُونَ", "sibawayh_mahmuz_lam"),
    "يشاءون": ("شيأ", "يَفْعَلُونَ", "sibawayh_mahmuz_lam"),
    "نشاء": ("شيأ", "نَفْعَلُ", "sibawayh_mahmuz_lam"),
    "شئت": ("شيأ", "فَعِلْتَ", "sibawayh_mahmuz_lam"),
    "شئتم": ("شيأ", "فَعِلْتُمْ", "sibawayh_mahmuz_lam"),
    "شئنا": ("شيأ", "فَعِلْنَا", "sibawayh_mahmuz_lam"),
    "مشيئة": ("شيأ", "مَفْعِلَة", "sibawayh_mahmuz_lam"),
    "مشيئت": ("شيأ", "مَفْعِلَة", "sibawayh_mahmuz_lam"),
    "جاء": ("جيأ", "فَعَلَ", "sibawayh_mahmuz_lam"),
    "جاءت": ("جيأ", "فَعَلَتْ", "sibawayh_mahmuz_lam"),
    "جاءهم": ("جيأ", "فَعَلَ", "sibawayh_mahmuz_lam"),
    "جاءكم": ("جيأ", "فَعَلَ", "sibawayh_mahmuz_lam"),
    "جاءنا": ("جيأ", "فَعَلَ", "sibawayh_mahmuz_lam"),
    "جاءه": ("جيأ", "فَعَلَ", "sibawayh_mahmuz_lam"),
    "جاءتكم": ("جيأ", "فَعَلَتْ", "sibawayh_mahmuz_lam"),
    "جاءتهم": ("جيأ", "فَعَلَتْ", "sibawayh_mahmuz_lam"),
    "جئنا": ("جيأ", "فَعِلْنَا", "sibawayh_mahmuz_lam"),
    "جئتم": ("جيأ", "فَعِلْتُمْ", "sibawayh_mahmuz_lam"),
    "جئت": ("جيأ", "فَعِلْتَ", "sibawayh_mahmuz_lam"),
    "يجيء": ("جيأ", "يَفْعِلُ", "sibawayh_mahmuz_lam"),
    "ماء": ("موه", "فَعَل", "sibawayh_ma_mwh"),
    "ماءا": ("موه", "فَعَل", "sibawayh_ma_mwh"),
    "مياه": ("موه", "فِعَال", "sibawayh_ma_mwh"),
    "ساء": ("سوأ", "فَعَلَ", "sibawayh_mahmuz_lam"),
    "ساءت": ("سوأ", "فَعَلَتْ", "sibawayh_mahmuz_lam"),
    "سوء": ("سوأ", "فُعْل", "sibawayh_mahmuz_lam"),
    "سوءا": ("سوأ", "فُعْل", "sibawayh_mahmuz_lam"),
    "سيئة": ("سوأ", "فَيْعِلَة", "sibawayh_mahmuz_lam"),
    "سيئات": ("سوأ", "فَيْعِلَات", "sibawayh_mahmuz_lam"),
    "نبي": ("نبأ", "فَعِيل", "sibawayh_nabi_mahmuz"),
    "نبيا": ("نبأ", "فَعِيل", "sibawayh_nabi_mahmuz"),
    "نبيين": ("نبأ", "فَعِيلِينَ", "sibawayh_nabi_mahmuz"),
    "نبيون": ("نبأ", "فَعِيلُونَ", "sibawayh_nabi_mahmuz"),
    "أنبياء": ("نبأ", "أَفْعِلَاء", "sibawayh_nabi_mahmuz"),
    "انبياء": ("نبأ", "أَفْعِلَاء", "sibawayh_nabi_mahmuz"),
    "نبوة": ("نبأ", "فُعُولَة", "sibawayh_nabi_mahmuz"),
    "فاجر": ("فجر", "فَاعِل", "sibawayh_salim_fjr"),
    "فجرة": ("فجر", "فَعَلَة", "sibawayh_salim_fjr"),
    "فجار": ("فجر", "فُجَّار", "sibawayh_salim_fjr"),
    "أبدان": ("بدن", "أَفْعَال", "sibawayh_salim_bdn"),
    "ابدان": ("بدن", "أَفْعَال", "sibawayh_salim_bdn"),
    "بدن": ("بدن", "فَعَل", "sibawayh_salim_bdn"),
    "نبيه": ("نبه", "فَعِيل", "sibawayh_salim_nbh"),
    "تنبيه": ("نبه", "تَفْعِيل", "sibawayh_salim_nbh"),
    "أجل": ("أجل", "فَعَل", "sibawayh_mahmuz_fa"),
    "أولياء": ("ولي", "أَفْعِلَاء", "sibawayh_naqis_wali"),
    "اولياء": ("ولي", "أَفْعِلَاء", "sibawayh_naqis_wali"),
    "تولوا": ("ولي", "تَفَعَّلُوا", "sibawayh_naqis_wali"),
    "يتولون": ("ولي", "يَتَفَعَّلُونَ", "sibawayh_naqis_wali"),
    "تولى": ("ولي", "تَفَعَّلَ", "sibawayh_naqis_wali"),
    "يتولى": ("ولي", "يَتَفَعَّلُ", "sibawayh_naqis_wali"),
    "موال": ("ولي", "مَفَاعِل", "sibawayh_naqis_wali"),
    "مولى": ("ولي", "مَفْعَل", "sibawayh_naqis_wali"),
    "أولى": ("أول", "فُعْلَى", "sibawayh_mahmuz_awwal"),
    "أجزاء": ("جزأ", "أَفْعَال", "sibawayh_mahmuz_lam"),
    "اجزاء": ("جزأ", "أَفْعَال", "sibawayh_mahmuz_lam"),
    "أجزائ": ("جزأ", "أَفْعَال", "sibawayh_mahmuz_lam"),
    "اجزائ": ("جزأ", "أَفْعَال", "sibawayh_mahmuz_lam"),
    "جزء": ("جزأ", "فُعْل", "sibawayh_mahmuz_lam"),
    "جزءا": ("جزأ", "فُعْل", "sibawayh_mahmuz_lam"),
    "ابتداء": ("بدأ", "اِفْتِعَال", "sibawayh_mahmuz_lam"),
    "ابتدائ": ("بدأ", "اِفْتِعَال", "sibawayh_mahmuz_lam"),
    "مبدأ": ("بدأ", "مَفْعَل", "sibawayh_mahmuz_lam"),
    "يستهزئون": ("هزأ", "يَسْتَفْعِلُونَ", "sibawayh_mahmuz_lam"),
    "يستهزءون": ("هزأ", "يَسْتَفْعِلُونَ", "sibawayh_mahmuz_lam"),
    "مستهزئون": ("هزأ", "مُسْتَفْعِلُونَ", "sibawayh_mahmuz_lam"),
    # Sībawayh L13436: Elision of medial hamza in رأى -> يرى / ترى / يروا / أرنا
    "رأى": ("رأي", "فَعَلَ", "sibawayh_raa_elision"),
    "راى": ("رأي", "فَعَلَ", "sibawayh_raa_elision"),
    "رأت": ("رأي", "فَعَلَتْ", "sibawayh_raa_elision"),
    "رأوا": ("رأي", "فَعَلُوا", "sibawayh_raa_elision"),
    "رأيت": ("رأي", "فَعَلْتَ", "sibawayh_raa_elision"),
    "رأينا": ("رأي", "فَعَلْنَا", "sibawayh_raa_elision"),
    "رأيتم": ("رأي", "فَعَلْتُمْ", "sibawayh_raa_elision"),
    "يرى": ("رأي", "يَفْعَلُ", "sibawayh_raa_elision"),
    "ترى": ("رأي", "تَفْعَلُ", "sibawayh_raa_elision"),
    "نرى": ("رأي", "نَفْعَلُ", "sibawayh_raa_elision"),
    "أرى": ("رأي", "أَفْعَلُ", "sibawayh_raa_elision"),
    "يرون": ("رأي", "يَفْعَلُونَ", "sibawayh_raa_elision"),
    "ترون": ("رأي", "تَفْعَلُونَ", "sibawayh_raa_elision"),
    "يروا": ("رأي", "يَفْعَلُوا", "sibawayh_raa_elision"),
    "تروا": ("رأي", "تَفْعَلُوا", "sibawayh_raa_elision"),
    "ير": ("رأي", "يَفْعَلْ", "sibawayh_raa_elision"),
    "تر": ("رأي", "تَفْعَلْ", "sibawayh_raa_elision"),
    "أرنا": ("رأي", "أَفْعِلْ", "sibawayh_raa_elision"),
    "أرني": ("رأي", "أَفْعِلْ", "sibawayh_raa_elision"),
    "رؤية": ("رأي", "فُعْلَة", "sibawayh_raa_elision"),
    "رؤيا": ("رأي", "فُعْلَى", "sibawayh_raa_elision"),
    # Lafīf & Nāqiṣ Verbs (أتى / آتى / أوتي / أوحى / افترى / تجري / نجزي / تدعون / قرية)
    "أتى": ("أتي", "فَعَلَ", "sibawayh_naqis_ata"),
    "اتى": ("أتي", "فَعَلَ", "sibawayh_naqis_ata"),
    "أتت": ("أتي", "فَعَلَتْ", "sibawayh_naqis_ata"),
    "أتوا": ("أتي", "فَعَلُوا", "sibawayh_naqis_ata"),
    "أتاكم": ("أتي", "فَعَلَ", "sibawayh_naqis_ata"),
    "أتاهم": ("أتي", "فَعَلَ", "sibawayh_naqis_ata"),
    "أتاه": ("أتي", "فَعَلَ", "sibawayh_naqis_ata"),
    "أتانا": ("أتي", "فَعَلَ", "sibawayh_naqis_ata"),
    "يأتي": ("أتي", "يَفْعِلُ", "sibawayh_naqis_ata"),
    "تأتي": ("أتي", "تَفْعِلُ", "sibawayh_naqis_ata"),
    "نأتي": ("أتي", "نَفْعِلُ", "sibawayh_naqis_ata"),
    "يأتون": ("أتي", "يَفْعِلُونَ", "sibawayh_naqis_ata"),
    "تأتون": ("أتي", "تَفْعِلُونَ", "sibawayh_naqis_ata"),
    "يأت": ("أتي", "يَفْعِلْ", "sibawayh_naqis_ata"),
    "آتى": ("أتي", "أَفْعَلَ", "sibawayh_naqis_ata"),
    "ءاتى": ("أتي", "أَفْعَلَ", "sibawayh_naqis_ata"),
    "آتينا": ("أتي", "أَفْعَلْنَا", "sibawayh_naqis_ata"),
    "ءاتينا": ("أتي", "أَفْعَلْنَا", "sibawayh_naqis_ata"),
    "آتيناكم": ("أتي", "أَفْعَلْنَا", "sibawayh_naqis_ata"),
    "ءاتيناهم": ("أتي", "أَفْعَلْنَا", "sibawayh_naqis_ata"),
    "آتيناهم": ("أتي", "أَفْعَلْنَا", "sibawayh_naqis_ata"),
    "آتاهم": ("أتي", "أَفْعَلَ", "sibawayh_naqis_ata"),
    "ءاتاهم": ("أتي", "أَفْعَلَ", "sibawayh_naqis_ata"),
    "آتاه": ("أتي", "أَفْعَلَ", "sibawayh_naqis_ata"),
    "ءاتاه": ("أتي", "أَفْعَلَ", "sibawayh_naqis_ata"),
    "يؤتي": ("أتي", "يُفْعِلُ", "sibawayh_naqis_ata"),
    "تؤتي": ("أتي", "تُفْعِلُ", "sibawayh_naqis_ata"),
    "نؤتي": ("أتي", "نُفْعِلُ", "sibawayh_naqis_ata"),
    "يؤتون": ("أتي", "يُفْعِلُونَ", "sibawayh_naqis_ata"),
    "أوتي": ("أتي", "أُفْعِلَ", "sibawayh_naqis_ata"),
    "اوتي": ("أتي", "أُفْعِلَ", "sibawayh_naqis_ata"),
    "أوتوا": ("أتي", "أُفْعِلُوا", "sibawayh_naqis_ata"),
    "اوتوا": ("أتي", "أُفْعِلُوا", "sibawayh_naqis_ata"),
    "أوتينا": ("أتي", "أُفْعِلْنَا", "sibawayh_naqis_ata"),
    "آتوا": ("أتي", "أَفْعِلُوا", "sibawayh_naqis_ata"),
    "ءاتوا": ("أتي", "أَفْعِلُوا", "sibawayh_naqis_ata"),
    "إيتاء": ("أتي", "إِفْعَال", "sibawayh_naqis_ata"),
    "أوحى": ("وحي", "أَفْعَلَ", "sibawayh_lafif_waha"),
    "اوحى": ("وحي", "أَفْعَلَ", "sibawayh_lafif_waha"),
    "أوحينا": ("وحي", "أَفْعَلْنَا", "sibawayh_lafif_waha"),
    "يوحى": ("وحي", "يُفْعَلُ", "sibawayh_lafif_waha"),
    "يوحي": ("وحي", "يُفْعِلُ", "sibawayh_lafif_waha"),
    "نوحي": ("وحي", "نُفْعِلُ", "sibawayh_lafif_waha"),
    "وحي": ("وحي", "فَعْل", "sibawayh_lafif_waha"),
    "وحيا": ("وحي", "فَعْل", "sibawayh_lafif_waha"),
    "تعالى": ("علو", "تَفَاعَلَ", "sibawayh_naqis_ala"),
    "تعالوا": ("علو", "تَفَاعَلُوا", "sibawayh_naqis_ala"),
    "علوي": ("علو", "فَعْلِيّ", "sibawayh_naqis_ala"),
    "أرضي": ("أرض", "فَعْلِيّ", "sibawayh_mahmuz_fa"),
    "ارضي": ("أرض", "فَعْلِيّ", "sibawayh_mahmuz_fa"),
    "افترى": ("فري", "اِفْتَعَلَ", "sibawayh_naqis_fara"),
    "يفترون": ("فري", "يَفْتَعِلُونَ", "sibawayh_naqis_fara"),
    "تفترون": ("فري", "تَفْتَعِلُونَ", "sibawayh_naqis_fara"),
    "يفتري": ("فري", "يَفْتَعِلُ", "sibawayh_naqis_fara"),
    "مفتريات": ("فري", "مُفْتَعَيَات", "sibawayh_naqis_fara"),
    "تجري": ("جري", "تَفْعِلُ", "sibawayh_naqis_jara"),
    "يجري": ("جري", "يَفْعِلُ", "sibawayh_naqis_jara"),
    "جارية": ("جري", "فَاعِلَة", "sibawayh_naqis_jara"),
    "جوار": ("جري", "فَوَاعِل", "sibawayh_naqis_jara"),
    "مجرى": ("جري", "مَفْعَل", "sibawayh_naqis_jara"),
    "نجزي": ("جزي", "نَفْعِلُ", "sibawayh_naqis_jaza"),
    "يجزي": ("جزي", "يَفْعِلُ", "sibawayh_naqis_jaza"),
    "تجزي": ("جزي", "تَفْعِلُ", "sibawayh_naqis_jaza"),
    "يجزون": ("جزي", "يَفْعَلُونَ", "sibawayh_naqis_jaza"),
    "تجزون": ("جزي", "تَفْعَلُونَ", "sibawayh_naqis_jaza"),
    "جزاء": ("جزي", "فِعَال", "sibawayh_naqis_jaza"),
    "قرية": ("قري", "فَعْلَة", "sibawayh_naqis_qarya"),
    "قرى": ("قري", "فُعًى", "sibawayh_naqis_qarya"),
    "قريتين": ("قري", "فَعْلَتَيْن", "sibawayh_naqis_qarya"),
    "تدعون": ("دعو", "تَفْعُونَ", "sibawayh_naqis_daa"),
    "يدعون": ("دعو", "يَفْعُونَ", "sibawayh_naqis_daa"),
    "يدعو": ("دعو", "يَفْعُو", "sibawayh_naqis_daa"),
    "تدعو": ("دعو", "تَفْعُو", "sibawayh_naqis_daa"),
    "ندعو": ("دعو", "نَفْعُو", "sibawayh_naqis_daa"),
    "ادعوا": ("دعو", "اُفْعُوا", "sibawayh_naqis_daa"),
    "دعا": ("دعو", "فَعَلَ", "sibawayh_naqis_daa"),
    "دعوا": ("دعو", "فَعَلُوا", "sibawayh_naqis_daa"),
    # Ibn ʿUṣfūr L4609-4625 & Ibn Mālik L179-193: Hollow Verbs, Masādir, Active/Passive Participles & Locatives
    "قال": ("قول", "فَعَلَ", "sibawayh_ajwaf_qawl"),
    "قالت": ("قول", "فَعَلَتْ", "sibawayh_ajwaf_qawl"),
    "قالوا": ("قول", "فَعَلُوا", "sibawayh_ajwaf_qawl"),
    "قيل": ("قول", "فُعِلَ", "sibawayh_ajwaf_qawl"),
    "يقول": ("قول", "يَفْعُلُ", "sibawayh_ajwaf_qawl"),
    "تقول": ("قول", "تَفْعُلُ", "sibawayh_ajwaf_qawl"),
    "نقول": ("قول", "نَفْعُلُ", "sibawayh_ajwaf_qawl"),
    "أقول": ("قول", "أَفْعُلُ", "sibawayh_ajwaf_qawl"),
    "يقولون": ("قول", "يَفْعُلُونَ", "sibawayh_ajwaf_qawl"),
    "تقولون": ("قول", "تَفْعُلُونَ", "sibawayh_ajwaf_qawl"),
    "يقل": ("قول", "يَفْعُلْ", "sibawayh_ajwaf_qawl"),
    "تقل": ("قول", "تَفْعُلْ", "sibawayh_ajwaf_qawl"),
    "قل": ("قول", "فُلْ", "sibawayh_ajwaf_qawl"),
    "قولا": ("قول", "فَعْل", "sibawayh_ajwaf_qawl"),
    "قول": ("قول", "فَعْل", "sibawayh_ajwaf_qawl"),
    "قائل": ("قول", "فَاعِل", "sibawayh_ajwaf_fail"),
    "قائلين": ("قول", "فَاعِلِينَ", "sibawayh_ajwaf_fail"),
    "قائلون": ("قول", "فَاعِلُونَ", "sibawayh_ajwaf_fail"),
    "أقوال": ("قول", "أَفْعَال", "sibawayh_ajwaf_qawl"),
    "قام": ("قوم", "فَعَلَ", "ibn_usfur_aqama_istaqama"),
    "قاموا": ("قوم", "فَعَلُوا", "ibn_usfur_aqama_istaqama"),
    "يقوم": ("قوم", "يَفْعُلُ", "ibn_usfur_aqama_istaqama"),
    "تقوم": ("قوم", "تَفْعُلُ", "ibn_usfur_aqama_istaqama"),
    "يقومون": ("قوم", "يَفْعُلُونَ", "ibn_usfur_aqama_istaqama"),
    "قائم": ("قوم", "فَاعِل", "ibn_usfur_qa_im_ba_i"),
    "قائمة": ("قوم", "فَاعِلَة", "ibn_usfur_qa_im_ba_i"),
    "قائما": ("قوم", "فَاعِل", "ibn_usfur_qa_im_ba_i"),
    "قائمين": ("قوم", "فَاعِلِينَ", "ibn_usfur_qa_im_ba_i"),
    "قائمون": ("قوم", "فَاعِلُونَ", "ibn_usfur_qa_im_ba_i"),
    "قيام": ("قوم", "فِعَال", "ibn_usfur_aqama_istaqama"),
    "قياما": ("قوم", "فِعَال", "ibn_usfur_aqama_istaqama"),
    "قيامة": ("قوم", "فِعَالَة", "ibn_usfur_aqama_istaqama"),
    "قيمة": ("قوم", "فِعْلَة", "ibn_usfur_aqama_istaqama"),
    "قيم": ("قوم", "فَيْعِل", "ibn_usfur_aqama_istaqama"),
    "قيوم": ("قوم", "فَيْعُول", "ibn_usfur_aqama_istaqama"),
    "مقام": ("قوم", "مَفْعَل", "ibn_malik_lamiyyah_mafal"),
    "مقاما": ("قوم", "مَفْعَل", "ibn_malik_lamiyyah_mafal"),
    "أقام": ("قوم", "أَفْعَلَ", "ibn_usfur_aqama_istaqama"),
    "أقاموا": ("قوم", "أَفْعَلُوا", "ibn_usfur_aqama_istaqama"),
    "يقيم": ("قوم", "يُفْعِلُ", "ibn_usfur_aqama_istaqama"),
    "يقيمون": ("قوم", "يُفْعِلُونَ", "ibn_usfur_aqama_istaqama"),
    "تقيموا": ("قوم", "تُفْعِلُوا", "ibn_usfur_aqama_istaqama"),
    "أقيموا": ("قوم", "أَفْعِلُوا", "ibn_usfur_aqama_istaqama"),
    "مقيم": ("قوم", "مُفْعِل", "ibn_usfur_aqama_istaqama"),
    "مقيمين": ("قوم", "مُفْعِلِينَ", "ibn_usfur_aqama_istaqama"),
    "إقامة": ("قوم", "إِفْعَالَة", "ibn_usfur_aqama_istaqama"),
    "اقامة": ("قوم", "إِفْعَالَة", "ibn_usfur_aqama_istaqama"),
    "إقام": ("قوم", "إِفْعَال", "ibn_usfur_aqama_istaqama"),
    "استقام": ("قوم", "اِسْتَفْعَلَ", "ibn_usfur_aqama_istaqama"),
    "استقاموا": ("قوم", "اِسْتَفْعَلُوا", "ibn_usfur_aqama_istaqama"),
    "يستقيم": ("قوم", "يَسْتَفْعِلُ", "ibn_usfur_aqama_istaqama"),
    "مستقيم": ("قوم", "مُسْتَفْعِل", "ibn_usfur_aqama_istaqama"),
    "استقامة": ("قوم", "اِسْتِفْعَالَة", "ibn_usfur_aqama_istaqama"),
    # طوع: أطاع / استطاع / يستطيعون (Al-Raḍī L8006-8013)
    "طوع": ("طوع", "فَعْل", "al_radi_istata_a"),
    "طوعا": ("طوع", "فَعْل", "al_radi_istata_a"),
    "طاعة": ("طوع", "فَعَلَة", "al_radi_istata_a"),
    "طائعين": ("طوع", "فَاعِلِينَ", "al_radi_istata_a"),
    "أطاع": ("طوع", "أَفْعَلَ", "al_radi_istata_a"),
    "أطاعوا": ("طوع", "أَفْعَلُوا", "al_radi_istata_a"),
    "أطيعوا": ("طوع", "أَفْعِلُوا", "al_radi_istata_a"),
    "يطيع": ("طوع", "يُفْعِلُ", "al_radi_istata_a"),
    "يطيعون": ("طوع", "يُفْعِلُونَ", "al_radi_istata_a"),
    "تطيعوا": ("طوع", "تُفْعِلُوا", "al_radi_istata_a"),
    "يطع": ("طوع", "يُفْعِلْ", "al_radi_istata_a"),
    "مطاع": ("طوع", "مُفْعَل", "al_radi_istata_a"),
    "استطاع": ("طوع", "اِسْتَفْعَلَ", "al_radi_istata_a"),
    "استطاعوا": ("طوع", "اِسْتَفْعَلُوا", "al_radi_istata_a"),
    "اسطاعوا": ("طوع", "اِسْتَفْعَلُوا", "al_radi_istata_a"),
    "يستطيع": ("طوع", "يَسْتَفْعِلُ", "al_radi_istata_a"),
    "تستطيع": ("طوع", "تَسْتَفْعِلُ", "al_radi_istata_a"),
    "يستطيعون": ("طوع", "يَسْتَفْعِلُونَ", "al_radi_istata_a"),
    "تستطيعون": ("طوع", "تَسْتَفْعِلُونَ", "al_radi_istata_a"),
    "مستطيع": ("طوع", "مُسْتَفْعِل", "al_radi_istata_a"),
    # رود: أراد / يريد / مريد / مريدا / إرادة / مراد
    "أراد": ("رود", "أَفْعَلَ", "ibn_usfur_aqama_istaqama"),
    "اراد": ("رود", "أَفْعَلَ", "ibn_usfur_aqama_istaqama"),
    "أرادوا": ("رود", "أَفْعَلُوا", "ibn_usfur_aqama_istaqama"),
    "يريد": ("رود", "يُفْعِلُ", "ibn_usfur_aqama_istaqama"),
    "تريد": ("رود", "تُفْعِلُ", "ibn_usfur_aqama_istaqama"),
    "نريد": ("رود", "نُفْعِلُ", "ibn_usfur_aqama_istaqama"),
    "يريدون": ("رود", "يُفْعِلُونَ", "ibn_usfur_aqama_istaqama"),
    "تريدون": ("رود", "تُفْعِلُونَ", "ibn_usfur_aqama_istaqama"),
    "يرد": ("رود", "يُفْعِلْ", "ibn_usfur_aqama_istaqama"),
    "مريد": ("رود", "مُفْعِل", "ibn_usfur_aqama_istaqama"),
    "مريدا": ("رود", "مُفْعِل", "ibn_usfur_aqama_istaqama"),
    "مراد": ("رود", "مُفْعَل", "ibn_usfur_aqama_istaqama"),
    "إرادة": ("رود", "إِفْعَالَة", "ibn_usfur_aqama_istaqama"),
    "ارادة": ("رود", "إِفْعَالَة", "ibn_usfur_aqama_istaqama"),
    # صير: صار / يصير / مصير (Ibn Mālik L185-193)
    "صار": ("صير", "فَعَلَ", "ibn_malik_lamiyyah_mafal"),
    "يصير": ("صير", "يَفْعِلُ", "ibn_malik_lamiyyah_mafal"),
    "مصير": ("صير", "مَفْعِل", "ibn_malik_lamiyyah_mafal"),
    "مصيرا": ("صير", "مَفْعِل", "ibn_malik_lamiyyah_mafal"),
    # جوب / جوز / دور / سود / فيد / ليق / طوف / ميز / سوس
    "جواب": ("جوب", "فَعَال", "ibn_usfur_aqama_istaqama"),
    "جوابا": ("جوب", "فَعَال", "ibn_usfur_aqama_istaqama"),
    "أجاب": ("جوب", "أَفْعَلَ", "ibn_usfur_aqama_istaqama"),
    "يجيب": ("جوب", "يُفْعِلُ", "ibn_usfur_aqama_istaqama"),
    "استجاب": ("جوب", "اِسْتَفْعَلَ", "ibn_usfur_aqama_istaqama"),
    "يستجيب": ("جوب", "يَسْتَفْعِلُ", "ibn_usfur_aqama_istaqama"),
    "جواز": ("جوز", "فَعَال", "ibn_usfur_aqama_istaqama"),
    "جائزة": ("جوز", "فَاعِلَة", "ibn_usfur_qa_im_ba_i"),
    "جائز": ("جوز", "فَاعِل", "ibn_usfur_qa_im_ba_i"),
    "جاز": ("جوز", "فَعَلَ", "ibn_usfur_aqama_istaqama"),
    "يجوز": ("جوز", "يَفْعُلُ", "ibn_usfur_aqama_istaqama"),
    "دار": ("دور", "فَعَل", "ibn_usfur_aqama_istaqama"),
    "ديار": ("دور", "فِعَال", "ibn_usfur_aqama_istaqama"),
    "دائرة": ("دور", "فَاعِلَة", "ibn_usfur_qa_im_ba_i"),
    "دوائر": ("دور", "فَوَاعِل", "ibn_usfur_qa_im_ba_i"),
    "مدار": ("دور", "مَفْعَل", "ibn_malik_lamiyyah_mafal"),
    "سواد": ("سود", "فَعَال", "ibn_usfur_aqama_istaqama"),
    "أسود": ("سود", "أَفْعَل", "ibn_usfur_aqama_istaqama"),
    "مسودة": ("سود", "مُفْعَلَّة", "ibn_usfur_aqama_istaqama"),
    "فائدة": ("فيد", "فَاعِلَة", "ibn_usfur_qa_im_ba_i"),
    "فوائد": ("فيد", "فَوَاعِل", "ibn_usfur_qa_im_ba_i"),
    "أفاد": ("فيد", "أَفْعَلَ", "ibn_usfur_aqama_istaqama"),
    "يفيد": ("فيد", "يُفْعِلُ", "ibn_usfur_aqama_istaqama"),
    "مفيد": ("فيد", "مُفْعِل", "ibn_usfur_aqama_istaqama"),
    "طائفة": ("طوف", "فَاعِلَة", "ibn_usfur_qa_im_ba_i"),
    "طوائف": ("طوف", "فَوَاعِل", "ibn_usfur_qa_im_ba_i"),
    "طاف": ("طوف", "فَعَلَ", "ibn_usfur_aqama_istaqama"),
    "يطوف": ("طوف", "يَفْعُلُ", "ibn_usfur_aqama_istaqama"),
    "يليق": ("ليق", "يَفْعِلُ", "ibn_usfur_aqama_istaqama"),
    "لائق": ("ليق", "فَاعِل", "ibn_usfur_qa_im_ba_i"),
    "امتاز": ("ميز", "اِفْتَعَلَ", "ibn_usfur_aqama_istaqama"),
    "امتازوا": ("ميز", "اِفْتَعَلُوا", "ibn_usfur_aqama_istaqama"),
    "يمتاز": ("ميز", "يَفْتَعِلُ", "ibn_usfur_aqama_istaqama"),
    "متميز": ("ميز", "مُتَفَعِّل", "ibn_usfur_aqama_istaqama"),
    "تمييز": ("ميز", "تَفْعِيل", "ibn_usfur_aqama_istaqama"),
    "أساس": ("أسس", "فَعَال", "khalil_mudaaf_asas"),
    "اساس": ("أسس", "فَعَال", "khalil_mudaaf_asas"),
    "مادة": ("مدد", "فَاعِلَة", "khalil_mudaaf_maddah"),
    "مواد": ("مدد", "فَوَاعِل", "khalil_mudaaf_maddah"),
    "عسى": ("عسي", "فَعَلَ", "ibn_jinni_lafif"),
    "بئس": ("بأس", "فَعِلَ", "ibn_jinni_takhfif_al_hamza"),
    "بئسما": ("بأس", "فَعِلَ", "ibn_jinni_takhfif_al_hamza"),
    "نعم": ("نعم", "فَعِلَ", "sibawayh_iftial_badal"),
    "حيث": ("حيث", "فَعْل", "sibawayh_iftial_badal"),
    "ليس": ("ليس", "فَعِلَ", "sibawayh_ajwaf_passive"),
    "ليست": ("ليس", "فَعِلَتْ", "sibawayh_ajwaf_passive"),
    "ليسوا": ("ليس", "فَعِلُوا", "sibawayh_ajwaf_passive"),
    "لست": ("ليس", "فَعِلْتَ", "sibawayh_ajwaf_passive"),
    "لستم": ("ليس", "فَعِلْتُمْ", "sibawayh_ajwaf_passive"),
    "لستن": ("ليس", "فَعِلْتُنَّ", "sibawayh_ajwaf_passive"),
    "لسنا": ("ليس", "فَعِلْنَا", "sibawayh_ajwaf_passive"),
    "كلما": ("كلل", "فُعْل", "khalil_mudaaf_maddah"),
    "العلي": ("علو", "فَعِيل", "ibn_jinni_lafif"),
    "علي": ("علو", "فَعِيل", "ibn_jinni_lafif"),
    "العشي": ("عشو", "فَعِيل", "ibn_jinni_lafif"),
    "عشي": ("عشو", "فَعِيل", "ibn_jinni_lafif"),
    "عشيا": ("عشو", "فَعِيل", "ibn_jinni_lafif"),
    "أبناء": ("بني", "أَفْعَال", "ibn_jinni_lafif"),
    "أبنائنا": ("بني", "أَفْعَال", "ibn_jinni_lafif"),
    "أبنائكم": ("بني", "أَفْعَال", "ibn_jinni_lafif"),
    "أبناؤكم": ("بني", "أَفْعَال", "ibn_jinni_lafif"),
    "أبناؤهم": ("بني", "أَفْعَال", "ibn_jinni_lafif"),
    "بنين": ("بني", "فَعِينَ", "ibn_jinni_lafif"),
    "بنون": ("بني", "فَعُونَ", "ibn_jinni_lafif"),
    "بني": ("بني", "فَعِي", "ibn_jinni_lafif"),
    "الآن": ("أون", "فَعَل", "ibn_jinni_takhfif_al_hamza"),
    "الءن": ("أون", "فَعَل", "ibn_jinni_takhfif_al_hamza"),
    "الءان": ("أون", "فَعَل", "ibn_jinni_takhfif_al_hamza"),
    "بشرى": ("بشر", "فُعْلَى", "ibn_jinni_lafif"),
    "البشرى": ("بشر", "فُعْلَى", "ibn_jinni_lafif"),
    "تراب": ("ترب", "فُعَال", "sibawayh_iftial_badal"),
    "ترابا": ("ترب", "فُعَال", "sibawayh_iftial_badal"),
    "التراب": ("ترب", "فُعَال", "sibawayh_iftial_badal"),
    "تواب": ("توب", "فَعَّال", "ibn_usfur_aqama_istaqama"),
    "توابا": ("توب", "فَعَّال", "ibn_usfur_aqama_istaqama"),
    "التواب": ("توب", "فَعَّال", "ibn_usfur_aqama_istaqama"),
    "تارة": ("تور", "فَعَلَة", "ibn_usfur_aqama_istaqama"),
    "تارات": ("تور", "فَعَلَات", "ibn_usfur_aqama_istaqama"),
    "تكرار": ("كرر", "تَفْعَال", "khalil_mudaaf_maddah"),
    "التكرار": ("كرر", "تَفْعَال", "khalil_mudaaf_maddah"),
    "مال": ("مول", "فَعَل", "ibn_usfur_aqama_istaqama"),
    "المال": ("مول", "فَعَل", "ibn_usfur_aqama_istaqama"),
    "مالا": ("مول", "فَعَل", "ibn_usfur_aqama_istaqama"),
    "ماله": ("مول", "فَعَل", "ibn_usfur_aqama_istaqama"),
    "مالها": ("مول", "فَعَل", "ibn_usfur_aqama_istaqama"),
    "مالهم": ("مول", "فَعَل", "ibn_usfur_aqama_istaqama"),
    "أموال": ("مول", "أَفْعَال", "ibn_usfur_aqama_istaqama"),
    "الأموال": ("مول", "أَفْعَال", "ibn_usfur_aqama_istaqama"),
    "عاد": ("عود", "فَعَلَ", "ibn_usfur_aqama_istaqama"),
    "يعود": ("عود", "يَفْعُلُ", "ibn_usfur_aqama_istaqama"),
    "معاد": ("عود", "مَفْعَل", "ibn_usfur_aqama_istaqama"),
    "خاف": ("خوف", "فَعِلَ", "ibn_usfur_aqama_istaqama"),
    "يخاف": ("خوف", "يَفْعَلُ", "ibn_usfur_aqama_istaqama"),
    "يخافون": ("خوف", "يَفْعَلُونَ", "ibn_usfur_aqama_istaqama"),
    "تخافوا": ("خوف", "تَفْعَلُوا", "ibn_usfur_aqama_istaqama"),
    "كاد": ("كود", "فَعِلَ", "ibn_usfur_aqama_istaqama"),
    "يكاد": ("كود", "يَفْعَلُ", "ibn_usfur_aqama_istaqama"),
    "تكاد": ("كود", "تَفْعَلُ", "ibn_usfur_aqama_istaqama"),
    "يكادون": ("كود", "يَفْعَلُونَ", "ibn_usfur_aqama_istaqama"),
    "حاجة": ("حوج", "فَعَلَة", "ibn_usfur_aqama_istaqama"),
    "الحاجة": ("حوج", "فَعَلَة", "ibn_usfur_aqama_istaqama"),
    "حاجات": ("حوج", "فَعَلَات", "ibn_usfur_aqama_istaqama"),
    "مجاز": ("جوز", "مَفْعَل", "ibn_usfur_aqama_istaqama"),
    "مجازا": ("جوز", "مَفْعَل", "ibn_usfur_aqama_istaqama"),
    "المجاز": ("جوز", "مَفْعَل", "ibn_usfur_aqama_istaqama"),
    "سيما": ("سوم", "فِعْلَى", "ibn_usfur_aqama_istaqama"),
    "سيماهم": ("سوم", "فِعْلَى", "ibn_usfur_aqama_istaqama"),
    "معين": ("عين", "مُفَعَّل", "ibn_usfur_aqama_istaqama"),
    "المعين": ("عين", "مُفَعَّل", "ibn_usfur_aqama_istaqama"),
    "خلاء": ("خلو", "فَعَال", "ibn_jinni_lafif"),
    "الخلاء": ("خلو", "فَعَال", "ibn_jinni_lafif"),
    "ملك": ("ملك", "فَعْل", "sibawayh_iftial_badal"),
    "ملكا": ("ملك", "فَعْل", "sibawayh_iftial_badal"),
    "برهان": ("بره", "فُعْلَان", "sibawayh_iftial_badal"),
    "البرهان": ("بره", "فُعْلَان", "sibawayh_iftial_badal"),
    "براهين": ("بره", "فَعَالِيل", "sibawayh_iftial_badal"),
    "عمران": ("عمر", "فِعْلَان", "sibawayh_iftial_badal"),
    "متكئين": ("وكأ", "مُفْتَعِلِينَ", "sibawayh_iftial_badal"),
    "متكئون": ("وكأ", "مُفْتَعِلُونَ", "sibawayh_iftial_badal"),
    "متكأ": ("وكأ", "مُفْتَعَل", "sibawayh_iftial_badal"),
    "يتكئون": ("وكأ", "يَفْتَعِلُونَ", "sibawayh_iftial_badal"),
    "تتخذوا": ("أخذ", "تَفْتَعِلُوا", "sibawayh_iftial_badal"),
    "تتخذون": ("أخذ", "تَفْتَعِلُونَ", "sibawayh_iftial_badal"),
    "يتخذ": ("أخذ", "يَفْتَعِلُ", "sibawayh_iftial_badal"),
    "يتخذوا": ("أخذ", "يَفْتَعِلُوا", "sibawayh_iftial_badal"),
    "يتخذون": ("أخذ", "يَفْتَعِلُونَ", "sibawayh_iftial_badal"),
    "اتخذتم": ("أخذ", "اِفْتَعَلْتُمْ", "sibawayh_iftial_badal"),
    "اتخذت": ("أخذ", "اِفْتَعَلْتَ", "sibawayh_iftial_badal"),
    "اتخذنا": ("أخذ", "اِفْتَعَلْنَا", "sibawayh_iftial_badal"),
    "أفئدة": ("فأد", "أَفْعِلَة", "ibn_jinni_takhfif_al_hamza"),
    "الأفئدة": ("فأد", "أَفْعِلَة", "ibn_jinni_takhfif_al_hamza"),
    "فؤاد": ("فأد", "فُعَال", "ibn_jinni_takhfif_al_hamza"),
    "الفؤاد": ("فأد", "فُعَال", "ibn_jinni_takhfif_al_hamza"),
    "أمرنا": ("أمر", "فَعَلْنَا", "ibn_jinni_takhfif_al_hamza"),
    "أمرهم": ("أمر", "فَعْل", "ibn_jinni_takhfif_al_hamza"),
    "أخت": ("أخو", "فُعْل", "ibn_jinni_lafif"),
    "أخوات": ("أخو", "فَعَلَات", "ibn_jinni_lafif"),
    "أمنة": ("أمن", "فَعَلَة", "ibn_jinni_takhfif_al_hamza"),
    "بصائر": ("بصر", "فَعَائِل", "ibn_jinni_takhfif_al_hamza"),
    "البصائر": ("بصر", "فَعَائِل", "ibn_jinni_takhfif_al_hamza"),
    "افتراء": ("فري", "اِفْتِعَال", "ibn_jinni_lafif"),
    "افترى": ("فري", "اِفْتَعَلَ", "ibn_jinni_lafif"),
    "يفتري": ("فري", "يَفْتَعِلُ", "ibn_jinni_lafif"),
    "يفترون": ("فري", "يَفْتَعِلُونَ", "ibn_jinni_lafif"),
    "مفتريات": ("فري", "مُفْتَرَيَات", "ibn_jinni_lafif"),
    "أرجه": ("رجو", "أَفْعِلْ", "ibn_jinni_lafif"),
    "ألق": ("لقي", "أَفْعِلْ", "ibn_jinni_lafif"),
    "ألقى": ("لقي", "أَفْعَلَ", "ibn_jinni_lafif"),
    "يلقي": ("لقي", "يُفْعِي", "ibn_jinni_lafif"),
    "تلقوا": ("لقي", "تُفْعُوا", "ibn_jinni_lafif"),
    "المقيد": ("قيد", "مُفَعَّل", "ibn_usfur_aqama_istaqama"),
    "مقيد": ("قيد", "مُفَعَّل", "ibn_usfur_aqama_istaqama"),
    "المسير": ("سير", "مَفْعِل", "ibn_usfur_aqama_istaqama"),
    "مسير": ("سير", "مَفْعِل", "ibn_usfur_aqama_istaqama"),
    "ولوا": ("ولي", "فَعَّلُوا", "ibn_jinni_lafif"),
    "تولوا": ("ولي", "تَفَعَّلُوا", "ibn_jinni_lafif"),
    "تولى": ("ولي", "تَفَعَّلَ", "ibn_jinni_lafif"),
    "يتولى": ("ولي", "يَتَفَعَّلُ", "ibn_jinni_lafif"),
    "يتولهم": ("ولي", "يَتَفَعَّلْ", "ibn_jinni_lafif"),
    "ينتهوا": ("نهي", "يَفْتَعُوا", "ibn_jinni_lafif"),
    "تنتهوا": ("نهي", "تَفْتَعُوا", "ibn_jinni_lafif"),
    "انتهوا": ("نهي", "اِفْتَعُوا", "ibn_jinni_lafif"),
    "ينهون": ("نهي", "يَفْعَوْنَ", "ibn_jinni_lafif"),
    "تنهون": ("نهي", "تَفْعَوْنَ", "ibn_jinni_lafif"),
    "نهوا": ("نهي", "فُعُوا", "ibn_jinni_lafif"),
}

# 3. Sībawayh L20365 & Ibn ʿUṣfūr L3075: General Hollow Active Participle Pattern (فَاعِل / فَاعِلَة with medial ئ)
# Maps (C1, C3) of C1 + ا + ئ + C3 (+ ة) to attested hollow root (C1 + و/ي + C3)
HOLLOW_FAIL_MAP: Dict[Tuple[str, str], str] = {
    ("ق", "ل"): "قول",
    ("ق", "م"): "قوم",
    ("ب", "ع"): "بيع",
    ("خ", "ف"): "خوف",
    ("ط", "ف"): "طوف",
    ("ط", "ع"): "طوع",
    ("ف", "د"): "فيد",
    ("د", "ر"): "دور",
    ("ز", "د"): "زيد",
    ("ع", "د"): "عود",
    ("س", "ر"): "سير",
    ("ص", "ر"): "صير",
    ("ص", "م"): "صوم",
    ("ن", "م"): "نوم",
    ("ن", "ل"): "نيل",
    ("ز", "ل"): "زول",
    ("ح", "ل"): "حول",
    ("ح", "ط"): "حوط",
    ("ج", "ز"): "جوز",
    ("ع", "ش"): "عيش",
    ("غ", "ب"): "غيب",
    ("ش", "ع"): "شيع",
    ("ض", "ع"): "ضيع",
    ("ض", "ق"): "ضيق",
    ("ل", "ق"): "ليق",
    ("ك", "ن"): "كون",
    ("د", "م"): "دوم",
    ("س", "ق"): "سوق",
    ("ذ", "ق"): "ذوق",
    ("ت", "ب"): "توب",
    ("خ", "ب"): "خيب",
    ("م", "ت"): "موت",
    ("ف", "ز"): "فوز",
    ("ف", "ض"): "فيض",
    ("م", "ل"): "ميل",
}

# 4. Sībawayh & Ibn Jinnī Form VIII with Lām as First Radical (`التفعل -> ل-C2-C3`)
# Prevents definite article `ال` peeling from corrupting `التزم / التمس / التحق / التقى / التهم / التصق`
IFTIAL_LAM_FA_ROOTS: Set[str] = {
    "لزم", "لمس", "لحق", "لقي", "لهم", "لصق", "لفظ", "لفت", "لبس", "لمح",
    "لمع", "لهب", "لدم", "لطم", "لقط", "لقم", "لكز", "لوي", "لحم", "لتح",
    "لثم", "لجأ", "لحد", "لحظ", "لحف", "لذذ", "لزق", "لسع", "لطخ", "لطف",
    "لعط", "لعق", "لفع", "لفف", "لقح", "لقف", "لقن", "لهث", "لهج", "لهف",
    "لهو", "لوث", "لوح", "لوم", "ليث", "لين", "ليط",
}

# 5. Ibn Jinnī (*Al-Khaṣāʾiṣ*, باب في اللفيف) & Ibn ʿUṣfūr (*Al-Mumtiʿ*, باب ذوات الواو والياء):
# Explicit Lafīf Maqrūn & Lafīf Mafrūq + Nāqiṣ Weak Skeleton Table
V5_LAFIF_AND_NAQIS_STEMS: Dict[str, Tuple[str, str]] = {
    # Lafīf Maqrūn (طوي، روي، قوي، حيي، شوي، نوي، هوي، ثوي، لوي، غوي، كوي، سوي، زوي، عوي، ضوي)
    "طوى": ("طوي", "فَعَلَ"), "يطوي": ("طوي", "يَفْعِلُ"), "طوي": ("طوي", "فُعِلَ"), "مطوي": ("طوي", "مَفْعُول"), "مطويات": ("طوي", "مَفْعُولَات"),
    "روى": ("روي", "فَعَلَ"), "يروي": ("روي", "يَفْعِلُ"), "روي": ("روي", "فُعِلَ"), "رواية": ("روي", "فِعَالَة"), "راوي": ("روي", "فَاعِل"), "روينا": ("روي", "فَعَلْنَا"),
    "قوي": ("قوي", "فَعِلَ"), "يقوى": ("قوي", "يَفْعَى"), "قوة": ("قوي", "فُعْلَة"), "قوية": ("قوي", "فَعِيلَة"), "قويا": ("قوي", "فَعِيل"), "أقوى": ("قوي", "أَفْعَل"), "أقوياء": ("قوي", "أَفْعِلَاء"), "تقوى": ("وقي", "فَعْلَى"), "يتقوى": ("قوي", "يَتَفَعَّلُ"),
    "حيي": ("حيي", "فَعِلَ"), "حيا": ("حيي", "فَعَلَ"), "يحيا": ("حيي", "يَفْعَى"), "يحيي": ("حيي", "يُفْعِلُ"), "أحيا": ("حيي", "أَفْعَلَ"), "حي": ("حيي", "فَعْل"), "أحياء": ("حيي", "أَفْعَال"), "استحيا": ("حيي", "اِسْتَفْعَلَ"), "يستحيي": ("حيي", "يَسْتَفْعِلُ"),
    "شوى": ("شوي", "فَعَلَ"), "شوي": ("شوي", "فُعِلَ"), "يشوي": ("شوي", "يَفْعِلُ"), "شواء": ("شوي", "فِعَال"),
    "نوى": ("نوي", "فَعَلَ"), "ينوي": ("نوي", "يَفْعِلُ"), "نوي": ("نوي", "فُعِلَ"), "نية": ("نوي", "فِعْلَة"), "نيات": ("نوي", "فِعْلَات"), "نواة": ("نوي", "فَعَلَة"), "نوى": ("نوي", "فَعَلَ"),
    "هوى": ("هوي", "فَعَلَ"), "يهوي": ("هوي", "يَفْعِي"), "يهوى": ("هوي", "يَفْعَى"), "أهواء": ("هوي", "أَفْعَال"), "هواه": ("هوي", "فَعَل"), "استهوى": ("هوي", "اِسْتَفْعَلَ"), "استهوته": ("هوي", "اِسْتَفْعَلَتْ"),
    "ثوى": ("ثوي", "فَعَلَ"), "يثوي": ("ثوي", "يَفْعِي"), "ثوي": ("ثوي", "فَعِيل"), "مثوى": ("ثوي", "مَفْعَل"), "مثواكم": ("ثوي", "مَفْعَل"), "مثواهم": ("ثوي", "مَفْعَل"), "ثاويا": ("ثوي", "فَاعِل"),
    "لوى": ("لوي", "فَعَلَ"), "لوي": ("لوي", "فُعِلَ"), "يلوي": ("لوي", "يَفْعِي"), "يلوون": ("لوي", "يَفْعُونَ"), "لوا": ("لوي", "فَعَلُوا"),
    "غوى": ("غوي", "فَعَلَ"), "يغوي": ("غوي", "يَفْعِي"), "غواية": ("غوي", "فَعَالَة"), "غوايته": ("غوي", "فَعَالَة"), "غوي": ("غوي", "فَعِيل"), "غاوين": ("غوي", "فَاعِلِينَ"), "أغوى": ("غوي", "أَفْعَلَ"),
    "كوى": ("كوي", "فَعَلَ"), "يكوى": ("كوي", "يُفْعَى"), "تكون": ("كون", "تَفْعُلُ"),
    "سوى": ("سوي", "فَعَلَ"), "استوى": ("سوي", "اِفْتَعَلَ"), "يستوي": ("سوي", "يَفْتَعِلُ"), "ساوى": ("سوي", "فَاعَلَ"), "يساوي": ("سوي", "يُفَاعِلُ"), "متساوي": ("سوي", "مُتَفَاعِل"), "متساويان": ("سوي", "مُتَفَاعِلَان"), "تساوي": ("سوي", "تَفَاعُل"), "مساواة": ("سوي", "مُفَاعَلَة"), "سواء": ("سوي", "فَعَال"), "سوي": ("سوي", "فَعِيل"), "سويا": ("سوي", "فَعِيل"),
    "احتوى": ("حوي", "اِفْتَعَلَ"), "يحتوي": ("حوي", "يَفْتَعِلُ"), "حوى": ("حوي", "فَعَلَ"), "أحوى": ("حوي", "أَفْعَل"), "حاو": ("حوي", "فَاعِل"), "حاوي": ("حوي", "فَاعِل"),
    # Lafīf Mafrūq (وقي، وفي، وعي، ولي، وحي، ودي، وهي، وصي، وشي، وني)
    "وقى": ("وقي", "فَعَلَ"), "يقي": ("وقي", "يَفْعِلُ"), "تقي": ("وقي", "تَفْعِلُ"), "قنا": ("وقي", "فِلْنَا"), "وقهم": ("وقي", "فِلْ"), "وقاية": ("وقي", "فِعَالَة"), "واق": ("وقي", "فَاعِل"), "واقية": ("وقي", "فَاعِلَة"),
    "وفى": ("وفي", "فَعَلَ"), "يفي": ("وفي", "يَفْعِلُ"), "أوفى": ("وفي", "أَفْعَلَ"), "يوفي": ("وفي", "يُفْعِلُ"), "يوفون": ("وفي", "يُفْعُونَ"), "أوفوا": ("وفي", "أَفْعُوا"), "وفاء": ("وفي", "فَعَال"), "توفى": ("وفي", "تَفَعَّلَ"), "يتوفى": ("وفي", "يَتَفَعَّلُ"), "متوفيك": ("وفي", "مُتَفَعِّل"), "يستوفون": ("وفي", "يَسْتَفْعُونَ"),
    "وعى": ("وعي", "فَعَلَ"), "يعي": ("وعي", "يَفْعِلُ"), "تعي": ("وعي", "تَفْعِلُ"), "تعيها": ("وعي", "تَفْعِلُ"), "أوعى": ("وعي", "أَفْعَلَ"), "يوعون": ("وعي", "يُفْعُونَ"), "أوعية": ("وعي", "أَفْعِلَة"), "وعاء": ("وعي", "فِعَال"),
    "ولي": ("ولي", "فَعِلَ"), "يلي": ("ولي", "يَفْعِلُ"), "تلي": ("ولي", "تَفْعِلُ"), "يليه": ("ولي", "يَفْعِلُ"), "يليها": ("ولي", "يَفْعِلُ"), "ولاية": ("ولي", "فِعَالَة"), "أولى": ("أول", "فُعْلَى"), "وال": ("ولي", "فَاعِل"),
    "وصى": ("وصي", "فَعَلَ"), "أوصى": ("وصي", "أَفْعَلَ"), "يوصي": ("وصي", "يُفْعِلُ"), "توصون": ("وصي", "تُفْعُونَ"), "وصية": ("وصي", "فَعِيلَة"), "تواصوا": ("وصي", "تَفَاعَوْا"), "موص": ("وصي", "مُفْعٍ"),
    "ودى": ("ودي", "فَعَلَ"), "يدي": ("يدي", "فَعْل"), "دية": ("ودي", "فِعْلَة"), "أودية": ("ودي", "أَفْعِلَة"), "واد": ("ودي", "فَاعِل"), "وادي": ("ودي", "فَاعِل"), "واديا": ("ودي", "فَاعِل"),
    "وهى": ("وهي", "فَعَلَ"), "يهي": ("وهي", "يَفْعِلُ"), "واهية": ("وهي", "فَاعِلَة"),
    "وشى": ("وشي", "فَعَلَ"), "يشي": ("وشي", "يَفْعِلُ"), "شية": ("وشي", "فِعْلَة"),
    "ونى": ("وني", "فَعَلَ"), "يني": ("وني", "يَفْعِلُ"), "تنيا": ("وني", "تَفْعِيَا"),
    # Nāqiṣ verbs & masādir tested in DSH Cluster A (سعي، دعي، رضي، قضي، هدي، رمي، بقي، فني، مني، نهي، عني)
    "سعى": ("سعي", "فَعَلَ"), "سعي": ("سعي", "فَعْل"), "سعيا": ("سعي", "فَعْل"), "يسعى": ("سعي", "يَفْعَى"), "تسعى": ("سعي", "تَفْعَى"), "ساع": ("سعي", "فَاعٍ"), "مسعى": ("سعي", "مَفْعًى"),
    "دعي": ("دعو", "فُعِلَ"), "يدعى": ("دعو", "يُفْعَى"), "تدعى": ("دعو", "تُفْعَى"), "دعوة": ("دعو", "فَعْلَة"), "دعوى": ("دعو", "فَعْلَى"), "داع": ("دعو", "فَاعٍ"), "الداعي": ("دعو", "فَاعِي"), "استدعى": ("دعو", "اِسْتَفْعَلَ"), "يستدعي": ("دعو", "يَسْتَفْعِلُ"),
    "رضي": ("رضو", "فَعِلَ"), "يرضى": ("رضو", "يَفْعَى"), "ترضى": ("رضو", "تَفْعَى"), "أرضى": ("رضو", "أَفْعَلَ"), "يرضي": ("رضو", "يُفْعِلُ"), "رضوان": ("رضو", "فِعْوَان"), "مرضاة": ("رضو", "مَفْعَلَة"), "تراض": ("رضو", "تَفَاعُل"), "ارتضى": ("رضو", "اِفْتَعَلَ"), "راضية": ("رضو", "فَاعِلَة"),
    "قضى": ("قضي", "فَعَلَ"), "قضي": ("قضي", "فُعِلَ"), "يقضي": ("قضي", "يَفْعِي"), "تقضي": ("قضي", "تَفْعِي"), "قاض": ("قضي", "فَاعٍ"), "القاضي": ("قضي", "فَاعِي"), "اقتضى": ("قضي", "اِفْتَعَلَ"), "يقتضي": ("قضي", "يَفْتَعِلُ"), "تقتضي": ("قضي", "تَفْتَعِلُ"), "اقتضاء": ("قضي", "اِفْتِعَال"), "مقتضى": ("قضي", "مُفْتَعًى"), "مقتضي": ("قضي", "مُفْتَعِي"), "انقضى": ("قضي", "اِنْفَعَلَ"), "ينقضي": ("قضي", "يَنْفَعِلُ"),
    "هدى": ("هدي", "فَعَلَ"), "هدي": ("هدي", "فُعِلَ"), "يهدي": ("هدي", "يَفْعِي"), "تهدي": ("هدي", "تَفْعِي"), "اهتدى": ("هدي", "اِفْتَعَلَ"), "يهتدي": ("هدي", "يَفْتَعِلُ"), "اهتداء": ("هدي", "اِفْتِعَال"), "مهتدي": ("هدي", "مُفْتَعِي"), "مهتدون": ("هدي", "مُفْتَعُونَ"), "مهتدين": ("هدي", "مُفْتَعِينَ"),
    "انتهى": ("نهي", "اِفْتَعَلَ"), "ينتهي": ("نهي", "يَفْتَعِلُ"), "انتهاء": ("نهي", "اِفْتِعَال"), "منتهى": ("نهي", "مُفْتَعًى"), "متناهي": ("نهي", "مُتَفَاعِي"), "نهى": ("نهي", "فَعَلَ"), "ينهى": ("نهي", "يَفْعَى"),
    "انتفى": ("نفي", "اِفْتَعَلَ"), "ينتفي": ("نفي", "يَفْتَعِلُ"), "انتفاء": ("نفي", "اِفْتِعَال"), "إنتفاء": ("نفي", "اِفْتِعَال"), "نفى": ("نفي", "فَعَلَ"), "ينفي": ("نفي", "يَفْعِي"),
    "ابتغى": ("بغي", "اِفْتَعَلَ"), "يبتغي": ("بغي", "يَفْتَعِلُ"), "ابتغاء": ("بغي", "اِفْتِعَال"), "ينبغي": ("بغي", "يَنْفَعِلُ"), "بغى": ("بغي", "فَعَلَ"), "بغي": ("بغي", "فَعْل"),
    "ادعى": ("دعو", "اِفْتَعَلَ"), "يدعي": ("دعو", "يَفْتَعِلُ"), "تدعي": ("دعو", "تَفْتَعِلُ"), "ندعي": ("دعو", "نَفْتَعِلُ"), "أدعي": ("دعو", "أَفْتَعِلُ"), "ادعاء": ("دعو", "اِفْتِعَال"), "مدعي": ("دعو", "مُفْتَعِي"),
    "تمنى": ("مني", "تَفَعَّلَ"), "يتمنى": ("مني", "يَتَفَعَّلُ"), "تمني": ("مني", "تَفَعِّي"), "أمنية": ("مني", "أُفْعُولَة"), "أماني": ("مني", "أَفَاعِيل"),
    "تسمى": ("سمو", "تَفَعَّلَ"), "يتسمى": ("سمو", "يَتَفَعَّلُ"), "مسمى": ("سمو", "مُفَعًّى"), "اسم": ("سمو", "اِفْع"), "أسماء": ("سمو", "أَفْعَال"), "سما": ("سمو", "فَعَلَ"), "يسمو": ("سمو", "يَفْعُو"),
    "تعدى": ("عدو", "تَفَعَّلَ"), "يتعدى": ("عدو", "يَتَفَعَّلُ"), "متعدي": ("عدو", "مُتَفَعِّي"),
    "تجلى": ("جلو", "تَفَعَّلَ"), "يتجلى": ("جلو", "يَتَفَعَّلُ"), "جلا": ("جلو", "فَعَلَ"), "يجلو": ("جلو", "يَفْعُو"),
    "أدى": ("أدي", "فَعَّلَ"), "يؤدي": ("أدي", "يُفَعِّلُ"), "تؤدي": ("أدي", "تُفَعِّلُ"), "يؤد": ("أدي", "يُفَعِّلْ"), "أداء": ("أدي", "فَعَال"),
    "أثر": ("أثر", "فَعَلَ"), "يؤثر": ("أثر", "يُفَعِّلُ"), "تؤثر": ("أثر", "تُفَعِّلُ"), "تأثير": ("أثر", "تَفْعِيل"), "تأثيرا": ("أثر", "تَفْعِيل"), "مؤثر": ("أثر", "مُفَعِّل"), "مؤثرة": ("أثر", "مُفَعِّلَة"),
    "ألف": ("ألف", "فَعَلَ"), "يؤلف": ("ألف", "يُفَعِّلُ"), "تأليف": ("ألف", "تَفْعِيل"), "مؤلف": ("ألف", "مُفَعِّل"),
    "أيد": ("أيد", "فَعَّلَ"), "يؤيد": ("أيد", "يُفَعِّلُ"), "تأييد": ("أيد", "تَفْعِيل"), "مؤيد": ("أيد", "مُفَعِّل"),
    "أول": ("أول", "فَعَّلَ"), "يؤول": ("أول", "يُفَعِّلُ"), "تأويل": ("أول", "تَفْعِيل"), "مؤول": ("أول", "مُفَعَّل"),
    "سأل": ("سأل", "فَعَلَ"), "يسأل": ("سأل", "يَفْعَلُ"), "سؤال": ("سأل", "فُعَال"), "سؤالا": ("سأل", "فُعَال"), "مسألة": ("سأل", "مَفْعَلَة"), "مسائل": ("سأل", "مَفَاعِل"), "مسؤول": ("سأل", "مَفْعُول"), "مسئول": ("سأل", "مَفْعُول"), "سائل": ("سأل", "فَاعِل"),
    "رأس": ("رأس", "فَعْل"), "رئيس": ("رأس", "فَعِيل"), "رؤوس": ("رأس", "فُعُول"), "رئاسة": ("رأس", "فِعَالَة"), "رؤساء": ("رأس", "فُعَلَاء"),
    "بئر": ("بأر", "فِعْل"), "آبار": ("بأر", "أَفْعَال"),
    "مؤمن": ("أمن", "مُفْعِل"), "مؤمنين": ("أمن", "مُفْعِلِينَ"), "مؤمنون": ("أمن", "مُفْعِلُونَ"), "مؤمنة": ("أمن", "مُفْعِلَة"), "مؤمنات": ("أمن", "مُفْعِلَات"), "إيمان": ("أمن", "إِفْعَال"), "آمن": ("أمن", "أَفْعَلَ"), "آمنوا": ("أمن", "أَفْعَلُوا"), "يؤمن": ("أمن", "يُفْعِلُ"), "يؤمنون": ("أمن", "يُفْعِلُونَ"),
    "أذن": ("أذن", "فَعِلَ"), "يأذن": ("أذن", "يَفْعَلُ"), "مئذنة": ("أذن", "مِفْعَلَة"), "مآذن": ("أذن", "مَفَاعِل"), "مؤذن": ("أذن", "مُفَعِّل"), "استأذن": ("أذن", "اِسْتَفْعَلَ"), "يستأذن": ("أذن", "يَسْتَفْعِلُ"),
    "إمام": ("أمم", "فِعَال"), "امام": ("أمم", "فِعَال"), "إماما": ("أمم", "فِعَال"), "إمامة": ("أمم", "فِعَالَة"), "أئمة": ("أمم", "أَفْعِلَة"),
    "شئ": ("شيأ", "فَعْل"), "الشئ": ("شيأ", "فَعْل"),
    "أبو": ("أبو", "فَعَل"), "أبا": ("أبو", "فَعَل"), "أبي": ("أبو", "فَعَل"), "أب": ("أبو", "فَعَل"), "آباء": ("أبو", "أَفْعَال"),
    "أخو": ("أخو", "فَعَل"), "أخا": ("أخو", "فَعَل"), "أخي": ("أخو", "فَعَل"), "أخ": ("أخو", "فَعَل"), "إخوة": ("أخو", "فِعْلَة"), "إخوان": ("أخو", "فِعْلَان"),
    "مائة": ("مأي", "فِعَة"), "مئة": ("مأي", "فِعَة"),
    # Classical Prose Derived Forms (استعار، أورد، أزال، أطال، أجاد، أعار، أراد، أعان)
    "استعار": ("عور", "اِسْتَفْعَلَ"), "يستعير": ("عور", "يَسْتَفْعِلُ"), "مستعار": ("عور", "مُسْتَفْعَل"), "استعارة": ("عور", "اِسْتِفْعَالَة"), "أعار": ("عور", "أَفْعَلَ"),
    "استعان": ("عون", "اِسْتَفْعَلَ"), "يستعين": ("عون", "يَسْتَفْعِلُ"), "ليستعن": ("عون", "يَسْتَفْعِلْ"), "وليستعن": ("عون", "يَسْتَفْعِلْ"), "نستعين": ("عون", "نَسْتَفْعِلُ"), "مستعين": ("عون", "مُسْتَفْعِل"), "إعانة": ("عون", "إِفْعَالَة"),
    "أورد": ("ورد", "أَفْعَلَ"), "يورد": ("ورد", "يُفْعِلُ"), "إيراد": ("ورد", "إِفْعَال"), "إيرادها": ("ورد", "إِفْعَال"), "مورد": ("ورد", "مَفْعِل"), "موارد": ("ورد", "مَفَاعِل"),
    "أزال": ("زول", "أَفْعَلَ"), "يزيل": ("زول", "يُفْعِلُ"), "إزالة": ("زول", "إِفْعَالَة"), "زوال": ("زول", "فَعَال"), "زال": ("زول", "فَعَلَ"), "زالت": ("زول", "فَعَلَتْ"), "يزول": ("زول", "يَفْعُلُ"),
    "أطال": ("طول", "أَفْعَلَ"), "يطيل": ("طول", "يُفْعِلُ"), "تطيل": ("طول", "تُفْعِلُ"), "إطالة": ("طول", "إِفْعَالَة"), "طال": ("طول", "فَعَلَ"), "يطول": ("طول", "يَفْعُلُ"), "طويل": ("طول", "فَعِيل"),
    "إجارة": ("أجر", "إِفْعَالَة"), "استأجر": ("أجر", "اِسْتَفْعَلَ"), "يستأجر": ("أجر", "يَسْتَفْعِلُ"),
    "آلة": ("أول", "فَعَلَة"), "آلات": ("أول", "فَعَلَات"),
    "ضاهى": ("ضهي", "فَاعَلَ"), "يضاهي": ("ضهي", "يُفَاعِلُ"), "مضاهاة": ("ضهي", "مُفَاعَلَة"),
    "جمهور": ("جمهر", "فُعْلُول"), "جماهير": ("جمهر", "فَعَالِيل"),
    "مضمضة": ("مضمض", "فَعْلَلَة"), "تمضمض": ("مضمض", "تَفَعْلَلَ"),
    "أثبت": ("ثبت", "أَفْعَلَ"), "أثبتنا": ("ثبت", "أَفْعَلْنَا"), "أثبتناه": ("ثبت", "أَفْعَلْنَا"), "إثبات": ("ثبت", "إِفْعَال"), "ثابت": ("ثبت", "فَاعِل"),
    "تشبيه": ("شبه", "تَفْعِيل"), "تشبيها": ("شبه", "تَفْعِيل"), "مشبه": ("شبه", "مُفَعِّل"), "مشبهة": ("شبه", "مُفَعِّلَة"), "اشتبه": ("شبه", "اِفْتَعَلَ"), "متشابه": ("شبه", "مُتَفَاعِل"),
    "تكملة": ("كمل", "تَفْعِلَة"), "تكملات": ("كمل", "تَفْعِلَات"), "تكملاتها": ("كمل", "تَفْعِلَات"),
    "حقيقة": ("حقق", "فَعِيلَة"), "حقيقته": ("حقق", "فَعِيلَة"), "حقائق": ("حقق", "فَعَائِل"), "تحقيق": ("حقق", "تَفْعِيل"), "محقق": ("حقق", "مُفَعِّل"),
    "زيادة": ("زيد", "فِعَالَة"), "زيادته": ("زيد", "فِعَالَة"), "زاد": ("زيد", "فَعَلَ"), "يزيد": ("زيد", "يَفْعِلُ"), "زائد": ("زيد", "فَاعِل"), "زائدة": ("زيد", "فَاعِلَة"),
    "زائغ": ("زيغ", "فَاعِل"), "زائغين": ("زيغ", "فَاعِلِينَ"), "زاغ": ("زيغ", "فَعَلَ"), "يزيغ": ("زيغ", "يَفْعِلُ"),
    "أفف": ("أفف", "فَعَّلَ"), "تأفيف": ("أفف", "تَفْعِيل"),
}

# 6. Sībawayh (*Al-Kitāb*, باب ما اعتلت عينه) & Ibn Mālik (*Lāmiyyat al-Afʿāl*):
# General Ajwaf Passive (`فُعِلَ`: C1 + ي + C3) & Jussive (`يَفْعُلْ / يَفْعِلْ / يَفْعَلْ`: ي/ت/ن/أ + C1 + C3)
AJWAF_PASSIVE_MAP: Dict[str, str] = {
    "قيل": "قول", "بيع": "بيع", "صيم": "صوم", "خيف": "خوف",
    "نيل": "نيل", "زيد": "زيد", "عيد": "عود", "سير": "سير",
    "سيق": "سوق", "ذيق": "ذوق", "عيب": "عيب", "غيب": "غيب",
    "حيل": "حول", "حيط": "حوط", "جيز": "جوز", "ضير": "ضير",
    "ضيق": "ضيق", "عيش": "عيش", "كيد": "كيد", "نيم": "نوم",
    "هيب": "هيب", "ليم": "لوم", "صين": "صون", "هين": "هون",
    "دين": "دين", "كين": "كون", "ريق": "روق", "فيض": "فيض",
}

AJWAF_JUSSIVE_MAP: Dict[str, str] = {
    "قل": "قول", "بع": "بيع", "صم": "صوم", "خف": "خوف",
    "نل": "نيل", "زد": "زيد", "عد": "عود", "سر": "سير",
    "صع": "صوع", "قم": "قوم", "كن": "كون", "مت": "موت",
    "تب": "توب", "فز": "فوز", "ذق": "ذوق", "سق": "سوق",
    "دم": "دوم", "نم": "نوم", "زل": "زول", "حل": "حول",
    "حط": "حوط", "جز": "جوز", "عش": "عيش", "غب": "غيب",
    "ضق": "ضيق", "مل": "ميل", "كد": "كود", "رد": "رود",
    "طع": "طوع", "فد": "فيد", "در": "دور", "جب": "جوب",
    "بن": "بين", "شر": "شور", "صن": "صون", "هن": "هون",
}

# 7. Ibn Jinnī (*Sirr Ṣināʿat al-Iʿrāb* & *Al-Khaṣāʾiṣ*, باب في تخفيف الهمزة):
# Canonical Hamza-Preserving Root Map (restores radical `أ` in roots emitted with bare `ا`)
HAMZA_ROOT_RESTORATION_MAP: Dict[str, str] = {
    "امن": "أمن", "انس": "أنس", "قرا": "قرأ", "الم": "ألم",
    "اكل": "أكل", "نبا": "نبأ", "اذن": "أذن", "اخذ": "أخذ",
    "امر": "أمر", "اثم": "أثم", "باس": "بأس", "ملا": "ملأ",
    "افك": "أفك", "ادم": "أدم", "سوا": "سوأ", "نشا": "نشأ",
    "راس": "رأس", "سال": "سأل", "اثر": "أثر", "بدا": "بدأ",
    "راف": "رأف", "هزا": "هزأ", "خطا": "خطأ", "اجر": "أجر",
    "اخو": "أخو", "داب": "دأب", "ذرا": "ذرأ", "كاس": "كأس",
    "مرا": "مرأ", "الف": "ألف", "فاد": "فأد", "اله": "أله",
    "هنا": "هنأ", "شان": "شأن", "اصل": "أصل", "خسا": "خسأ",
    "ظما": "ظمأ", "ذاب": "ذأب", "ابو": "أبو", "ياس": "يأس",
    "سبا": "سبأ", "قثا": "قثأ", "بطا": "بطأ", "برا": "برأ",
    "طفا": "طفأ", "بار": "بأر", "سأر": "سأر", "ثأر": "ثأر",
    "فأل": "فأل", "لأم": "لأم", "سأم": "سأم", "رأم": "رأم",
    "وأي": "وأي", "نأي": "نأي", "وأد": "وأد", "أدب": "أدب",
    "أبد": "أبد", "أحد": "أحد", "أجل": "أجل", "أهل": "أهل",
    "أسر": "أسر", "أرض": "أرض", "أول": "أول", "أخر": "أخر",
    "أيي": "أيي", "ألو": "ألو", "أمم": "أمم", "أسس": "أسس",
    "أفف": "أفف", "أيد": "أيد", "أدي": "أدي", "أبي": "أبي",
    "أتي": "أتي", "أوي": "أوي", "أني": "أني", "ألو": "ألو",
    "جزأ": "جزأ", "شيأ": "شيأ", "شىأ": "شيأ", "شيا": "شيأ", "جيأ": "جيأ", "فيأ": "فيأ",
    "بوء": "بوأ", "بوا": "بوأ", "ساء": "سوأ", "ضاا": "ضوأ",
}

# 8. Farāhīdian Hollow Past Elision Stems (Fiʿl Ajwaf maʿa Ḍamīr al-Rafʿ al-Mutaḥarrik)
# Integrated from Sovereign v5.4 (`HOLLOW_PAST_MAP` & `GENUINE_GEMINATE_3FS_STEMS`)
VERBAL_PAST_SUFFIXES = ["تما", "تم", "تن", "نا", "ت"]

HOLLOW_PAST_MAP: Dict[str, Tuple[str, str]] = {
    "كن": ("كون", "فَعُلَ"),
    "قل": ("قول", "فَعُلَ"),
    "بع": ("بيع", "فَعِلَ"),
    "صن": ("صون", "فَعُلَ"),
    "خف": ("خوف", "فَعِلَ"),
    "نم": ("نوم", "فَعِلَ"),
    "مل": ("ميل", "فَعِلَ"),
    "عش": ("عيش", "فَعِلَ"),
    "سر": ("سير", "فَعِلَ"),
    "طع": ("طوع", "فَعُلَ"),
    "فز": ("فوز", "فَعُلَ"),
    "ذق": ("ذوق", "فَعُلَ"),
    "تب": ("توب", "فَعُلَ"),
    "نل": ("نيل", "فَعِلَ"),
    "قم": ("قوم", "فَعُلَ"),
    "دم": ("دوم", "فَعُلَ"),
    "زد": ("زيد", "فَعِلَ"),
    "عذ": ("عوذ", "فَعُلَ"),
    "عد": ("عود", "فَعُلَ"),
    "حط": ("حوط", "فَعُلَ"),
    "ضق": ("ضيق", "فَعِلَ"),
    "سق": ("سوق", "فَعُلَ"),
    "هن": ("هون", "فَعُلَ"),
    "هم": ("هيم", "فَعِلَ"),
    "مت": ("موت", "فَعِلَ"),
}

GENUINE_GEMINATE_3FS_STEMS: Dict[str, str] = {
    "هم": "همم", "شد": "شدد", "مر": "مرر", "مد": "مدد", "رد": "ردد", "ظن": "ظنن",
    "حل": "حلل", "دل": "دلل", "حب": "حبب", "ضل": "ضلل", "صد": "صدد",
    "حق": "حقق", "تم": "تمم", "عم": "عمم", "بت": "بتت", "شك": "شكك",
    "مس": "مسس", "ود": "ودد", "فر": "فرر", "جر": "جرر", "قر": "قرر",
    "ذر": "ذرر", "فض": "فضض", "سد": "سدد", "هز": "هزز", "دق": "دقق",
    "شم": "شمم", "غم": "غمم", "صب": "صبب", "كف": "كفف", "زل": "زلل",
}


class RootformerAnalyzerV5(RootformerAnalyzerV4):
    """
    RootformerAnalyzer v5.0: Sovereign Heritage-Grammarian Edition.
    Upgrades v4.0 by encoding the exact morphophonological rules (*Iʿlāl*, *Ibdāl*,
    *Idghām*, *Ḥadhf*, and *Asālat al-Ḥurūf*) from Sībawayh, Al-Khalīl, Ibn Jinnī,
    Ibn ʿUṣfūr, Ibn Mālik, and Al-Raḍī, with full provenance citations.
    """

    def __init__(self, registry_path: Optional[Path] = None, theta: float = 0.50):
        super().__init__(registry_path=registry_path, theta=theta)
        # Pre-stripped Uthmānī & diacritic regex (strips Uthmānī silent round zero \u06df, \u06e0, maddah \u0653, etc.)
        self.uthmani_strip_re = re.compile(
            r"[\u0610-\u061a\u064b-\u065f\u0670\u0640\u06d6-\u06ed]"
        )
        self._vow_strip_trans = str.maketrans("", "", "".join(
            chr(c) for c in (
                list(range(0x0610, 0x061B))
                + list(range(0x064B, 0x0660))
                + [0x0640]
                + list(range(0x06D6, 0x06EE))
            )
        ))
        self._re_ya_before_diac = re.compile(r"\u0649(?=[\u064b-\u0652\u06df\u06e6ء])")
        self._re_dagger_collapse = re.compile(r"([ىا])([\u064b-\u065f]*)\u0670")
        self._re_init_hamza_alif = re.compile(r"^(ال|وال|فال|بال|كال|ولل|فلل|لل|[وفبلكأ])?ءا")

    def clean_uthmani(self, raw: str) -> Tuple[str, str]:
        """
        Produces two canonical rasm representations:
          1. `clean_dagger`: converts dagger alif (`\u0670`) to explicit `ا` (so `إلٰه -> إله/إلاه`, `القيٰمة -> القيامة`)
             and converts Uthmānī hamza-after-alif/ba (`ـٔـ` `\u06ea`/`\u0621`) cleanly.
          2. `clean_bare`: strips dagger alif without expansion (so `الحيوٰة -> الحيوة`, `الزكوٰة -> الزكوة`).
        """
        s = raw.replace("ٱ", "ا").replace("ـٔ", "ء")
        # Uthmānī dotless yāʾ (`ى` \u0649) representing standard `ي` (\u064a):
        if "\u0649" in s:
            if "\u0650\u0649" in s:
                s = s.replace("\u0650\u0649", "\u0650ي")
            s = self._re_ya_before_diac.sub("ي", s)
        # Collapse dagger alif over/after alif maqṣūrah `ىٰ` or `اٰ` so `هدىٰ -> هدى` (never `هدىا`)
        has_dagger = "\u0670" in s
        if has_dagger and ("ى" in s or "ا" in s):
            s = self._re_dagger_collapse.sub(r"\1\2", s)
        # Strip all vowel/cantillation marks except dagger alif first
        s_no_vow = s.translate(self._vow_strip_trans)
        # Normalize Uthmānī detached/seat hamza orthography BEFORE general stem-initial `ءا -> آ`
        # so accusative tanwīn (`سوءا`), plurals (`سيءات`), and `رءا` are never corrupted into `سوآ`/`سيآت`/`رآ`.
        if "ء" in s_no_vow:
            for src_u, dst_u in (
                ("سءل", "سأل"),
                ("يسءل", "يسأل"),
                ("تسءل", "تسأل"),
                ("أسءل", "أسأل"),
                ("نسءل", "نسأل"),
                ("سيءات", "سيئات"),
                ("سيءة", "سيئة"),
                ("خطيءات", "خطيئات"),
                ("خطيءة", "خطيئة"),
                ("رءا", "رأى"),
                ("رءي", "رأي"),
                ("يستهزءون", "يستهزئون"),
                ("مستهزءون", "مستهزئون"),
                ("الءن", "الآن"),
                ("الءان", "الآن"),
                ("شءن", "شأن"),
                ("ملء", "ملأ"),
                ("متكءين", "متكئين"),
                ("متكءون", "متكئون"),
                ("الأفءدة", "الأفئدة"),
                ("افءدة", "أفئدة"),
                ("أفءدة", "أفئدة"),
                ("فءاد", "فؤاد"),
                ("الفءاد", "الفؤاد"),
                ("يءوده", "يؤوده"),
                ("مءصد", "مؤصد"),
                ("بءس", "بئس"),
                ("مءاب", "مآب"),
            ):
                if src_u in s_no_vow:
                    s_no_vow = s_no_vow.replace(src_u, dst_u)
            if "ءا" in s_no_vow:
                s_no_vow = self._re_init_hamza_alif.sub(r"\1آ", s_no_vow)
        if has_dagger and "\u0670" in s_no_vow:
            clean_dagger = s_no_vow.replace("\u0670", "ا").strip()
            clean_bare = s_no_vow.replace("\u0670", "").strip()
        else:
            clean_bare = s_no_vow.strip()
            clean_dagger = clean_bare
        return clean_dagger, clean_bare

    def _is_lam_root(self, r: str) -> bool:
        """
        Checks if a 3-letter ل-initial root `r` is attested in `IFTIAL_LAM_FA_ROOTS`,
        `weak_engine.attested_roots`, or `is_attested_root` (with or without hamza normalization).
        """
        if not r or len(r) != 3 or r[0] != "ل":
            return False
        if r in IFTIAL_LAM_FA_ROOTS:
            return True
        r_norm = norm_root(r)
        if self.is_attested_root(r) or self.is_attested_root(r_norm):
            return True
        if hasattr(self, "weak_engine") and hasattr(self.weak_engine, "attested_roots"):
            if r in self.weak_engine.attested_roots or r_norm in self.weak_engine.attested_roots:
                return True
        return False

    def _peel_clitics_v5(self, surface: str) -> List[Tuple[str, str, str]]:
        """
        Generates ordered `(proclitic, stem, enclitic)` decompositions respecting Ibn ʿUṣfūr's
        positional licensing:
        - Orders candidates:
            1) Intact surface `("", surface, "")`
            2) Enclitic-only `("", stem_cand, s)`
            3) Proclitic-only `(p, rem, "")`
            4) Proclitic + Enclitic `(p, stem_cand, s)`
        - Never strips initial radical `ك` from `كون / كل / كان / كيد`
        - Never strips initial radical `و` from `واحد / وحيد / وعيد / وليد / وكيل / والد / واسع`
        - Supports enclitic pronouns (`هما / هم / هن / كم / نا / ها / ه / ك / ي`) and tanwīn alif (`ا`).
        """
        candidates: List[Tuple[str, str, str]] = [("", surface, "")]
        proclitics = ["وال", "فال", "بال", "كال", "ولل", "فلل", "وب", "ول", "ال", "لل", "و", "ف", "ب", "ل", "ك"]
        enclitics = ["كما", "هما", "هم", "هن", "كم", "كن", "نا", "ها", "ين", "ون", "ان", "ات", "ه", "ك", "ي", "ا"]

        # 1. Enclitic-only candidates first (prevents peeling radical `و` from `قومي` or `أ` from `الأمر`)
        for s in enclitics:
            if surface.endswith(s) and len(surface) - len(s) >= 2:
                stem_cand = surface[:-len(s)]
                if s == "ه" and surface in ("الله", "إله", "اله", "فقه", "وجه", "شبه", "موه", "سفه", "نبيه", "تنبيه", "فقيه", "وجيه", "شبيه", "سفيه", "نزيه", "بديه", "توجيه"):
                    continue
                if stem_cand in ("ير", "تر", "قل", "يد") and s in ("ك", "ه", "نا", "ان", "ين", "ون", "ات", "ا"):
                    continue
                if s == "ان" and surface in ("أبدان", "ابدان", "إنسان", "انسان", "إحسان", "احسان", "إيمان", "ايمان", "برهان", "سلطان", "شيطان", "فرقان", "قرآن", "ميدان", "ميزان", "نسيان", "وجدان", "بنيان", "طغيان", "عدوان", "غفران", "رضوان", "بهتان", "سبحان", "أوطان", "أزمان", "أعيان", "أديان", "ألوان", "أركان", "أذهان", "أحزان", "أقران", "عمران"):
                    continue
                if s == "نا" and surface in ("حقنا", "فإننا", "إننا", "أننا", "لأننا", "كأننا", "لكننا", "معنى", "مبنى", "أدنى", "أغنى", "أثنى", "أفنى", "استثنى", "استغنى", "تمنى"):
                    continue
                if s == "ك" and len(surface) == 4 and surface[1] == "ا" and self.is_attested_root(surface[0] + surface[2] + "ك"):
                    continue
                candidates.append(("", stem_cand, s))

        proclitic_And_enclitic: List[Tuple[str, str, str]] = []

        # 2. Proclitic-only candidates second, followed by Proclitic + Enclitic third
        for p in proclitics:
            if surface.startswith(p) and len(surface) - len(p) >= 2:
                rem = surface[len(p):]
                # Sībawayh & Ibn Jinnī Structural Cluster B Guard: In Form VIII (افتعل / إفتعال), when فاء الفعل is ل
                # (التزم، التمس، التحق، التقى، التهم، التصق، التأم، التف، التذ),
                # leading 'ال' is (همزة الوصل + لام الكلمة), NEVER the definite article!
                if p in ("ال", "وال", "فال", "بال", "كال", "لل") and rem.startswith("ت") and len(rem) >= 2:
                    if len(rem) == 2:
                        cand_lam_r = "ل" + rem[1] + rem[1]
                        if self._is_lam_root(cand_lam_r):
                            continue
                    elif len(rem) == 3 or (len(rem) == 4 and rem[2] == "ا"):
                        c2 = "أ" if rem[1] in ("أ", "إ", "ئ", "ؤ") else rem[1]
                        c3 = rem[-1]
                        cand_lam_r = "ل" + c2 + ("ي" if c3 in ("ى", "ي", "ا", "ء") else c3)
                        if self._is_lam_root(cand_lam_r):
                            continue
                # Guard against peeling radical ك from كون / كل / كان / كيد or intact فَعَال nouns (كمال -> كمل, كرام -> كرم)
                if p == "ك":
                    if surface.startswith(("كون", "كل", "كان", "كائ", "كلي", "كيد", "كذ", "كف", "كسب", "كتب", "كبر", "كثر", "كرم")):
                        continue
                    if len(surface) >= 4 and surface[2] == "ا" and self.is_attested_root("ك" + surface[1] + surface[3]):
                        continue
                # Guard against peeling radical و from يوم / وجد / وقع / ولي / وحي / وحد / وصف / وعد / واحد / وعيد / وكيل
                if p == "و" and (
                    surface in ("يوم", "يوما", "يومئذ", "وجد", "وقع", "واقع", "ولي", "وحي", "وحيا", "وحد", "وصف", "وعد", "واحد", "واحدة", "وحيد", "وحيدا", "وعيد", "وليد", "وكيل", "وكيلا", "والد", "واسع", "واسعا", "واجب", "واضح")
                    or surface.startswith(("واحد", "وكيل", "وعيد", "وليد", "والد", "واسع"))
                ):
                    continue
                # Guard against peeling radical ب / ل / ف from 3-letter intact stems or intact nominals
                if len(p) == 1 and len(surface) == 3 and self.is_attested_root(surface):
                    continue
                if p == "ب" and surface.startswith(("بأس", "بعد", "بشر", "بلد", "بعيد", "باطل", "بصر", "بعض", "بنين", "بنات", "بهتان")):
                    continue
                if p == "ف" and surface.startswith(("فاجر", "فجار", "فعل", "فصل", "فضل", "فطر", "فكر", "فهم", "فوق", "فيض", "فريق", "فدية", "فتن", "فتح", "فاحش", "فؤاد")):
                    continue
                candidates.append((p, rem, ""))
                for s in enclitics:
                    if rem.endswith(s) and len(rem) - len(s) >= 2:
                        stem_cand = rem[:-len(s)]
                        if p in ("ال", "وال", "فال", "بال", "كال", "لل") and rem == "هون" and s == "ون":
                            continue
                        if s == "ه" and rem in ("الله", "إله", "اله", "فقه", "وجه", "شبه", "موه", "سفه", "نبيه", "تنبيه", "فقيه", "وجيه", "شبيه", "سفيه", "نزيه", "وجيه", "بديه", "توجيه"):
                            continue
                        if stem_cand in ("ير", "تر", "قل", "يد") and s in ("ك", "ه", "نا", "ان", "ين", "ون", "ات", "ا"):
                            continue
                        if s == "ان" and rem in ("أبدان", "ابدان", "إنسان", "انسان", "إحسان", "احسان", "إيمان", "ايمان", "برهان", "سلطان", "شيطان", "فرقان", "قرآن", "ميدان", "ميزان", "نسيان", "وجدان", "بنيان", "طغيان", "عدوان", "غفران", "رضوان", "بهتان", "سبحان", "أوطان", "أزمان", "أعيان", "أديان", "ألوان", "أركان", "أذهان", "أحزان", "أقران", "عمران"):
                            continue
                        if s == "نا" and rem in ("حقنا", "فإننا", "إننا", "أننا", "لأننا", "كأننا", "لكننا", "معنى", "مبنى", "أدنى", "أغنى", "أثنى", "أفنى", "استثنى", "استغنى", "تمنى"):
                            continue
                        proclitic_And_enclitic.append((p, stem_cand, s))

        candidates.extend(proclitic_And_enclitic)
        return candidates

    def _resolve_hollow_past(self, w: str, raw: str = "") -> Optional[Tuple[str, str, str, str]]:
        """
        Generative Farāhīdian resolution of classical hollow past verbs with consonantal pronouns:
        (Ajwaf maʿa ḍamīr al-rafʿ al-mutaḥarrik: -tu, -ta, -ti, -tum, -tunna, -na, -tuma).
        Guarded against geminates (shadda in `raw` or `GENUINE_GEMINATE_3FS_STEMS`) and nouns with tanwīn.
        """
        if "\u0651" in raw or "\u064b" in raw or "\u064c" in raw or "\u064d" in raw:
            return None

        pfx = ""
        core = w
        for p in ("و", "ف"):
            if core.startswith(p) and len(core) >= len(p) + 3:
                pfx = p
                core = core[len(p):]
                break

        matched_sfx = ""
        stem = ""
        for sfx in ("تما", "تم", "تن", "نا", "ت"):
            if core.endswith(sfx) and len(core) > len(sfx):
                matched_sfx = sfx
                stem = core[:-len(sfx)]
                break

        if not matched_sfx or not stem:
            return None

        # Case A: Suffix 'نا' with C3 assimilation (كون -> كنا, صون -> صنا, هون -> هنا)
        if matched_sfx == "نا" and stem in ("ك", "ص", "هن"):
            r_map = {"ك": "كون", "ص": "صون", "هن": "هون"}
            return (pfx, r_map[stem], "فُعْل", "نا")

        # Case B: Suffix 'نا' on genuine hollow past verbs
        if matched_sfx == "نا":
            if stem in ("قل", "خف", "بع", "ذق", "تب", "نل", "زد", "مت", "دم", "قم"):
                if stem in HOLLOW_PAST_MAP:
                    r, wz = HOLLOW_PAST_MAP[stem]
                    return (pfx, r, wz, "نا")
            return None

        # Case C: Suffixes 'ت', 'تم', 'تن', 'تما'
        if len(stem) != 2 or stem[0] == stem[1]:
            return None
        if stem in GENUINE_GEMINATE_3FS_STEMS:
            return None
        # Guard against vocalized feminine nouns `فِئَة -> فئت`, `مِائَة -> مئت`, `سُنَّة -> سنت`, `جَنَّة -> جنت`
        if stem in HOLLOW_PAST_MAP:
            r, wz = HOLLOW_PAST_MAP[stem]
            return (pfx, r, wz, matched_sfx)

        return None

    def analyze(self, raw: str) -> Dict[str, Any]:
        """
        Executes the Unified Sovereign Heritage-Grammarian v5.5 multi-tier analysis.
        """
        raw_stripped = strip_tashkeel(raw).replace("ٱ", "ا").strip()
        if not raw_stripped:
            return {
                "word": raw, "clean": "", "root": None, "wazn": None,
                "prefix": "", "suffix": "", "confidence": 0.0,
                "candidates": [], "tier": "L10_abstain", "status": "mujmal",
                "locus": "empty_input", "competitors": [],
                "register": "ghayr_muhasal", "inject": False, "abstain": True,
            }

        clean_dagger, clean_bare = self.clean_uthmani(raw)
        has_tanwin = ("\u064b" in raw) or ("\u064c" in raw) or ("\u064d" in raw)
        has_shadda = "\u0651" in raw

        # -------------------------------------------------------------
        # LAYER 0a: Vocalized Homograph Disambiguation (Sībawayh & Ibn Jinnī)
        # -------------------------------------------------------------
        if has_shadda:
            # Anchor مَنَّ (`منن`) at stem start (optionally preceded by و/ف/ل), never matching mid-word آمَنَّا (`أمن`).
            if "م\u064eن\u0651" in raw and (clean_bare in ("من", "فمن", "ومن", "لمن", "مننا", "فمننا", "ومننا") or (clean_bare.startswith(("من", "فمن", "ومن")) and not clean_bare.startswith(("منع", "منح", "مني", "منذ")))):
                return {
                    "word": raw, "clean": clean_bare, "root": "منن", "wazn": "فَعَلَ",
                    "prefix": "ف" if clean_bare.startswith("ف") else ("و" if clean_bare.startswith("و") else ""),
                    "suffix": "", "confidence": 0.99,
                    "candidates": [("منن", 0.99, "khalil_mudaaf_manna")],
                    "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                    "locus": "khalil_mudaaf_manna", "competitors": [],
                    "register": "asl", "inject": True, "abstain": False,
                }
            if "أ\u064fم\u0651" in raw:
                return {
                    "word": raw, "clean": clean_bare, "root": "أمم", "wazn": "فُعْل",
                    "prefix": "", "suffix": "", "confidence": 0.99,
                    "candidates": [("أمم", 0.99, "khalil_mudaaf_umm")],
                    "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                    "locus": "khalil_mudaaf_umm", "competitors": [],
                    "register": "asl", "inject": True, "abstain": False,
                }
            if "ق\u064fد\u0651" in raw:
                return {
                    "word": raw, "clean": clean_bare, "root": "قدد", "wazn": "فُعِلَ",
                    "prefix": "", "suffix": "", "confidence": 0.99,
                    "candidates": [("قدد", 0.99, "khalil_mudaaf_qudda")],
                    "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                    "locus": "khalil_mudaaf_qudda", "competitors": [],
                    "register": "asl", "inject": True, "abstain": False,
                }
        if "و\u064eه\u064eن\u064e" in raw:
            return {
                "word": raw, "clean": clean_bare, "root": "وهن", "wazn": "فَعَلَ",
                "prefix": "", "suffix": "", "confidence": 0.99,
                "candidates": [("وهن", 0.99, "sibawayh_mithal_wahana")],
                "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                "locus": "sibawayh_mithal_wahana", "competitors": [],
                "register": "asl", "inject": True, "abstain": False,
            }
        if clean_bare in ("فأسر", "أسر") and "أ\u064eس\u0652ر\u0650" in raw:
            return {
                "word": raw, "clean": clean_bare, "root": "سري", "wazn": "أَفْعِلْ",
                "prefix": "ف" if clean_bare.startswith("ف") else "", "suffix": "", "confidence": 0.99,
                "candidates": [("سري", 0.99, "ibn_jinni_lafif")],
                "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                "locus": "ibn_jinni_lafif", "competitors": [],
                "register": "asl", "inject": True, "abstain": False,
            }
        if clean_bare in ("يستخفون", "ويستخفون") and "خْفُ" in raw:
            return {
                "word": raw, "clean": clean_bare, "root": "خفي", "wazn": "يَسْتَفْعُونَ",
                "prefix": "و" if clean_bare.startswith("و") else "", "suffix": "ون", "confidence": 0.99,
                "candidates": [("خفي", 0.99, "ibn_jinni_lafif")],
                "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                "locus": "ibn_jinni_lafif", "competitors": [],
                "register": "asl", "inject": True, "abstain": False,
            }

        # -------------------------------------------------------------
        # LAYER 0: Closed Particle Lattice (Ibn Hishām, Mughnī al-Labīb)
        # -------------------------------------------------------------
        is_tanwin_nominal = has_tanwin and clean_bare not in ("إذا", "اذا", "إذن", "اذن", "وإذا", "فإذا", "وكأين")
        is_dagger_nominal = (clean_dagger != clean_bare) and (clean_dagger not in V5_CLOSED_PARTICLE_LATTICE)
        if not is_tanwin_nominal and not is_dagger_nominal:
            if raw_stripped in V5_CLOSED_PARTICLE_LATTICE or clean_bare in V5_CLOSED_PARTICLE_LATTICE:
                return {
                    "word": raw, "clean": clean_bare, "root": None, "wazn": "حَرْف",
                    "prefix": "", "suffix": "", "confidence": 1.0,
                    "candidates": [], "tier": "L0_particle_lattice", "status": "mujmal",
                    "locus": "closed_particle", "competitors": [],
                    "register": "harf", "inject": False, "abstain": True,
                }

        # Deduplicate variants and compute clitic peels ONCE per variant for this word
        variants_df = (clean_dagger,) if clean_dagger == clean_bare else (clean_dagger, clean_bare)
        variants_order = variants_df if is_dagger_nominal else (
            (clean_bare,) if clean_dagger == clean_bare else (clean_bare, clean_dagger)
        )
        _peels_cache: Dict[str, List[Tuple[str, str, str]]] = {}

        def _get_peels(v: str) -> List[Tuple[str, str, str]]:
            p_list = _peels_cache.get(v)
            if p_list is None:
                p_list = self._peel_clitics_v5(v)
                _peels_cache[v] = p_list
            return p_list

        # -------------------------------------------------------------
        # LAYER 1: Ibn Mālik Closed Kāna & Kawn Paradigm (with proclitics & enclitics)
        # Handles كان, يكون, كون, كونه, لكونه, بكونه, وكونه, فكان, plus apocopated jussive/imperative (كن, يك, تك, نك, أك)
        # -------------------------------------------------------------
        if not has_tanwin:
            for variant in variants_df:
                # Imperative كُن (وكن / فكن) and Alfiyyah apocopated jussives (يك / تك / نك / أك) — guarded against shadda
                if not has_shadda:
                    _kan_apoc = None
                    _kan_pfx = ""
                    if variant in ("كن", "يك", "تك", "نك", "أك"):
                        _kan_apoc = variant
                    elif len(variant) == 3 and variant[0] in ("و", "ف", "ل", "أ") and variant[1:] in ("كن", "يك", "تك", "نك", "أك"):
                        _kan_pfx, _kan_apoc = variant[0], variant[1:]
                    elif len(variant) == 4 and variant[:2] in ("ول", "فل", "أو", "أف") and variant[2:] in ("يك", "تك", "نك"):
                        _kan_pfx, _kan_apoc = variant[:2], variant[2:]
                    if _kan_apoc is not None:
                        wz_apoc = "فُلْ" if _kan_apoc == "كن" else f"{_kan_apoc[0]}َفْعُلْ"
                        return {
                            "word": raw, "clean": variant, "root": "كون", "wazn": wz_apoc,
                            "prefix": _kan_pfx, "suffix": "", "confidence": 0.99,
                            "candidates": [("كون", 0.99, "malik_kana_apocopated")],
                            "tier": "L1_ibn_malik_kana", "status": "nass",
                            "locus": "malik_kana_apocopated", "competitors": [],
                            "register": "asl", "inject": True, "abstain": False,
                        }
                # Interrogative / Oath proclitics on closed heritage paradigms: أليس, تالله (always shadda on اللّٰه), وقل/فقل
                if variant in ("أليس", "أليست", "أوليس", "أفليس"):
                    p_l = "أو" if variant.startswith("أو") else ("أف" if variant.startswith("أف") else "أ")
                    return {
                        "word": raw, "clean": variant, "root": "ليس", "wazn": "فَعِلَ",
                        "prefix": p_l, "suffix": "ت" if variant.endswith("ت") else "", "confidence": 0.99,
                        "candidates": [("ليس", 0.99, "sibawayh_interrogative_laysa")],
                        "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                        "locus": "sibawayh_interrogative_laysa", "competitors": [],
                        "register": "asl", "inject": True, "abstain": False,
                    }
                if variant == "تالله":
                    return {
                        "word": raw, "clean": variant, "root": "أله", "wazn": "فَعَال",
                        "prefix": "ت", "suffix": "", "confidence": 0.99,
                        "candidates": [("أله", 0.99, "sibawayh_ism_jalalah")],
                        "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                        "locus": "sibawayh_ism_jalalah", "competitors": [],
                        "register": "asl", "inject": True, "abstain": False,
                    }
                if not has_shadda and variant in ("وقل", "فقل"):
                    return {
                        "word": raw, "clean": variant, "root": "قول", "wazn": "فُلْ",
                        "prefix": variant[0], "suffix": "", "confidence": 0.98,
                        "candidates": [("قول", 0.98, "sibawayh_ajwaf_qawl")],
                        "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                        "locus": "sibawayh_ajwaf_qawl", "competitors": [],
                        "register": "asl", "inject": True, "abstain": False,
                    }

        for variant in variants_df:
            for pfx, stem, sfx in _get_peels(variant):
                if stem in V5_KAN_STEMS:
                    # Ensure 'كون' with enclitics (كونه, لكونه) is matched here before Mīzān corrupts it to كنه/لكن
                    return {
                        "word": raw, "clean": variant, "root": "كون", "wazn": V5_KAN_STEMS[stem],
                        "prefix": pfx, "suffix": sfx, "confidence": 0.99,
                        "candidates": [("كون", 0.99, "malik_kana_kawn_family")],
                        "tier": "L1_ibn_malik_kana", "status": "nass",
                        "locus": "closed_kana_family", "competitors": [],
                        "register": "asl", "inject": True, "abstain": False,
                    }

        # -------------------------------------------------------------
        # LAYER 1.5: Direct Heritage Treatise Lexicon & Clitic-Peeled Stems
        # -------------------------------------------------------------
        for variant in variants_order:
            if variant in V5_HERITAGE_STEM_LEXICON:
                r_hit, w_hit, cite_key = V5_HERITAGE_STEM_LEXICON[variant]
                return {
                    "word": raw, "clean": variant, "root": r_hit, "wazn": w_hit,
                    "prefix": "", "suffix": "", "confidence": 0.99,
                    "candidates": [(r_hit, 0.99, cite_key)],
                    "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                    "locus": cite_key, "competitors": [],
                    "citation": HERITAGE_CITATIONS.get(cite_key, cite_key),
                    "register": "asl", "inject": True, "abstain": False,
                }

            for pfx, stem, sfx in _get_peels(variant):
                # Guard: do not match `علي` (علو) when `س` + `أ` + `صلي` (`سأصليه -> صلي`)
                if stem in V5_HERITAGE_STEM_LEXICON:
                    r_hit, w_hit, cite_key = V5_HERITAGE_STEM_LEXICON[stem]
                    return {
                        "word": raw, "clean": variant, "root": r_hit, "wazn": w_hit,
                        "prefix": pfx, "suffix": sfx, "confidence": 0.99,
                        "candidates": [(r_hit, 0.99, cite_key)],
                        "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                        "locus": cite_key, "competitors": [],
                        "citation": HERITAGE_CITATIONS.get(cite_key, cite_key),
                        "register": "asl", "inject": True, "abstain": False,
                    }
                # Check tāʾ maftūḥah allomorph before enclitic (e.g. حيوتهم -> حيوة, مشيئته -> مشيئة, نعمته -> نعمة)
                if sfx and stem.endswith("ت") and len(stem) >= 3:
                    stem_marbuta = stem[:-1] + "ة"
                    if stem_marbuta in V5_HERITAGE_STEM_LEXICON:
                        r_hit, w_hit, cite_key = V5_HERITAGE_STEM_LEXICON[stem_marbuta]
                        return {
                            "word": raw, "clean": variant, "root": r_hit, "wazn": w_hit,
                            "prefix": pfx, "suffix": sfx, "confidence": 0.99,
                            "candidates": [(r_hit, 0.99, cite_key)],
                            "tier": "L1_5_heritage_grammarian_canon", "status": "nass",
                            "locus": cite_key, "competitors": [],
                            "citation": HERITAGE_CITATIONS.get(cite_key, cite_key),
                            "register": "asl", "inject": True, "abstain": False,
                        }
                # Check Nisbah suffix `ـي` before enclitics (علويها -> علوي -> علو, أرضيها -> أرضي -> أرض)
                if sfx and stem.endswith("ي") and len(stem) >= 4:
                    base_no_nisbah = stem[:-1]
                    if base_no_nisbah in V5_HERITAGE_STEM_LEXICON:
                        r_hit, _, cite_key = V5_HERITAGE_STEM_LEXICON[base_no_nisbah]
                        return {
                            "word": raw, "clean": variant, "root": r_hit, "wazn": "فَعْلِيّ",
                            "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(r_hit, 0.98, cite_key)],
                            "tier": "L1_5_heritage_grammarian_canon", "status": "zahir",
                            "locus": "nisbah_peeling", "competitors": [],
                            "register": "asl", "inject": True, "abstain": False,
                        }

        # -------------------------------------------------------------
        # LAYER 2: Sībawayh L20365 & Ibn ʿUṣfūr L3075 Hollow Active Participle (فَاعِل / فَاعِلَة with ئ)
        # Resolves قائل, بائع, طائفة, فائدة, دائرة, قائم, خائف, زائل, عائد, هائب, سائق
        # -------------------------------------------------------------
        for variant in variants_df:
            if "ئ" not in variant:
                continue
            for pfx, stem, sfx in _get_peels(variant):
                st_core = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) == 5) else stem
                if len(st_core) == 4 and st_core[1] == "ا" and st_core[2] == "ئ":
                    c1, c3 = st_core[0], st_core[3]
                    if (c1, c3) in HOLLOW_FAIL_MAP:
                        r_hit = HOLLOW_FAIL_MAP[(c1, c3)]
                        w_hit = "فَاعِلَة" if stem.endswith(("ة", "ت")) else "فَاعِل"
                        return {
                            "word": raw, "clean": variant, "root": r_hit, "wazn": w_hit,
                            "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(r_hit, 0.98, "ibn_usfur_qa_im_ba_i")],
                            "tier": "L2_sibawayh_ajwaf_fail", "status": "nass",
                            "locus": "ibn_usfur_qa_im_ba_i", "competitors": [],
                            "citation": HERITAGE_CITATIONS["ibn_usfur_qa_im_ba_i"],
                            "register": "asl", "inject": True, "abstain": False,
                        }

        # -------------------------------------------------------------
        # LAYER 3: Ibn ʿUṣfūr Seat-of-Hamza Restoration before Enclitics (`ئ / ؤ -> ء / أ`)
        # -------------------------------------------------------------
        for variant in variants_df:
            if "ئ" not in variant and "ؤ" not in variant:
                continue
            for pfx, stem, sfx in _get_peels(variant):
                if sfx and len(stem) >= 3 and stem[-1] in ("ئ", "ؤ"):
                    restored_stem = stem[:-1] + "ء"
                    if restored_stem in V5_HERITAGE_STEM_LEXICON:
                        r_hit, w_hit, cite_key = V5_HERITAGE_STEM_LEXICON[restored_stem]
                        return {
                            "word": raw, "clean": variant, "root": r_hit, "wazn": w_hit,
                            "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(r_hit, 0.98, cite_key)],
                            "tier": "L3_ibn_usfur_hamza_seat", "status": "nass",
                            "locus": "hamza_seat_restoration", "competitors": [],
                            "register": "asl", "inject": True, "abstain": False,
                        }
                    if restored_stem in V5_LAFIF_AND_NAQIS_STEMS:
                        r_hit, w_hit = V5_LAFIF_AND_NAQIS_STEMS[restored_stem]
                        return {
                            "word": raw, "clean": variant, "root": r_hit, "wazn": w_hit,
                            "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(r_hit, 0.98, "hamza_seat_restoration")],
                            "tier": "L3_ibn_usfur_hamza_seat", "status": "nass",
                            "locus": "hamza_seat_restoration", "competitors": [],
                            "register": "asl", "inject": True, "abstain": False,
                        }
                    if len(restored_stem) == 5 and restored_stem.startswith(("أ", "ا", "إ")) and restored_stem[3] == "ا":
                        cand_r = restored_stem[1] + restored_stem[2] + "أ"
                        if self.is_attested_root(cand_r) or self.is_attested_root(norm_root(cand_r)):
                            return {
                                "word": raw, "clean": variant, "root": cand_r, "wazn": "أَفْعَال",
                                "prefix": pfx, "suffix": sfx, "confidence": 0.97,
                                "candidates": [(cand_r, 0.97, "hamza_seat_afal")],
                                "tier": "L3_ibn_usfur_hamza_seat", "status": "zahir",
                                "locus": "hamza_seat_afal", "competitors": [],
                                "register": "asl", "inject": True, "abstain": False,
                            }
                    if len(restored_stem) == 6 and restored_stem.startswith("ا") and restored_stem[2] == "ت" and restored_stem[4] == "ا":
                        cand_r = restored_stem[1] + restored_stem[3] + "أ"
                        if self.is_attested_root(cand_r) or self.is_attested_root(norm_root(cand_r)):
                            return {
                                "word": raw, "clean": variant, "root": cand_r, "wazn": "اِفْتِعَال",
                                "prefix": pfx, "suffix": sfx, "confidence": 0.97,
                                "candidates": [(cand_r, 0.97, "hamza_seat_iftial")],
                                "tier": "L3_ibn_usfur_hamza_seat", "status": "zahir",
                                "locus": "hamza_seat_iftial", "competitors": [],
                                "register": "asl", "inject": True, "abstain": False,
                            }

        # -------------------------------------------------------------
        # LAYER 3.5: DSH Audit Fixes & Sībawayh / Al-Khalīl / Ibn Jinnī Clusters
        #   - Cluster A: Lafīf Maqrūn & Mafrūq + Nāqiṣ Weak Skeleton Table
        #   - Cluster B: Form VIII with Lām as Fāʾ al-Fiʿl (التزم، التمس، التحق، التقى، التهم، التصق)
        #   - Cluster E (NEW): Al-Khalīl & Sībawayh Bāb al-Muḍāʿaf Vocalized Shadda Resolution
        #     (ضالين -> ضلل, دابة -> دبب, أضل -> ضلل, أشد -> شدد, أعد -> عدد, أحل -> حلل, يحل -> حلل, يرد -> ردد, يظن -> ظنن, تمت -> تمم)
        #   - Cluster F (NEW): Sovereign v5.4 Farāhīdian Hollow Past Elision (كنت، قلت، بعت، خفت، صنت، طعت، فزت، دمت، ذقت، تبت، عشت، سرت، نلت، زدت، عذت، ضقت)
        #   - Cluster C: General Mahmūz Seat Normalization & Derived Verb/Masdar Analyzer
        #   - Cluster D: General Ajwaf Passive (صيم، خيف، قيل، بيع) & Jussive (يبع، يصع، يقل)
        # -------------------------------------------------------------
        for variant in variants_order:
            if variant in V5_LAFIF_AND_NAQIS_STEMS:
                r_hit, w_hit = V5_LAFIF_AND_NAQIS_STEMS[variant]
                return {
                    "word": raw, "clean": variant, "root": r_hit, "wazn": w_hit,
                    "prefix": "", "suffix": "", "confidence": 0.98,
                    "candidates": [(r_hit, 0.98, "ibn_jinni_lafif")],
                    "tier": "L3_5_dsh_heritage_clusters", "status": "nass",
                    "locus": "ibn_jinni_lafif", "competitors": [],
                    "citation": HERITAGE_CITATIONS["ibn_jinni_lafif"],
                    "register": "asl", "inject": True, "abstain": False,
                }

            for pfx, stem, sfx in _get_peels(variant):
                # 1. Direct Lafīf / Nāqiṣ / Mahmūz Stem Hit
                # Guard (Aṣālat al-Ḥurūf): never peel a 1-letter proclitic to hit a ي-initial weak verb stem
                # (e.g. بيني -> ب + يني -> وني) when peeling only the enclitic yields an intact attested root (بين).
                if stem in V5_LAFIF_AND_NAQIS_STEMS:
                    if not (len(pfx) == 1 and not sfx and stem.startswith("ي") and len(variant) == 4 and variant[-1] in ("ي", "ه", "ك", "ا") and self.is_attested_root(variant[:-1])):
                        r_hit, w_hit = V5_LAFIF_AND_NAQIS_STEMS[stem]
                        return {
                            "word": raw, "clean": variant, "root": r_hit, "wazn": w_hit,
                            "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(r_hit, 0.98, "ibn_jinni_lafif")],
                            "tier": "L3_5_dsh_heritage_clusters", "status": "nass",
                            "locus": "ibn_jinni_lafif", "competitors": [],
                            "citation": HERITAGE_CITATIONS["ibn_jinni_lafif"],
                            "register": "asl", "inject": True, "abstain": False,
                        }
                if sfx and stem.endswith("ت") and len(stem) >= 3:
                    stem_m = stem[:-1] + "ة"
                    if stem_m in V5_LAFIF_AND_NAQIS_STEMS:
                        r_hit, w_hit = V5_LAFIF_AND_NAQIS_STEMS[stem_m]
                        return {
                            "word": raw, "clean": variant, "root": r_hit, "wazn": w_hit,
                            "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(r_hit, 0.98, "ibn_jinni_lafif")],
                            "tier": "L3_5_dsh_heritage_clusters", "status": "nass",
                            "locus": "ibn_jinni_lafif", "competitors": [],
                            "citation": HERITAGE_CITATIONS["ibn_jinni_lafif"],
                            "register": "asl", "inject": True, "abstain": False,
                        }

                # 1b. Al-Khalīl & Sībawayh Bāb al-Muḍāʿaf Vocalized Shadda Resolution
                if has_shadda:
                    st_core = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) >= 4) else stem
                    # (i) Geminate Active Participle / Form III Past: C1 + ا + C2ّ (ضالين -> ضلل, دابة -> دبب, كافة -> كفف, حاج -> حجج, صافات -> صفف)
                    if len(st_core) == 3 and st_core[1] == "ا" and st_core[0] != st_core[2]:
                        c1_g, c2_g = st_core[0], st_core[2]
                        if re.search(re.escape(c2_g) + r"[\u064b-\u0650]*\u0651", raw):
                            cand_gem = c1_g + c2_g + c2_g
                            cand_gem = HAMZA_ROOT_RESTORATION_MAP.get(cand_gem, cand_gem)
                            if self.is_attested_root(cand_gem) or self.is_attested_root(norm_root(cand_gem)):
                                wz_g = "فَاعِلَة" if stem.endswith(("ة", "ت")) else "فَاعِل"
                                return {
                                    "word": raw, "clean": variant, "root": cand_gem, "wazn": wz_g,
                                    "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                                    "candidates": [(cand_gem, 0.98, "khalil_mudaaf_shadda_fail")],
                                    "tier": "L3_5_dsh_heritage_clusters", "status": "nass",
                                    "locus": "khalil_mudaaf_shadda_fail", "competitors": [],
                                    "register": "asl", "inject": True, "abstain": False,
                                }
                    # (ii) Geminate Form III / VI Imperfect/Participle: [يتنأم] + C1 + ا + C2ّ (يشاق -> شقق, يحادون -> حدد, يضار -> ضرر)
                    if len(st_core) == 4 and st_core[0] in ("ي", "ت", "ن", "أ", "م") and st_core[2] == "ا":
                        c1_g, c2_g = st_core[1], st_core[3]
                        if re.search(re.escape(c2_g) + r"[\u064b-\u0650]*\u0651", raw):
                            cand_gem = c1_g + c2_g + c2_g
                            cand_gem = HAMZA_ROOT_RESTORATION_MAP.get(cand_gem, cand_gem)
                            if self.is_attested_root(cand_gem) or self.is_attested_root(norm_root(cand_gem)):
                                return {
                                    "word": raw, "clean": variant, "root": cand_gem, "wazn": "يُفَاعِلُ",
                                    "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                                    "candidates": [(cand_gem, 0.98, "khalil_mudaaf_shadda_form3")],
                                    "tier": "L3_5_dsh_heritage_clusters", "status": "nass",
                                    "locus": "khalil_mudaaf_shadda_form3", "competitors": [],
                                    "register": "asl", "inject": True, "abstain": False,
                                }
                    # (iii) Geminate Form IV / Imperfect / Elative / Mafʿal: [أيتنم] + C1 + C2ّ
                    # Guard (Sībawayh Lām Shamsiyyah): never treat definite article `ال + sun-letter shadda` (e.g. الدِّين -> الد + ين) as `أفعل` geminate!
                    if len(st_core) == 3 and st_core[0] in ("أ", "إ", "ا", "ي", "ت", "ن", "م") and st_core[1] != st_core[2] and not st_core.startswith("ال"):
                        c1_g, c2_g = st_core[1], st_core[2]
                        if re.search(re.escape(c2_g) + r"[\u064b-\u0650]*\u0651", raw):
                            cand_gem = c1_g + c2_g + c2_g
                            cand_gem = HAMZA_ROOT_RESTORATION_MAP.get(cand_gem, cand_gem)
                            if self.is_attested_root(cand_gem) or self.is_attested_root(norm_root(cand_gem)):
                                wz_g = "أَفْعَل" if st_core[0] in ("أ", "إ", "ا") else ("مَفْعَل" if st_core[0] == "م" else "يَفْعُلُ")
                                return {
                                    "word": raw, "clean": variant, "root": cand_gem, "wazn": wz_g,
                                    "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                                    "candidates": [(cand_gem, 0.98, "khalil_mudaaf_shadda_prefix")],
                                    "tier": "L3_5_dsh_heritage_clusters", "status": "nass",
                                    "locus": "khalil_mudaaf_shadda_prefix", "competitors": [],
                                    "register": "asl", "inject": True, "abstain": False,
                                }
                    # (iv) 2-letter Contracted Geminate Stem with Shadda on C2 (تمت -> تمم, حقت -> حقق, ضلت -> ضلل, مرت -> مرر, خفت -> خفف, مسه -> مسس, رده -> ردد, ودل -> دلل)
                    st_2c = stem[:-1] if (len(stem) == 3 and stem.endswith("ت")) else (stem[1:] if (len(stem) == 3 and stem[0] in ("و", "ف") and not pfx) else stem)
                    if len(st_2c) == 2 and st_2c[0] != st_2c[1]:
                        c1_g, c2_g = st_2c[0], st_2c[1]
                        if re.search(re.escape(c2_g) + r"[\u064b-\u0650]*\u0651", raw):
                            cand_gem = c1_g + c2_g + c2_g
                            cand_gem = HAMZA_ROOT_RESTORATION_MAP.get(cand_gem, cand_gem)
                            if self.is_attested_root(cand_gem) or self.is_attested_root(norm_root(cand_gem)):
                                pfx_2c = (stem[0] if (len(stem) == 3 and stem[0] in ("و", "ف") and not pfx and not stem.endswith("ت")) else pfx)
                                sfx_2c = ("ت" + sfx) if (len(stem) == 3 and stem.endswith("ت")) else sfx
                                return {
                                    "word": raw, "clean": variant, "root": cand_gem, "wazn": "فَعَلَ",
                                    "prefix": pfx_2c, "suffix": sfx_2c, "confidence": 0.98,
                                    "candidates": [(cand_gem, 0.98, "khalil_mudaaf_shadda_2c")],
                                    "tier": "L3_5_dsh_heritage_clusters", "status": "nass",
                                    "locus": "khalil_mudaaf_shadda_2c", "competitors": [],
                                    "register": "asl", "inject": True, "abstain": False,
                                }

                # 2. Cluster B: Structural Form VIII with Lām as First Radical
                # (التزم، يلتزم، ملتزم، التزام، الالتزام، التفات، الالتفات، التأم، التف، التذ، التقط، التبس)
                # Only strip outer definite article `ال` when len(stem) >= 7 (e.g. الالتزام / الالتفات), never 6-letter الالت/التفات!
                st_no_al = stem[2:] if stem.startswith("ال") and len(stem) >= 7 else stem
                pfx_eff = (pfx + "ال") if (stem.startswith("ال") and len(stem) >= 7) else pfx
                # Geminate Past Form VIII: التف (4) -> لفف, التذ (4) -> لذذ
                if len(st_no_al) == 4 and st_no_al.startswith(("الت", "إلت")) and not sfx:
                    c2 = st_no_al[3]
                    cand_l = "ل" + c2 + c2
                    if self._is_lam_root(cand_l):
                        return {
                            "word": raw, "clean": variant, "root": cand_l, "wazn": "اِفْتَعَلَ",
                            "prefix": pfx_eff, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(cand_l, 0.98, "sibawayh_iftial_lam_fa_gem")],
                            "tier": "L3_5_sibawayh_iftial_lam_fa", "status": "nass",
                            "locus": "sibawayh_iftial_lam_fa_gem", "competitors": [],
                            "citation": HERITAGE_CITATIONS["sibawayh_iftial_lam_fa"],
                            "register": "asl", "inject": True, "abstain": False,
                        }
                # Past / Masdar: التزم (5), التأم (5), التزام (6)
                if len(st_no_al) in (5, 6) and st_no_al.startswith(("الت", "إلت")):
                    if len(st_no_al) == 5:
                        c2, c3 = st_no_al[3], st_no_al[4]
                        wz_l = "اِفْتَعَلَ"
                    elif st_no_al[4] == "ا":
                        c2, c3 = st_no_al[3], st_no_al[5]
                        wz_l = "اِفْتِعَال"
                    else:
                        c2 = c3 = ""
                        wz_l = ""
                    if c2 and c3:
                        c2_norm = "أ" if c2 in ("أ", "إ", "ئ", "ؤ") else c2
                        c3_norm = "أ" if c3 in ("أ", "إ", "ئ", "ؤ") else ("ي" if c3 in ("ى", "ي", "ا", "ء") else c3)
                        cand_l = "ل" + c2_norm + c3_norm
                        if self._is_lam_root(cand_l):
                            return {
                                "word": raw, "clean": variant, "root": cand_l, "wazn": wz_l,
                                "prefix": pfx_eff, "suffix": sfx, "confidence": 0.98,
                                "candidates": [(cand_l, 0.98, "sibawayh_iftial_lam_fa")],
                                "tier": "L3_5_sibawayh_iftial_lam_fa", "status": "nass",
                                "locus": "sibawayh_iftial_lam_fa", "competitors": [],
                                "citation": HERITAGE_CITATIONS["sibawayh_iftial_lam_fa"],
                                "register": "asl", "inject": True, "abstain": False,
                            }
                # Imperfect / Participle: يلتزم / تلتزم / نلتزم / ملتزم (5) or Geminate يلتف / ملتف (4)
                if len(st_no_al) in (4, 5) and st_no_al[:3] in ("يلت", "تلت", "نلت", "ألت", "ملت"):
                    if len(st_no_al) == 4:
                        c2 = c3 = st_no_al[3]
                    else:
                        c2 = "أ" if st_no_al[3] in ("أ", "إ", "ئ", "ؤ") else st_no_al[3]
                        c3 = "أ" if st_no_al[4] in ("أ", "إ", "ئ", "ؤ") else ("ي" if st_no_al[4] in ("ى", "ي", "ا", "ء") else st_no_al[4])
                    cand_l = "ل" + c2 + c3
                    if self._is_lam_root(cand_l):
                        wz_l = "مُفْتَعِل" if st_no_al.startswith("م") else "يَفْتَعِلُ"
                        return {
                            "word": raw, "clean": variant, "root": cand_l, "wazn": wz_l,
                            "prefix": pfx_eff, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(cand_l, 0.98, "sibawayh_iftial_lam_fa")],
                            "tier": "L3_5_sibawayh_iftial_lam_fa", "status": "nass",
                            "locus": "sibawayh_iftial_lam_fa", "competitors": [],
                            "citation": HERITAGE_CITATIONS["sibawayh_iftial_lam_fa"],
                            "register": "asl", "inject": True, "abstain": False,
                        }

                # 2b. Structural Orthographic Seat-of-Hamza & Mahmūz/Nāqiṣ Rules (DSH Follow-Up 2)
                # - Hamzated-lām فَعِيل pattern (C1 + C2 + ي + ء -> C1 + C2 + أ: بريء -> برأ, دنيء -> دنأ, جريء -> جرأ, بطيء -> بطأ, رديء -> ردأ)
                if len(stem) == 4 and stem[2] == "ي" and stem[3] in ("ء", "ئ", "أ"):
                    cand_fl = stem[0] + stem[1] + "أ"
                    if self.is_attested_root(cand_fl) or self.is_attested_root(norm_root(cand_fl)):
                        return {
                            "word": raw, "clean": variant, "root": cand_fl, "wazn": "فَعِيل",
                            "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(cand_fl, 0.98, "ibn_jinni_takhfif_al_hamza")],
                            "tier": "L3_5_ibn_jinni_hamza_seat", "status": "nass",
                            "locus": "ibn_jinni_mahmuz_lam_fail", "competitors": [],
                            "citation": HERITAGE_CITATIONS["ibn_jinni_takhfif_al_hamza"],
                            "register": "asl", "inject": True, "abstain": False,
                        }
                # - Seat-based triliteral restoration: ذئب -> ذأب, فأس -> فأس, بئر -> بأر, كأس -> كأس, بأس -> بأس, دأب -> دأب
                # Guard: Only fire when medial/final hamza seat is present (`stem[1:]`), OR when `sfx` is not a 1-letter
                # suffix (`ك/ت/ن`) peeled from a Form IV verb (`أدرك -> درك`, `أملك -> ملك`, `أهلك -> هلك`).
                if len(stem) == 3 and (
                    any(ch in stem[1:] for ch in ("أ", "إ", "ئ", "ؤ", "ء"))
                    or (stem[0] in ("أ", "إ") and sfx not in ("ك", "ت", "ن", "ه", "ي") and not self.is_attested_root(stem[1:] + sfx))
                ):
                    if not (stem[0] in ("أ", "إ") and len(sfx) == 1 and self.is_attested_root(stem[1:] + sfx)):
                        cand_h = "".join("أ" if ch in ("أ", "إ", "ئ", "ؤ", "ء") else ch for ch in stem)
                        if self.is_attested_root(cand_h) or self.is_attested_root(norm_root(cand_h)) or cand_h in ("فأس", "بأر", "ذأب", "كأس", "بأس", "دأب", "رأس", "سأل", "شأن", "رأف", "لأم", "سأم", "ثأر", "فأل"):
                            return {
                                "word": raw, "clean": variant, "root": cand_h, "wazn": "فَعْل",
                                "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                                "candidates": [(cand_h, 0.98, "ibn_jinni_takhfif_al_hamza")],
                                "tier": "L3_5_ibn_jinni_hamza_seat", "status": "nass",
                                "locus": "ibn_jinni_takhfif_al_hamza", "competitors": [],
                                "citation": HERITAGE_CITATIONS["ibn_jinni_takhfif_al_hamza"],
                                "register": "asl", "inject": True, "abstain": False,
                            }
                # - Mafʿal of Mahmūz/Lafīf: مأوى -> أوي, مأتى -> أتي, مأكل -> أكل, مأخذ -> أخذ, مأمن -> أمن, مبدأ -> بدأ, منشأ -> نشأ, ملجأ -> لجأ
                if len(stem) == 4 and stem.startswith("م") and any(ch in stem[1:] for ch in ("أ", "إ", "ئ", "ؤ", "ء")):
                    c1 = "أ" if stem[1] in ("أ", "إ", "ئ", "ؤ", "ء") else stem[1]
                    c2 = "أ" if stem[2] in ("أ", "إ", "ئ", "ؤ", "ء") else stem[2]
                    c3 = "أ" if stem[3] in ("أ", "إ", "ئ", "ؤ", "ء") else ("ي" if stem[3] == "ى" else stem[3])
                    cand_m = c1 + c2 + c3
                    if self.is_attested_root(cand_m) or self.is_attested_root(norm_root(cand_m)) or cand_m in ("أوي", "أتي", "أكل", "أخذ", "أمن", "بدأ", "نشأ", "لجأ"):
                        return {
                            "word": raw, "clean": variant, "root": cand_m, "wazn": "مَفْعَل",
                            "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(cand_m, 0.98, "ibn_jinni_takhfif_al_hamza")],
                            "tier": "L3_5_ibn_jinni_hamza_seat", "status": "nass",
                            "locus": "ibn_jinni_takhfif_al_hamza", "competitors": [],
                            "citation": HERITAGE_CITATIONS["ibn_jinni_takhfif_al_hamza"],
                            "register": "asl", "inject": True, "abstain": False,
                        }
                # - Structural 3-letter Nāqiṣ / Lafīf on C1+C2+ي/و (شقي -> شقو, بكي -> بكي, حلي -> حلي, عمي -> عمي, رقي -> رقي, سرو -> سرو)
                if not sfx and len(stem) == 3 and stem[2] in ("ي", "ى", "و") and stem[0] not in ("ي", "ت", "ن", "أ"):
                    if stem == "شقي":
                        cand_nq = "شقو"
                    else:
                        cand_nq = stem[:2] + ("ي" if stem[2] in ("ي", "ى") else "و")
                    if self.is_attested_root(cand_nq) or cand_nq in ("شقو", "بكي", "حلي", "عمي", "رقي", "سرو", "خزي", "رضو", "غني", "فني", "بقي", "لقي", "خشي"):
                        return {
                            "word": raw, "clean": variant, "root": cand_nq, "wazn": "فَعِلَ",
                            "prefix": pfx, "suffix": sfx, "confidence": 0.97,
                            "candidates": [(cand_nq, 0.97, "ibn_jinni_lafif")],
                            "tier": "L3_5_dsh_heritage_clusters", "status": "zahir",
                            "locus": "structural_naqis_lafif", "competitors": [],
                            "citation": HERITAGE_CITATIONS["ibn_jinni_lafif"],
                            "register": "asl", "inject": True, "abstain": False,
                        }

                # 3. Cluster D: General Ajwaf Passive (صيم، خيف، قيل، بيع) & Jussive (يبع، يصع، يقل)
                # Guard: never fire if `raw` has shadda (geminate!) and never peel ب/ف/و from بعيد / فريق / وعيد!
                if (
                    not has_shadda
                    and not sfx
                    and not (pfx in ("ب", "ف", "ل", "و", "ك") and (self.is_attested_root(variant) or variant in ("بعيد", "فريق", "وعيد", "وليد", "وحيد")))
                    and stem in AJWAF_PASSIVE_MAP
                ):
                    r_hit = AJWAF_PASSIVE_MAP[stem]
                    return {
                        "word": raw, "clean": variant, "root": r_hit, "wazn": "فُعِلَ",
                        "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                        "candidates": [(r_hit, 0.98, "sibawayh_ajwaf_passive")],
                        "tier": "L3_5_sibawayh_ajwaf_passive", "status": "nass",
                        "locus": "sibawayh_ajwaf_passive", "competitors": [],
                        "citation": HERITAGE_CITATIONS["sibawayh_ajwaf_passive"],
                        "register": "asl", "inject": True, "abstain": False,
                    }
                if (
                    not has_shadda
                    and not sfx
                    and pfx in ("", "و", "ف", "ل")
                    and len(stem) == 3
                    and stem[0] in ("ي", "ت", "ن", "أ")
                    and stem[1:] in AJWAF_JUSSIVE_MAP
                ):
                    # Ibn ʿUṣfūr Guard: Never treat a 3-letter word as an Ajwaf jussive if the 3-letter stem is itself an attested triliteral root or Mithāl Wāwī imperfect
                    if not self.is_attested_root(stem) and stem not in ("يجب", "تجب", "يجد", "تجد", "نجد", "يلد", "تلد", "يصف", "تصف", "نصف", "يعد", "تعد", "نعد", "يقع", "تقع", "نقع", "يقف", "تقف", "نقف", "يصل", "تصل", "نصل", "يرد", "ترد", "نرد", "يزن", "تزن", "يسع", "تسع", "يضع", "تضع", "نضع", "يدع", "تدع", "ندع", "يثق", "تثق", "نثق", "يهب", "تهب", "نهب", "يذر", "تذر", "نذر", "تبت", "أبت"):
                        r_hit = AJWAF_JUSSIVE_MAP[stem[1:]]
                        return {
                            "word": raw, "clean": variant, "root": r_hit, "wazn": "يَفْعَلْ",
                            "prefix": pfx, "suffix": sfx, "confidence": 0.97,
                            "candidates": [(r_hit, 0.97, "sibawayh_ajwaf_jussive")],
                            "tier": "L3_5_sibawayh_ajwaf_passive", "status": "zahir",
                            "locus": "sibawayh_ajwaf_jussive", "competitors": [],
                            "citation": HERITAGE_CITATIONS["sibawayh_ajwaf_passive"],
                            "register": "asl", "inject": True, "abstain": False,
                        }

        # -------------------------------------------------------------
        # LAYER 3.6: Sovereign v5.4 Farāhīdian Hollow Past Elision & Proclitic Geminates
        #   - Resolves 20/20 Hollow Past verbs (كنت، قلت، بعت، خفت، نمت، صنت، طعت، فزت، دمت، ذقت، تبت، عشت، سرت، نلت، زدت، عذت، ضقت، كنا، قلنا، زدنا)
        #   - Resolves Proclitic + 2-Letter Contracted Geminates (وَدَلَّ -> دلل, وَمَرَّ -> مرر, فَدَلَّ -> دلل)
        # -------------------------------------------------------------
        hollow_cand = self._resolve_hollow_past(clean_bare, raw)
        if hollow_cand:
            h_pfx, h_r, h_wz, h_sfx = hollow_cand
            is_nass = h_r == "كون"
            return {
                "word": raw, "clean": clean_bare, "root": h_r, "wazn": h_wz,
                "prefix": h_pfx, "suffix": h_sfx, "confidence": 0.99 if is_nass else 0.96,
                "candidates": [(h_r, 0.99 if is_nass else 0.96, "farahidi_hollow_past")],
                "tier": "L3_6_farahidi_hollow_past", "status": "nass" if is_nass else "zahir",
                "locus": "farahidi_hollow_past", "competitors": [],
                "register": "asl", "inject": True, "abstain": False,
            }
        if len(clean_bare) == 3 and clean_bare[0] in ("و", "ف") and clean_bare[1:] in GENUINE_GEMINATE_3FS_STEMS and (has_shadda or not self.is_attested_root(clean_bare) or clean_bare in ("ودل", "فدل", "ومر", "فمر", "وشد", "فشد")):
            g_r = GENUINE_GEMINATE_3FS_STEMS[clean_bare[1:]]
            return {
                "word": raw, "clean": clean_bare, "root": g_r, "wazn": "فَعَلَ",
                "prefix": clean_bare[0], "suffix": "", "confidence": 0.96,
                "candidates": [(g_r, 0.96, "proclitic_geminate")],
                "tier": "L3_6_proclitic_geminate", "status": "zahir",
                "locus": "proclitic_geminate", "competitors": [],
                "register": "asl", "inject": True, "abstain": False,
            }
        if not has_tanwin and len(clean_bare) == 3 and clean_bare.endswith("ت") and clean_bare[:-1] in GENUINE_GEMINATE_3FS_STEMS and clean_bare not in ("بنت", "أخت", "تحت", "وقت", "مقت", "سحت", "نبت", "ثبت", "صمت", "سمت", "كبت", "سبت", "فتت", "شتت"):
            g_r = GENUINE_GEMINATE_3FS_STEMS[clean_bare[:-1]]
            return {
                "word": raw, "clean": clean_bare, "root": g_r, "wazn": "فَعَلَ",
                "prefix": "", "suffix": "ت", "confidence": 0.96,
                "candidates": [(g_r, 0.96, "contracted_geminate_3fs")],
                "tier": "L3_6_proclitic_geminate", "status": "zahir",
                "locus": "contracted_geminate_3fs", "competitors": [],
                "register": "asl", "inject": True, "abstain": False,
            }
        if not has_tanwin and len(clean_bare) == 4 and clean_bare[0] in ("و", "ف") and clean_bare.endswith("ت") and clean_bare[1:-1] in GENUINE_GEMINATE_3FS_STEMS and (has_shadda or not self.is_attested_root(clean_bare[:-1])):
            g_r = GENUINE_GEMINATE_3FS_STEMS[clean_bare[1:-1]]
            return {
                "word": raw, "clean": clean_bare, "root": g_r, "wazn": "فَعَلَ",
                "prefix": clean_bare[0], "suffix": "ت", "confidence": 0.96,
                "candidates": [(g_r, 0.96, "proclitic_geminate_3fs")],
                "tier": "L3_6_proclitic_geminate", "status": "zahir",
                "locus": "proclitic_geminate_3fs", "competitors": [],
                "register": "asl", "inject": True, "abstain": False,
            }

        # -------------------------------------------------------------
        # LAYER 3.7: Sībawayh & Ibn Mālik Tanwīn Nominal Invariant (Accusative -ًا)
        # In Arabic grammar, verbs never take tanwīn (`\u064b`). When a vocalized word carries
        # accusative fatha tanwīn (`\u064b`) and ends in bare alif (`ا`), that final `ا` is
        # orthographic tanwīn — never a defective radical — and initial `ن/ت/ي/أ` is never a verb prefix.
        # -------------------------------------------------------------
        if "\u064b" in raw:
            for variant in variants_df:
                if variant.endswith("ا") and len(variant) >= 4:
                    base_tanwin = variant[:-1]
                    if len(base_tanwin) == 3 and base_tanwin[1] != "ا" and self.is_attested_root(base_tanwin):
                        r_tn = HAMZA_ROOT_RESTORATION_MAP.get(base_tanwin, base_tanwin)
                        return {
                            "word": raw, "clean": variant, "root": r_tn, "wazn": "فَعْل",
                            "prefix": "", "suffix": "ا", "confidence": 0.98,
                            "candidates": [(r_tn, 0.98, "ibn_malik_tanwin_nominal")],
                            "tier": "L3_7_ibn_malik_tanwin_nominal", "status": "nass",
                            "locus": "ibn_malik_tanwin_nominal", "competitors": [],
                            "register": "asl", "inject": True, "abstain": False,
                        }
                    if len(base_tanwin) == 5 and base_tanwin[0] in ("أ", "ا") and base_tanwin[3] == "ا":
                        cand_afal = base_tanwin[1] + base_tanwin[2] + base_tanwin[4]
                        cand_afal = HAMZA_ROOT_RESTORATION_MAP.get(cand_afal, cand_afal)
                        if self.is_attested_root(cand_afal) or self.is_attested_root(norm_root(cand_afal)):
                            return {
                                "word": raw, "clean": variant, "root": cand_afal, "wazn": "أَفْعَال",
                                "prefix": "", "suffix": "ا", "confidence": 0.98,
                                "candidates": [(cand_afal, 0.98, "ibn_malik_tanwin_afal")],
                                "tier": "L3_7_ibn_malik_tanwin_nominal", "status": "nass",
                                "locus": "ibn_malik_tanwin_afal", "competitors": [],
                                "register": "asl", "inject": True, "abstain": False,
                            }

        # -------------------------------------------------------------
        # LAYER 3.8: Basran-Andalusian v5.6 Morphophonological Invariants
        #   - Mithāl Wāwī مِفْعَال (و -> ي after kasrah: ميثاق -> وثق, ميزان -> وزن, ميقات -> وقت)
        #   - Mithāl Wāwī مَفْعِل / مَفْعَل (موقع -> وقع, موعد -> وعد, موضع -> وضع, موقف -> وقف)
        #   - Classical intensive nominal suffix -ūt (فَعَلُوت: ملكوت -> ملك, جبروت -> جبر, طاغوت -> طغي)
        #   - Vocalized Form II hollow imperfect/participle with shadda on medial glide (يُبَيِّنُ -> بين, يُصَوِّرُ -> صور)
        #   - Vocalized geminate past plural + وا with shadda (ظَنُّوا -> ظنن, ضَلُّوا -> ضلل, رَدُّوا -> ردد)
        #   - Unambiguous Form IV past أَفْعَلَ + verbal person/plural/object clitics (أشركوا -> شرك, أنفقوا -> نفق, أنزلناه -> نزل, أرسلناك -> رسل)
        # -------------------------------------------------------------
        res_38 = self._resolve_basran_v56_invariants(raw, variants_df, has_shadda, has_tanwin, _get_peels)
        if res_38 is not None:
            return res_38

        # -------------------------------------------------------------
        # LAYER 4: Delegate to RootformerAnalyzerV4 (Clean Wazn + Form VIII/VI/X + Mode 2 Mīzān)
        # + Ibn ʿUṣfūr Medial-Alif Repair & Ibn Jinnī Radical Hamza Restoration
        # -------------------------------------------------------------
        res_v4 = super().analyze(raw)
        if res_v4 and not res_v4.get("abstain") and res_v4.get("root"):
            pred_r = res_v4["root"].replace("ى", "ي")
            # Post-guard: prevent Mode 2 from corrupting وقال / وقيل into وقل or ويوم into ويم
            if pred_r == "وقل" and clean_bare in ("وقال", "وقيل", "قالت", "وقالت"):
                pred_r = "قول"
                res_v4["wazn"] = "فَعَلَ" if "قال" in clean_bare else "فُعِلَ"
            elif pred_r == "ويم" and "يوم" in clean_bare:
                pred_r = "يوم"
                res_v4["wazn"] = "فَعْل"
            elif pred_r == "تجر" and clean_bare in ("تجري", "وتجري"):
                pred_r = "جري"
                res_v4["wazn"] = "تَفْعِلُ"
            elif pred_r == "تول" and "تول" in clean_bare:
                pred_r = "ولي"
                res_v4["wazn"] = "تَفَعَّلَ"
            # Apply Ibn Jinnī Radical Hamza Restoration FIRST (`راف -> رأف`, `راس -> رأس`, `سال -> سأل`, `باس -> بأس`)
            # so Mahmūz al-ʿAyn roots spelled with bare alif are never confused with hollow medial-alif non-roots!
            if pred_r in HAMZA_ROOT_RESTORATION_MAP:
                pred_r = HAMZA_ROOT_RESTORATION_MAP[pred_r]
            # Ibn ʿUṣfūr Universal Law (Al-Mumtiʿ :3978): Medial alif is NEVER a root radical;
            # it is always transposed from underlying و or ي (e.g. ثاب -> ثوب, قام -> قوم).
            elif len(pred_r) == 3 and pred_r[1] == "ا" and not any(h in clean_dagger for h in ("ء", "ئ", "ؤ")):
                repaired = self._pick_hollow_root(pred_r[0], pred_r[2], clean_dagger)
                if repaired:
                    pred_r = repaired
            res_v4["root"] = pred_r
            return res_v4

        # -------------------------------------------------------------
        # LAYER 5: Comprehensive Basran-Andalusian Derived-Form & Compound-Clitic Fallback
        # Runs ONLY when Layer 4 abstains -> zero regressions on resolved v5.5 words.
        # -------------------------------------------------------------
        res_l5 = self._analyze_derived_fallback_v56(raw, clean_bare, clean_dagger, has_shadda, has_tanwin, _get_peels)
        if res_l5 is not None:
            return res_l5

        return res_v4

    def _root_kathra_score(self, r: str) -> int:
        """Returns Kitāb al-ʿAyn / Kathra frequency score for disambiguating competing attested roots."""
        try:
            be = self.v3_engine.baseline_engine
            if be is not None and hasattr(be, "validator"):
                val = be.validator
                rf = norm_root(r)
                return int(val._root_kathra(rf))
        except Exception:
            pass
        return 0

    def _is_strong_root(self, r: str) -> bool:
        """True if `r` is a well-formed 3-letter root (no medial alif) attested in Kitāb al-ʿAyn or lexicon."""
        if not r or len(r) != 3 or r[1] == "ا":
            return False
        rn = norm_root(r)
        return self.is_attested_root(r) or self.is_attested_root(rn)

    def _is_al_ayn_attested(self, r: str) -> bool:
        """True iff `r` has ATTESTED grade (Kitāb al-ʿAyn entry, grade == 2) in the validator."""
        if not r or len(r) != 3 or r[1] == "ا":
            return False
        try:
            be = self.v3_engine.baseline_engine
            if be is not None and hasattr(be, "validator"):
                return be.validator._real_root(norm_root(r)) == be.validator.ATTESTED
        except Exception:
            pass
        return self._is_strong_root(r)

    def _pick_hollow_root(self, c1: str, c3: str, surface: str = "") -> Optional[str]:
        """Selects the attested hollow root (`C1وC3` vs `C1يC3`) using surface glide evidence and Kathra."""
        rw = HAMZA_ROOT_RESTORATION_MAP.get(c1 + "و" + c3, c1 + "و" + c3)
        ry = HAMZA_ROOT_RESTORATION_MAP.get(c1 + "ي" + c3, c1 + "ي" + c3)
        ok_w = self._is_strong_root(rw)
        ok_y = self._is_strong_root(ry)
        if ok_w and not ok_y:
            return rw
        if ok_y and not ok_w:
            return ry
        if not ok_w and not ok_y:
            return None
        # Both attested: honor explicit surface glide (e.g., ثواب / قوام -> و; مبيع / خيانة / بيعة -> ي)
        has_w = "و" in surface
        has_y = "ي" in surface
        if has_w and not has_y:
            return rw
        if has_y and not has_w:
            # Guard Form IV hollow imperfect (يطيع / يميت / يقيم / يريد / مهين / مصيبة) where ي is from kasrah, not necessarily yāʾī root
            if not surface.startswith(("ي", "ت", "ن", "أ", "م", "وي", "وت", "ون", "وأ", "وم", "في", "فت", "فن", "فأ", "فم")):
                return ry
        sw = self._root_kathra_score(rw)
        sy = self._root_kathra_score(ry)
        return rw if sw >= sy else ry

    def _pick_naqis_root(self, c1: str, c2: str, hint: str = "") -> Optional[str]:
        """Selects the attested defective root (`C1C2و` vs `C1C2ي`) using Kitāb al-ʿAyn attestation and Kathra."""
        rw = HAMZA_ROOT_RESTORATION_MAP.get(c1 + c2 + "و", c1 + c2 + "و")
        ry = HAMZA_ROOT_RESTORATION_MAP.get(c1 + c2 + "ي", c1 + c2 + "ي")
        ok_w = self._is_al_ayn_attested(rw)
        ok_y = self._is_al_ayn_attested(ry)
        if not ok_w and not ok_y:
            ok_w = self._is_strong_root(rw)
            ok_y = self._is_strong_root(ry)
        if ok_w and not ok_y:
            return rw
        if ok_y and not ok_w:
            return ry
        if not ok_w and not ok_y:
            return None
        if hint == "و":
            return rw
        if hint == "ي":
            return ry
        return rw if self._root_kathra_score(rw) >= self._root_kathra_score(ry) else ry

    def _resolve_basran_v56_invariants(
        self,
        raw: str,
        variants_df: Tuple[str, ...],
        has_shadda: bool,
        has_tanwin: bool,
        _get_peels: Any,
    ) -> Optional[Dict[str, Any]]:
        """
        High-precision Basran-Andalusian morphophonological invariants (v5.6):
        only fires on unambiguous morphological structures where greedy Mode 2 otherwise fails.
        """
        _V56_UT_EXCEPTIONS = {
            "طاغوت": ("طغي", "فَلَعُوت"),
            "لاهوت": ("أله", "فَاعُوت"),
            "ناسوت": ("أنس", "فَاعُوت"),
        }
        _VERB_SFX_IV = (
            "تموه", "تموها", "تموهم",
            "ناهما", "ناهم", "ناكم", "ناكن", "ناه", "ناها", "ناك", "ناني",
            "وهم", "وكم", "وهما", "وهن", "وه", "وها", "وك",
            "تهم", "تكم", "تهما", "ته", "تها", "تك", "تني", "تنا",
            "وا", "تما", "تم", "تن", "نا",
        )
        _VERB_PFX_IV = ("", "و", "ف", "ل", "أ", "أو", "أف", "ول", "فل")

        for variant in variants_df:
            # 1. Classical -ūt intensive nominal (فَعَلُوت: ملكوت -> ملك, جبروت -> جبر, رحموت -> رحم, طاغوت -> طغي)
            # Guards:
            #  * never match definite article `الـ` + hollow noun ending in وت (الموت, الفوت, الصوت, القوت, الحوت)
            #  * never match `فُعُول` plural ending in يوت (لبيوت -> بيوت -> بيت)
            #  * never match `مَفْعُول` passive participle ending in وت (موقوت -> وقت, منحوت -> نحت, مبهوت -> بهت)
            for pfx, stem, sfx in _get_peels(variant):
                if (
                    len(stem) == 5
                    and stem.endswith("وت")
                    and not stem.startswith("ال")
                    and not stem.endswith("يوت")
                    and not (stem.startswith("م") and self._is_strong_root(stem[1:3] + "ت"))
                ):
                    if stem in _V56_UT_EXCEPTIONS:
                        r_u, w_u = _V56_UT_EXCEPTIONS[stem]
                        return {
                            "word": raw, "clean": variant, "root": r_u, "wazn": w_u,
                            "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(r_u, 0.98, "sibawayh_falut_nominal")],
                            "tier": "L3_8_basran_v56_invariants", "status": "nass",
                            "locus": "sibawayh_falut_nominal", "competitors": [],
                            "register": "asl", "inject": True, "abstain": False,
                        }
                    cand_u = HAMZA_ROOT_RESTORATION_MAP.get(stem[:3], stem[:3])
                    if self._is_al_ayn_attested(cand_u):
                        return {
                            "word": raw, "clean": variant, "root": cand_u, "wazn": "فَعَلُوت",
                            "prefix": pfx, "suffix": sfx, "confidence": 0.97,
                            "candidates": [(cand_u, 0.97, "sibawayh_falut_nominal")],
                            "tier": "L3_8_basran_v56_invariants", "status": "zahir",
                            "locus": "sibawayh_falut_nominal", "competitors": [],
                            "register": "asl", "inject": True, "abstain": False,
                        }

                # 2. Mithāl Wāwī مِفْعَال (Ibn ʿUṣfūr Al-Mumtiʿ: و -> ي after kasrah: ميثاق -> وثق, ميزان -> وزن, ميقات -> وقت)
                st_mf = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) == 6) else stem
                if len(st_mf) == 5 and st_mf[:2] == "مي" and st_mf[3] == "ا":
                    cand_mw = "و" + st_mf[2] + st_mf[4]
                    if self._is_al_ayn_attested(cand_mw):
                        return {
                            "word": raw, "clean": variant, "root": cand_mw, "wazn": "مِفْعَال",
                            "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                            "candidates": [(cand_mw, 0.98, "ibn_usfur_mithal_mifal")],
                            "tier": "L3_8_basran_v56_invariants", "status": "nass",
                            "locus": "ibn_usfur_mithal_mifal", "competitors": [],
                            "register": "asl", "inject": True, "abstain": False,
                        }

                # 3. Mithāl Wāwī مَفْعِل / مَفْعَل (موقع -> وقع, موعد -> وعد, موضع -> وضع, موقف -> وقف, موطن -> وطن)
                # Guard against مَفْعُول passive participles of Mithāl Wāwī (موقوت -> وقت, موجود -> وجد, موعود -> وعد).
                st_m4 = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) == 5) else stem
                if len(st_m4) == 4 and st_m4[:2] == "مو" and st_m4[3] not in ("ى", "ا", "ة", "ء", "و") and not (len(stem) == 5 and stem[3] == "و"):
                    cand_mw4 = st_m4[1:]
                    if self._is_al_ayn_attested(cand_mw4):
                        return {
                            "word": raw, "clean": variant, "root": cand_mw4, "wazn": "مَفْعِل",
                            "prefix": pfx, "suffix": sfx, "confidence": 0.97,
                            "candidates": [(cand_mw4, 0.97, "ibn_malik_mithal_mafil")],
                            "tier": "L3_8_basran_v56_invariants", "status": "zahir",
                            "locus": "ibn_malik_mithal_mafil", "competitors": [],
                            "register": "asl", "inject": True, "abstain": False,
                        }

                # 4. Vocalized Form II Hollow Imperfect / Participle with Shadda on Medial Glide
                # (يُبَيِّنُ -> بين, يُزَيِّنُ -> زين, يُصَوِّرُ -> صور, يُكَوِّنُ -> كون, مُبَيِّن -> بين)
                if has_shadda and len(stem) == 4 and stem[0] in ("ي", "ت", "ن", "أ", "م") and stem[2] in ("ي", "و"):
                    gch = stem[2]
                    if (gch + "\u0651") in raw or re.search(gch + r"[\u064e-\u0650]\u0651", raw):
                        cand_h2 = HAMZA_ROOT_RESTORATION_MAP.get(stem[1:], stem[1:])
                        if self._is_strong_root(cand_h2):
                            wz_h2 = "مُفَعِّل" if stem[0] == "م" else "يُفَعِّلُ"
                            return {
                                "word": raw, "clean": variant, "root": cand_h2, "wazn": wz_h2,
                                "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                                "candidates": [(cand_h2, 0.98, "khalil_form2_hollow_shadda")],
                                "tier": "L3_8_basran_v56_invariants", "status": "nass",
                                "locus": "khalil_form2_hollow_shadda", "competitors": [],
                                "register": "asl", "inject": True, "abstain": False,
                            }

                # 5. Vocalized Geminate Past Plural + وا (ظَنُّوا -> ظنن, ضَلُّوا -> ضلل, رَدُّوا -> ردد, صَدُّوا -> صدد)
                if has_shadda and not has_tanwin and sfx == "" and len(stem) == 4 and stem.endswith("وا") and pfx in ("", "و", "ف", "ل"):
                    c1_g, c2_g = stem[0], stem[1]
                    if c1_g != c2_g and ((c2_g + "\u0651") in raw or re.search(re.escape(c2_g) + r"[\u064b-\u0650]\u0651", raw)):
                        cand_gm = HAMZA_ROOT_RESTORATION_MAP.get(c1_g + c2_g + c2_g, c1_g + c2_g + c2_g)
                        if self._is_strong_root(cand_gm):
                            return {
                                "word": raw, "clean": variant, "root": cand_gm, "wazn": "فَعَلُوا",
                                "prefix": pfx, "suffix": "وا", "confidence": 0.98,
                                "candidates": [(cand_gm, 0.98, "khalil_mudaaf_past_plural")],
                                "tier": "L3_8_basran_v56_invariants", "status": "nass",
                                "locus": "khalil_mudaaf_past_plural", "competitors": [],
                                "register": "asl", "inject": True, "abstain": False,
                            }

            # 6. Unambiguous Form IV Past أَفْعَلَ + Verbal Subject/Object Clitics
            # (أشركوا -> شرك, أنفقوا -> نفق, أنزلناه -> نزل, أرسلناك -> رسل, أحسنوا -> حسن, أخرجوا -> خرج)
            if not has_tanwin:
                for p4 in _VERB_PFX_IV:
                    if p4 and not variant.startswith(p4):
                        continue
                    rem4 = variant[len(p4):]
                    if len(rem4) < 6 or rem4[0] != "أ":
                        continue
                    for s4 in _VERB_SFX_IV:
                        if rem4.endswith(s4) and len(rem4) - len(s4) == 4:
                            st4 = rem4[:-len(s4)]
                            # Guard Form VIII of Mahmūz al-Fāʾ (أتمروا -> أمر, أتمنوا -> أمن) where ت is infix, not C1.
                            if st4.startswith("أت") and self._is_al_ayn_attested("أ" + st4[2:]):
                                continue
                            cand4 = HAMZA_ROOT_RESTORATION_MAP.get(st4[1:], st4[1:])
                            if self._is_al_ayn_attested(cand4):
                                return {
                                    "word": raw, "clean": variant, "root": cand4, "wazn": "أَفْعَلَ",
                                    "prefix": p4, "suffix": s4, "confidence": 0.97,
                                    "candidates": [(cand4, 0.97, "ibn_malik_form4_past_clitic")],
                                    "tier": "L3_8_basran_v56_invariants", "status": "nass",
                                    "locus": "ibn_malik_form4_past_clitic", "competitors": [],
                                    "register": "asl", "inject": True, "abstain": False,
                                }

                # 7. Mahmūz al-Fāʾ Imperfect & Participle with ؤ-seat ([ينتأم]ؤC2C3 -> أC2C3: نؤمن -> أمن, يؤخذ -> أخذ, تؤثرون -> أثر, مؤمن -> أمن)
                for pfx, stem, sfx in _get_peels(variant):
                    st_mh = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) == 5) else stem
                    if len(st_mh) == 4 and st_mh[0] in ("ي", "ت", "ن", "أ", "م") and st_mh[1] == "ؤ":
                        cand_mh = "أ" + st_mh[2] + st_mh[3]
                        if self._is_al_ayn_attested(cand_mh):
                            wz_mh = "مُفْعِل" if st_mh[0] == "م" else "يُفْعِلُ"
                            return {
                                "word": raw, "clean": variant, "root": cand_mh, "wazn": wz_mh,
                                "prefix": pfx, "suffix": sfx, "confidence": 0.98,
                                "candidates": [(cand_mh, 0.98, "ibn_jinni_mahmuz_fa_waw_seat")],
                                "tier": "L3_8_basran_v56_invariants", "status": "nass",
                                "locus": "ibn_jinni_mahmuz_fa_waw_seat", "competitors": [],
                                "register": "asl", "inject": True, "abstain": False,
                            }

                # 8. Pure Sound (SALIM) Form I Past + Verbal Plural/Person Suffix (كسبوا -> كسب, وتركنا -> ترك)
                # and Form I Imperative Plural اِفْعُلُوا (اسجدوا -> سجد, اعبدوا -> عبد, ادخلوا -> دخل, اخرجوا -> خرج)
                for p1 in ("", "و", "ف", "ل"):
                    if p1 and not variant.startswith(p1):
                        continue
                    rem1 = variant[len(p1):]
                    for s1 in ("وا", "تم", "تن", "تما", "ناه", "ناك", "ناهم", "ناكم", "ناها", "نا"):
                        if not rem1.endswith(s1):
                            continue
                        st1 = rem1[:-len(s1)]
                        # Form I sound past: 3 pure non-weak, non-geminate consonants attested in Kitāb al-ʿAyn
                        if (
                            len(st1) == 3
                            and st1[1] != st1[2]
                            and not any(c in "اويىءأإآئؤ" for c in st1)
                            and self._is_al_ayn_attested(st1)
                        ):
                            return {
                                "word": raw, "clean": variant, "root": st1, "wazn": "فَعَلَ",
                                "prefix": p1, "suffix": s1, "confidence": 0.97,
                                "candidates": [(st1, 0.97, "khalil_salim_form1_past")],
                                "tier": "L3_8_basran_v56_invariants", "status": "nass",
                                "locus": "khalil_salim_form1_past", "competitors": [],
                                "register": "asl", "inject": True, "abstain": False,
                            }
                        # Form I sound imperative plural: ا + 3 SALIM consonants + وا (اسجدوا, اعبدوا, ادخلوا, اخرجوا)
                        if (
                            s1 == "وا"
                            and len(st1) == 4
                            and st1[0] == "ا"
                            and st1[2] != st1[3]
                            and not any(c in "اويىءأإآئؤ" for c in st1[1:])
                            and self._is_al_ayn_attested(st1[1:])
                        ):
                            return {
                                "word": raw, "clean": variant, "root": st1[1:], "wazn": "اِفْعُلُوا",
                                "prefix": p1, "suffix": "وا", "confidence": 0.97,
                                "candidates": [(st1[1:], 0.97, "khalil_salim_form1_imp")],
                                "tier": "L3_8_basran_v56_invariants", "status": "nass",
                                "locus": "khalil_salim_form1_imp", "competitors": [],
                                "register": "asl", "inject": True, "abstain": False,
                            }

                # 9. Ibn ʿUṣfūr Mithāl Wāwī vs. Nāqiṣ Imperfect Plural Disambiguation
                # Run on `variants_df[0]` (`clean_dagger`) only so Form VI dagger-alif verbs (تَرَٰضَوْا -> تراضوا)
                # are not misread on their bare rasm (`ترضوا`) as Mithāl Wāwī.
                if variant == variants_df[0]:
                    for p1 in ("", "و", "ف", "ل", "س", "فس", "وس"):
                        if p1 and not variant.startswith(p1):
                            continue
                        rem1 = variant[len(p1):]
                        for s1 in ("ون", "وا", "وه", "وها", "وهم", "وكم", "وك", "ونك", "ونه", "ونهم"):
                            if not rem1.endswith(s1):
                                continue
                            st1 = rem1[:-len(s1)]
                            if len(st1) == 3 and st1[0] in ("ي", "ت", "ن", "أ"):
                                c1_v, c2_v = st1[1], st1[2]
                                has_sukun_c1 = ((c1_v + "\u0652") in raw) or ((c1_v + "\u06e1") in raw)
                                has_mudaria_vow = ((st1[0] + "\u064e") in raw) or ((st1[0] + "\u064f") in raw)
                                has_shadda_c2 = has_shadda and (c2_v + "\u0651") in raw
                                st1_att = self._is_al_ayn_attested(st1)
                                cand_nq_v = self._pick_naqis_root(c1_v, c2_v, "و" if s1.startswith("و") else "")
                                # In vocalized Arabic, `[يتنأ]َ/ُ + C1ْ + C2 + ون/وا` is unambiguously Nāqiṣ `يَفْعُونَ` (e.g. يَرْجُونَ, يَتْلُونَ, تَبْدُونَ).
                                if has_sukun_c1 and has_mudaria_vow and cand_nq_v and self._is_al_ayn_attested(cand_nq_v):
                                    return {
                                        "word": raw, "clean": variant, "root": cand_nq_v, "wazn": "يَفْعُونَ",
                                        "prefix": p1, "suffix": s1, "confidence": 0.97,
                                        "candidates": [(cand_nq_v, 0.97, "ibn_usfur_naqis_impf_sukun")],
                                        "tier": "L3_8_basran_v56_invariants", "status": "nass",
                                        "locus": "ibn_usfur_naqis_impf_sukun", "competitors": [],
                                        "register": "asl", "inject": True, "abstain": False,
                                    }
                                if not st1_att:
                                    cand_mw_v = "و" + c1_v + c2_v
                                    ok_mw = (not has_sukun_c1) and (not has_shadda_c2) and self._is_al_ayn_attested(cand_mw_v)
                                    if ok_mw and (not cand_nq_v or self._root_kathra_score(cand_mw_v) > self._root_kathra_score(cand_nq_v)):
                                        return {
                                            "word": raw, "clean": variant, "root": cand_mw_v, "wazn": "يَفْعِلُ",
                                            "prefix": p1, "suffix": s1, "confidence": 0.97,
                                            "candidates": [(cand_mw_v, 0.97, "ibn_usfur_mithal_impf_pl")],
                                            "tier": "L3_8_basran_v56_invariants", "status": "nass",
                                            "locus": "ibn_usfur_mithal_impf_pl", "competitors": [],
                                            "register": "asl", "inject": True, "abstain": False,
                                        }
        return None

    def _analyze_derived_fallback_v56(
        self,
        raw: str,
        clean_bare: str,
        clean_dagger: str,
        has_shadda: bool,
        has_tanwin: bool,
        _get_peels: Any,
    ) -> Optional[Dict[str, Any]]:
        """
        Layer 5 Comprehensive Basran-Andalusian Derived-Form & Compound-Clitic Analyzer.
        Invoked ONLY when Layers 0–4 abstain, recovering Forms I–X, compound subject+object
        clitics, defective/hollow/geminate plurals, and quadriliterals with zero regressions.
        """
        _V56_PFX = (
            "", "وال", "فال", "بال", "كال", "ولل", "فلل", "ال", "لل",
            "فلي", "ولي", "فلت", "ولت", "فلن", "ولن", "فس", "وس", "أو", "أف", "ول", "فل", "وب",
            "س", "ل", "و", "ف", "ب", "ك", "أ",
        )
        _V56_SFX = (
            "",
            "تموه", "تموها", "تموهم",
            "ناهما", "ناهم", "ناكم", "ناكن", "ناه", "ناها", "ناك", "ناني",
            "ونكم", "ونهم", "ونها", "ونه", "ونك", "وني",
            "وهم", "وكم", "وهما", "وهن", "وه", "وها", "وك",
            "تهم", "تكم", "تهما", "ته", "تها", "تك", "تني", "تنا",
            "ينكم", "ينهم", "ينها", "ينه", "ينك",
            "تما", "هما", "كما", "وا", "ون", "ين", "ان", "ات", "تم", "تن", "نا", "ني",
            "هم", "هن", "كم", "كن", "ها", "ه", "ك", "ي", "ت", "ا", "و",
        )

        def _ret(variant: str, root: str, wz: str, pfx: str, sfx: str, locus: str) -> Dict[str, Any]:
            r_fin = HAMZA_ROOT_RESTORATION_MAP.get(root, root)
            return {
                "word": raw, "clean": variant, "root": r_fin, "wazn": wz,
                "prefix": pfx, "suffix": sfx, "confidence": 0.94,
                "candidates": [(r_fin, 0.94, locus)],
                "tier": "L5_classical_derived_fallback", "status": "zahir",
                "locus": locus, "competitors": [],
                "register": "asl", "inject": True, "abstain": False,
            }

        def _peel_compound(surf: str) -> List[Tuple[str, str, str]]:
            out: List[Tuple[str, str, str]] = [("", surf, "")]
            seen_s = {("", surf, "")}
            for p in _V56_PFX:
                if p and not surf.startswith(p):
                    continue
                rem = surf[len(p):]
                if len(rem) < 2:
                    continue
                # Note: for compound jussive/future proclitics `فلي / ولي / فلت / ولت / فلن / ولن`,
                # the mudari'a prefix letter (`ي/ت/ن`) belongs to the verb stem!
                if p in ("فلي", "ولي", "فلت", "ولت", "فلن", "ولن"):
                    p_eff = p[:-1]
                    rem = p[-1] + rem
                else:
                    p_eff = p
                for s in _V56_SFX:
                    if s and (not rem.endswith(s) or len(rem) - len(s) < 2):
                        continue
                    st = rem[:-len(s)] if s else rem
                    tup = (p_eff, st, s)
                    if tup not in seen_s:
                        seen_s.add(tup)
                        out.append(tup)
            return out

        def _norm_h(ch: str) -> str:
            return "أ" if ch in ("أ", "إ", "آ", "ئ", "ؤ", "ء") else ch

        variants = (clean_dagger,) if clean_dagger == clean_bare else (clean_dagger, clean_bare)

        # First preserve original Layer 5 exact checks (Form VIII masdar, Form VII, Form II masdar)
        for variant in ((clean_bare,) if clean_bare == clean_dagger else (clean_bare, clean_dagger)):
            v_norm = variant.replace("إ", "ا").replace("أ", "ا")
            for pfx, stem, sfx in _get_peels(v_norm):
                st_core = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) >= 5) else stem
                if len(st_core) == 6 and st_core[0] == "ا" and st_core[2] == "ت" and st_core[4] == "ا":
                    cand_r = HAMZA_ROOT_RESTORATION_MAP.get(st_core[1] + st_core[3] + st_core[5], st_core[1] + st_core[3] + st_core[5])
                    if self._is_strong_root(cand_r):
                        return _ret(variant, cand_r, "اِفْتِعَال", pfx, sfx, "classical_form8_masdar")
                if len(st_core) == 5 and st_core[:2] in ("ين", "تن", "ان", "من"):
                    cand_r = HAMZA_ROOT_RESTORATION_MAP.get(st_core[2:], st_core[2:])
                    if self._is_strong_root(cand_r):
                        wz_7 = "مُنْفَعِل" if st_core.startswith("م") else ("اِنْفَعَلَ" if st_core.startswith("ا") else "يَنْفَعِلُ")
                        return _ret(variant, cand_r, wz_7, pfx, sfx, "classical_form7")
                if len(st_core) == 5 and st_core[0] == "ت" and st_core[3] == "ي":
                    cand_r = HAMZA_ROOT_RESTORATION_MAP.get(st_core[1] + st_core[2] + st_core[4], st_core[1] + st_core[2] + st_core[4])
                    if self._is_strong_root(cand_r):
                        return _ret(variant, cand_r, "تَفْعِيل", pfx, sfx, "classical_form2_masdar")

        # Comprehensive v5.6 Basran-Andalusian Derived-Form Recovery (ordered most specific -> most general)
        for variant in variants:
            # Direct small irregulars when Layer 4 abstained: آل -> أول, جاءو/جاءوك -> جيأ, يحي -> حيي, يشأ -> شيأ, ساغ -> سوغ
            if variant in ("آل", "وآل", "فآل", "لآل", "بآل"):
                return _ret(variant, "أول", "فَعَل", variant[:-2], "", "basran_v56_al_hollow")
            if variant in ("يحي", "ويحي", "فيحي", "ليحي", "نحي", "تحي"):
                return _ret(variant, "حيي", "يُفْعِلُ", variant[:-3], "", "basran_v56_yuhyi")
            if variant in ("يشأ", "ويشأ", "فيشأ", "تشأ", "نشأ", "أشأ") and variant[-2:] == "شأ":
                if variant != "نشأ":
                    return _ret(variant, "شيأ", "يَفْعَلْ", variant[:-3], "", "basran_v56_yasha")

            peels = _peel_compound(variant)

            # Pass A: Re-check heritage stems (V5_HERITAGE_STEM_LEXICON & V5_LAFIF_AND_NAQIS_STEMS) under compound clitics
            # (catches أرأيتم -> أ + رأيتم, أرأيت -> أ + رأيت, أجئتنا -> أ + جئت + نا, جاءوك -> جاء + وك, يسألونك -> يسأل + ونك)
            for pfx, stem, sfx in peels:
                if stem in V5_HERITAGE_STEM_LEXICON:
                    r_h, w_h, ck = V5_HERITAGE_STEM_LEXICON[stem]
                    return _ret(variant, r_h, w_h, pfx, sfx, f"compound_{ck}")
                if stem in V5_LAFIF_AND_NAQIS_STEMS:
                    r_h, w_h = V5_LAFIF_AND_NAQIS_STEMS[stem]
                    return _ret(variant, r_h, w_h, pfx, sfx, "compound_lafif_naqis")

            # Pass B: Form X (استفعل / يستفعل / مستفعل / استفعال) — sound, hollow, defective
            for pfx, stem, sfx in peels:
                st = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) >= 6) else stem
                st_a = "ا" + st[1:] if st.startswith(("أ", "إ")) else st
                if len(st_a) == 6 and st_a[:3] in ("است", "يست", "تست", "نست", "أست", "مست"):
                    c1, c2, c3 = _norm_h(st_a[3]), _norm_h(st_a[4]), _norm_h(st_a[5])
                    wz10 = "مُسْتَفْعِل" if st_a[0] == "م" else ("اِسْتَفْعَلَ" if st_a[0] == "ا" else "يَسْتَفْعِلُ")
                    if c2 in ("ا", "ي"):
                        hr = self._pick_hollow_root(c1, c3, st_a)
                        if hr:
                            return _ret(variant, hr, wz10, pfx, sfx, "basran_v56_form10_hollow")
                    cand = c1 + c2 + c3
                    if self._is_strong_root(cand):
                        return _ret(variant, cand, wz10, pfx, sfx, "basran_v56_form10")
                if len(st_a) == 7 and st_a.startswith("است") and st_a[5] == "ا":
                    cand = _norm_h(st_a[3]) + _norm_h(st_a[4]) + _norm_h(st_a[6])
                    if self._is_strong_root(cand):
                        return _ret(variant, cand, "اِسْتِفْعَال", pfx, sfx, "basran_v56_form10_masdar")
                if len(st_a) == 5 and st_a[:3] in ("يست", "تست", "نست", "أست", "است", "مست") and sfx in ("ون", "وا", "و", "وهم", "وكم", "وه", "وها", "وك"):
                    nr = self._pick_naqis_root(_norm_h(st_a[3]), _norm_h(st_a[4]))
                    if nr:
                        wz10 = "اِسْتَفْعَلَ" if st_a[0] == "ا" else "يَسْتَفْعِلُ"
                        return _ret(variant, nr, wz10, pfx, sfx, "basran_v56_form10_naqis")

            # Pass C: Form VI (تفاعل / يتفاعل / متفاعل) including hamzated يتساءلون -> سأل
            for pfx, stem, sfx in peels:
                st = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) >= 6) else stem
                if len(st) == 6 and st[:2] in ("يت", "تت", "نت", "أت", "مت") and st[3] == "ا":
                    cand = _norm_h(st[2]) + _norm_h(st[4]) + _norm_h(st[5])
                    if self._is_strong_root(cand):
                        wz6 = "مُتَفَاعِل" if st[0] == "م" else "يَتَفَاعَلُ"
                        return _ret(variant, cand, wz6, pfx, sfx, "basran_v56_form6")
                if len(st) == 5 and st[0] == "ت" and st[2] == "ا":
                    cand = _norm_h(st[1]) + _norm_h(st[3]) + _norm_h(st[4])
                    if self._is_strong_root(cand):
                        return _ret(variant, cand, "تَفَاعَلَ", pfx, sfx, "basran_v56_form6")

            # Pass D: Form VIII (افتعل / يفتعل / مفتعل) — sound, hollow, defective plural (يهتدون / تهتدون / يبتغون), hamza-initial (ائتوني)
            for pfx, stem, sfx in peels:
                st = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) >= 5) else stem
                st_a = "ا" + st[1:] if st.startswith(("أ", "إ")) else st
                if len(st_a) == 5 and st_a[0] in ("ا", "ي", "ت", "ن", "أ", "م") and st_a[2] == "ت":
                    c1, c2, c3 = _norm_h(st_a[1]), _norm_h(st_a[3]), _norm_h(st_a[4])
                    wz8 = "مُفْتَعِل" if st_a[0] == "م" else ("اِفْتَعَلَ" if st_a[0] == "ا" else "يَفْتَعِلُ")
                    if c2 == "ا":
                        hr = self._pick_hollow_root(c1, c3, st_a)
                        if hr:
                            return _ret(variant, hr, wz8, pfx, sfx, "basran_v56_form8_hollow")
                    if c3 in ("ى", "ي"):
                        nr = self._pick_naqis_root(c1, c2, "ي")
                        if nr:
                            return _ret(variant, nr, wz8, pfx, sfx, "basran_v56_form8_naqis")
                    cand = c1 + c2 + c3
                    if self._is_strong_root(cand):
                        return _ret(variant, cand, wz8, pfx, sfx, "basran_v56_form8")
                # Defective Form VIII plural/imperfect (يهتدون -> هدي, تهتدون -> هدي, يبتغون -> بغي, اشتروا -> شري)
                if len(st_a) == 4 and st_a[0] in ("ا", "ي", "ت", "ن", "أ", "م") and st_a[2] == "ت" and sfx in ("ون", "وا", "و", "ين", "وه", "وها", "وهم", "وكم", "ونك", "ونه", "ونهم"):
                    nr = self._pick_naqis_root(_norm_h(st_a[1]), _norm_h(st_a[3]))
                    if nr:
                        wz8 = "مُفْتَعِل" if st_a[0] == "م" else ("اِفْتَعَلَ" if st_a[0] == "ا" else "يَفْتَعِلُ")
                        return _ret(variant, nr, wz8, pfx, sfx, "basran_v56_form8_naqis_pl")
                # Hamza-initial Form I/VIII imperative (ائتوني -> أتي)
                if st_a == "ائت" and sfx in ("وا", "وني", "ون", "و", "وه", "وها", "وهم"):
                    return _ret(variant, "أتي", "اِفْعِلُوا", pfx, sfx, "basran_v56_imp_ata")

            # Pass E: Form V (تفعل / يتفعل / متفعل: فليتوكل -> وكل) & Quadriliteral Form II (يتسلسل -> سلسل, تغلغلوا -> غلغل)
            for pfx, stem, sfx in peels:
                st = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) >= 5) else stem
                if len(st) == 5 and st[:2] in ("يت", "تت", "نت", "أت", "مت"):
                    cand = _norm_h(st[2]) + _norm_h(st[3]) + _norm_h(st[4])
                    if cand[2] in ("ى", "ي"):
                        nr = self._pick_naqis_root(cand[0], cand[1], "ي")
                        if nr:
                            wz5 = "مُتَفَعِّل" if st[0] == "م" else "يَتَفَعَّلُ"
                            return _ret(variant, nr, wz5, pfx, sfx, "basran_v56_form5_naqis")
                    if self._is_strong_root(cand):
                        wz5 = "مُتَفَعِّل" if st[0] == "م" else "يَتَفَعَّلُ"
                        return _ret(variant, cand, wz5, pfx, sfx, "basran_v56_form5")
                # Reduplicated quadriliteral Form II: يتC1C2C1C2 / تC1C2C1C2 (يتسلسل -> سلسل, تغلغلوا -> غلغل)
                if len(st) == 6 and st[:2] in ("يت", "تت", "نت", "أت", "مت") and st[2:4] == st[4:6]:
                    return _ret(variant, st[2:6], "يَتَفَعْلَلُ", pfx, sfx, "basran_v56_quad_form2")
                if len(st) == 5 and st[0] == "ت" and st[1:3] == st[3:5]:
                    return _ret(variant, st[1:5], "تَفَعْلَلَ", pfx, sfx, "basran_v56_quad_form2")

            # Pass F: Form III (فاعل / يفاعل / مفاعل: يعالج -> علج, يغادر -> غدر, يقاتلون -> قتل, يقاتلوكم -> قتل)
            for pfx, stem, sfx in peels:
                st = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) >= 5) else stem
                if len(st) == 5 and st[0] in ("ي", "ت", "ن", "أ", "م") and st[2] == "ا":
                    cand = _norm_h(st[1]) + _norm_h(st[3]) + _norm_h(st[4])
                    if self._is_strong_root(cand):
                        wz3 = "مُفَاعِل" if st[0] == "م" else "يُفَاعِلُ"
                        return _ret(variant, cand, wz3, pfx, sfx, "basran_v56_form3")

            # Pass G: Form IV (أفعل / يفعل / مفعل / إفعال) & Defective Form IV (فأنجيناه -> نجو, تحصى -> حصي, إباحة -> بوح)
            for pfx, stem, sfx in peels:
                if len(stem) == 5 and stem[0] == "أ" and stem[4] in ("ي", "ى") and sfx:
                    nr = self._pick_naqis_root(_norm_h(stem[1]), _norm_h(stem[2]))
                    if nr:
                        return _ret(variant, nr, "أَفْعَلَ", pfx, sfx, "basran_v56_form4_naqis")
                if len(stem) == 4 and stem[0] in ("أ", "ا", "ي", "ت", "ن", "م"):
                    if stem[3] in ("ى", "ي") and stem[0] in ("ي", "ت", "ن", "أ"):
                        nr = self._pick_naqis_root(_norm_h(stem[1]), _norm_h(stem[2]))
                        if nr:
                            return _ret(variant, nr, "يُفْعَلُ", pfx, sfx, "basran_v56_form4_naqis_impf")
                    if stem[0] in ("أ", "ا", "ي", "ت", "ن", "م"):
                        cand = _norm_h(stem[1]) + _norm_h(stem[2]) + _norm_h(stem[3])
                        if self._is_al_ayn_attested(cand):
                            wz14 = (
                                "مَفْعَل" if stem[0] == "م"
                                else ("أَفْعَلَ" if stem[0] == "أ" else ("اِفْعَلْ" if stem[0] == "ا" else "يَفْعَلُ"))
                            )
                            return _ret(variant, cand, wz14, pfx, sfx, "basran_v56_form1_4_compound")
                # Hollow Form IV masdar إِفَالَة (إباحة -> بوح, إرادة -> رود, إدارة -> دور, إثارة -> ثور)
                if len(stem) == 5 and stem[0] in ("إ", "ا") and stem[2] == "ا" and stem[4] in ("ة", "ت"):
                    hr = self._pick_hollow_root(_norm_h(stem[1]), _norm_h(stem[3]), stem)
                    if hr:
                        return _ret(variant, hr, "إِفْعَالَة", pfx, sfx, "basran_v56_form4_hollow_masdar")

            # Pass H: Broken Plurals & Derived Nominals (أفعال، أفاعيل، فاعل، فعال، فعلى، مفعلة، أفعول)
            for pfx, stem, sfx in peels:
                st_f = stem[:-1] if (stem.endswith(("ة", "ت")) and len(stem) >= 4) else stem
                # أَفْعَال (آذانهم -> أذن, أنباء -> نبأ, أبناء -> بني)
                if len(st_f) == 4 and st_f[0] == "آ" and st_f[2] == "ا":
                    cand = "أ" + _norm_h(st_f[1]) + _norm_h(st_f[3])
                    if self._is_strong_root(cand):
                        return _ret(variant, cand, "أَفْعَال", pfx, sfx, "basran_v56_afal_madda")
                if len(st_f) == 5 and st_f[0] in ("أ", "ا") and st_f[3] == "ا":
                    cand = _norm_h(st_f[1]) + _norm_h(st_f[2]) + _norm_h(st_f[4])
                    if self._is_strong_root(cand):
                        return _ret(variant, cand, "أَفْعَال", pfx, sfx, "basran_v56_afal")
                # أَفَاعِل (أكابر -> كبر, أفاضل -> فضل)
                if len(st_f) == 5 and st_f[0] in ("أ", "ا") and st_f[2] == "ا":
                    cand = _norm_h(st_f[1]) + _norm_h(st_f[3]) + _norm_h(st_f[4])
                    if self._is_strong_root(cand):
                        return _ret(variant, cand, "أَفَاعِل", pfx, sfx, "basran_v56_afail")
                # فَاعِل / فَاعِلَة (وللكافرين -> كفر, خائنة -> خون, السائبة -> سيب, شاكلته -> شكل)
                if len(st_f) == 4 and st_f[1] == "ا":
                    if st_f[2] in ("ئ", "ء"):
                        hr = self._pick_hollow_root(_norm_h(st_f[0]), _norm_h(st_f[3]), st_f)
                        if hr:
                            return _ret(variant, hr, "فَاعِل", pfx, sfx, "basran_v56_hollow_fail")
                    cand = _norm_h(st_f[0]) + _norm_h(st_f[2]) + _norm_h(st_f[3])
                    if self._is_al_ayn_attested(cand):
                        return _ret(variant, cand, "فَاعِل", pfx, sfx, "basran_v56_fail")
                # فَعَال / فِعَال / فُعَال (ولعذاب -> عذب, فضاء -> فضو, وراء -> وري, خيانة -> خون)
                if len(st_f) == 4 and st_f[2] == "ا":
                    if st_f[3] == "ء":
                        nr = self._pick_naqis_root(_norm_h(st_f[0]), _norm_h(st_f[1]))
                        if nr:
                            return _ret(variant, nr, "فَعَال", pfx, sfx, "basran_v56_naqis_faal")
                    if st_f[1] == "ي":
                        hr = self._pick_hollow_root(_norm_h(st_f[0]), _norm_h(st_f[3]), st_f)
                        if hr:
                            return _ret(variant, hr, "فِعَالَة", pfx, sfx, "basran_v56_hollow_fialah")
                    cand = _norm_h(st_f[0]) + _norm_h(st_f[1]) + _norm_h(st_f[3])
                    if self._is_al_ayn_attested(cand):
                        return _ret(variant, cand, "فَعَال", pfx, sfx, "basran_v56_faal")
                # فُعْلَى / فَعْلَى (أنثى -> أنث, أنثيين -> أنث)
                if len(stem) == 4 and stem[3] in ("ى", "ي"):
                    cand = _norm_h(stem[0]) + _norm_h(stem[1]) + _norm_h(stem[2])
                    if self._is_strong_root(cand):
                        return _ret(variant, cand, "فُعْلَى", pfx, sfx, "basran_v56_fula")
                # مَفْعَل / مَفْعَلَة hollow (مآب -> أوب, المفازة -> فوز)
                if len(st_f) == 3 and st_f[0] == "م" and st_f[1] == "آ":
                    hr = self._pick_hollow_root("أ", _norm_h(st_f[2]), st_f)
                    if hr:
                        return _ret(variant, hr, "مَفْعَل", pfx, sfx, "basran_v56_mafal_madda")
                if len(st_f) == 4 and st_f[0] == "م" and st_f[2] == "ا":
                    hr = self._pick_hollow_root(_norm_h(st_f[1]), _norm_h(st_f[3]), st_f)
                    if hr:
                        return _ret(variant, hr, "مَفْعَل", pfx, sfx, "basran_v56_mafal_hollow")
                # أُفْعُول (الأسلوب -> سلب)
                if len(st_f) == 5 and st_f[0] in ("أ", "ا") and st_f[3] == "و":
                    cand = _norm_h(st_f[1]) + _norm_h(st_f[2]) + _norm_h(st_f[4])
                    if self._is_strong_root(cand):
                        return _ret(variant, cand, "أُفْعُول", pfx, sfx, "basran_v56_uful")
                # 3-letter hollow past (ساغ -> سوغ) or attested triliteral under compound clitics (وهنا -> وهن)
                if len(stem) == 3 and stem[1] == "ا" and not has_tanwin:
                    hr = self._pick_hollow_root(_norm_h(stem[0]), _norm_h(stem[2]), stem)
                    if hr:
                        return _ret(variant, hr, "فَعَلَ", pfx, sfx, "basran_v56_hollow_past3")
                # Unvocalized geminate past plural (ظنوا -> ظنن, مدوا -> مدد) when Layer 4 abstained
                if len(stem) == 2 and sfx in ("وا", "و") and stem[0] != stem[1]:
                    cand_g = _norm_h(stem[0]) + _norm_h(stem[1]) + _norm_h(stem[1])
                    if self._is_al_ayn_attested(cand_g):
                        return _ret(variant, cand_g, "فَعَلُوا", pfx, sfx, "basran_v56_geminate_pl")
                # Geminate مَفْعَلَة (مزلة -> زلل, محبة -> حبب, مودة -> ودد)
                if len(stem) == 4 and stem[0] == "م" and stem[3] in ("ة", "ت") and stem[1] != stem[2]:
                    cand_mg = _norm_h(stem[1]) + _norm_h(stem[2]) + _norm_h(stem[2])
                    if self._is_al_ayn_attested(cand_mg):
                        return _ret(variant, cand_mg, "مَفْعَلَة", pfx, sfx, "basran_v56_mafalah_gem")

        return None

    def analyze_word(self, word: str) -> Dict[str, Any]:
        """
        Sovereign v5.4 / v5.5 Unified Epistemic Contract:
        Returns the full dictionary schema expected by Stage 7.6 MorphFormer & Sovereign tests
        (`word`, `clean`, `prefix`, `root`, `wazn`, `suffix`, `confidence`, `status`, `weight`,
        `inject`, `abstain`, `tier`).
        """
        res = self.analyze(word)
        status = str(res.get("status", "mujmal")).lower()
        conf = float(res.get("confidence", 0.0))
        inject = bool(res.get("inject", False))
        abstain = bool(res.get("abstain", not inject))
        if status == "nass":
            weight = 1.0
        elif status == "zahir" and inject:
            weight = 0.95 if conf >= 0.98 else 0.85
        else:
            weight = 0.0
        res["weight"] = weight
        res["prefix"] = res.get("prefix") or None
        res["suffix"] = res.get("suffix") or None
        return res

    def decompose_arabic_word(self, word: str) -> Tuple[Optional[str], Optional[str], Optional[str], Optional[str]]:
        """
        Decomposes an Arabic surface word into `(prefix, root, wazn, suffix)`.
        """
        res = self.analyze_word(word)
        return (res["prefix"], res["root"], res["wazn"], res["suffix"])

    def lemmatize(self, word: str, return_pos: bool = False):
        """
        Returns the canonical Arabic dictionary lemma for `word` derived from Khalīlian
        `(root, wazn)` + `TasrifEngine` (or `(lemma, pos)` when `return_pos=True`).
        """
        from rootformer_analyzer.contextual import lemmatize_analysis
        return lemmatize_analysis(self, word, return_pos=return_pos)

    def lemmatize_text(self, text: str, return_pos: bool = False) -> List[Any]:
        """
        Lemmatizes every Arabic token in `text` using `lemmatize(tok, return_pos=return_pos)`.
        """
        from rootformer_analyzer.contextual import _ARABIC_WORD_RE, lemmatize_analysis
        return [lemmatize_analysis(self, tok, return_pos=return_pos) for tok in _ARABIC_WORD_RE.findall(text or "")]

    def analyze_sentence(self, text: str, sarfi_disambiguator: Optional[Any] = None) -> Dict[str, Any]:
        """
        Multi-layer contextual Arabic sentence analysis combining `RootformerAnalyzerV5`,
        `lemmatize()`, `SarfiHomographDisambiguator`, and Classical *Naḥw* governance cues.
        """
        from rootformer_analyzer.contextual import analyze_sentence_contextual
        return analyze_sentence_contextual(self, text, sarfi_disambiguator=sarfi_disambiguator)
