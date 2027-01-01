# Antigravity Handoff — Rongorongo Computational Lab (Synced Post–Round 1 Swarm)

**Repository:** `DenC-dev/rongorongo` (`main` branch)  
**Updated:** `2026-12-31`  
**Core Entry Points:**
- `rongorongo_explorer.html` — zero-dependency offline dark UI dashboard (synced to ALL Round 1 swarm corrections; `node --check` verified)
- `rongorongo_lab.py` — interactive CLI (`--self-test` passes)
- `analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md` — concise Round 1 synthesis of all 5 workstreams
- `analysis/PREPRINT_RONGORONGO_BENCHMARK_2026.md` — fully reconciled preprint manuscript draft
- `docs/SUBMISSION_CHECKLIST.md` — publication readiness checklist (arXiv `cs.CL`, *LT4HALA*, *Cryptologia*, *Rapa Nui Journal*)
- `docs/FSU_LIBRARY_ACQUISITION_QUEUE.md` — prioritized one-sweep FSU Libraries SSO checklist

---

## Verified State (After Round 1 Swarm: 5-Fold CV, Position-Preserving Nulls, Rebus Falsification & Cross-Encoding Audit)

### Survived Every Control (Safe to Claim)
1. **Unsupervised 5-fold CV Bradley–Terry slot order** ([`SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md`](analysis/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md)):
   - Held-out tokens **`80.9%` (`568/702`, `z = +15.77, emp_p = 0.002`)**, `DIFF_RAW` **`79.2%`**, unique types **`78.6%` (`423/538`)**, **strictly unseen block types `76.2%` (`337/442`)**.
   - Fold stability `ρ = 0.9285`; vs. hardcoded W54 `ρ = 0.8867 (p = 1e-6)`. Discovered outer signs missed by W54/57: **`37` (`bt = +3.868`)**, **`77` (`bt = +1.675`)** (and inner `66, 678, 999, 69`).
   - Out-of-sample **Tablet `D`** scores **`26/29 = 89.7%` (`z = +3.96, emp_p = 0.001`)** vs. `OTHER_9` `80.9%` (Fisher `p = 0.332`) despite `94.4%` unseen `L ≥ 3` blocks *(old-wood carving-date caveat remains open)*.
2. **Wave 42 (`HEAD → SUFF`) & Wave 54 core pairs:**
   - `DEDUP_10` inside `.`: `88.8%` (`983/124`) / `82.1%` unique (`335/73`); pure `DIFF_RAW GEO→GEO`: **`82.4%` (`164/199, p = 3.7e-21`)** / `66.2%` unique (`p = 0.0086`); across `-`: `9.8%`.
   - W54 unique-type survivors: `6→3` (`11:0`), `10→3` (`11:0`), `6→74` (`9:0`), outer locks `3` (`3/59`) & `76` (`1/26`).
3. **`GEO→FIG` reversal completely solved:**
   - `100%` of OK pairs (`8/8` `DEDUP_10`, `14/14` `ALL_13`) are `6/10 → 711` (`711` is a pure Slot-3 outer suffix, `bt = +3.609`, misbucketed as `FIG` because `711 ≥ 200`).
   - `6/10` `DEDUP_10` violations are `SAME_RAW` Horley bilateral-arm circumfixes (`211, 214, 215, 252, 255 → X.FIG.X`); `4/10` are genuine `DIFF_RAW` (zero involve `600`). Copy tablet **`P`** drove `10/22` (`45.5%`) of `ALL_13` violations.
   - `200` (`71%` head, `45%` sub-compound head) ≠ `600` (`40%` standalone, `91%` terminal after `DIFF_RAW GEO`, `0` viols); `256` is dual-class (`37/30/32%`).
4. **Harris unsupervised boundary discovery — INVERTED polarity vs. spoken Rapa Nui** ([`SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.md`](analysis/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.md)):
   - `DEDUP_10` 10-tablet LOTO CV (dash-stripped): `−PMI = 0.5884 (z = +15.1, circ_z = +14.4)`, `BE_comb = 0.5822 (z = +15.6)`, **10/10 held-out tablets** & all 4 graphic strata (incl. `GEO→GEO` `BE_bwd = 0.6148`).
   - **Polarity inversion:** RR **`BE_bwd = 0.6352 >> BE_fwd = 0.4996`** vs. *kaikai* **`BE_fwd = 0.6025 > BE_bwd = 0.5372`**.
5. **Cross-encoding robustness (ligature dots `.` are load-bearing)** ([`SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md`](analysis/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md)):
   - `Horley_2021` (`88.8% / 90.7% / 99.13% / W60 z=+23.70`), `Barthel_Raw_Base` (`85.8% / 91.7% / 99.19% / z=+26.20`), `phspaelti_RR_corpus` A–F (`85.2% / 35.8% [65.5% excl. 5↔9] / 99.20% / z=+5.67`).
   - Stripping `.` (`rongopy_simple`) collapses `W42` to **`57.3%`**.
6. **Wave 57A typology & Wave 60 echoes:** `RR_blocks_DEDUP_10` (`H2/H1=0.446, β=0.696, TTR@1k=0.351`) tracks *kaikai* words (`0.337, 0.634, 0.365`); `W60` `92` unique cross-family 3-block shingle types (`z = +25.76, p = 0.005`).

### Corrected / Falsified / Do NOT Overclaim
- **W58 Slot-3 mutual exclusion (`99.13%` `DEDUP_10`):** Pure **single-slot positional competition**, *NOT* an extra semantic taboo — fails **position-preserving null** (`pos_E = 2.64, O/E = 1.894, p = 0.964`; disc. top-6 `pos_E = 1.51, O/E = 1.328, p = 0.824`).
- **ALL Metoro-gloss → Rapa Nui phonetic-particle rebus claims (`8: ahi→ai`, `5: hau→hau`, `3: maro`, `6: rima`):** **FALSIFIED** across all 4 nulls ([`SWARM_REBUS_PARTICLE_NULL_TEST.md`](analysis/SWARM_REBUS_PARTICLE_NULL_TEST.md)). Keep Metoro glosses strictly pictorial.
- **ALL 3 external phonetic grids:** **`Alba-Research`** (circular leakage, `20/48` vowels, `KAIKAI len≥4 Fwd 1.60% < Bwd 2.73%`, CV alt `p = 0.327`), **`kmasterfleek`** (`ROUSSEL` & `KAIKAI Fwd < Bwd`), and **`rongorongo-lab`** (`len≥4 p = 0.774`, bigrams `8 < 9`) are **FALSIFIED / NULL**.
- **Sign `70`:** Suffix-like (`rel_pos = 0.697, EOS = 0.667`), **NOT** a block-initial opener (only **`4`** is truly block-initial, `BOS = 0.739`).
- **Kober/Ventris flanking minimal pairs (`L [X] R`):** `~3×` *fewer* than random (`25` vs. `73.05 ± 9.13, z = −5.26`; single cross-family `SLOT3↔SLOT3`: `G-N Gr5:20|Na3:2 381.1.3↔381.1.52`).
- **W54 `1→3` & `9→5`:** Formula-inflated (`4:1, p = 0.375` and `4:0, p = 0.125` in `UNIQUE_TYPES_DEDUP_10`).
- **W59 Recto vs. Verso:** Weakens to borderline **`χ² = 8.73, p = 0.0683` (`DEDUP_10`)**.
- **Second lunar calendar:** None across the other 9 independent `DEDUP_10` tablets (`REGULAR_CV = 0, TALLY_RUN = 0` BH-FDR; localized motifs only).
- **Transcription bugs to remember:**
  - `rongopy C.csv` **omits `040-390.041`** between `Ca7–Ca8` (23 vs. 26 crescents).
  - `phspaelti A.xml` writes `Aa7` `025a.009:005j` reversed as `025a.005j.009` (`24×`).
  - `rongopy D.csv Da8` contains lacuna `(10-20)!*` (strip before parsing).
  - `rongopy` holds 13 tablets `A–S` (no `I` or `T`).

---

## Mandatory Rules for Any Continuation Agent

1. Report **`DEDUP_10` + `UNIQUE_TYPES` + `ALL_13`** — never rely on raw token-level binomial p-values alone.
2. Enforce **`Fwd > Bwd` + position-/class-/multiplicity-preserving permutation nulls** (`≥500` shuffles) for every phonetic or sequential claim.
3. Keep **Metoro pictorial labels** strictly separated from phonetic decipherment claims.
4. Keep `research_materials/` untracked (copyrighted downloads; `.gitignore` contains `*`).
5. Verify JS syntax via `node --check` whenever editing `rongorongo_explorer.html`.

## Active Round 2 & Next High-Value Tasks

1. **In progress (Round 2 swarm):** 25-tablet + Santiago Staff audit (`@kuba-staff-audit`), IDS Rapa Nui 238 + Kieviet (2017) phonemic benchmark (`@kieviet-ids-lex`), and Mamari multi-transcription + 2024–2026 literature audit (`@calendar-deep-dive`).
2. **User action (highest leverage):** Pull **Tier 1 P0** sources from [`docs/FSU_LIBRARY_ACQUISITION_QUEUE.md`](docs/FSU_LIBRARY_ACQUISITION_QUEUE.md) via FSU Libraries SSO (Wieczorek 2025, de Souza 2025, Valério–Lastilla–Ravanelli 2022, Davletshin 2012, Horley 2021, Barthel 1958, Fischer 1997, Fuentes 1960, Englert 1948/1978/1980).
3. **Final submission prep:** Walk through [`docs/SUBMISSION_CHECKLIST.md`](docs/SUBMISSION_CHECKLIST.md) once Round 2 results are merged into the preprint.
