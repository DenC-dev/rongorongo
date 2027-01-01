# Cross-Validated Slot Discovery & `GEO→FIG` Reversal Forensic Audit

**Date:** 2026-12-31  
**Reproducible Script:** [`scripts/geo_fig_and_slot_audit.py`](../scripts/geo_fig_and_slot_audit.py) (pure Python stdlib, zero external dependencies; fixed seed `42`, `500`–`1,000` Monte Carlo permutations)  
**Machine-Readable Outputs:** [`data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.csv`](../data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.csv) · [`data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.json`](../data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.json)  
**Corpus:** [`rongopy`](https://github.com/jgregoriods/rongopy) raw CSVs + `horley_encoding.py` (`ALL_13`: `8,626` blocks, `915` `L>=3`; **`DEDUP_10`** dropping `K, P, Q`: `6,658` blocks, `697` `L>=3`, `464` unique `L>=3` block types)

---

## Executive Summary

| Question | Headline Finding | Verdict |
| :--- | :--- | :--- |
| **1. Why did `GEO→FIG` reverse Wave 54 (`38.9%` `ALL_13`, `44.4%` `DEDUP_10`, `37.5%` `UNIQUE`)?** | **Every single `OK` pair (`8/8` `DEDUP_10`, `14/14` `ALL_13`) is `6/10 → 711`** — `711` is a Slot-3 outer suffix (`bt = +3.609`) mislabeled `FIG` purely because `711 ∈ [200, 799]`. Against `SLOT1_INNER` figures (`200/256/270/600`), `GEO→FIG_SLOT1` is **`0/10` (`DEDUP_10`) / `0/22` (`ALL_13`)**. Of those `10` `DEDUP_10` violations, **`6/10 (60%)` are `SAME_RAW` Horley bilateral-arm/circumfix expansions** (`211, 214, 215, 252, 255`), and **`4/10 (40%)` are genuine `DIFF_RAW` multi-glyph sequences** (zero involving `600`). Copy tablet **`P`** adds `10/22 (45.5%)` of `ALL_13` violations. | **SOLVED (artifact of `711` bucketing + Horley circumfixes + 4 embedded compounds)** |
| **2. Does slot ordering survive unsupervised 5-fold cross-tablet CV (NO hardcoded `SLOT1/2/3`)?** | **Yes — at `79–82%`, not the in-sample `90%`.** Held-out Bradley-Terry achieves **`80.9%` (`568/702`, `z = +15.77`, `emp_p = 0.002`)** tokens, **`79.2%` (`411/519`)** `DIFF_RAW`-only, **`78.6%` (`423/538`)** unique types, and **`76.2%` (`337/442`)** strictly **unseen** block types. Trained on `DIFF_RAW` only, BT hits **`82.3%` (`427/519`)** on held-out `DIFF_RAW` pairs. Fold-to-fold stability: mean Spearman **`ρ = 0.9285`**; correlation vs. hardcoded Wave 54: **`ρ = 0.8867` (`p = 1e-6`)**. | **SURVIVES (true out-of-sample accuracy ≈ `79–82%`)** |
| **3. Does same-size (`GEO→GEO`, `FIG→FIG`) structure refute pure size bias?** | **Yes.** On strictly cross-dot `DIFF_RAW` pairs (no figure-size jump, no Horley circumfix): W42 `HEAD→SUFF` holds **`82.4%` (`164/199`, `p = 3.7e-21`)** on `GEO→GEO` (`66.2%`, `p = 0.0086` unique types); held-out BT monotonicity holds **`81.7%` (`313/383`, `p = 8.7e-38`)** on `DIFF_GEO→GEO` (`74.6%` unseen types!). Depth correlates weakly/n.s. with Barthel catalog number (`GEO`: `ρ = 0.14, p = 0.38`; `FIG`: `ρ = 0.36, p = 0.18`). Tail depth is **length-invariant** across `L=3` vs `L=4` (`ρ = 0.8757, p = 1.9e-4`). | **SURVIVES (cannot be explained by big-figure-first bias alone)** |
| **4. Is Slot-3 mutual exclusion (`99.1–99.6%`) beyond single-slot position bias?** | **No.** Against a position-**unconstrained** null, exclusion is dramatic (`DEDUP_10` W57: `5/572` vs `free_E = 19.04`, `O/E = 0.263`; discovered top-6 CV: `4/464` vs `free_E = 10.55`). **Against a position-PRESERVING null** (holding each sign's outer-last vs non-last frequency fixed), expected co-occurrences drop to **`pos_E = 2.64` (`O/E = 1.894`, `p = 0.964`)** for W57 `DEDUP_10`, **`1.51` (`O/E = 1.328`, `p = 0.824`)** for discovered top-6, and **`1.98` (`O/E = 2.02`)** in 5-fold CV. | **REFINED (pure single-slot positional competition, NO extra semantic taboo)** |
| **5. Does Tablet `D` match the other 9 independent tablets out-of-sample?** | **Yes — completely indistinguishable (numerically higher).** Trained strictly on `OTHER_9_INDEP`, BT on `D` scores **`26/29 = 89.7%`** (`z = +3.96, emp_p = 0.001`) vs `OTHER_9_LOTO = 555/686 (80.9%)`, Fisher **`p = 0.332`**. `DIFF_RAW`: **`18/21 = 85.7%`** vs `79.0%` (`p = 0.590`). Discovered `L→R`: **`38/42 = 90.5%`** vs `87.6%` (`p = 0.810`). Hardcoded W54: **`17/17 = 100.0%`** vs `90.2%` (`p = 0.387`). | **SURVIVES (strong grammatical uniformity across `D` and the 9 core tablets)** |

---

## (a) Complete Forensic Breakdown of the `GEO→FIG` Reversal

### 1. Exact Wave-54 `GEO→FIG` Decomposition

| Control | Total | `OK` | `VIOL` | `% OK` | `OK`: `GEO→711` (Slot-3!) | `VIOL`: Horley `SAME_RAW` Circumfix | `VIOL`: Genuine `DIFF_RAW` Sequence |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`ALL_13`** | `36` | `14` | `22` | **`38.9%`** | `14` | `6` | `16` |
| **`DEDUP_10`** | `18` | `8` | `10` | **`44.4%`** | `8` | `6` | `4` |
| **`UNIQUE_TYPES_DEDUP_10`** | `16` | `6` | `10` | **`37.5%`** | `6` | `6` | `4` |

*(Note: `UNIQUE_TYPES_DEDUP_10` here deduplicates on `(horley_block, a, b)`, yielding `6/16 = 37.5%`; `rerun_waves_dedup_audit.py` deduplicates on `tuple(b)` giving `7/17 = 41.2%` because `Cb14`'s `200.6.711.711` is counted differently.)*

**Why `44.4%` happened:**
1. **Miscategorized `711` (`8/8` `OK` in `DEDUP_10`):** Sign `711` falls in the `200–799` numerical range labeled `FIG`, but empirically it is **`89.1%` tail (`39/41` terminal outer!)** — the 2nd-deepest Slot-3 suffix in the corpus (`bt = +3.609`). Removing `711` leaves **`0/10` `OK` in `DEDUP_10` (`0/22` in `ALL_13`)**.
2. **Horley bilateral-arm / circumfix expansions (`6/10 = 60.0%` of `DEDUP_10` violations):** Six violations arise from **single** Barthel figure glyphs whose left and right hands/arms Horley writes symmetrically around the body (`X FIG X`):
   - `A | Ab4 | 003ax.255` → `3.10.256.10` (`10→256`)
   - `C | Ca3 | 022f.252` → `22f.62.256.62` (`62→256`)
   - `C | Ca5 | 1.214` → `1.6.200.6` (`6→200`)
   - `C | Cb4 | 3.255?.3` → `3.10.256.10.3` (`10→256`)
   - `C | Cb12 | 3.215` → `3.10.200.10` (`10→200`)
   - `E | Ev3 | 40.211x?.3` → `40.61.200.61.3` (`61→200`)
   Across the full `horley_encoding.py` map, `23` glyph codes expand with a leading `GEO+FIG` circumfix pattern (`190, 211–216, 231, 252, 255, 311–316, 372, 378, 487, 489, 501, 542, 601, 642, 738, 748`).
3. **Genuine `DIFF_RAW` multi-glyph sequences (`4/10 = 40.0%` of `DEDUP_10` violations — zero involve `600`!):**
   - `G | Gv7 | 6.500.6.500.44` → `6.200.2a.6.200.2a.44` (`6→200`, **reduplicated compound** `6.500–6.500`)
   - `H | Hv2 | 710x.52.240.69h` → `700.52.256.69` (`52→256`)
   - `H | Hv3 | 204.346a` → `200.6.256` (`6→256`)
   - `R | Ra4 | 4.64.254.4.64` → `4.6.256.4.6` (`6→256`, **embedded `256` flanked by repeated `4.64`**)
4. **Tablet-level concentration (`ALL_13` vs `DEDUP_10`):**
   - In **`ALL_13`**, copy tablet **`P`** alone contributes **`10/22` (`45.5%`)** of all violations (`χ² = 27.31, df = 7+, p = 0.0070`; `DIFF_RAW`-only: **`χ² = 36.57, p = 0.0003`**).
   - Once copies `K, P, Q` are dropped in **`DEDUP_10`**, tablet heterogeneity vanishes (**`χ² = 13.96, p = 0.1239`** all; **`χ² = 9.84, p = 0.3632`** `DIFF_RAW`). Specific independent tablets do *not* drive the remaining 4 violations (`H`: 2, `G`: 1, `R`: 1).

*(Full list of all `36` Wave-54 events plus all `409` adjacent `GEO→FIG` `DEDUP_10` pairs are exported in [`data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.csv`](../data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.csv).)*

### 2. Dual-Class Test for Major `FIG` Signs (`DEDUP_10`)

| Sign | Total | Standalone | Head (`L>=2`) | Tail (`in/med/out`) | After `GEO` (`SAME_RAW` / `DIFF_RAW`) | `DIFF_RAW` Followed By (`→GEO` / `term` / `→FIG`) | Behavioral Class |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`200`** | `711` | `87 (12%)` | **`504 (71%)`** | `120 (84/15/21)` | `53 / 42` | **`19 / 17 / 6`** (`45%` sub-compound head) | Bound taxogram head (+ rare embedded head) |
| **`600`** | `377` | **`150 (40%)`** | `149 (40%)` | `78 (26/4/48)` | `4 / 23` | **`2 / 21 / 0`** (`91%` terminal!) | Free noun / terminal modifier (`0` W54 `DEDUP_10` viols) |
| **`256`** | `171` | `64 (37%)` | `52 (30%)` | `55 (23/7/25)` | `10 / 38` | **`18 / 19 / 1`** (`47%` sub-compound head) | **True split/dual class** (drives `6/10` `DEDUP_10` viols) |
| **`270`** | `56` | `7 (13%)` | `38 (68%)` | `11 (9/1/1)` | `7 / 4` | `3 / 1 / 0` | Mostly head (`SAME_RAW` drives low BT rank!) |
| **`381`** | `334` | `75 (22%)` | `230 (69%)` | `29 (7/1/21)` | `9 / 18` | `3 / 15 / 0` | Strong head (`83%` terminal after `GEO`) |
| **`430`** | `196` | `103 (53%)` | `53 (27%)` | `40 (3/0/37)` | `10 / 26` | `0 / 26 / 0` (`100%` terminal!) | Standalone / terminal noun |
| **`711`** | `46` | `4 (9%)` | `1 (2%)` | **`41 (1/1/39)`** | `0 / 32` | **`0 / 31 / 1`** (`97%` terminal!) | **Pure Slot-3 outer suffix** (NOT a head figure) |

**Key takeaway:** **`200` and `600` are NOT symmetric equivalents.** `200` is a strongly head-locked taxogram (`71%` head, `45%` sub-compound head when appearing after `GEO` across a dot), whereas `600` is `40%` standalone and `91%` terminal when following `GEO` (`4→600` `10×`, `1→600` `6×`). **`256` is genuinely dual-class** (roughly one-third standalone, one-third head, one-third tail).

---

## (b) Unsupervised Held-Out 5-Fold Cross-Tablet Slot-Rank Discovery

Folds (balanced by `L>=3` count across the `10` independent tablets): `F1=(A,N)`, `F2=(B,R)`, `F3=(H,D)`, `F4=(C,G)`, `F5=(E,S)`. Ranks are learned **strictly on training tablets** (`min_freq=5`, **zero** hardcoded `SLOT1/2/3` lists) and evaluated strictly on **held-out test tablets** against a `500`-shuffle within-block tail-order permutation null.

### 1. Cross-Method Held-Out Summary

| Learner | Held-Out Tokens | `DIFF_RAW` Only | Unique Block Types | Strictly **Unseen** Types | Perm Null `z` (`emp_p`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`BRADLEY_TERRY`** | **`80.9%` (`568/702`)** | `79.2%` (`411/519`) | **`78.6%` (`423/538`)** | **`76.2%` (`337/442`)** | **`+15.77` (`0.002`)** |
| **`PAIR_WINRATE`** | `79.5%` (`557/701`) | `77.0%` (`399/518`) | `76.0%` (`408/537`) | `74.1%` (`327/441`) | `+14.69` (`0.002`) |
| **`MEAN_DEPTH`** | `79.3%` (`557/702`) | `76.5%` (`397/519`) | `75.8%` (`408/538`) | `74.0%` (`327/442`) | `+14.65` (`0.002`) |
| **`FAS_TOPO`** | `76.2%` (`535/702`) | `78.8%` (`409/519`) | `72.5%` (`390/538`) | `73.1%` (`323/442`) | `+12.60` (`0.002`) |
| **`BRADLEY_TERRY_TRAIN_UNIQUE`** | `80.5%` (`494/614`) | `80.3%` (`351/437`) | `78.3%` (`379/484`) | **`76.8%` (`304/396`)** | `+14.71` (`0.002`) |
| **`BRADLEY_TERRY_TRAIN_DIFF_RAW`** | `74.2%` (`521/702`) | **`82.3%` (`427/519`)** | `71.0%` (`382/538`) | `69.9%` (`309/442`) | `+12.33` (`0.002`) |

- **Fold-to-fold stability (`BRADLEY_TERRY`):** mean Spearman **`ρ = 0.9285`** (`min = 0.8644`, `max = 0.9690` across all 10 fold pairs).
- **Recovery of Wave 54 without hardcoding:** Spearman **`ρ = 0.8867` (`n = 18, p = 1e-6`)** between unsupervised BT rank and hardcoded `SLOT1/2/3` (`ρ = 0.6806` for `DIFF_RAW`-only BT).

### 2. Stratified Held-Out Accuracy (`BRADLEY_TERRY`, 5-Fold CV)

| Pair Stratum | Held-Out Tokens | Unique Types | Strictly Unseen Types | Binomial `p` (Unseen) |
| :--- | :---: | :---: | :---: | :---: |
| **`ALL`** | **`80.9%`** (`568/702`) | **`78.6%`** (`423/538`) | **`76.2%`** (`337/442`) | `2.0e-29` |
| **`ALL_DIFF_RAW`** | **`79.2%`** (`411/519`) | **`76.3%`** (`302/396`) | **`74.6%`** (`255/342`) | `2.8e-20` |
| **`FIG→GEO`** | **`95.1%`** (`193/203`) | **`94.2%`** (`161/171`) | **`93.5%`** (`129/138`) | `2.4e-28` |
| **`DIFF_FIG→GEO`** | **`87.8%`** (`72/82`) | **`87.7%`** (`71/81`) | **`88.2%`** (`67/76`) | `4.3e-12` |
| **`GEO→GEO`** | **`80.4%`** (`340/423`) | **`76.5%`** (`234/306`) | **`73.8%`** (`183/248`) | `3.5e-14` |
| **`DIFF_GEO→GEO`** | **`81.7%`** (`313/383`) | **`76.7%`** (`211/275`) | **`74.6%`** (`170/228`) | `6.0e-14` |
| **`FIG→FIG`** | `75.0%` (`9/12`) | `72.7%` (`8/11`) | `72.7%` (`8/11`) | `0.227` (small `n`) |
| **`GEO→FIG`** *(pooled)* | **`34.6%`** (`18/52`) | `31.6%` (`12/38`) | `31.4%` (`11/35`) | `0.041` |
| ↳ `GEO→711` | **`100.0%`** (`14/14`) | **`100.0%`** (`8/8`) | **`100.0%`** (`8/8`) | `0.0078` |
| ↳ `GEO→FIG_SAME_RAW` | `11.1%` (`1/9`) | `11.1%` (`1/9`) | `0.0%` (`0/6`) | `0.031` |
| ↳ `GEO→FIG_DIFF_RAW_NOT711` | `10.3%` (`3/29`) | `14.3%` (`3/21`) | `14.3%` (`3/21`) | `0.0015` |

*Notice the crucial discovery inside `GEO→FIG` even under **unsupervised** BT:* `GEO→711` is **`100.0%` (`14/14`)**, while `GEO→FIG` for inner/figure glyphs (`200/256/600/381`) drops to **`10–11%`** because an inner figure appearing *after* a geometric glyph marks either a bilateral Horley circumfix or a **new embedded sub-compound head** (resetting the slot template!).

### 3. Notable Unsupervised Slot Corrections vs. Hardcoded Wave 54
- **`37` (`n=10`, `bt=+3.868`, `md=0.955`)** and **`77` (`n=11`, `bt=+1.675`, `md=0.792`)** emerge as strongly outer-locked Slot-3 signs **omitted** from Wave 54/57's hardcoded list.
- **`66` (`n=20`, `bt=-2.676`)**, **`678` (`n=20`, `bt=-2.081`)**, **`999` (`n=13`, `bt=-2.002`)**, and **`69` (`n=45`, `bt=-1.629`)** emerge as strongly inner-locked signs omitted from Wave 54 `SLOT1_INNER`.
- **`1` (`henua`, `bt=-0.205`)** ranks right beside Slot-2 **`6` (`bt=-0.226`)** rather than deep inside Slot 1 (though its `mean_depth` is `0.260`).
- **`270` (`n=10`)** flips from innermost (`bt=-2.815`) with `SAME_RAW` expansions to **`bt_diff_raw=+1.395`** without them (sparse cross-dot sample).

---

## (c) Physical / Size-Confound Control & Unbiased Mutual Exclusion

### 1. Same-Size (`GEO→GEO`, `FIG→FIG`) & Catalog-Number Controls
- **Strictly cross-dot `DIFF_RAW` W42 `HEAD→SUFF` (`DEDUP_10`):**
  - `GEO→GEO`: **`82.4%` (`164/199`, `p = 3.66e-21`)** tokens; **`66.2%` (`47/71`, `p = 0.0086`)** unique block types.
  - `FIG→GEO`: **`84.8%` (`84/99`, `p = 8.22e-13`)** tokens; **`73.2%` (`41/56`, `p = 6.86e-4`)** unique block types.
  - `FIG→FIG`: `66.7%` (`2/3`) unique types (tiny `n`).
- **Barthel/Horley catalog number vs. discovered BT depth (`DEDUP_10`):** No significant correlation within either class — `GEO`: `ρ = 0.1439` (`n = 39, p = 0.3763`, `DIFF_RAW ρ = 0.1581, p = 0.3301`); `FIG`: `ρ = 0.3643` (`n = 15, p = 0.1819`, `DIFF_RAW ρ = 0.1357, p = 0.6296`).
- **Block-length invariance of tail depth:** Signs retain their relative tail depth as compounds grow from `L=3` to `L=4` (**Spearman `ρ = 0.8757`, `n = 12, p = 1.89e-4`**) and `L=3` to `L>=5` (`ρ = 0.7000`, `n = 5, p = 0.188`). Mean block lengths of blocks containing inner top-6 (`1.71–2.48`) and outer top-6 (`1.69–2.44`) completely overlap — outer locking is not an artifact of occurring only in short or long blocks.

### 2. Slot-3 Mutual Exclusion vs. Position-Preserving Null (`500` Shuffles)

> [!IMPORTANT]
> **Critical Correction to Wave 58:** Prior reports highlighted `99.1–99.3%` mutual exclusion (`11/15` zero pairs) as evidence of a strong semantic/paradigmatic taboo among Slot-3 suffixes. Controlling for **each sign's exact probability of occupying the final tail position** overturns the "beyond-position taboo" interpretation while preserving the **single-slot competition** interpretation.

| Set & Subset | Signs | `excl %` | Zero Pairs | Obs Co-occur / Outer | Free Null `E` (`O/E`) | **Pos-Preserving Null `E`** | **`Pos O/E` (`p ≤ obs`)** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Hardcoded W57 (`ALL_13`)** | `3,5,52,63,76,8` | `99.33%` | `11/15` | `5 / 742` | `24.51` (`0.204`) | **`3.65`** | **`1.369` (`p = 0.844`)** |
| **Hardcoded W57 (`DEDUP_10`)** | `3,5,52,63,76,8` | `99.13%` | `11/15` | `5 / 572` | `19.04` (`0.263`) | **`2.64`** | **`1.894` (`p = 0.964`)** |
| **Hardcoded W57 (`UNIQUE_DEDUP_10`)** | `3,5,52,63,76,8` | `98.11%` | `11/15` | `5 / 265` | `12.65` (`0.395`) | **`2.77`** | **`1.802` (`p = 0.952`)** |
| **Discovered Top-6 (`DEDUP_10`)** | `3,37,711,74,76,8` | `99.60%` | `13/15` | `2 / 505` | `13.80` (`0.145`) | **`1.51`** | **`1.328` (`p = 0.824`)** |
| **Discovered Top-6 (`5-fold CV`)** | *(fold-specific)* | `99.14%` | `72/75` | `4 / 464` | `10.55` (`0.379`) | **`1.98`** | **`2.020`** |

**Interpretation:** Slot-3 signs genuinely compete for the **single final outer slot** (cutting co-occurrences by `2.6×–6.9×` relative to an unconstrained tail shuffle). Once that outer-slot position distribution is preserved, there is **no extra residual exclusion** — in fact, the rare non-final slips co-occur slightly *more* than independent chance (`O/E = 1.33–2.02`, e.g., `3+63:2`, `3+5:1`, `3+52:1`, `3+76:1` in `DEDUP_10`).

---

## (d) Out-of-Sample Tablet `D` Test (Leave-One-Tablet-Out Across All `10` Independent Tablets)

Every tablet is evaluated strictly out-of-sample against an unsupervised model trained **exclusively on the other `9` independent tablets**.

| Tablet | Blocks | `L>=3` | Unseen `L>=3`% | `JSD` vs Other 9 | Disc. `L→R` | Hardc. W42 | Hardc. W54 | **BT CV (All)** | **BT `DIFF_RAW`** | **BT `GEO→GEO`** | **BT Unseen** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`N`** | `164` | `19` | `68.4%` | `0.1888` | `91.9% (37)` | `90.2%` | `82.4%` | `90.5% (19/21)` | `85.7% (14)` | `86.7% (15)` | `88.9%` |
| **`D`** | **`180`** | **`18`** | **`94.4%`** | **`0.1474`** | **`90.5% (42)`** | **`90.7%`** | **`100.0%`** | **`89.7% (26/29)`** | **`85.7% (21)`** | **`80.0% (15)`** | **`89.3%`** |
| **`S`** | `592` | `57` | `75.4%` | `0.0706` | `93.8% (65)` | `95.1%` | `82.6%` | `87.0% (40/46)` | `83.3% (36)` | `84.4% (32)` | `81.5%` |
| **`A`** | `1,340` | `166` | `68.1%` | `0.0563` | `89.0% (200)` | `91.0%` | `96.0%` | `85.7% (144/168)` | `83.1% (124)` | `83.3% (102)` | `84.6%` |
| **`G`** | `482` | `78` | `88.5%` | `0.1251` | `80.0% (60)` | `80.6%` | `93.2%` | `85.6% (77/90)` | `85.7% (77)` | `83.3% (60)` | `78.4%` |
| **`E`** | `650` | `42` | `64.3%` | `0.0830` | `88.5% (96)` | `92.2%` | `84.6%` | `83.3% (35/42)` | `82.8% (29)` | `85.2% (27)` | `77.8%` |
| **`R`** | `357` | `35` | `48.6%` | `0.1234` | `95.9% (49)` | `91.7%` | `94.4%` | `82.9% (34/41)` | `82.1% (28)` | `88.5% (26)` | `73.9%` |
| **`C`** | `754` | `69` | `85.5%` | `0.0963` | `70.8% (96)` | `75.3%` | `83.3%` | `77.4% (48/62)` | `77.8% (36)` | `64.7% (17)` | `75.0%` |
| **`B`** | `938` | `107` | `77.6%` | `0.0628` | `91.6% (202)` | `90.5%` | `93.2%` | `73.7% (87/118)` | `74.4% (90)` | `77.1% (83)` | `75.6%` |
| **`H`** | `1,201` | `106` | `77.4%` | `0.0422` | `87.3% (197)` | `87.8%` | `85.7%` | `72.4% (71/98)` | `65.3% (75)` | `69.1% (55)` | `62.5%` |

- **Pooled 10-tablet LOTO:** BT tokens **`581/715 (81.3%)`**, unique types **`447/562 (79.5%)`**, strictly unseen types **`347/450 (77.1%)`**.
- **Tablet `D` vs. Pooled `OTHER_9_LOTO` (Fisher's exact test, two-sided):**
  - `BT_CV_all`: `26/29 (89.7%)` vs `555/686 (80.9%)`, **`p = 0.332`** (`1,000`-shuffle null on `D`: `50.49 ± 9.88%`, **`z = +3.96, emp_p = 0.001`**)
  - `BT_CV_diff_raw`: `18/21 (85.7%)` vs `402/509 (79.0%)`, **`p = 0.590`** (`1,000`-shuffle null on `D`: `50.35 ± 12.00%`, **`z = +2.95, emp_p = 0.001`**)
  - `MEAN_DEPTH` & `PAIR_WINRATE` on `D`: **`27/29 = 93.1%` (`p = 1.6e-6`)**; `FAS_TOPO`: `24/29 = 82.8% (p = 5.5e-4)`
  - `DISCOVERED_LR`: `38/42 (90.5%)` vs `878/1002 (87.6%)`, **`p = 0.810`**
  - `HARDCODED_W54`: `17/17 (100.0%)` vs `342/379 (90.2%)`, **`p = 0.387`**
- **Caveats:** Tablet `D` has the highest unseen `L>=3` block rate (`94.4%`, `17/18` blocks!) and high unigram `JSD = 0.1474` (lexical/damage/genre shift), yet obeys the **exact same** slot-ordering grammar (`89.7%` BT, `89.3%` unseen types!) — small sample size (`n = 29` pairs) limits power to detect small (<10%) differences, and the radiocarbon "old-wood" caveat on carving date remains open.

---

## Reproducibility

```bash
python3 scripts/geo_fig_and_slot_audit.py \
  --rongopy /Users/denniscrowley/.gemini/antigravity/scratch/rongopy \
  --out-csv data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.csv \
  --out-json data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.json \
  --shuffles 500
```
