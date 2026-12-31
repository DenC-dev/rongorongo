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

### 1. Script Typology: A ~100–115-Sign Logosyllabary Encoding Polynesian Speech
- **Pan-Polynesian Reduplication Fingerprint:** Across all six 19th-century Polynesian running-text Bibles, syllable-level disyllabic reduplication (`ABAB`, e.g., *rongo-rongo*, *mata-mata*) falls tightly in **`9.72–22.73` per 1,000 syllables** (vs. `0.31–2.62` per 1,000 words). **CEIPP Rongorongo (`14.84` vs. `0.88` shuffled null)** sits dead-center in the Polynesian syllable band—virtually identical to **Tahitian (`14.65`)** (`analysis/NON_MAORI_POLYNESIAN_BENCHMARK.md`).
- **Inventory Reduction Sweep (`K = 294 → 40`):** Collapsing CEIPP to Pozdniakov's 52-sign pure syllabary over-compresses entropy ($H_1 = 3.040$, $H_{2|1} = 2.647$ bits vs. Proto-East-Polynesian $H_1 = 4.909$, $H_{2|1} = 4.512$). CEIPP intersects the PEP information profile between **`K = 90` and `K = 120`**, matching a **~100–115-sign logosyllabary** (~50 core syllables + ~50–65 logograms/determinatives) (`analysis/FRONTIER_WAVE2_COMPLETE_REPORT.md`).

### 2. Pre-Phonetic Grammar (Kober Method) + Metoro (1874) Iconic Alignment
- **Animate (`+076`) vs. Inanimate (`+010`) Suffix Split ($\chi^2 = 1237.0, p = 2.77 \times 10^{-178}$, Cramér's $V = 0.521$):** Across `652` suffixed ligatures (`20` stems × `8` productive bound suffixes), **every major living-creature icon** (`600` bird, `200` person, `700` fish, `606` bird) selects **`+076`** as its #1 bound suffix, whereas **geometric, artifact, and plant stems** (`001, 002, 005, 007 rei, 011, 020, 021, 050, 067 niu`) select **`+010`**, seated/ritual stems (`380, 306, 065`) lock onto **`+003`**, and idiomatic bindings lock onto `+064` (`004 → +064`, `76%`) and `+074` (`006 → +074`, `53%`) (`analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md`).
- **Metoro (1874) Verified Iconic Inventory (`z = +9.63, p = 0.0020`):** Across 82 matched lines of `A, B, C, E`, Metoro's Rapa Nui words align within **`4%–9%`** of the exact forward glyph position (`003` *maro* `r = +0.953`, `067` *niu* `+0.891`, `007` *rei* `+0.890`, `063` *toki* `+0.888`, `040/041` *marama* `+0.887/+0.848`, `760` *moko* `+0.887`, `380` *kiore* `+0.829`, `060` *vae* `+0.802`, `730` *mago* `+0.741`, `600` *manu* `+0.696`, `006` *rima* `+0.580`, `008` *raa* `+0.495`, `700` *ika* `+0.382`). Metoro named the pictorial icons accurately in forward order—explaining both his real iconic value and why his chants are not a phonetic reading.

### 3. Mathematical Proof of the Statistical Phonetic Identifiability Wall
- **Every Published Phonetic Hypothesis Fails the Reversed-Order Control:** Across 1860s Roussel Rapa Nui, 1858 Māori, five non-Māori Polynesian Bibles (Rarotongan, Tahitian, Hawaiian, Samoan, Tongan), and our 12.37M-syllable PEP Blended LM (even on genre-isolated Narrative Prose), Davletshin (2022) Core 7 (`z = +1.17, p = 0.1229`), Davletshin Extended (`BWD!`), Acrophonic Rebus (`BWD!`), and Frequency-Rank Alignment (`z = +5.67`, **`BWD!`**) all fail directionality (`analysis/PHONETIC_EXHAUSTION_REPORT.md`).
- **960,000-State Global Optimization Control:** Searching 12 independent Simulated Annealing restarts (`960,000` states) on held-out 20% tablets beats random by `+6.6σ` (`−3.2524` vs. `−4.8757`), **but a Reversed-Corpus Global Solver (`CEIPP_BACKWARDS → PEP`) scores `−3.2417` (gap = `−0.0107` nats/bigram — zero directional signal)** and restarts agree only `35.3%` of the time. Pure bigram/trigram cryptanalysis cannot uniquely identify Rongorongo's phonetic key without external anchors.

### 4. Paleography, Stemmatology, Calendar, Staff & Damaged-Glyph Restoration
- **Computer-Vision + Distributional Glyph Clustering (`477` Barthel Drawings):** Global visual vs. distributional correlation is $r = +0.0564$ (`n = 10,731` pairs), separating **25 True Allograph Candidates** (`606↔604`, `048↔049`, `600↔400`, `006↔064`), **97 Graphic-Family Homoglyphs** (`011↔062` `vis = 0.984, dist = 0.150`), and **16 Suppletive Distributional Twins** led by the lunar crescents **`040 ↔ 041`** (`vis = 0.239, dist = 0.465`).
- **Full 27-Pair Tablet Stemmatology (`145` Parallel Blocks):** Confirms the `H–P–Q` triad (`93.1–94.2%` identity; native-rosewood `H` closest to archetype, $\chi^2 = 14.19, p = 0.00083$), near-exact `G–K` copy (`140` glyphs at `97.1%`), and hub tablets **`H`** (`8` partners), **`B`** (`7`), and **`E`** (`7`).
- **Santiago Staff (`I`) Genealogy Refutation:** Across `551` `076`-delimited segments, linear father→son chaining (`Tail[i] == Head[i+1]`) is **`1.22%` vs. `0.94%` null (`p = 0.3127`)**, refuting a single linear king list; adjacent-segment overlap (`22.76%` vs. `18.99%`, `p = 0.0110`) and `TTR = 0.994` point to thematically grouped name/title/offering stanzas.
- **Mamari Lunar Calendar (`Ca06:19–Ca09:2`):** 8 blocks, `28` crescents (`2, 6, 3, 2, 5, 3, 5, 2`); `378, 143, 152` are 100% calendar-exclusive; `390` is `194.3×` enriched; attached `010, 074, 003` are standard grammatical suffixes (`65.5–80.8%` suffix across 15–19 tablets).
- **1,446 Damaged-Glyph Restorations:** 5-fold calibrated restorations (`Tier-1 Parallel`: `55.2%` Top-1 / `59.1%` Top-3; `Tier-2 High`: `41.5%` / `48.6%`), confirming Barthel `!` `65.5%` vs. `?` `32.4%` (`data/DAMAGED_GLYPH_RESTORATIONS_CEIPP.csv`).

---

## Repository Map

### `analysis/` — Technical Reports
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
- `METORO_1874_ALIGNMENT_AUDIT.csv` · `KOBER_MORPHOSYNTACTIC_PARADIGMS.csv`
- `PHONETIC_SOLVER_EXHAUSTION_AUDIT.csv` · `NON_MAORI_POLYNESIAN_BENCHMARK.csv`
- `SYLLABARY_REDUCTION_55_CLUSTERS.csv` · `VISUAL_DISTRIBUTIONAL_GLYPH_PAIRS.csv` · `TABLET_STEMMATOLOGY_NETWORK.csv`
- `DAMAGED_GLYPH_RESTORATIONS_CEIPP.csv` · `MAMARI_CALENDAR_SEQUENCE_AUDIT.csv` · `PARALLEL_PASSAGES_CEIPP.csv`
- `ALLOGRAPH_CANDIDATES_CEIPP.csv` · `TABLET_TYPOLOGY_CEIPP.csv` · `RONGORONGO_26_OBJECTS_INVENTORY.csv`
- `ROUSSEL_1908_LEXICON_EXTRACTED.csv` · `ACQUISITION_MANIFEST_VERIFIED_2026-12-31_v7.csv`
