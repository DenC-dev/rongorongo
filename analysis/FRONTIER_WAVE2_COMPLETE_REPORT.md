# Frontier Wave 2: Proto-East-Polynesian LM, 55-Sign Syllabary Test, CV+Distributional Glyph Clustering, Staff Genealogy & 27-Pair Stemmatology

**Date:** December 31, 2026  
**Repository:** `DenC-dev/rongorongo` (`main`)  
**Companion Data Tables:**
- `data/SYLLABARY_REDUCTION_55_CLUSTERS.csv` (55-cluster data-driven syllabary mapping)
- `data/VISUAL_DISTRIBUTIONAL_GLYPH_PAIRS.csv` (138 classified visual+distributional glyph pairs from 477 Barthel drawings)
- `data/TABLET_STEMMATOLOGY_NETWORK.csv` (full 27-pair parallel transmission network)

---

## 1. Proto-East-Polynesian (PEP) 12.37M-Syllable Blended LM on Genre-Isolated Prose

To eliminate both single-language bias and cross-genre contamination (highlighted by Korovina, May 2026, where cross-genre mismatch drops recovery from `>80%` to `37%`), we mapped **12,366,954 syllables** across seven Polynesian languages (`Rapa Nui 1860s Roussel` 30%, `Māori 1858` 25%, `Rarotongan 1888` 15%, `Hawaiian 1908` 10%, `Tahitian 1878` 8%, `Samoan 1872` 6%, `Tongan 1884` 6%) into a unified **50-syllable Proto-East-Polynesian `(C)V` space** via regular historical sound correspondences (`wh→h, w→v, f→h, l→r, g→ng`, Hawaiian `k<*t→t`, Tongan `b→p`).

- **PEP Blended 50-Syllable Baseline:** $V = 50$, $H_1 = 4.909$ bits, $H_{2|1} = 4.512$ bits, $H_{2|1}/H_1 = 0.919$.
- **Genre-Isolated Davletshin (2022) Anchor Test** (`n` excl. `380→001`, 1,000 permutations):

| CEIPP Genre Subset | Anchor Pairs (*n*) | Fwd logP | *z* (Fwd) | *p* (Fwd) | Bwd logP | *z* (Bwd) | Fwd − Bwd |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Full CEIPP (283 lines)** | 208 | −3.9508 | +1.17 | 0.1229 | −3.9863 | +0.96 | +0.0355 |
| **Narrative Prose (238 lines)** | 98 | −3.9025 | +0.84 | 0.2168 | −4.0204 | +0.59 | +0.1179 |
| **Staff Lists (23 lines)** | 81 | −3.8576 | +1.15 | 0.1419 | −3.9909 | +0.90 | +0.1332 |
| **Ritual Lists (22 lines)** | 29 | −4.3742 | +0.26 | 0.4615 | −3.8582 | +0.71 | −0.5159 |

**Finding:** Genre mixing was **not** masking a hidden Davletshin (2022) phonetic signal. Even on pure Narrative Prose scored against a 12.37M-syllable reconstructed PEP model, the 7-sign anchor set remains non-significant (`z = +0.84, p = 0.2168`).

---

## 2. Data-Driven 55-Sign Syllabary Reduction (Pozdniakov 2007 Benchmark)

Using 243-dimensional PPMI-weighted distributional context vectors (`L1, R1, L2, R2` + ligature head/tail/solo ratios) across all `294` active CEIPP signs (`freq ≥ 5`, covering `95.72%` of the corpus), we swept average-linkage hierarchical clustering down from `K = 294` to `K = 40`:

| Inventory *K* | *H*₁ (bits) | *H*₂\|₁ (bits) | *H*₂\|₁ / *H*₁ | `ABAB` (/1k) | 5-Fold MLM Top-1 | Top-3 | MRR | Bits/Sign | Zipf *r* vs. PEP |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **294 (unmerged)** | 7.239 | 4.915 | 0.679 | 14.84 | 17.69% | 27.68% | 0.2622 | 6.927 | **0.9796** |
| **120** | 5.689 | 4.649 | 0.817 | 21.25 | 17.23% | 32.76% | 0.3037 | 5.641 | 0.9259 |
| **90** | 4.178 | 3.547 | 0.849 | 30.63 | 42.46% | 60.90% | 0.5450 | 4.322 | 0.8172 |
| **65** | 3.665 | 3.176 | 0.867 | 33.20 | 48.80% | 67.08% | 0.6034 | 3.845 | 0.7939 |
| **55** | 3.214 | 2.801 | 0.871 | 34.55 | 56.25% | 73.28% | 0.6674 | 3.401 | 0.7689 |
| **52 (Pozdniakov)** | 3.040 | 2.647 | 0.871 | 34.68 | 59.18% | 75.78% | 0.6918 | 3.236 | 0.7602 |
| **50 (PEP exact)** | 2.971 | 2.590 | 0.872 | 33.80 | 60.07% | 76.64% | 0.6999 | 3.164 | 0.7581 |
| **40** | 2.671 | 2.380 | 0.891 | 35.29 | 63.30% | 79.53% | 0.7286 | 2.917 | 0.7488 |
| *PEP 50-syl target* | *4.909* | *4.512* | *0.919* | *14.6–22.7* | — | — | — | — | *1.0000* |

**Finding:** Collapsing CEIPP all the way to `K = 52` **over-compresses** sign entropy (`H1 = 3.040`, `H2|1 = 2.647` vs. PEP `4.909 / 4.512`) and inflates `ABAB` to `34.68`. CEIPP's information profile intersects PEP's `H1 = 4.91 / H2|1 = 4.51` between **`K = 90` and `K = 120`**—consistent with a **~100–115-sign logosyllabary** (~50 core syllables plus ~50–65 logograms/determinatives) rather than a pure 52-sign syllabary.

---

## 3. Computer-Vision + Distributional Glyph Clustering (477 Barthel Drawings)

We downloaded **477 individual Barthel sign drawings** from `kohaumotu.org/rongorongo_org/signs/`, computed an 88-dimensional OpenCV shape vector (`8×8` zoning density, 7 log-Hu moments, `8H/8V` projection profiles, aspect ratio), and paired visual cosine similarity with our CEIPP distributional cosine similarity across all **147 signs with `freq ≥ 10` (`10,731` sign pairs)**:

- **Global Visual vs. Distributional Correlation:** Pearson $r = +0.0564$ ($p < 10^{-8}$, $n = 10,731$).
- **Three Structural Classes (`data/VISUAL_DISTRIBUTIONAL_GLYPH_PAIRS.csv`, 138 pairs):**
  1. **True Allograph Candidates (25 pairs; `vis ≥ 0.78, dist ≥ 0.35`):** e.g., `606 ↔ 604` (`vis=0.957, dist=0.413`), `048 ↔ 049` (`0.878, 0.488`), `600 ↔ 400` (`0.905, 0.425` — bird and bird-man), `006 ↔ 064` (`0.874, 0.419` — bound hand suffixes), `045 ↔ 046` (`0.876, 0.431`), `052 ↔ 053` (`0.804, 0.445`).
  2. **Graphic-Family Homoglyphs (97 pairs; `vis ≥ 0.88, dist ≤ 0.18`):** Visually near-identical silhouettes that occupy **completely disjoint grammatical contexts**, e.g., `011 ↔ 062` (`vis=0.984, dist=0.150`), `022 ↔ 023` (`vis=0.971, dist=0.130`), `086 ↔ 087` (`vis=0.928, dist=0.080`). This warns strongly against merging signs solely by visual resemblance.
  3. **Suppletive Distributional Twins (16 pairs; `vis ≤ 0.65, dist ≥ 0.40`):** Visually distinct forms sharing identical contexts—headed by **`040 ↔ 041`** (`vis=0.239, dist=0.465`), the lunar crescent and its inverted/doubled counterpart, independently validating the pipeline.

---

## 4. Targeted Structural Attacks

### 4A. Santiago Staff (`I`) Genealogy Chain Test
Parsing all `551` `076`-delimited segments on the Santiago Staff (`I`, `2,471` signs; `199` triads, `140` 4-sign segments, `61` 2-sign segments) against 1,000 shuffled-segment permutations:
- **Linear Father→Son Chain (`Tail[i] == Head[i+1]`, *"A begat B; B begat C"*):** **`1.22%` vs. `0.94%` null (`z = +0.67, p = 0.3127`)** — **refutes** a single linear king-list genealogy.
- **Opening Anaphora (`Head[i] == Head[i+1]`):** `1.83%` vs. `1.93%` null (`z = −0.17, p = 0.6284`).
- **Adjacent-Segment Sign Overlap (`seg[i] ∩ seg[i+1] ≠ ∅`):** **`22.76%` vs. `18.99%` null (`z = +2.36, p = 0.0110`)** — statistically significant local thematic clustering, with near-unique segment diversity (`TTR = 0.994`, comparable to the `0.931` TTR across 478 historical Rapa Nui male names). This points to **grouped thematic name/title/offering lists or stanzas** rather than a single linear patronymic chain.

### 4B. Full 27-Pair Tablet Stemmatology Network
Mapping all `145` parallel blocks across all `27` tablet pairs (`data/TABLET_STEMMATOLOGY_NETWORK.csv`):
- **Core Triad (`H–P–Q`):** `H–P` (`44` blocks, `450` glyphs, `93.8%` identity), `H–Q` (`28` blocks, `330` glyphs, `94.2%`), `P–Q` (`23` blocks, `217` glyphs, `93.1%`).
- **Secondary Near-Exact Copy (`G–K`):** Small Santiago (`G`) & Small London (`K`) share `10` blocks (`140` glyphs) at **`97.1%` identity**.
- **Bridge / Hub Tablets:** **Tablet `H`** (`8` partner tablets, `853` shared positions), **Tablet `B`** (Aruku Kurenga: `7` partner tablets—`H, G, S, Q, K, E, ...`—bridging the `H/P/Q` and `G/K` traditions with `100%`-identity blocks), and **Tablet `E`** (Keiti: `7` partner tablets).
