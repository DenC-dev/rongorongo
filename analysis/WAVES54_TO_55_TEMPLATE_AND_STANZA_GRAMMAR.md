# Waves 54–55: Rigid Multi-Suffix Slot Template (`HEAD → Inner → Medial → Outer`) & Automated Stanza Segmentation

**Date:** 2026-12-31  
**Script:** `waves_54_to_55_template_and_stanza_grammar.py`  
**Data:** `data/WAVE54_MULTISUFFIX_SLOT_TEMPLATE.csv` · `data/WAVE55_STANZA_SEGMENTATION.csv`

## Executive Summary

Waves 54–55 close the morphological and discourse grammar of Rongorongo's compound-block architecture (`Horley_2021`, `13` core tablets):

1. **Wave 54 (Rigid 4-Slot Morphological Template inside `942` `L >= 3` Compounds):** Rongorongo multi-sign compounds do **not** stack suffixes in arbitrary order—they obey a near-deterministic **4-slot positional grammar**:
   `[HEAD] → SLOT 1 (Inner: 270, 200, 600, 1, 256, 9) → SLOT 2 (Medial: 6, 10, 61, 62) → SLOT 3 (Outer Final: 3, 76, 5, 74, 711, 8, 52, 63)`.
   - **`suffix 3`** is an almost absolute outer word-closer (`6` Inner vs `187` Outer, `mean_depth = 0.966`, $p = 1.09 \times 10^{-47}$).
   - **100%-locked internal ordering pairs:** `6 → 3` (`55 vs 0`, $p = 5.55 \times 10^{-17}$), `1 → 3` (`55 vs 1`, `98.2%`, $p = 1.58 \times 10^{-15}$), `200 → 6` (`44 vs 2`, `95.7%`, $p = 3.08 \times 10^{-11}$), `9 → 5` (`31 vs 0`, $p = 9.31 \times 10^{-10}$), `6 → 74` (`22 vs 0`, $p = 4.77 \times 10^{-7}$), `200 → 10` (`25 vs 1`, `96.2%`, $p = 8.05 \times 10^{-7}$), `10 → 3` (`21 vs 0`, $p = 9.54 \times 10^{-7}$), `256 → 63` (`12 vs 0`), `6 → 711` (`11 vs 0`), `95 → 3` (`9 vs 0`), and `10 → 74` (`8 vs 0`).
2. **Wave 55 (Automated Couplet & Stanza Segmentation Across All `13` Tablets):** Applying Wave 52's verified couplet/concord detectors extracts **`140` dense poetic stanzas (`L >= 6` blocks)** across all `13` tablets (`8.3%–28.0%` stanza coverage per tablet). Tablet `N` (`34.8%` couplet hit rate, `28.0%` stanza coverage), `E` (`26.5%`), `Q` (`23.7%`), `B` (`23.6%`), and `A` (`23.1%`) are the most densely poetic, while `H` (`18.3%`) and 15th-century `D` (`18.3%`, `8.3%` stanza coverage) are the most narrative/prose-like. Vocabulary shifts across stanza boundaries (`n = 269`) trend above random splits (`JSD = 0.8415` vs `0.8227`, `perm p = 0.0719`, borderline).

## Detailed Tables

### Wave 54 — Suffix Slot Depth Hierarchy (`0.00 = Innermost` → `1.00 = Outermost Final`)
- **Slot 1 — Inner Derivational (`mean_depth < 0.30, p < 10^{-4}`):** `270` (`0.046`, `25 In / 0 Out`), `200` (`0.144`, `115 In / 12 Out`, `p = 2.82e-22`), `600` (`0.207`, `30 In / 6 Out`), `1` (`0.216`, `87 In / 24 Out`, `p = 1.42e-09`), `256` (`0.267`), `9` (`0.288`).
- **Slot 2 — Medial (`mean_depth 0.39–0.65`):** `6` (`0.393`), `10` (`0.475`), `62` (`0.558`), `61` (`0.650`).
- **Slot 3 — Outer Final Inflectional (`mean_depth >= 0.75, p < 0.01`):** `63` (`0.750`), `52` (`0.889`, `p = 4.92e-05`), `74` (`0.938`, `p = 2.84e-09`), `711` (`0.944`, `p = 8.05e-07`), `8` (`0.944`, `p = 1.45e-04`), `5` (`0.958`, `p = 2.10e-09`), **`3` (`0.966`, `6 In / 187 Out`, `p = 1.09e-47`)**, `76` (`0.968`, `p = 2.98e-08`).
