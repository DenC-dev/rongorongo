# Rongorongo Computational Research Lab (`DenC-dev/rongorongo`)

Reproducible computational epigraphy, structural linguistics, and falsification-first statistical analysis of the undeciphered **Rongorongo** script of Rapa Nui (Easter Island).

> **Scientific Ethos:** Every quantitative claim in this repository is paired with a Monte Carlo permutation null, a **reversed-order directionality control (`Bwd` vs. `Fwd`)**, and held-out cross-validation. We never claim phonetic decipherment unless a mapping beats both random permutations *and* a reversed-corpus control on held-out tablets.

---

## Corpus & Comparative Data Scale

| Resource | Scale | Coverage |
|---|---|---|
| **CEIPP Rongorongo Corpus** | **26/26** known objects on disk; **23/26** cleanly parsed | **283 lines · 10,998 glyph groups · 14,821 atomic signs** (>99% of surviving legible glyphs) |
| **Pan-Polynesian Blended LM** | **12,366,954 mapped syllables** across 7 languages | 1860s Rapa Nui (Roussel 1908 + Churchill 1912 + Thomson 1891) + 19th-c. Bibles in **Māori (1858)**, **Rarotongan (1888)**, **Tahitian (1878)**, **Hawaiian (1908)**, **Samoan (1872)**, **Tongan (1884)** |
| **Barthel Sign Drawings** | **477** extracted individual glyph bitmaps | Paired with CEIPP distributional vectors across `147` signs (`freq ≥ 10`, `10,731` pairs) |
| **Metoro (1874) Chants** | **82** 1-to-1 matched lines (`A, B, C, E`) | Phrase-delimited 1874 Rapa Nui readings aligned against CEIPP lines |
| **Verified Primary Archive** | **49** verified primary sources | Manifest in `data/ACQUISITION_MANIFEST_VERIFIED_2026-12-31_v7.csv` |

---

## Key Verified Findings

### 1. Script Typology: A ~100–115-Sign Holistic Logosyllabary Encoding Polynesian Speech
- **Pan-Polynesian Reduplication Fingerprint:** Across all six 19th-century Polynesian running-text Bibles, syllable-level disyllabic reduplication (`ABAB`, e.g., *rongo-rongo*, *mata-mata*) falls tightly in **`9.72–22.73` per 1,000 syllables** (vs. `0.31–2.62` per 1,000 words). **CEIPP Rongorongo (`14.84` vs. `0.88` shuffled null)** sits dead-center in the Polynesian syllable band—virtually identical to **Tahitian (`14.65`)** (`analysis/NON_MAORI_POLYNESIAN_BENCHMARK.md`).
- **Inventory Reduction Sweep (`K = 294 → 40`):** Collapsing CEIPP to Pozdniakov's 52-sign pure syllabary over-compresses entropy ($H_1 = 3.040$, $H_{2|1} = 2.647$ bits vs. Proto-East-Polynesian $H_1 = 4.909$, $H_{2|1} = 4.512$). CEIPP intersects the PEP information profile between **`K = 90` and `K = 120`**, matching a **~100–115-sign logosyllabary** (~50 core syllables + ~50–65 logograms/determinatives) (`analysis/FRONTIER_WAVE2_COMPLETE_REPORT.md`).
- **2026 Abugida / Sub-Glyph Body-Part Hypothesis Falsified:** Testing the 2026 proposal (Dunn 2026) that composite `200–699` figures encode factored head/arms/legs phonetic stacks fails all three empirical tests: anatomical zone vs. left/right context asymmetry is null (`Head r_L = -0.0115, p = 0.6547`; `Arms r_L = +0.0106, p = 0.3293`; `Legs r_R = +0.0346` fails Bonferroni), cross-boundary seam MI (`Tail[t-1] → Head[t]`) is indistinguishable from chance under both OpenCV (`z = +0.51, p = 0.2854`) and Barthel decimal (`z = +0.84, p = 0.1976`) decompositions (with `Head → Head` beating the seam), and composite `AA` reduplication (`29.30/1k`) is lower than simple geometric signs (`31.24/1k`) (`analysis/ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md`).

### 2. Pre-Phonetic Grammar (Kober Method), Unsupervised POS-HMM & Metoro (1874) Alignment
- **Animate (`+076`) vs. Inanimate (`+010`) Suffix Split ($\chi^2 = 1237.0, p = 2.77 \times 10^{-178}$, Cramér's $V = 0.521$):** Across `652` suffixed ligatures (`20` stems × `8` productive bound suffixes), **every major living-creature icon** (`600` bird, `200` person, `700` fish, `606` bird) selects **`+076`** (Fused Animate→`076` vs. Inanimate→`010` Fisher OR = `15.71×`, `p = 3.67e-24`; Detached `010` = `0` hits, proving `010` is strictly bound), whereas geometric/artifact/plant stems select **`+010`** and seated/ritual stems lock onto **`+003`** (`analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md`, `analysis/PREPRINT_RONGORONGO_BENCHMARK_2026.md`).
- **Unsupervised 8-State HMM POS-Grammar Alignment (`8! = 40,320`):** Aligning an unsupervised 8-state HMM on the cleaned CEIPP stream against Polynesian syntactic transitions achieves **`r = +0.4178` (`z = +3.91`)**, lifting the solver's held-out forward-vs.-backward directional gap from `-0.0107` (Gen 1 unconstrained bigram) → `+0.0224` (Gen 2 syntax-constrained bigram) → **`+0.0491` nats** (Gen 3 cleaned + HMM POS + trigram + scribal confusion), while still leaving `0 / 25` core signs above the `≥ 90%` phonetic convergence threshold (`analysis/WAVE4_HMM_POS_AND_TRIGRAM_SOLVER.md`).
- **Metoro (1874) Verified Iconic Inventory (`z = +9.63, p = 0.0020`):** Across 82 matched lines of `A, B, C, E`, Metoro's Rapa Nui words align within **`4%–9%`** of the exact forward glyph position (`003` *maro* `r = +0.953`, `067` *niu* `+0.891`, `007` *rei* `+0.890`, `063` *toki* `+0.888`, `040/041` *marama* `+0.887/+0.848`, `760` *moko* `+0.887`, `380` *kiore* `+0.829`, `060` *vae* `+0.802`, `730` *mago* `+0.741`, `600` *manu* `+0.696`).

### 3. Mathematical Proof of the Statistical Phonetic Identifiability Wall
- **Every Published Phonetic Hypothesis Fails the Reversed-Order Control:** Across 1860s Roussel Rapa Nui, 1858 Māori, five non-Māori Polynesian Bibles, and our 12.37M-syllable PEP Blended LM, Davletshin (2022) Core 7 (`z = +1.17, p = 0.1229`), Davletshin Extended (`BWD!`), Acrophonic Rebus (`BWD!`), and Frequency-Rank Alignment (`z = +5.67`, **`BWD!`**) all fail directionality (`analysis/PHONETIC_EXHAUSTION_REPORT.md`).
- **960,000-State Global Optimization Control:** Searching 12 independent Simulated Annealing restarts (`960,000` states) on held-out 20% tablets beats random by `+6.6σ` (`−3.2524` vs. `−4.8757`), **but a Reversed-Corpus Global Solver (`CEIPP_BACKWARDS → PEP`) scores `−3.2417` (gap = `−0.0107` nats/bigram — zero directional signal)** and restarts agree only `35.3%` of the time.

### 4. Paleography, Stemmatology, Calendar, Periodicity & Damaged-Glyph Restoration
- **Computer-Vision + Distributional Glyph Clustering (`477` Barthel Drawings):** Global visual vs. distributional correlation is $r = +0.0564$ (`n = 10,731` pairs), separating **25 True Allograph Candidates**, **97 Graphic-Family Homoglyphs**, and **16 Suppletive Distributional Twins** led by the lunar crescents **`040 ↔ 041`** (`vis = 0.239, dist = 0.465`).
- **Full 27-Pair Tablet Stemmatology (`145` Parallel Blocks):** Confirms the `H–P–Q` triad (`93.1–94.2%` identity; native-rosewood `H` closest to archetype, $\chi^2 = 14.19, p = 0.00083$), near-exact `G–K` copy (`140` glyphs at `97.1%`), and hub tablets **`H`**, **`B`**, and **`E`**, plus a full empirical scribal confusion matrix (`data/SCRIBAL_CONFUSION_MATRIX_CEIPP.csv`).
- **Calendar, Periodicity & Staff Genre:** Mamari (`Ca06–Ca09`: 8 blocks, `28` crescents, `390` `194.3×` enriched) is **unique** in the surviving corpus (`max 28` crescents per 60-sign window vs. `<= 9` on all other tablets). Across all `23` tablets, **only two objects** exhibit statistically regular periodic delimiter spacing—**Santiago Staff (`I`, `076`, `mean_gap = 4.4`, `CV = 0.381`, `z = -14.04, p = 0.0020`)** and **Honolulu Fragment (`T`, `076`, `mean_gap = 5.2`, `CV = 0.543`, `z = -2.26, p = 0.0040`)**, identifying `T` as a second `076`-delimited stanza/list object (`analysis/CALENDAR_PERIODICITY_LAYOUT_SCAN.md`). On `I`, linear father→son genealogy chaining (`1.22%` vs. `0.94%`, `p = 0.3127`) is refuted in favor of thematically grouped stanzas (`p = 0.0110`).
- **1,446 Damaged-Glyph Restorations:** 5-fold calibrated restorations (`Tier-1 Parallel`: `55.2%` Top-1 / `59.1%` Top-3; `Tier-2 High`: `41.5%` / `48.6%`), confirming Barthel `!` `65.5%` vs. `?` `32.4%` (`data/DAMAGED_GLYPH_RESTORATIONS_CEIPP.csv`).

---

## Repository Map

### `analysis/` — Technical Reports
- `PREPRINT_RONGORONGO_BENCHMARK_2026.md` — Publication-ready 2026 benchmark preprint (detached-vs.-fused proof, syntax-constrained SA, scribal confusion, Mini-Rosetta checks)
- `ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md` — Empirical falsification of the 2026 sub-glyph body-part / abugida hypothesis
- `CALENDAR_PERIODICITY_LAYOUT_SCAN.md` — Corpus-wide lag autocorrelation, regular delimiter-spacing (`I` & `T` `076` cadence), and secondary lunar-calendar scan
- `WAVE4_HMM_POS_AND_TRIGRAM_SOLVER.md` — Unsupervised 8-state HMM POS-grammar alignment (`r = +0.4178, z = +3.91`) & trigram solver audit
- `METORO_1874_AND_KOBER_MORPHOSYNTAX.md` — Metoro 1874 alignment (`z = +9.63`) & Kober Animate/Inanimate paradigm grid (`p = 2.77e-178`)
- `PHONETIC_EXHAUSTION_REPORT.md` — Hypothesis tests + 960,000-state global SA identifiability proof
- `FRONTIER_WAVE2_COMPLETE_REPORT.md` — 12.37M PEP LM, 55-sign syllabary sweep, 477-drawing CV clustering, Staff genealogy, 27-pair stemmatology
- `NON_MAORI_POLYNESIAN_BENCHMARK.md` — 10.26M-syllable non-Māori benchmark (Rarotongan, Tahitian, Hawaiian, Samoan, Tongan)
- `SIX_FRONTIER_EXPERIMENTS.md` — Allograph merge, ligature order inversion, reduplication fingerprint, compound entropy, `H/P/Q` stemmatology, genre isolation
- `MAMARI_CALENDAR_CROSSREADING_AUDIT.md` — 8-block Mamari calendar audit
- `DAMAGED_GLYPH_IMPUTATION_REPORT.md` — 1,446 confidence-scored restorations
- `FULL_26_TABLET_AND_2M_LM_BENCHMARK.md` — World corpus inventory & initial 1.92M-syllable benchmark
- `GAP_CLOSING_STRUCTURAL_SUITE.md` — Parallel passages, allographs, 4-policy CEIPP ablation, 5-fold MLM
- `DAVLETSHIN_2022_AND_ROUSSEL_1908_AUDIT.md` — Roussel (1908) digitization & `rongopy` bug audit

### `data/` — Machine-Readable Datasets
- `ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.csv` · `CALENDAR_PERIODICITY_LAYOUT_SCAN.csv`
- `HMM_POS_GRAMMAR_ALIGNMENT.csv` · `GRAMMAR_TRIGRAM_SOLVER_RESULTS.csv` · `SCRIBAL_CONFUSION_MATRIX_CEIPP.csv`
- `METORO_1874_ALIGNMENT_AUDIT.csv` · `KOBER_MORPHOSYNTACTIC_PARADIGMS.csv`
- `PHONETIC_SOLVER_EXHAUSTION_AUDIT.csv` · `NON_MAORI_POLYNESIAN_BENCHMARK.csv`
- `SYLLABARY_REDUCTION_55_CLUSTERS.csv` · `VISUAL_DISTRIBUTIONAL_GLYPH_PAIRS.csv` · `TABLET_STEMMATOLOGY_NETWORK.csv`
- `DAMAGED_GLYPH_RESTORATIONS_CEIPP.csv` · `MAMARI_CALENDAR_SEQUENCE_AUDIT.csv` · `PARALLEL_PASSAGES_CEIPP.csv`
- `ALLOGRAPH_CANDIDATES_CEIPP.csv` · `TABLET_TYPOLOGY_CEIPP.csv` · `RONGORONGO_26_OBJECTS_INVENTORY.csv`
- `ROUSSEL_1908_LEXICON_EXTRACTED.csv` · `ACQUISITION_MANIFEST_VERIFIED_2026-12-31_v7.csv`
