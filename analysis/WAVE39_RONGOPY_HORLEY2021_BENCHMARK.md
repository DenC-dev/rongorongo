# Wave 39: Full `rongopy` + Horley (2021) Normalized Corpus & Archaic *Kaikai* Chant Benchmark

**Date:** 2026-12-31  
**Script:** `wave39_rongopy_horley2021_benchmark.py`  
**Data:** `data/WAVE39_RONGOPY_HORLEY2021_BENCHMARK.csv`  
**External Corpus Ingested:** [`jgregoriods/rongopy`](https://github.com/jgregoriods/rongopy) (Jonas Gregorio de Souza, GPL-3.0), containing:
1. 13-tablet Rongorongo corpus (`A, B, C, D, E, G, H, K, N, P, Q, R, S`; `229` lines) in raw (`tablets.json`), cleaned (`tablets_clean.json`), and simplified (`tablets_simple.json`) formats.
2. **Paul Horley (2021) encoding** (`horley_encoding.py`: `638` Barthel entries reduced to `126` atomic signs).
3. **Paul Horley (2021) parallel passages** (`horley_parallels.csv`: `146` self-contained parallel mini-texts, `1,580` tokens excluding taxogram `200`).
4. **Archaic Rapa Nui *kaikai* & ritual chant corpus** (`barthel.txt`, `blixen.txt`, `fischer.txt`: `603` lines, `4,985` syllables; Barthel 1960, Blixen 1979, Fischer 1994).

## Executive Summary

Wave 39 directly tests whether replacing CEIPP with Paul Horley's (2021) 126-sign normalization and scoring against fossilized archaic *kaikai* chants unlocks phonetic Rapa Nui signal hidden by transcription noise. **It does not.** While Horley's encoding cleanly collapses `77.8%` of Barthel's inventory (`568 → 126` signs) and reveals sharp structural boundary markers in the `146` parallel passages (`290` at `5.41×` starter lift; `711` at `7.21×` ender lift), **directional bigram asymmetry remains zero (`H2_fwd = 4.9741` vs `H2_bwd = 4.9747`)** and an unsupervised Top-20 simulated-annealing phonetic optimizer on `Horley_2021_no200` is **beaten by reading the tablets backward** (`Fwd Test = -3.4114 < Bwd Test = -3.3890`).

## 39A & 39B: Encoding Comparison Across the Same 13 Core Tablets

| Encoding | Lines | Tokens | Vocab (`V`) | `H1` (bits) | `H2_fwd` (bits) | `H2_bwd` (bits) | Bigram `MI` | Redup Rate | Zipf Slope (Top 40) | Zipf Cos vs. *Kaikai* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `CEIPP_13` | 228 | 11,537 | 567 | 7.2066 | 4.6959 | 4.7038 | 2.5107 | 3.42% | -0.672 | 0.9968 |
| `rongopy_clean` | 229 | 11,666 | 568 | 7.2004 | 4.7212 | 4.7289 | 2.4792 | 3.42% | -0.667 | 0.9970 |
| `rongopy_simple` | 229 | 14,572 | 240 | 5.3692 | 4.4836 | 4.4826 | 0.8856 | 4.70% | -0.896 | 0.9745 |
| `Horley_2021` | 229 | 13,395 | 126 | 5.9528 | 4.9180 | 4.9157 | 1.0348 | 4.41% | -0.704 | 0.9862 |
| `Horley_2021_no200` | 229 | 12,435 | 125 | 6.0115 | 4.9741 | 4.9747 | 1.0374 | 5.46% | -0.659 | 0.9800 |

**Key findings:**
- `CEIPP_13` and `rongopy_clean` are nearly indistinguishable (`V = 567` vs `568`, `H1 = 7.21` vs `7.20`).
- Horley (2021) reduces vocabulary by `77.8%` (`568 → 126`), raises immediate reduplication from `3.42%` to `4.41%` (`5.46%` without taxogram `200`), and brings the Zipf slope (`-0.659`) close to archaic *kaikai* syllables (`-0.601`).
- Across **every** encoding, forward and backward conditional bigram entropy remain statistically symmetric (`|H2_fwd − H2_bwd| <= 0.008` bits).

## 39C: Horley (2021) 146 Parallel Passages — Boundary Grammar vs. Archaic *Kaikai* Chants

Across Horley's `146` self-contained parallel mini-texts (`1,580` tokens excl. `200`), rare/structural signs show strong boundary lock-in:
- **Enriched Passage Starters:** `290` (`6/146 = 4.1%` vs `0.8%` baseline, **`5.41×` lift**), `7` (`6/146 = 4.1%`, **`2.71×` lift**), `22f` (`5/146 = 3.4%`, **`2.58×` lift**).
- **Enriched Passage Enders:** `711` (`6/146 = 4.1%` vs `0.6%` baseline, **`7.21×` lift**), `7` (`5/146 = 3.4%`, **`2.25×` lift**), `69` (`5/146 = 3.4%`, **`2.08×` lift**).
- **Typological contrast with spoken Rapa Nui chants:** In the `603`-line archaic *kaikai* corpus, the top 4 starters are grammatical particles (`ka` `17.6%`, `e` `11.1%`, `ko` `9.0%`, `i` `7.1%` = **`44.8%`** of all lines) and the top 3 enders (`e` `13.4%`, `a` `12.9%`, `i` `6.1%`) cover **`32.4%`**. In Horley's `146` Rongorongo parallel passages, the top 4 starters cover only `21.3%` and the top 3 enders only `14.4%`—indicating that Rongorongo passages do not open and close with high-frequency syllabic grammatical particles the way spoken Rapa Nui chants do.

## 39D: Published Phonetic Proposals on `Horley_2021` & `rongopy_simple` vs. Archaic *Kaikai* Chants

| Corpus | Proposal | Pairs (`n`) | Fwd LL | Bwd LL | Fwd − Bwd | 500× Perm `p` | Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `Horley_2021` | Davletshin (2012/2022) | 467 | -3.5506 | -3.6458 | +0.0952 | 0.1377 | Null |
| `Horley_2021` | Korovina (2026) Core | 1,045 | -3.2538 | -3.3266 | +0.0728 | 0.0240 | Borderline |
| `Horley_2021` | Korovina (2026) Alt | 1,045 | -3.3760 | -3.9801 | +0.6041 | 0.0619 | Null |
| `Horley_2021` | Horley / Pozdniakov Core | 861 | -3.1439 | -3.2323 | +0.0884 | 0.0040* | Borderline (`exact p=0.0500`*) |
| `Horley_2021` | de Souza (2023) Star/End | 755 | -3.5307 | -3.6165 | +0.0858 | 0.1198 | Null |
| `rongopy_simple` | Davletshin (2012/2022) | 697 | -3.4265 | -3.3542 | -0.0723 | 0.1317 | Fails Bwd |
| `rongopy_simple` | Korovina (2026) Core | 1,916 | -3.2418 | -3.1000 | -0.1418 | 0.0240 | Fails Bwd |
| `rongopy_simple` | Korovina (2026) Alt | 1,916 | -3.3365 | -3.9597 | +0.6232 | 0.0579 | Null |
| `rongopy_simple` | Horley / Pozdniakov Core | 1,482 | -3.0936 | -3.1632 | +0.0696 | 0.0160* | Borderline* |
| `rongopy_simple` | de Souza (2023) Star/End | 552 | -3.5331 | -3.5422 | +0.0091 | 0.1517 | Null |

*\*Multiplicity Control on Horley/Pozdniakov Core (`6=a, 2=a, 600=ta, 1=e, 200=te`):* Because two high-frequency signs map to the `#1` syllable `a`, unconstrained 1-to-1 shuffles inflate apparent significance (`p = 0.0040`). Under an **exact 60-permutation internal shuffle** of `{a, a, ta, e, te}` across `{6, 2, 600, 1, 200}`, Horley/Pozdniakov ranks **`3/60` (`exact p = 0.0500`)**—beaten by `{'6': 'a', '2': 'e', '600': 'ta', '1': 'a', '200': 'te'}` (`-3.1150` vs `-3.1439`). Dropping duplicate `2=a` (strictly 1-to-1 4-sign core) yields `n = 732`, `Fwd = -3.1380 > Bwd = -3.2682`, `perm_p = 0.0180`.

## 39E: Unsupervised Top-20 SA Optimizer on `Horley_2021_no200` (`Fwd vs. Bwd` + Held-Out Split)

Training a 1-to-1 Top-20 sign-to-syllable simulated annealing optimizer (5 restarts, 6,000 steps each) on Tablets `A, B, C, G, H, P, Q` (`3,145` pairs) and evaluating on held-out Tablets `D, E, K, N, R, S` (`985` pairs) against the archaic *kaikai* bigram LM:
- **Forward `Horley_2021_no200`:** Train mean `-3.4268` (best `-3.4143`) | Held-out Test mean **`-3.4114`**
- **Backward `Horley_2021_no200`:** Train mean `-3.4153` (best `-3.3947`) | Held-out Test mean **`-3.3890`**
- **Delta (`Fwd − Bwd`):** Train **`-0.0115`** | Held-out Test **`-0.0225`** (**NULL — Backward beats Forward**).

## Conclusion

Transcription cleanup (`rongopy` + Horley 2021 126-sign encoding + Horley's 146 parallel passages) sharpens structural and boundary signals (`290` `5.41×` starter, `711` `7.21×` ender) and exposes a clear typological gap between Rongorongo passage boundaries and spoken *kaikai* chant particles. However, **cleaner encoding does not unlock unsupervised phonetic decipherment**: even on `Horley_2021_no200` against archaic *kaikai* chants, forward alignment cannot beat backward alignment.
