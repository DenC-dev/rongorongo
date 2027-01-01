# Deduplicated, Unique-Type & Graphic-Stratified Audit (Waves 42, 54, 56–60)

**Date:** 2026-12-31  
**Reproducible Script:** [`scripts/rerun_waves_dedup_audit.py`](../scripts/rerun_waves_dedup_audit.py) (zero external dependencies; runs directly on [`jgregoriods/rongopy`](https://github.com/jgregoriods/rongopy) raw CSVs + `horley_encoding.py` + `rapa_nui_texts/`)  
**Machine-Readable Output:** [`data/DEDUP_AUDIT_WAVES42_TO_60.csv`](../data/DEDUP_AUDIT_WAVES42_TO_60.csv)

---

## Purpose

Prior reports (Waves 54–60) pooled all `13` `rongopy` tablets—including parallel copies **`P`, `Q`** (`H–P–Q` triad) and **`K`** (`G–K` pair)—and reported token-level binomial p-values vulnerable to formula repetition and ligature-size conventions (big figure written before small right-side appendage). This audit independently re-runs Waves **42, 54, 56, 57, 58, 59, and 60** under four strict controls:

1. **`ALL_13`:** Replication of the original 13-tablet Horley (2021) stream (`229` lines, `8,626` compound blocks, `13,260` clean atomic signs).
2. **`DEDUP_10`:** Drops parallel copies **`K`, `P`, `Q`**, retaining `10` independent tablets (`179` lines, `6,658` blocks, `10,209` atomic signs).
3. **`UNIQUE_TYPES_DEDUP_10`:** Counts each distinct compound block string **once** across `DEDUP_10` (`464` unique `L >= 3` block types), preventing stock formulas (e.g., `380.1.3`, `200.52`) from inflating binomial significance.
4. **`GRAPHIC_STRATIFIED`:** Splits `HEAD → SUFF` and slot-order counts into **`FIG→GEO`** (`200–799` → `1–99`, vulnerable to big-figure-plus-appendage transcription convention) vs. pure **`GEO→GEO`** (`1–99` → `1–99`, no figure-size confound) and **`GEO→FIG`**.

---

## Executive Verdict: What Survived vs. What Weakened

| Wave / Claim | `ALL_13` | `DEDUP_10` | `UNIQUE_TYPES_DEDUP_10` | `GEO→GEO` Control | Status |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **W42: Inside-ligature `HEAD → SUFF` (`L→R`)** | `88.8%` (`1,294/163`) | **`88.8%`** (`983/124`) | **`82.1%`** (`335/73`, `p = 3.4e-41`) | **`83.2%`** (`DEDUP_10`) / **`67.6%`** (`UNIQUE`, `p = 0.0034`) | **SURVIVES** (partly graphic, partly structural) |
| **W42: Across-group inversion (`A - B`)** | `10.2%` `L→R` (`94/827`) | **`9.8%` `L→R`** (`65/598`) | — | — | **SURVIVES** |
| **W54: Monotonic 4-slot order** | `90.0%` (`484/54`) | **`90.7%`** (`359/37`) | **`85.5%`** (`194/33`, `p = 6.2e-29`) | **`89.0%`** (`DEDUP_10`) / **`82.0%`** (`UNIQUE`) | **SURVIVES** (`FIG→GEO 100%`, **`GEO→FIG 41–44%`!**) |
| **W54: Outer lock `3` / `76`** | `6/186` · `1/29` | `3/124` · `1/27` | **`3/59`** (`1.7e-14`) · **`1/26`** (`4.2e-07`) | — | **SURVIVES** |
| **W54: Pairs `6→3`, `10→3`, `6→74`** | `55:0`, `21:0`, `22:0` | `34:0`, `20:0`, `19:0` | **`11:0`** (`0.0010`), **`11:0`** (`0.0010`), **`9:0`** (`0.0039`) | — | **SURVIVES** |
| **W54: Pairs `1→3` & `9→5`** | `55:1`, `31:0` | `33:1`, `29:0` | **`4:1` (`p = 0.375`)** · **`4:0` (`p = 0.125`)** | — | **FORMULA-INFLATED** (not type-significant) |
| **W56: Tablet `D` uniformity (`rongopy`)** | `90.7%` (`39/4`), slot `17/0` | — | — | — | **GRAMMATICAL UNIFORMITY** (old-wood caveat still open) |
| **W57B: 9 dual-function signs (`≥16` heads)** | `9/23` (`16–55` heads) | **`9/23` (`16–54` heads)** | — | — | **SURVIVES** (semantic/grammatical vs. phonetic rebus open) |
| **W58: Slot-3 mutual exclusion** | `99.33%` (`11/15`, `5/742`) | **`99.13%`** (`11/15`, `5/572`) | — | — | **SURVIVES** |
| **W58: `d=1/d=2` concord (`3, 10, 6, 40, 9`)** | `+9.59, +7.19, +6.17(d2)` | **`+9.57, +6.87, +4.72(d2)`** | — | — | **SURVIVES** (`6 d1` drops `+2.05 → +1.11`) |
| **W59: Recto vs. Verso genre $\chi^2$** | `χ² = 10.03, p = 0.040` | **`χ² = 8.73, p = 0.0683`** | — | — | **WEAKENS** (borderline n.s. after dedup) |
| **W60: Cross-family 3-block echoes** | `131` (`z = +29.01`) | **`92`** (`z = +25.76, p = 0.005`) | — | — | **SURVIVES** (`E↔H:9, H↔R:9, A↔H:8, B↔G:8`) |

---

## Key Diagnostic Findings

### 1. Why `GEO→GEO` Matters (and Where `GEO→FIG` Breaks)
- On pure **`GEO→GEO`** pairs (`1–99` → `1–99`), where no large anthropomorphic/bird figure holds a small appendage, **`HEAD → SUFF` still holds `83.2%` in `DEDUP_10` (`173/35`, `p = 3.8e-23`) and `67.6%` in `UNIQUE_TYPES_DEDUP_10` (`50/24`, `p = 0.0034`)**, and Wave 54 slot ordering holds **`89.0%` (`218/27`) / `82.0%` (`105/23`)**.
- However, **`GEO→FIG` reverses (`14/22 = 38.9%` `ALL_13`, `8/10 = 44.4%` `DEDUP_10`, `7/10 = 41.2%` `UNIQUE_TYPES_DEDUP_10`)**. That tells us **not every Slot-1 assignment is purely abstract syntax**: `200` and `600` obey left-lock behavior when heading a figure-plus-geometric compound (`FIG→GEO` = `100.0%`), but behave differently when appearing *after* a geometric sign.

### 2. Formula Inflation Exposed (`1→3` and `9→5`)
Token-level binomial tests wildly overstate evidence for `1→3` (`55:1`, `p = 1.6e-15`) and `9→5` (`31:0`, `p = 9.3e-10`). Once each distinct block type is counted **once** in `DEDUP_10`, they collapse to **`4:1` (`p = 0.375`)** and **`4:0` (`p = 0.125`)**—driven heavily by a handful of repeated stock formulas (e.g., `380.1.3`). By contrast, **`6→3` (`11:0`), `10→3` (`11:0`), `6→74` (`9:0`), `200→6` (`12:2`), `200→10` (`10:1`), and `sign 3` (`3/59`) / `76` (`1/26`) outer locks remain strongly significant even by unique type.**

### 3. Resolving the `ABAB` / Syllabary vs. Glottography Tension (Wave 57A)
Comparing Rongorongo at **both** granularities against actual **Old Rapa Nui *kaikai* chants** (instead of only 19th-century Bible prose) resolves the apparent contradiction between `NON_MAORI_POLYNESIAN_BENCHMARK.md`, Wave 25, and Wave 57A:

| Corpus | `N` | `V` | Heaps `β` | `H1` | `H2` | `H2/H1` | `AdjRep` | `AA/1k` | `ABAB/1k` | `TTR@1k` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`RR_blocks_DEDUP_10`** | `6,658` | `1,361` | `0.696` | `8.370` | `3.729` | **`0.446`** | `4.16%` | `41.60` | `11.11` | `0.351` |
| **`Kaikai_words`** | `2,508` | `573` | `0.634` | `7.703` | `2.598` | **`0.337`** | `1.16%` | `11.56` | `6.78` | `0.365` |
| **`RR_atoms_DEDUP_10` (Horley)** | `10,209` | `125` | `0.134` | `5.941` | `4.880` | **`0.821`** | `4.45%` | `44.47` | **`19.59`** | `0.094` |
| **`Kaikai_syls`** | `4,985` | `49` | `0.078` | `5.057` | `4.231` | **`0.837`** | `3.93%` | `39.32` | **`40.12`** | `0.047` |

- **Compound blocks** sit squarely near **word-level** Old Rapa Nui (`TTR@1k = 0.351` vs. `0.365`, `H2/H1 = 0.446` vs. `0.337`, though `AdjRep` is `3.6×` higher).
- **Atomic Horley signs** (`V = 125`, `ABAB = 19.59/1k`) sit **between** syllables (`V = 49`, `ABAB = 40.12/1k`) and words (`ABAB = 6.78/1k`)—consistent with a **logosyllabic / compound-logographic** inventory, **not** a pure 45–50-sign CV syllabary.
- **On `8` (*ahi* → *ai*?) and `5` (*hau* → *hau*?):** Neither is treated as a verified phonetic value here; Wave 36 found Old Rapa Nui particle alignment null (`Fwd 0.7228 < Bwd 0.8150, p = 0.6883`), and short 1–2 syllable matches require a full permutation test over the lexicon × particle set.

### 4. Exact Definition Note on Wave 60
Here Wave 60 counts unique **shared 3-block shingle types** across cross-family tablet pairs against a `200`-iteration within-tablet block-order shuffle null (preserving each tablet's exact unigram block frequencies). That differs slightly from the original Wave 60 report's stanza-pair count (`106`, `z = +14.45`), and confirms an even sharper signal: **`92` cross-family 3-block types in `DEDUP_10` vs. `10.39 ± 3.17` null (`z = +25.76, p = 0.005`)**.

### 5. Reproducibility Note
All numbers above are regenerated from scratch via:
```bash
python3 scripts/rerun_waves_dedup_audit.py --rongopy /path/to/rongopy --out-csv data/DEDUP_AUDIT_WAVES42_TO_60.csv
```
