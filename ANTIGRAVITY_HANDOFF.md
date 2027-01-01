# Antigravity Handoff — Rongorongo Computational Lab (Synced Through Dedup Audit)

**Repository:** `DenC-dev/rongorongo` (`main` branch)  
**Key Files Already Present & Tested:**
- `rongorongo_lab.py` (`--self-test` passes)
- `rongorongo_explorer.html` (offline interactive dashboard, synced to `DEDUP_10` audit & verified `rongopy` Horley `Db2`)
- `scripts/rerun_waves_dedup_audit.py` (zero-dependency rerun of Waves 42, 54, 56–60 against `jgregoriods/rongopy`)
- `data/DEDUP_AUDIT_WAVES42_TO_60.csv` & `analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md`

---

## Verified State (After `DEDUP_10`, `UNIQUE_TYPES`, and `GEO→GEO` Controls)

**Survived strict controls (safe to claim):**
1. **Wave 42 (`HEAD → SUFF` asymmetry):** `DEDUP_10` `88.8%` inside (`983/124`) vs. `9.8%` across (`65/598`); pure `GEO→GEO` holds at `83.2%` (`173/35`) and `67.6%` (`50/24`, `p = 0.0034`) by unique block type.
2. **Wave 54 (4-slot template):** `DEDUP_10` `90.7%` (`359/37`), `UNIQUE_TYPES` `85.5%` (`194/33`, `p = 6.2e-29`), `GEO→GEO` `89.0%` / `82.0%`. Outer locks `3` (`3/59`), `76` (`1/26`), and pairs `6→3` (`11:0`), `10→3` (`11:0`), `6→74` (`9:0`) survive unique-type testing.
3. **Wave 58 (Slot-3 mutual exclusion & concord):** `99.13%` exclusion in `DEDUP_10` (`11/15` zero pairs, `5/572`). Concord holds for `3` (`d1 z=+9.57, d2 z=+6.23`), `10` (`+6.87, +5.26`), `6` (`d2 z=+4.72; d1 +1.11`), `40` (`d1 +3.33`), `9` (`d1 +2.71`), `63` (`+2.51, +2.24`).
4. **Wave 60 (Cross-family echoes):** `92` unique cross-family 3-block shingle types in `DEDUP_10` vs. `10.39 ± 3.17` null (`z = +25.76, p = 0.005`; top: `E↔H:9, H↔R:9, A↔H:8, B↔G:8`).
5. **Wave 57A typology resolved:** `RR_blocks` (`DEDUP_10`: `H2/H1=0.446, β=0.696, TTR@1k=0.351`) track *kaikai* words (`0.337, 0.634, 0.365`). Horley atoms (`V=125, ABAB=19.59/1k`) sit *between* *kaikai* syllables (`V=49, 40.12/1k`) and words (`6.78/1k`) — incompatible with a pure ~45–50-sign CV syllabary.

**Weakened / Open / Do NOT Overclaim:**
- **Wave 54 `GEO→FIG` reverses** (`38.9%` `ALL_13`, `44.4%` `DEDUP_10`, `41.2%` `UNIQUE`) — Slot-1 assignments of `200`/`600` need a physical 2D/3D spatial-layout control.
- **Wave 54 pairs `1→3` and `9→5` are formula-inflated:** Collapse to `4:1` (`p = 0.375`) and `4:0` (`p = 0.125`) in `UNIQUE_TYPES_DEDUP_10`.
- **Wave 56 (Tablet `D`):** Proves *grammatical uniformity* (`90.7%` `rongopy` `D`, `17/0` slot order), **not** pre-contact invention (old-wood driftwood reuse remains open).
- **Wave 57B (9 dual-function signs):** All `9/23` stay at `16–54` distinct heads in `DEDUP_10`, proving suffix productivity — **not** full glottography or phonetic rebus. Do **not** cite `8 = ai?` or `5 = hau?` without a full lexicon × particle permutation null (`Wave 36` was null).
- **Wave 59 (Recto vs. Verso genre shift):** Weakens from `χ² = 10.03, p = 0.040` (`ALL_13`) to borderline **`χ² = 8.73, p = 0.0683` (`DEDUP_10`)**.
- **Wave 61 (CV on Barthel 1958 drawings):** `Pure CV AUROC = 0.5818` (`Joint = 0.4882`).

---

## Mandatory Rules for Any Continuation Agent

1. Report **`DEDUP_10` and `UNIQUE_TYPES`** numbers alongside `ALL_13` — never cite raw token-level binomial p-values alone on repeated formulas.
2. Enforce **`Fwd > Bwd` + permutation nulls** for every phonetic or sequential claim.
3. Separate **Metoro pictorial labels** from proven **phonetic readings**.
4. Do not commit unverified presets or hardcoded summary metrics without a reproducible script in `scripts/`.

## Next High-Value Tasks

1. Test physical 2D/3D attachment layout on high-res tablet photographs / Lastilla-Ferrara Tablet `D` renders to explain the **`GEO→FIG` reversal** (`41–44%`).
2. Run a full permutation null over *all* Metoro words × *all* Old Rapa Nui grammatical particles before making any rebus claims for `8`, `5`, `3`, or `6`.
3. Update `analysis/PREPRINT_RONGORONGO_BENCHMARK_2026.md` with the `DEDUP_10` / `UNIQUE_TYPES` / `GEO→GEO` table and check in any remaining historical Wave 1–55 reproduction scripts.
