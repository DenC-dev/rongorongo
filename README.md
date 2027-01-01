# `rongorongo` — Reproducible Computational Epigraphy & Falsification Benchmarks

Pure-Python (standard library only) structural linguistics, parallel-passage mining, and permutation-null falsification benchmarks for the **Kohau Rongorongo** corpus of Rapa Nui (Easter Island).

Every claim—positive or negative—is tested against deduplicated tablet subsets (`DEDUP_TABS`), `FIG` (`>=200`) vs. `GEO` (`<200`) graphic-class stratification, and `1,000×` permutation nulls.

## Verified Structural Findings & Equations

- **Confirmed Sign & Compound Equations (Parallel Passages & Visual×Distributional Mining):**
  - `200 = 62.73` (`Gv06` `X.76 — [200/62.73] — X` sandwich)
  - `208.69 = 207.69 = 577 = 561` (pan-island 16-sign opening across `C, H, P, E`)
  - `6 = 64`, `405 = 605`, `400 = 600`, `280 = 290`, `2 = 21`, `700 = 710`, `10 = 52 = 62`, `50 = 132`
  - Novel visual (`rochal` `601×601`) × 26-object distributional merges: `604 = 606` (`joint = 0.763`), `70 = 71` (`0.646`), `2 = 20` (`0.619`)
- **Mixed Logosyllabic / Morphosyllabic Grammar:**
  - `DEDUP` blocks average `1.33` atoms/block vs. `1.87`–`2.18` syllables/word in Rapa Nui chants (`Thomson 1891`: `2.180`; `kaikai`: `1.87`) and `2.97` syllables/word in the Rapa Nui dictionary (`1,758` headwords).
  - Pozdniakov (2016) feature decomposition reduces the deduplicated 26-object inventory from `605 → 410` signs (`80%` coverage in `54` core signs, matching Rapa Nui's `55` open syllables) and partitions the 54 core signs cleanly into `25` `FREE_ROOT`, `13` `MIXED_FLEXIBLE`, `9` `BOUND_HEAD`, and `7` `BOUND_SUFFIX` signs.
  - **Phonetic-Complement vs. Grammatical-Affix Split (`N = 1,132` `FIG`-head blocks, `1,000×` null):** Promiscuous grammatical/determinative suffixes (`.76 Z=+0.16`, `.6 Z=+0.31`, `.74 Z=+1.11`, `.2 Z=+1.18`) vs. rigidly head-locked lexical/phonetic complements (`.1 Z=-18.93`, `.75 Z=-5.22`, `.4 Z=-4.61`, `.22 Z=-4.43`, `.7 Z=-4.30`, `.3 Z=-3.92`, `p <= 0.004`).
- **Ligature Reading Order (`N = 29` anchor-bracketed parallel alignments):**
  - `28/29 (96.6%)` fused `A.B` compounds align with linear `A - B` (exact binomial `p = 1.12 × 10^-7`), with only `1/29` reversed (`Hr05 [20.440] ↔ Pr05 [440 - 20]`).
- **Orthographic Scribal Schools (15 Major Tablets):**
  - `E` (`0.82`) and `K` (`1.00`) form an isolated `400`-dominant school (`E ↔ K = 0.12`), whereas `D/G/R/H/N/A/P` overwhelmingly carve `600` (`0.00–0.13`); the parallel *Great Tradition* tablets cluster tightly (`P ↔ Q = 0.08`, `H ↔ P = 0.09`).
- **Mamari `Ca06–Ca09` Lunar Calendar:**
  - Waxing *Kokore* (`6` bare `40` crescents), waning *Kokore* (`5` bare `40` crescents), and dark-moon (`5` bare `40` crescents) use zero numeral modifiers (ideographic tallying), with verified cross-tablet parallels on `Hv10` (`375-41-41-40-40`) and `Ab06–Ab07`.
- **Multi-Transliteration Ground-Truth Check (`CEIPP` vs. Ferrara et al. 2022 3D `D` vs. `rongopy` vs. Horley `I.csv`):**
  - Tablet `D` `200/300` (`0.909` vs. `0.900`) and `6/64` (`0.929` vs. `0.929`) match on sub-millimetre 3D ground truth (`freq_overlap = 0.760`), while `rongopy` pre-collapses `600 → 400` (`delta = 0.726`), warning against mixing raw CEIPP and `rongopy` for allograph-ratio studies.

## Falsified Hypotheses (Permutation-Null Benchmarks)

- **Pure Internal Phonetic Solvers:** `S(10)=S(62)` propagation (`emp_p = 0.1010`) and 6-anchor `(1, 6=64, 4, 2, 3)` solver (`10,086` valid tuples, `emp_p = 0.5310`) fail `1,000×` permutation nulls due to Rapa Nui's dense 55-syllable CV inventory.
- **Flat 1-to-1 CV Syllabary:** Rank-paired positional divergence between top core signs and Rapa Nui chant syllables is `JSD = 0.2094` bits (`L1 = 0.8629`).
- **Santiago Staff (`I`) Creation-Chant, Linear Genealogy, & Contiguous Clan-Blocking:** Fails Thomson's *Atua Matariri* topology (`Jaccard 0.02/0.00/0.00` vs. `I`'s `0.23/0.34/0.25`), fails Thomson's 54-King List (`Jaccard 1-3 = 0.96`), fails patronymic chaining (`emp_p = 0.7912`), and fails contiguous Slot-1 run-blocking (`obs = 26` vs. `null = 26.48 ± 4.52`, `emp_p = 0.5534`).
- **Wieczorek (2017) / Guy (2003) `B002` General Duplication Glyph:** `0` parallel substitutions `(X.2 or X-2) ↔ (X-X)` vs. `9` `2 ↔ 21` substitutions; `B002` is `77.5%` standalone, reduplicates itself `20×` (`2-2`, `2-2-2`), and stems before `2` show zero enrichment in `X-X` reduplicating stems (`Z = -0.20`, `emp_p = 0.6044`).
- **Davletshin (2022) Out-of-Sample Syllabic Bigram Generalization (26 Objects):** Core (`1=ki, 380/381=ka, 730/790=pa`) and extended (`+ma/ra/ko/hi`) sets tilt slightly forward (`+0.81` / `+0.36` bits) but do not reach significance against `1,000×` random syllable permutations (`emp_p_fwd = 0.2637` / `0.2418`; `63+1` `TOKI-ki` borderline `emp_p = 0.0799`).
- **Literal Iconic-Narrative Co-Occurrence (`7,190`-word Rapa Nui Oral Corpus):** Mantel PMI correlation across 7 iconic domains (`FISH, TURTLE, LIZARD, MOON, BIRD, HUMAN, SEAL`) is null (`r = -0.0705`, `emp_p = 0.6583`).

## Repository Layout & Reproduction

- `scripts/` — Pure-stdlib Python 3 audit and benchmark scripts (zero external dependencies).
- `results/` — Machine-readable JSON outputs for every audit.
- `docs/LITERATURE_BENCHMARK_AUDIT.md` — Complete quantitative audit log across Waves 1–3.
- `.github/workflows/ci_verify.yml` — Automated syntax and JSON integrity verification on every push/PR.

To reproduce any Wave-2 or Wave-3 audit locally against your CEIPP + Rapa Nui data directory:

```bash
RONGORONGO_DATA_DIR=/path/to/sources python3 scripts/ligature_order_and_b002_audit.py
RONGORONGO_DATA_DIR=/path/to/sources python3 scripts/core_54_structural_semantic_atlas.py
RONGORONGO_DATA_DIR=/path/to/sources python3 scripts/scribal_hand_stratification_audit.py
```

### Wave 65 (Frontier Wave 4) Highlights
- **Santiago Staff `I` `999`-Stanza Architecture (`scripts/santiago_staff_stanza_syntax_audit.py`):** `91/98 (92.9%)` vertical-bar stanzas open with a `.76` entry (`Z = +12.70, p = 0.001`) while only `9/98 (9.2%)` close with `.76` (`Z = -5.33, p = 0.001`); intra-stanza hub purity is elevated (`0.3407` vs. `0.3190`, `Z = +2.44, p = 0.013`).
- **17-Pair Parallel Equivalence & Suffixality Matrix (`scripts/parallel_variant_equivalence_audit.py`):** `232` anchor-bracketed 1-to-1 atom substitutions preserve graphic class `86.2%` of the time (`2 ↔ 21`, `700 ↔ 710`, `400 ↔ 600`, `280 ↔ 290`, `50 ↔ 132`); `62/67 (92.5%)` of ligature-internal 1-atom indels are **suffixes** (`10, 3, 549, 63, 6, 62, 61`).
- **Line-Wrap Boundary Probe (`scripts/line_wrap_and_boustrophedon_audit.py`):** Across `209` same-side line wraps (`DEDUP_TABS`), top-50 frequent bigrams cross line breaks at roughly half the `1,000×` circular-shift null (`7` vs. `13.08`, `O/E = 0.535, p = 0.046`), with `0` cross-line splits for `63-1` and `11-10`.

### Wave 66 (Frontier Wave 5) Highlights
- **Allograph-Collapsed Kober Paradigm & Syntactic-Shift Audit (`scripts/stem_paradigm_kober_grid_audit.py`):** Collapsing 11 verified allographs + stripping core suffixes reduces `1,934` block types to `1,383` stems (`28.49%`). Stems show strong suffix specialization (`>=4` states: `55` vs. `92.06` null, `Z = -9.24, p = 0.001`; all suffix pairs repel at `p = 0.001`), splitting `GEO`-selecting `.6`/`.10` from `FIG`-selecting `.1`/`.63`/`.3`, with `.6` enforcing a uniform cross-stem syntactic frame (`cos = 0.2842`) and `.1` behaving as a head-locked lexical/phonetic complement (`cos = 0.0534`).

### Wave 67 (Frontier Wave 6) Highlights
- **Word-Level Typology Twin (`scripts/allograph_collapsed_zipf_and_entropy_audit.py`):** Stripped Rongorongo stems (`V = 1,383, H1 = 8.15 bits, α = 0.850, MATTR-500 = 0.3810`) closely mirror spoken Rapa Nui oral words (`V = 1,344, H1 = 8.13 bits, α = 0.874, MATTR-500 = 0.3855`) rather than CV syllables (`H1 = 4.90, MATTR-500 = 0.0813`); canonized atoms hit `α = 0.989`.
- **Suffix-Chaining Trichotomy (`scripts/suffix_6_and_outer_frame_syntax_audit.py`):** `.3 -> .3` (`Z = +24.86`), `.10 -> .10` (`Z = +6.82`), and `.6 -> .6` (`Z = +6.24`, all `p = 0.001`) are parallel-phrase/list suffixes; `.76` is a spaced opener (`Z = -1.21`); `.1` is a non-chaining lexical/phonetic complement (`Z = +0.93`).
- **Pan-Corpus Collapsed Network (`scripts/cross_tablet_formulaic_network_audit.py`):** `137` cross-tablet 3-stem formulas (`Z = +18.72`) and `32` 4-stem formulas (`Z = +47.33`, both `p = 0.001`), anchoring 7 minor fragments (`L, M, O, T, U, V, X`) to major tablets.
- **Polynesian Polarity (`scripts/polynesian_morphosyntax_template_audit.py`):** `0/18` standalone `GEO` signs show Rapa Nui's `89.0%` preposed particle asymmetry (`GEO→FIG = 2,061` vs. `FIG→GEO = 2,065`), confirming grammar is encoded primarily via intra-block suffixation.

### Wave 68 (Frontier Wave 7) Highlights
- **`.3` Enumeration Lists vs. `.10` Reduplication (`scripts/suffix_chain_list_extractor_audit.py`):** `.3 → .3` (`37` runs, max `8`) links distinct stems `87.9%` of the time (`58/66`, e.g., `Hr03` 8-item list, `Ab03` 6-item list), whereas `.10 → .10` is `59.1%` identical-stem reduplication (`Z = +12.18`) and `.6 → .6` is `15/16 GEO-GEO`.
- **Head-Initial Non-Suffix Compounds (`scripts/compound_modifier_order_audit.py`):** Remaining `1,046` non-suffix 2-atom stems are `64.2%` `FIG.GEO` (`p = 8.99 × 10^-13`) and `83.8%` unidirectional, revealing secondary Slot-2 modifiers led by `9` (`39` partners).
- **Unsupervised Chapter Segmentation (`scripts/macro_discourse_segmentation_audit.py`):** Sliding-window JSD (`W = 40`) auto-recovers both Mamari's `Ca06` lunar calendar onset (`Z = +4.73`) and Small Santiago's `Gr→Gv` shift (`Z = +3.21`), mapping new chapter boundaries across `A, B, E, H, I, N, R, S`.

### Wave 69 (Frontier Wave 8) Highlights
- **4-Tablet Chapter Clique (`scripts/cross_tablet_chapter_clustering_audit.py`):** Across `45` unsupervised chapters, `E_ch4 (Er08–Ev06)`, `G_ch1 (Gr01–Gr07)`, `C_ch3 (Ca14–Cb04)`, and `N_ch2 (Na03–Na05)` form a tight canonical clique (`cos = 0.66–0.83, Z = +3.57` to `+4.96`); Keiti `E_ch1 (Er01–Er05)` shows `10.9%` crescent density.
- **Obligatory Derivational Modifiers (`scripts/secondary_slot2_modifier_audit.py`):** `42` (`93.8%` Slot-2), `711` (`97.3%`), and `9` (`73.5%`, `40` heads) chain significantly (`Z = +5.18` to `+8.69`) with `0` parallel-copy indels (`711`: `2`), distinguishing them from optional grammatical suffixes (`10, 3, 6`).
- **14/14 Boustrophedon Direction Proof (`scripts/boustrophedon_reading_direction_and_mirror_audit.py`):** `HEAD→SUFF` holds identically on ODD (`90.2%`) and EVEN (`88.3%`) lines across all 14 major tablets (`0/14` inverted).

### Wave 70 (Frontier Wave 9) Highlights
- **4-Tablet `380`-Litany Alignment (`scripts/four_tablet_clique_alignment_audit.py`):** Across `C_ch3 / E_ch4 / G_ch1 / N_ch2` (`620` blocks), shared 4-stem formulas hit `7` vs. `0.19` null (`Z = +15.20, p = 0.001`). **Stem `380`** concentrates **`70/92 (76.1%)`** of all corpus occurrences inside this clique (`log2FC = +5.39`), anchoring the verbatim 4-tablet parallel **`1 - 380 - 280 - 1`** (`Ev04@4`, `Gr05@19`, `Ca14@13`, `Na03@1`) and an 8-stem `E ↔ G` parallel (`Ev04@0..7` ↔ `Gr05@15..22`).
- **Keiti `Er01–Er05` Crescent Audit (`scripts/keiti_crescent_chapter_audit.py`):** Falsifies a second lunar calendar on Keiti (`max_run = 2`, `3.2%` calendar-marker flanking vs. `24.3%` in Mamari, flanking **`cos = 0.0274`**), proving sign `41` forms paired non-calendrical motifs in a `200 / 63 / 28 / 4` frame.

### Waves 71–73 (Frontier Waves 10–12 — Structural Exhaustion) Highlights
- **`380.1` Cadenced Refrain & Exhaustive Text-Family Web (`scripts/litany_380_stanza_template_audit.py`, `scripts/a_ch4_r_ch1_and_global_text_families_audit.py`):** `69/71 (97.2%)` clique `380` tokens carry `.1`, never self-adjoin (`0` vs. `7.47`, `Z = -3.09, p = 0.001`), and lock a 3-block cadence (`slot +3 H = 4.582` vs. `5.106`, `Z = -2.70, p = 0.007`). `A_ch4 ↔ R_ch1` shares verbatim 4-stems (`Z = +36.51, p = 0.001`, stem `80` `log2FC = +4.49`), and an exhaustive 906-pair chapter scan connects 9 of 10 major tablets (`A, B, C, E, G, H, N, R, S` — all except Staff `I`) into two canonical text webs.
- **Polynesian Reduplication Match & Heaps' Law Word-Level Twin (`scripts/reduplication_grammar_and_polynesian_match_audit.py`, `scripts/hapax_compositionality_and_sign_productivity_audit.py`):** Rongorongo `X-X` reduplication (`42.72/1k, Z = +22.58`; `AB-AB = 10.45/1k, Z = +67.53`) matches spoken Rapa Nui's combined reduplication (`47.98/1k`). 2-atom stems are tightly lexicalized (`Z = -21.51`), and **Heaps' Law `β` / Good-Turing unseen mass** mirror spoken Rapa Nui words to three decimals (`β = 0.6491`, unseen `9.21%` vs. `0.6438`, `9.49%`; CV syllables `0.1974`, `0.17%`).
- **Information-Theoretic Decipherment Ceiling (`scripts/information_theoretic_decipherment_ceiling_audit.py`):** Only `141` stems occur `>= 10×` (`39` occur `>= 50×`), and lag-1 excess MI (`0.256` bits) is under half spoken Rapa Nui (`0.658` bits), proving why corpus-internal analysis resolves grammar, morphology, and genre to `p = 0.001` while sign-by-sign phonetic reading requires external bilingual anchors.
