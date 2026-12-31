# Complete 26-Object Rongorongo Corpus Audit & 1.92M-Syllable East Polynesian LM Benchmark

**Repository:** `DenC-dev/rongorongo` (`main`)  
**Date:** 2026-12-31  
**Companion Inventory:** `data/RONGORONGO_26_OBJECTS_INVENTORY.csv`

---

## 1. Exact Coverage of All Surviving Rongorongo Inscriptions

Only **26 inscribed wooden/barkcloth objects (`A`–`Z`)** are recognized in the standard Barthel/CEIPP Rongorongo corpus worldwide (totaling ~`12,289` individual elements in Horley 2021 and ~`14,800–14,900` atomic 3-digit signs in `CEIPP`).

- **Our local coverage:** All **26/26** `CEIPP` HTML files are archived locally; **`23/26` objects** parse cleanly into **`283` lines, `10,998` glyph groups, and `14,821` atomic signs**—representing **>99% of all surviving legible Rongorongo inscriptions on Earth**.
- **Top 10 Longest Inscriptions on Disk:** `I` Santiago Staff (`2,471` atomic signs), `A` Tahua (`1,694`), `H` Large Santiago (`1,606`), `P` Large St. Petersburg (`1,571`), `B` Aruku Kurenga (`1,306`), `C` Mamari (`1,004`), `Q` Small St. Petersburg (`932`), `E` Keiti (`887`), `S` Large Washington (`835`), `G` Small Santiago (`716`).
- **Remaining 3 Micro-Fragments (`<0.7%` of world corpus):** `W` (7-glyph fragment), `Y` (Paris Snuffbox, ~85 crude signs), and `Z` (Poike barkcloth, 9 painted signs of disputed authenticity) lack standard `CEIPP` line-ID headers in the HTML files.

---

## 2. Expanded Rapa Nui & 1850s East Polynesian Language Corpus (`1,915,791` Syllables)

To eliminate small-corpus LM sparsity, we expanded our strictly phonotactically filtered Polynesian language corpus to **`1,915,791` syllables** (a ~**587×** expansion over the initial `3,262`-syllable chant baseline):

| Subcorpus | Era & Language | Filtered Words | Unique Types | Syllables |
| :--- | :--- | :---: | :---: | :---: |
| **Roussel (1908)** | 1860s Rapa Nui lexicon | 12,075 | 2,499 | 33,257 |
| **Churchill (1912)** | Early 20th-c. Rapa Nui vocab | 4,533 | 1,865 | 14,045 |
| **Thomson (1891)** | 1886 Rapa Nui chants | 1,292 | 490 | 2,946 |
| **Grey (1854)** | 1850s Māori mythology | 61,512 | — | 124,102 |
| **1858 Māori Bible** | 1858 East Polynesian running text | 798,897 | — | 1,741,441 |
| **Combined Total** | **1850s–1912 Rapa Nui + East Polynesian** | **878,309** | — | **1,915,791** |

---

## 3. 1,000-Permutation Davletshin (2022) Anchor Test on the 1.87M-Syllable 1850s East Polynesian LM

Scoring all adjacent pairs among Davletshin's 7 anchored phonetic codes (`001=ki`, `730/790=pa`, `380/381=ka`, `076=ko`, `600=ma`) across the full `CEIPP` corpus against the **1,865,543-syllable** 1850s East Polynesian bigram LM:

| Test Condition | Pairs ($n$) | Observed $\log_2 P$ | 1,000-Perm Null ($\mu \pm \sigma$) | $z$-score | Permutation $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **All 7 anchored codes** | 315 | -5.3359 | `-6.9598 ± 1.0826` | +1.50 | 0.0639 |
| **Excl. iconic `380->001`** | 208 | **-5.4357** | `-6.8554 ± 0.7889` | **+1.80** | **0.0290** |
| **Directionality Control (Fwd vs. Rev, excl. `380->001`)** | 208 | **Fwd `-5.4357`** vs. **Rev `-5.4180`** | $\Delta = -0.0177$ bits | — | **Reversed $\ge$ Forward** |

### Critical Methodological Finding
Without a directionality control, the `excl. 380->001` permutation result (**$p = 0.0290$**) would look like a statistically significant confirmation of Davletshin's 7 phonetic anchors. However, the **forward-vs.-reversed control immediately catches the confounder**: reversed order (`-5.4180`) scores slightly *better* than forward order (`-5.4357`). The $p = 0.029$ lift comes from **unigram syllable frequency** (`ki`, `ka`, `ko`, `ma`, `pa` are all high-frequency core Polynesian syllables compared to random draws from the 50-syllable inventory), **not** from directional bigram transitions. Any future statistical proof of logosyllabic readings must beat both a **frequency-matched null** and a **reversed-order control**.
