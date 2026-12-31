# Six Frontier Computational Experiments on the Full Rongorongo (`CEIPP`) & 1.92M-Syllable East Polynesian Corpus

**Repository:** `DenC-dev/rongorongo` (`main`)  
**Date:** 2026-12-31  
**Reproducible Script:** `six_frontier_experiments.py` (Python 3, deterministic `seed=42`)

---

## Executive Summary of All Six Tests

| # | Experiment | Headline Result | Verdict |
| :-: | :--- | :--- | :--- |
| **1** | **Allograph-Merged Inventory** | Merging 30 high-confidence allographs (`k90: 176→155`) lifts 5-fold MLM (`18.60%→18.97%`, MRR `0.2698→0.2812`), while forward/backward remains symmetric (`-6.9514` vs. `-6.9556`). | **Confirmed allographs; still non-syllabic** |
| **2** | **Ligature Reading-Order Inversion** | Baseline `CEIPP` order (`18.60%` Top-1, `0.2692` MRR) **beats every inversion** (`flip_stack` `17.95%`, `flip_link` `16.80%`, `flip_all` `17.13%`). | **CEIPP top→bottom & L→R order validated** |
| **3** | **Polynesian Reduplication Fingerprint** | `CEIPP` `ABAB` rate = **`14.71/1,000`** (**`16.7×`** shuffled null `0.88`), matching **Polynesian syllables** (`7.34–61.97`) and **13× higher than Polynesian words** (`1.10`). | **Strong sub-word / syllabic-morphemic signal** |
| **4** | **Compound Head vs. Tail Entropy** | Heads are **`+1.317 bits`** more diverse than Tails (`6.815` vs. `5.498` bits); `MI = 2.650` vs. `1.824` null; Tails split into narrow semantic (`064`: `2.30` bits) vs. wide grammatical (`076`: `6.37` bits, `164` heads). | **True Head + Suffix/Classifier compound grammar** |
| **5** | **`H / P / Q` Stemmatology Tree** | Across `83` informative 2-vs-1 sites: **`(H==Q)!=P` = `50.6%` (42)**, `(H==P)!=Q` = `32.5%` (27), `(P==Q)!=H` = `16.9%` (14) (**$\chi^2 = 14.19$, $p = 0.00083$**). | **`H` is closest to archetype; European-oar `P` is most divergent** |
| **6** | **Unsupervised Genre Isolation** | Separates `254` lines (`len≥15`) into **Narrative Prose** (`198` lines, $H_{2\mid 1}=4.672$, `17.37%` MLM), **Staff Lists** (`27` lines, `23.87%`), **Ritual Lists** (`25` lines, `40.93%`), and **Calendar** (`4` lines, $H_{2\mid 1}=1.211$). | **4 clean structural genres isolated** |

---

## Detailed Results

### Experiment 1: Allograph-Merged "Goldilocks Inventory" Re-Test
Applying a strict Union-Find merge (`parallel_subs >= 2` OR `context_cosine >= 0.60` with `adjacent = 0`) merged **30 high-confidence allograph edges**:
- **Raw `CEIPP`:** $V=632$, $k_{90}=176$, $H_1=7.239$, $H_{2\mid 1}=4.915$, 5-fold MLM Top-1 = `18.60%` (MRR `0.2698`), Fwd `-7.2357` vs. Bwd `-7.2425`.
- **Merged `CEIPP`:** $V=611$, $k_{90}=155$, $H_1=6.955$, $H_{2\mid 1}=4.899$, 5-fold MLM Top-1 = **`18.97%`** (MRR **`0.2812`**), Fwd `-6.9514` vs. Bwd `-6.9556`.
- **Takeaway:** Merging verified allographs consistently improves held-out predictability (`+0.37 pp` Top-1, `+0.0114` MRR), confirming they are true graphic variants rather than distinct words/sounds.

### Experiment 2: Ligature Reading-Order Inversion Test (`181` Vertical Stacks `:`, `3,230` Horizontal Links `.`)
| Reading-Order Variant | $H_{2\mid 1}$ (bits) | Adjacency Gain | 5-Fold MLM Top-1 | Top-5 | MRR |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`baseline` (CEIPP L→R, top→bottom)** | **4.9146** | **2.3245** | **18.60%** | **34.78%** | **0.2692** |
| `flip_stack` (reverse `:` stacks only) | 4.9220 | 2.3171 | 17.95% | 33.85% | 0.2625 |
| `flip_link` (reverse `.` links only) | 4.9395 | 2.2996 | 16.80% | 31.56% | 0.2480 |
| `flip_all` (reverse all compound internals) | 4.9384 | 2.3007 | 17.13% | 32.54% | 0.2533 |

Every inversion degrades both conditional entropy and held-out masked prediction—statistically validating `CEIPP`’s standard left-to-right and top-to-bottom ligature encoding.

### Experiment 3: Polynesian Reduplication Fingerprint (Motifs per 1,000 Tokens)
| Corpus | `AA` | `AAA` | `AAB` | `ABB` | `ABA` | **`ABAB`** | `AABB` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`CEIPP` Raw** | 34.21 | 5.20 | 27.53 | 27.26 | **77.26** | **14.71** | 1.08 |
| **`CEIPP` Merged** | 36.37 | 5.40 | 29.49 | 29.15 | **79.82** | **15.52** | 1.28 |
| `CEIPP` Shuffled Null | 38.73 | 4.86 | 33.13 | 33.26 | 35.96 | **0.88** | 1.55 |
| **Roussel (1908) Rapa Nui Syllables** | 46.58 | 4.87 | 37.44 | 32.44 | 135.25 | **61.97** | 1.56 |
| **1858 Māori Syllables** | 24.13 | 0.18 | 23.47 | 23.72 | 55.88 | **7.34** | 0.39 |
| **1858 Māori Words** | **1.70** | 0.00 | 1.50 | 1.70 | 27.53 | **1.10** | 0.00 |

Rongorongo’s `ABAB` rate (**`14.71/1,000`**, **`16.7×`** shuffled null) and `AA` rate (`34.21/1,000`) are **13×–20× higher** than Polynesian word-level repetition (`1.10` / `1.70`) and land directly inside the **Polynesian syllable-level reduplication regime**, providing strong quantitative evidence for sub-word phonetic/morphemic encoding (consistent with logosyllabic writing).

### Experiment 4: Compound Head vs. Tail Entropy Asymmetry (`n = 3,247` Compounds)
- **$H(\text{Head}) = 6.815$ bits** vs. **$H(\text{Tail}) = 5.498$ bits** (`+1.317 bits` higher lexical diversity in Heads).
- **$H(\text{Tail} \mid \text{Head}) = 2.848$** (null `3.674`) vs. **$H(\text{Head} \mid \text{Tail}) = 4.164$** (null `4.991`); $\text{MI}(\text{Head}; \text{Tail}) = \mathbf{2.650}$ bits vs. `1.824` null.
- **Narrowest Bound Tails (semantic/formulaic modifiers, $n \ge 30$):** `064` (`H = 2.30 bits`, `21` heads across `100` uses), `600` (`2.99` bits, `12` heads), `005` (`3.44`), `022` (`3.55`), `007` (`3.55`).
- **Widest Bound Tails (mobile grammatical suffixes/delimiters, $n \ge 30$):** `076` (`H = 6.37 bits`, **`164` distinct heads** across `569` uses), `003` (`5.73`, `102` heads), `009` (`5.16`), `074` (`4.86`), `010` (`4.48`).

### Experiment 5: Stemmatology ("Family Tree") of `H / P / Q` Parallel Tablets
Across **`66` unique 3-way 4-gram anchors** (`280` clean aligned sites: `190` identical across all three, `7` all-different, **`83` phylogenetically informative 2-vs-1 sites**):
- **`(H == Q) != P`:** **`42 / 83` (`50.6%`)** — `P` (Large St. Petersburg, carved on a salvaged European oar) carries half of all divergent readings.
- **`(H == P) != Q`:** `27 / 83` (`32.5%`).
- **`(P == Q) != H`:** **`14 / 83` (`16.9%`)** — `H` (Large Santiago, native *Thespesia populnea* rosewood) is the **most conservative witness** (closest to the archetype).
- **Uniformity test:** $\chi^2 = 14.19$ (`df = 2`, **$p = 0.00083$**).

### Experiment 6: Unsupervised Genre Isolation (`254` Lines, `len >= 15`)
| Structural Genre | Lines | Atomic Signs | $H_{2\mid 1}$ | 5-Fold MLM Top-1 | Tablets |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Narrative Prose (non-list)** | **198** | **10,527** | **4.672** | **17.37%** | `A,B,C,D,E,G,H,K,L,M,N,O,P,Q,R,S,U,V` |
| **Staff Name Lists (`076`-heavy)** | 27 | 2,921 | 3.753 | 23.87% | `B, G, I, T` |
| **Ritual Lists (`380.001`-heavy)** | 25 | 972 | 2.520 | **40.93%** | `C, E, G, K, N, S` |
| **Calendar / Astronomical (`040/041`)** | 4 | 179 | **1.211** | — | `C, E` |

Isolating the `198` non-list prose lines (`10,527` signs) cleanly separates open-vocabulary narrative text ($H_{2\mid 1} = 4.672$) from highly formulaic ritual lists (`40.93%` Top-1 predictability) and astronomical calendars ($H_{2\mid 1} = 1.211$).
