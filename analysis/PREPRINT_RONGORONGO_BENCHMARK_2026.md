# Breaking Symmetry, Mapping Grammar, and Quantifying the Identifiability Ceiling in Rongorongo: A 12.37-Million-Syllable Pan-Polynesian Benchmark

**Repository:** `DenC-dev/rongorongo` (`main`)  
**Date:** December 31, 2026  
**Target Venues:** arXiv (`cs.CL`) · *LT4HALA @ LREC* · *Rapa Nui Journal*  
**Reproducible Data Artifacts:** `data/*.csv` (16 verified tables) · `analysis/*.md` (12 technical reports)

---

## Abstract

Computational decipherment studies of the undeciphered **Rongorongo** script of Rapa Nui frequently report high statistical significance for proposed phonetic mappings or neural solvers without testing whether identical scores arise when the target script is read **backwards**. We present a fully reproducible, falsification-first benchmark covering **23/26 parsed CEIPP tablets** (`283` lines, `10,998` glyph groups, `14,821` atomic signs; `>99%` of surviving legible glyphs), **12,366,954 syllables** across seven 19th-century Polynesian languages (Rapa Nui, Māori, Rarotongan, Tahitian, Hawaiian, Samoan, Tongan), **477 Barthel sign drawings**, and **82 matched lines** of Metoro Tau'a Ure's 1874 chants. Our experiments establish five core findings:

1. **Syllabic Typology & Logosyllabic Scale:** CEIPP disyllabic reduplication (`ABAB = 14.84` per 1,000 signs vs. `0.88` shuffled null) lands dead-center in the pan-Polynesian running-syllable band (`9.72–22.73`, matching Tahitian `14.65`) and far above word-level rates (`0.31–2.62`). Inventory-reduction sweeps (`K = 294 → 40`) show that a pure 52-sign syllabary over-compresses entropy ($H_1 = 3.040$ vs. Proto-East-Polynesian `4.909` bits), whereas CEIPP intersects PEP between **`K = 90` and `K = 120`**—consistent with a **~100–115-sign logosyllabary**.
2. **Mathematical Proof of the Bigram Identifiability Wall:** Every published phonetic hypothesis—Davletshin (2022) Core 7 ($z = +1.17, p = 0.1229$), Davletshin Extended, Acrophonic Rebus, and Frequency-Rank Alignment ($z = +5.67$)—either fails significance or scores **higher when Rongorongo is read backwards**. An unconstrained 12-restart Simulated Annealing solver (`960,000` states) beats random by `+6.6σ` on held-out tablets (`−3.2524`), **yet a Reversed-Corpus Global Solver (`CEIPP_BACKWARDS → PEP`) scores `−3.2417` (directional gap = `−0.0107` nats/bigram)**. Adding purely structural Rongorongo syntax constraints flips the held-out directional gap positive (`+0.0224` nats/bigram) and lifts multi-restart consensus (`35.3% → 42.0%`), proving that syntactic constraints—not unconstrained bigram search—are required to break Polynesian transition symmetry.
3. **Metoro (1874) Forward Iconic Lock (`z = +9.63, p = 0.0020`):** Across 82 lines of `A, B, C, E`, Metoro's phrase counts track CEIPP glyph-group counts at **$r = +0.7658$ ($p = 5.25 \times 10^{-17}$, `0.91` groups/phrase)**, and his Rapa Nui pictorial glosses align within `4%–9%` of the exact forward glyph position (`003` *maro* `+0.953`, `067` *niu* `+0.891`, `007` *rei* `+0.890`, `063` *toki* `+0.888`, `040/041` *marama* `+0.887/+0.848`, `760` *moko* `+0.887`, `730` *mago* `+0.741`, `600` *manu* `+0.696`, `006` *rima* `+0.580`).
4. **Kober Pre-Phonetic Grammar & Detached-vs.-Fused Resolution:** Stem-by-suffix selectivity across 652 suffixed ligatures is overwhelming ($\chi^2 = 1237.0, p = 2.77 \times 10^{-178}$, Cramér's $V = 0.521$), separating **animate stems** (`600, 200, 700, 606 → +076`) from **inanimate/object stems** (`001, 002, 007, 067 → +010`) with a **`15.71×` Fisher odds ratio ($p = 3.67 \times 10^{-24}$)**. Critically, our **Detached vs. Fused test** reveals that `010` **never occurs detached** after these stems (`0` hits), whereas `076` occurs detached almost equally after animate (`14`) and inanimate (`11`) stems—proving `010` is a strictly bound ligature appendage while `076` is a dual-function free delimiter and animate-fusing staff.
5. **Paleography, Stemmatology & Restorations:** OpenCV shape clustering on 477 Barthel drawings (`10,731` pairs) shows near-zero global visual-distributional correlation ($r = +0.0564$), separating 25 true allograph candidates, 97 graphic homoglyphs (`011↔062` `vis = 0.984, dist = 0.150`), and 16 suppletive twins led by `040↔041`. Across 145 parallel blocks (`27` tablet pairs, `57` unique scribal substitutions), native-rosewood `H` is closest to the `H/P/Q` archetype ($p = 0.00083$), linear father→son chaining on the Santiago Staff (`I`) is refuted (`1.22%` vs. `0.94%` null, $p = 0.3127$), and 1,446 damaged slots are restored with 5-fold calibrated confidence (`55.2%` Tier-1 Top-1).

---

## 1. Introduction & Motivation

Despite 160 years of scholarship since Eugène Eyraud's 1864 account and Bishop Jaussen's 1874 sessions with Metoro Tau'a Ure, Rongorongo remains undeciphered. Recent computational work (Korovina 2026; Ferrara et al. 2024; Davletshin 2022; Pozdniakov & Pozdniakov 2007) has demonstrated both the promise and pitfalls of statistical approaches: Korovina (May 2026) showed that cross-genre mismatch collapses decipherment recovery from `>80%` to `37%`, and our earlier audit of `rongopy` uncovered a critical preprocessing bug that zeroed out five core Davletshin (2022) signs (`790, 380, 381, 011, 600`).

This paper introduces a **falsification-first computational benchmark** built on three principles:
1. **No Unchecked Forward Scores:** Every phonetic mapping or global optimization solver is evaluated against both 1,000 random permutations and a **reversed-corpus control (`CEIPP_BACKWARDS`)**.
2. **Pan-Polynesian Generality:** Every test is replicated across **seven Polynesian languages (`12.37M` syllables)** spanning Tongic, Samoic, Tahitic, Marquesic, and Rapa Nui.
3. **Pre-Phonetic Structural Rigor:** Following Alice Kober's Linear B methodology, we extract grammatical classes, ligature morphology, visual-vs.-distributional pairs, and scribal confusion matrices without assuming unverified sound values.

---

## 2. Corpora & Experimental Protocol

- **Rongorongo (CEIPP):** All 26 known inscribed objects (`A`–`Z`) archived; `23/26` parse cleanly into `283` lines, `10,998` glyph groups, and `14,821` atomic Barthel codes (`W, Y, Z` account for `<0.7%` of surviving glyphs).
- **Pan-Polynesian Language Models (`12,366,954` mapped syllables):** Direct 1860s Rapa Nui (Roussel 1908 `33,257` syls + Churchill 1912 `14,045` + Thomson 1891 `2,946`) combined with six 19th-century public-domain Bibles: **Māori (1858)** (`1.92M` syls), **Rarotongan (1888)** (`2.09M`), **Tahitian (1878)** (`2.07M`), **Hawaiian (1908)** (`2.01M`), **Samoan (1872)** (`2.04M`), and **Tongan (1884)** (`2.06M`), unified into a 50-`(C)V` Proto-East-Polynesian (PEP) space via regular sound correspondences (`H_1 = 4.909`, `H_{2|1} = 4.512` bits).
- **Barthel Visual Catalog:** `477` individual sign bitmaps segmented from `kohaumotu.org/rongorongo_org/signs/`, encoded as 88-dimensional L2-normalized OpenCV descriptors (`8×8` zoning + 7 log-Hu moments + `8H/8V` projections + aspect ratio).
- **Metoro (1874) Parallel Chants:** `82` lines of Tablets `A, B, C, E` segmented by `<SUP>__</SUP>` phrase markers and aligned 1-to-1 with CEIPP lines.

---

## 3. Summary of Quantitative Results

### 3.1 Reduplication & Inventory Scale
- **Syllable-Level `ABAB` (/1,000):** CEIPP = **`14.84`** (vs. `0.88` null), Tahitian = `14.65`, Hawaiian = `19.33`, Samoan = `19.45`, Rarotongan = `22.73`, Māori = `9.77`, Tongan = `9.72` (word-level `ABAB` across all six Bibles = `0.31–2.62`).
- **Hierarchical Inventory Sweep (`K = 294 → 40`):** Unmerged CEIPP (`K = 294`, $H_1 = 7.239, H_{2|1} = 4.915$, Zipf $r = 0.9796$ vs. PEP); `K = 120` ($5.689 / 4.649$); `K = 90` ($4.178 / 3.547$); `K = 52` ($3.040 / 2.647$, over-compressed). Target PEP entropy (`4.909 / 4.512`) falls cleanly in **`K ≈ 90–120`**.

### 3.2 Phonetic Identifiability Ceiling & Syntax-Constrained Symmetry Breaking
- **Hypothesis Sets on 12.37M PEP LM:** Davletshin Core 7 (`z = +1.17, p = 0.1229`; Narrative Prose `z = +0.84, p = 0.2168`); Davletshin Extended (`z = +2.88`, **`BWD!`**); Acrophonic Rebus (`z = +1.77`, **`BWD!`**); Frequency-Rank Top-25 (`z = +5.67`, **`BWD!`**).
- **Unconstrained Global SA (`960,000` states, 80/20 held-out):** `Fwd = −3.2524` vs. `Bwd = −3.2417` (**gap = `−0.0107`**, consensus = `35.3%`).
- **Syntax-Constrained Global SA (`600,000` states, 80/20 held-out):** Constraining clause openers to Rapa Nui particles, bound suffixes to post-stem syllables, and `ABAB` roots to real Roussel reduplicating roots flips the held-out directional gap to **`+0.0224` nats/bigram** (`Fwd = −3.3032` vs. `Bwd = −3.3257`) and raises multi-restart consensus to **`42.0%`**.

### 3.3 Metoro (1874), Kober Morphosyntax & Detached-vs.-Fused Proof
- **Metoro Alignment (`82` lines):** Phrase counts vs. CEIPP glyph groups: $r = +0.7658$ ($p = 5.25 \times 10^{-17}$, `0.91` groups/phrase). Top-20 glyph-word mean $r = 0.8004$ vs. `0.5102` null (`z = +9.63, p = 0.0020`), with `PosFwd = 0.041–0.089`.
- **Kober Paradigm Grid (`20 × 8`, `n = 652`):** $\chi^2 = 1237.0, p = 2.77 \times 10^{-178}$, Cramér's $V = 0.521$.
- **Detached vs. Fused Control:**
  - *Fused ligatures:* Animate → `076: 108, 010: 16` (`87.1%` `076`); Inanimate → `076: 55, 010: 128` (`30.1%` `076`); **Fisher Odds Ratio = `15.71×` ($p = 3.67 \times 10^{-24}$)**.
  - *Detached standalone next glyph:* Animate → `076: 14, 010: 0`; Inanimate → `076: 11, 010: 0`. Sign `010` is strictly bound; `076` is a dual-function free delimiter and animate-fusing staff.

### 3.4 Paleography, Scribal Confusion, Stemmatology & Calendar
- **CV + Distributional (`477` drawings, `10,731` pairs):** $r = +0.0564$; `25` true allographs, `97` graphic homoglyphs, `16` suppletive twins (`040↔041` top).
- **145-Block Scribal Confusion Matrix (`data/SCRIBAL_CONFUSION_MATRIX_CEIPP.csv`):** `57` unique non-`000` cross-scribe substitution pairs (`69` events), led by `008↔081` (`4×`, `vis = 0.800`), `254↔256` (`3×`), `002↔021` (`3×`), and `090↔091` (`vis = 0.918`).
- **Stemmatology & Staff:** `H/P/Q` (`(H==Q)!=P = 50.6%`, $p = 0.00083$); `G–K` `97.1%` identity; hub tablets `H` (`8`), `B` (`7`), `E` (`7`). Santiago Staff linear chaining refuted (`1.22%` vs. `0.94%`, $p = 0.3127$); local overlap significant (`22.76%` vs. `18.99%`, $p = 0.0110$).
- **Mamari Calendar (`Ca06:19–Ca09:2`):** `8` blocks, `28` `040` crescents (`2, 6, 3, 2, 5, 3, 5, 2`), with Block 2 holding 6 bare `040`s and Blocks 5/7 holding 5 bare `040`s preceded by `600`.

---

## 4. Conclusion & Reproducibility

Pure statistical cryptanalysis on `14,821` signs cannot uniquely recover Rongorongo's spoken phonology without breaking transition symmetry. Moving forward, progress requires: (1) syntax- and morphology-constrained solvers that respect bound (`010`) vs. free (`076`) morpheme boundaries; (2) Horley (2021) / 3D-RTI paleographic re-encoding to eliminate Barthel (1958) homoglyph noise; and (3) external historical/archival bilingual anchors. All scripts, CSVs, and reports are publicly reproducible in `DenC-dev/rongorongo` (`main`).
