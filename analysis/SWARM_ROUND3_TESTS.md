# Round 3 Decisive Missing Controls Report

**Worker:** `final-controls` (Round 3 Swarm)  
**Script:** [round3_decisive_controls.py](file:///Users/denniscrowley/.gemini/antigravity/scratch/rongorongo/scripts/round3_decisive_controls.py) (pure Python stdlib, `SEED=20270101`, `500×` within-line permutation nulls, `500×` line-level bootstrap CIs, `5` seeds per synthetic language)  
**Outputs:** [SWARM_ROUND3_TESTS.csv](file:///Users/denniscrowley/.gemini/antigravity/scratch/rongorongo/data/SWARM_ROUND3_TESTS.csv) (69 rows), [SWARM_SIGN_ROLE_ATLAS.csv](file:///Users/denniscrowley/.gemini/antigravity/scratch/rongorongo/data/SWARM_SIGN_ROLE_ATLAS.csv) (40 rows), [SWARM_ROUND3_SUMMARY.json](file:///Users/denniscrowley/.gemini/antigravity/scratch/rongorongo/data/SWARM_ROUND3_SUMMARY.json)

> [!IMPORTANT]
> **Headline Verdict (Brutally Honest):**
> 1. **Branching-Entropy Polarity (`BE_bwd >> BE_fwd`) IS solved — with a major encoding-dependence correction:** In controlled synthetic languages matched to Rongorongo's exact block-length histogram, **`BE_bwd >> BE_fwd` is a dead-on signature of suffixing / head-initial compounds** (`+0.1240` closed suffix, `+0.2112` open head-initial vs `−0.1291` closed prefix, `−0.1838` open head-final, `−0.0007` random). However, on real Rongorongo **`DEDUP_10`**, both `BE_bwd >> BE_fwd` (`+0.1356`) and `−PMI` (`0.5881`) **collapse & invert without Horley's composite decomposition + allograph merges**: unmerged `Barthel_Raw_Base` gives **`Δ = −0.0682, −PMI = 0.4997`**, and independent `phspaelti A–F` gives **`Δ = −0.0610, −PMI = 0.4597`** (independently confirming `#25` on 25 tablets!). **Do NOT claim Harris `−PMI`/`BE_bwd` is encoding-independent.**
> 2. **Glottal-stop omission (`ʔ`) distorts Rapa Nui polarity by `−0.043` to `−0.070`:** Across **every** IDS Rapa Nui 238 split, stripping `ʔ` shifts `Δ(BE_bwd − BE_fwd)` negative toward artificial prefix/forward polarity (`phrase`: `+0.0067 → −0.0637`, matching `ʔ`-less *kaikai* syllables `−0.0667`!).
> 3. **Fixed-Mamari `DEDUP_10` sanity check:** Splicing `rongopy C.csv`'s omitted `040-040-040-390.041-` at `Ca8` start restores Mamari's exact `8` markers and `26+2 = 28` crescents while changing **zero** headline `DEDUP_10` verdicts (`W42 89.8%`, `W54 90.66%`, `BT 5-fold CV 80.23%`, `W58 excl 99.13% / pos-null p=0.6846`, `W60 92`, `Top-40` identical set).
> 4. **Unified Top-40 Sign Role Atlas:** Cleanly separates `3` head-openers, `5` outer suffixes (`76, 52, 74, 3, 63`), `6` inner/medial suffixes (`6, 10, 61, 62, 9, 69`), `11` standalone-heavy signs (incl. `70`, `40`, `280`), `5` dual head/tail signs, `3` standalone/head, `7` mixed, and reveals sharp class-locking (`660`: `75.0%` after FAUNA = `6.29×`; `607`: `59.1%` = `4.96×`; `381`: `96.6%` after GEO).

---

## 1. Branching-Entropy Polarity (`BE_fwd` vs `BE_bwd`) — Multi-Corpus & Synthetic Controls

### Methodology Note
All evaluations use exact held-out cross-validation (LOTO across tablets for Rongorongo; 5-fold across lines/entries/chants for *kaikai* and IDS Rapa Nui 238) on delimiter-stripped streams (`y=1` at block/word/line boundary, `y=0` inside). We report ROC-AUC for `BE_fwd_k1` (`H(next|t_i)`), `BE_bwd_k1` (`H(prev|t_{i+1})`), `Δ = BE_bwd_k1 − BE_fwd_k1`, 500× line-level bootstrap `z`, and smoothed `−PMI`. A bug in an initial draft of `map_horley` (failing to split space-separated `horley_encoding.py` decompositions like `'12': '21 11'`) was caught immediately against Round 1's `n_pairs=10,030` reference and fixed (`DEDUP_10_ORIG = 10,029` pairs, exact match minus the `Da8` lacuna marker).

### A. Rongorongo Corpora & Controls

| Dataset | CV | `n_pairs` | `bnd%` | `BE_fwd` | `BE_bwd` | `Δ (bwd−fwd)` | `boot z` | `−PMI` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `RR_Horley_ALL13` | LOTO 13 | 13,030 | 64.4% | 0.5073 | **0.6545** | **+0.1472** | +17.10 | 0.5927 |
| `RR_Horley_DEDUP10_ORIG` | LOTO 10 | 10,029 | 64.6% | 0.4996 | **0.6351** | **+0.1355** | +13.09 | 0.5884 |
| `RR_Horley_DEDUP10_FIXED_C` | LOTO 10 | 10,034 | 64.6% | 0.4994 | **0.6350** | **+0.1356** | +13.01 | 0.5881 |
| `RR_Horley_DEDUP10_FIXED_C_REV` *(sanity)* | LOTO 10 | 10,034 | 64.6% | **0.6350** | 0.4994 | **−0.1356** | −13.01 | 0.5881 |
| `RR_Horley_DEDUP10_SHUF_IN_BLOCK` | LOTO 10 | 10,034 | 64.6% | 0.4527 | 0.4518 | −0.0009 | −0.12 | 0.5452 |
| `RR_Horley_DEDUP10_UNIQUE_BLOCKS` | 5-fold | 3,134 | 42.2% | 0.4668 | 0.4743 | +0.0075 | +0.47 | 0.5080 |
| `RR_Horley_FIXED_C` `GEO-GEO` | LOTO 10 | 4,303 | 67.3% | 0.4510 | **0.6149** | **+0.1639** | +8.86 | 0.5518 |
| `RR_Horley_FIXED_C` `FIG-GEO` | LOTO 10 | 2,357 | 38.9% | 0.5059 | **0.6035** | **+0.0975** | +4.46 | 0.5970 |
| `RR_Horley_FIXED_C` `GEO-FIG` | LOTO 10 | 2,364 | 82.7% | 0.4553 | 0.5385 | +0.0831 | +3.67 | 0.5255 |
| `RR_Horley_FIXED_C` `FIG-FIG` | LOTO 10 | 922 | 73.5% | 0.4786 | **0.6611** | **+0.1825** | +5.86 | 0.6522 |
| **`RR_Barthel_Raw_DEDUP10_ORIG`** | LOTO 10 | 8,805 | 73.8% | 0.5046 | **0.4367** | **−0.0679** | −3.90 | **0.4997** |
| **`RR_Barthel_Raw_DEDUP10_FIXED_C`** | LOTO 10 | 8,810 | 73.8% | 0.5047 | **0.4365** | **−0.0682** | −3.94 | **0.4997** |
| **`RR_phspaelti_AF`** *(indep. XMLs)* | LOTO 6 | 5,175 | 73.8% | 0.4814 | **0.4204** | **−0.0610** | −2.57 | **0.4597** |
| `RR_phspaelti_AF_REV` *(sanity)* | LOTO 6 | 5,175 | 73.8% | 0.4204 | 0.4814 | +0.0610 | +2.57 | 0.4597 |

### B. Surgical Ablation: Why Horley_2021 Flips `Barthel_Raw_Base` (`−0.0682 → +0.1356`)

| Encoding / Ablation (`DEDUP_10_FIXED_C`) | `V` | Multi-sign% | `n_pairs` | `BE_fwd` | `BE_bwd` | `Δ` | `−PMI` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Barthel_Raw_Base` (no merges, no splits) | 537 | 29.8% | 8,810 | 0.5047 | 0.4365 | **−0.0682** | 0.4997 |
| `MERGE_ONLY` (Horley merges, no `1→2+` splits) | — | — | 8,810 | 0.4785 | 0.4756 | **−0.0029** | 0.5042 |
| `SPLIT_ONLY` (Horley `1→2+` splits, no merges) | — | — | 10,065 | 0.5346 | 0.5634 | **+0.0289** | **0.5802** |
| `Horley_2021` (merges + splits) | 125 | 41.2% | 10,034 | 0.4994 | **0.6350** | **+0.1356** | **0.5881** |

- **Exact mechanism uncovered:** `SPLIT_ONLY` produces **91%** of the `−PMI` gain (`0.5042 → 0.5802` vs `0.5881`) by decomposing Barthel's fused anthropomorphic compounds into repeating `[HEAD.SUFFIX]` pairs (`200→6: 131×`, `4→6: 95×`, `381→1: 83×`, `200→10: 77×`, `381→10: 54×`). Meanwhile, **`MERGE_ONLY` and `SPLIT_ONLY` interact super-additively** to push `Δ` from `−0.0682` to `+0.1356`, collapsing `V` from `537` → `125` so closed-class suffixes become statistically visible (`top head 200`: `95 → 504`, `top tail 6`: `115 → 434`).
- This **independently reproduces** `#25` (`kuba-staff-audit` on 25 tablets: `Horley` `−PMI=0.5902, bwd=0.6273 >> fwd=0.5215` vs `Barthel_Raw` `−PMI=0.4915, bwd=0.3956 < fwd=0.5281`). Importantly, **W42** and **W54** *do* survive unmerged `Barthel_Raw_Base` — only Harris `BE_bwd`/`−PMI` requires Horley's decomposition/allograph collapse!

### C. True Phonemic Rapa Nui (`IDS 238`), *Kaikai* Chants, & Synthetic Languages

| Dataset | Boundary `y=1` | `n_pairs` | `BE_fwd` | `BE_bwd` | `Δ (bwd−fwd)` | `boot z` | `−PMI` |
|---|---|---:|---:|---:|---:|---:|---:|
| **`KAIKAI_SYLS_FULL`** | word boundary | 4,382 | **0.6015** | 0.5331 | **−0.0684** | −4.35 | 0.6547 |
| **`KAIKAI_SYLS_DEDUP`** | word boundary | 3,608 | **0.6016** | 0.5349 | **−0.0667** | −3.78 | 0.6543 |
| `KAIKAI_SYLS_DEDUP_REV` *(sanity)* | word boundary | 3,608 | 0.5349 | 0.6016 | +0.0667 | +3.78 | 0.6543 |
| `KAIKAI_SYLS_UNIQUE_WORD_STREAM` | word boundary | 5,225 | **0.5555** | 0.5010 | **−0.0545** | −4.09 | 0.7638 |
| **`KAIKAI_WORDS_FULL`** | chant line break | 2,462 | 0.3051 | **0.6608** | **+0.3557** | +14.80 | 0.4680 |
| **`KAIKAI_WORDS_DEDUP`** | chant line break | 2,452 | 0.3006 | **0.6600** | **+0.3595** | +13.42 | 0.4673 |
| `KAIKAI_WORDS_DEDUP_REV` *(sanity)* | chant line break | 2,452 | 0.6600 | 0.3005 | −0.3595 | −13.42 | 0.4673 |
| `IDS_GLOTTAL_KEPT_PHRASE_WORDS` | space | 1,142 | 0.5744 | 0.5811 | **+0.0067** | +0.23 | 0.6816 |
| `IDS_GLOTTAL_KEPT_HYPHEN_COMPOUNDS` | hyphen | 634 | 0.4560 | 0.4662 | **+0.0102** | +0.24 | 0.5508 |
| `IDS_GLOTTAL_KEPT_COMBINED_SUBUNITS` | space+hyphen | 1,660 | 0.5279 | 0.5432 | **+0.0153** | +0.62 | 0.6845 |
| `IDS_GLOTTAL_KEPT_STREAM_UNIQUE_WORDS` | word boundary | 18,297 | 0.5388 | **0.6290** | **+0.0902** | +13.90 | 0.8164 |
| `IDS_GLOTTAL_KEPT_STREAM_ALL_WORDS` | word boundary | 16,777 | 0.5819 | **0.6748** | **+0.0929** | +15.64 | 0.8188 |
| `IDS_GLOTTAL_STRIPPED_PHRASE_WORDS` | space | 1,142 | **0.6302** | 0.5665 | **−0.0637** | −2.13 | 0.6859 |
| `IDS_GLOTTAL_STRIPPED_HYPHEN_COMPOUNDS` | hyphen | 634 | 0.4821 | 0.4506 | **−0.0316** | −0.65 | 0.5520 |
| `IDS_GLOTTAL_STRIPPED_COMBINED_SUBUNITS` | space+hyphen | 1,660 | **0.5692** | 0.5267 | **−0.0424** | −1.53 | 0.6847 |
| `IDS_GLOTTAL_STRIPPED_STREAM_UNIQUE_WORDS` | word boundary | 18,434 | 0.5378 | 0.5849 | **+0.0471** | +6.30 | 0.7905 |
| `IDS_GLOTTAL_STRIPPED_STREAM_ALL_WORDS` | word boundary | 16,780 | 0.5810 | 0.6271 | **+0.0461** | +6.33 | 0.7819 |
| **`SYNTH_SUFFIX_CLOSED_ZIPF`** *(5 seeds)* | `[Root.A1.A2.A3]` | 10,034 | 0.4790 | **0.6029** | **+0.1240** | +13.79 | 0.5866 |
| **`SYNTH_PREFIX_CLOSED_ZIPF`** *(5 seeds)* | `[A3.A2.A1.Root]` | 10,034 | **0.6032** | 0.4741 | **−0.1291** | −11.00 | 0.5849 |
| **`SYNTH_CIRCUMFIX_CLOSED_ZIPF`** *(5 seeds)* | `[P*.Root.A*]` | 10,034 | **0.6673** | 0.4022 | **−0.2650** | −33.19 | 0.6690 |
| **`SYNTH_HEAD_INIT_OPEN`** *(5 seeds)* | `[Root.Mod*]` | 10,034 | 0.4651 | **0.6763** | **+0.2112** | +27.44 | 0.5796 |
| **`SYNTH_HEAD_FINAL_OPEN`** *(5 seeds)* | `[Mod*.Root]` | 10,034 | **0.6552** | 0.4714 | **−0.1838** | −24.00 | 0.5782 |
| `SYNTH_SUFFIX_EMPIRICAL_RR` *(5 seeds)* | RR marg. head/tail | 10,034 | 0.5097 | **0.4430** | **−0.0668** | −5.93 | 0.4917 |
| `SYNTH_PREFIX_EMPIRICAL_RR` *(5 seeds)* | reversed RR marg. | 10,034 | 0.4513 | 0.5090 | +0.0577 | +3.23 | 0.4905 |
| `SYNTH_RANDOM_ZIPF_NO_SLOTS` *(5 seeds)* | null | 10,034 | 0.5004 | 0.4997 | −0.0007 | −2.59 | 0.4997 |

**Key Takeaways from Table C:**
- **Controlled synthetic proof:** `BE_bwd >> BE_fwd` cleanly separates **suffixing / head-initial** (`+0.1240` / `+0.2112`) from **prefixing / head-final** (`−0.1291` / `−0.1838`) and random (`−0.0007`).
- **Why `SYNTH_SUFFIX_EMPIRICAL_RR` flipped to `−0.0668`:** Unlike `SYNTH_SUFFIX_CLOSED_ZIPF` (disjoint roots & affixes), resampling RR's *overlapping* empirical head/tail marginals independently kills head–suffix lexicalization (`−PMI = 0.4917`), reproducing the exact `−0.06` signature of `Barthel_Raw_Base` (`−0.0682`) and `phspaelti_AF` (`−0.0610`). Thus **both** closed-class head–suffix separation **and** repeated root–suffix collocation are required for `BE_bwd >> BE_fwd`!
- **`IDS_GLOTTAL_KEPT` vs `IDS_GLOTTAL_STRIPPED`:** Stripping `ʔ` uniformly shifts `Δ` negative by `−0.043` to `−0.070` across every single split — and `IDS_GLOTTAL_STRIPPED_PHRASE_WORDS` (`−0.0637`) hits `KAIKAI_SYLS_DEDUP` (`−0.0667`, also `ʔ`-less!) almost to the third decimal place. Meanwhile, `KAIKAI_WORDS_DEDUP` (chant line boundaries) flips massively to `+0.3595` (`fB/I=1.37/2.74`, `bB/I=3.35/2.11`) because Rapa Nui lines open with low-`H_fwd` / high-`H_bwd` clause-initial TAM/article particles (`e, ka, te, i, ko`).

---

## 2. Fixed-Mamari `DEDUP_10` Sanity Check (`Ca8` Fix)

Splicing `040-040-040-390.041-` at the start of `rongopy C.csv` `Ca8` (confirmed identically in `phspaelti C.xml`, `kohaumotu_corpus.xml`, and `rochal_calendar_seq`; see `#19`) leaves **every single `DEDUP_10` structural headline metric unchanged**:

| Metric | `DEDUP10_ORIG` | `DEDUP10_FIXED_C` | Delta |
|---|---:|---:|---:|
| Lines / Blocks / Tokens | 178 / 6,656 / 10,207 | 178 / 6,660 / 10,212 | 0 / +4 / +5 |
| Tablet `C` Blocks / Tokens (`Ca8` blocks) | 754 / 1,093 (`26`) | 758 / 1,098 (`30`) | +4 / +5 (`+4`) |
| `ALL_13` Tokens / `W60` cross-fam 3-grams | 13,258 / 131 | 13,263 / 131 | +5 / 0 |
| Mamari `390.041` markers / `040` crescents | 7 / 25 (`[2,6,3,2,5,5,2]`) | **8 / 28 (`[2,6,3,2,5,3,5,2]`)** | **+1 / +3** |
| Mamari raw-block Rule B / Rule C sums* | 87 / 86 | 90 / 89 | +3 / +3 |
| **W42** `HEAD→SUFF` IN / `GEO→GEO` / `UNIQUE` / `DIFF_RAW` / `ACROSS` | 89.80% / 81.86% / 85.67% / 87.39% / 9.80% | 89.80% / 81.86% / 85.67% / 87.39% / 9.80% | **0.00%** |
| **W54** hardcoded ALL / `UNIQUE` / Tablet `C` | 90.66% / 85.46% / 83.33% | 90.66% / 85.46% / 83.33% | **0.00%** |
| **W54** BT 5-fold CV ALL / `DIFF_RAW` / `UNIQUE` / LOTO `C` | 80.23% / 78.82% / 78.11% / 77.42% | 80.23% / 78.82% / 78.11% / 77.42% | **0.00%** |
| **W58** Slot-3 excl. (`free` null `p` / `pos-pres` `O/E, p`) | 99.13% (`p=0.002` / `1.069, p=0.7186`) | 99.13% (`p=0.002` / `1.040, p=0.6846`) | 0.00% |
| **W60** cross-family 3-block echoes (`z, p`) | 92 (`z=+23.67, p=0.002`) | 92 (`z=+23.02, p=0.002`) | 0 |
| **Harris BE** `BE_fwd` / `BE_bwd` / `Δ` / `−PMI` | 0.4996 / 0.6351 / +0.1355 / 0.5884 | 0.4994 / 0.6350 / +0.1356 / 0.5881 | ±0.0003 |
| Top-40 Horley-2021 sign membership | identical set | identical set | 0 swaps |

*\*Note:* `eval_mamari_rules` counts *all* marker-delimited raw blocks from first `390.041` (`Ca6`) to `520` (`Ca9`, so the 8th bucket `34` lies past the calendar end); canonical calendar unit counts from `#19` remain Rule A `[2,6,3,2,5,3,5]=26+2`, Rule B `31`, Rule C `[3,6,4,4,5,3,5]=30`.

---

## 3. Unified Top-40 Sign Role Atlas (`SWARM_SIGN_ROLE_ATLAS.csv`)

Full 40-row empirical table is saved in [SWARM_SIGN_ROLE_ATLAS.csv](file:///Users/denniscrowley/.gemini/antigravity/scratch/rongorongo/data/SWARM_SIGN_ROLE_ATLAS.csv) on `DEDUP10_FIXED_C` (`Horley_2021`, `bt3` vocab=`55`, `bt2` vocab=`89`; corpus `L≥2` head-class baseline: `GEO 46.37%`, `ANTHRO 41.63%`, `FAUNA 11.92%`, `OTHER 0.07%`). Metoro labels from `WAVE26` (`GENUINE_WITHIN_TABLET` only) are **strictly marked `[PICTORIAL ONLY]` — NOT phonetic**.

Role counts across the Top-40 signs:
- **`HEAD_OPENING_DOM` (3):** `200` (70.9% head, `bt3=−2.746`), `381` (68.9% head, `bt3=−3.790`, **96.6% after GEO**), `226` (66.4% head, `0.0%` right-tail-end, `block_bos=93.6%`).
- **`OUTER_SUFFIX_DOM` (5):** `76` (88.2% tail, `bt3=+2.342`, `bt2 #1=+3.606`, `depth_L3=0.976`), `52` (91.4% tail, `bt3=+2.062`, `depth_L3=0.921`), `74` (79.8% tail, `bt3=+2.693`), `3` (78.8% tail, `bt3 #3=+3.401`, **max concord `d1 z=+21.49, d2 z=+17.04`**), `63` (66.9% tail, `d2 z=+16.03`). *(Note: `711` and `37` sit below the Top-40 frequency cutoff `freq=70`; on the full `bt3` ranker, `711` ranks outer — converging independently with Valério 2024's `?rava` proposal noted in `#24`.)*
- **`INNER_OR_MEDIAL_SUFFIX` (6):** `6` (76.3% tail, `depth_L3=0.553`), `10` (82.5% tail, `0.4%` standalone, `d1 z=+6.98`), `61` (76.8% tail, `2.6%` stnd), `62` (76.0% tail, `1.3%` stnd, `d1 z=+9.83`), `9` (69.1% tail, `29.3%` medial), `69` (70.0% tail, `29.1%` medial).
- **`STANDALONE_HEAVY` (11):** `280` (86.4%), `2` (76.3%, `d2 z=+10.10`), `90` (72.0%), `670` (69.6%), `522` (68.6%), `7` (68.3%), `59` (66.2%), `700` (64.8%), **`70` (62.9% stnd, `27.0%` tail vs `10.1%` head, `block_eos=66.7%`, `bt3=+1.240` — confirms `#12`: suffix-like, NOT an opener!)**, `40` (61.9%, `d1 z=+15.72`), `22` (60.8%).
- **`DUAL_HEAD_TAIL` (5):** `1` (43.2% stnd, 25.6% head, 31.2% tail; `69.9%` after ANTHRO), `256` (`76.4%` after GEO), `95`, **`660` (`75.0%` after FAUNA = `6.29×`!)**, **`607` (`59.1%` after FAUNA = `4.96×`!)**.
- **`STANDALONE_OR_HEAD` (3):** `4` (`block_bos=73.9%`, `depth_L2=0.230`), `430` (`87.5%` after GEO), `66`.
- **`MIXED_DISTRIBUTED` (7):** `600`, `8`, `5`, `2a`, `50`, `290`, `48`.

---

## Reproducibility & File Hygiene
- Script runtime: `268.67s`, zero external dependencies (pure Python stdlib), `SEED=20270101`.
- `README.md` untouched; no `git commit` or `git push` performed.
