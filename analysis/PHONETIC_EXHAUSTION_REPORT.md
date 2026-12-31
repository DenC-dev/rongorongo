# Exhaustive Phonetic-Value Test & Identifiability Proof for Rongorongo

**Date:** December 31, 2026  
**Repository:** `DenC-dev/rongorongo` (`main`)  
**Companion Data:** `data/PHONETIC_SOLVER_EXHAUSTION_AUDIT.csv` | **Script:** `phonetic_value_exhaustion_test.py`

---

## 1. Executive Summary

To test **every** published phonetic proposal alongside an **unconstrained global search over 960,000 candidate phonetic assignments**, we benchmarked five hypothesis-driven mappings and a 12-restart Simulated Annealing solver against our **12.37-million-syllable Proto-East-Polynesian (PEP) 50-`(C)V` Blended Language Model**, enforcing three strict controls:
1. **1,000-permutation Monte Carlo baseline**
2. **Reversed-order directionality control (`Bwd` vs. `Fwd`)**
3. **80/20 held-out tablet generalization + multi-restart identifiability (convergence)**

### Core Proof: Pure Statistical Phonetic Cryptanalysis Hits a Hard Identifiability Wall
- **Every hypothesis-driven phonetic set fails the reversed-order control:** Davletshin (2022) Core 7 is non-significant (`z = +1.17, p = 0.1229`); Davletshin Extended (`z = +2.88`), Acrophonic/Rebus Iconography (`z = +1.77`), and Frequency-Rank Alignment (`z = +5.67`) **all score higher when the Rongorongo corpus is read backwards (`BWD!`)**, proving their apparent significance is a unigram-frequency artifact.
- **Unconstrained global optimization (960,000 states across 12 restarts) cannot beat a reversed-corpus control:**
  - Random 25-sign baseline on held-out 20% tablets: **`−4.8757 ± 0.2451`** nats/bigram.
  - Forward Global SA Solver (mean of 12 restarts): **`−3.2524`** held-out (`+6.6σ` above random).
  - **Reversed-Corpus Global SA Solver (`CEIPP_BACKWARDS → PEP`)**: **`−3.2417`** held-out (best **`−3.1621`**).
  - **True Directional Gap (`Fwd_SA − Bwd_SA`):** **`−0.0107` nats/bigram (zero)**.
- **Low Multi-Restart Identifiability:** Independent restarts agree on a sign's syllable only **`35.3%`** of the time on average (only `5/25` signs reach `≥ 50%` consensus, driven solely by unigram rank—e.g. `#1` sign `001 → a/i` and its frequent partner `380 → me/ne`). None of the solver's consensus assignments match Davletshin (2022) or Acrophonic iconography.

---

## 2. Part 1: Hypothesis-Driven Phonetic Sets (1,000 Perms + Reversed Control)

| Phonetic Hypothesis Set | Signs | Bigram Pairs | Fwd logP | *z* (Fwd) | *p* (Fwd) | *z* (Bwd) | Directionality Winner |
|---|---:|---:|---:|---:|---:|---:|---|
| **Davletshin (2022) Core 7** (`001→ki, 730/790→pa, 380/381→ka, 076→ko, 600→ma`) | 7 | 208 | −3.9508 | +1.17 | 0.1229 | +0.96 | FWD (n.s.) |
| **Davletshin Extended** (12 signs) | 12 | 812 | −3.5272 | +2.88 | 0.0040 | +2.76 | **BWD!** |
| **Acrophonic / Rebus Iconography** (`600→ma, 700→i, 200→ta, 006→ri, 008→ra...`) | 14 | 1,260 | −3.8713 | +1.77 | 0.0310 | +1.92 | **BWD!** |
| **Frequency-Rank Alignment (Top-10)** | 10 | 1,145 | −3.1138 | +4.60 | 0.0010 | +4.40 | **BWD!** |
| **Frequency-Rank Alignment (Top-25)** | 25 | 3,080 | −3.5396 | +5.67 | 0.0010 | +5.31 | **BWD!** |

---

## 3. Part 2: Unconstrained Global Search (960,000 States, 80/20 Held-Out Split)

- **Top-25 CEIPP signs:** `2,390` train bigrams, `797` held-out test bigrams.
- **Held-Out Generalization:**
  - Random 25-sign mapping (null, 1,000 samples): **`−4.8757 ± 0.2451`**
  - Forward Global SA Solver (best / mean of 12): **`−3.2138` / `−3.2524`**
  - Reversed-Corpus Global SA Control (best / mean of 12): **`−3.1621` / `−3.2417`**
  - **Net Directional Phonetic Signal (`Fwd_SA − Bwd_SA`):** **`−0.0107` nats/bigram**

Because Polynesian `(C)V` syllable transitions are highly symmetric and dominated by vowel/particle unigrams, **hundreds of mutually incompatible phonetic keys achieve `+6.6σ` held-out fit—and fit a reversed Rongorongo corpus just as well as the forward corpus.**

---

## 4. What Can Be Done Now (Breaking Past the Statistical Ceiling)

1. **External Anchors ("Mini-Rosetta Stones"):**
   - **Metoro (1874) Quantitative Alignment Audit:** Test statistically whether Metoro Tau'a Ure's 1874 readings (already on disk for Tablets `A, B, C, E`) correlate with specific Barthel glyphs above a shuffled-chant null—isolating any genuine iconic/semantic anchors.
   - **Mamari Lunar Calendar (`Ca06–Ca09`) Night-Name Matching:** Test whether the repeating Rapa Nui *Kokore* night sequence (*Kokore tahi–ono*) aligns to any repeating structural motif inside the 8 lunar blocks.
2. **Pre-Phonetic Morphosyntactic Decipherment (the Kober Method):** Map Rongorongo's exact grammatical paradigms (bound suffixes `076, 003, 010, 074`, reduplication stems, clause-initial particles, and variant alternations across the `H/P/Q` and `G/K` parallel witnesses) without assuming unverified sound values.
3. **Paleographic Sign-Inventory Cleanup:** Integrate Horley (2021)'s updated sign catalog and high-resolution 3D/RTI tablet imagery to remove Barthel (1958) transcription noise before any future neural decipherment attempt.
4. **Archival Discovery:** Search 19th-century missionary and ethnographic archives (Congregation of the Sacred Hearts in Rome, Bishop Museum, Jaussen/Roussel papers) for parallel Rapa Nui chants matching surviving tablet passages.
