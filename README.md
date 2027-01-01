# Rongorongo Computational Research Lab

[![Corpus](https://img.shields.io/badge/CEIPP_Corpus-23%2F26_Tablets_%C2%B7_14%2C821_Signs-2563eb)](#corpus--benchmark-scale)
[![Reference LM](https://img.shields.io/badge/Polynesian_LM-12.37M_Syllables_%C2%B7_7_Languages-4f46e5)](#corpus--benchmark-scale)
[![Grammar Coverage](https://img.shields.io/badge/Interlinear_Grammar-49.2%25_Anchored_Groups-10b981)](#decoded-pre-phonetic-grammar)
[![Methodology](https://img.shields.io/badge/Control-Reversed--Corpus_%2B_Monte_Carlo-f59e0b)](#scientific-standard)

**Reproducible computational epigraphy, structural linguistics, and falsification-first analysis of the undeciphered Rongorongo script of Rapa Nui (Easter Island).**

---

## Scientific Standard

Every quantitative claim in this repository is tested against three mandatory controls:
1. **Monte Carlo permutation nulls** (200–1,000 shuffles).
2. **A reversed-order directionality control (`Bwd` vs. `Fwd`)**—a phonetic or sequential model is rejected if running it on *backwards* Rongorongo scores as well as forward text.
3. **Held-out cross-validation** across independent tablets (deduplicating parallel copies `H–P–Q` and `G–K`).

---

## Open-Source Parser & Interactive Benchmark

- **[`rongorongo_lab.py`](rongorongo_lab.py)** — Standalone Python CLI & library implementing the Wave 54 4-slot morphological parser (`HEAD → Inner → Medial → Outer`), Wave 26/57/58 Metoro + suffix paradigm lexicon, Wave 59 5-class discourse genre classifier, and mandatory `Fwd vs. Bwd` + Monte Carlo falsification engine. Run `python3 rongorongo_lab.py --self-test` or `python3 rongorongo_lab.py --parse "200.6.3-600.1.3-700.76"`.

---

## Executive Scorecard: Proved vs. Falsified

| Claim / Question | Verdict | Key Quantitative Proof | Report |
| :--- | :---: | :--- | :--- |
| **Polynesian speech & logosyllabic scale** | **PROVED** | `ABAB = 14.84/1k` (Tahitian `14.65/1k`); entropy matches `K = 90–120` logosyllabary (Indus `3.23`, Linear A `5.22`, Voynich-B `1.98`) | [Non-Māori Benchmark](analysis/NON_MAORI_POLYNESIAN_BENCHMARK.md) · [Wave 6](analysis/WAVE6_SCRIBAL_LINEWRAP_TOPICS_CROSSSCRIPT.md) |
| **Animate (`+076`) vs. Inanimate (`+010`) grammar** | **PROVED** | $\chi^2 = 1237.0, p = 2.77 \times 10^{-178}$, Fisher OR `15.71×`; `010` is strictly bound (`0.7%` standalone) | [Kober Morphosyntax](analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md) |
| **Polynesian Head-Initial (`Noun + Mod`) compounds** | **PROVED** | `83.9%` one-way order (`1,473` `A.B` compounds); figurative icons `2.16×` Left Head (`flip p = 0.0020`) | [Wave 9](analysis/WAVE9_MORPHEME_COMPOUNDS_REBUS.md) |
| **Continuous prose across boustrophedon turns** | **PROVED** | Cross-line PMI `-0.450` vs. `-0.902` null (`z = +4.69, p = 0.0020`); strongest on `C, P, H`; `I` line-independent | [Wave 6](analysis/WAVE6_SCRIBAL_LINEWRAP_TOPICS_CROSSSCRIPT.md) |
| **Honolulu `T` is a companion to Santiago Staff `I`** | **PROVED** | Only `I` (`z = -14.04`) & `T` (`z = -2.26`) share periodic `076`; `I` is #1 match to `T` excl. `000/076` (`0.5919`), `Tail p = 0.0100`, NMF Topic 6 | [Periodicity](analysis/CALENDAR_PERIODICITY_LAYOUT_SCAN.md) · [T vs. I](analysis/STAFF_HONOLULU_T_COMPARISON.md) |
| **Metoro (1874) forward iconic alignment** | **PROVED** | `82` lines (`A, B, C, E`), `z = +9.63, p = 0.0020` (`003` *maro* `+0.953`, `067` *niu* `+0.891`, `040` *marama* `+0.887`) | [Metoro & Kober](analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md) |
| **2026 Sub-Glyph Abugida / Body-Part Stack (Dunn)** | **FALSIFIED** | Null Head→Left (`p = 0.6547`), null `Tail→Head` seam MI (`p = 0.2854` / `0.1976`), lower composite `AA` (`29.30` vs. `31.24/1k`) | [Abugida Test](analysis/ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md) |
| **Published phonetic keys & 960k-state blind SA** | **FALSIFIED** | Davletshin Core 7 (`p = 0.1229`), Freq-Rank (`BWD!`), 960k SA (`Fwd - Bwd = -0.0107`, `35.3%` agree); HMM+trigram lifts gap to `+0.0491` (`0/25` signs `≥90%`) | [Phonetic Exhaustion](analysis/PHONETIC_EXHAUSTION_REPORT.md) · [Wave 4](analysis/WAVE4_HMM_POS_AND_TRIGRAM_SOLVER.md) |
| **Barthel `001` = Rapa Nui *te* ("the")** | **FALSIFIED** | `001` takes bound suffixes `115×`, sits after figures `74.0%` (`380.001.003` `49×`), doubles standalone `29×` | [Wave 10](analysis/WAVE10_SIGN_001_FORENSICS.md) |
| **Santiago Staff (`I`) linear father→son king list** | **FALSIFIED** | Linear chaining `Tail[i]==Head[i+1]` is `1.28%` on `I` / `0.0%` on `T` vs. `0.94%` null (`p = 0.3127`) | [Wave 2](analysis/FRONTIER_WAVE2_COMPLETE_REPORT.md) · [T vs. I](analysis/STAFF_HONOLULU_T_COMPARISON.md) |
| **Maya/Egyptian-style initial phonetic complements** | **FALSIFIED** | Iconic signs sharing initial Rapa Nui syllables (`ma-`) show zero prefix sharing (`z = -0.11, p = 0.4910`) | [Wave 7](analysis/WAVE7_LINGUISTIC_DECIPHERMENT_SUITE.md) |

---

## Decoded Pre-Phonetic Grammar

Our Top-50 Grammar Lexicon covers **`63.7%`** of clean signs (`9,195 / 14,428`), and our Wave 13 interlinear parser anchors **`49.2%`** of all glyph groups (`5,247 / 10,668`) without speculative phonetic guessing.

### Functional Dictionary of the Top 8 Geometric Signs (`24.3%` of Corpus)

| Sign | Freq | Narr / Staff | Role Profile | Verified Grammatical Function |
| :---: | :---: | :---: | :--- | :--- |
| **`001`** | `770` | `5.02×` Narr | `44%` alone · `74%` after figure | Narrative core stem/modifier (`380.001.003` `49×`); #1 `ABAB` hub (`11`) |
| **`002`** | `443` | `2.19×` Narr | `76%` alone · `AA = 31` (`0` fused) | Free inanimate/abstract root (`+010` `30×`) |
| **`004`** | `419` | `5.48×` Narr | `44%` alone · `40%` pre (`ΔH -0.79`) | Narrative opener root (locks onto `+064` `79×`) |
| **`006`** | `333` | `1.15×` Univ | `43%` suf · `50/50` animacy split | Genre-universal bivalent/rebus sign (*rima* "hand/five") |
| **`003`** | `433` | **`31.2×` Narr** | `79%` suf (`ΔH +0.62`) | Narrative-exclusive ritual suffix (*maro* grammaticalized) |
| **`010`** | `293` | `1.17×` Univ | **`0.7%` alone** · `65%` suf | Strictly bound Inanimate phrase-closer |
| **`076`** | `679` | **`33.0×` Staff** | `85%` suf | Animate suffix & periodic `I/T` stanza delimiter |
| **`070`** | `142` | `0.57×` Both | `71%` alone · `ΔH +0.53` · `AA = 2` | Standalone pre-nominal particle/opener (`1.68×` Animate next) |

### Empirical Clause-Transition Rules (Wave 12)
- **Clause-Boundary Handoff:** `SUF_076_ANIM → PART_070` (**`4.54×`, `z = +8.14`**)
- **Parallel Chaining:** `SUF_RITUAL → SUF_RITUAL` (**`3.82×`, `z = +16.90`**) · `BARE_INAN → BARE_INAN` (**`2.58×`, `z = +8.05`**) · `COMPOUND_AB → COMPOUND_AB` (**`1.58×`, `z = +8.22`**)
- **Mutual Exclusions:** `SUF_076_ANIM` strongly repels both `SUF_RITUAL` (**`0.18×`, `z = -4.73`**) and `BARE_INAN` (**`0.14×`, `z = -4.57`**)

### Live Interlinear Gloss Sample (Wave 13)
- **Honolulu `T` (`Ta02`):** `[FIG(382)] [FIG(480)] [ROOT:opener(004)+ANIM] [GEO(073)] [REBUS:hand/five(rima)+RIT(074)] [GEO(048)+ANIM] → [PART:070] [GEO(053)] [FIG(322)+ANIM]`
- **Great Santiago (`Hr01`):** `[HEAD:person(200)] [GEO(009)] [FAUNA(755)] [GEO(050)+INAN] [GEO(005)] [ROOT:free_inan(002)] [ROOT:staff/mod(001)] [FIG(207) ← GEO(069)] [ICON:fish(ika)]`

---

## Corpus & Benchmark Scale

| Resource | Scale | Notes |
| :--- | :--- | :--- |
| **CEIPP Corpus** | `26/26` objects · `23/26` cleanly parsed | `283` lines · `10,998` groups · `14,821` atomic signs (`14,428` clean excl. `000`) |
| **Pan-Polynesian LM** | `12,366,954` mapped syllables (`7` languages) | 1860s Rapa Nui (Roussel `3,459` entries + Churchill + Thomson) + 6 19th-c. Bibles |
| **Barthel Drawings** | `477` extracted glyph bitmaps | Paired with CEIPP vectors (`147` signs `freq ≥ 10`, `10,731` pairs; `r = +0.0564`) |
| **Damaged Restorations** | `1,446` calibrated restorations | 5-fold MLM + parallel witnesses (`Tier-1 Parallel`: `55.2%` Top-1 / `59.1%` Top-3) |
| **Primary Source Archive** | `49` verified primary sources | Manifest in [`data/ACQUISITION_MANIFEST_VERIFIED_2026-12-31_v7.csv`](data/ACQUISITION_MANIFEST_VERIFIED_2026-12-31_v7.csv) |

---

## Repository Map

### `analysis/` — Technical Reports

**Grammar, Syntax & Linguistic Discovery (Waves 7–13)**
- [`WAVE13_INTERLINEAR_GRAMMAR_GLOSSES.md`](analysis/WAVE13_INTERLINEAR_GRAMMAR_GLOSSES.md) — Corpus-wide syntactic parse (`49.2%` anchored groups) & interlinear glosses
- [`WAVE12_FULL_GRAMMAR_SYNTAX.md`](analysis/WAVE12_FULL_GRAMMAR_SYNTAX.md) — Prefix (`haka-`) scan, empirical clause-transition rules, & Top-50 grammar lexicon (`63.7%` coverage)
- [`WAVE11_CORE_GEOMETRIC_DICTIONARY.md`](analysis/WAVE11_CORE_GEOMETRIC_DICTIONARY.md) — Functional dictionary of Rongorongo's Top 8 geometric signs (`24.3%` of CEIPP)
- [`WAVE10_SIGN_001_FORENSICS.md`](analysis/WAVE10_SIGN_001_FORENSICS.md) — Forensic proof falsifying `001 = te` and isolating `380.001.003`
- [`WAVE9_MORPHEME_COMPOUNDS_REBUS.md`](analysis/WAVE9_MORPHEME_COMPOUNDS_REBUS.md) — 1860s Rapa Nui morpheme alignment, head-initial compounds (`p = 0.0020`), & rebus detector
- [`WAVE8_PARTICLES_AND_PHRASE_SEGMENTATION.md`](analysis/WAVE8_PARTICLES_AND_PHRASE_SEGMENTATION.md) — `070` vs. `071` particle deep-dive & 1,800-phrase grammar segmentation
- [`WAVE7_LINGUISTIC_DECIPHERMENT_SUITE.md`](analysis/WAVE7_LINGUISTIC_DECIPHERMENT_SUITE.md) — Phonetic complement test, VSO branching, & Roussel 1908 `ABAB` anatomy
- [`METORO_1874_AND_KOBER_MORPHOSYNTAX.md`](analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md) — Metoro 1874 iconic alignment (`z = +9.63`) & Kober Animate/Inanimate grid (`p = 2.77e-178`)

**Paleography, Genres, Calendar & Falsification Benchmarks (Waves 1–6)**
- [`WAVE6_SCRIBAL_LINEWRAP_TOPICS_CROSSSCRIPT.md`](analysis/WAVE6_SCRIBAL_LINEWRAP_TOPICS_CROSSSCRIPT.md) — Scribal-hand clustering, boustrophedon line-wrap (`z = +4.69`), NMF topics, & cross-script entropy
- [`STAFF_HONOLULU_T_COMPARISON.md`](analysis/STAFF_HONOLULU_T_COMPARISON.md) — Structural & lexical proof linking Honolulu Fragment (`T`) to Santiago Staff (`I`)
- [`CALENDAR_PERIODICITY_LAYOUT_SCAN.md`](analysis/CALENDAR_PERIODICITY_LAYOUT_SCAN.md) — Corpus-wide autocorrelation, periodic delimiter scan, & secondary calendar search
- [`ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md`](analysis/ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md) — 3-test empirical falsification of the 2026 sub-glyph body-part / abugida hypothesis
- [`PREPRINT_RONGORONGO_BENCHMARK_2026.md`](analysis/PREPRINT_RONGORONGO_BENCHMARK_2026.md) — Publication-ready 2026 benchmark preprint
- [`WAVE4_HMM_POS_AND_TRIGRAM_SOLVER.md`](analysis/WAVE4_HMM_POS_AND_TRIGRAM_SOLVER.md) — Unsupervised 8-state HMM POS alignment (`r = +0.4178`) & trigram solver audit
- [`PHONETIC_EXHAUSTION_REPORT.md`](analysis/PHONETIC_EXHAUSTION_REPORT.md) — Hypothesis exhaustion + 960,000-state global SA identifiability proof
- [`FRONTIER_WAVE2_COMPLETE_REPORT.md`](analysis/FRONTIER_WAVE2_COMPLETE_REPORT.md) · [`NON_MAORI_POLYNESIAN_BENCHMARK.md`](analysis/NON_MAORI_POLYNESIAN_BENCHMARK.md) · [`SIX_FRONTIER_EXPERIMENTS.md`](analysis/SIX_FRONTIER_EXPERIMENTS.md) · [`MAMARI_CALENDAR_CROSSREADING_AUDIT.md`](analysis/MAMARI_CALENDAR_CROSSREADING_AUDIT.md) · [`DAMAGED_GLYPH_IMPUTATION_REPORT.md`](analysis/DAMAGED_GLYPH_IMPUTATION_REPORT.md) · [`GAP_CLOSING_STRUCTURAL_SUITE.md`](analysis/GAP_CLOSING_STRUCTURAL_SUITE.md)

### `data/` — Machine-Readable Datasets
- **Waves 7–13 (Grammar & Syntax):** `WAVE13_INTERLINEAR_GRAMMAR_GLOSSES.csv` · `WAVE12_50SIGN_GRAMMAR_LEXICON.csv` · `WAVE12_CLAUSE_SYNTAX_TRANSITIONS.csv` · `WAVE11_CORE_GEOMETRIC_DICTIONARY.csv` · `WAVE10_SIGN_001_FORENSICS.csv` · `WAVE9_MORPHEME_COMPOUNDS_REBUS.csv` · `WAVE8_PARTICLES_AND_PHRASE_SEGMENTATION.csv` · `WAVE7_LINGUISTIC_DECIPHERMENT_SUITE.csv`
| **Wave 14** | Parallel Substitutions, 143-Sign Classifier, `L=3/4` Ligatures & Mamari Ethnography | [`WAVE14_ADVANCED_GRAMMAR_AND_CALENDAR.md`](analysis/WAVE14_ADVANCED_GRAMMAR_AND_CALENDAR.md) | [`PARALLEL_SUBSTITUTIONS`](data/WAVE14_PARALLEL_SUBSTITUTIONS.csv) · [`EXTENDED_SIGN_CLASSIFIER`](data/WAVE14_EXTENDED_SIGN_CLASSIFIER.csv) · [`MULTISIGN_LIGATURE_GRAMMAR`](data/WAVE14_MULTISIGN_LIGATURE_GRAMMAR.csv) · [`MAMARI_ETHNOGRAPHY_AUDIT`](data/WAVE14_MAMARI_ETHNOGRAPHY_AUDIT.csv) |
| **Wave 15** | Canonical Allograph Corpus (`54→22`), `+49` Hidden Formulas & `89.7%` Syntactic Parse | [`WAVE15_CANONICAL_ALLOGRAPH_PARSER.md`](analysis/WAVE15_CANONICAL_ALLOGRAPH_PARSER.md) | [`ALLOGRAPH_CLUSTERS`](data/WAVE15_CANONICAL_ALLOGRAPH_CLUSTERS.csv) · [`CROSSFAMILY_FORMULAS`](data/WAVE15_CANONICAL_CROSSFAMILY_FORMULAS.csv) · [`CLAUSE_SYNTAX`](data/WAVE15_CANONICAL_CLAUSE_SYNTAX.csv) |
| **Wave 16** | Staff `I` & Honolulu `T` Entry-Head Forensics & Genealogy Chaining Falsification | [`WAVE16_STAFF_ENTRY_HEAD_FORENSICS.md`](analysis/WAVE16_STAFF_ENTRY_HEAD_FORENSICS.md) | [`STAFF_CHAINING_TESTS`](data/WAVE16_STAFF_CHAINING_TESTS.csv) · [`POST076_RARE_ENTRY_HEADS`](data/WAVE16_POST076_RARE_ENTRY_HEADS.csv) |
| **Waves 17–20** | Cross-Genre Bridge (`5.68×` Ritual), Clause Boundaries, 21-Tablet Chant Index & 5-Fold CV Benchmark (`-47.5%` PPL) | [`WAVES17_TO_20_SYNTHESIS_AND_BENCHMARK.md`](analysis/WAVES17_TO_20_SYNTHESIS_AND_BENCHMARK.md) | [`CROSS_GENRE_BRIDGE`](data/WAVE17_CROSS_GENRE_BRIDGE.csv) · [`CLAUSE_BOUNDARIES`](data/WAVE18_NARRATIVE_CLAUSE_BOUNDARIES.csv) · [`CHANT_VS_PROSE`](data/WAVE19_CHANT_VS_PROSE_PROFILES.csv) · [`MASTER_BENCHMARK`](data/WAVE20_MASTER_BENCHMARK_AND_FRONTIER.csv) |
| **Waves 21–30** | Exhaustive Compendium: `26` CMH-Verified Metoro Anchors, Unsupervised PPMI-SVD, `Gv↔I↔T` Split, Typology Closure (`β=0.402`) & Entropy Ceiling | [`WAVES21_TO_30_EXHAUSTIVE_COMPENDIUM.md`](analysis/WAVES21_TO_30_EXHAUSTIVE_COMPENDIUM.md) | [`WAVE21`](data/WAVE21_TOP3_FRAMES_FORENSICS.csv) · [`WAVE22`](data/WAVE22_METORO_FULL_CORPUS_AUDIT.csv) · [`WAVE23`](data/WAVE23_UNSUPERVISED_PPMI_CLUSTERS.csv) · [`WAVE24`](data/WAVE24_DISCOURSE_RECTO_VERSO.csv) · [`WAVE25`](data/WAVE25_SCRIPT_TYPOLOGY_CLOSURE.csv) · [`WAVE26`](data/WAVE26_METORO_CMH_VERIFICATION.csv) · [`WAVE27`](data/WAVE27_CROSS_TABLET_NETWORK.csv) · [`WAVE28`](data/WAVE28_VISUAL_COMPLEXITY_ZIPF.csv) · [`WAVE29`](data/WAVE29_DIRECTIONAL_ASYMMETRY.csv) · [`WAVE30`](data/WAVE30_ENTROPY_CEILING_COMPENDIUM.csv) |
| **Wave 31** | Constrained Decipherment Edition (`40` Verified Anchors, `56.9%` Atomic / `46.0%` Full-Group Coverage, `27` 100%-Anchored Passages) | [`WAVE31_CONSTRAINED_DECIPHERMENT_EDITION.md`](analysis/WAVE31_CONSTRAINED_DECIPHERMENT_EDITION.md) | [`DECODED_PASSAGES`](data/WAVE31_DECODED_PASSAGES.csv) |
| **Waves 32–35** | Routes 1–4: Thomson Chant Alignment, CV Allographs (`600↔670`, `070↔530`), `H–P–Q` Stemmatics (`H≈Q`), `000` Imputation (`24.6%` Top-5), & Roussel Posterior Bounds (`53.35` bits) | [`WAVES32_TO_35_ROUTES1_TO_4.md`](analysis/WAVES32_TO_35_ROUTES1_TO_4.md) | [`WAVE32`](data/WAVE32_THOMSON_CHANT_ALIGNMENT.csv) · [`WAVE33`](data/WAVE33_CV_ALLOGRAPH_DISCOVERY.csv) · [`WAVE34`](data/WAVE34_STEMMATICS_IMPUTATION_REBUS.csv) · [`WAVE35`](data/WAVE35_CONSTRAINED_POSTERIOR_BOUNDS.csv) |
| **Waves 36–37** | Closed-Class Old Rapa Nui Particle Solver (`Fwd 0.7228 < Bwd 0.8150, p=0.6883` — Null) & Mamari Calendar Rosetta (`003.040` `12×` corpus-wide) | [`WAVE36_37_OLD_RAPANUI_PARTICLE_SOLVER_AND_MAMARI_ROSETTA.md`](analysis/WAVE36_37_OLD_RAPANUI_PARTICLE_SOLVER_AND_MAMARI_ROSETTA.md) | [`WAVE36`](data/WAVE36_PARTICLE_SYNTACTIC_SOLVER.csv) · [`WAVE37`](data/WAVE37_MAMARI_ROSETTA_CROSSCHECK.csv) |
| **Wave 38** | 2021–2026 External Literature Audit: 3D Tablet `D` (`0.9442` cos, `+14` signs), Davletshin `530` Title Slot (`69.0%` post-`076`), & Korovina (2026) / Davletshin Phonetic Stress-Test | [`WAVE38_EXTERNAL_2021_2026_LITERATURE_BENCHMARK.md`](analysis/WAVE38_EXTERNAL_2021_2026_LITERATURE_BENCHMARK.md) | [`WAVE38`](data/WAVE38_EXTERNAL_2021_2026_BENCHMARK.csv) |
| **Wave 39** | Full `rongopy` + Horley (2021) 126-Sign Encoding (`77.8%` V reduction), 146 Parallel Passages (`290` `5.41×` starter, `711` `7.21×` ender), & Archaic *Kaikai* Chant SA Control (`Fwd -3.4114 < Bwd -3.3890`) | [`WAVE39_RONGOPY_HORLEY2021_BENCHMARK.md`](analysis/WAVE39_RONGOPY_HORLEY2021_BENCHMARK.md) | [`WAVE39`](data/WAVE39_RONGOPY_HORLEY2021_BENCHMARK.csv) |
| **Waves 40–42** | Hybrid Logosyllabic Model (Pure-Geo SA Null, Complement Concordance Null), Bound-Affix Morphology (`14` Left-Locks `p=3e-166`, `16` Right-Locks `p=1.6e-58`), & Fused vs. Unfused Directional Symmetry Resolution (`88.8% L→R` inside vs `10.0%` across) | [`WAVES40_TO_42_HYBRID_LOGOSYLLABIC_AND_LIGATURE_MORPHOLOGY.md`](analysis/WAVES40_TO_42_HYBRID_LOGOSYLLABIC_AND_LIGATURE_MORPHOLOGY.md) | [`WAVE40`](data/WAVE40_HYBRID_LOGOSYLLABIC_MODEL.csv) · [`WAVE41`](data/WAVE41_BOUND_AFFIX_MORPHOLOGY.csv) · [`WAVE42`](data/WAVE42_FUSED_VS_UNFUSED_CONTROL.csv) |
| **Waves 43–45** | Final Computational Frontier: `H–P–Q` Variant Diffs (`10` residual Horley allographs, `4.3%` Pic→2Geo), Compound-Block Word Grammar (`TTR@1k = 0.374` vs *Kaikai* `0.373`), & Staff `I` Roster Forensics (`512` entries, `2.27` groups/entry, `0.78%` chain) | [`WAVES43_TO_45_FINAL_COMPUTATIONAL_FRONTIER.md`](analysis/WAVES43_TO_45_FINAL_COMPUTATIONAL_FRONTIER.md) | [`WAVE43`](data/WAVE43_VARIANT_SPELLING_DIFFS.csv) · [`WAVE44`](data/WAVE44_COMPOUND_WORD_LEVEL_GRAMMAR.csv) · [`WAVE45`](data/WAVE45_STAFF_PROPER_NAME_FORENSICS.csv) |
| **Waves 46–50** | Grand 50-Wave Closure: Non-HPQ Diffs (`6.2%` Pic→2Geo), Compound Semantics (Same-HEAD & Same-SUFFIX `p=0.0020`), Even-Lag Couplet MI Peaks (`d=2,4`), Compound Line-Wrap Continuity (`z=+2.58, p=0.010`), & 15th-c. 3D Tablet `D` Continuity (`z=+0.82`) | [`WAVES46_TO_50_GRAND_CLOSURE_SUITE.md`](analysis/WAVES46_TO_50_GRAND_CLOSURE_SUITE.md) | [`WAVE46`](data/WAVE46_NONHPQ_PARALLEL_DIFFS.csv) · [`WAVE47`](data/WAVE47_COMPOUND_DISTRIBUTIONAL_SEMANTICS.csv) · [`WAVE48`](data/WAVE48_LONG_RANGE_MI_DECAY.csv) · [`WAVE49`](data/WAVE49_COMPOUND_LINE_WRAP_CONTINUITY.csv) · [`WAVE50`](data/WAVE50_DIACHRONIC_TABLET_D_OUTLIER.csv) |
| **Waves 51–53** | Compound-Block Grammar: `HEAD×SUFFIX` Selection (Universal `3, 52` vs Class-Locked `1, 63, 430, 69`), Poetic Couplet Concord (`d=1` `DiffHEAD_SameSUFFIX z=+11.22`; `d=2` `Exact z=+25.24`), & 6-Class Phrase Templates (`z=+13.14`) | [`WAVES51_TO_53_COMPOUND_GRAMMAR_AND_COUPLET_SYNTAX.md`](analysis/WAVES51_TO_53_COMPOUND_GRAMMAR_AND_COUPLET_SYNTAX.md) | [`WAVE51`](data/WAVE51_HEAD_SUFFIX_SELECTION.csv) · [`WAVE52`](data/WAVE52_POETIC_COUPLET_GRAMMAR.csv) · [`WAVE53`](data/WAVE53_COMPOUND_PHRASE_SYNTAX.csv) |
| **Waves 54–55** | Rigid 4-Slot Morphological Template (`HEAD → Inner 200/1/9 → Medial 6/10 → Outer 3/76/5/74`; `6→3` `55–0`, `p=5.55e-17`) & Automated Stanza Segmentation (`140` stanzas across `13` tablets) | [`WAVES54_TO_55_TEMPLATE_AND_STANZA_GRAMMAR.md`](analysis/WAVES54_TO_55_TEMPLATE_AND_STANZA_GRAMMAR.md) | [`WAVE54`](data/WAVE54_MULTISUFFIX_SLOT_TEMPLATE.csv) · [`WAVE55`](data/WAVE55_STANZA_SEGMENTATION.csv) |
| **Waves 56–57** | Pre-Contact Origin & Glottographic Proof: 15th-c. 3D Tablet `D` Continuity (`HEAD→SUFF 93.8%, p=1.31e-10`; `Slot1→Slot3 100.0%`), Sproat Classifier (`H2/H1=0.448`, `β=0.654`), & `9` Dual-Function Rebus/Grammaticalized Picture-Words (`3, 9, 76, 1, 52, 8, 63, 40, 5`) | [`WAVES56_TO_57_ORIGIN_AND_GLOTTOGRAPHIC_PROOF.md`](analysis/WAVES56_TO_57_ORIGIN_AND_GLOTTOGRAPHIC_PROOF.md) | [`WAVE56`](data/WAVE56_PRECONTACT_GRAMMAR_CONTINUITY.csv) · [`WAVE57`](data/WAVE57_GLOTTOGRAPHIC_AND_REBUS_AUDIT.csv) |
| **Waves 58–59** | Inflectional Suffix Paradigm Decoding (`11/15` Slot-3 pairs `99.3%` mutually exclusive; Concord `3/10/6/40/9` vs Class-Locked `1/63/76/8/5`) & Complete 13-Tablet Discourse Genre Map (Recto→Verso shift $\chi^2=10.84, p=0.028$; `G` `3→76`, `H` `Prose→10`) | [`WAVES58_TO_59_SUFFIX_PARADIGM_AND_DISCOURSE_MAP.md`](analysis/WAVES58_TO_59_SUFFIX_PARADIGM_AND_DISCOURSE_MAP.md) | [`WAVE58`](data/WAVE58_SUFFIX_PARADIGM_DECODING.csv) · [`WAVE59`](data/WAVE59_TABLET_DISCOURSE_GENRE_MAP.csv) |
| **Waves 60–61** | Cross-Tablet Stanza Genealogy (`252` linked pairs, `106` cross-family 3-block echoes, `z=+14.45, p=0.0050`, `A↔R:9`) & Multi-Feature CV Allograph Audit (`126`-dim HOG/Grid AUROC `0.5818`, `600↔670` & `065↔095`) + Open-Source `rongorongo_lab.py` & Interactive Explorer | [`WAVES60_TO_61_STANZA_GENEALOGY_AND_CV_CLUSTERING.md`](analysis/WAVES60_TO_61_STANZA_GENEALOGY_AND_CV_CLUSTERING.md) | [`WAVE60`](data/WAVE60_STANZA_GENEALOGY_NETWORK.csv) · [`WAVE61`](data/WAVE61_CV_ALLOGRAPH_CLUSTERING.csv) · [`rongorongo_lab.py`](rongorongo_lab.py) |
- **Waves 1–6 (Paleography, Solvers & Corpora):** `WAVE6_SCRIBAL_LINEWRAP_TOPICS.csv` · `STAFF_HONOLULU_T_COMPARISON.csv` · `CALENDAR_PERIODICITY_LAYOUT_SCAN.csv` · `ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.csv` · `HMM_POS_GRAMMAR_ALIGNMENT.csv` · `GRAMMAR_TRIGRAM_SOLVER_RESULTS.csv` · `SCRIBAL_CONFUSION_MATRIX_CEIPP.csv` · `METORO_1874_ALIGNMENT_AUDIT.csv` · `KOBER_MORPHOSYNTACTIC_PARADIGMS.csv` · `PHONETIC_SOLVER_EXHAUSTION_AUDIT.csv` · `NON_MAORI_POLYNESIAN_BENCHMARK.csv` · `SYLLABARY_REDUCTION_55_CLUSTERS.csv` · `VISUAL_DISTRIBUTIONAL_GLYPH_PAIRS.csv` · `TABLET_STEMMATOLOGY_NETWORK.csv` · `DAMAGED_GLYPH_RESTORATIONS_CEIPP.csv` · `MAMARI_CALENDAR_SEQUENCE_AUDIT.csv` · `PARALLEL_PASSAGES_CEIPP.csv` · `ALLOGRAPH_CANDIDATES_CEIPP.csv` · `TABLET_TYPOLOGY_CEIPP.csv` · `ROUSSEL_1908_LEXICON_EXTRACTED.csv`
