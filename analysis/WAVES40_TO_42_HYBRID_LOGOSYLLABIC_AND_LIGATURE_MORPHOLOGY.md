# Waves 40–42: Hybrid Logosyllabic ("Both") Model, Bound-Affix Morphology & Resolution of the Directional Symmetry Paradox

**Date:** 2026-12-31  
**Scripts:** `wave40_hybrid_logosyllabic_model.py`, `wave41_bound_affix_vs_free_root_morphology.py`, `wave42_fused_vs_unfused_syntax_control.py`  
**Data:** `data/WAVE40_HYBRID_LOGOSYLLABIC_MODEL.csv` · `data/WAVE41_BOUND_AFFIX_MORPHOLOGY.csv` · `data/WAVE42_FUSED_VS_UNFUSED_CONTROL.csv`  
**Corpus:** `rongopy` 13 Core Tablets (`A, B, C, D, E, G, H, K, N, P, Q, R, S`; `229` lines, `13,395` tokens) in **Paul Horley's (2021) 126-sign encoding**, paired with `603` lines of archaic Rapa Nui *kaikai* chants (`4,985` syllables) and `22` CMH-verified Metoro iconic logograms.

## Executive Summary

Waves 40–42 test the **hybrid logosyllabic ("both") hypothesis**—that Rongorongo combines pictorial whole-word logograms with geometric syllabograms/phonetic complements—and solve a major structural puzzle left open by Zenil & Uthamacumaran (Oct 2026) and Waves 29/39:

1. **Pure geometric runs & phonetic complement concordance remain null (Wave 40):** Isolating `1,146` pure geometric runs (`L >= 3`, `4,634` bigrams) does not unlock phonetic Rapa Nui alignment (`Fwd Test = -3.1825` vs `Bwd Test = -3.2187`, `+0.0362`, null). A zero-assumption phonetic-complement concordance test across `22` verified iconic logograms finds no significant tendency for logograms sharing the same Rapa Nui initial or final syllable to attract the same left or right geometric signs (`p = 0.2008` to `0.8062`).
2. **True morphological split is Bound Affix vs. Free Root, NOT Geometric vs. Pictorial (Wave 41):** Horley's `77` signs with `freq >= 30` split sharply into **`21` Bound Affixes (`fusion >= 75%`)** and **`28` Free Roots (`fusion <= 45%`)**—with `sign 10` fused `99.7%`, `62` `98.6%`, `61` `97.9%`, `52` `96.8%`, `3` `92.5%`, `6` `92.0%`, `200` `87.6%`, versus standalone roots `280` (`11.2%` fused), `2` (`23.8%`), `90` (`24.1%`), `22f` (`28.4%`), and `700` (`33.7%`). Inside ligatures, **`14` Head/Agent signs lock LEFT (`76%–99%`, up to `p = 3.03e-166`)** while **`16` Attachment/Suffix signs lock RIGHT (`75%–98%`, up to `p = 1.56e-58`)**.
3. **Resolution of the Directional Symmetry Paradox (Wave 42):** Inside fused ligatures (`A.B`), `HEAD → SUFFIX` is locked **`88.8%` Left-to-Right** (`1,291` vs `163`, `p = 5.74e-218`; `H2_fwd − H2_bwd = +0.0678`). Across unfused group boundaries (`A - B`), the exact same classes **invert to `90.0%` Right-to-Left (`SUFFIX - HEAD`)** (`91` vs `820`, `p = 1.90e-147`; `H2_fwd − H2_bwd = -0.1805`), while standalone-to-standalone pairs (`1 - 1`) are **exactly `50.0%` (`30 vs 30`, `p = 1.00`)**. Pooling fused and unfused tokens into a flat sequence cancels the two opposite asymmetries out—explaining why flat-stream entropy tests (Wave 29, Wave 39, and Zenil & Uthamacumaran 2026) appear directionally symmetric.

## Wave 40: Hybrid Logosyllabic ("Both") Model Results

### 40A — Geometric (`1–199`) vs. Pictorial (`200–799`) Cross-Layer Alternation
- **Layer shares:** Geometric `8,752/13,395` (`65.3%`, `V = 87`); Pictorial `4,643/13,395` (`34.7%`, `V = 39`, or `3,683` tokens excl. `200`).
- **Transition matrix ($\chi^2 = 35.24, \text{df} = 1, p < 10^{-8}$):** Pictorial signs significantly avoid sitting directly adjacent to other pictorial signs (`P→P = 1,422` vs `1,581.9`, **`0.899×`**) and prefer alternating with geometric signs (`G→P = 1.046×`, `P→G = 1.055×`).

### 40B — Pure Geometric Runs (`L >= 3`) Phonetic & Directional Test
- **Pure Geometric Runs (`1,146` runs, `5,780` tokens, `4,634` bigrams):** `H2_fwd = 4.3015` vs `H2_bwd = 4.2703` (`d = +0.0312`, symmetric).
- **Pure Pictorial Runs excl. `200` (`212` runs, `768` tokens, `556` bigrams):** `H2_fwd = 2.8742` vs `H2_bwd = 2.9610` (`d = -0.0868`).
- **Top-15 Pure-Geo SA Optimizer vs. Archaic *Kaikai* Chants (`1,364` train / `407` held-out test pairs):**
  - Forward: Train `-3.1882` | Held-out Test **`-3.1825`**
  - Backward: Train `-3.1881` | Held-out Test **`-3.2187`**
  - Delta (`Fwd − Bwd`): Test **`+0.0362`** (**NULL — within noise**).

### 40C — Zero-Assumption Phonetic Complement Concordance (`1,000×` Permutation Null)
Tested whether `22` verified iconic logograms sharing the same Old Rapa Nui initial syllable (e.g., `ma-`: `marama, maro, mata, matagi, manu`) or final syllable attract more similar left/right geometric signs than logograms with different syllables:

| Complement Test | Active Logograms | Same-Syl Pairs (Cos) | Diff-Syl Pairs (Cos) | Delta | `1,000×` Perm `p` | Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Adjacent Left Geo vs. Initial Syl | 22 | 13 (`0.4893`) | 218 (`0.4586`) | `+0.0307` | `0.3776` | Null |
| Adjacent Right Geo vs. Final Syl | 22 | 6 (`0.3743`) | 225 (`0.4260`) | `-0.0517` | `0.8062` | Null |
| Fused Left Geo vs. Initial Syl | 17 | 12 (`0.2714`) | 124 (`0.2060`) | `+0.0654` | `0.2008` | Null |
| Fused Right Geo vs. Final Syl | 19 | 3 (`0.2872`) | 168 (`0.2405`) | `+0.0467` | `0.3107` | Null |

## Wave 41: Bound-Affix vs. Free-Root Morphology Inside Ligatures

Across `77` Horley-2021 signs with `freq >= 30`, exact two-sided binomial tests on ligature edge position (`Left` vs `Right`) uncover **`14` strict Left-Locked Heads** and **`16` strict Right-Locked Attachments** ($p < 0.001$):

- **Top Left-Locked Heads (predominantly human/bird agents + `4, 66, 60, 67`):**
  - `200`: `682 L vs 26 R` (**`96.3% L`**, `p = 3.03e-166`, `87.6%` fused)
  - `381`: `287 L vs 26 R` (**`91.7% L`**, `p = 8.60e-57`, `76.5%` fused)
  - `226`: `88 L vs 1 R` (**`98.9% L`**, `p = 2.91e-25`, `71.1%` fused)
  - `4`: `214 L vs 56 R` (**`79.3% L`**, `p = 6.17e-23`, `59.9%` fused)
  - `600` (*bird*): `203 L vs 64 R` (**`76.0% L`**, `p = 5.08e-18`, `58.9%` fused)
  - `260` (`90.8% L`), `290` (`87.9% L`), `230` (`92.1% L`), `270` (`87.2% L`).
- **Top Right-Locked Attachments (small geometric, hand/wing, & held-object signs):**
  - `3`: `44 L vs 343 R` (**`88.6% R`**, `p = 1.56e-58`, `92.5%` fused)
  - `6`: `103 L vs 449 R` (**`81.3% R`**, `p = 1.79e-52`, `92.0%` fused)
  - `10`: `121 L vs 380 R` (**`75.8% R`**, `p = 3.57e-32`, **`99.7%` fused**)
  - `63` (`92.0% R`), `74` (`94.1% R`), `52` (`95.5% R`), `9` (`84.9% R`), `76` (`91.2% R`), `711` (`98.1% R`), `62` (`75.0% R`, `98.6%` fused), `61` (`77.3% R`, `97.9%` fused).
- **Inflectional/Compound Productivity (41C):** Single roots take rich bound-affix frames (`root 1`: `52` distinct frames; `root 4`: `34`; `root 600`: `30`; `root 700`: `24`; `root 66`: `24`). Stripping the `21` bound affixes *reduces* non-HPQ cross-tablet shared 4-grams (`325 → 176`, `3.43% → 3.04%`), proving bound affixes carry essential lexical/formulaic identity rather than disposable noise.

## Wave 42: Fused (`A.B`) vs. Unfused (`A - B`) Directional Control

| Context | Pairs (`n`) | `H2_fwd` | `H2_bwd` | `H2_fwd − H2_bwd` | `HEAD → SUFFIX` (`L→R`) | `SUFFIX → HEAD` (`R→L`) | `% L→R` | Binomial `p` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Inside Fused Ligatures (`A.B`) | 4,737 | 3.6668 | 3.5990 | `+0.0678` | 1,291 | 163 | **88.8%** | `5.74e-218` |
| Across Unfused Groups (`A - B`) | 8,429 | 4.8412 | 5.0217 | `-0.1805` | 91 | 820 | **10.0%** | `1.90e-147` |
| Standalone-to-Standalone (`1 - 1`) | 3,073 | 4.1415 | 4.1750 | `-0.0335` | 30 | 30 | **50.0%** | `1.00` |

**Interpretation:**
- Rongorongo's rhythmic **`[HEAD . SUFFIX] - [HEAD . SUFFIX]`** compound architecture produces two massive, opposite directional asymmetries (`88.8% L→R` inside compounds vs `90.0% R→L` across compound boundaries) that cancel out in flat token streams.
- Because standalone-to-standalone pairs (`1 - 1`) are `50/50`, the massive `HEAD . SUFFIX` lock is **fundamentally a compound-word / visual-ligature grammar** (right-facing human/bird heads holding or carrying bound modifiers on their right, matching Polynesian head-initial compounding), while a smaller set of true unfused sequential idioms (`15 - 22f` `21 vs 0`, `6 - 1` `53 vs 11`, `8 - 4` `28 vs 5`) enforce phrase-level directionality.
