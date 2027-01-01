# Dated Record of Findings, Audits & Falsifications

Following the chronological accountability format of the Khitan Decipherment Project, this log records what survived strict controls, what was weakened or falsified under audit, and which reproducible script verifies each result.

## 2027-01-01 — Frontier Waves 1–5 (Through Wave 66) Audits, Allograph Matrix & Boundary Probes

**Primary Report:** `docs/LITERATURE_BENCHMARK_AUDIT.md` (Sections 10–12)
**Scripts (Wave 65 / Frontier Wave 4):** `scripts/santiago_staff_stanza_syntax_audit.py`, `scripts/parallel_variant_equivalence_audit.py`, `scripts/line_wrap_and_boustrophedon_audit.py`
**Scripts (Frontier Waves 2–3):** `scripts/ligature_order_and_b002_audit.py`, `scripts/davletshin_2022_full26_cross_reading_audit.py`, `scripts/transliteration_noise_audit.py`, `scripts/rapanui_oral_corpus_semantic_audit.py`, `scripts/santiago_staff_hierarchy_audit.py`, `scripts/core_54_structural_semantic_atlas.py`, `scripts/scribal_hand_stratification_audit.py`

### Confirmed Under Strict Controls
- **Wave 66 Allograph-Collapsed Kober Paradigm & Syntactic-Shift Audit (`scripts/stem_paradigm_kober_grid_audit.py`):** Collapsing 11 verified allographs and stripping trailing core suffixes (`76, 10, 3, 6, 63, 74, 549, 61, 1`) compresses `1,934` raw block types to `1,383` stems (`28.49%` reduction). Active stems (`n=141`) show **strong stem-suffix specialization rather than open Linear-B inflectional paradigms**: only `55` take `>= 4` states vs. `1,000×` null `92.06 ± 4.01` (**`Z = -9.24, emp_p = 0.001`**), and every suffix pair repels across stems (`.76 & .10` `Z = -6.77`, `.76 & .1` `Z = -6.76`, `.10 & .6` `Z = -6.19`, all `p = 0.001`). Suffixes partition cleanly by stem graphic class (`.6` `12.6%` FIG, `.10` `22.3%` FIG vs. `.1` `73.4%` FIG, `.63` `56.8%` FIG, `.3` `53.5%` FIG vs. `42.0%` bare baseline) and syntactic behavior (`.6` enforces a uniform cross-stem frame `cos = 0.2842 > 0.1945` bare; `.76` and `.3` strongly shift external context away from bare stems `vs_BARE = 0.1558 / 0.1927`; `.1` has near-zero cross-stem uniformity `0.0534`, confirming its lexical/phonetic-complement role). Only `14` backbone stems (`2, 1, 4, 400, 700, 200, 5, 6, 20, 8, 11, 73, 10, 65`) span all 5 core states (`BARE, .76, .6, .10, .3`).
- **Ligature reading order is forward (`A.B ↔ A - B`), refuting Guy (1982):** Across `17` parallel tablet pairs (`N = 29` anchor-bracketed `A != B` fused-vs-linear alignments), **`28/29 (96.6%)`** align in **FORWARD** order (`FIG+GEO: 9, GEO+GEO: 13, GEO+FIG: 3, FIG+FIG: 3`) vs. `1/29 (3.4%)` reversed (`Hr05@32 [20.440] ↔ Pr05@13 [440 - 20]`), exact two-sided binomial **`p = 1.12 × 10^-7`**.
- **Rongorongo ligatures are strictly suffixing in parallel copies (`92.5%` suffix indels):** Across `482` aligned parallel windows, `232` anchor-bracketed 1-to-1 single-atom substitutions preserve graphic class **`86.2%`** of the time (`200/232`: `101 FIG↔FIG`, `99 GEO↔GEO`), led by `2 ↔ 21 (24×)`, `700 ↔ 710 (16×)`, `400 ↔ 600 (10×)`, `280 ↔ 290 (7× across all 3 families)`, and `50 ↔ 132 (7×)`. Among `67` ligature-internal 1-atom indels, **`62/67 (92.5%)` are SUFFIX indels** (`10: 12×, 3: 7×, 549: 5×, 63: 4×, 6/62/61: 3×` each) vs. `4` prefix and `1` internal.
- **Santiago Staff `I` `999` vertical bars are section openers before `.76` entries:** Across all `98` `999`-delimited stanzas (`1,623` blocks, `559` `.76` entries), **`91/98 (92.9%)` open with `.76`** vs. `1,000×` within-stanza null `33.66 ± 4.51` (**`Z = +12.70, emp_p = 0.001`**), while only `9/98 (9.2%)` close with `.76` (`Z = -5.33, emp_p = 0.001`). Intra-stanza `.76` hub purity is modestly elevated (`0.3407` vs. `0.3190 ± 0.009`, `Z = +2.44, emp_p = 0.013`; excluding self-`76`: `0.3420` vs. `0.3200 ± 0.008`, `Z = +2.60, emp_p = 0.011`).
- **Scribes avoid splitting frequent bigrams across line wraps:** Across `17` deduplicated tablets (`8,736` blocks, `209` same-side line wraps), top-50 frequent bigrams cross line breaks at roughly half the `1,000×` circular-shift null rate (`obs = 7` vs. `13.08 ± 3.46`, **`O/E = 0.535, Z = -1.76, emp_p = 0.046`**); top-50 high-PMI bigrams (`5` vs. `9.54`, `O/E = 0.524`), `X-X` reduplications (`6` vs. `8.65`, `O/E = 0.694`), `ABAB` couplets (`1` vs. `2.37`, `O/E = 0.423`), and `63-1` / `11-10` (`0` splits) all trend in the same boundary-respecting direction while line-edge `FIG` rate stays flat (`44.2%` BOS / `42.0%` mid / `42.4%` EOS).
- **Scribal-hand orthographic schools & 3D cross-check:** `400/600` (`E: 0.82, K: 1.00` vs. `D/G: 0.00`), `200/300` (`E: 0.34, A: 0.45` vs. `C/D/G/H/R/P: 0.86–0.92`), and `6/64` (`G/D/E/K/I: 0.85–0.96` vs. `H/N/R/Q/P: 0.50–0.60`) separate orthographic schools. Tablet `D` `200/300` (`0.909` vs. `0.900`) and `6/64` (`0.929` vs. `0.929`) replicate on Ferrara et al. (2022) 3D ground truth, while `rongopy` `tablets_simple.json` pre-collapses `600 → 400` (mean abs delta `0.7255`).

### Falsified or Null Under Audit
- **Wieczorek (2017) & Guy (2003) `B002` general duplication-glyph rule falsified:** `0` parallel `(X.2 or X-2) ↔ (X-X)` substitutions across `17` pairs (vs. `9` `2 ↔ 21`); `B002` is `77.5%` standalone, reduplicates itself `20×`, and stems preceding `2` show zero `X-X` enrichment (`151/251 = 60.16%` vs. `152.5 ± 7.62`, `Z = -0.20, emp_p = 0.6044`).
- **Davletshin (2022) full-26 out-of-sample phonetic cross-reading null (with `63-1` borderline):** Core 3-value (`n=142`, `emp_p_fwd = 0.2637`) and extended 7-value (`n=303`, `emp_p_fwd = 0.2418`) syllable-bigram tests do not beat `1,000×` random syllable permutations; `63-1` (`TOKI-ki`) is borderline positive (`8/87` vs. `4.54 ± 2.00`, `Z = +1.73, emp_p = 0.0799`).
- **Iconic glyph co-occurrence vs. expanded Rapa Nui oral chants (`7,190` words) null:** Mantel PMI across 7 iconic domains gives `r = -0.0705` vs. `null = -0.0001` (`emp_p = 0.6583`).
- **Staff `I` contiguous Slot-1 clan blocking null:** Consecutive identical Slot-1 repeats (`26` vs. `26.48 ± 4.52`, `Z = -0.11, emp_p = 0.5534`); `0` normalized 3-block shingle overlaps between `I`'s 98 stanzas and `Gv` or `T`.

---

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
