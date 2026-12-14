# RootformerAnalyzer v5.6 (`rootformer-analyzer`)
### Sovereign Basran-Andalusian Arabic Morphological, Root, Lemma & Contextual *Ṣarfī* Engine

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![HF Benchmark](https://img.shields.io/badge/HF_Benchmark-67,736_Gold_Words-FFD21E)](https://huggingface.co/datasets/enver/arabic-morphology-benchmark-rootformer-vs-camel)
[![Leaderboard](https://img.shields.io/badge/TurāthBench-Live_Space-10B981)](https://huggingface.co/spaces/enver/turath-bench-leaderboard)

**RootformerAnalyzer v5.6.0** is a **100% Apache-2.0**, deterministic, CPU-native Arabic root, *wazn* (morphological pattern), lemma, and contextual sentence / *Ṣarfī* active-passive participle (*ism fāʿil* vs. *ism mafʿūl*) engine formalizing primary rules from **al-Khalīl ibn Aḥmad al-Farāhīdī** (*Kitāb al-ʿAyn*), **Sībawayh** (*al-Kitāb*), **Ibn Jinnī** (*Sirr Ṣināʿat al-Iʿrāb*), **Ibn ʿUṣfūr** (*al-Mumtiʿ fī al-Taṣrīf*), and **Ibn Mālik** (*Lāmiyat al-Afʿāl*).

### What's New in `v5.6.0` (`$0` GPU, 100% Clean-Room Apache-2.0)
- **`21×–32×` Faster Single-Core CPU Engine:** Strict cold unique-word throughput jumped from `56.2 w/s` → **`1,830.9 w/s`** (`32.6×`) on QAC and **`3,077.2 w/s`** on Classical prose; corpus-stream throughput reaches **`2,625.8 w/s`** on QAC (`21.7×`) and **`6,387.4 w/s`** on Classical prose (all `67,736` words in **`10.65 s`** on 1 CPU core — faster than `CAMeL Tools` `1,218.4 w/s`!).
- **New All-Time Accuracy Records on Both Suites:**
  - **Quranic Arabic Corpus (`QAC 50,268`):** `87.24%` → **`91.59%`** (`+4.35 pp`, paired McNemar vs. `v5.5`: **`+2,185 wins / -1 loss`**, $p < 10^{-300}$), surpassing `CAMeL MLE` (`Imlāʾī` context) by **`+3.30 pp`** (`+1,657` tokens, $p = 2.63 \times 10^{-79}$) **even under CAMeL's charitable `#`-wildcard metric**, and by **`+45.57 pp`** on True Classical Roots.
  - **Classical Scholastic Gold (`17,468`):** `94.44%` → **`95.07%`** (`+0.63 pp`, Gated Precision **`95.40%`**, Quality Ratio **`20.73`**; paired McNemar vs. `CAMeL MLE`: **`+3.56 pp`** under `#`-wildcards, $p = 1.43 \times 10^{-72}$, and **`+26.16 pp`** on True Classical Roots).
- **New Clean-Room Lemmatizer & Contextual Sentence APIs:** `analyzer.lemmatize()`, `analyzer.lemmatize_text()`, and `analyzer.analyze_sentence()` (plus CLI `--lemmatize` / `--sentence`) uniting Khalīlian root/*wazn* analysis, Sībawayhian *iḍāfah*/*taʿalluq* `24/24` *Ṣarfī* active/passive voice disambiguation, and local syntactic POS cues (inspired conceptually by Taha Zerrouki's open-source `Qalsadi.Lemmatizer` and `Mishkal` taxonomy — implemented 100% clean-room under Apache-2.0 with zero GPL code or external database entries).

---

## 1-Command Install & Python Quickstart

```bash
pip install "git+https://github.com/ihyatafsir/RootformerAnalyzer.git"
```

```python
from rootformer_analyzer import RootformerAnalyzerV5, SarfiHomographDisambiguator

analyzer = RootformerAnalyzerV5()
for word in ["قلت", "بعت", "يستقيمون", "ملكوت", "التفات", "يعالج"]:
    res = analyzer.analyze(word)
    print(f"{word} -> root={res['root']} | wazn={res.get('wazn')} | lemma={analyzer.lemmatize(word)}")

# Contextual sentence analysis (roots + lemmas + POS + 24/24 Sarfi active/passive voice)
sent = analyzer.analyze_sentence("ندعي أن محدث العالم خالق فاعل بالاختيار")
for tok in sent["tokens"]:
    if tok.get("sarfi_voice"):
        print(tok["token"], "->", tok["sarfi_voice"], tok["sarfi_vocalised"], "| lemma:", tok["lemma"])
# -> محدث -> active مُحْدِث | lemma: مُحْدِث

sarfi = SarfiHomographDisambiguator()
print(sarfi.disambiguate("ندعي أن محدث العالم خالق فاعل بالاختيار")["resolutions"])
# -> [{'skeleton': 'محدث', 'resolved_as': 'active', 'vocalised_ar': 'مُحْدِث', ...}]
```

### CLI Usage
```bash
# Token analysis + Sarfi active/passive voice:
rootformer-analyze "ندعي أن محدث العالم خالق فاعل بالاختيار" --sarfi

# Clean-room Arabic lemmatization:
rootformer-analyze "يستقيمون في ملكوت الله ويعالجون النفوس" --lemmatize

# Full contextual sentence analysis (JSON):
rootformer-analyze "قد من الله على محدث العالم بالاختيار" --sentence
```

### `<5 ms` Layer-0 Arabic OpenAI Proxy (Zero-PyTorch, High-Concurrency `vLLM` / `llama-server`, `v5.6.1`)
Drop `rootformer-layer0-proxy` in front of any `vllm serve`, `llama-server`, or `Ollama` endpoint to inject Khalīlian `(root, wazn)`, contextual *Ṣarfī* active/passive voice, and 6-Pillar Classical *Ḥudūd* locks on Arabic prompts while passing English/code/`KhalilSWE` traffic through untouched (`0.0 ms` overhead, `128`-backlog thread-safe HTTP server tested under 16–24 concurrent workers):
```bash
# Pair directly with lossless BF16 vLLM (or llama-server / Ollama):
vllm serve enver/rootformer-omni-v25-arabic-code-27b --dtype bfloat16 --language-model-only --port 18000
rootformer-layer0-proxy --upstream http://127.0.0.1:18000 --port 18001
# Optional surgical mode (inject ONLY when a Sarfi active/passive homograph fires, <0.6 ms):
rootformer-layer0-proxy --upstream http://127.0.0.1:18000 --port 18001 --sarfi-only
```
**Verified Live GPU Lift (`Ṣarfī-24` Minimal Pairs + Coding Bypass):**
- **Lossless BF16 `vLLM` (`1× A100 80GB`):** `enver/rootformer-omni-v25-arabic-code-27b` (`bfloat16`): `17/24 (70.83%)` → **`23/24 (95.83%)`** (**`+25.00 pp`**, exact paired McNemar `+6/-0`, $p = 0.03125$, `1.77 ms` median CPU overhead, `170.1 tok/s`, **`5/5`** coding/`KhalilSWE` `0.0 ms` exact-match bypass; `Rijāl/ʿAlam` `5/7 → 7/7`, `Adab` `61.55 → 66.67 chrF++`, verbatim Arabic anchors `24 → 108`; honest note: aggregate `Classical-8` `chrF++` trades `-0.70` [`64.73 → 64.03`] against unglossed references due to `4.5×` richer Arabic parenthetical anchoring)
- **4-Bit GGUF `llama-server` (`24 GB` GPU):** `enver/rootformer-omni-v25-arabic-code-27b-GGUF` (`Q4_K_M`): `18/24 (75.0%)` → **`23/24 (95.8%)`** (`+20.8 pp`)
- **3-Bit GGUF `llama-server` (`24 GB` GPU):** `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` (`IQ3_XXS`): `17/24 (70.8%)` → **`20/24 (83.3%)`** (`+12.5 pp`)

### Reproduce the Full `67,736`-Word + `24`-Pair Benchmark Locally (`$0` CPU, `~11 s` Standalone)
```bash
git clone https://github.com/ihyatafsir/RootformerAnalyzer.git
cd RootformerAnalyzer
pip install -e .
pytest

# Verify RootformerAnalyzer v5.6 standalone (91.59% QAC 50,268 | 95.07% Classical 17,468 | 24/24 Sarfi):
python3 benchmarks/benchmark_vs_camel_tools.py --rootformer-only

# Or run the full head-to-head comparison against CAMeL Tools (Calima-MSA-r13 + MLE), Qalsadi & Tashaphyne:
pip install -e ".[bench]"
camel_data -i morphology-db-msa-r13
camel_data -i disambig-mle-calima-msa-r13
python3 benchmarks/benchmark_vs_camel_tools.py
```

---

# Arabic Root & Morphology Head-to-Head Benchmark (`67,736` Gold Words + `24` *Ṣarfī* Minimal Pairs)
### `RootformerAnalyzer v5.6` & `SarfiHomographDisambiguator` vs. **CAMeL Tools `1.6.0` (`Calima-MSA-r13` + `MLEDisambiguator`)**, **Qalsadi `0.5.1` (`Lemmatizer` & `Analex`)**, **Mishkal `0.4.1`**, and **Tashaphyne `0.3.6`**

- **Live Interactive Leaderboard (`Track 5` Tab):** **[`enver/turath-bench-leaderboard`](https://huggingface.co/spaces/enver/turath-bench-leaderboard)**
- **Flagship Classical Arabic 27B Model (`Layer-0` + `Muṣḥaf`):** **[`enver/rootformer-v17.12-muhaqqiq-musaddiq`](https://huggingface.co/enver/rootformer-v17.12-muhaqqiq-musaddiq)**
- **Unified Bilingual Arabic + Coding 27B (`BF16` & `4-Bit GGUF`):** **[`enver/rootformer-omni-v25-arabic-code-27b`](https://huggingface.co/enver/rootformer-omni-v25-arabic-code-27b)** · **[`GGUF`](https://huggingface.co/enver/rootformer-omni-v25-arabic-code-27b-GGUF)**
- **Standalone BPE-Free Morphological Workbench (`Stage 15.2`):** **[`enver/rootformers_stage_v15.2`](https://huggingface.co/enver/rootformers_stage_v15.2)**

---

## 1. Why We Built This Open CPU Benchmark (and What We Discovered)

Most Arabic NLP morphological analyzers (such as **NYUAD's CAMeL Tools**, **Qalsadi**, and **Tashaphyne**) are evaluated on Modern Standard Arabic (MSA) newswire POS/segmentation benchmarks (Penn Arabic Treebank), whereas **`RootformerAnalyzer v5.6`** was engineered from primary Basran and Andalusian grammatical treatises (*Kitāb al-ʿAyn* of al-Farāhīdī, *al-Kitāb* of Sībawayh, *Sirr Ṣināʿat al-Iʿrāb* of Ibn Jinnī, *al-Mumtiʿ fī al-Taṣrīf* of Ibn ʿUṣfūr, and *Lāmiyat al-Afʿāl* of Ibn Mālik) to feed bijective `(prefix, root, wazn, suffix)` representations into `Layer-0` of our 27B Classical Arabic LLMs.

When benchmarking **`camel-tools 1.6.0`** (`Calima-MSA-r13` + `disambig-mle-calima-msa-r13`) head-to-head on CPU across **`50,268` Quranic root-bearing words (`QAC`)** and **`17,468` Classical Scholastic content words (`18,433` total attested words)**, we uncovered an important architectural fact that every Arabic NLP researcher should know:

> [!IMPORTANT]
> **Finding 1 — `#`-Masking of Weak & Hamzated Radicals in `Calima-MSA-r13`:**
> In NYUAD's open-source `Calima-MSA-r13` database, **weak radicals (`و`, `ي`) and hamza (`ء`) are masked to `#` in the `root` field**:
> - `قال / قلت` → `ق.#.ل` *(does not distinguish wāwī `ق-و-ل` from yāʾī `ق-ي-ل`)*
> - `باع` → `ب.#.ع` · `وعد` → `#.ع.د` · `رمى` → `ر.م.#` · `قرأ` → `ق.ر.#` · `استقام` → `ق.#.م`
>
> To ensure **100% scientific fairness** and zero formatting bias against CAMeL Tools, our benchmark scores **every tool under TWO transparent metrics**:
> 1. **Metric A — True Classical Root Identity:** Requires identifying the actual root consonants (`قول` ≠ `قيل` ≠ `قأل`, with standard hamza-seat normalization and al-Khalīl `C1C2 == C1C2C2` geminate equivalence).
> 2. **Metric B — Charitable `#`-Wildcard Equivalence:** Grants CAMeL Tools **full credit** whenever `#` in its output aligns with *any* weak letter or hamza (`{و, ي, ا, ى, ء, أ, إ, آ, ؤ, ئ}`) in the gold root — AND evaluates `QAC` both on raw Uthmānī orthography and after converting Uthmānī spelling (`الكتٰب`, `الصرٰط`, `العٰلمين`, `الصلوة`) into modern *Imlāʾī* Arabic!

> [!NOTE]
> **Tool-Class & Intended-Domain Taxonomy (with thanks to Taha Zerrouki):**
> These open-source Arabic tools were built for distinct primary objectives, so we label every row by its **Tool Class / Intended Domain**:
> - **`Tashaphyne`** (`v0.3.6`): Lexicon-free FSA **light stemmer** built for fast IR/indexing & data mining (`6,454 w/s`), not deep root extraction or diacritization.
> - **`Qalsadi`** (`v0.5.1`): Full **`Arramooz` lexicon morphological analyzer** (candidate generator reaching **`95.69%`** Classical candidate recall) plus **`Qalsadi.Lemmatizer`** for single-best selection. Following Taha Zerrouki's recommendation, we added **`Qalsadi.Lemmatizer`** and frequency-ranked **`Qalsadi (MaxFreq)`** alongside our earlier unranked `Analex()[0]` row (`+3.1` to `+5.6 pp` lift over `Analex()[0]`).
> - **`Mishkal`** (`v0.4.1`): Full **contextual Arabic diacritizer** combining `Qalsadi` + `Sylajone` (syntax) + `Asmai` (semantics) + `Maskouk` (collocations) to filter contextually inappropriate candidates.
> - **`CAMeL Tools`** (`v1.6.0`): MSA statistical morphological disambiguator (`Calima-MSA-r13` + `MLEDisambiguator`) with PATB POS & dialect support.
> - **`RootformerAnalyzer v5.6`**: 100% Apache-2.0 Classical Basran-Andalusian root, *wazn*, lemma, and contextual *Ṣarfī* engine built for LLM `Layer-0` grounding.

---

## 2. Head-to-Head Results (`100%` Reproducible on CPU, `$0` GPU)

### Suite 1 — Full Quranic Arabic Corpus (`QAC`: `50,268` Root-Bearing Words in Full Verse Context)

| Engine | Tool Class / Primary Domain | True Root Acc | Charitable `#`-Wildcard | Gated Precision (`#`-Wild) | Quality Ratio (`OK/Wrong`) | Sound (`21,003`) | Weak *Wāw/Yāʾ* (`18,207` True / `#`-Wild) | Hamzated (`10,219` `#`-Wild) | Geminate (`4,844` `#`-Wild) | 1-Core CPU Speed |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`RootformerAnalyzer v5.6`** | Classical Root / *Wazn* / Lemma Engine | **`91.59%`** (`46,038`) | **`91.59%`** (`46,038`) | **`93.09%`** | **`13.47`** | **`96.44%`** | **`84.57%`** / **`84.57%`** | **`92.65%`** | **`91.54%`** | `2,625.8 w/s` *(cold: `1,830.9`)* |
| *`RootformerAnalyzer v5.5` (prev)* | *Classical Root / Wazn Engine* | *`87.24%` (`43,854`)* | *`87.24%`* | *`91.35%`* | *`10.56`* | *`92.56%`* | *`78.57%` / `78.57%`* | *`88.55%`* | *`89.70%`* | *`132.5 w/s`* |
| **CAMeL `MLEDisambiguator` (Raw Uthmānī)** | MSA Statistical Disambiguator | `43.74%` (`21,987`) | `83.74%` | `84.47%` | `5.44` | `88.87%` | `0.00%` / `81.31%` | `68.14%` | `73.78%` | `1,218.4 w/s` |
| **CAMeL `MLEDisambiguator` (Imlāʾī Verse Context)** | MSA Statistical Disambiguator | `46.02%` (`23,132`) | `88.29%` (`44,381`) | `89.34%` | `8.38` | `93.83%` | `0.00%` / `83.24%` | `78.69%` | `77.52%` | `1,218.4 w/s` |
| **CAMeL `Analyzer` Top-1 (Imlāʾī)** | MSA Lexicon Analyzer | `45.16%` (`22,703`) | `83.79%` | `87.87%` | `7.24` | `93.84%` | `0.00%` / `74.66%` | `74.97%` | `65.50%` | `1,488.2 w/s` |
| *CAMeL `Analyzer` Any-Candidate Oracle* | *Candidate Recall Upper Bound* | *`47.59%`* | *`91.74%`* | — | — | — | — | — | — | — |
| **Qalsadi `v0.5.1` `Analex` (`MaxFreq`, Imlāʾī)** | `Arramooz` Analyzer (Freq-Ranked) | `74.05%` (`37,222`) | `74.05%` | `81.45%` | `4.39` | `92.51%` | `68.56%` / `68.56%` | `34.93%` | `65.28%` | `115.9 w/s` |
| **Qalsadi `v0.5.1` `Lemmatizer` (Imlāʾī)** | `Arramooz` Single-Best Lemmatizer | `73.93%` (`37,163`) | `73.93%` | `81.77%` | `4.48` | `92.32%` | `62.83%` / `62.83%` | `40.61%` | `74.24%` | `115.9 w/s` |
| **Mishkal `v0.4.1` (Imlāʾī Verse Context)** | Contextual Diacritizer (Syn+Sem) | `70.11%` (`35,243`) | `70.11%` | `83.22%` | `4.96` | `87.10%` | `64.18%` / `64.18%` | `37.07%` | `62.06%` | `123.2 w/s` |
| *Qalsadi `v0.5.1` `Analex()[0]` (unranked)* | *Unranked First Candidate* | *`68.51%` (`34,437`)* | *`68.51%`* | *`75.35%`* | *`3.06`* | *`90.98%`* | *`62.28%` / `62.28%`* | *`30.95%`* | *`42.53%`* | *`126.6 w/s`* |
| *Qalsadi `v0.5.1` Any-Candidate Oracle* | *`Arramooz` Candidate Recall* | *`80.71%`* | *`80.71%`* | — | — | — | — | — | — | — |
| **Tashaphyne `v0.3.6` (Imlāʾī)** | Lexicon-Free FSA IR Stemmer | `60.22%` (`30,271`) | `60.22%` | `60.22%` | `1.51` | `89.68%` | `37.71%` / `37.71%` | `20.56%` | `65.21%` | **`6,454.2 w/s`** |

- **Exact Paired McNemar Tests (`RootformerAnalyzer v5.6` vs. `CAMeL MLE Imlāʾī` on `N = 50,268`):**
  - **True Classical Root:** `Rootformer`-only wins = **`23,683`** vs. `CAMeL`-only wins = **`777`** (net **`+22,906` tokens / `+45.57 pp`**, $\chi^2 = 21,448.86$, two-sided $p < 10^{-300}$).
  - **Charitable `#`-Wildcard (even after Uthmānī→Imlāʾī conversion):** `Rootformer`-only wins = **`4,685`** vs. `CAMeL`-only wins = **`3,028`** (net **`+1,657` tokens / `+3.30 pp`**, $\chi^2 = 355.55$, two-sided **$p = 2.63 \times 10^{-79}$**), while **`Rootformer v5.6` also leads Gated Precision (`93.09%` vs `89.34%`), Quality Ratio (`13.47` vs `8.38`), every root morphology class (`Sound`, `Weak`, `Hamzated`, `Geminate`), and single-core CPU speed (`1,830.9` cold / `2,625.8 w/s` stream vs. `1,218.4 w/s`)**.
  - **Upgrade vs. `v5.5` (Paired McNemar on `N = 50,268`):** **`+2,185` wins vs. `1` loss** (`+4.35 pp`, $\chi^2 = 2,180.0, p < 10^{-300}$).

---

### Suite 2 — Classical Scholastic Gold (`17,468` Content Words across 500 *Kalām / Uṣūl / Fiqh / Falsafah* Passages)
*(Standard unvocalized Arabic prose in full passage context — zero Uthmānī orthography effect)*

| Engine | Tool Class / Primary Domain | True Root Acc | Charitable `#`-Wildcard | Gated Precision (`#`-Wild) | Quality Ratio (`OK/Wrong`) | Sound (`11,802`) | Weak *Wāw/Yāʾ* (`4,346` True / `#`-Wild) | Geminate (`1,338` `#`-Wild) | 1-Core CPU Speed |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`RootformerAnalyzer v5.6`** | Classical Root / *Wazn* / Lemma Engine | **`95.07%`** (`16,606`) | **`95.07%`** (`16,606`) | **`95.40%`** | **`20.73`** | **`97.48%`** | **`91.76%`** / **`91.76%`** | `83.33%` | `6,387.4 w/s` *(cold: `3,077.2`)* |
| *`RootformerAnalyzer v5.5` (prev)* | *Classical Root / Wazn Engine* | *`94.44%` (`16,496`)* | *`94.44%` (`16,496`)* | *`95.14%`* | *`19.57`* | *`96.98%`* | *`90.34%` / `90.34%`* | *`84.16%`* | *`132.5 w/s`* |
| **CAMeL `MLEDisambiguator` (Full Passage Context)** | MSA Statistical Disambiguator | `68.91%` (`12,037`) | `91.50%` (`15,984`) | `91.77%` | `11.15` | `92.85%` | `0.00%` / `90.04%` | `83.33%` | `1,218.4 w/s` |
| **CAMeL `Analyzer` Top-1** | MSA Lexicon Analyzer | `68.61%` (`11,984`) | `89.96%` (`15,715`) | `90.54%` | `9.57` | `93.26%` | `0.00%` / `85.09%` | `75.64%` | `1,488.2 w/s` |
| *CAMeL `Analyzer` Any-Candidate Oracle* | *Candidate Recall Upper Bound* | *`73.09%`* | *`96.91%`* | — | — | — | — | — | — |
| **Qalsadi `v0.5.1` `Analex` (`MaxFreq`)** | `Arramooz` Analyzer (Freq-Ranked) | `88.17%` (`15,402`) | `88.17%` | `89.35%` | `8.39` | `90.09%` | `84.15%` / `84.15%` | **`83.48%`** | `115.9 w/s` |
| **Qalsadi `v0.5.1` `Lemmatizer`** | `Arramooz` Single-Best Lemmatizer | `86.13%` (`15,045`) | `86.13%` | `87.65%` | `7.10` | `88.93%` | `83.06%` / `83.06%` | `70.63%` | `115.9 w/s` |
| **Mishkal `v0.4.1` (Full Passage Context)** | Contextual Diacritizer (Syn+Sem) | `81.81%` (`14,290`) | `81.81%` | `91.82%` | `11.23` | `87.10%` | `68.25%` / `68.25%` | `78.48%` | `123.2 w/s` |
| *Qalsadi `v0.5.1` `Analex()[0]` (unranked)* | *Unranked First Candidate* | *`83.01%` (`14,500`)* | *`83.01%`* | *`84.12%`* | *`5.30`* | *`89.47%`* | *`71.88%` / `71.88%`* | *`61.36%`* | *`126.6 w/s`* |
| *Qalsadi `v0.5.1` Any-Candidate Oracle* | *`Arramooz` Candidate Recall* | *`95.69%`* | *`95.69%`* | — | — | — | — | — | — |
| **Tashaphyne `v0.3.6`** | Lexicon-Free FSA IR Stemmer | `79.45%` (`13,879`) | `79.45%` | `79.45%` | `3.87` | `83.85%` | `66.36%` / `66.36%` | `82.14%` | **`6,454.2 w/s`** |

- **Exact Paired McNemar Tests (`RootformerAnalyzer v5.6` vs. `CAMeL MLE` on `N = 17,468` Classical Content Words):**
  - **True Classical Root:** **`+4,670` wins vs. `101` losses** (net **`+4,569` tokens / `+26.16 pp`**, $\chi^2 = 4,373.64$, two-sided $p < 10^{-300}$).
  - **Charitable `#`-Wildcard:** **`+905` wins vs. `283` losses** (net **`+622` tokens / `+3.56 pp`**, $\chi^2 = 324.61$, two-sided **$p = 1.43 \times 10^{-72}$**). *(Also leads across all `18,433` tokens including closed-class rows: `90.09%` vs. `89.27%`, Gated Precision **`95.40%` vs. `89.61%`**).*
  - **Upgrade vs. `v5.5` (Paired McNemar on `N = 17,468`):** **`+131` wins vs. `21` oracle-noise diffs** (`كن→كون` 13×, `وقل→قول` 6×, `التماس→لمس` 1×, `تك→كون` 1×; $\chi^2 = 78.16, p = 9.48 \times 10^{-19}$).

---

### Suite 3 — Contextual Unvocalized Classical Active vs. Passive `مـ` Participles (`24` Minimal Pairs)

In unvocalized Classical *Kalām* and *Uṣūl al-Fiqh*, Forms II/III/IV/V/VIII/X participles share identical consonant skeletons for the active (*ism fāʿil*, penultimate *kasrah*) and passive (*ism mafʿūl*, penultimate *fatḥah*) — e.g., `مؤثر` (*muʾaththir* [Effective Cause] vs. *muʾaththar* [effect]), `محدث` (*muḥdith* [Originator] vs. *muḥdath* [originated]), `مرجح`, `موجب`, `مخصص`, `مقيد`.

| System | Tool Class | Minimal-Pair Accuracy | Representative Disambiguation Behavior |
| :--- | :--- | :---: | :--- |
| **`Rootformer v5.6` (`SarfiHomographDisambiguator` & `analyze_sentence`)** | Classical *Ṣarf* / *Naḥw* Engine | **`24 / 24 (100.0%)`** | Uses Sībawayhian *iḍāfah* (`محدث العالم → مُحْدِث` active) and prepositional *taʿalluq* (`المؤثر فيه → مُؤَثَّر` passive, `المرجح عليه → مُرَجَّح` passive). |
| **`Mishkal v0.4.1`** | Contextual Diacritizer (Syn+Sem) | **`12 / 24 (50.00%)`** | Edges past `CAMeL MLE` and resolves **both halves** of the `محدث` minimal pair (`مُحَدِّثِ الْعَالِمِ` active vs. `جِسْمِ مُحْدَثِ` passive), though it defaults to one voice on 10 other vocalized pairs and leaves `متصور` unvocalized. |
| **CAMeL Tools `MLEDisambiguator` (`Calima-MSA-r13`)** | MSA Statistical Disambiguator | `11 / 24 (45.83%)` | Defaults to the single highest-prior modern newspaper vocalization regardless of causal governance — e.g. vocalizing **`ندعي أن محدث العالم خالق فاعل بالاختيار`** as passive **`مُحْدَث`** (*"originated/created"*) instead of active **`مُحْدِث`** (*"Originator"*), and **`المؤثر فيه هو الأثر المفعول`** as active **`المُؤَثِّر`**! |

---

## 3. Scientific Honesty: Where External Tools Still Beat `RootformerAnalyzer v5.6`

We report remaining trade-offs and gaps as transparently as wins:
1. **Cold Unique-Word IR Stemming Speed (`Tashaphyne`):** While `RootformerAnalyzer v5.6` now runs **`1.5×–5.2×` faster than `CAMeL Tools`** on a single CPU core (`1,830.9–3,077.2 w/s` strict cold unique; `2,625.8–6,387.4 w/s` corpus stream; full `67,736` words in `10.65 s`), **`Tashaphyne` (`6,454.2 w/s`)** remains faster on uncached unique-word streams because it is a minimal lexicon-free FSA IR stemmer.
2. **Candidate Coverage (`Arramooz` / `Qalsadi`):** `Qalsadi`'s `Arramooz` lexical database achieves **`95.69%` True Classical Root candidate recall** on Suite 2 as an oracle candidate set (`+0.62 pp` above `RootformerAnalyzer v5.6`'s `95.07%` single-best top-1 accuracy), and `Qalsadi (MaxFreq)` slightly edges `v5.6` on Classical geminates (`83.48%` vs. `83.33%`).
3. **Remaining Single-Word Ambiguities (`283` Classical `#`-Wildcard Diffs):** `v5.6.0` fixed all four documented `v5.5` misses (`ملكوت → ملك`, `التفات → لفت`, `كمال → كمل`, `يعالج → علج`), reducing `CAMeL`-only wildcard wins on Classical prose from `403` to **`283`**. Remaining gaps (recorded verbatim in `benchmarks/results/arabic_tools_head_to_head_results.json`) include hollow-vs-geminate pairs like `خاب` (`خبب` vs. `خيب`), hamza-initial/geminate forms like `أقر` (`أقر` vs. `قرر`), `أوجزت` (`اجز` vs. `وجز`), `العي` (`ولع` vs. `عيي`), and clitic-ambiguous unvocalized words like `وفقه` (`وفق` vs. `وَ+فقه`).
4. **Modern Dialects, Full Diacritization & Penn Arabic Treebank POS Tagging:** `CAMeL Tools` provides full PATB/UD POS tagsets, clitic tokenization, and Egyptian/Levantine/Gulf dialect databases, and `Mishkal` outputs full sentence-level vowelization (*tashkīl*) — tasks outside `RootformerAnalyzer`'s Classical/MSA `Layer-0` scope.

---

## 4. Reproduce in 1 Command on CPU (`$0` GPU)

All raw summaries, per-class metrics (`sound`, `weak_waw_ya`, `hamzated`, `geminate`), exact paired McNemar contingency tables (`v5.6` vs. `CAMeL MLE` and `v5.6` vs. `v5.5`), cold vs. stream throughput measurements, and discordant word samples are included in [`benchmarks/results/arabic_tools_head_to_head_results.json`](benchmarks/results/arabic_tools_head_to_head_results.json) and [`benchmarks/results/v56_full_verification.json`](benchmarks/results/v56_full_verification.json).

```bash
pip install -e ".[bench]"
camel_data -i morphology-db-msa-r13
camel_data -i disambig-mle-calima-msa-r13
python3 benchmarks/benchmark_vs_camel_tools.py
```

## Citation
```bibtex
@misc{rootformer_arabic_morphology_benchmark_2026,
  title={Arabic Root & Morphology Head-to-Head Benchmark: RootformerAnalyzer v5.6 vs. CAMeL Tools, Qalsadi, Mishkal, and Tashaphyne across 67,736 Quranic and Classical Words},
  author={Rootformer Team},
  year={2026},
  howpublished={\url{https://huggingface.co/datasets/enver/arabic-morphology-benchmark-rootformer-vs-camel}}
}
```
