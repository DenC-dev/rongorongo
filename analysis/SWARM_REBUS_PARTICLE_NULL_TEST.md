# Rebus & Particle Permutation Null Test (`SWARM_REBUS_PARTICLE_NULL_TEST`)

**Date:** 2026-12-31  
**Reproducible Script:** [`scripts/metoro_particle_rebus_null.py`](../scripts/metoro_particle_rebus_null.py) (zero-dependency Python stdlib, `SEED = 20261231`, `2,000` shuffles for primary nulls / `5,000` for Mann-Whitney permutation tests / `500` for full `kaikai` line-rescan shuffles)  
**Machine-Readable Outputs:** [`data/SWARM_REBUS_PARTICLE_NULL_TEST.csv`](../data/SWARM_REBUS_PARTICLE_NULL_TEST.csv) (`304` rows) · [`data/SWARM_REBUS_PARTICLE_NULL_TEST_SUMMARY.json`](../data/SWARM_REBUS_PARTICLE_NULL_TEST_SUMMARY.json)  
**Corpora:** Horley (2021) / `rongopy` raw CSVs (`ALL_13` = `229` lines; `DEDUP_10` = `179` lines dropping `K, P, Q`; `UNIQUE_DEDUP_10` = `174` lines keeping each distinct compound block once), Old Rapa Nui *kaikai* chants (`603` lines / `2,508` tokens; deduplicated `491` lines / `2,054` tokens), Roussel (1908) lexicon (`3,458` entries, `2,499` unique filtered Rapa Nui tokens).  
**Sign Set:** All `23` Wave-26/57 CMH-verified Metoro-glossed signs (`9` `DUAL_REBUS_OR_GRAMMATICALIZED`, `6` `MODERATE_AFFIX`, `8` `PURE_LOGOGRAM_ROOT`). Horley sign `6` (*rima*, "hand/five") is **not** in the CMH-23 set and is reported separately as a supplementary row.  
**Particle Inventory:** `38` unique pre-specified Old Rapa Nui grammatical particles (`PRE_TAM`: `e, ka, he, i, kua, ku, ana`; `POST_VERBAL`: `ai, nei, na, ra, era, mai, atu, hua, mau, hau`; `CASE_DET`: `te, ko, o, a, ki, no, na, me, ma, ia, ta`; `PLURAL_NUM`: `ga, tahi, rua, toru, ha, rima, ono, hitu, vau, iva, ahuru`), of which `29` occur `≥ 3` times in `rapa_nui_texts/`.

---

## Executive Verdict Table

| Hypothesis / Structural Prediction | Test Result (`DEDUP_10` / Primary) | Key Control (`ALL_13` / `UNIQUE` / `Bwd` / Leave-2-Out) | Verdict |
| :--- | :--- | :--- | :---: |
| **1(a-i) Phonetic similarity:** 23 Metoro glosses (or 9 dual / 6 Slot-3) match Old Rapa Nui particles above chance | `ALL_23` vs length-matched Roussel null: **`exact = 0/23` (`p = 1.000`)**, `hdrop = 1/23` (`p = 0.740`), `mean_lev = 0.523` vs `0.508` (`z = +0.59, p = 0.276`), `mean_poly = 0.686` vs `0.679` (`z = +0.38, p = 0.348`). | `DUAL_9` / `SLOT3_6` show elevated `mean_lev` (`z = +2.07` to `+2.74`) **only because of `8` (`ahi→ai`) and `5`'s secondary gloss `hau` (`tea` is primary, CMH `z=7.19` vs `6.65`)**. Dropping `8` & `5`: **`exact = 0`, `hdrop = 0`, `mean_poly z = -0.45` (`p = 0.667`), `mean_lev z = +1.17` (`p = 0.112`)**; residual `affix_ge2` (`p = 0.033`) comes from generic `ma-/ki/-ra` 2-letter prefixes (`lex` null `14.90/23`). | **NULL / ARTIFACT** |
| **1(a-ii) Functional-slot alignment:** Signs' gloss-matched particles align with `kaikai` positional/repeat behavior (`Fwd`) | `DEDUP_10 FWD`: `ALL_23` `cos = +0.014` (`z = +0.28, p = 0.392`); `DUAL_9` `z = +0.27, p = 0.389`; `SLOT3_6` `z = +1.17, p = 0.125`. | **`BWD` beats `FWD`!** `DEDUP_10 BWD DUAL_9`: `z = +1.75 (p = 0.047)`, `SLOT3_6`: **`z = +2.08 (p = 0.024)`**. Global `kaikai` line-shuffle (no phonetics): `DEDUP_10 FWD ALL_23` is **worse than shuffled lines** (`0.7427` vs `0.7913`, **`z = -2.28, p = 0.988`**). `5 (hau)` `cos(F,F) = -0.238`, `6 (rima)` `cos(F,F) = -0.510`. | **FALSIFIED** |
| **1(b) Roussel homophony collision rate:** 9 dual signs have more homophones, near-homophones, or shorter CV(V) stems than 8 pure logograms | **0 / 12 metrics significant** (`DUAL_9` vs `PURE_8`, primary gloss): `exact` `8.56` vs `7.38` (`p = 0.827`), `vcoll` `9.78` vs `7.38` (`p = 0.722`), `hdrop` `13.33` vs `7.88` (`p = 0.312`), `near_d1_vcoll` `9.44` vs `8.62` (`p = 0.699`), `char_len` `4.33` vs `3.88` (actually **longer**, `p = 0.457`), `≤2 syl` `55.6%` vs `75.0%` (`p = 0.630`). | Continuous Spearman `ρ` across all `23` signs vs `DEDUP_10` distinct heads: **0 / 12 significant** (`p = 0.107–0.770`). Same null under `mean`, `max`, `SLOT3_6 vs PURE_8`, and Roussel orthography normalization (`heenua`, `hati`, `meitaki`, `hoe`). | **NULL** |
| **1(c) Head-class semantic entropy:** 9 dual signs span *more* unrelated domains than expected from raw frequency alone | **Token-level `DEDUP_10` is the OPPOSITE (more constrained!):** mean `H_c3_z = -1.73` (vs freq-matched non-dual controls `-0.68`, `p = 0.281`); mean `H_head_z = -2.46` (`p = 0.260`). `1` (`H_c3_z = -7.45`), `63` (`-3.68`), `8` (`-2.87`), `5` (`-1.69`), supp `6` (`-3.87`). Only `3` (`H_cent_z = +2.67`) & `76` (`+2.46`) exceed random domain spread. | **`UNIQUE_DEDUP_10` (collapsing stock formulas):** huge negative z-scores vanish (`1: -0.93`, `63: +0.27`, `8: +0.32`, `5: +0.94`, `6: +0.34`), and `rarefied_heads@25` edges higher (`20.08` vs `18.64`, **`p = 0.033`**, though control `69` is reused 4×). `H_c3_z`, `H_cent_z`, `H_head_z` remain null (`p = 0.156–0.418`). | **NULL (Token) / MIXED (Type)** |

**Bottom line:** None of the four core structural predictions of the **Metoro-gloss → Rapa Nui phonetic-particle rebus** claim survive rigorous null testing. Instead, the data sharply separate **two genuine facts**:
1. The Wave 57/58 suffixes behave as **formula-locked, domain-selective morphological/grammatical class markers** at token level (`DEDUP_10`), with high type-level productivity for a subset (`3, 76, 9, 52, 8, 40`).
2. Mapping Metoro's 1874 concrete glosses onto Old Rapa Nui grammatical particles by sound (`8` *ahi→ai*, `5` *hau→hau*, `6` *rima→rima*, etc.) fails phonetic, homophony, and directional functional-slot null tests — and in fact aligns **better backwards than forwards**.

---

## Detailed Findings

### 1(a-i). Phonetic / Edit / Subsequence Similarity Null (`2,000` shuffles)

Across all `23` CMH-verified Metoro primary glosses vs. all `38` Old Rapa Nui particles:
- **`exact = 0 / 23`** (vs. `0.45 ± 0.64` unfiltered random Roussel words, `0.65 ± 0.78` length-matched). Even counting secondary glosses (`best`), only **`5` (*hau*)** produces an exact hit (`1 / 23`), and its primary Wave-26 gloss is *tea* (CMH `z = 7.19` vs. `6.65`).
- **`hdrop = 1 / 23`** primary (`8` *ahi→ai*) vs. `0.77 ± 0.86` unfiltered (`p = 0.547`) and `1.26 ± 1.07` length-matched (`p = 0.740`).
- **`mean_lev` & `mean_poly` look inflated vs. unfiltered Roussel words purely due to word length:** `ALL_23` beats unfiltered Roussel (`0.523` vs `0.426`, `z = +3.14, p = 0.0025`), **but collapses to pure noise once matched to the 23 glosses' short character lengths** (`0.523` vs `0.508`, `z = +0.59, p = 0.276`; `poly`: `0.686` vs `0.679`, `z = +0.38, p = 0.348`).

| Null Test | `exact` (obs / null, `p`) | `hdrop` (obs / null, `p`) | `subseq_ge2` (`p`) | `affix_ge2` (`p`) | `mean_lev` (`z, p`) | `mean_poly` (`z, p`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `LEX_ALL23_UNFILT_PRIMARY` | `0 / 0.45` (`1.000`) | `1 / 0.77` (`0.547`) | `17 / 18.16` (`0.809`) | `15 / 14.90` (`0.587`) | `0.523 / 0.426` (`+3.14, 0.0025`) | `0.686 / 0.602` (`+3.16, 0.0020`) |
| `LEX_ALL23_LENMATCH_PRIMARY` | `0 / 0.65` (`1.000`) | `1 / 1.26` (`0.740`) | `17 / 16.20` (`0.457`) | `15 / 12.92` (`0.260`) | `0.523 / 0.508` (`+0.59, 0.276`) | `0.686 / 0.679` (`+0.38, 0.348`) |
| `WITHIN23_DUAL9_PRIMARY` | `0 / 0.00` (`1.000`) | `1 / 0.40` (`0.403`) | `9 / 6.62` (`0.024`) | `8 / 5.82` (`0.066`) | `0.585 / 0.524` (`+2.15, 0.015`) | `0.701 / 0.687` (`+0.48, 0.314`) |
| `WITHIN23_DUAL9_BEST` | `1 / 0.39` (`0.387`) | `2 / 0.77` (`0.135`) | `9 / 6.66` (`0.032`) | `8 / 5.89` (`0.072`) | `0.622 / 0.544` (`+2.07, 0.019`) | `0.732 / 0.705` (`+0.84, 0.208`) |
| `WITHIN23_SLOT3_BEST` | `1 / 0.27` (`0.266`) | `2 / 0.53` (`0.064`) | `6 / 4.43` (`0.117`) | `5 / 3.92` (`0.277`) | `0.667 / 0.546` (`+2.34, 0.016`) | `0.778 / 0.704` (`+1.65, 0.055`) |
| `LEX_DUAL9_LENMATCH_BEST` | `1 / 0.26` (`0.244`) | `2 / 0.50` (`0.081`) | `9 / 6.28` (`0.038`) | `8 / 5.10` (`0.039`) | `0.622 / 0.505` (`+2.74, 0.0035`) | `0.732 / 0.676` (`+1.83, 0.029`) |
| `LEX_SLOT3_LENMATCH_BEST` | `1 / 0.23` (`0.211`) | `2 / 0.42` (`0.060`) | `6 / 3.94` (`0.076`) | `5 / 3.19` (`0.146`) | `0.667 / 0.525` (`+2.54, 0.010`) | `0.778 / 0.697` (`+2.05, 0.025`) |
| **`LEAVE2OUT_DUAL7_PRIMARY`** *(drop `8, 5`)* | **`0 / 0.00` (`1.000`)** | **`0 / 0.00` (`1.000`)** | `7 / 5.00` (`0.055`) | `7 / 4.67` (`0.035`) | **`0.550 / 0.506` (`+1.50, 0.065`)** | **`0.667 / 0.674` (`-0.21, 0.589`)** |
| **`LEAVE2OUT_DUAL7_BEST`** *(drop `8, 5`)* | **`0 / 0.00` (`1.000`)** | **`0 / 0.00` (`1.000`)** | `7 / 5.00` (`0.055`) | `7 / 4.67` (`0.033`) | **`0.550 / 0.514` (`+1.17, 0.112`)** | **`0.667 / 0.681` (`-0.45, 0.667`)** |
| **`LEAVE2OUT_SLOT3_4_BEST`** *(drop `8, 5`)* | **`0 / 0.00` (`1.000`)** | **`0 / 0.00` (`1.000`)** | `4 / 2.88` (`0.239`) | `4 / 2.71` (`0.179`) | **`0.563 / 0.512` (`+1.10, 0.162`)** | **`0.688 / 0.679` (`+0.20, 0.430`)** |

*Note on `LEX_SLOT3_NONPTCL_LENMATCH_BEST`:* removing exact particles from the Roussel control pool raises `hdrop` (`p = 0.028`), `mean_lev` (`p = 0.002`), and `mean_poly` (`p = 0.012`), while `exact` is marked `N/A_EXCLUDED_BY_CONSTRUCTION` (cannot test exact matches against a pool stripped of exact matches).

**Diagnostic:** Once `8` (*ahi*) and `5` (*hau*) are removed, `mean_poly` flips **negative** (`z = -0.45`) and `mean_lev` drops to non-significant (`p = 0.112`–`0.162`). The marginal `affix_ge2 = 7/7` (`p = 0.033`) reflects generic Polynesian 2-letter prefixes/suffixes (`ma-` hits *maro, matagi, marama*; `-ki` hits *toki*; `ra-` hits *raua, ragi*; `he-` hits *henua*). That matches the classic multiple-comparison / short-morpheme illusion.

---

### 1(a-ii) & 1(a-iii). Functional-Slot Alignment Null (`Fwd` vs `Bwd`, `2,000` shuffles)

Each sign and each `kaikai` particle (`n ≥ 3`, `29` particles) was encoded as a standardized 6-D behavioral vector: `[mean_line_pos, standalone/boundary_rate, suffix/post_content_rate, d1_repeat_rate, d2_repeat_rate, L>=3_or_phrase_rel_depth]`.

| Joint Phonetic × Functional Test (`2,000` gloss shuffles) | Direction | Primary Gloss `cos` (null) | `z` (`p_ge`) | Best Gloss `cos` (`z, p_ge`) | Unconstrained Max `cos` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `ALL13_FWD_vs_KAIKAI_FWD_ALL23` | **FWD** | `+0.0315` (`-0.0124`) | `+0.51` (`0.308`) | `+0.0086` (`+0.22, 0.401`) | `+0.7336` |
| `ALL13_BWD_vs_KAIKAI_FWD_ALL23` | BWD | `+0.0690` (`-0.0158`) | `+0.96` (`0.163`) | `+0.0309` (`+0.50, 0.307`) | `+0.7501` |
| `DEDUP10_FWD_vs_KAIKAI_FWD_ALL23` | **FWD** | `+0.0140` (`-0.0101`) | `+0.28` (`0.392`) | `-0.0029` (`+0.10, 0.467`) | `+0.7427` |
| `DEDUP10_BWD_vs_KAIKAI_FWD_ALL23` | BWD | `+0.0869` (`-0.0147`) | `+1.09` (`0.136`) | `+0.0505` (`+0.74, 0.230`) | `+0.7651` |
| `DEDUP10_FWD_vs_KAIKAI_DEDUP_FWD_ALL23` | **FWD** | `-0.0032` (`-0.0098`) | `+0.08` (`0.467`) | `-0.0210` (`-0.15, 0.559`) | `+0.7491` |
| `DEDUP10_BWD_vs_KAIKAI_DEDUP_FWD_ALL23` | BWD | `+0.0777` (`-0.0128`) | `+1.02` (`0.157`) | `+0.0421` (`+0.68, 0.250`) | `+0.7721` |
| `DEDUP10_FWD_vs_KAIKAI_FWD_DUAL9` | **FWD** | `+0.1169` (`+0.0807`) | `+0.27` (`0.389`) | `+0.1245` (`+0.26, 0.385`) | `+0.7718` |
| **`DEDUP10_BWD_vs_KAIKAI_FWD_DUAL9`** | **BWD** | **`+0.2424`** (`-0.0111`) | **`+1.75` (`0.047`)** | `+0.2364` (`+1.68, 0.051`) | `+0.8221` |
| `DEDUP10_FWD_vs_KAIKAI_FWD_SLOT3_6` | **FWD** | `+0.3111` (`+0.1334`) | `+1.17` (`0.125`) | `+0.3225` (`+1.21, 0.117`) | `+0.7467` |
| **`DEDUP10_BWD_vs_KAIKAI_FWD_SLOT3_6`** | **BWD** | **`+0.2996`** (`-0.0682`) | **`+2.08` (`0.024`)** | `+0.2906` (`+2.02, 0.034`) | `+0.8413` |
| `UNIQUE_DEDUP10_FWD_vs_KAIKAI_FWD_ALL23` | **FWD** | `+0.1508` (`+0.0284`) | `+1.38` (`0.082`) | `+0.1316` (`+1.19, 0.117`) | `+0.7605` |
| `UNIQUE_DEDUP10_BWD_vs_KAIKAI_FWD_ALL23` | BWD | `+0.1121` (`+0.0078`) | `+1.16` (`0.126`) | `+0.0808` (`+0.79, 0.216`) | `+0.7587` |

**Global `kaikai` within-line shuffle (`500` shuffles, NO phonetics):** Real `kaikai` particle distributions fit Rongorongo *worse* than randomly shuffled `kaikai` lines:
- `DEDUP10_FWD_ALL23`: obs `0.7427` vs null `0.7913 ± 0.0213` (**`z = -2.28, p = 0.988`**)
- `DEDUP10_BWD_ALL23`: obs `0.7651` vs null `0.8024 ± 0.0208` (`z = -1.80, p = 0.960`)
- `DEDUP10_FWD_DUAL9`: obs `0.7718` vs null `0.8067 ± 0.0311` (`z = -1.12, p = 0.868`)
- `DEDUP10_BWD_DUAL9`: obs `0.8221` vs null `0.8182 ± 0.0293` (`z = +0.13, p = 0.481`)

#### Spotlight Comparisons (`DEDUP_10` vs. Old Rapa Nui *kaikai*)

| Sign (Gloss → Cand. Ptcl) | RR `n` | RR `pos / stnd / suf / d1 / d2 / depth` (`FWD`) | *Kaikai* `n` | *Kaikai* `pos / bnd / postC / d1 / d2 / depth` (`FWD`) | `cos(F,F)` | `cos(B,F)` | `cos(F,B)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`8` (`ahi → ai`)** | `197` | `0.508 / 0.416 / 0.335 / 0.108 / 0.092 / 0.500` | `6` | `0.792 / 0.833 / 1.000 / 0.500 / 0.000 / 0.833` | `+0.781` | **`+0.816`** | `+0.678` |
| **`5` (`hau → hau`)** | `189` | `0.460 / 0.582 / 0.275 / 0.011 / 0.055 / 0.849` | `13` | `0.495 / 0.000 / 0.143 / 0.000 / 0.000 / 0.265` | **`-0.238`** | `+0.112` | `-0.059` |
| **`6` (`rima → rima`, supp.)** | `569` | `0.519 / 0.098 / 0.763 / 0.013 / 0.140 / 0.553` | `3` | `0.111 / 0.667 / 0.250 / 0.000 / 0.000 / 0.111` | **`-0.510`** | `-0.042` | `+0.219` |
| `3` (`maro → mau`) | `312` | `0.469 / 0.090 / 0.788 / 0.026 / 0.209 / 0.836` | `4` | `1.000 / 1.000 / 1.000 / 0.000 / 0.000 / 1.000` | `+0.050` | `-0.528` | `-0.616` |
| `76` (`raua → rua`) | `76` | `0.495 / 0.092 / 0.882 / 0.042 / 0.043 / 0.976` | `3` | `0.333 / 0.333 / 0.333 / 0.000 / 0.000 / 0.167` | `-0.061` | **`+0.915`** | `+0.851` |
| `1` (`henua → hua`) | `586` | `0.478 / 0.432 / 0.312 / 0.042 / 0.130 / 0.468` | `4` | `0.917 / 0.500 / 0.000 / 0.000 / 0.000 / 0.500` | `-0.277` | `-0.301` | `-0.020` |
| `9` (`ragi → ra`) | `191` | `0.486 / 0.230 / 0.691 / 0.005 / 0.054 / 0.586` | `10` | `0.791 / 0.600 / 0.750 / 0.000 / 0.000 / 0.791` | `+0.394` | **`+0.439`** | `-0.137` |
| `40` (`marama → ma`) | `211` | `0.476 / 0.616 / 0.270 / 0.164 / 0.163 / 0.714` | `7` | `0.135 / 0.714 / 0.143 / 0.000 / 0.000 / 0.135` | `-0.135` | `-0.081` | `-0.216` |
| `52` (`matagi → ma`) | `70` | `0.545 / 0.043 / 0.914 / 0.000 / 0.030 / 0.921` | `7` | `0.135 / 0.714 / 0.143 / 0.000 / 0.000 / 0.135` | **`-0.743`** | **`+0.674`** | `+0.715` |
| `63` (`toki → ki`) | `139` | `0.488 / 0.266 / 0.669 / 0.022 / 0.244 / 0.762` | `32` | `0.242 / 0.500 / 0.448 / 0.000 / 0.148 / 0.383` | `+0.439` | **`+0.490`** | `+0.557` |

**Crucial takeaway:** Even on `8` (`ahi→ai`), `cos(B,F) = +0.816` exceeds `cos(F,F) = +0.781` — there is no forward-directional signature. And `5` (`hau→hau`) and `6` (`rima→rima`) behave *opposite* to their homonymous particles in Old Rapa Nui chants (`hau` is `85.7%` pre-content / `0%` boundary; `rima` is `66.7%` line-initial).

---

### 1(b). Roussel (1908) Homophony / Rebus Collision Rate

*Orthographic check:* In Roussel (1908), *henua* is spelled `heenua` (`11` entries), *haati* as `hati` (`7`), *hau* includes `hauu` (`8`), *rau* includes `raau` (`4`), *maitaki* correlates with `meitaki` (`26` vs `3`), and *hoea* appears only as root `hoe` (`5`). We report strict exact, vowel-collapsed, and full orthography-normalized counts (`DUAL_9` vs `PURE_8`, `5,000`-permutation two-sided Mann-Whitney `p`).

| Metric | `DUAL_9` Mean (Med) | `PURE_8` Mean (Med) | `Diff` | `p_mw` (2-sided) | `SLOT3_6` vs `PURE_8` `p_mw` | Spearman `ρ` (`ALL_23`, `p`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `exact_entries` | `8.56` (`7.0`) | `7.38` (`7.0`) | `+1.18` | `0.827` | `0.730` (`5.33` vs `7.38`) | `+0.100` (`0.654`) |
| `vcoll_entries` (`heenua`/`hati`) | `9.78` (`7.0`) | `7.38` (`7.0`) | `+2.40` | `0.722` | `0.730` | `+0.177` (`0.407`) |
| `norm_entries` (`+meitaki/hoe`) | `9.78` (`7.0`) | `8.00` (`7.0`) | `+1.78` | `0.939` | `0.456` | `+0.091` (`0.671`) |
| `hdrop_entries` | `13.33` (`10.0`) | `7.88` (`7.0`) | `+5.46` | `0.312` | `0.668` | `+0.347` (`0.107`) |
| `near_d1_exact` (edit dist = 1) | `9.33` (`11.0`) | `8.75` (`6.0`) | `+0.58` | `0.663` | `0.165` | `+0.140` (`0.518`) |
| `near_d1_vcoll` | `9.44` (`12.0`) | `8.62` (`6.0`) | `+0.82` | `0.699` | `0.149` | `+0.165` (`0.456`) |
| `near_d1_hdrop` | `10.56` (`12.0`) | `10.12` (`9.0`) | `+0.43` | `0.943` | `0.187` | `+0.061` (`0.770`) |
| `char_len` (vcoll) | `4.33` (`4.0`) | `3.88` (`4.0`) | `+0.46` | `0.457` | `0.927` | `+0.157` (`0.463`) |
| `syl_vcoll` | `2.44` (`2.0`) | `2.25` (`2.0`) | `+0.19` | `0.630` | `1.000` | `+0.104` (`0.663`) |
| `is_short_2syl` (`≤ 2` syl) | `0.56` (`1.0`) | `0.75` (`1.0`) | `-0.19` | `0.630` | `1.000` | `-0.108` (`0.647`) |
| `kaikai_freq_strict` | `1.67` (`2.0`) | `2.00` (`0.5`) | `-0.33` | `0.650` | `1.000` | `+0.118` (`0.603`) |

All `mean` and `max` multi-gloss aggregations (`5`: `tea/hau`, `760`: `moko/rau/hei`) are equally null (`0/12` significant in every mode). Dual-function signs are **not** shorter, **not** more frequent in `kaikai`, and **not** more homophonous than pure logogram roots (in fact, `MODERATE_AFFIX` `2a` *mata* has `61` Roussel entries and `13` `kaikai` hits, and supplementary `6` *rima* has `30` Roussel entries — demonstrating that high polysemy does **not** select which signs become Slot-3 outer suffixes).

---

### 1(c). Head-Class Semantic Entropy & Frequency-Matched Controls (`2,000` rarefaction draws)

Exact without-replacement sampling from all suffixed compounds (`ALL_13` `N = 3,571`, `DEDUP_10` `N = 2,742`, `UNIQUE_DEDUP_10` `N = 1,239`) tests whether the `9` dual-function signs attach across *more* unrelated semantic domains (`H_c3` = GEO/ANTHRO/FAUNA, `H_cent` = Barthel century bins, `H_head` = individual head sign) than expected from raw outer frequency `n` alone.

#### `DEDUP_10` Token Level (`N = 2,742`, base `G/A/F = 46.4 / 41.6 / 11.9%`, `H_c3 = 1.414`, `H_cent = 2.033`, `H_head = 5.203`)

| Sign | Label | `n` | Heads (`exp`, `z`) | `rare@25` | `H_c3` (`z`) | `H_cent` (`z`) | `H_head` (`z`) | `G / A / F %` |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `3` | *maro* | `242` | `54` (`58.2`, `-1.20`) | `16.2` | `1.446` (`+1.02`) | **`2.222` (`+2.67`)** | `4.837` (`-0.75`) | `46.7 / 38.8 / 14.5` |
| `9` | *ragi* | `76` | `32` (`33.6`, `-0.53`) | `16.8` | `1.334` (`-0.74`) | `1.897` (`-0.46`) | `4.572` (`+0.40`) | `56.6 / 32.9 / 10.5` |
| `76` | *raua* | `66` | `35` (`31.1`, `+1.34`) | `17.4` | `1.489` (`+1.21`) | **`2.349` (`+2.46`)** | `4.617` (`+0.90`) | `34.8 / 47.0 / 18.2` |
| `1` | *henua* | `128` | **`24` (`44.4`, `-6.05`)** | `10.6` | **`0.986` (`-7.45`)** | **`1.716` (`-2.51`)** | **`3.341` (`-8.55`)** | `29.7 / 68.8 / 1.6` |
| `52` | *matagi* | `63` | `26` (`30.0`, `-1.36`) | `14.6` | `1.357` (`-0.38`) | `2.071` (`+0.74`) | `4.095` (`-1.33`) | `47.6 / 42.9 / 9.5` |
| `8` | *ahi* | `65` | `27` (`30.8`, `-1.30`) | `14.4` | **`1.155` (`-2.87`)** | **`1.375` (`-3.68`)** | **`3.921` (`-2.36`)** | `66.2 / 27.7 / 6.2` |
| `63` | *toki* | `86` | **`25` (`36.1`, `-3.50`)** | `11.2` | **`1.143` (`-3.68`)** | **`1.459` (`-3.65`)** | **`3.429` (`-5.86`)** | `31.4 / 64.0 / 4.7` |
| `40` | *marama* | `47` | `24` (`25.1`, `-0.41`) | `16.4` | `1.277` (`-0.97`) | `1.849` (`-0.40`) | `4.275` (`+0.26`) | `48.9 / 44.7 / 6.4` |
| `5` | *tea/hau* | `50` | **`16` (`26.1`, `-3.71`)** | `10.4` | `1.222` (`-1.69`) | **`1.393` (`-2.90`)** | **`3.140` (`-4.84`)** | `66.0 / 24.0 / 10.0` |
| `6` *(supp)* | *rima* | `326` | **`40` (`64.7`, `-7.14`)** | `11.2` | **`1.272` (`-3.87`)** | **`1.695` (`-4.57`)** | **`3.769` (`-12.13`)** | `55.5 / 37.4 / 7.1` |
| `10` *(ctrl)* | bound-10 | `281` | **`45` (`61.5`, `-4.76`)** | `13.7` | `1.424` (`+0.44`) | `2.113` (`+1.36`) | **`4.335` (`-5.73`)** | `39.1 / 47.7 / 13.2` |

**Frequency-matched non-dual control comparisons** (matched pairs in `DEDUP_10`: `3:10, 9:74, 76:600, 1:62, 52:4, 8:69, 63:61, 40:711, 5:430`):
- **`ALL_13`:** `H_c3_z` `-1.75` vs `-0.93` (`p = 0.186`); `H_cent_z` `-0.96` vs `-1.07` (`p = 0.868`); `H_head_z` `-3.07` vs `-4.44` (`p = 0.298`); `rare@25` `13.85` vs `12.23` (`p = 0.159`).
- **`DEDUP_10`:** `H_c3_z` `-1.73` vs `-0.68` (`p = 0.281`); `H_cent_z` `-0.86` vs `-0.96` (`p = 0.839`); `H_head_z` `-2.46` vs `-3.53` (`p = 0.260`); `rare@25` `14.21` vs `12.38` (`p = 0.137`).
- **`UNIQUE_DEDUP_10` (`N = 1,239`):** Once stock formula repetitions are collapsed, all large negative entropy z-scores disappear (`1: H_c3_z = -0.93`, `63: +0.27`, `8: +0.32`, `5: +0.94`, `6: +0.34`, `76: H_head_z = +2.05`, `3: n_heads_z = +1.89`). `H_c3_z` (`+0.25` vs `+0.58`, `p = 0.217`), `H_cent_z` (`+0.48` vs `+0.14`, `p = 0.418`), and `H_head_z` (`+0.88` vs `+0.11`, `p = 0.156`) remain null, while **`rarefied_heads@25` edges higher (`20.08` vs `18.64`, `p = 0.033`)** — with the explicit caveat that only sparse non-dual controls had `n ≥ 25` in `UNIQUE_DEDUP_10` (`69` was reused `4×`).

---

## Reproducibility

```bash
python3 scripts/metoro_particle_rebus_null.py
```

Deterministic output (`SEED = 20261231`), runtime `~78s` pure Python stdlib, writes [`data/SWARM_REBUS_PARTICLE_NULL_TEST.csv`](../data/SWARM_REBUS_PARTICLE_NULL_TEST.csv) (`304` rows) and [`data/SWARM_REBUS_PARTICLE_NULL_TEST_SUMMARY.json`](../data/SWARM_REBUS_PARTICLE_NULL_TEST_SUMMARY.json).
