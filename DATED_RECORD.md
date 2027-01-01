# Dated Record of Findings, Audits & Falsifications

Following the chronological accountability format of the Khitan Decipherment Project, this log records what survived strict controls, what was weakened or falsified under audit, and which reproducible script verifies each result.

## 2026-12-31 — Swarm Deep Audit & Cross-Validated Synthesis (`b6a8b47`)

**Primary Report:** `analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md`
**Scripts:** `scripts/geo_fig_and_slot_audit.py`, `scripts/metoro_particle_rebus_null.py`, `scripts/external_claims_and_encoding_audit.py`, `scripts/morphosyntactic_breakthrough_tests.py`

### Confirmed Under Strict Controls
- **Unsupervised 5-fold cross-tablet slot order:** Bradley–Terry ranker trained with zero hardcoded slot labels predicts held-out tokens at **80.9%** (`568/702`, `z = +15.77`, `emp_p = 0.002`), `DIFF_RAW` at **79.2%**, unique types at **78.6%**, and strictly unseen block types at **76.2%** (`337/442`; fold stability `ρ = 0.9285`). Out-of-sample Tablet `D` scores **89.7%** (`26/29`, `z = +3.96`, `emp_p = 0.001`). Discovered two outer signs missed earlier: `37` (`bt = +3.868`) and `77` (`bt = +1.675`).
- **`GEO→FIG` reversal resolved:** 100% of `OK` pairs in `DEDUP_10` (`8/8`) are `6/10 → 711` (`711` is a pure Slot-3 outer suffix misbucketed as `FIG` because `711 ≥ 200`). Of 10 `DEDUP_10` violations, `6/10` are `SAME_RAW` Horley bilateral-arm circumfix expansions (`211, 214, 215, 252, 255 → X FIG X`), and `4/10` are genuine `DIFF_RAW` sequences (none involve `600`). Copy tablet `P` drove `10/22` (`45.5%`) of `ALL_13` violations.
- **Compound boundaries (`-`) confirmed with inverted branching polarity:** On dash-stripped `DEDUP_10` Horley tokens under 10-tablet LOTO CV, unsupervised `-PMI` (`0.5884`, `z = +15.1`, `circ_z = +14.4`) and combined branching entropy (`0.5822`, `z = +15.6`) recover `-` boundaries on `10/10` held-out tablets and all 4 graphic strata. Rongorongo is **backward-branching** (`BE_bwd = 0.6352 >> BE_fwd = 0.4996`), whereas spoken Rapa Nui *kaikai* is **forward-branching** (`BE_fwd = 0.6025 > BE_bwd = 0.5372`).
- **Cross-encoding robustness:** Core structural laws survive removing Horley merges across `Horley_2021` (`88.8%` / `99.13%` / `z = +23.70`), `Barthel_Raw_Base` (`85.8%` / `99.19%` / `z = +26.20`), and `phspaelti_RR_corpus` (`85.2%` / `99.20%` / `z = +5.67`). Stripping ligature dots (`rongopy_simple`) collapses `HEAD→SUFF` to `57.3%`.

### Falsified or Corrected
- **Wave 58 Slot-3 "semantic taboo" retracted:** `99.13%` (`5/572` in `DEDUP_10`) beats a position-free null (`E = 19.04`) but **does not beat a position-preserving null** (`pos_E = 2.64`, `O/E = 1.894`, `p = 0.964`). This reflects pure single-slot competition, not an extra semantic taboo.
- **Metoro-gloss → Rapa Nui particle phonetic rebuses (`8`: *ahi*→*ai*, `5`: *hau*→*hau*, `3`, `6`) falsified across 4 nulls:** Exact phonetic match `0/23` (`p = 1.000`), `mean_lev z = +0.59` (`p = 0.276`); functional-slot alignment scores `BWD > FWD`; `0/12` Roussel homophony metrics significant; token-level semantic entropy null.
- **Three external phonetic grids falsified:** Alba-Research (`corpus_derived_vocab.txt` leakage, `20/48` vowels, `KAIKAI Fwd 1.60% < Bwd 2.73%`), kmasterfleek (`Fwd < Bwd` on Roussel & *kaikai*), and rongorongo-lab (`len ≥ 4 p = 0.774`).
- **Sign `070` reclassified:** Behaves like a suffix (`rel_pos = 0.697`, `EOS = 0.667`), not a block-initial opener (only `004` is truly block-initial, `rel_pos = 0.230`, `BOS = 0.739`).
- **Kober/Ventris flanking minimal pairs & second lunar calendar null:** `L [X] R` pairs occur `~3×` less often than random (`25` vs. `73.05 ± 9.13`, `z = -5.26`). No second lunar calendar passes BH-FDR across the other 9 independent tablets.
- **External corpus transcription bugs documented:** `rongopy` `C.csv` omits `040-390.041` between `Ca7–Ca8` (`23` vs. `26` crescents); `phspaelti` reverses `Aa7`'s colon-stacked `025a.009:005j` to `025a.005j.009` (`24×`).

---

## 2026-12-31 — Deduplication & Graphic-Class Control Audit

**Primary Report:** `analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md`
**Script:** `scripts/rerun_waves_dedup_audit.py`
**Data:** `data/DEDUP_AUDIT_WAVES42_TO_60.csv`

- Re-ran Waves 42, 54, and 56–60 on `DEDUP_10` (dropping copies `K, P, Q`) and `UNIQUE_TYPES`.
- **Survived:** Inside-ligature `HEAD→SUFF` (`88.8%` `DEDUP_10`, `82.1%` unique, pure `GEO→GEO` `83.2%` / `67.6%` unique `p = 0.0034`); 4-slot order (`90.7%` `DEDUP_10`, `85.5%` unique `p = 6.2e-29`); outer locks `3` (`3/59`, `p = 1.7e-14`) and `76` (`1/26`, `p = 4.2e-07`); pairs `6→3` (`11:0`), `10→3` (`11:0`), `6→74` (`9:0`); cross-family 3-block shingle echoes (`92` unique types vs. `10.39 ± 3.17` null, `z = +25.76`, `p = 0.005`).
- **Downgraded / Retracted:** Pair `1→3` collapsed from `55:1` to `4:1` (`p = 0.375`) and `9→5` collapsed from `31:0` to `4:0` (`p = 0.125`); Recto vs. Verso corpus-wide chi-squared weakened to borderline `χ² = 8.73, p = 0.0683`; Tablet `D` downgraded to **grammatical uniformity only** (old-wood driftwood reuse remains open); matched-granularity typology placed Horley atoms (`V = 125`, `ABAB = 19.59/1k`) between *kaikai* syllables (`V = 49`, `40.12/1k`) and words (`6.78/1k`).

---

## Earlier Exploratory Waves (Archived Reference)

- **Waves 1–55 (Archived under `analysis/archive/`):** Foundational distributional discoveries (Animate `+076` vs. Inanimate `+010` `p = 2.77e-178`; Honolulu `T` companion to Santiago Staff `I`; Metoro 1874 forward iconic alignment `z = +9.63`; falsification of Barthel `001 = te`, Staff `I` linear king-list chaining, 2026 sub-glyph abugida hypothesis, and 960k-state blind SA phonetic solvers). Historical per-wave scripts from Waves 1–55 were exploratory prototypes; every retained headline finding is independently verified by the 6 audited scripts in `scripts/`.
