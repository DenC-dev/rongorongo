# Rongorongo Computational Research Lab (`DenC-dev/rongorongo`)

Reproducible computational epigraphy, structural linguistics, and falsification-first statistical analysis of the undeciphered **Rongorongo** script of Rapa Nui (Easter Island).

> **Scientific Ethos:** Every quantitative claim in this repository is paired with a Monte Carlo permutation null, a **reversed-order directionality control (`Bwd` vs. `Fwd`)**, and held-out cross-validation. We never claim phonetic decipherment unless a mapping beats both random permutations *and* a reversed-corpus control on held-out tablets.

---

## Corpus & Comparative Data Scale

| Resource | Scale | Coverage |
|---|---|---|
| **CEIPP Rongorongo Corpus** | **26/26** known objects on disk; **23/26** cleanly parsed | **283 lines · 10,998 glyph groups · 14,821 atomic signs** (`14,428` clean excl. `000`) |
| **Pan-Polynesian Blended LM** | **12,366,954 mapped syllables** across 7 languages | 1860s Rapa Nui (Roussel 1908 `3,459` entries + Churchill 1912 + Thomson 1891) + 19th-c. Bibles in **Māori**, **Rarotongan**, **Tahitian**, **Hawaiian**, **Samoan**, **Tongan** |
| **Barthel Sign Drawings** | **477** extracted individual glyph bitmaps | Paired with CEIPP distributional vectors across `147` signs (`freq ≥ 10`, `10,731` pairs) |
| **Metoro (1874) Chants** | **82** 1-to-1 matched lines (`A, B, C, E`) | Phrase-delimited 1874 Rapa Nui readings aligned against CEIPP lines |
| **Verified Primary Archive** | **49** verified primary sources | Manifest in `data/ACQUISITION_MANIFEST_VERIFIED_2026-12-31_v7.csv` |

---

## Key Verified Findings (Waves 1–12)

### 1. Script Typology: A ~100–115-Sign Holistic Logosyllabary Encoding Productive Polynesian Speech
- **Natural-Language Information Band & Reduplication:** CEIPP's disyllabic reduplication (`ABAB = 14.84/1k` vs. `0.88` shuffled null) sits dead-center in the Pan-Polynesian syllable band (`9.72–22.73/1k`, matching Tahitian `14.65/1k`), while its entropy profile (`K = 90–120` logosyllabary) sits alongside **Indus Valley (`H2|1 = 3.232 bits`)** and **Linear A (`H1 = 5.22 bits`)**—far above low-entropy anomalies like Voynich-B (`1.98 bits`) (`analysis/NON_MAORI_POLYNESIAN_BENCHMARK.md`, `analysis/WAVE6_SCRIBAL_LINEWRAP_TOPICS_CROSSSCRIPT.md`).
- **2026 Abugida / Sub-Glyph Body-Part Hypothesis Falsified (3/3 Tests):** Composite `200–699` figures show zero Head→Left context asymmetry (`r = -0.0115, p = 0.6547`), null cross-boundary `Tail[t-1] → Head[t]` seam MI under both OpenCV (`z = +0.51, p = 0.2854`) and Barthel decimal (`z = +0.84, p = 0.1976`) decompositions (with `Head → Head` beating the seam), and lower `AA` reduplication (`29.30/1k`) than simple signs (`31.24/1k`) (`analysis/ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md`).
- **Continuous Boustrophedon Prose:** Signs wrap continuously across inverted boustrophedon line turns (`z = +4.69, p = 0.0020` across `228` wraps; strongest on `C +5.05`, `P +4.69`, `H +3.91`), whereas `076`-catalogs like Staff `I` (`+0.59, p = 0.26`) are line-independent (`analysis/WAVE6_SCRIBAL_LINEWRAP_TOPICS_CROSSSCRIPT.md`).

### 2. Decoded Pre-Phonetic Grammar (Top-50 Lexicon Covering `63.7%` of CEIPP)
- **Kober Animate (`+076`) vs. Inanimate (`+010`) Suffix Split ($\chi^2 = 1237.0, p = 2.77 \times 10^{-178}$, Fisher OR `15.71×`):** Living-creature icons select `+076`, geometric/artifact/plant stems select strictly bound `+010` (`0.7%` standalone), and narrative ritual stems lock onto `+003` (`31.2×` Narrative-exclusive) (`analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md`, `analysis/WAVE11_CORE_GEOMETRIC_DICTIONARY.md`).
- **Strict Polynesian Head-Initial (`Noun + Modifier`) Compounds (`p = 0.0020`):** Across `1,473` non-suffix `A.B` compounds, **`83.9%`** are strictly one-way (`A.B` never reverses to `B.A`) and figurative icons (`200–799`) occupy the Left Head slot **`2.16×`** more often (`51.9%` vs. `24.0%`, `flip p = 0.0020`), with anthropomorphic figures `200` (`61` distinct right-hand partners) and `300` (`45`) acting as productive left-hand heads (`analysis/WAVE9_MORPHEME_COMPOUNDS_REBUS.md`, `analysis/WAVE12_FULL_GRAMMAR_SYNTAX.md`).
- **Empirical Clause-Transition Grammar & Pre-Nominal Particle `070`:** **`070`** (`71.1%` standalone, $\Delta H = +0.53$, `AA = 2`) opens fresh phrases right after Animate `+076` (**`SUF_076_ANIM → PART_070` `4.54×`, `z = +8.14`**) and introduces Animate icons `1.68×` above background. Ritual suffixed phrases chain at **`3.82×` (`z = +16.90`)** and mutually repel `+076` (`0.18×, z = -4.73`). Meanwhile, **`001`** (`n = 770`, #1 sign) is falsified as Rapa Nui *te* ("the")—it takes bound suffixes `115×`, sits after figurative heads `74.0%` of the time (`380.001.003` `49×`), and doubles standalone `29×` (`analysis/WAVE8_PARTICLES_AND_PHRASE_SEGMENTATION.md`, `analysis/WAVE10_SIGN_001_FORENSICS.md`, `analysis/WAVE12_FULL_GRAMMAR_SYNTAX.md`).
- **Literal Icons vs. Rebus Candidates & No Initial Phonetic Complements:** Metoro's 1874 forward iconic alignment (`z = +9.63, p = 0.0020`) separates pure literal icons (`600` *manu*, `380` *kiore*, `760` *moko*, `060` *vae*, `0%` animacy mismatch) from strong rebus/grammaticalized signs (`003` *maro* `81.1%` suffix, `063` *toki* `49.5%`, `006` *rima* `46.0%` + `50%` animacy split, `700` *ika* `31.2%` animacy split). Iconic signs sharing initial Rapa Nui syllables show zero phonetic-complement prefix sharing (`z = -0.11, p = 0.4910`) (`analysis/WAVE7_LINGUISTIC_DECIPHERMENT_SUITE.md`, `analysis/WAVE9_MORPHEME_COMPOUNDS_REBUS.md`).

### 3. Genre Discovery, Stemmatology & The Phonetic Identifiability Wall
- **Honolulu Fragment (`T`) Confirmed as Companion to Santiago Staff (`I`):** Across all 23 tablets, **only `I` (`z = -14.04, p = 0.0020`) and `T` (`z = -2.26, p = 0.0040`)** have statistically regular periodic delimiter spacing (both using `076` at a `3.4`-sign stanza cadence). Even with `000` and `076` removed, `I` is `T`'s #1 lexical match (`uni cos = 0.5919`, `12` shared clean 3-grams vs. `0–1` elsewhere, shared `Tail` closing slot `090/430` `p = 0.0100`, `0%` linear genealogy chaining), independently confirmed by unsupervised NMF Topic 6 (`I = 2.90`, `T = 2.57`) (`analysis/CALENDAR_PERIODICITY_LAYOUT_SCAN.md`, `analysis/STAFF_HONOLULU_T_COMPARISON.md`).
- **Mamari Calendar (`Ca06–Ca09`) Is Unique:** `28` crescents in a 60-sign window + `9` `390` dividers (`194.3×` enriched); no other tablet exceeds `9` crescents/60 signs (`analysis/MAMARI_CALENDAR_CROSSREADING_AUDIT.md`, `analysis/CALENDAR_PERIODICITY_LAYOUT_SCAN.md`).
- **Scribal-Hand Clustering & 1,446 Damaged-Glyph Restorations:** The `H–P–Q` triad shares both text (`93.1–94.2%`) and scribal hand (`dist = 2.32–2.82` vs. mean `3.99`), whereas `97.1%`-identical `G–K` was carved by two distinct hands (`dist = 4.78`). Calibrated 5-fold restorations achieve `55.2%` Top-1 (`Tier-1 Parallel`).
- **Phonetic Identifiability Wall:** Every published phonetic key (including Davletshin 2022) fails the reversed-corpus control. Adding Kober grammar + 8-state HMM POS (`r = +0.4178, z = +3.91`) + trigram + scribal confusion lifts the held-out `Fwd − Bwd` gap from `-0.0107` → `+0.0224` → **`+0.0491` nats**, but `0 / 25` core signs reach `≥ 90%` phonetic convergence without external anchors (`analysis/PHONETIC_EXHAUSTION_REPORT.md`, `analysis/WAVE4_HMM_POS_AND_TRIGRAM_SOLVER.md`).

---

## Repository Map

### `analysis/` — Technical Reports
- `WAVE12_FULL_GRAMMAR_SYNTAX.md` — Prefix (`haka-`) scan, empirical clause-transition rules (`SUF_076→070` `4.54×`), & Top-50 grammar lexicon (`63.7%` coverage)
- `WAVE11_CORE_GEOMETRIC_DICTIONARY.md` — Functional grammar dictionary of Top 8 geometric signs (`24.3%` of CEIPP)
- `WAVE10_SIGN_001_FORENSICS.md` — Forensic study of Sign `001` (falsifying *te*, proving `380.001.003` medial stem role)
- `WAVE9_MORPHEME_COMPOUNDS_REBUS.md` — 1860s Rapa Nui morpheme alignment, head-initial compound proof (`p = 0.0020`), & internal rebus detector
- `WAVE8_PARTICLES_AND_PHRASE_SEGMENTATION.md` — `070` vs. `071` particle deep-dive & 1,800-phrase grammar segmentation
- `WAVE7_LINGUISTIC_DECIPHERMENT_SUITE.md` — Cross-iconic phonetic complement test, VSO branching, & Roussel 1908 `ABAB` reduplication anatomy
- `WAVE6_SCRIBAL_LINEWRAP_TOPICS_CROSSSCRIPT.md` — Scribal-hand clustering, boustrophedon line-wrap continuity (`z = +4.69`), NMF topics, & cross-script entropy
- `STAFF_HONOLULU_T_COMPARISON.md` — Structural & lexical proof linking Honolulu Fragment (`T`) to Santiago Staff (`I`)
- `CALENDAR_PERIODICITY_LAYOUT_SCAN.md` — Corpus-wide autocorrelation, periodic delimiter scan, & secondary calendar search
- `ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md` — 3-test empirical falsification of the 2026 sub-glyph body-part / abugida hypothesis
- `PREPRINT_RONGORONGO_BENCHMARK_2026.md` — Publication-ready 2026 benchmark preprint
- `WAVE4_HMM_POS_AND_TRIGRAM_SOLVER.md` — Unsupervised 8-state HMM POS alignment & trigram solver audit
- `METORO_1874_AND_KOBER_MORPHOSYNTAX.md` — Metoro 1874 iconic alignment (`z = +9.63`) & Kober paradigm grid (`p = 2.77e-178`)
- `PHONETIC_EXHAUSTION_REPORT.md` — Hypothesis exhaustion + 960,000-state global SA identifiability proof
- `FRONTIER_WAVE2_COMPLETE_REPORT.md` · `NON_MAORI_POLYNESIAN_BENCHMARK.md` · `SIX_FRONTIER_EXPERIMENTS.md` · `MAMARI_CALENDAR_CROSSREADING_AUDIT.md` · `DAMAGED_GLYPH_IMPUTATION_REPORT.md` · `GAP_CLOSING_STRUCTURAL_SUITE.md`

### `data/` — Machine-Readable Datasets
- `WAVE12_50SIGN_GRAMMAR_LEXICON.csv` · `WAVE12_CLAUSE_SYNTAX_TRANSITIONS.csv` · `WAVE11_CORE_GEOMETRIC_DICTIONARY.csv`
- `WAVE10_SIGN_001_FORENSICS.csv` · `WAVE9_MORPHEME_COMPOUNDS_REBUS.csv` · `WAVE8_PARTICLES_AND_PHRASE_SEGMENTATION.csv`
- `WAVE7_LINGUISTIC_DECIPHERMENT_SUITE.csv` · `WAVE6_SCRIBAL_LINEWRAP_TOPICS.csv` · `STAFF_HONOLULU_T_COMPARISON.csv`
- `CALENDAR_PERIODICITY_LAYOUT_SCAN.csv` · `ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.csv`
- `HMM_POS_GRAMMAR_ALIGNMENT.csv` · `GRAMMAR_TRIGRAM_SOLVER_RESULTS.csv` · `SCRIBAL_CONFUSION_MATRIX_CEIPP.csv`
- `METORO_1874_ALIGNMENT_AUDIT.csv` · `KOBER_MORPHOSYNTACTIC_PARADIGMS.csv` · `PHONETIC_SOLVER_EXHAUSTION_AUDIT.csv`
- `NON_MAORI_POLYNESIAN_BENCHMARK.csv` · `SYLLABARY_REDUCTION_55_CLUSTERS.csv` · `VISUAL_DISTRIBUTIONAL_GLYPH_PAIRS.csv`
- `TABLET_STEMMATOLOGY_NETWORK.csv` · `DAMAGED_GLYPH_RESTORATIONS_CEIPP.csv` · `MAMARI_CALENDAR_SEQUENCE_AUDIT.csv`
- `PARALLEL_PASSAGES_CEIPP.csv` · `ALLOGRAPH_CANDIDATES_CEIPP.csv` · `TABLET_TYPOLOGY_CEIPP.csv` · `ROUSSEL_1908_LEXICON_EXTRACTED.csv`
