# Wave 6 Structural, Paleographic & Cross-Script Benchmark Suite

**Executive Summary:** Four independent structural tests on the 23-tablet CEIPP corpus (`283` lines, `14,821` atomic signs) and 2026 cross-script comparanda establish that:
1. **Boustrophedon Line-Wrap Continuity (`z = +4.69, p = 0.0020`):** Rongorongo carries continuous running prose across inverted boustrophedon line turns on `C` (`z = +5.05`), `P` (`z = +4.69`), and `H` (`z = +3.91`), while `076`-catalogs like Santiago Staff (`I`, `z = +0.59, p = 0.2595`) are line-independent.
2. **Scribal-Hand Clustering:** The `H–P–Q` parallel triad clusters tighter than the corpus mean (`dist = 2.320–2.819` vs. mean `3.986`), whereas the `97.1%`-identical `G–K` copy shows divergent scribal habits (`dist = 4.784`), pointing to two distinct copyists.
3. **Unsupervised NMF Topic Mapping (`K = 6`):** Without any manual labels, NMF **Topic 6** (`076, 090, 999, 071, 700, 430, 530, 011`) isolates **Santiago Staff (`I`, `2.899`)** and **Honolulu Fragment (`T`, `2.565`)** as #1 and #2 in the corpus, while **Topic 3** isolates the `Q–P–H` triad and **Topic 4** isolates `K–G`.
4. **Cross-Script Entropy Placement:** Rongorongo's logosyllabic entropy profile sits squarely in the natural-language / ancient-logosyllabary band alongside **Indus Valley (`H2|1 = 3.232 bits` vs. `4.613` null)** and **Linear A (`H1 = 5.22 bits`)**, clearly separated from low-entropy anomalies like Voynich-B (`1.98 bits`).

---

## 1. Test 1 — Scribal-Hand Clustering (Allograph Ratios & Ligature Style)

Using standardized per-tablet feature vectors (`fusion_rate`, `signs_per_group`, and smoothed allograph preference ratios `040/041`, `606/604`, `048/049`, `600/400`, `006/064`, `076/010`) across the `14` major tablets (`n >= 150` clean signs; corpus mean pairwise Euclidean distance = **`3.986`**):

| Parallel / Structural Pair | Standardized Scribal Distance | vs. Corpus Mean (`3.986`) | Interpretation |
| :--- | :---: | :---: | :--- |
| **`A ↔ P`** (closest overall) | **`1.586`** | `-60%` | Very similar ligature & allograph habits |
| **`E ↔ K`** | **`1.671`** | `-58%` | Tight paleographic match |
| **`C ↔ S`** | **`1.700`** | `-57%` | Low-fusion, high `606/604` style |
| **`H ↔ P`** (`H–P–Q` triad) | **`2.320`** | `-42%` | Shared workshop/copying tradition |
| **`P ↔ Q`** (`H–P–Q` triad) | **`2.679`** | `-33%` | Shared workshop/copying tradition |
| **`H ↔ Q`** (`H–P–Q` triad) | **`2.819`** | `-29%` | Shared workshop/copying tradition |
| **`G ↔ K`** (`97.1%` identical text) | **`4.784`** | `+20%` | Divergent scribal hand (`076/010`: `0.84` vs `0.12`) |

---

## 2. Test 2 — Boustrophedon Line-Wrap Continuity Test

We compared the mean bigram PMI across `228` consecutive line boundaries (`last sign of line L → first sign of line L+1`) against `500` within-tablet line-order shuffle permutations (within-line mean bigram PMI = `+2.375` bits).

| Scope / Tablet | Line Wraps (`n`) | Observed Cross-Line PMI | Shuffled-Line Null PMI | `z`-score | `p`-value | Regime |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Full Corpus** | **`228`** | **`-0.450` bits** | `-0.902` bits | **`+4.69`** | **`0.0020`** | **Continuous Prose** (`12` cross-line `AA`) |
| **C** (Mamari) | `27` | **`+0.462`** | `-0.890` | **`+5.05`** | **`0.0020`** | Continuous across turns |
| **P** (Large St. Petersburg) | `21` | **`+0.159`** | `-1.236` | **`+4.69`** | **`0.0020`** | Continuous across turns |
| **H** (Great Santiago) | `23` | **`+0.156`** | `-0.864` | **`+3.91`** | **`0.0020`** | Continuous across turns |
| **G** (Small Santiago) | `15` | `-0.287` | `-0.948` | `+1.97` | `0.0319` | Moderately continuous |
| **R** (Small Washington) | `15` | `-0.370` | `-0.797` | `+1.74` | `0.0359` | Moderately continuous |
| **I** (Santiago Staff) | `13` | `-0.336` | `-0.591` | `+0.59` | `0.2595` | Line-independent stanzas |
| **E** (Keiti) | `16` | `-0.565` | `-0.767` | `+0.62` | `0.2615` | Line-independent |
| **B** (Aruku Kurenga) | `21` | `-0.846` | `-0.979` | `+0.44` | `0.3333` | Line-independent |

---

## 3. Test 3 — Unsupervised NMF Topic Mapping (`K = 6`, 25-Sign Windows)

Pure TF-IDF + NMF decomposition over overlapping 25-sign clean windows (`step = 12`) recovers the major structural genres of the corpus automatically:

| Topic | Top Signature Signs | Dominant Tablets (Mean Loading) | Unsupervised Genre Match |
| :---: | :--- | :--- | :--- |
| **Topic 1** | `003, 095, 093, 060, 450, 065, 052, 605` | `K (1.426), D (0.847), G (0.768), Q (0.672)` | Ceremonial `+003` / `065` formulaic cluster |
| **Topic 2** | `066, 015, 022, 551, 008, 004, 760, 381` | `B (0.481), Q (0.434), C (0.409), P (0.371)` | Core narrative / cosmological vocabulary |
| **Topic 3** | `710, 600, 020, 067, 021, 755, 010, 050` | **`Q (0.834), P (0.551), V (0.445), H (0.315)`** | **`H–P–Q` parallel triad** + Inanimate `+010` |
| **Topic 4** | `001, 380, 280, 062, 022, 607, 522, 019` | **`K (2.893), N (1.517), G (1.376), E (1.231)`** | **`G–K` parallel pair** + seated `380` |
| **Topic 5** | `004, 002, 200, 040, 006, 005, 022, 063` | `M (1.579), O (1.474), R (1.265), E (1.251)` | Fragment / high-frequency core signs |
| **Topic 6** | **`076, 090, 999, 071, 700, 430, 530, 011`** | **`I (2.899), T (2.565), G (0.715)`** | **`076`-Delimited Catalog Genre (`I` & `T`)** |

---

## 4. Test 4 — Cross-Script Entropy Benchmark (2026 Literature Comparanda)

| Script / Corpus | Key Entropy Metric | Null / Reference Benchmark | Source |
| :--- | :--- | :--- | :--- |
| **Rongorongo (CEIPP, 14,821 signs)** | `H1 = 4.91` (PEP target) / `H2|1 = 2.65–4.51 bits` (`K=52–120`) | `ABAB = 14.84/1k` (matches Tahitian `14.65/1k`) | `DenC-dev/rongorongo` |
| **Indus Valley Script (EBUDS)** | **`H2|1 = 3.232 bits`** | Shuffle null `4.613 bits` (`0.0%` pct, 1,000 perms); Zipf `-1.49` | arXiv:2604.17828 (Apr 2026) |
| **Linear A (`Ctab ∪ Clib`)** | **`H1 = 5.22 bits`** | Logosyllabic natural-language band | 2026 Linear A Entropy Benchmark |
| **Natural Language Controls** | **Latin `3.30 bits` · English `3.26 bits`** | Conditional entropy reference | The Voynich Project |
| **Voynich-B (Low-Entropy Anomaly)** | **`1.98 bits`** | Far below natural-language conditional entropy | The Voynich Project |

- **Data artifact:** `data/WAVE6_SCRIBAL_LINEWRAP_TOPICS.csv`
