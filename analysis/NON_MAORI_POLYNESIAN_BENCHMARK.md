# Cross-Polynesian Benchmark (Non-Māori Sister Languages) for Rongorongo

**Date:** December 31, 2026  
**Repository:** `DenC-dev/rongorongo` (`main`)  
**Reproducible Script:** `non_maori_polynesian_benchmark.py` | **Data Table:** `data/NON_MAORI_POLYNESIAN_BENCHMARK.csv`

---

## 1. Executive Summary

To test whether our Rongorongo structural and phonetic-anchor findings depend on Māori (`maori_bible.xml`) or generalize across the Polynesian family, we acquired **five full 19th-century public-domain Polynesian Bibles** totaling **10,261,679 filtered `(C)V` syllables** (**5,066,256 words**) across every major Polynesian phylogenetic branch:

1. **Rarotongan / Cook Islands Māori (1888)** — East Polynesian (Tahitic); preserves `*k` and `*ng` natively (`2,085,264` syllables).
2. **Tahitian (1878)** — East Polynesian (Tahitic); `*k, *ng → ʔ/∅` (`2,070,705` syllables).
3. **Hawaiian (1908)** — East Polynesian (Marquesic); `*t → k`, `*k → ʔ/∅`, `*ng → n`, `*r → l` (`2,007,485` syllables).
4. **Samoan (1872)** — Nuclear Polynesian (Samoic-Outlier); `*k → ʔ/∅`, `*r → l` (`2,036,602` syllables).
5. **Tongan (1884)** — Tongic (primary Polynesian outgroup); preserves `*k`, `*h`, `*ng` (`2,061,623` syllables).

Combined with our existing **1858 Māori Bible** (`1,915,365` syllables under uniform filtering) and **1860s Roussel Rapa Nui** (`27,758` syllables), this creates a **12.20-million-syllable pan-Polynesian benchmark** tested against the **CEIPP Rongorongo corpus** (`23` parsed tablets, `283` lines, `14,821` atomic signs).

### Two Core Findings
1. **The Reduplication Fingerprint Is a Pan-Polynesian Syllabic Match:** Every single 19th-century Polynesian running-text corpus falls inside a tight **syllable-level** reduplication band of **`ABAB = 9.72–22.73` per 1,000 syllables** (`AA = 27.08–41.47`, `ABA = 63.59–105.60`), while **word-level** `ABAB` is an order of magnitude lower (`0.31–2.62`). **CEIPP Rongorongo (`AA = 38.32`, `ABA = 78.74`, `ABAB = 14.84` vs. `0.88` shuffled null)** sits dead-center inside the Polynesian syllable band—virtually identical to **Tahitian (`ABAB = 14.65`)**—providing strong, language-independent evidence of syllabic/moraic encoding.
2. **The Davletshin (2022) Anchor Test Reproduces Unigram Confounding Across Every Branch:** Across all five non-Māori sister languages, **Reversed-order (`Bwd`) scores track Forward-order (`Fwd`) scores within `0.17–0.39` SDs**:
   - In the `*k`-preserving controls (**Rarotongan** and **Tongan**), `Fwd` is only borderline (`z = +1.58, p = 0.0689` in Rarotongan; `z = +1.66, p = 0.0490` in the Tongic outgroup Tongan), and `Bwd` achieves almost the same elevation (`z = +1.38` and `+1.49`).
   - In the `*k → ∅` languages (**Tahitian**, **Hawaiian**, **Samoan**), mapping historical reflexes (`ki→i, ka→a, ko→o`) assigns three high-frequency glyphs (`001, 380, 076`) to bare vowels `i, a, o`—inflating **both** `Fwd` (`z = +2.74` to `+3.30`) **and** `Bwd` (`z = +2.56` to `+2.91`), with **Reversed still beating Forward in Tahitian (`-3.0297` vs. `-3.0791`)**.
   - Testing raw surface `ki, pa, ka, ko, ma` in **Hawaiian** (where surface `k` reflects historical `*t`, not `*k`) drops the score to pure noise (`z = +0.91, p = 0.1898`).

---

## 2. Corpus Scale & Syllable Similarity to 1860s Roussel Rapa Nui

All five non-Māori Bibles were fetched from public-domain Internet Archive OCR editions (`tebibiliatapurak00lone`, `tebibiliamoaraoi00lone`, `kabaibalahemolel00bibl`, `oletusipaiaolef00lond`, `koetohitabukatoa00loni`) and filtered strictly for native `(C)V` phonotactics (removing English front-matter and OCR noise).

| Language & Source | Phylogenetic Branch | Filtered Words | Filtered Syllables | Native Syl Types | Pearson *r* vs. Roussel RN | JSD (bits) vs. Roussel RN |
|---|---|---:|---:|---:|---:|---:|
| **Rapa Nui (1860s Roussel)** | East Polynesian (Rapa Nui) | 10,305 | 27,758 | 45 | 1.0000 | 0.0000 |
| **Māori (1858 Bible)** | East Polynesian (Tahitic) | 972,996 | 1,915,365 | 50 | **0.7720** | **0.0579** |
| **Hawaiian (1908 Bible)** | East Polynesian (Marquesic) | 1,039,387 | 2,007,485 | 40 | 0.7130 | 0.1426 |
| **Rarotongan (1888 Bible)** | East Polynesian (Tahitic) | 1,037,521 | 2,085,264 | 45 | 0.6710 | 0.1476 |
| **Samoan (1872 Bible)** | Nuclear Polynesian (Samoic) | 973,571 | 2,036,602 | 50 | 0.6630 | 0.1632 |
| **Tongan (1884 Bible)** | Tongic (Primary Outgroup) | 961,603 | 2,061,623 | 55 | 0.6560 | 0.1023 |
| **Tahitian (1878 Bible)** | East Polynesian (Tahitic) | 1,054,174 | 2,070,705 | 40 | 0.6350 | 0.1684 |

*Note:* Despite Rarotongan and Tongan preserving `*k` and `*ng`, **1858 Māori** remains the closest single-language syllable-distribution match to 1860s Roussel Rapa Nui (`r = 0.772`, `JSD = 0.0579` bits), because Māori preserves all ten Rapa Nui consonant slots (`h, k, m, n, ng, p, r, t, v` via `wh→h, w→v`), whereas Rarotongan lost `*h`, Tahitian/Samoan/Hawaiian lost `*k`, and Tongan retains extra consonant contrasts (`f, s, h`).

---

## 3. Reduplication Fingerprint Across 7 Polynesian Corpora vs. Rongorongo

Rates are counts per 1,000 consecutive tokens (`AA` = adjacent identical, `ABA` = alternating, `ABAB` = full disyllabic reduplication, e.g., *rongo-rongo*, *mata-mata*):

| Corpus | Syl `AA` (/1k) | Syl `ABA` (/1k) | **Syl `ABAB` (/1k)** | Word `AA` (/1k) | Word `ABAB` (/1k) |
|---|---:|---:|---:|---:|---:|
| **CEIPP Rongorongo (raw, 14,821 signs)** | **38.32** | **78.74** | **14.84** | — | — |
| **Tahitian (1878 Bible)** | 34.92 | 91.02 | **14.65** | 11.37 | 2.62 |
| **Hawaiian (1908 Bible)** | 34.91 | 96.27 | **19.33** | 9.03 | 1.14 |
| **Samoan (1872 Bible)** | 41.47 | 105.60 | **19.45** | 8.61 | 0.95 |
| **Rarotongan (1888 Bible)** | 35.84 | 87.90 | **22.73** | 7.05 | 2.08 |
| **Māori (1858 Bible)** | 27.08 | 63.59 | **9.77** | 1.14 | 0.49 |
| **Tongan (1884 Bible)** | 28.12 | 63.73 | **9.72** | 4.04 | 0.31 |
| *Rapa Nui (1860s Roussel lexicon)* | *52.60* | *150.77* | *69.24* | *50.27* | *3.30* |

*(Roussel's lexicon is elevated because dictionary entries list reduplicated headwords and variants consecutively rather than in running prose.)*

---

## 4. Davletshin (2022) 1,000-Permutation Anchor Test + Directionality Control

We tested Davletshin's (2022) seven phonetic anchor signs (`001→ki`, `730/790→pa`, `380/381→ka`, `076→ko`, `600→ma`) across all `n = 208` CEIPP anchor-to-anchor bigrams (excluding the iconic list-introducer ligature `380→001`), preserving allograph ties (`730=790`, `380=381`) across 1,000 random syllable assignments, and running the **Reversed-pair (`Bwd`) control** on every language:

| Language | Historical Reflex Mapping | Fwd logP | *z* (Fwd) | *p* (Fwd) | Bwd logP | *z* (Bwd) | Fwd − Bwd | Directionality Winner |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **Rapa Nui (1860s Roussel)** | `ki, pa, ka, ko, ma` (native) | −3.9454 | +0.49 | 0.3287 | −4.0743 | +0.14 | +0.1289 | FWD (n.s.) |
| **Māori (1858 Bible)** | `ki, pa, ka, ko, ma` (native) | −4.2000 | +1.39 | 0.0979 | −4.0974 | +1.35 | **−0.1026** | **BWD!** |
| **Rarotongan (1888 Bible)** | `ki, pa, ka, ko, ma` (native) | −4.0299 | +1.58 | 0.0689 | −4.0857 | +1.38 | +0.0558 | FWD (n.s.) |
| **Tongan (1884 Bible)** | `ki, pa, ka, ko, ma` (1884 `b→p`) | −4.1566 | +1.66 | 0.0490 | −4.2025 | +1.49 | +0.0459 | FWD (marginal) |
| **Tahitian (1878 Bible)** | `i, pa, a, o, ma` (`*k→∅`) | −3.0791 | +2.74 | 0.0010 | −3.0297 | +2.56 | **−0.0495** | **BWD!** |
| **Hawaiian (1908 Bible)** | `i, pa, a, o, ma` (`*k→∅`) | −2.8511 | +2.87 | 0.0020 | −2.8710 | +2.68 | +0.0200 | FWD (unigram-driven) |
| **Samoan (1872 Bible)** | `i, pa, a, o, ma` (`*k→∅`) | −2.8412 | +3.30 | 0.0010 | −2.8965 | +2.91 | +0.0553 | FWD (unigram-driven) |
| *Hawaiian (surface `k < *t`)* | *`ki, pa, ka, ko, ma` (wrong reflex)* | — | *+0.91* | *0.1898* | — | — | *+0.5908* | *Noise control* |

### Interpretation
- **No non-Māori Polynesian language yields a clean, directionally specific phonetic confirmation of the Davletshin (2022) anchor set.**
- Whenever a language retains `*k` (Rapa Nui, Māori, Rarotongan, Tongan), the anchor set hovers between `z = +0.49` and `+1.66`, with **Tongan (the most distant Polynesian outgroup)** scoring slightly *higher* than East Polynesian **Rarotongan** and **Māori**.
- Whenever `*k` drops to glottal/zero (Tahitian, Hawaiian, Samoan), `z` jumps to `+2.74`–`+3.30`, **but the Reversed-order control jumps identically (`+2.56`–`+2.91`)**, proving the apparent significance is driven by bare-vowel unigram frequency (`a, i, o`) rather than genuine forward bigram matching.
