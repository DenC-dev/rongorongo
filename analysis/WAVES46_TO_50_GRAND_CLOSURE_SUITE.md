# Waves 46–50: Grand 50-Wave Computational Closure Suite

**Date:** 2026-12-31  
**Script:** `waves_46_to_50_grand_closure_suite.py`  
**Data:** `data/WAVE46_NONHPQ_PARALLEL_DIFFS.csv` · `data/WAVE47_COMPOUND_DISTRIBUTIONAL_SEMANTICS.csv` · `data/WAVE48_LONG_RANGE_MI_DECAY.csv` · `data/WAVE49_COMPOUND_LINE_WRAP_CONTINUITY.csv` · `data/WAVE50_DIACHRONIC_TABLET_D_OUTLIER.csv`

## Executive Summary

Waves 46–50 exhaust the final five computational frontiers across the `rongopy` / Horley (2021) 126-sign corpus, Lastilla et al.'s 3D Tablet `D`, and archaic Rapa Nui *kaikai* chants:

1. **Wave 46 (Non-HPQ Cross-Tablet Variant Diffs):** Across `52` aligned cross-tablet parallel windows (`sim >= 0.65`, excluding `P` and `Q`), `Pictorial → 2 Geometric` substitutions are only **`1/16` (`6.2%`)**, confirming Wave 43 (`4.3%` on `H–P–Q`): independent scribes swap allographs and visual compounds (`61 ↔ 6+53` `3×`, `670 ↔ 60+678` `2×`, `67 ↔ 700` `3×`), not phonetic-complement respellings.
2. **Wave 47 (Compound-Block `[HEAD.SUFFIX]` Distributional Semantics):** Across `76` multi-sign compound blocks (`freq >= 8`), **BOTH** `Same-HEAD` pairs (`mean_cos = 0.0866`, `perm p = 0.0020`) and `Same-SUFFIX` pairs (`mean_cos = 0.0927`, `perm p = 0.0020`) significantly exceed unrelated pairs (`0.0586`) with no single-side dominance (`p = 0.5649`). Distributional context alone recovers the `{2, 2a, 21}` allograph triad (`2a.10 ↔ 21.10` `cos = 0.574`, `2.10 ↔ 21.10` `cos = 0.510`).
3. **Wave 48 (Long-Range Mutual Information Decay $I(X_t; X_{t+d})$):** At the compound-block level, bias-corrected mutual information **peaks at EVEN lags**: `d = 2` (`+0.1326` bits) exceeds `d = 1` (`+0.1282` bits), and `d = 4` (`+0.0900` bits) exceeds `d = 3` (`+0.0695` bits)—a quantitative signature of **2-unit / 4-unit poetic/couplet parallelism** across the corpus.
4. **Wave 49 (Compound-Block Line-Boundary Continuity):** Re-testing boustrophedon line-wrap continuity at the compound-block level (`216` line boundaries) yields **`z = +2.58` (`p = 0.0100`)** over `500×` shuffled-line nulls (`67/216 = 31.0%` exact in-line bigram hits vs `54.5 ± 5.1`, `z = +2.44`), showing real compound-level continuity across line breaks where atomic line-boundary classifiers (Zenil & Uthamacumaran Oct 2026, `AUC = 0.510`) saw noise.
5. **Wave 50 (Diachronic Outlier Test — 15th-c. 3D Tablet `D` vs. 19th-c. Corpus):** Merging Lastilla et al.'s (2021/2022) 3D Tablet `D` (`~1450–1509 CE`, Ferrara et al. 2024) into Horley-2021, `D_3D` (`n = 318`) ranks `#3` in Leave-One-Tablet-Out JSD (`0.1441`, `z = +0.82`) behind only the smaller fragments `N` (`n = 268`, `0.1836`) and `K` (`n = 248`, `0.1802`). Accounting for sample-size dependence, **15th-century Tablet `D` is statistically continuous with the 19th-century corpus**, quantitatively supporting a mature, standardized script already in place by `~1450–1509 CE`.

## Detailed Metrics

### Wave 47 — Compound-Block Distributional Semantics (`freq >= 8`, `76` compounds)
- **Same-HEAD pairs (`n = 181`):** `mean_cos = 0.0866` vs. Neither `0.0586` (`perm p = 0.0020`)
- **Same-SUFFIX pairs (`n = 165`):** `mean_cos = 0.0927` vs. Neither `0.0586` (`perm p = 0.0020`)
- **Top Context Synonyms:** `2a.10 ↔ 21.10` (`0.574`), `2.10 ↔ 21.10` (`0.510`), `2a.10 ↔ 2.10` (`0.483`), `62.6 ↔ 2a.6` (`0.371`), `4.6 ↔ 200.61` (`0.354`), `4.6 ↔ 200.6` (`0.343`).

### Wave 48 — Bias-Corrected Mutual Information Decay (Net MI in bits)

| Lag (`d`) | `RR_Block` (`[HEAD.SUFFIX]`) | `RR_Atomic` (Horley 2021) | `Kaikai` (Rapa Nui Words) |
| :---: | :---: | :---: | :---: |
| 1 | `+0.1282` | `+0.3478` | `+0.3539` |
| **2** | **`+0.1326`** *(peak > d=1)* | `+0.2038` | `+0.2289` |
| 3 | `+0.0695` | `+0.1342` | `+0.1110` |
| **4** | **`+0.0900`** *(peak > d=3)* | `+0.0986` | `+0.0787` |
| 5 | `+0.0452` | `+0.0842` | `+0.0126` |
| 6 | `+0.0291` | `+0.0798` | `+0.1364` |

### Wave 50 — Leave-One-Tablet-Out JSD (15th-c. `D_3D` vs. 19th-c. Tablets)
`#1 N` (`n=268`, JSD `0.1836`, `z=+1.66`) · `#2 K` (`n=248`, `0.1802`, `z=+1.59`) · **`#3 D_3D`** (`n=318`, `0.1441`, `z=+0.82`) · `#4 R` (`n=537`, `0.1251`) · `#5 G` (`n=789`, `0.1223`) · `#6 C` (`n=1,101`, `0.0922`) · `#7 E` (`n=992`, `0.0840`) · `#8 S` (`n=860`, `0.0682`) · `#9 B` (`n=1,521`, `0.0649`) · `#10 A` (`n=2,141`, `0.0564`) · `#11 H` (`n=1,813`, `0.0399`).
