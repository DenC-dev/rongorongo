# Wave 8 Linguistic Suite: Pre-Posed Particle Deep-Dive (`070` vs. `071`) & Grammar-Guided Phrase Segmentation

**Verdict:**
1. **`070` is the corpus's strongest standalone pre-nominal particle / topic-marker candidate** (`n = 142`, `72.5%` on narrative tablets across `S, C, P, A, H`), opening phrases immediately after phrase-closing `076` (`24×`) and `010` (`8×`) and enriching following **Iconic Animate nouns `1.68×`** above background (`600` bird, `200` person, `760` lizard, `060` leg). By contrast, **`071` (`n = 118`) is a Staff-specific stanza opener** (`78.8%` on `I` alone, only `2×` each on `A, H, C`).
2. **Grammar-guided segmentation** (`1,800` phrases, median `5` signs, `58.2%` in the `2–5`-sign Polynesian phrase band) reveals **7 pan-corpus 2-sign `[Stem + Bound Suffix]` grammatical formulas** across `3–4` independent tablet families (`430-076`, `700-010`, `002-010`, `004-064`, `670-003`, `004-003`, `001-074`)—and **zero** recurring 3–6-sign clichés across `>= 3` independent families, confirming **open-ended productive syntax** rather than fixed memorized slogans.

---

## 1. Test 1 — Pre-Posed Particle Candidates `070` vs. `071`

| Metric | Sign `070` (`n = 142`) | Sign `071` (`n = 118`) |
| :--- | :---: | :---: |
| **Narrative Tablets vs. `076`-Catalog (`I, T`)** | **`72.5%` Narrative** (`103`) / `27.5%` Staff (`39`) | `21.2%` Narrative (`25`) / **`78.8%` Staff (`93`)** |
| **Top Tablets** | `I (32), S (18), C (17), P (13), A (12), H (12)` | **`I (93)`**, `E (9), B (5), A (2), H (2), C (2)` |
| **Top Preceding Signs** | **`076` (24), `010` (8)**, `200` (7), `002` (6), `003` (6) | **`076` (43)**, `700` (6), `065` (4), `600` (4) |
| **Top Following Signs** | **`600` (8)**, `076` (6), **`060` (5), `200` (5), `760` (5)** | **`076` (22)**, `065` (7), `090` (7), `600` (6) |
| **Next = Iconic Animate (`bg = 8.6%`)** | **`14.5%` (`1.68×` enriched)** | `10.2%` (`1.18×`) |
| **Next = Iconic Inanimate (`bg = 8.5%`)** | `10.1%` (`1.20×`) | `3.4%` (`0.40×` depleted) |
| **Next = Simple Geometric (`bg = 52.1%`)** | `42.0%` (`0.81×` depleted) | `55.9%` (`1.07×`) |
| **Next Group is `[Stem + Bound Suffix]`** | `7.2%` (`9/125`) | `14.3%` (`12/84`) |

### Linguistic Interpretation
- **`070`** matches the exact distributional signature of a **Rapa Nui pre-nominal / personal / topic particle** (comparable in syntactic slot to *a*, *ko*, or *te*): it stands alone (`71.1%`), opens phrases directly after the bound phrase-closers `076` and `010`, and introduces concrete living-creature icons (`1.68×` Animate enrichment) across both narrative tablets and catalogs.
- **`071`** is **genre-bound to the Santiago Staff (`I`)**, functioning as a specialized stanza-head / title sign rather than a general Polynesian grammatical particle.

---

## 2. Test 2 — Grammar-Guided Phrase Segmentation (`14,428` Clean Signs)

Segmenting every line after verified bound phrase-closing suffixes (`076, 010, 003, 064, 074, 052`) and before standalone `070`/`071` yields **`1,800` phrases**:
- **Length profile:** `mean = 8.02` signs, **`median = 5` signs**, **`49.6%`** are `1–4` signs, and **`58.2%`** fall in the `2–5`-sign Polynesian 1-to-2-word phrase band (`len=2: 323`, `len=3: 218`, `len=4: 301`, `len=5: 205`, `len=6: 121`).

### Pan-Corpus Recurring Formulas (`len = 2–6`, `>= 3` Independent Tablet Families, `freq >= 4`)
*(Deduplicating `H–P–Q` and `G–K` into single families so copied passages are not double-counted)*

| Rank | Formula | Independent Families | Corpus Freq | Attested Tablets | Grammatical Structure |
| :---: | :---: | :---: | :---: | :--- | :--- |
| **1** | **`430-076`** | **`4`** | `11` | `B, G, H, I, Q` | Animate/List Stem + `+076` |
| **2** | **`700-010`** | **`4`** | `5` | `I, P, R, S` | Fish (`700`) + Inanimate/Bound `+010` |
| **3** | **`002-010`** | **`3`** | `14` | `B, H, P, Q, R` | Geometric Stem + Inanimate `+010` |
| **4** | **`004-064`** | **`3`** | `12` | `H, N, P, Q, S` | Stem `004` + Bound `+064` |
| **5** | **`670-003`** | **`3`** | `5` | `A, D, Q` | Bird/Composite Stem + Ritual `+003` |
| **6** | **`004-003`** | **`3`** | `5` | `C, H, P, Q, R` | Stem `004` + Ritual `+003` |
| **7** | **`001-074`** | **`3`** | `4` | `A, G, Q` | Geometric Stem `001` + Bound `+074` |

**Zero** 3-to-6-sign phrases recur across `>= 3` independent tablet families—demonstrating that Rongorongo combines a **small, shared set of 2-sign grammatical `[Stem + Suffix]` nuclei** into **open-ended, productive clauses** rather than repeating fixed multi-word clichés.

- **Data artifact:** `data/WAVE8_PARTICLES_AND_PHRASE_SEGMENTATION.csv`
