# Hybrid Parallel-Witness & Calibrated Context Restoration of Damaged Rongorongo Glyphs (`CEIPP`)

**Repository:** `DenC-dev/rongorongo` (`main`)  
**Date:** 2026-12-31  
**Corpus:** Full `CEIPP` Barthel transliteration (`283` lines, `14,821` atomic tokens: `13,375` clean [`90.24%`], `610` uncertain `?` [`4.12%`], `443` damaged `!` [`2.99%`], `393` illegible/missing `000` [`2.65%`]).  
**Companion Dataset:** `data/DAMAGED_GLYPH_RESTORATIONS_CEIPP.csv` (**1,446** confidence-scored restorations covering every `000`, `!`, and `?` token in `CEIPP`).

---

## 1. Methodology & 5-Fold Empirical Calibration

Each damaged, uncertain, or missing slot is evaluated by a two-tier engine:
1. **Tier 1 (`TIER1_PARALLEL`):** Searches all *other* tablets for an undamaged witness matching a strict 3-sign flanking signature (`(L2, L1, _, R1)` or `(L1, _, R1, R2)`).
2. **Tier 2 (`TIER2_CONTEXT`):** Falls back to a bidirectional interpolated n-gram context model $P(c \mid L_2, L_1, R_1, R_2)$ trained on all `13,375` clean tokens.

Before restoring any damaged glyph, we ran **5-fold cross-validation across all 13,375 clean tokens** to measure exact empirical accuracy by confidence tier:

| Calibration Tier | Held-Out Clean Tokens ($n$) | Empirical Top-1 Accuracy | Empirical Top-3 Accuracy |
| :--- | :---: | :---: | :---: |
| **`TIER1_PARALLEL`** | 2,456 | **55.2%** | **59.1%** |
| **`TIER2_HIGH (>= 0.50)`** | 1,040 | **41.5%** | **48.6%** |
| **`TIER2_MED (0.25–0.49)`** | 4,356 | 17.3% | 30.7% |
| **`TIER2_LOW (< 0.25)`** | 5,523 | 9.7% | 19.4% |
| **Overall Hybrid Engine** | **13,375** | **23.0%** | **32.7%** |

Adding Tier-1 parallel witnesses lifts overall Top-1 prediction from `18.68%` (context-only) to **`23.0%`**, with monotonic empirical calibration across all four tiers.

---

## 2. Restoration & Epigraphic Audit Summary (`1,446` Target Slots)

| CEIPP Status | Tier | Slots ($n$) | Confirmed Top-1 | Confirmed Top-3 | Alternative / Imputed |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`MISSING_000`** | `TIER1_PARALLEL` | **20** | — | — | **20 imputed** |
| **`MISSING_000`** | `TIER2_CONTEXT` | 373 | — | — | 373 imputed |
| **`DAMAGED_BANG` (`!`)** | `TIER1_PARALLEL` | **142** | **93 (`65.5%`)** | **7** (`70.4%` cum.) | 42 alternatives |
| **`DAMAGED_BANG` (`!`)** | `TIER2_CONTEXT` | 301 | 44 (`14.6%`) | 34 | 223 alternatives |
| **`UNCERTAIN_Q` (`?`)** | `TIER1_PARALLEL` | **68** | **22 (`32.4%`)** | **1** (`33.8%` cum.) | 45 alternatives |
| **`UNCERTAIN_Q` (`?`)** | `TIER2_CONTEXT` | 542 | 65 (`12.0%`) | 42 | 435 alternatives |

**Key Epigraphic Validation:** On Tier-1 parallel passages, Barthel/CEIPP's damaged (`!`) readings match the undamaged parallel witness **`65.5%`** of the time (`70.4%` Top-3), whereas doubtful (`?`) readings match only **`32.4%`** of the time—quantitatively validating Barthel's internal uncertainty hierarchy and flagging **`87` specific `!`/`?` readings** (`42` `!` + `45` `?`) where a parallel tablet supplies a concrete alternative for visual re-inspection on 3D meshes / Horley (2021) tracings.

---

## 3. Selected Highest-Confidence Missing (`000`) Restorations (Tier-1 Parallel Consensus)

| Target Locus | Flanking Context (`L2-L1 [000] R1-R2`) | Restored Sign | Agreement | Parallel Witness(es) |
| :--- | :--- | :---: | :---: | :--- |
| **`Hv01:7`** | `301-027 [000] 011-078` | **`700`** | 1.00 | `Pv03:35; Qv04:17` (2 tablets) |
| **`Sa02:35`** | `601-062 [000] 001-062` | **`006`** | 1.00 | `Hr03:29; Hr03:32; Pr03:16` (2 tablets) |
| **`Pv05:55`** | `200-063 [000] 215-001` | **`346`** | 1.00 | `Hv03:46` |
| **`Qr02:52`** | `069-200 [000] 670-077` | **`055`** | 1.00 | `Hr03:12` |
| **`Gr01:39`** | `001-010 [000] 007` | **`200`** | 1.00 | `Kr02:11` |
| **`Br01:60`** | `095-001 [000] 069` | **`076`** | 1.00 | `Ia07:59` |
| **`Gv01:43`** | `076-022 [000] 062-001` | **`530`** | 1.00 | `Ia13:62` |
| **`Ca05:4`** | `005-001 [000] 001-073` | **`607`** | 1.00 | `Ra04:5` |
| **`Oa05:9`** | `037-001 [000] 607-048` | **`009`** | 1.00 | `Ab01:38` |
| **`Sa06:45`** | `002-034 [000] 003-000` | **`306`** | 1.00 | `Ev01:8` |

The full 1,446-row restoration table—including Top-3 candidates, probabilities, and witness citations—is stored in `data/DAMAGED_GLYPH_RESTORATIONS_CEIPP.csv`.
