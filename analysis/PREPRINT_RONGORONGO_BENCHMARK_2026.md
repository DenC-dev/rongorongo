# Breaking Symmetry, Mapping Grammar, and Quantifying the Identifiability Ceiling in Rongorongo: A Falsification-First Computational Benchmark

**Repository:** `DenC-dev/rongorongo` (`main`)  
**Date:** December 31, 2026 (Revised Post–Round 1 Swarm Audit)  
**Target Venues:** arXiv (`cs.CL`) · *LT4HALA @ LREC* · *Cryptologia* · *Rapa Nui Journal*  
**Reproducible Artifacts:** `scripts/*.py` (zero-dependency Python stdlib) · `data/*.csv` (`100` tables) · `analysis/*.md` (`56` technical reports)

---

## Abstract

Computational decipherment studies of the undeciphered **Rongorongo** script of Rapa Nui frequently report high statistical significance for proposed phonetic grids or neural solvers without testing copy deduplication, unique block types, transcription sensitivity, position-preserving nulls, or whether identical scores arise when the script is read **backwards**. We present a reproducible, falsification-first benchmark spanning **CEIPP** (`23/26` parsed tablets; `14,821` atomic Barthel codes), **Horley (2021) / `rongopy`** (`13` tablets; **`DEDUP_10`** dropping parallel copies `K, P, Q`: `10` independent tablets, `6,658` blocks, `10,209` atomic signs), independent **CEIPP/Spaelti XMLs** (`A–F`), **`12,366,954` syllables** across seven 19th-century Polynesian languages, **Old Rapa Nui *kaikai* chants** (`603` lines, `2,508` words), **Roussel (1908)** (`3,458` entries), **477 Barthel sign drawings**, and **82 aligned lines** of Metoro Tau'a Ure's 1874 chants. Every structural and phonetic claim is subjected to `DEDUP_10`, `UNIQUE_TYPES`, graphic-class stratification (`GEO→GEO` vs. `FIG→GEO`), held-out cross-tablet validation, `Fwd vs. Bwd` directionality, and `500–5,000×` Monte Carlo permutation nulls.

Our audited benchmark establishes **six core conclusions**:

1. **Logosyllabic Scale (Not a Pure CV Syllabary):** Comparing Rongorongo against Old Rapa Nui *kaikai* chants resolves prior entropy/reduplication ambiguity: **`RR_blocks_DEDUP_10`** (`H2/H1 = 0.446, β = 0.696, TTR@1k = 0.351`) tracks *kaikai* **words** (`0.337, 0.634, 0.365`), while **Horley atomic signs** (`V = 125, ABAB = 19.39/1k`) sit *between* *kaikai* syllables (`V = 49, 40.12/1k`) and words (`5.58–6.78/1k`). Pure 45–52-sign CV syllabaries over-compress CEIPP entropy ($H_1 = 3.040$ vs. PEP `4.909` bits), intersecting PEP at **`K ≈ 90–120`**.
2. **Bigram Identifiability Wall & Falsification of External Phonetic Grids:** Prior published keys (Davletshin 2022 Core 7 $z=+1.17, p=0.1229$; Extended/Rebus/Freq-Rank scoring higher **`BWD`**) and unconstrained 12-restart Simulated Annealing (`Fwd = −3.2524` vs. `Bwd = −3.2417`, gap `−0.0107`) fail directional asymmetry. Independently auditing **three public GitHub phonetic keys** (`Alba-Research` 48-sign grid, `kmasterfleek` 48-sign key, `rongorongo-lab` 49-sign key) falsifies all three (`Alba-Research` suffers direct circular dictionary leakage, `20/48` vowel-heavy mappings, and `KAIKAI len≥4 Fwd 1.60% < Bwd 2.73%`; CV alternation `49.27%, p = 0.327`).
3. **Metoro (1874) Pictorial Lock — Rebus Claims Falsified:** Across 82 aligned lines of `A, B, C, E`, Metoro's phrase counts correlate with CEIPP glyph groups ($r = +0.7658, p = 5.25 \times 10^{-17}$), indicating **pictorial/iconic correspondence only**. All claims that Metoro-glossed signs encode Rapa Nui grammatical particles by phonetic rebus (`8: ahi→ai`, `5: hau→hau`, `3: maro`, `6: rima`) **fail all four structural nulls** (length-matched phonetic similarity `exact = 0/23, p = 1.000`; functional-slot alignment `BWD > FWD`; Roussel homophony `0/12` significant; token-level semantic entropy null).
4. **Unsupervised Cross-Validated Slot Grammar & `GEO→FIG` Resolution:** A zero-hardcoding Bradley–Terry ranker under **5-fold cross-tablet CV** predicts held-out compound order at **`80.9%` (`568/702`, `z = +15.77, emp_p = 0.002`)**, `DIFF_RAW` at **`79.2%`**, unique types at **`78.6%`**, and **strictly unseen block types at `76.2%` (`337/442`)** (`ρ = 0.9285` fold stability; `ρ = 0.8867` vs. hardcoded Wave 54), discovering two overlooked outer signs (**`37`**, **`77`**). Out-of-sample **Tablet `D`** scores **`26/29 = 89.7%` (`z = +3.96, emp_p = 0.001`)**, statistically indistinguishable from the other 9 independent tablets (`80.9%`, Fisher `p = 0.332`) despite `94.4%` unseen `L ≥ 3` blocks. The apparent Wave 54 **`GEO→FIG` reversal (`44.4%` `DEDUP_10`) is completely solved**: `8/8` `OK` pairs are `6/10 → 711` (a pure Slot-3 outer suffix misbucketed as `FIG`), `6/10` violations are `SAME_RAW` Horley bilateral-arm circumfixes (`X.FIG.X`), and copy tablet `P` drove `10/22` (`45.5%`) of `ALL_13` violations.
5. **Key Refinements — Single-Slot Competition, Sign `70`, & Inverted Branching Polarity:** Under a **position-preserving null**, Wave 58 Slot-3 "mutual exclusion" (`99.13%` `DEDUP_10`, `5/572`) reflects **pure single-slot positional competition**, *not* an extra semantic taboo (`pos_E = 2.64, O/E = 1.894, p = 0.964`). Sign **`70`** behaves as a **suffix (`rel_pos = 0.697, EOS = 0.667`)**, not an opener (only **`4`** is truly block-initial, `BOS = 0.739`). Kober/Ventris flanking minimal pairs (`L [X] R`) are **`~3×` *fewer* than random** (`25` vs. `73.05 ± 9.13, z = −5.26`). Crucially, unsupervised **Harris boundary discovery** recovers Barthel `-` dashes on **`10/10` held-out LOTO tablets** (`−PMI = 0.5884, z = +15.1, circ_z = +14.4`) — **with inverted branching polarity** vs. spoken Rapa Nui (**RR `BE_bwd = 0.6352 >> BE_fwd = 0.4996`** vs. *kaikai* **`BE_fwd = 0.6025 > BE_bwd = 0.5372`**).
6. **Cross-Encoding Robustness & Corpus Hygiene:** `W42`, `W58`, and `W60` survive removing Horley merges (`Barthel_Raw_Base` `85.8% / 99.19% / z = +26.20`) and switching to independent `phspaelti` XMLs (`85.2% / 99.20% / z = +5.67`). Stripping ligature dots (`.`) in `rongopy_simple` collapses `W42` to **`57.3%`**, proving **ligature boundaries are load-bearing**. Two transcription traps are documented: `phspaelti` reverses `Aa7`'s colon-stacked `025a.009:005j` as `025a.005j.009` (`24×`, explaining `A–E` `W54` dropping to `35.8%` raw vs. `65.5%` excl. `5↔9`), and `rongopy C.csv` omits `040-390.041` between `Ca7–Ca8` (23 vs. 26 crescents).

---

## 1. Introduction & Falsification Principles

Despite over 160 years of scholarship since Eyraud (1864) and Jaussen's 1874 sessions with Metoro Tau'a Ure, Rongorongo remains undeciphered. Modern computational studies face five recurring failure modes: (i) pooling duplicate parallel copies (`K, P, Q`), (ii) reporting token-level binomial p-values on repeated stock formulas, (iii) omitting a **`Fwd vs. Bwd`** reading-direction control, (iv) evaluating phonetic grids against unstratified nulls or leaked dictionaries, and (v) conflating transcription conventions (figure-before-appendage, vertical colon stacks, Horley bilateral circumfixes) with linguistic syntax.

This benchmark enforces five mandatory rules:
1. **Independent Copy Deduplication:** Report **`DEDUP_10`** (dropping `K, P, Q`) and **`UNIQUE_TYPES_DEDUP_10`** alongside `ALL_13`.
2. **Directional & Multiplicity-Preserving Nulls:** Require `Fwd > Bwd` and `500–5,000×` permutation nulls preserving sign-class/multiplicity or exact slot positions.
3. **Out-of-Sample Cross-Validation:** Evaluate slot ordering, boundary detection, and Tablet `D` uniformity strictly on held-out tablets (`5-fold CV` and `10-tablet LOTO`).
4. **Encoding Sensitivity:** Verify structural laws across Horley (2021), unmerged raw Barthel, independent `phspaelti` CEIPP XMLs, and flattened ligature-stripped streams.
5. **Pictorial–Phonetic Separation:** Never treat Metoro's 1874 concrete glosses as proven phonetic or rebus values.

---

## 2. Corpora & Experimental Protocol

| Corpus / Resource | Scope | Role & Known Hygiene Notes |
| :--- | :--- | :--- |
| **Horley (2021) / `rongopy`** | `13` tablets (`A–S`, no `I/T`): `ALL_13` (`8,626` blocks, `13,260` atoms); **`DEDUP_10`** (`6,658` blocks, `10,209` atoms, `697` `L≥3`, `464` uniq `L≥3`) | Primary ligature-preserving benchmark. Known traps caught: `C.csv` omits `040-390.041` (`Ca7–Ca8`); `D.csv Da8` has lacuna `(10-20)!*` (stripped cleanly). |
| **CEIPP (26 objects)** | `23/26` parsed (`283` lines, `10,998` groups, `14,821` atomic Barthel codes) | Pan-Polynesian SA falsification, Metoro 82-line alignment, CV clustering, scribal confusion matrix, Santiago Staff `I` tests. |
| **`phspaelti/RR-corpus` XMLs** | `6` independent tablets (`A–F`, `3,924` blocks, `5,279` atoms) | Independent ligature-preserving check; preserves `040-390.041` in `C.xml`; reverses `Aa7` `025a.009:005j` as `025a.005j.009` (`24×`). |
| **Pan-Polynesian LM** | `12,366,954` syllables across Rapa Nui + 6 19th-c. Bibles (`Māori, Rarotongan, Tahitian, Hawaiian, Samoan, Tongan`) | Unified 50-`(C)V` PEP space (`H_1 = 4.909, H_{2|1} = 4.512` bits) for bigram identifiability & SA falsification. |
| **Old Rapa Nui *kaikai* chants** | `603` lines, `2,508` words, `4,985` syllables (dedup `491` lines / `2,054` words) | Genre-matched positive control for reduplication, Harris boundary discovery, and particle slot alignment. |
| **Roussel (1908) lexicon** | `3,458` entries (`2,499` unique filtered tokens) | Phonetic, homophony/collision, and edit-distance null controls (orthography variants `heenua/hati/meitaki/hoe` checked). |
| **Barthel visual catalog & Metoro (1874)** | `477` sign bitmaps (`10,731` pairs); `82` aligned lines (`A, B, C, E`) | Visual-vs.-distributional clustering and pictorial alignment only. |

---

## 3. Verified Quantitative Results

### 3.1 Typology, Reduplication & Inventory Scale

Comparing Rongorongo at **both** block and atomic granularities against genre-matched Old Rapa Nui *kaikai* chants resolves prior CEIPP prose comparisons (`ABAB = 14.84/1k` vs. Bible `0.31–2.62` words / `9.72–22.73` syllables):

| Corpus | `N` | `V` | Heaps `β` | `H_1` | `H_2` | `H_2/H_1` | `AA/1k` | `ABAB/1k` | `TTR@1k` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`RR_blocks_DEDUP_10`** | `6,658` | `1,361` | `0.696` | `8.370` | `3.729` | **`0.446`** | `40.40–41.60` | `11.11` | **`0.351`** |
| **`Kaikai_words`** | `2,508` | `573` | `0.634` | `7.703` | `2.598` | **`0.337`** | `8.37–11.56` | `5.58–6.78` | **`0.365`** |
| **`RR_atoms_DEDUP_10` (Horley)** | `10,209` | `125` | `0.134` | `5.941` | `4.880` | **`0.821`** | `43.00–44.47` | **`19.39–19.59`** | `0.094` |
| **`Kaikai_syls`** | `4,985` | `49` | `0.078` | `5.057` | `4.231` | **`0.837`** | `34.10–39.32` | **`38.31–40.12`** | `0.047` |

- **Compound blocks** align with **word-level** Old Rapa Nui (`TTR@1k = 0.351` vs. `0.365`), while **Horley atoms** (`V = 125`) sit *between* syllables and words — incompatible with a pure ~45–50-sign CV syllabary.
- **CEIPP hierarchical sweep (`K = 294 → 40`):** Unmerged (`K=294`, $H_1=7.239$), `K=120` ($5.689$), `K=90` ($4.178$), `K=52` ($3.040$, over-compressed vs. PEP `4.909`).
- **Parallelism symmetry contrast:** *Kaikai* words are strongly **prefix-anchored** (`68.7%` `A_X_A_Y`, `p = 0.00026`), *kaikai* syllables suffix-anchored (`40.4%`), whereas Rongorongo is **flat symmetric** (`49.9%` blocks / `50.5%` atoms).

### 3.2 Bigram Identifiability Wall & External Phonetic Grids Falsified

- **CEIPP / 12.37M PEP LM:** Davletshin (2022) Core 7 ($z = +1.17, p = 0.1229$); Extended ($z=+2.88$, **`BWD!`**); Acrophonic Rebus ($z=+1.77$, **`BWD!`**); Frequency-Rank Top-25 ($z=+5.67$, **`BWD!`**).
- **Simulated Annealing (`80/20` held-out):** Unconstrained 12-restart SA (`960k` states) gives `Fwd = −3.2524` vs. `Bwd = −3.2417` (**gap `−0.0107` nats/bigram**, consensus `35.3%`). Structural syntax constraints flip the gap positive (`+0.0224`, consensus `42.0%`), demonstrating that structural priors — not unconstrained bigram search — are required to break Polynesian transition symmetry.
- **Independent Audit of 3 Public External Phonetic Grids (`500×` nulls, `DEDUP_10`, `Fwd vs. Bwd`):**

| External Key | Audit Findings & Clean `DEDUP_10` Control | Verdict |
| :--- | :--- | :---: |
| **`Alba-Research`** (`48`-sign grid) | **6 flaws:** circular leakage (`corpus_derived_vocab.txt`: `71` `ALL_13` / `48` `DEDUP_10` hits), single-vowel injection (`321` hits), `20/48` signs → 5 vowels (`a×9, u×5`), broken null, no `Fwd/Bwd`, `1e-10` Fisher floor. Clean `DEDUP_10`: `ROUSSEL len≥4` Null A `p = 0.341` / Null B `p = 0.070`; `KAIKAI len≥4` **`Fwd 1.60% < Bwd 2.73%`** (bigrams `4/657 < 6/657`); CV alternation **`49.27%` (`ALL_13`, `p = 0.327`, `V→V = 59.3%`)**. | **FALSIFIED** |
| **`kmasterfleek`** (`48`-sign key) | `ROUSSEL` **`Fwd 26.47% < Bwd 26.62%`** (`p = 0.275`), `len≥4` `7.53% < 7.65%`; `KAIKAI` **`Fwd 23.76% < Bwd 24.66%`** (bigrams `1/945 < 5/945`). | **NULL** |
| **`rongorongo-lab`** (`49`-sign key) | `ROUSSEL` TOK `p = 0.184`; `len≥4` **`4.89%` vs. `6.20%` null (`p = 0.774`)**; `KAIKAI` bigrams `8/1162 < 9/1162` (matches author's own caution). | **NULL** |

### 3.3 Audited Pre-Phonetic Morphosyntax, Cross-Validated Slots & `GEO→FIG` Fix

| Structural Claim | `ALL_13` | `DEDUP_10` | `UNIQUE_TYPES` | Held-Out CV / Key Control | Verdict |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **W42 `HEAD→SUFF` (inside `.`)** | `88.8%` | **`88.8%`** (`983/124`) | **`82.1%`** (`335/73`) | Pure `DIFF_RAW GEO→GEO`: **`82.4%`** (`164/199, p = 3.7e-21`) / `66.2%` uniq (`p = 0.0086`); across `-`: `9.8%` | **SURVIVES** |
| **W54 4-slot order (hardcoded)** | `90.0%` | **`90.7%`** (`359/37`) | **`85.5%`** (`194/33`) | `6→3` (`11:0`), `10→3` (`11:0`), `6→74` (`9:0`) survive; **`1→3` (`4:1, p=0.375`) & `9→5` (`4:0, p=0.125`) formula-inflated** | **SURVIVES** *(pair caveat)* |
| **Unsupervised Bradley–Terry slots** | — | — | **`78.6%`** (`423/538`) | **5-fold CV:** **`80.9%`** (`568/702, z = +15.77, p = 0.002`), `DIFF_RAW` `79.2%`, **strictly unseen `76.2%` (`337/442`)**; fold `ρ = 0.9285`; vs W54 `ρ = 0.8867 (p = 1e-6)`; new outer **`37` (`+3.868`)**, **`77` (`+1.675`)** | **SURVIVES (true OOS ≈ 79–82%)** |
| **`GEO→FIG` reversal** | `38.9%` (`14/36`) | **`44.4%`** (`8/18`) | `37.5%` (`6/16`) | **`8/8` (`14/14` `ALL_13`) OK = `6/10→711`** (Slot-3 suffix misbucketed as FIG); **`6/10` viol = `SAME_RAW` Horley circumfixes**; `4/10` `DIFF_RAW` (0 involve `600`); copy **`P` = `10/22` (`45.5%`)** of `ALL_13` viols | **SOLVED** |
| **W56 Tablet `D` uniformity** | — | `90.7%` W42 | `89.3%` unseen BT | **Out-of-sample BT CV on `D`:** **`26/29 = 89.7%` (`z = +3.96, p = 0.001`)** vs `OTHER_9` `80.9%` (Fisher **`p = 0.332`**), `94.4%` unseen `L≥3`, `JSD = 0.1474` *(old-wood caveat open)* | **SURVIVES** |
| **W58 Slot-3 mutual exclusion** | `99.33%` | **`99.13%`** (`5/572`) | `98.11%` (`5/265`) | Free null `E = 19.04`, **BUT position-preserving null `pos_E = 2.64, O/E = 1.894, p = 0.964`** (disc. top-6 `99.60%`, `pos_E = 1.51, p = 0.824`) | **REFINED** *(slot competition, no extra taboo)* |
| **W58 `d=1/d=2` concord** | `+9.59 / +7.19` | **`+9.57 / +6.87`** | — | Survives for `3, 10, 6 (d2 +4.72), 40, 9, 63` across ligature encodings | **SURVIVES** |
| **W59 Recto vs. Verso** | `χ²=10.03, p=0.040` | `χ²=8.73, p=0.0683` | — | Borderline n.s. after dropping `K, P, Q` | **WEAKENS** |
| **W60 Cross-family 3-block echoes** | `131` (`z=+29.01`) | **`92`** (`z=+25.76`) | — | Survives `Barthel_Raw_Base` (`81, z=+26.20`) & `phspaelti` (`11, z=+5.67`); top: `E↔H:9, H↔R:9, A↔H:8, B↔G:8` | **SURVIVES** |
| **Kober flanking pairs (`L [X] R`)** | — | **`25`** (`1` `S3↔S3`) | — | Null `73.05 ± 9.13` (**`z = −5.26, p = 1.0`**) — **~3× fewer swaps than random** (lexicalized stems); single cross-fam `S3↔S3`: `G-N Gr5:20|Na3:2 381.1.3↔381.1.52` | **FALSIFIED** *(no excess)* |
| **Block openers (`4` vs. `70`)** | — | `4`: `BOS=0.739` | — | **`70` is suffix-like (`rel_pos=0.697, EOS=0.667, BOS=0.273`)**; only **`4`** is truly block-initial (`rel_pos=0.230`) | **CORRECTED** |
| **Edge asymmetry (`H_EOS−H_BOS`)** | `+0.081` | `+0.132` (`p=0.006`) | `+0.070` (`p=0.234`) | Much weaker than `Kaikai` (`+1.923, z=+14.53`); line-level cosine flips (`−0.943`) | **MIXED / WEAK** |

**Figure-class split (`DEDUP_10`):** **`200`** is strongly head-locked (`71%` head, `45%` sub-compound head after `DIFF_RAW GEO`), **`600`** is a free noun/terminal modifier (`40%` standalone, `91%` terminal after `DIFF_RAW GEO`, `0` W54 violations), **`256`** is genuinely dual-class (`37%` stnd / `30%` head / `32%` tail), and **`711`** is a pure Slot-3 outer suffix (`89%` tail, `97%` terminal after `DIFF_RAW GEO`). Following `rochal/rongorongo` ("Structure Without Reading"), note that **free-standing strokes fail affix selectivity**, `14%` (`60/426`) of aligned attachment tokens vary fused-vs.-free across copies, and Kober `010` vs. `076` (CEIPP `n=652`, Fisher OR `15.71×, p = 3.67e-24`; detached `010 = 0` vs. `076 = 14/11`) confirms `010` is strictly bound while `076` is a dual-function delimiter/animate-fusing staff.

### 3.4 Harris Unsupervised Boundary Polarity Inversion

On dash-stripped Horley atomic streams (`DEDUP_10`, `10,030` adjacent pairs, `64.6%` true Barthel `-` breaks) under **10-tablet LOTO CV**, unsupervised detectors recover Barthel's carved compound boundaries on **10/10 held-out tablets** (`−PMI`: `0.5557–0.6565`) and **all 4 graphic strata** (`FIG-FIG −PMI = 0.6522`, `FIG-GEO = 0.5973`, **`GEO-GEO = 0.5522, BE_bwd = 0.6148`**, `GEO-FIG = 0.5252`):

| Corpus & CV Scheme | `−PMI` AUC | `BE_bwd_k1` AUC | `BE_fwd_k1` AUC | `BE_comb_k1` AUC | Branching Polarity |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`Rongorongo DEDUP_10` (10-tab LOTO)** | **`0.5884`** (`z=+15.1, circ_z=+14.4`) | **`0.6352`** (`z=+22.9`) | `0.4996` (`z=+1.0`) | **`0.5822`** (`z=+15.6`) | **Backward-branching (`BE_bwd >> BE_fwd`)** |
| **`Old Rapa Nui kaikai` (5-fold syl→word)** | **`0.6611`** | `0.5372` | **`0.6025`** | **`0.6014`** | **Forward-branching (`BE_fwd > BE_bwd`)** |

This polarity inversion is a striking empirical constraint: whatever linguistic or graphic unit Barthel `-` dashes delimit, its left-versus-right transition predictability is **opposite** in direction to spoken Old Rapa Nui syllable-to-word transitions.

### 3.5 Metoro (1874) Pictorial Alignment & Rebus / Particle Null Falsification

Across 82 aligned lines of `A, B, C, E`, Metoro's phrase counts track CEIPP glyph-group counts ($r = +0.7658, p = 5.25 \times 10^{-17}$, `0.91` groups/phrase; top-20 pictorial word mean $r = 0.8004$ vs. `0.5102` null, $z = +9.63, p = 0.0020$). However, testing **all 23 CMH-verified Metoro glosses** against **38 Old Rapa Nui grammatical particles** refutes phonetic rebus claims (`8: ahi→ai`, `5: hau→hau`, `3: maro`, `6: rima`):

- **Phonetic similarity (`2,000` shuffles):** `ALL_23` vs. length-matched Roussel null: **`exact = 0/23` (`p = 1.000`)**, `hdrop = 1/23` (`p = 0.740`), `mean_lev = 0.523` vs. `0.508` (`z = +0.59, p = 0.276`). Dropping `8` & `5`'s *secondary* gloss `hau` collapses `DUAL_9` (`exact = 0, hdrop = 0, mean_poly z = −0.45, mean_lev z = +1.17, p = 0.112`).
- **Functional-slot alignment (`Fwd` vs. `Bwd` vs. *kaikai*):** Joint `FWD` is null across all 6 configurations (`DEDUP_10 DUAL_9 z = +0.27, p = 0.389`; `SLOT3_6 z = +1.17, p = 0.125`). **`BWD` beats `FWD`** (`DEDUP_10 BWD DUAL_9 z = +1.75, p = 0.047`; `SLOT3_6 z = +2.08, p = 0.024`). Real *kaikai* fits worse than within-line shuffled *kaikai* (`z = −2.28, p = 0.988`). Spotlights: `5 (hau)` `cos(F,F) = −0.238`, supp. `6 (rima)` `cos(F,F) = −0.510`, `8 (ahi)` `cos(B,F) = +0.816 > cos(F,F) = +0.781`.
- **Roussel (1908) homophony / collision rate (`DUAL_9` vs. `PURE_8`):** **`0/12` metrics significant** (`exact` `8.56` vs. `7.38, p = 0.827`; `char_len` `4.33` vs. `3.88`, actually longer, `p = 0.457`; `≤2 syl` `55.6%` vs. `75.0%, p = 0.630`).
- **Head-class semantic entropy (frequency-matched rarefaction):** Token-level `DEDUP_10` is **null / opposite** (`H_c3_z = −1.73` vs. ctrl `−0.68, p = 0.281`; `H_head_z = −2.46, p = 0.260`). Signs `1` (`−7.45`), `63` (`−3.68`), `8` (`−2.87`), `5` (`−1.69`), `6` (`−3.87`) are *more* domain-constrained than random; only `3` (`H_cent_z = +2.67`) and `76` (`+2.46`) exceed random spread. At `UNIQUE_DEDUP_10`, `H_c3/H_cent/H_head` remain null (`p = 0.156–0.418`), while `rare@25` edges higher (`20.08` vs. `18.64, p = 0.033`, ctrl `69` reused `4×`).

### 3.6 Cross-Encoding Sensitivity (Ligature Dots Are Load-Bearing)

| Encoding | Tabs | Blocks / Atoms / `L≥3` | W42 `IN` (`DEDUP` / `UNIQ`) | W42 `ACROSS` | W54 Monotonic | W58 Excl.* | W60 3-Block (`z, p`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Horley_2021`** | `10` | `6,656 / 10,207 / 697` | **`88.8%` / `82.1%`** | `9.8%` | **`90.7%`** | `99.13%` | `92` (`+23.70, 0.002`) |
| **`Barthel_Raw_Base`** | `10` | `6,678 / 8,983 / 292` | **`85.8%` / `80.6%`** | `19.5%` | **`91.7%`** | `99.19%` | `81` (`+26.20, 0.002`) |
| **`phspaelti_RR_corpus`** | `6` (`A–F`) | `3,924 / 5,279 / 165` | **`85.2%` / `81.1%`** | `24.5%` | `35.8%`† (`65.5%` excl `5↔9`) | `99.20%` | `11` (`+5.67, 0.002`) |
| **`rongopy_simple`** | `10` | `11,219 / 11,219 / 0` | **`57.3%`** (adj flat) | N/A | N/A (no `.`) | N/A (no `.`) | `3,282` (`+9.36, 0.002`) |

*\*W58 reflects single-slot competition (fails position-preserving null `p = 0.964`). †`phspaelti A.xml` writes Tahua `Aa07`'s colon-stacked `025a.009:005j` as `025a.005j.009` (`24×`); excluding `5↔9`, `A–E` W54 is `91.2%` Horley, `76.9%` (`p = 0.0094`) raw Barthel, `65.5%` (`p = 0.136`) `phspaelti`.*

### 3.7 Paleography, Stemmatology, Staff & Mamari Calendar Scan

- **Barthel CV + Distributional (`477` drawings, `10,731` pairs):** Global $r = +0.0564$ (`25` allograph candidates, `97` homoglyphs, `16` suppletive twins led by `040↔041`); Wave 61 126-dim descriptor on 49 glyphs: pure CV `AUROC = 0.5818`, Joint `0.4882`.
- **145-Block Scribal Confusion & Stemmatology:** `57` unique non-`000` substitution pairs (`69` events); `H/P/Q` (`(H==Q)!=P = 50.6%, p = 0.00083`); `G–K` `97.1%` identity.
- **Santiago Staff (`I`):** Linear father→son chaining refuted (`1.22%` vs. `0.94%` null, $p = 0.3127$); local overlap significant (`22.76%` vs. `18.99%, p = 0.0110`). Per `rochal`, patronymic chaining (`X.76 200 X`) hits `29%` on `Gv` vs. only `4%` (`p = 0.249`) on Staff `I`.
- **Mamari Calendar (`Ca06–Ca09`) & 10-Tablet Scan:** `rongopy C.csv` **omits `040-390.041`** between `Ca7–Ca8` (23 vs. 26 crescents). `phspaelti C.xml` reproduces Rule C **`[3,6,4,4,5,3,5] = 30` nights**, which satisfies Rochal's Kokore-framing rule at `offset = 1` (`p = 0.0071`) — **and also frames `14 of 17` East Polynesian calendars with `≥4`-night runs**, reconciling Rochal with Frostbyrne's exact 7-boundary overlap panel (`RPN` rank `33.0/48, p_panel = 0.895`; 6-gap `28.25/48, p = 0.707`). Across the other 9 independent `DEDUP_10` tablets, **no second lunar calendar** appears under BH-FDR (`REGULAR_CV = 0, TALLY_RUN = 0`; MC floor `n = 500`), only localized motifs (`B Br3 330`, `H Hv10–11 40–43`, `R Rb4 700f×4`, `A Aa1 440×4`).

---

## 4. Limitations & Next Steps

1. **Pre-contact antiquity remains open:** Tablet `D`'s grammatical uniformity (`89.7%` OOS BT) does not exclude old-wood driftwood reuse.
2. **Primary sources still needed via FSU SSO / ILL:** Wieczorek (2025, *Waka Kuaka* 134(3)), de Souza (2025, *DSH* 40(4)), Valério, Lastilla & Ravanelli (2022, Tablet C 3D), Davletshin (2012, *JPS* 121(3)), Horley (2021), Barthel (1958), Fischer (1997), Fuentes (1960), and Englert (1948/1978/1980) — itemized in [`docs/FSU_LIBRARY_ACQUISITION_QUEUE.md`](../docs/FSU_LIBRARY_ACQUISITION_QUEUE.md).
3. **3D-RTI & Physical Layout:** High-resolution 3D scans are needed to resolve Barthel homoglyphs, vertical colon-stack reading order (`Aa7`), and remaining `4` `DIFF_RAW` `GEO→FIG` embedded compounds.
4. **Expanded Corpus & Phonemic Rapa Nui:** Ongoing Round 2 audits extend these tests to 25 tablets (incl. `I, T, M, O, V, U`), IDS Rapa Nui 238 (`1,319` phonemic entries), and Kieviet (2017).

## 5. Reproducibility

All Round 1 swarm scripts are pure Python stdlib (zero external packages) and deterministically reproducible from `scripts/`:
- `scripts/geo_fig_and_slot_audit.py`
- `scripts/metoro_particle_rebus_null.py`
- `scripts/external_claims_and_encoding_audit.py`
- `scripts/morphosyntactic_breakthrough_tests.py`
- `scripts/rerun_waves_dedup_audit.py`
