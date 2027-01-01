# Waves 51–53: Compound-Block Grammar, Selectional Restrictions & Poetic Couplet Syntax

**Date:** 2026-12-31  
**Script:** `waves_51_to_53_compound_grammar.py`  
**Data:** `data/WAVE51_HEAD_SUFFIX_SELECTION.csv` · `data/WAVE52_POETIC_COUPLET_GRAMMAR.csv` · `data/WAVE53_COMPOUND_PHRASE_SYNTAX.csv`

## Executive Summary

Waves 51–53 analyze Rongorongo's grammar directly at the **`[HEAD . SUFFIX]` compound-block level** (established in Waves 41–49), uncovering three strong grammatical laws across `3,641` multi-sign compounds and `8,658` compound blocks:

1. **Wave 51 (`HEAD × SUFFIX` Selectional Restrictions):** Rongorongo suffixes cleanly separate into **Universal Grammatical Inflections**—led by `3` (`55` distinct heads, `H = 4.74` bits, `46.6% ANIM / 46.6% GEO / 6.7% OBJ`, $\chi^2 = 2.1$) and `52` ($\chi^2 = 0.3$)—versus **Class-Locked Affixes**: `1` (`65.6%` Animate heads, $\chi^2 = 18.6$), `63` (`64.4%` Animate, $\chi^2 = 11.9$), `430` (`90.9%` Geometric heads, $\chi^2 = 44.0$), `8` (`65.4%` Geometric, $\chi^2 = 12.6$), and `69` (`20.0%` Object `700–799` heads vs `5.1%` baseline = **`3.9×` lift**, $\chi^2 = 33.4$).
2. **Wave 52 (Poetic Couplet & Agreement Grammar — `z = +25.24`):** Testing `500×` within-line permutation nulls across lags `d = 1..4` reveals two distinct grammatical mechanisms:
   - **Adjacent Suffix Agreement (`d = 1`):** `DiffHEAD_SameSUFFIX` (`[H1.S] [H2.S]`) surges to **`1.91×` lift (`z = +11.22, p = 0.0020`)**—adjacent words sharing the same bound suffix (grammatical concord / parallel list inflection).
   - **2-Beat & 4-Beat Alternating Couplets (`d = 2, 4`):** At `d = 2`, `Exact_Block_Repeat` (`A X A Y`) explodes to **`569` vs `225.4` null (`2.52×` lift, `z = +25.24, p = 0.0020`)** alongside `SameHEAD_DiffSUFFIX` inflectional parallelism (`1.53×`, `z = +8.68`), rebounding again at `d = 4` (`1.59×`, `z = +9.59`).
3. **Wave 53 (6-Class Compound Phrase Syntax):** Compounds strongly cluster into homogeneous grammatical runs (`GEO_COMP × 3`: **`2.69×, z = +13.14`**; `OBJ_COMP × 2`: **`4.68×, z = +7.21`**; `OBJ_BARE × 2`: **`2.35×, z = +6.11`**) punctuated by symmetric alternating 3-slot poetic frames (`ANIM_BARE → GEO_BARE → ANIM_BARE`: **`1.67×, z = +5.41`**; `GEO_BARE → OBJ_BARE → GEO_BARE`: **`1.57×, z = +4.40`**).

## Detailed Results

### Wave 51 — Top Suffix Selectional Profiles (`3,641` compounds; Baseline: `48.6% ANIM / 46.3% GEO / 5.1% OBJ`)
- **Universal Inflections:** `3` (`n=343`, `55` heads, $\chi^2=2.1$), `61` (`n=126`, `31` heads, $\chi^2=2.5$), `9` (`n=107`, `36` heads, $\chi^2=3.4$), `74` (`n=95`, `31` heads, $\chi^2=3.2$), `52` (`n=85`, `28` heads, $\chi^2=0.3$), `711` (`n=53`, `21` heads, $\chi^2=4.2$).
- **Animate-Locked (`200–699`):** `1` (`65.6%`, $\chi^2=18.6$), `63` (`64.4%`, $\chi^2=11.9$), `76` (`61.6%`, $\chi^2=6.5$).
- **Geometric-Locked (`1–199`):** `430` (`90.9%`, $\chi^2=44.0$), `8` (`65.4%`, $\chi^2=12.6$), `5` (`62.5%`, $\chi^2=6.3$).
- **Object-Locked (`700–799`):** `69` (`20.0%` vs `5.1%` baseline = `3.9×` lift, $\chi^2=33.4$).

### Wave 52 — Couplet & Concord Grammar (`500×` Within-Line Permutation Null)

| Lag (`d`) | `Exact_Block_Repeat` (`lift`, `z`) | `SameHEAD_DiffSUFFIX` (`lift`, `z`) | `DiffHEAD_SameSUFFIX` (`lift`, `z`) |
| :---: | :---: | :---: | :---: |
| `d = 1` | `1.45×` (`z = +7.71`) | `1.38×` (`z = +6.07`) | **`1.91×` (`z = +11.22`)** |
| **`d = 2`** | **`2.52×` (`z = +25.24`)** | **`1.53×` (`z = +8.68`)** | `1.59×` (`z = +6.87`) |
| `d = 3` | `1.42×` (`z = +6.98`) | `1.23×` (`z = +3.66`) | `1.57×` (`z = +6.74`) |
| **`d = 4`** | **`1.59×` (`z = +9.59`)** | **`1.35×` (`z = +5.53`)** | `1.26×` (`z = +3.08`) |
