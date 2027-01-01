# Rongorongo Computational Research Lab

Reproducible computational epigraphy, structural linguistics, and falsification-first analysis of the undeciphered Rongorongo script of Rapa Nui (Easter Island).

> **Start Here:** Every headline claim in this repository is governed by [`METHOD.md`](METHOD.md), logged chronologically in [`DATED_RECORD.md`](DATED_RECORD.md), and independently reproduced by the six zero-dependency Python scripts in [`scripts/`](scripts/). For the latest audited findings and corrections, read [`analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md`](analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md) and [`analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md`](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md).

## Scientific Standard

Every quantitative claim is evaluated against four mandatory controls (detailed in [`METHOD.md`](METHOD.md)):

1. **Deduplication & unique-type checks (`DEDUP_10` + `UNIQUE_TYPES`):** Dropping parallel copy tablets `K, P, Q` (leaving 10 independent tablets: `A, B, C, D, E, G, H, N, R, S`) and counting each distinct compound block once so repeated formulas cannot inflate binomial p-values.
2. **Graphic-class stratification (`GEO→GEO` vs. `FIG→GEO` / `GEO→FIG`):** Separating linear syntax from Barthel/Horley drawing conventions and single-glyph bilateral circumfix expansions (`SAME_RAW` vs. `DIFF_RAW`).
3. **Directionality (`Fwd vs. Bwd`) & matched permutation nulls:** Rejecting any sequential or phonetic model if reversed Rongorongo (`Bwd`) scores as well as forward text or fails 200–5,000× position-/length-preserving nulls.
4. **Cross-tablet held-out validation & encoding sensitivity:** Testing across held-out tablets (5-fold CV / 10-tablet LOTO) and independent encodings (`Horley_2021`, `Barthel_Raw_Base`, `phspaelti_RR_corpus`, `rongopy_simple`).

## Reproducible Code (`scripts/`)

All headline results are reproduced by six pure-stdlib Python scripts (no external packages required):

- [`scripts/rerun_waves_dedup_audit.py`](scripts/rerun_waves_dedup_audit.py) — Regenerates Waves 42, 54, and 56–60 under `ALL_13`, `DEDUP_10`, `UNIQUE_TYPES`, and `GEO→GEO` controls directly from `jgregoriods/rongopy`.
- [`scripts/geo_fig_and_slot_audit.py`](scripts/geo_fig_and_slot_audit.py) — Unsupervised 5-fold cross-tablet Bradley–Terry slot discovery, `GEO→FIG` circumfix resolution, position-preserving Slot-3 null, and out-of-sample Tablet `D`.
- [`scripts/metoro_particle_rebus_null.py`](scripts/metoro_particle_rebus_null.py) — Full 23×38 Metoro-gloss vs. Rapa Nui particle phonetic, functional-slot (`Fwd vs. Bwd`), Roussel homophony, and semantic-entropy permutation nulls.
- [`scripts/external_claims_and_encoding_audit.py`](scripts/external_claims_and_encoding_audit.py) — Audits external phonetic grids (Alba-Research, kmasterfleek, rongorongo-lab), calendar conventions, and encoding sensitivity across `Horley_2021`, `Barthel_Raw_Base`, `phspaelti_RR_corpus`, and `rongopy_simple`.
- [`scripts/morphosyntactic_breakthrough_tests.py`](scripts/morphosyntactic_breakthrough_tests.py) — Clause-position profiles (`004` vs. `070`), Kober/Ventris flanking minimal pairs, dash-stripped 10-tablet LOTO Harris branching-entropy boundary discovery, and BH-FDR calendar/tally scan.
- [`scripts/acquire_sources.py`](scripts/acquire_sources.py) — Primary open-access source acquisition helper.
- [`rongorongo_lab.py`](rongorongo_lab.py) — Standalone Python CLI & verification library (`python3 rongorongo_lab.py --self-test`).
- [`rongorongo_explorer.html`](rongorongo_explorer.html) & [`docs/index.html`](docs/index.html) — Zero-dependency interactive browser explorer and editorial project site synced to `DEDUP_10` and the 2026-12-31 Swarm Synthesis.

*Note on historical exploration:* Historical exploratory logs from Waves 1–55 are preserved in `analysis/` for transparency; their original exploratory scripts were superseded by the six audited, reproducible scripts above.

## Latest Master Audit: Swarm Synthesis (2026-12-31)

Read [`analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md`](analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md) for the complete synthesis across all five parallel workstreams:

- **Survived Every Control:**
  - Unsupervised 5-fold cross-tablet Bradley–Terry slot order reaches **80.9%** (`568/702`, `z = +15.77`, `emp_p = 0.002`), **76.2%** on strictly unseen block types (`337/442`), fold stability `ρ = 0.9285`, and **89.7%** out-of-sample on Tablet `D` (`26/29`, `z = +3.96`, `emp_p = 0.001`), discovering two previously missed outer signs (`37` and `77`).
  - `GEO→FIG` reversal completely resolved: `8/8` `OK` pairs in `DEDUP_10` are `6/10 → 711` (`711` is a pure Slot-3 outer suffix misbucketed as `FIG`), while `6/10` violations are `SAME_RAW` Horley bilateral-arm circumfix expansions (`211, 214, 215, 252, 255 → X FIG X`).
  - Unsupervised Harris branching entropy and `-PMI` (`0.5884`, `z = +15.1`) recover Barthel `-` compound boundaries on `10/10` held-out tablets and all 4 graphic strata—with **inverted branching polarity** compared to spoken Rapa Nui *kaikai* (`RR BE_bwd = 0.6352 >> BE_fwd = 0.4996` vs. *kaikai* `BE_fwd = 0.6025 > BE_bwd = 0.5372`).
  - Core structural laws (`W42`, `W58`, `W60`) survive switching encodings (`Horley_2021`, `Barthel_Raw_Base`, `phspaelti_RR_corpus`), while stripping ligature dots (`rongopy_simple`) collapses `HEAD→SUFF` to `57.3%`.
- **Critical Corrections & Falsifications:**
  - Wave 58 Slot-3 "mutual exclusion" (`99.13%`, `5/572`) **does not beat a position-preserving null** (`pos_E = 2.64`, `p = 0.964`)—it is pure single-slot competition, not an extra semantic taboo.
  - **All Metoro-gloss → Rapa Nui particle phonetic rebus claims** (`8`: *ahi*→*ai*, `5`: *hau*→*hau*, `3`, `6`) are **falsified** across 4 nulls (`exact = 0/23`, `BWD > FWD`, `0/12` Roussel homophony metrics significant, token-level semantic entropy null).
  - **All 3 external phonetic grids** (Alba-Research, kmasterfleek, rongorongo-lab) are **falsified** under clean `DEDUP_10` and `Fwd vs. Bwd` controls.
  - Sign `070` behaves like a **suffix** (`rel_pos = 0.697`, `EOS = 0.667`), not a block-initial opener (only `004` is truly block-initial, `rel_pos = 0.230`, `BOS = 0.739`).
  - Kober/Ventris flanking minimal pairs (`L [X] R`) are `~3×` fewer than random (`25` vs. `73.05 ± 9.13`, `z = -5.26`), and no second lunar calendar survives BH-FDR across the other 9 independent tablets.
  - Two external corpus transcription artifacts caught: `rongopy` `C.csv` omits `040-390.041` between `Ca7–Ca8`, and `phspaelti` reverses `Aa7`'s colon-stacked `025a.009:005j` to `025a.005j.009` (`24×`).

## Executive Scorecard: Supported vs. Falsified vs. Open

| Claim / Question | Verdict | Key Quantitative Proof | Report |
| :--- | :--- | :--- | :--- |
| Logosyllabic / compound-logographic scale (NOT a pure CV syllabary) | **SUPPORTED** | Compound blocks (`DEDUP_10`): `H2/H1 = 0.446`, `TTR@1k = 0.351` (vs. *kaikai* words `0.337`, `0.365`). Horley atoms (`V = 125`, `ABAB = 19.59/1k`) sit between *kaikai* syllables (`V = 49`, `40.12/1k`) and words (`6.78/1k`); pure CV syllabary ruled out (`β = 0.402` vs. Māori CV `0.065`) | [Dedup Audit](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md) · [Non-Māori Benchmark](analysis/NON_MAORI_POLYNESIAN_BENCHMARK.md) |
| 4-slot compound morphology & Slot-3 competition | **SUPPORTED** *(slot competition, not taboo)* | Unsupervised 5-fold CV Bradley–Terry `80.9%` (`76.2%` unseen blocks, `ρ = 0.9285`); `GEO→FIG` solved (`8/8` OK=`711`, `6/10` viol=circumfix). W58 `99.13%` (`5/572`) beats position-free null but NOT position-preserving null (`p = 0.964`). `1→3` (`4:1`) & `9→5` (`4:0`) formula-inflated | [Swarm Synthesis](analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md) · [Slot/GEO→FIG](analysis/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md) |
| Compound boundaries (`-`) are real structural units | **SUPPORTED** *(inverted polarity)* | Dash-stripped 10-tablet LOTO Harris boundary discovery hits `10/10` tablets (`-PMI = 0.5884`, `z = +15.1`) & all 4 graphic strata. Polarity inverts vs. *kaikai* (`RR BE_bwd = 0.6352 >> BE_fwd = 0.4996`) | [Morphosyntactic Tests](analysis/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.md) |
| Animate (`+076`) vs. Inanimate (`+010`) grammar | **SUPPORTED** | `χ² = 1237.0`, `p = 2.77 × 10⁻¹⁷⁸`, Fisher OR `15.71×`; `010` is strictly bound (`0.7%` standalone) | [Metoro & Kober](analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md) |
| Cross-family formulaic echoes across unrelated tablets | **SUPPORTED** | `DEDUP_10`: `92` shared cross-family 3-block shingle types vs. `10.39 ± 3.17` null (`z = +25.76`, `p = 0.005`); survives `Barthel_Raw_Base` (`z = +26.20`) & `phspaelti` (`z = +5.67`) | [Dedup Audit](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md) · [External Audit](analysis/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md) |
| Honolulu `T` is a companion to Santiago Staff `I` | **SUPPORTED** | Only `I` (`z = -14.04`) & `T` (`z = -2.26`) share periodic `076`; `I` is #1 match to `T` excl. `000/076` (`0.5919`), Tail `p = 0.0100` | [Periodicity](analysis/CALENDAR_PERIODICITY_LAYOUT_SCAN.md) · [T vs. I](analysis/STAFF_HONOLULU_T_COMPARISON.md) |
| Metoro (1874) forward iconic alignment | **SUPPORTED** *(pictorial only)* | 82 lines (`A, B, C, E`), `z = +9.63`, `p = 0.0020` (`003` *maro* `+0.953`, `067` *niu* `+0.891`, `040` *marama* `+0.887`). Shows pictorial naming, not syllabic reading | [Metoro & Kober](analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md) |
| Pre-contact origin via 15th-c. Tablet `D` | **OPEN** *(uniformity only)* | `D` matches 19th-c. grammar out-of-sample (`89.7%` CV slot order `26/29`; `90.7%` `rongopy`), but text statistics cannot rule out 19th-c. carving on old *Podocarpus* driftwood | [Dedup Audit](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md) · [Slot/GEO→FIG](analysis/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md) |
| Recto vs. Verso corpus-wide genre shift | **BORDERLINE** | `χ² = 10.03, p = 0.040` (`ALL_13`) weakens to `χ² = 8.73, p = 0.0683` (`DEDUP_10`); single-tablet shifts (`G`, `H`) remain visible | [Dedup Audit](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md) |
| Metoro-gloss → particle phonetic rebus (`8=ai`, `5=hau`, `3`, `6`) | **FALSIFIED** | Fails all 4 permutation nulls (`exact = 0/23 p = 1.00`, `BWD > FWD`, `0/12` Roussel homophony metrics sig., token-level entropy null; `5 cos = -0.238`, `6 = -0.510`) | [Rebus Null Test](analysis/SWARM_REBUS_PARTICLE_NULL_TEST.md) |
| External phonetic grids (Alba-Research, kmasterfleek, rongorongo-lab) | **FALSIFIED** | Alba-Research: circular leakage (`corpus_derived_vocab.txt`), `20/48` vowels, `KAIKAI Fwd 1.60% < Bwd 2.73%`; kmasterfleek `Fwd < Bwd`; rongorongo-lab `len ≥ 4 p = 0.774` | [External Audit](analysis/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md) |
| 2026 Sub-Glyph Abugida / Body-Part Stack (Dunn) | **FALSIFIED** | Null Head→Left (`p = 0.6547`), null Tail→Head seam MI (`p = 0.2854 / 0.1976`), lower composite AA (`29.30` vs. `31.24/1k`) | [Abugida Test](analysis/ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md) |
| Published phonetic keys & 960k-state blind SA | **FALSIFIED** | Davletshin Core 7 (`p = 0.1229`), 960k SA (`Fwd - Bwd = -0.0107`, `35.3%` agree); Horley-2021 + *kaikai* SA (`Fwd -3.4114 < Bwd -3.3890`) | [Phonetic Exhaustion](analysis/PHONETIC_EXHAUSTION_REPORT.md) |
| Barthel `001` = Rapa Nui *te* ("the") | **FALSIFIED** | `001` takes bound suffixes `115×`, sits after figures `74.0%` (`380.001.003` `49×`), doubles standalone `29×` | [Wave 10](analysis/WAVE10_SIGN_001_FORENSICS.md) |
| Santiago Staff (`I`) linear father→son king list | **FALSIFIED** | Linear chaining `Tail[i] == Head[i+1]` is `1.28%` on `I` / `0.0%` on `T` vs. `0.94%` null (`p = 0.3127`) | [T vs. I](analysis/STAFF_HONOLULU_T_COMPARISON.md) |

## Audited Functional Profile of Key Geometric Signs

*Note on labels:* Grammatical roles come from distributional and cross-validated slot tests; italicized words (*maro*, *rima*, *henua*, etc.) are Metoro (1874) pictorial labels—**not** proven phonetic readings.

| Sign | Freq (CEIPP) | Narr / Staff | Audited Positional Profile | Structural Role (+ Metoro pictorial label) |
| :--- | :--- | :--- | :--- | :--- |
| `001` | 770 | `5.02×` Narr | `44%` alone · `74%` after figure | Narrative core stem/modifier (`380.001.003` `49×`); falsified as *te* (Metoro: *henua*) |
| `002` | 443 | `2.19×` Narr | `76%` alone · `AA = 31` (0 fused) | Free inanimate/abstract root (`+010` `30×`) (Metoro: *maitaki*) |
| `004` | 419 | `5.48×` Narr | `rel_pos = 0.230` · `BOS = 0.739` | True block-initial narrative opener root (locks onto `+064` `79×`) |
| `006` | 333 | `1.15×` Univ | `43%` suf · `50/50` animacy split | Genre-universal medial/bivalent suffix (`6→3` `11:0` unique; `6→74` `9:0`) (Metoro: *rima*; phonetic rebus falsified) |
| `003` | 433 | `31.2×` Narr | `79%` suf (`ΔH +0.62`) | Narrative-exclusive Slot-3 outer suffix (`3/59` unique, `d1 z = +9.57`) (Metoro: *maro*) |
| `010` | 293 | `1.17×` Univ | `0.7%` alone · `65%` suf | Strictly bound Inanimate medial/phrase-closer (`10→3` `11:0` unique) |
| `076` | 679 | `33.0×` Staff | `85%` suf | Animate Slot-3 suffix & periodic `I`/`T` stanza delimiter (`1/26` unique) |
| `070` | 142 | `0.57×` Both | `rel_pos = 0.697` · `EOS = 0.667` | **Suffix-like / block-final geometric sign** (reclassified from earlier Wave 11–13 opener hypothesis in the 2026-12-31 Swarm Audit) |

### Audited Pre-Phonetic Structural Gloss Example

Using structural roles only (with retracted rebus and `PART_070` labels removed):

- **Honolulu `T` (`Ta02`):** `[FIG(382)] [FIG(480)] [OPENER(004)+ANIM(076)] [GEO(073)] [SUF(006)+RIT(074)] [GEO(048)+ANIM(076)] [GEO_END(070)] [GEO(053)] [FIG(322)+ANIM(076)]`
- **Great Santiago (`Hr01`):** `[HEAD:person(200)] [GEO(009)] [FAUNA(755)] [GEO(050)+INAN(010)] [GEO(005)] [ROOT_FREE(002)] [ROOT_MOD(001)] [FIG(207) ← GEO(069)] [ICON:fish(700)]`

## Corpus & Benchmark Scale

| Resource | Scale | Notes |
| :--- | :--- | :--- |
| CEIPP Corpus | 26/26 objects · 23/26 cleanly parsed | 283 lines · 10,998 groups · 14,821 atomic signs (`14,428` clean excl. `000`) |
| Horley (2021) Core (`rongopy`) | 13 tablets (`10` indep. in `DEDUP_10`) | 229 lines (`179` dedup) · 8,626 blocks (`6,658` dedup) · 13,260 clean atoms (`10,209` dedup) |
| Pan-Polynesian LM | 12,366,954 mapped syllables (7 languages) | 6 19th-c. Bibles + Roussel (`12.20M`) + Churchill + Thomson (`12.37M` total) |
| Old Rapa Nui *Kaikai* Chants | 603 lines (`2,508` words · `4,985` syls) | Barthel 1960, Blixen 1979, Fischer 1994 (via `rongopy`) |
| Barthel Drawings | 477 extracted glyph bitmaps | Paired with CEIPP vectors (`147` signs freq ≥ 10; CV allograph `AUROC = 0.5818`) |
| Damaged Restorations | 1,446 calibrated restorations | 5-fold MLM + parallel witnesses (Tier-1 Parallel: `55.2%` Top-1 / `59.1%` Top-3) |

## Repository Map

- **Governance & Methods:** [`METHOD.md`](METHOD.md) · [`DATED_RECORD.md`](DATED_RECORD.md) · [`CITATION.cff`](CITATION.cff) · [`LICENSE`](LICENSE) · [`docs/METHODS.md`](docs/METHODS.md) · [`docs/BIBLIOGRAPHY.md`](docs/BIBLIOGRAPHY.md)
- **Canonical Audited Reports (`analysis/`):**
  - [`SWARM_MASTER_SYNTHESIS_2026-12-31.md`](analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md) — 5-workstream deep audit & falsification synthesis
  - [`SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md`](analysis/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md) — Unsupervised 5-fold CV slots & `GEO→FIG` circumfix fix
  - [`SWARM_REBUS_PARTICLE_NULL_TEST.md`](analysis/SWARM_REBUS_PARTICLE_NULL_TEST.md) — 4-null falsification of Metoro→particle phonetic rebuses
  - [`SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md`](analysis/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md) — External phonetic grid audits & encoding sensitivity
  - [`SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.md`](analysis/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.md) — Harris branching-entropy boundaries, `004` vs. `070`, & calendar BH-FDR scan
  - [`DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md`](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md) — `DEDUP_10` / `UNIQUE_TYPES` / `GEO→GEO` rerun of Waves 42, 54, 56–60
  - [`PREPRINT_RONGORONGO_BENCHMARK_2026.md`](analysis/PREPRINT_RONGORONGO_BENCHMARK_2026.md) · [`PHONETIC_EXHAUSTION_REPORT.md`](analysis/PHONETIC_EXHAUSTION_REPORT.md) · [`NON_MAORI_POLYNESIAN_BENCHMARK.md`](analysis/NON_MAORI_POLYNESIAN_BENCHMARK.md) · [`ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md`](analysis/ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md) · [`METORO_1874_AND_KOBER_MORPHOSYNTAX.md`](analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md)

## Citation & License

- **Cite:** Use GitHub's **Cite this repository** button or [`CITATION.cff`](CITATION.cff).
- **License:** Dual-licensed — **MIT** for code/scripts and **CC BY 4.0** for prose, documentation, and original derived datasets (see [`LICENSE`](LICENSE)).
