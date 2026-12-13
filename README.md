# RootformerAnalyzer v5.5 (`rootformer-analyzer`)
### Sovereign Basran-Andalusian Arabic Morphological, Root & Contextual *Ṣarfī* Homograph Engine

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![HF Benchmark](https://img.shields.io/badge/HF_Benchmark-67,736_Gold_Words-FFD21E)](https://huggingface.co/datasets/enver/arabic-morphology-benchmark-rootformer-vs-camel)
[![Leaderboard](https://img.shields.io/badge/TurāthBench-Live_Space-10B981)](https://huggingface.co/spaces/enver/turath-bench-leaderboard)

**RootformerAnalyzer v5.5** is a deterministic, CPU-native Arabic root, *wazn* (morphological pattern), and contextual active/passive participle (*ism fāʿil* vs. *ism mafʿūl*) disambiguation engine formalizing primary rules from **al-Khalīl ibn Aḥmad al-Farāhīdī** (*Kitāb al-ʿAyn*), **Sībawayh** (*al-Kitāb*), **Ibn Jinnī** (*Sirr Ṣināʿat al-Iʿrāb*), **Ibn ʿUṣfūr** (*al-Mumtiʿ fī al-Taṣrīf*), and **Ibn Mālik** (*Lāmiyat al-Afʿāl*).

## 1-Command Install & Python Quickstart

```bash
pip install "git+https://github.com/ihyatafsir/RootformerAnalyzer.git"
```

```python
from rootformer_analyzer import RootformerAnalyzerV5, SarfiHomographDisambiguator

analyzer = RootformerAnalyzerV5()
for word in ["قلت", "بعت", "يستقيمون", "الشيطان", "الحيوة", "أجزائه"]:
    res = analyzer.analyze(word)
    print(f"{word} -> root={res['root']} | wazn={res.get('wazn')} | tier={res.get('tier')}")

sarfi = SarfiHomographDisambiguator()
print(sarfi.disambiguate("ندعي أن محدث العالم خالق فاعل بالاختيار")["resolutions"])
# -> [{'skeleton': 'محدث', 'resolved_as': 'active', 'vocalised_ar': 'مُحْدِث', ...}]
```

### CLI Usage
```bash
rootformer-analyze "ندعي أن محدث العالم خالق فاعل بالاختيار" --sarfi
```

### `<5 ms` Layer-0 Arabic OpenAI Proxy (`v5.5.1`, Zero-PyTorch)
Drop `rootformer-layer0-proxy` in front of any `llama-server`, `vLLM`, or `Ollama` endpoint to inject Khalīlian `(root, wazn)`, contextual *Ṣarfī* active/passive voice, and 6-Pillar Classical *Ḥudūd* locks on Arabic prompts while passing English/code/`KhalilSWE` traffic through untouched (`0.0 ms` overhead):
```bash
rootformer-layer0-proxy --upstream http://127.0.0.1:8000 --port 8001
```
**Verified `24 GB` GPU `llama-server` Lift (`Ṣarfī-24` Minimal Pairs):**
- `enver/rootformer-omni-v25-arabic-code-27b-GGUF` (`Q4_K_M`): `18/24 (75.0%)` → **`23/24 (95.8%)`** (`+20.8 pp`)
- `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` (`IQ3_XXS`): `17/24 (70.8%)` → **`20/24 (83.3%)`** (`+12.5 pp`)

### Reproduce the Full `67,736`-Word + `24`-Pair Benchmark Locally (`$0` CPU)
```bash
git clone https://github.com/ihyatafsir/RootformerAnalyzer.git
cd RootformerAnalyzer
pip install -e .
pytest

# Verify RootformerAnalyzer v5.5 standalone (87.24% QAC 50,268 | 94.44% Classical 17,468 | 24/24 Sarfi):
python3 benchmarks/benchmark_vs_camel_tools.py --rootformer-only

# Or run the full head-to-head comparison against CAMeL Tools (Calima-MSA-r13 + MLE), Qalsadi & Tashaphyne:
pip install -e ".[bench]"
camel_data -i morphology-db-msa-r13
camel_data -i disambig-mle-calima-msa-r13
python3 benchmarks/benchmark_vs_camel_tools.py
```

---

# Arabic Root & Morphology Head-to-Head Benchmark (`67,736` Gold Words + `24` *Ṣarfī* Minimal Pairs)
### `RootformerAnalyzer v5.5` & `SarfiHomographDisambiguator` vs. **CAMeL Tools `1.6.0` (`Calima-MSA-r13` + `MLEDisambiguator`)**, **Qalsadi `0.5.1` (`Lemmatizer` & `Analex`)**, **Mishkal `0.4.1`**, and **Tashaphyne `0.3.6`**

- **Live Interactive Leaderboard (`Track 5` Tab):** **[`enver/turath-bench-leaderboard`](https://huggingface.co/spaces/enver/turath-bench-leaderboard)**
- **Flagship Classical Arabic 27B Model (`Layer-0` + `Muṣḥaf`):** **[`enver/rootformer-v17.12-muhaqqiq-musaddiq`](https://huggingface.co/enver/rootformer-v17.12-muhaqqiq-musaddiq)**
- **Unified Bilingual Arabic + Coding 27B (`BF16` & `4-Bit GGUF`):** **[`enver/rootformer-omni-v25-arabic-code-27b`](https://huggingface.co/enver/rootformer-omni-v25-arabic-code-27b)** · **[`GGUF`](https://huggingface.co/enver/rootformer-omni-v25-arabic-code-27b-GGUF)**
- **Standalone BPE-Free Morphological Workbench (`Stage 15.2`):** **[`enver/rootformers_stage_v15.2`](https://huggingface.co/enver/rootformers_stage_v15.2)**

---

## 1. Why We Built This Open CPU Benchmark (and What We Discovered)

Most Arabic NLP morphological analyzers (such as **NYUAD's CAMeL Tools**, **Qalsadi**, and **Tashaphyne**) are evaluated on Modern Standard Arabic (MSA) newswire POS/segmentation benchmarks (Penn Arabic Treebank), whereas **`RootformerAnalyzer v5.5`** was engineered from primary Basran and Andalusian grammatical treatises (*Kitāb al-ʿAyn* of al-Farāhīdī, *al-Kitāb* of Sībawayh, *Sirr Ṣināʿat al-Iʿrāb* of Ibn Jinnī, *al-Mumtiʿ fī al-Taṣrīf* of Ibn ʿUṣfūr, and *Lāmiyat al-Afʿāl* of Ibn Mālik) to feed bijective `(prefix, root, wazn, suffix)` representations into `Layer-0` of our 27B Classical Arabic LLMs.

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
> - **`RootformerAnalyzer v5.5`**: Classical Basran-Andalusian root, *wazn*, and contextual *Ṣarfī* engine built for LLM `Layer-0` grounding.

---

## 2. Head-to-Head Results (`100%` Reproducible on CPU, `$0` GPU)

### Suite 1 — Full Quranic Arabic Corpus (`QAC`: `50,268` Root-Bearing Words in Full Verse Context)

| Engine | Tool Class / Primary Domain | True Root Acc | Charitable `#`-Wildcard | Gated Precision (`#`-Wild) | Quality Ratio (`OK/Wrong`) | Sound (`21,003`) | Weak *Wāw/Yāʾ* (`18,207` True / `#`-Wild) | Hamzated (`10,219` `#`-Wild) | Geminate (`4,844` `#`-Wild) | 1-Core CPU Speed |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`RootformerAnalyzer v5.5`** | Classical Root / *Wazn* Engine | **`87.24%`** (`43,854`) | `87.24%` | **`91.35%`** | **`10.56`** | `92.56%` | **`78.57%`** / `78.57%` | **`88.55%`** | **`89.70%`** | `132.5 w/s` |
| **CAMeL `MLEDisambiguator` (Raw Uthmānī)** | MSA Statistical Disambiguator | `43.74%` (`21,987`) | `83.74%` | `84.47%` | `5.44` | `88.87%` | `0.00%` / `81.31%` | `68.14%` | `73.78%` | `1,218.4 w/s` |
| **CAMeL `MLEDisambiguator` (Imlāʾī Verse Context)** | MSA Statistical Disambiguator | `46.02%` (`23,132`) | **`88.29%`** (`44,381`) | `89.34%` | `8.38` | **`93.83%`** | `0.00%` / **`83.24%`** | `78.69%` | `77.52%` | `1,218.4 w/s` |
| **CAMeL `Analyzer` Top-1 (Imlāʾī)** | MSA Lexicon Analyzer | `45.16%` (`22,703`) | `83.79%` | `87.87%` | `7.24` | **`93.84%`** | `0.00%` / `74.66%` | `74.97%` | `65.50%` | `1,488.2 w/s` |
| *CAMeL `Analyzer` Any-Candidate Oracle* | *Candidate Recall Upper Bound* | *`47.59%`* | *`91.74%`* | — | — | — | — | — | — | — |
| **Qalsadi `v0.5.1` `Analex` (`MaxFreq`, Imlāʾī)** | `Arramooz` Analyzer (Freq-Ranked) | `74.05%` (`37,222`) | `74.05%` | `81.45%` | `4.39` | `92.51%` | `68.56%` / `68.56%` | `34.93%` | `65.28%` | `115.9 w/s` |
| **Qalsadi `v0.5.1` `Lemmatizer` (Imlāʾī)** | `Arramooz` Single-Best Lemmatizer | `73.93%` (`37,163`) | `73.93%` | `81.77%` | `4.48` | `92.32%` | `62.83%` / `62.83%` | `40.61%` | `74.24%` | `115.9 w/s` |
| **Mishkal `v0.4.1` (Imlāʾī Verse Context)** | Contextual Diacritizer (Syn+Sem) | `70.11%` (`35,243`) | `70.11%` | `83.22%` | `4.96` | `87.10%` | `64.18%` / `64.18%` | `37.07%` | `62.06%` | `123.2 w/s` |
| *Qalsadi `v0.5.1` `Analex()[0]` (unranked)* | *Unranked First Candidate* | *`68.51%` (`34,437`)* | *`68.51%`* | *`75.35%`* | *`3.06`* | *`90.98%`* | *`62.28%` / `62.28%`* | *`30.95%`* | *`42.53%`* | *`126.6 w/s`* |
| *Qalsadi `v0.5.1` Any-Candidate Oracle* | *`Arramooz` Candidate Recall* | *`80.71%`* | *`80.71%`* | — | — | — | — | — | — | — |
| **Tashaphyne `v0.3.6` (Imlāʾī)** | Lexicon-Free FSA IR Stemmer | `60.22%` (`30,271`) | `60.22%` | `60.22%` | `1.51` | `89.68%` | `37.71%` / `37.71%` | `20.56%` | `65.21%` | **`6,454.2 w/s`** |

- **Exact Paired McNemar Tests (`RootformerAnalyzer v5.5` vs. `CAMeL MLE Imlāʾī` on `N = 50,268`):**
  - **True Classical Root:** `Rootformer`-only wins = **`22,279`** vs. `CAMeL`-only wins = **`1,557`** (net **`+20,722` tokens**, two-sided $p < 10^{-300}$).
  - **Charitable `#`-Wildcard (after Uthmānī→Imlāʾī conversion):** `Rootformer`-only wins = `4,323` vs. `CAMeL`-only wins = `4,850` (net `-527` tokens, `+1.05 pp` recall to CAMeL, $p = 3.97 \times 10^{-8}$), while **`Rootformer` retains higher Gated Precision (`91.35%` vs `89.34%`), higher Quality Ratio (`10.56` vs `8.38`), and `+3.50 pp` higher recall on native Uthmānī text (`87.24%` vs `83.74%`)**.

---

### Suite 2 — Classical Scholastic Gold (`17,468` Content Words across 500 *Kalām / Uṣūl / Fiqh / Falsafah* Passages)
*(Standard unvocalized Arabic prose in full passage context — zero Uthmānī orthography effect)*

| Engine | Tool Class / Primary Domain | True Root Acc | Charitable `#`-Wildcard | Gated Precision (`#`-Wild) | Quality Ratio (`OK/Wrong`) | Sound (`11,802`) | Weak *Wāw/Yāʾ* (`4,346` True / `#`-Wild) | Geminate (`1,338` `#`-Wild) | 1-Core CPU Speed |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`RootformerAnalyzer v5.5`** | Classical Root / *Wazn* Engine | **`94.44%`** (`16,496`) | **`94.44%`** (`16,496`) | **`95.14%`** | **`19.57`** | **`96.98%`** | **`90.34%`** / **`90.34%`** | **`84.16%`** | `132.5 w/s` |
| **CAMeL `MLEDisambiguator` (Full Passage Context)** | MSA Statistical Disambiguator | `68.91%` (`12,037`) | `91.50%` (`15,984`) | `91.77%` | `11.15` | `92.85%` | `0.00%` / `90.04%` | `83.33%` | `1,218.4 w/s` |
| **CAMeL `Analyzer` Top-1** | MSA Lexicon Analyzer | `68.61%` (`11,984`) | `89.96%` (`15,715`) | `90.54%` | `9.57` | `93.26%` | `0.00%` / `85.09%` | `75.64%` | `1,488.2 w/s` |
| *CAMeL `Analyzer` Any-Candidate Oracle* | *Candidate Recall Upper Bound* | *`73.09%`* | *`96.91%`* | — | — | — | — | — | — |
| **Qalsadi `v0.5.1` `Analex` (`MaxFreq`)** | `Arramooz` Analyzer (Freq-Ranked) | `88.17%` (`15,402`) | `88.17%` | `89.35%` | `8.39` | `90.09%` | `84.15%` / `84.15%` | `83.48%` | `115.9 w/s` |
| **Qalsadi `v0.5.1` `Lemmatizer`** | `Arramooz` Single-Best Lemmatizer | `86.13%` (`15,045`) | `86.13%` | `87.65%` | `7.10` | `88.93%` | `83.06%` / `83.06%` | `70.63%` | `115.9 w/s` |
| **Mishkal `v0.4.1` (Full Passage Context)** | Contextual Diacritizer (Syn+Sem) | `81.81%` (`14,290`) | `81.81%` | **`91.82%`** | **`11.23`** | `87.10%` | `68.25%` / `68.25%` | `78.48%` | `123.2 w/s` |
| *Qalsadi `v0.5.1` `Analex()[0]` (unranked)* | *Unranked First Candidate* | *`83.01%` (`14,500`)* | *`83.01%`* | *`84.12%`* | *`5.30`* | *`89.47%`* | *`71.88%` / `71.88%`* | *`61.36%`* | *`126.6 w/s`* |
| *Qalsadi `v0.5.1` Any-Candidate Oracle* | *`Arramooz` Candidate Recall* | *`95.69%`* | *`95.69%`* | — | — | — | — | — | — |
| **Tashaphyne `v0.3.6`** | Lexicon-Free FSA IR Stemmer | `79.45%` (`13,879`) | `79.45%` | `79.45%` | `3.87` | `83.85%` | `66.36%` / `66.36%` | `82.14%` | **`6,454.2 w/s`** |

- **Exact Paired McNemar Tests (`RootformerAnalyzer v5.5` vs. `CAMeL MLE` on `N = 17,468` Classical Content Words):**
  - **True Classical Root:** **`+4,614` wins vs. `155` losses** (net **`+4,459` tokens / `+25.53 pp`**, two-sided $p < 10^{-300}$).
  - **Charitable `#`-Wildcard:** **`+915` wins vs. `403` losses** (net **`+512` tokens / `+2.94 pp`**, two-sided **$p = 5.37 \times 10^{-45}$**). *(Also leads across all `18,433` tokens including closed-class rows: `89.49%` vs. `89.27%`, Gated Precision **`95.14%` vs. `89.61%`**).*

---

### Suite 3 — Contextual Unvocalized Classical Active vs. Passive `مـ` Participles (`24` Minimal Pairs)

In unvocalized Classical *Kalām* and *Uṣūl al-Fiqh*, Forms II/III/IV/V/VIII/X participles share identical consonant skeletons for the active (*ism fāʿil*, penultimate *kasrah*) and passive (*ism mafʿūl*, penultimate *fatḥah*) — e.g., `مؤثر` (*muʾaththir* [Effective Cause] vs. *muʾaththar* [effect]), `محدث` (*muḥdith* [Originator] vs. *muḥdath* [originated]), `مرجح`, `موجب`, `مخصص`, `مقيد`.

| System | Tool Class | Minimal-Pair Accuracy | Representative Disambiguation Behavior |
| :--- | :--- | :---: | :--- |
| **`Rootformer SarfiHomographDisambiguator`** | Classical *Ṣarf* / *Naḥw* Engine | **`24 / 24 (100.0%)`** | Uses Sībawayhian *iḍāfah* (`محدث العالم → مُحْدِث` active) and prepositional *taʿalluq* (`المؤثر فيه → مُؤَثَّر` passive, `المرجح عليه → مُرَجَّح` passive). |
| **`Mishkal v0.4.1`** | Contextual Diacritizer (Syn+Sem) | **`12 / 24 (50.00%)`** | Edges past `CAMeL MLE` and resolves **both halves** of the `محدث` minimal pair (`مُحَدِّثِ الْعَالِمِ` active vs. `جِسْمِ مُحْدَثِ` passive), though it defaults to one voice on 10 other vocalized pairs and leaves `متصور` unvocalized. |
| **CAMeL Tools `MLEDisambiguator` (`Calima-MSA-r13`)** | MSA Statistical Disambiguator | `11 / 24 (45.83%)` | Defaults to the single highest-prior modern newspaper vocalization regardless of causal governance — e.g. vocalizing **`ندعي أن محدث العالم خالق فاعل بالاختيار`** as passive **`مُحْدَث`** (*"originated/created"*) instead of active **`مُحْدِث`** (*"Originator"*), and **`المؤثر فيه هو الأثر المفعول`** as active **`المُؤَثِّر`**! |

---

## 3. Scientific Honesty: Where External Tools Beat `RootformerAnalyzer v5.5`

We report weaknesses as transparently as wins:
1. **Single-Core CPU Throughput:** `Tashaphyne` (`6,454.2 words/s`, lexicon-free FSA stemmer designed for IR/indexing) and `CAMeL Tools` (`1,218.4–1,488.2 words/s`) run **`9×–48×` faster per word** on a single CPU core than `RootformerAnalyzer v5.5` (`132.5 words/s`), because CAMeL compiles its prefix-stem-suffix compatibility table into a flat hash automaton whereas `RootformerAnalyzer v5.5` executes a 19-layer pure-Python morphophonological rule cascade.
2. **Candidate Coverage (`Arramooz` / `Qalsadi`) & Contextual Filtering (`Mishkal`):** `Qalsadi`'s `Arramooz` lexical database achieves **`95.69%` True Classical Root candidate recall** on Suite 2 (exceeding `RootformerAnalyzer v5.5`'s `94.44%` single-best accuracy when scored as an oracle candidate set), and `Mishkal`'s contextual syntactic/semantic pipeline achieves **`91.82%` True Root Gated Precision** (`QR = 11.23`, slightly edging `CAMeL MLE`'s `#`-wildcard precision without wildcards) by abstaining on ambiguous/collocation items (`10.9%` abstain).
3. **MSA Inflection Breadth & Specific Missed Stems:** Inspecting the `403` Classical tokens where `CAMeL MLE` beat `RootformerAnalyzer v5.5` under `#`-wildcards exposed real lexicon/affix gaps in `v5.5` (recorded verbatim in `results/arabic_tools_head_to_head_results.json`), such as `ملكوت` (`Rootformer`: `لكت` vs. `CAMeL`: `ملك`), `التفات` (`فوت` vs. `لفت`), `كمال` (`مول` vs. `كمل`), and `يعالج` (abstained vs. `علج`).
4. **Modern Dialects & Penn Arabic Treebank POS Tagging:** CAMeL Tools provides full PATB/UD POS tagsets, clitic tokenization, and dedicated Egyptian, Levantine, and Gulf dialect databases — tasks outside `RootformerAnalyzer`'s Classical/MSA `Layer-0` scope.

---

## 4. Reproduce in 1 Command on CPU (`$0` GPU)

All raw summaries, per-class metrics (`sound`, `weak_waw_ya`, `hamzated`, `geminate`), paired McNemar contingency tables, and discordant word samples are included in [`results/arabic_tools_head_to_head_results.json`](results/arabic_tools_head_to_head_results.json), generated by [`benchmark_rootformer_vs_camel_cpu.py`](benchmark_rootformer_vs_camel_cpu.py).

```bash
pip install camel-tools qalsadi==0.5.1 tashaphyne==0.3.6 pyarabic pickledb==0.9.2
camel_data -i morphology-db-msa-r13
camel_data -i disambig-mle-calima-msa-r13
python3 benchmark_rootformer_vs_camel_cpu.py
```

## Citation
```bibtex
@misc{rootformer_arabic_morphology_benchmark_2026,
  title={Arabic Root & Morphology Head-to-Head Benchmark: RootformerAnalyzer v5.5 vs. CAMeL Tools, Qalsadi, and Tashaphyne across 67,736 Quranic and Classical Words},
  author={Rootformer Team},
  year={2026},
  howpublished={\url{https://huggingface.co/datasets/enver/arabic-morphology-benchmark-rootformer-vs-camel}}
}
```
