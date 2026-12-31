# Comprehensive Structural, Parallel-Passage, Allograph, Masked-Imputation & Anchor-Test Suite (`CEIPP`)

**Repository:** `DenC-dev/rongorongo` (`main`)  
**Date:** 2026-12-31  
**Corpus:** Full `CEIPP` Barthel transliteration (`23` parsed tablet objects, `283` lines, `10,998` glyph groups, `14,821` atomic 3-digit base signs, `632` unique base codes).  
**Companion Datasets Committed to `data/`:**
- `data/PARALLEL_PASSAGES_CEIPP.csv` — `145` aligned parallel blocks (`length >= 5`, `identity >= 75%`) across `27` tablet pairs with flanked 1-for-1 substitution lists.
- `data/ALLOGRAPH_CANDIDATES_CEIPP.csv` — `1,174` distributional & parallel allograph candidate pairs with context cosine similarity, parallel substitution counts, and adjacent co-occurrence checks.
- `data/TABLET_TYPOLOGY_CEIPP.csv` — Per-tablet structural fingerprints (`lines`, `tokens`, `TTR`, `380.001` lists, `076` chains, `040/041` crescents, consecutive-line 3-gram echoes vs. shuffled null).

---

## 1. Four-Policy `CEIPP` Representation Ablation

To close the representation-sensitivity gap highlighted by `john-agentic-ai-tools/rongorongo-lab` and `rochal/rongorongo`, every core distributional statistic was computed across all four `(atomic vs. fused-group) × (strip vs. keep variant suffixes)` policies:

| Policy | Tokens ($N$) | Types ($V$) | $k_{90}$ | Hapax % | $H_1$ (bits) | $H_{2\mid 1}$ (bits) | Adjacency Gain | Doubling % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`atomic_strip`** | 14,821 | 632 | 176 | 26.7% | 7.239 | 4.915 | 2.324 | **3.49%** |
| **`atomic_keep`** | 14,821 | 1,526 | 491 | 45.4% | 8.186 | 4.431 | 3.755 | **2.95%** |
| **`fused_strip`** | 10,998 | 2,227 | 1,128 | 60.7% | 9.032 | 3.707 | 5.325 | **3.81%** |
| **`fused_keep`** | 10,998 | 3,145 | 2,046 | 66.6% | 9.802 | 3.155 | 6.647 | **3.31%** |

**Takeaway:** Doubling share (`2.95%–3.81%`) is robust across all four policies, whereas hapax legomena (`26.7% → 66.6%`) and 90%-coverage inventory $k_{90}$ (`176 → 2,046`) are strongly representation-dependent.

---

## 2. Corpus-Wide Parallel-Passage Aligner & Allograph Discovery

Our seed-and-extend aligner (`4`-gram seeds, allowing 1-sign substitutions flanked by $\ge 2$ exact matches) recovered **145 parallel blocks** across **27 tablet pairs** (`data/PARALLEL_PASSAGES_CEIPP.csv`):

- **Dominant Copy Families:** `H × P` (`44` blocks), `H × Q` (`28`), `P × Q` (`23`), `G × K` (`10`), `B × H` (`4`), `B × S` (`4`), `B × G` (`3`), `A × R` (`3`).
- **Longest Aligned Blocks:**
  - `H(Hr03:28) × Q(Qr03:8)`: **55 signs** (`96.4%` identity; subs `201↔202`, `430↔630`)
  - `G(Gr06:29) × K(Kv03:11)`: **47 signs** (`93.6%` identity; subs `633↔400`, `066↔009`, `091↔090`)
  - `P(Pv04:43) × Q(Qv05:4)`: **33 signs** (`87.9%` identity; subs `356↔316`, `045↔034`, `200↔300`)
  - `H(Hr02:59) × Q(Qr02:23)`: **29 signs** (`86.2%` identity; subs `301↔305`, `600↔400`, `260↔360`, `256↔254`)
  - `H(Hr03:16) × P(Pr03:3)`: **27 signs** (`92.6%` identity; subs `607↔307`, `201↔202`)

### Top Unsupervised Allograph Candidates (`data/ALLOGRAPH_CANDIDATES_CEIPP.csv`)
Combining **flanked parallel substitutions** with **left/right 1-gram context cosine similarity** and **complementary distribution (`adjacent = 0`)** automatically identifies high-confidence allographs:

| Sign Pair | Counts ($n_1, n_2$) | Context Cosine | Parallel Subs | Adjacent Co-Occurrences | Interpretation |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`008 ↔ 081`** | 146, 61 | 0.350 | **4** | **0** | Strict parallel allographs (never adjacent) |
| **`254 ↔ 256`** | 58, 25 | **0.615** | **3** | **0** | High-cosine complementary allographs |
| **`002 ↔ 021`** | 443, 91 | **0.553** | **3** | **0** | Major graphic variant pair (never adjacent) |
| **`280 ↔ 290`** | 124, 56 | **0.629** | 1 | 2 | Turtle-class / variant pair |
| **`600 ↔ 400`** | 344, 82 | **0.620** | 1 | 5 | Frigatebird / avian variant pair |
| **`530 ↔ 532`** | 40, 22 | **0.899** | 0 | **0** | Highest distributional cosine in corpus |

---

## 3. Bound-Affix & Ligature Positional Grammar (`9:1` Suffix Asymmetry)

Across all `10,998` glyph groups (`n >= 40` signs), Rongorongo exhibits a striking **9:1 bound-suffix to bound-prefix asymmetry**:

- **Strongly Bound Suffixes (`suffix >= 65%`):**
  - `052` (`n=98`): **86.7% suffix**, `4.1%` standalone
  - `076` (`n=679`): **85.4% suffix**, `10.2%` standalone
  - `711` (`n=64`): **82.8% suffix**, `12.5%` standalone
  - `003` (`n=433`): **80.8% suffix**, `6.7%` standalone
  - `064` (`n=128`): **78.1% suffix**, `7.8%` standalone
  - `074` (`n=134`): **73.1% suffix**, `17.2%` standalone
  - `042` (`n=50`): **68.0% suffix**, `2.0%` standalone
  - `010` (`n=293`): **65.5% suffix**, **`0.3%` standalone** (almost purely bound!)
  - `061` (`n=86`): **65.1% suffix**, `2.3%` standalone
- **Strongly Bound Prefix (`prefix >= 65%`):**
  - **`380`** (`n=156`): **85.3% prefix**, `3.8%` standalone (dominated by `380.001`).

---

## 4. Structural Typology, Staff Triads & `millstone`-Style Verbatim Echoes

- **Consecutive-Line 3-Gram Echoes (all 23 `CEIPP` tablets):** **208 observed** vs. **68.00 shuffled-line null** (**3.1× enrichment**), confirming and quantifying `Ecm83/millstone`'s refrain/autocitation signal across lines.
- **Santiago Staff (`I`) `076`-Delimited Segments (`n=550` segments):** Exact **3-sign triads** are the modal unit (**`199/550 = 36.2%`**), followed by 4-sign segments (`140/550 = 25.5%`), 2-sign (`60`), and 1-sign (`58`). Combined, `61.6%` of Staff segments span 3–4 atomic signs.

---

## 5. Beyond GitHub: 5-Fold Masked-Sign Prediction & Davletshin–Roussel Anchor Test

### A. 5-Fold Cross-Validated Masked-Sign Prediction (`CEIPP` vs. Shuffled Null)
Evaluating a bidirectional interpolated context model $P(c \mid L_1, R_1)$ across `14,172` non-damaged `CEIPP` tokens (fixing `skolachi/rongorongo`'s lack of a controlled null):

| Condition | Evaluated Tokens | Top-1 Accuracy | Top-5 Accuracy | Top-10 Accuracy | MRR |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Real `CEIPP`** | 14,172 | **18.68%** | **34.78%** | **43.88%** | **0.2700** |
| **Shuffled-Line Null** | 14,170 | 5.54% | 16.56% | 26.18% | 0.1224 |
| **Lift over Null** | — | **3.37× (+13.14 pp)** | **2.10× (+18.22 pp)** | **1.68× (+17.70 pp)** | **2.21×** |

### B. 1,000-Permutation Anchor Test: Davletshin (2022) vs. 1860s Roussel (1908)
Using our newly digitized 1860s Roussel (1908) lexicon (`33,257` syllables) as an interpolated bigram language model, we tested all adjacent `CEIPP` pairs among Davletshin's 7 anchored phonetic codes (`001=ki`, `730/790=pa`, `380/381=ka`, `076=ko`, `600=ma`) against **1,000 random syllable assignments** preserving allograph ties (`730=790`, `380=381`):

| Anchor Subset | Adjacent Pairs ($n$) | Davletshin Mean $\log_2 P$ | 1,000-Perm Null ($\mu \pm \sigma$) | $z$-score | Permutation $p$-value |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **All 7 anchored codes** | 315 | **-6.0232** | `-6.9288 ± 0.9924` | **+0.91** | **0.1768** |
| **Excluding iconic `380->001`** | 208 | **-5.9467** | `-6.6875 ± 0.8223` | **+0.90** | **0.1688** |

**Scientific Verdict:** Davletshin's 7 phonetic anchors score positively above the random-syllable baseline (`+0.90σ` to `+0.91σ`, top ~17% of random mappings) even after removing the iconic `380.001` ligature, which is consistent with a modest real signal inside a sparse logosyllabic script—**but does not reach $p < 0.05$ significance on raw 1860s bigram transitions alone**. Expanding the anchor set with additional verified cross-readings (e.g., Wieczorek 2025) and parallel-passage constraints is the next quantitative milestone.
