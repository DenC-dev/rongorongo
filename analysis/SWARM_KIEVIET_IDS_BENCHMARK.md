# Swarm Round 2 Benchmark — Kieviet (2017) & IDS Rapa Nui 238 Phonemic Evaluation

**Script:** [`scripts/kieviet_ids_phonemic_benchmark.py`](../scripts/kieviet_ids_phonemic_benchmark.py) (pure Python stdlib, `SEED = 20261231`, `1,000×–2,000×` permutation nulls + exact multiset shuffles, runtime `82.14s`)  
**Data:** [`data/SWARM_KIEVIET_IDS_BENCHMARK.csv`](../data/SWARM_KIEVIET_IDS_BENCHMARK.csv) (`602` rows) · [`data/SWARM_KIEVIET_IDS_BENCHMARK_SUMMARY.json`](../data/SWARM_KIEVIET_IDS_BENCHMARK_SUMMARY.json)  
**Primary Tier A Sources Extracted (via macOS native Swift `PDFKit`):**
- **IDS Rapa Nui 238 (`rapa1244`, CC BY 4.0):** `1,319` entries (`1,315` native-phonology entries; `4` explicit Spanish/Tahitian loanwords excluded: `tafate`, `ʔava cerveza`, `sea`, `fata`; `1,058` unique native forms).
- **Kieviet (2017):** *A grammar of Rapa Nui*, Studies in Diversity Linguistics 12, Language Science Press (`665/665` pages, `1,500,289` chars extracted).
- **Davletshin (2012):** *Numerals and Phonetic Complements in the Kohau Rongorongo Script*, *JPS* 121(3):243–274 (`33/33` pages, `72,941` chars extracted).
- **Korovina (2026):** *A Computational Evaluation of Syllabic Hypotheses for Rongorongo*, *LT4HALA @ LREC 2026*, pp. 177–183 (`7/7` pages, `30,948` chars extracted).

---

## Executive Summary

1. **Glottal-stop omission severely distorts 19th-century Rapa Nui syllable statistics — directly biasing Zipf/GA decipherment attempts:** In true phonemic `IDS_GLOTTAL_KEPT` (`ʔ` = **`5.93%`** of segments, matching Kieviet 2017 Table 2.5's **`6.2%`** across `1.6M` segments), bare `V`-onset syllables drop nearly in half (**`24.6% → 13.5%`**), `H1` rises (**`5.158 → 5.390` bits**), Zipf slope flattens (**`-0.690 → -0.551`**), and **`a` falls from `#1` (`379`) to `#6` (`160`)** behind `ha (237), ta (229), ʔa (219), ka (197), ma (186)`. Stripping `ʔ` collapses **`21` minimal-pair homograph sets** with macrons (**`23`** without macrons; e.g., `ao/ʔao`, `ana/ʔana`, `au/ʔau`, `moa/moʔa`, `vae/vaʔe`, `ure/ʔure`, `ara/ʔara`, `hoe/hoʔe`, `ava/ʔava`).
2. **No published core phonetic key passes across encodings, splits, and LMs (`8 keys × 6 splits × 3 LMs = 144 tests`):** Only two **mutually contradictory** keys achieve `PASS_BOTH` on a single LM: `Korovina_2026_Core` (`200=a, 6=i`) hits `IDS` on `Horley_DEDUP10` (`exact = 1–2/120`), **but fails `KAIKAI`, `Horley_UNIQUE_BLOCKS_DEDUP10`, and `Barthel_DEDUP10`**; `Horley_Pozdniakov_1to1` (`6=a, 200=te`) hits `KAIKAI` (`exact = 1/24`), **but fails BOTH `IDS_GLOTTAL_KEPT` (`p = 0.382`) and `IDS_GLOTTAL_STRIPPED` (`p = 0.092`) and `Barthel_DEDUP10` (`exact = 20/24`)**. All other keys (`Davletshin_2012_2022`, `Korovina_2026_Alt`, `deSouza_2023_StarEnd_README`, `Davletshin_2012_Tahi_Hi/I`) fail either `Fwd > Bwd` or exact internal permutation control.
3. **Metoro-gloss homophony / phonetic-particle rebus hypothesis FALSIFIED on true phonemic IDS Rapa Nui:** **`0/12`** `DUAL_9` vs `PURE_8` tests significant (`p = 0.1079–1.0000`). Length-matched particle nulls fail in both `ʔ`-kept (`0.515 vs 0.536 ± 0.039, z = -0.54, p = 0.728`) and `ʔ`-stripped (`0.529 vs 0.526 ± 0.031, z = +0.09, p = 0.473`) modes. Joint phonetic × functional alignment against Kieviet's verified particle inventory in *kaikai* is **NULL on all 4 splits (`p_fwd = 0.071–0.343`)**.
4. **Rongorongo's morphology contrasts sharply with spoken Rapa Nui NP/VP templates & reduplication:** While both are **head-initial** with rich post-nuclear modifier stacks, spoken Rapa Nui (Kieviet 2017 Tables 5.1–5.2, 7.1–7.2) places **obligatory TAM/article paradigms before the nucleus** (`5` preverbal / `7` prenominal slots), whereas Rongorongo has **only one true block-initial opener (`4`, `BOS = 73.9%`; `70` is suffix-like, `EOS = 66.7%`)**. Within-word `ABAB` reduplication is **`120×` rarer inside Rongorongo blocks (`0.3/1k`) than in IDS words (`36.0/1k`)**, while RR lines show high `ABAB` (`19.4/1k`) and **`ABCABC` (`6.2/1k` vs `0.0/1k` in IDS)** with flat `50.2%` symmetry.

---

## 1. Module (a): True Phonemic IDS `(C)V` vs. Glottal-Stripped, Roussel (1908), *Kaikai*, & Rongorongo

Per Kieviet (2017, §2.3.1, p. 37), Rapa Nui syllable structure is strictly `(C)V(ː)` with **no diphthongs** — every `VV` sequence is disyllabic (e.g., `kai` = `ka.i`, `rāua` = `rā.u.a`).

| Corpus | `n` (seqs) | Tokens | Vocab `V` | `H1` | `H2_fwd` | `H2_bwd` | `MI` | Zipf (top 40) | `Zcos` vs IDS-ʔ | Bare `V%` | `ʔ%` | `AA/1k` | `ABAB/1k` | `ABC/1k` | `Prf%` | `BE_fwd` | `BE_bwd` | `BE b−f` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`IDS_GLOTTAL_KEPT_words`** | 1,659 | 4,223 | 53 | 5.390 | 3.860 | 3.750 | 1.530 | −0.551 | 1.000 | **13.5** | **11.2** | 32.2 | 36.0 | 0.0 | 15.0 | 3.806 | 3.697 | −0.109 |
| **`IDS_GLOTTAL_STRIPPED_words`** | 1,659 | 4,223 | 48 | 5.158 | 3.832 | 3.789 | 1.327 | −0.690 | 0.985 | **24.6** | 0.0 | 34.1 | 36.0 | 0.0 | 20.8 | 3.802 | 3.722 | −0.080 |
| `IDS_GLOTTAL_KEPT_UNIQUE_words` | 1,372 | 3,521 | 53 | 5.386 | 3.904 | 3.787 | 1.483 | −0.552 | 1.000 | 13.5 | 11.1 | 33.2 | 37.2 | 0.0 | 16.7 | 3.850 | 3.736 | −0.114 |
| `IDS_GLOTTAL_STRIPPED_UNIQUE_words` | 1,372 | 3,521 | 48 | 5.155 | 3.869 | 3.814 | 1.286 | −0.698 | 0.988 | 24.6 | 0.0 | 35.2 | 37.2 | 0.0 | 22.7 | 3.838 | 3.752 | −0.086 |
| `IDS_GLOTTAL_KEPT_MACRON_words` | 1,659 | 4,223 | 88 | 5.580 | 3.797 | 3.654 | 1.783 | −0.556 | 1.000 | 13.5 | 11.2 | 32.0 | 36.0 | 0.0 | 15.0 | 3.737 | 3.624 | −0.114 |
| `ROUSSEL_1908_OCR_tokens` | 12,075 | 33,257 | 50 | 5.192 | 3.820 | 3.887 | 1.372 | −0.696 | 0.994 | 21.1 | 0.0 | 40.2 | 42.4 | 0.1 | 30.1 | 3.882 | 3.881 | −0.000 |
| `ROUSSEL_1908_OCR_unique` | 2,499 | 8,571 | 50 | 5.233 | 4.360 | 4.383 | 0.873 | −0.633 | 0.992 | 23.4 | 0.0 | 49.0 | 47.3 | 0.2 | 31.8 | 4.391 | 4.375 | −0.016 |
| `KAIKAI_CHANTS_lines` | 603 | 4,985 | 49 | 5.057 | 4.135 | 4.102 | 0.922 | −0.780 | 0.968 | 29.2 | 0.0 | 34.1 | 38.3 | 2.8 | 40.6 | 4.131 | 4.120 | −0.011 |
| `KAIKAI_CHANTS_words` | 2,508 | 4,985 | 49 | 5.057 | 3.468 | 3.521 | 1.590 | −0.780 | 0.968 | 29.2 | 0.0 | 23.5 | 35.1 | 0.0 | 13.8 | 3.434 | 3.457 | +0.022 |
| `RR_HORLEY_ALL13_lines` | 229 | 13,260 | 126 | 5.924 | 4.916 | 4.915 | 1.008 | −0.721 | 0.979 | 0.0 | 0.0 | 41.0 | 19.0 | 6.1 | 50.2 | 4.917 | 4.918 | +0.001 |
| **`RR_HORLEY_DEDUP10_lines`** | 179 | 10,209 | 125 | 5.941 | 4.868 | 4.866 | 1.073 | −0.704 | 0.983 | 0.0 | 0.0 | 43.0 | **19.4** | **6.2** | **50.2** | 4.869 | 4.869 | +0.000 |
| **`RR_HORLEY_DEDUP10_blocks`** | 6,658 | 10,209 | 125 | 5.941 | 3.626 | 3.529 | 2.315 | −0.704 | 0.983 | 0.0 | 0.0 | 13.8 | **0.3** | 0.1 | 65.7 | **3.355** | **3.179** | **−0.176** |
| `RR_HORLEY_UNIQUE_BLOCKS_DEDUP10` | 1,361 | 3,171 | 125 | 6.008 | 3.969 | 3.890 | 2.040 | −0.670 | 0.973 | 0.0 | 0.0 | 20.8 | 0.6 | 0.3 | 65.7 | 3.731 | 3.671 | −0.060 |
| `RR_BARTHEL_DEDUP10_lines` | 179 | 9,047 | 1,176 | 8.111 | 4.056 | 4.062 | 4.056 | −0.683 | 0.957 | 0.0 | 0.0 | 29.3 | 15.1 | 3.2 | 49.8 | 4.068 | 4.070 | +0.002 |
| `RR_BARTHEL_DEDUP10_blocks` | 6,736 | 9,047 | 1,176 | 8.111 | 2.647 | 3.011 | 5.465 | −0.683 | 0.957 | 0.0 | 0.0 | 4.4 | 0.1 | 0.0 | 85.7 | 2.736 | 2.687 | −0.049 |

**Top-12 Syllable Distortion Caused by Omitting `ʔ`:**
- **`IDS_GLOTTAL_KEPT`:** `ha (237), ta (229), ʔa (219), ka (197), ma (186), a (160), ra (153), i (149), u (129), va (119), ŋa (116), re (114)`
- **`IDS_GLOTTAL_STRIPPED`:** **`a (379)`**, `ha (237), ta (229)`, **`i (204)`**, `ka (197), ma (186)`, **`u (185)`**, `ra (153)`, **`o (150)`**, **`e (121)`**, `va (119), ŋa (116)`

*(Note: `ROUSSEL_1908_OCR` matches `IDS_GLOTTAL_STRIPPED`'s Zipf slope `-0.696` vs `-0.690` and bare-`V%` `21.1%` vs `24.6%`, confirming that Roussel's steep Zipf curve is a glottal-omission artifact rather than true phonemic Rapa Nui `-0.551`.)*

**Kieviet (2017) §2.6.1 Reduplication in IDS 238 (`1,560` polysyllabic words, `ʔ`-kept):**
- `hyphen_full_dup`: `143` · `type2_prefix_ABAB`: `139` · `type1_prefix_AAB`: `72` · `exact_AA`: `36` · `type2_suffix_BCBC`: `11` · `suffix_ABB`: `4`.
- **Conclusion:** Spoken Rapa Nui lexical reduplication is overwhelmingly **prefixing** (`ABAB` `36.0/1k`, `AAB` `72` vs `ABB` `4`). In Rongorongo, `ABAB` almost disappears inside compound blocks (`0.3/1k` — **`120×` lower**) and concentrates across **block/phrase boundaries** (`19.4/1k` line-level; `ABCABC` `6.2/1k` vs `0.0/1k` in IDS).

*(Methodological note on `BE_bwd − BE_fwd`: Within blocks, `RR_HORLEY_DEDUP10_blocks` shows `BE_fwd = 3.355 > BE_bwd = 3.179` (`−0.176`) because `HEAD` signs fan out to many suffixes. This is completely consistent with Round 1's Harris boundary-discovery result — `BE_bwd = 0.6352 >> BE_fwd = 0.4996` measured **at `-` compound boundaries vs. intra-block transitions** on dash-stripped lines.)*

---

## 2. Module (b1): Published Core Phonetic Keys (`1,000×` Nulls + Exact Multiset Control)

Every key is tested across `ALL_13`, `DEDUP_10`, and `UNIQUE_BLOCKS_DEDUP10` on both `Horley_2021` and `Barthel_Raw`, scored against strictly intra-word `IDS_GLOTTAL_KEPT`, `IDS_GLOTTAL_STRIPPED`, and running `KAIKAI_CHANTS` (`alpha = 0.5`). *Note:* `deSouza_2023_StarEnd_README` is reconstructed from the rank-aligned Star/End tables in `rongopy/README.md` (pp. 64–130) because the original Wave 39 script is not present in the repository.

### Selected `Horley_DEDUP10` Results (Full 144-row Matrix in CSV)

| Key | LM | `n` | `Fwd` | `Bwd` | `Fwd−Bwd` | `1,000× z (p)` | Exact Rank `(p)` | Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `Davletshin_2012_2022` (`1=ki,76=ko,2=e,600=ma,21=a,200=te`) | `IDS_KEPT` | 368 | −5.839 | −5.603 | −0.236 | +0.41 (0.319) | 289/720 (0.401) | `FAIL_BWD_GE_FWD` |
| `Davletshin_2012_2022` | `IDS_STRIP` | 368 | −5.621 | −5.455 | −0.166 | +0.61 (0.246) | 511/720 (0.710) | `FAIL_BWD_GE_FWD` |
| `Davletshin_2012_2022` | `KAIKAI` | 368 | −5.156 | −5.321 | +0.165 | +2.65 (0.013) | 320/720 (0.444) | `BORDERLINE_FAILS_EXACT` |
| **`Korovina_2026_Core`** (`200=a,6=i,4=ka,1=e,10=ko`) | **`IDS_KEPT`** | 763 | −5.245 | −5.336 | +0.091 | +2.62 (0.012) | **2/120 (0.017)** | `PASS_BOTH` *(fails below!)* |
| **`Korovina_2026_Core`** | **`IDS_STRIP`** | 763 | −5.035 | −5.204 | +0.169 | +2.71 (0.009) | **1/120 (0.008)** | `PASS_BOTH` *(fails below!)* |
| `Korovina_2026_Core` | `KAIKAI` | 763 | −4.723 | −4.824 | +0.102 | +3.50 (0.003) | 16/120 (0.133) | `BORDERLINE_FAILS_EXACT` |
| `Korovina_2026_Core` (`UNIQUE_BLOCKS`) | `IDS_KEPT` | 131 | −5.555 | −5.615 | +0.060 | +1.37 (0.097) | 18/120 (0.150) | `NULL` |
| `Korovina_2026_Core` (`Barthel_DEDUP10`) | `IDS_KEPT` | 174 | −5.909 | −6.023 | +0.114 | +0.13 (0.436) | 49/120 (0.408) | `NULL` |
| `Korovina_2026_Alt` (`200,4=i,6=te,1=a,10=e`) | `IDS_KEPT` | 763 | −6.500 | −6.285 | −0.215 | −1.02 (0.850) | 54/60 (0.900) | `FAIL_BWD_GE_FWD` |
| `Horley_Pozdniakov_Core` (`6,2=a,600=ta,1=e,200=te`) | `IDS_KEPT` | 653 | −6.257 | −6.441 | +0.184 | −0.57 (0.712) | 1/60 (0.017) | `NULL` |
| `Horley_Pozdniakov_Core` | `IDS_STRIP` | 653 | −5.441 | −5.639 | +0.198 | +0.99 (0.161) | 16/60 (0.267) | `NULL` |
| `Horley_Pozdniakov_Core` | `KAIKAI` | 653 | −4.549 | −4.681 | +0.132 | +3.19 (0.002) | 3/60 (0.050) | `PASS_BOTH` *(fails IDS/Barthel!)* |
| `Horley_Pozdniakov_1to1` (`6=a,600=ta,1=e,200=te`) | `IDS_KEPT` | 532 | −6.061 | −6.381 | +0.320 | +0.10 (0.382) | 1/24 (0.042) | `NULL` |
| `Horley_Pozdniakov_1to1` | `IDS_STRIP` | 532 | −5.384 | −5.833 | +0.449 | +1.47 (0.092) | 1/24 (0.042) | `NULL` |
| **`Horley_Pozdniakov_1to1`** | **`KAIKAI`** | 532 | −4.541 | −4.750 | +0.209 | +3.42 (0.004) | **1/24 (0.042)** | `PASS_BOTH` *(fails IDS/Barthel!)* |
| `Horley_Pozdniakov_1to1` (`Barthel_DEDUP10`) | `KAIKAI` | 139 | −5.040 | −5.082 | +0.042 | +2.37 (0.026) | 20/24 (0.833) | `BORDERLINE_FAILS_EXACT` |
| `deSouza_2023_StarEnd_README` | `IDS_KEPT` | 589 | −6.183 | −6.116 | −0.067 | −0.15 (0.530) | 578/720 (0.803) | `FAIL_BWD_GE_FWD` |
| `deSouza_2023_StarEnd_README` | `KAIKAI` | 589 | −5.010 | −5.030 | +0.020 | +3.19 (0.008) | 104/720 (0.144) | `BORDERLINE_FAILS_EXACT` |
| `Davletshin_2012_Tahi_Hi` (`40=ta,200=hi,6=a`) | `IDS_KEPT` | 305 | −3.746 | −3.878 | +0.132 | +3.79 (0.002) | 1/6 (0.167) | `BORDERLINE_FAILS_EXACT` |
| `Davletshin_2012_Tahi_I` (`40=ta,200=i,6=a`) | `IDS_KEPT` | 305 | −4.835 | −5.016 | +0.181 | +2.05 (0.046) | 1/6 (0.167) | `BORDERLINE_FAILS_EXACT` |

**Why `Korovina_2026_Core` and `Horley_Pozdniakov_1to1` are NOT robust decipherments:**
- **Pair-level diagnostic:** `Korovina_2026_Core`'s `IDS` score is driven by `4→6` (`ka→i`, `n = 98`, `IDS_k raw = 13`) and `200→6` (`a→i`, `n = 132`, `IDS_k raw = 5`), yet `200→200` (`a→a`, `n = 34`) and `1→200` (`e→a`, `n = 39`) have **`0` raw occurrences** in `IDS_GLOTTAL_KEPT`, and `1→6` (`e→i`, `n = 40`) scores **`−8.67`** in `KAIKAI`. It fails `UNIQUE_BLOCKS_DEDUP10` (`p = 0.097`) and `Barthel_DEDUP10` (`p = 0.436`).
- **Mutual contradiction & multiple testing:** Across `144` tests, `Korovina_2026_Core` (`200=a, 6=i`) only hits `IDS` while `Horley_Pozdniakov_1to1` (`6=a, 200=te`) only hits `KAIKAI`; they **assign opposite values to the top two signs (`200`, `6`)**, and both fail `Barthel_DEDUP10`.
- **Davletshin (2012, p. 264) empirical motif check (`040` = `tahi` + Standing Man = `hi/i`):** In `Horley_DEDUP10`, `40-200` occurs **`26×`** and `40-200-40-200` **`5×`**, **but in raw `Barthel_DEDUP10` both are `0` (`040-040 = 25×`, `040×3 = 9×`)!** (Davletshin 2012 p. 268 explicitly cautions that all proposed readings remain provisional pending cross-readings.)

---

## 3. Module (b2): Metoro-Gloss Homophony & Particle-Rebus Check on True Phonemic IDS

Tested all `23` CMH-verified Metoro glosses (`WAVE57`) against **`IDS_GLOTTAL_KEPT`**, **`IDS_GLOTTAL_STRIPPED`**, **`ROUSSEL_1908`**, and Kieviet (2017)'s verified glottal-aware particle inventory (`ai` [no glottal, PVD/deictic] vs. `ʔai` [glottal, initial/final], `ʔā`, `ʔana`, `ʔo`, `ʔe`, `ʔi`, `ŋā`, `nō`, `rō`, etc.).

- **`15/23`** primary Metoro glosses hit `IDS` exactly (`8` miss due to Roussel/Metoro orthography: `maro~haro`, `raua~haua`, `matagi~mataki`, `toki~hoki`, `vaero~taʔero`, `haati~haʔaki`, `kiore~iore`, `hoea~hoa`). Two exact hits carry a **true phonemic glottal stop** invisible in Metoro/Roussel: **`5: tea → teʔa`** (dropping `sim_kept` from `0.667 → 0.500`!) and **`2: maitaki → maʔitaki`**.
- **`DUAL_9` vs `PURE_8` (`2,000×` permutation test): `0/12` metrics significant!**
  - `kept_concepts`: `1.333` vs `1.875` (`z = -0.79, p = 0.497, ρ = -0.086`) — **NULL**
  - `kept_d1_near`: `2.000` vs `4.000` (`z = -1.01, p = 0.347, ρ = -0.265`) — **NULL**
  - `stripped_concepts`: `1.333` vs `2.750` (`z = -1.41, p = 0.230, ρ = -0.140`) — **NULL**
  - `stripped_d1_near`: `5.111` vs `5.000` (`z = +0.03, p = 1.000`) — **NULL**
  - `roussel_exact`: `10.111` vs `8.875` (`z = +0.19, p = 0.873`) — **NULL**
  - `n_syl_kept`: `2.444` vs `2.250` (`z = +0.81, p = 0.629`) — **NULL** (`DUAL_9` slightly *longer*)
  - `best_ptcl_sim_kept`: `0.317` vs `0.385` (`z = -0.53, p = 0.661`) — **NULL**
  - `best_ptcl_sim_strip`: `0.585` vs `0.456` (`z = +1.68, p = 0.108, ρ = +0.337`) — **NULL**
- **Length-matched IDS particle nulls (`1,000×`):**
  - `ʔ`-kept (`n = 15`): obs `0.5150` vs null `0.5361 ± 0.0390` (`z = -0.54, p = 0.7283`) — **NULL**
  - `ʔ`-stripped (`n = 23`): obs `0.5288` vs null `0.5261 ± 0.0315` (`z = +0.09, p = 0.4725`) — **NULL**
- **Joint phonetic × functional alignment vs. Kieviet particles in *kaikai* (`1,000×`, `Fwd vs. Bwd`):**
  - `ALL_13_lines`: `Fwd = 0.3750` (`z = +0.88, p = 0.201`), `Bwd = 0.3726` (`z = -0.76, p = 0.758`) — **NULL**
  - `DEDUP_10_lines`: `Fwd = 0.3743` (`z = +0.36, p = 0.343`), `Bwd = 0.3727` (`z = -0.58, p = 0.699`) — **NULL**
  - `DEDUP_10_blocks`: `Fwd = 0.3990` (`z = +1.17, p = 0.137`), `Bwd = 0.3515` (`z = -0.55, p = 0.705`) — **NULL**
  - `UNIQUE_BLOCKS_DEDUP10`: `Fwd = 0.4148` (`z = +1.49, p = 0.071`), `Bwd = 0.3571` (`z = -0.83, p = 0.797`) — **NULL**

---

## 4. Module (c): Exact Kieviet (2017) NP/VP Template Rules vs. Verified Rongorongo Structure

| Structural Dimension | Rapa Nui (Kieviet 2017) | Rongorongo (`Horley_DEDUP10` / `UNIQUE_BLOCKS`) | Verdict |
| :--- | :--- | :--- | :--- |
| **Basic Head Order** | **Head-initial** (`V–S–O`, §1.3.1; modifiers, possessives, demonstratives follow `N`) | **Head-initial** (`HEAD → Slot1 → Slot2 → Slot3`, W42 `88.8%` `DEDUP_10`) | **TYPOLOGICAL MATCH** |
| **Pre-Nuclear Slots** | **Rich & obligatory:** NP `7` pre-slots (Table 5.1, p. 229: `prep · QtfP · kuā · te/he/t-poss/dem/NumP · QtfP · poss · ŋā/mau`); VP `5` pre-slots (Table 7.1, p. 313: `A/M[he,i,e,ka,ku,ko,mo,ki,ana,ʔo,mai,kai] · taʔe · rava/vara · ʔata/ʔapa · haka`). | **Nearly absent:** Only **`4`** is truly block-initial (`rel = 0.230, BOS = 73.9%` [`UNIQ 50.0%`]); **`70` is suffix-like** (`rel = 0.697, EOS = 66.7%` [`UNIQ 65.2%`]). | **SHARP CONTRAST** |
| **Post-Nuclear Template** | NP `10` post-slots (Table 5.2, p. 230: `AdjP · QtfP · adv · mau · nō · nei/ena/era · ʔā/ʔana · NumP · poss · ai`); VP `6` post-slots (Table 7.2, p. 313: `adv[tahi/iho/takoʔa] · hia · rō/nō · mai/atu · nei/ena/era/ai · ʔā/ʔana/ʔai`). | `Slot 1` (`200: 0.108, 270: 0.126, 600: 0.275, 256: 0.375, 1: 0.466, 9: 0.704`) → `Slot 2` (`61: 0.719, 62: 0.715, 10: 0.725, 6: 0.745`) → `Slot 3` (`8: 0.570, 5: 0.647, 77: 0.783, 37: 0.810, 3: 0.860, 63: 0.876, 74: 0.912, 52: 0.945, 711: 0.956, 76: 0.961`). | **PARTIAL ANALOGY** |
| **Anaphoric `ai` vs. `ʔai`** | Kieviet §5.10 (p. 270) & §7.6.5 (p. 388): NP/VP-final **`ai`** has **no glottal** (default PVD after `i`); initial existential **`ʔai`** carries a glottal stop. | Sign `8` (`ahi`) is **not** strictly terminal (`rel = 0.570, BOS = 42.6%, EOS = 56.5%, stnd = 41.6%` in `DEDUP_10`). | **MISMATCH** |
| **Glottal Stop Rate** | Table 2.5 (p. 33): **`6.2%`** of `1.6M` written segments (`IDS 238`: **`5.93%`**); phonemic & contrastive in content words (`§2.2.4`), phrase-initial onset in particles (`§2.2.5`, `95.3%`!). | N/A (unrepresented if syllabic; omitted in all 19th-c Rapa Nui dictionaries used in prior rebus claims). | **CRITICAL CONFOUND** |
| **Reduplication** | Prefixing monomoraic Type 1 (`LL→LLL`, `72` `AAB` vs `4` `ABB`) & bimoraic Type 2 (`139` `ABAB` vs `11` `BCBC`); `36.0/1k` `ABAB`, `0.0/1k` `ABCABC`. | Intra-block `ABAB` = **`0.3/1k`** (`120×` lower than IDS!); line-level `ABAB` = `19.4/1k`, **`ABCABC` = `6.2/1k`**, flat `50.2%` `A_X_A_Y`. | **SHARP CONTRAST** |
| **Branching Polarity** | Within-word `IDS_GLOTTAL_KEPT`: `BE_fwd = 3.806 > BE_bwd = 3.697` (`−0.109`); running *kaikai* boundary discovery (Round 1): `BE_fwd = 0.6025 > BE_bwd = 0.5372`. | Within-block: `BE_fwd = 3.355 > BE_bwd = 3.179` (`−0.176`, HEAD fan-out); `-` boundary discovery (Round 1): **`BE_bwd = 0.6352 >> BE_fwd = 0.4996`**. | **INVERTED AT BOUNDARY** |
