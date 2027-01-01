# Graphic-Class Stratified Morphology, Inverted Branching Polarity, and Falsification-First Benchmarks for the Rongorongo Corpus

**Repository:** `DenC-dev/rongorongo` (reproducible pure-stdlib suite, 9 audit scripts)  
**Corpus Scope:** Deduplicated 10-tablet core (`DEDUP_10`: `A, B, C, D, E, G, H, N, R, S`; excluding duplicate texts `K, P, Q`) plus Santiago Staff (`I`) and cross-tablet `.76` triad corpora (`I, Gv, T`)  
**Status:** Working Preprint Draft (all statistics verified directly from committed repository scripts)

---

## Abstract

Computational studies of Easter Island's Rongorongo script frequently suffer from four methodological confounds: pooling duplicate tablets (`K, P, Q`) as independent evidence, conflating repeated formulaic tokens with unique block types, ignoring Barthel/Horley graphic-class conventions (`FIG` figurative heads vs. `GEO` geometric modifiers), and comparing raw glyph encodings against mismatched linguistic genres (e.g., missionary Bible prose). We present a reproducible, zero-dependency Python benchmark suite (`DEDUP_10` + unique-type controls + graphic-class stratification + forward-vs.-backward permutation nulls) that establishes Rongorongo's core structural grammar and systematically audits seven major epigraphic and computational studies: Pozdniakov (2011), Davletshin (2012, 2013/14), Lastilla et al. (2022), Valério (2024), de Souza (2025), Korovina (2026), and Metoro Tau'a Ure's 1869 descriptions (Jaussen 1893; Barthel 1958).

Our results establish four empirical constraints on any viable decipherment:
1. **Inverted Branching Polarity & Rigid Slot Grammar:** Unlike spoken Rapa Nui *kaikai* chants—which branch forward in natural (`Δ = -0.0659`), particle-stripped (`Δ = -0.0563`), and particle-postfixed (`Δ = -0.1587`) forms—Rongorongo `GEO→GEO` compounds branch backward (`BE_fwd = 0.4769, BE_bwd = 0.5622, Δ = +0.0852`). Rigid `HEAD→SUFF` ordering holds on 3D-verified Tablet `D` (`82.9%` tokens / `81.8%` unique; `GEO→GEO = 85.0%`) and on the Horley-encoded Santiago Staff `I` even after stripping the `.76` triad marker (`84.3%` tokens / `73.9%` unique).
2. **Distinct Structural Registers Across Tablets:** Hierarchical JSD clustering across 17 documented tablet sections cleanly separates a **core narrative/chant cluster** (`A, H, B, S2`; `A+H` merge at `JSD = 0.1956`), a **parallel-list cluster** (`Ev + S1`; `JSD = 0.2902`), and a **`.76` triad register** (`Gv + I`; `JSD = 0.3913`), proving that the two faces of Small Santiago (`Gr` vs. `Gv`) belong to distinct genres. Moreover, `I` (excluding `.76`) and `Cb`/`R` exhibit forward-tilting `GEO→GEO` polarity (`Δ = -0.0167` to `-0.1604`), bounding our inverted-polarity rule by register.
3. **Falsification of Proposed Phonetic Complements & Brackets:** All three final phonetic complements proposed by Davletshin (2012) fail bilateral `(L, R)` frame-overlap and right-context cosine ablation tests (`2,000×` permutation `p = 0.2519–1.0000`). Proposed bracketing pairs (`004/070`, `z = +0.08, p = 0.4905`; Pozdniakov's `1.6/6.1`, `p = 0.7403`) are null as general within-line brackets, and linear patronymic chaining on the Santiago Staff (`Slot 2/3 → next Slot 1`) falls below chance (`10` observed vs. `12.04` null, `p = 0.7912`).
4. **Refutation of Flat 1-to-1 Syllabic & Lexical-Key Models:** Korovina's (2026) only two stabilized genetic-algorithm mappings (`200 → a/i`, `006 → i/te`) are explained as a Horley-encoding Zipfian rank-locking artifact (`200` and `006` jump to Ranks `#1` and `#2` on Tablet `B` only after Horley merging, while top-10 Horley signs diverge sharply in word/block position from top-10 *kaikai* syllables: mean `JSD = 0.2380` bits, `L1 = 0.9242`). Controlled permutation tests of de Souza's 10 name logograms (`p = 0.4830`), Valério's 21 morphemes (`p = 0.0579`, 2 hits), and Metoro's 1869 glosses (`0` word-bigram hits; acrophonic `p = 0.3766–0.5285`) confirm that no tested general phonetic key yet beats chance on `DEDUP_10`.

---

## 1. Corpus & Methodological Controls

All experiments enforce five non-negotiable controls:
1. **Deduplication (`DEDUP_10`) & Unique-Type Reporting:** Duplicate tablets (`K`, `P`, `Q`, which share long parallel passages with `G`, `H`) are excluded from primary statistics. Every structural accuracy and bigram metric is reported on both **tokens** and **unique block/pair types** so repeated formulas cannot inflate statistical power.
2. **Graphic-Class Stratification:** Base Barthel numbers `1–99` are classified as **geometric (`GEO`)** and `>= 100` as **figurative (`FIG`)**. Directional and order metrics are stratified across `FIG→GEO`, `GEO→GEO`, and `GEO→FIG` to separate linguistic syntax from Barthel/Horley ligature-drawing conventions.
3. **Matched Granularity & Genre:** Rapa Nui linguistic baselines use traditional *kaikai* string-figure chants (`barthel.txt`, `blixen.txt`, `fischer.txt`; `2,554` normalized word tokens, `5,196` CV syllables) rather than missionary Bible translations, matched at the syllable or morpheme level.
4. **Forward-vs.-Backward & Class-Stratified Permutation Nulls:** Phonetic and lexical-key hypotheses are tested by comparing forward (`Fwd`) vs. backward (`Bwd`) smoothed bigram log-likelihoods against `500×–2,000×` permutation nulls—stratifying permutations within graphic class (`FIG`↔`FIG`, `GEO`↔`GEO`) to prevent unigram-frequency artifacts.
5. **Zero-Dependency Reproducibility:** Every statistic is generated by pure Python standard-library scripts committed to `scripts/` in `DenC-dev/rongorongo`.

---

## 2. Structural Grammar: Inverted Branching Polarity & `HEAD→SUFF`

### 2.1 Branching-Entropy Polarity (`scripts/branching_polarity_benchmark.py`)
Computing normalized forward (`BE_fwd`) and backward (`BE_bwd`) Harris branching entropy (`Δ = BE_bwd − BE_fwd`) over adjacent within-block atoms in `DEDUP_10` vs. *kaikai* variants reveals a sharp directional inversion:
- **Rongorongo `GEO→GEO` (`DEDUP_10`):** `BE_fwd = 0.4769`, `BE_bwd = 0.5622`, **`Δ = +0.0852`** (`-PMI = 0.5838`, strongly **backward-branching**).
- **Rongorongo `FIG→GEO` (`DEDUP_10`):** Balanced (`Δ = -0.0231`).
- **Spoken Rapa Nui *kaikai*:** Natural (`Δ = -0.0659`), particle-stripped (`Δ = -0.0563`), and particle-postfixed (`Δ = -0.1587`) are **all forward-branching**.

This rules out any simple model in which Rongorongo compounds transcribe ordinary preposed-particle Rapa Nui phrases left-to-right, and independently converges with Valério's (2024) selective/morphemic script hypothesis (*écriture sélective*), which predicts systematic omission of monosyllabic `(C)V` grammatical particles (`te, ki, 'i, he, 'a`).

### 2.2 Cross-Tablet & 3D-Verified `HEAD→SUFF` Stability (`scripts/fsu_papers_audit.py`, `scripts/desouza_horley_korovina_audit.py`)
Testing our 14-sign suffix inventory (Slot 2: `{6, 10, 61, 62}`; Slot 3: `{3, 76, 5, 74, 711, 8, 52, 63, 37, 77}`) on two independent, non-`rongopy` transcriptions confirms high structural uniformity:
- **Lastilla et al. (2022) 3D-verified Tablet `D` (Échancrée, `Da1–8, Db1–6`):** `HEAD→SUFF = 34/41 (82.9%)` tokens / `27/33 (81.8%)` unique; pure `GEO→GEO = 17/20 (85.0%)`; `Slot 2→3 = 3/4 (75.0%)`. (Note: this demonstrates grammatical uniformity on `D`, not pre-contact origin without ruling out old-wood reuse.)
- **de Souza (2025) Horley-encoded Santiago Staff (`I.csv`):**
  - Including `.76`: `625/689 (90.7%)` tokens / `188/232 (81.0%)` unique (`GEO→GEO = 87.0%`, `Slot 2→3 = 109/111, 98.2%`).
  - **Excluding `.76`**: **`252/299 (84.3%)` tokens / `102/138 (73.9%)` unique** (`GEO→GEO = 63/93, 67.7%`; `Slot 2→3 = 5/5, 100.0%`).
  - Uniform across halves (excl. `.76`): `Ia01–Ia06` (`85.6%` tok / `79.4%` uniq) vs. `Ia07–Ia14` (`83.3%` tok / `75.3%` uniq).
- **Cross-tablet `.76` stanzas (excl. `.76`):** `I_stanzas` (`85.1%` tok / `75.6%` uniq), `Gv_stanzas` (`71.4%` / `69.2%`), and `T_stanzas` (`75.0%` / `76.9%`).

---

## 3. Tablet-by-Tablet Genre & Register Clustering (`scripts/tablet_register_clustering.py`)

Splitting known multi-text tablets along Davletshin's (2013/14) opening-sequence and recto/verso boundaries (`C: Ca/Cb`, `E: Er/Ev`, `G: Gr/Gv`, `N: Na/Nb`, `R: Ra1–5 / Ra6–Rb9`, `S: Sa1–7 / Sa8–Sb9`) yields 17 structural sections across `DEDUP_10 + I`. UPGMA hierarchical clustering on pairwise base-sign Jensen-Shannon Divergence (`JSD`) separates Rongorongo into clear functional registers:

| Register / Cluster | Sections Included | Key Structural Signature |
| :--- | :--- | :--- |
| **Core Narrative / Chant** | `A, H, B, S2 (Sa8–Sb9)` | Tightest JSD core (`A+H = 0.1956`, `+B = 0.2400`, `+S2 = 0.3039`); high `HEAD→SUFF` (`73.5%–87.1%` tok); low `.76` (`0.16%–0.73%`). |
| **Parallel Enumeration / List** | `Ev, S1 (Sa1–7)` (plus `Gr` nearest `Ev`) | `Ev + S1` merge at `JSD = 0.2902` (closer to each other than to their own opposite faces); strong backward `GEO→GEO` polarity (`Ev: +0.1041`, `S1: +0.1143`). |
| **`.76` Triad / Roster Register** | `Gv, I` | `Gv + I` merge cleanly at `JSD = 0.3913`; massive `.76` density (`Gv = 12.18%`, `I = 24.81%`); `Gr` (`0.57%` `.76`, `HEAD→SUFF = 91.4%`) separates completely from `Gv`. |
| **Forward-Tilting `GEO→GEO` Sections** | `Cb, R (R1/R2), I (excl. .76)` | `HEAD→SUFF` remains high on `R` (`86.0%` tok / `83.8%` uniq), but `GEO→GEO` polarity flips forward (`Cb: -0.1604`, `R: -0.1565`, `I: -0.0167`), contrasting with `Ca (+0.1023)`, `H (+0.0995)`, and `Ev (+0.1041)`. |

Additionally, Davletshin's (2013/14) multi-text tablet boundaries (`E: JSD=0.4037`, `S: 0.4017`, `R: 0.3940`, `N: 0.5166`) show substantially larger internal shifts than unsplit controls `A` (`0.2516`) and `B` (`0.3153`), and Keiti `E` confirms Pozdniakov's (2011) `63` (Adze) recto skew (`29 Er` vs. `4 Ev`, `87.9%` recto).

---

## 4. Falsification Audits of Proposed Structural Mechanisms

### 4.1 Davletshin (2012) Optional Final Phonetic Complements (`scripts/davletshin_complement_audit.py`)
All three proposed final phonetic complements fail distributional equivalence controls on `DEDUP_10`:
1. **Crescent (`40/41/42`) + Standing Man (`300`):** `18` tokens (`16/18` across-block) locked to `2/10` tablets (`E: 15` on `Er1–6`, `B: 3` on `Bv5–6`). `8/18 (44.4%)` are the bound compound `300.28x` (which appears `0/186` times after bare `C` and `0/67` after non-C `300`). Shared bilateral `(L, R)` frames = `1` (`63 _ 40`, `Er1–2` vs. `Er3`; `2,000×` null `emp_p = 0.3833` vs. non-C `300`, `0.4883` vs. corpus). Unfiltered right-context cosine (`0.3347`) collapses to **`0.0183`** when excluding `40/41/42` self-repetition (`4.5×` below `cosR(non-C 300) = 0.0821`).
2. **Man holding Shield (`300+28`) + Leaved Vine (`3`):** `300.28x` occurs `8×` (`Er1–6`) and is followed `8/8 (100%)` by `4` (`0/8` by `3`).
3. **Adze (`63`) + Suspended Poker (sweep of top 9 successors):** `8/9` have `0` shared `(L, R)` frames (`p = 1.0000`); `63+62` (`n=3`) has `1` (`p = 0.2519`, with `cosR(62) = 0.796 > cosR(63) = 0.476`).

### 4.2 Outer Signs, Brackets & Patronymic Chaining (`scripts/outer_signs_and_brackets_audit.py`, `scripts/valerio_2024_pozdniakov_2011_audit.py`, `scripts/desouza_horley_korovina_audit.py`)
- **Outer Signs:** `37` (`21` tokens, `14` unique, `EOS = 85.0%`, `15 GEO` vs. `2 FIG`) and `77` (`42` tokens, `26` unique, `10/10` tablets, `EOS = 71.0%`) are verified terminal/outer markers; the sole strict 3-block cross-tablet suffix substitution frame is `1 - [380.1.X] - 280` (`X ∈ {'3', '52'}`, tablets `G, N`).
- **Bracketing Falsified:** Both `004/070` (`z = +0.08, emp_p = 0.4905`) and Pozdniakov's `1.6/6.1` (`2` shared lines, `1,000×` `emp_p = 0.7403`) fail as general within-line brackets.
- **Patronymic Chaining Falsified on `I`:** Across `509` stanzas in `I_stanzas.txt`, `99.8%` (`508/509`) carry position-1 `.76` and `73.9%` (`376/509`) are 3-block triads, but `Slot 2/3 → next Slot 1` chaining occurs *less* than chance (`10` vs. `12.04` null, `1,000×` `emp_p = 0.7912`; `T_stanzas` `p = 0.5604`). Cross-tablet stem overlap is nevertheless strong: `39/44 (88.6%)` of `T` stems and `41/71 (57.7%)` of `Gv` stems recur on `I` (`18` stems shared across all three).

---

## 5. Syllabic & Lexical-Key Benchmarks

### 5.1 Korovina (2026) Zipfian Rank-Locking Audit (`scripts/desouza_horley_korovina_audit.py`)
Korovina (*LT4HALA @ LREC 2026*, pp. 177–183) found that a 1-to-1 syllabic genetic algorithm scored `1.0M–1.3M` (noise) on CEIPP Barthel texts of Tablets `A` and `B`, rising to `2.0M–2.7M` (bottom of gray zone) on Horley-encoded `rongopy` with only two stabilized signs: `200 → a/i` (`80%` on `B`) and `006 → i/te` (`53%` on `B`).

Our audit shows this stabilization is a **Zipfian top-2 rank-locking artifact** induced by Horley variant merging:
- Under raw Barthel, `200` is Rank `#34` on `A` (`0.77%`) and `#9` on `B` (`2.40%`); `006` is `#13` on `A` and `#5` on `B`. Under Horley encoding, `200` jumps to **Rank `#1` on `B` (`7.97%`, `FIG #1`)** and `006` jumps to **Rank `#2` on `B` (`5.88%`, `GEO #1`)**, directly mirroring Rapa Nui *kaikai* Rank `#1` **`a` (`10.33%`)** and Rank `#2` **`i` (`5.43%`)**.
- **Top-10 Positional Divergence:** Pairing the top 10 Horley signs on `DEDUP_10` against the top 10 *kaikai* syllables across `(standalone, initial, medial, final)` positions yields **mean `JSD = 0.2380` bits, `L1 = 0.9242`**. Rongorongo's top-10 signs partition cleanly into **figurative heads** (`200, 381, 600`: `65.6%–87.7%` initial), **bound geometric suffixes** (`6, 10, 3`: `61.3%–85.2%` final, `1.0%–9.8%` standalone), and **free geometric signs** (`2, 22, 1, 4`: `41.6%–69.6%` standalone), whereas Rapa Nui's top vowels are heavily word-final (`a, i, u`: `43.0%–59.6%` final) and `te` is `83.6%` standalone.

### 5.2 Lexical & Phonetic Key Permutation Benchmarks (`scripts/fsu_papers_audit.py`, `scripts/valerio_2024_pozdniakov_2011_audit.py`, `scripts/metoro_gloss_permutation_audit.py`)
Every published sign-value set tested against `DEDUP_10` vs. *kaikai* under matched granularity and permutation controls remains non-significant:
- **de Souza (2025) 10 name logograms:** `130` pairs, `Fwd − Bwd = +0.0028`, `500×` `perm_p = 0.4830` (null).
- **Valério (2024) 21-sign morpheme table:** `342` pairs, `Fwd LL = -6.4404` (`2` hits) vs. `Bwd LL = -6.4540` (`0` hits), `500×` `perm_p = 0.0579` (borderline/suggestive, driven by 2 hits).
- **Metoro (1869) glosses (Valério Table 10.2, 23 signs; extended Jaussen, 28 signs):** **`0` exact word-bigram hits** in *kaikai* across `326` (strict) and `957` (extended) adjacent pairs; class-stratified unique-pair `p_diff = 0.2867` (strict) and `0.3576` (extended). Acrophonic first-syllable rebus mapping produces `242`–`586` syllable hits but is completely null (`p_diff = 0.3766–0.5285`, `freq Spearman ρ = 0.2718–0.2906`).

---

## 6. Reproducible Script Inventory (`DenC-dev/rongorongo/scripts/`)

| Script | Primary Audit Target | Key Verified Result |
| :--- | :--- | :--- |
| `branching_polarity_benchmark.py` | `DEDUP_10` vs. *kaikai* polarity | `GEO→GEO` backward (`Δ=+0.0852`) vs. *kaikai* forward (`Δ=-0.0659`) |
| `outer_signs_and_brackets_audit.py` | `37`, `77`, `004/070`, 3-block frames | `004/070` null (`p=0.4905`); sole frame `1-[380.1.X]-280` |
| `fsu_papers_audit.py` | Lastilla 3D `D`, de Souza 10 names | 3D `D` `HEAD→SUFF = 82.9%/81.8%`; de Souza names `p=0.4830` |
| `davletshin_complement_audit.py` | Davletshin (2012) 3 complements | All 3 fail `(L,R)` frame & cosine ablation (`p=0.2519–1.0000`) |
| `valerio_2024_pozdniakov_2011_audit.py` | Valério 21 signs; Pozdniakov `E`, `1.6/6.1` | Valério `p=0.0579`; `1.6/6.1` null (`p=0.7403`); `63` `87.9% Er` |
| `desouza_horley_korovina_audit.py` | Korovina (2026) & `santiago-staff-master.zip` | `200/006` rank-locking (`JSD=0.2380`); `I` chaining null (`p=0.7912`) |
| `tablet_register_clustering.py` | 17-section register clustering (`DEDUP_10 + I`) | `A+H+B+S2`, `Ev+S1`, `Gv+I` clusters; `Gr` vs. `Gv` genre split |
| `metoro_gloss_permutation_audit.py` | Metoro (1869) glosses (23 & 28 signs) | `0` word-bigram hits; acrophonic rebus null (`p=0.3766–0.5285`) |
| `wieczorek_2025_benchmark.py` | Wieczorek (2025) 10 decipherments | Staged & self-tested; awaiting subscriber-only JPS PDF |

---

## References
- Barthel, T. S. (1958). *Grundlagen zur Entzifferung der Osterinselschrift*. Cram, de Gruyter.
- Davletshin, A. (2012). Numerals and phonetic complements in the Kohau Rongorongo script of Easter Island. *JPS* 121(3):243–274.
- Davletshin, A. (2013/14). Opening sequences in the Kohau Rongorongo inscriptions. *Baessler-Archiv* 61:43–58.
- de Souza, J. G. (2025). Computational analysis of the Santiago Staff. *Digital Scholarship in the Humanities* 40:1126–1142; Zenodo `10.5281/zenodo.14251061`.
- Jaussen, F. É. (1893). *L'Île de Pâques: Historique, écriture et répertoire des signes des tablettes ou bois d'hibiscus intelligents*. Leroux.
- Korovina, E. (2026). A computational evaluation of syllabic hypotheses for Rongorongo: Evidence from N-gram analysis. *Proc. LT4HALA 2026 @ LREC 2026*, pp. 177–183.
- Lastilla, L., Ravanelli, R., Valério, M., & Ferrara, S. (2022). Modelling the Rongorongo tablet Échancrée (`D`) in 3D. *DSH* 37:497–516.
- Pozdniakov, K. (2011). Tablet Keiti and calendar-like structures in Rapanui script. *JSO* 132:39–74.
- Valério, M. (2024). The Rongorongo 'Lunar Calendar' of Rapa Nui. In *Writing from Invention to Decipherment*, OUP, pp. 189–224.
- Wieczorek, R. (2025). Aspects of Rongorongo decipherment. *Waka Kuaka | JPS* 134(3):343–392.
