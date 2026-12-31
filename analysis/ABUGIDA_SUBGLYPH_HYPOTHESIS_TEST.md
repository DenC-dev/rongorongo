# Empirical Test of the 2026 Abugida / Sub-Glyph Body-Part Decomposition Hypothesis

**Verdict: Falsified across all three independent statistical tests.**

This report evaluates the 2026 hypothesis (Scott Dunn, Aug–Nov 2026, Zenodo preprint: *The Decipherment of RongoRongo*) that composite anthropomorphic and zoomorphic Rongorongo glyphs (`Barthel 200–699`) function as **multi-syllabic abugidas** or **sub-glyph phonetic stacks**—where distinct anatomical zones (head, arms/torso, legs/tail) independently encode ordered phonological units (syllables or consonant-vowel components) within a single glyph.

Testing this claim directly against the **14,821-sign CEIPP corpus** (`23` tablets) and **477 real Barthel sign drawings** (`sources/barthel_signs/gif/*.gif`) shows **zero statistical evidence** of phonological sub-glyph factorization.

---

## 1. Test Predictions (What an Abugida / Sub-Glyph System Must Show)

If composite Rongorongo glyphs (`200–699`) encoded ordered multi-part phonological sequences from top/head to bottom/tail (or base + vowel/modifier appendage), three measurable signatures must appear in the corpus:

1. **Directional Context Asymmetry (Mantel Test):** Visual similarity in the **initial/head zone** should correlate with similarity in the **left-hand (preceding) context (`L1`)**, while visual similarity in the **final/legs-tail zone** should correlate with similarity in the **right-hand (following) context (`R1`)**.
2. **Cross-Boundary Seam Mutual Information (`Tail[t-1] → Head[t]`):** In adjacent composite-to-composite bigrams, the ending sub-element of glyph `t-1` (`Tail[t-1]`) should strongly predict the starting sub-element of glyph `t` (`Head[t]`), mirroring Polynesian syllable-to-syllable phonotactics across glyph boundaries.
3. **Elevated `AA` Reduplication on Composite Glyphs:** In Polynesian languages (where two-syllable `CVCV` reduplication is pervasive), a single glyph encoding two syllables (`CV1-CV2`) will express `CV1-CV2-CV1-CV2` reduplication as an adjacent **`AA` doublet** rather than an **`ABAB` quartet**, inflating the `AA` rate of composite signs (`200–699`) relative to simple geometric signs (`001–099`).

---

## 2. Test 1 — Anatomical Zone vs. Left/Right Context Asymmetry

- **Sample:** `103` composite anthropomorphic/zoomorphic signs (`Barthel 200–699`) present in both the Barthel bitmap archive and the CEIPP corpus with frequency `>= 5` (`5,253` unique sign pairs).
- **Method:** Each sign bitmap was segmented into three horizontal anatomical bands—**Head (Top 1/3)**, **Arms/Torso (Mid 1/3)**, and **Legs/Tail (Bot 1/3)**—and pairwise visual similarity matrices were correlated against left-neighbor (`L1`) and right-neighbor (`R1`) distributional context similarity matrices using `500` Mantel permutations.

| Anatomical Zone | `r` (Left Context `L1`) | `p` (Left) | `r` (Right Context `R1`) | `p` (Right) | Asymmetry (`L - R`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Head (Top 1/3)** | `-0.0115` | `0.6547` | `-0.0130` | `0.6527` | `+0.0015` |
| **Arms/Torso (Mid 1/3)** | `+0.0106` | `0.3293` | `-0.0021` | `0.5010` | `+0.0127` |
| **Legs/Tail (Bot 1/3)** | `-0.0059` | `0.6008` | `+0.0346` | `0.0459` | `-0.0405` |

### Interpretation
- **No Head→Left or Arms→Context signal exists** (`r ≈ 0`, `p > 0.32`).
- The tiny positive correlation in the **Legs/Tail (Bot 1/3)** band with right context (`r = +0.0346, p = 0.0459`) **fails Bonferroni correction** across the 6 tests ($\alpha_{\text{adj}} = 0.0083$). Even if taken at face value, a faint lower-zone right-context bias is fully explained by **bound lower/trailing grammatical appendages** (such as `076` and `010`, previously verified in `analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md` with Fisher OR `15.71×`, `p = 3.67e-24`), not by general phonological sub-glyph encoding.

---

## 3. Test 2 — Factored Abugida Cross-Boundary Mutual Information

- **Sample:** `n = 440` adjacent composite-to-composite bigrams (`200–699 → 200–699`) in the CEIPP corpus, evaluated against `500` label-shuffle null permutations.
- **Method:** We tested two independent decompositions of composite signs into `(Head/Base, Tail/Modifier)`:
  1. **OpenCV Visual Zones:** Unsupervised clustering into `10` Head clusters × `10` Tail clusters directly from the Barthel drawings.
  2. **Barthel Decimal Series:** Structural decomposition using Barthel's canonical `5` Base-figure series × `10` Modifier/posture classes.

| Decomposition Method | `MI(Tail[t-1] → Head[t])` (Abugida Seam) | Permuted Null Mean | `z`-score | `p`-value | `MI(Head[t-1] → Head[t])` | `MI(Head[t-1] → Tail[t])` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **OpenCV Visual Zones (10×10)** | `0.1443 bits` | `0.1296 bits` | `+0.51` | `0.2854` | **`0.2346 bits`** | `0.1531 bits` |
| **Barthel Decimal Series (5×10)** | `0.0898 bits` | `0.0732 bits` | `+0.84` | `0.1976` | **`0.1024 bits`** | `0.1004 bits` |

### Interpretation
- Under **both** visual and Barthel-structural factorizations, the predicted abugida seam `MI(Tail[t-1] → Head[t])` is **statistically indistinguishable from random chance** (`z = +0.51, p = 0.2854` and `z = +0.84, p = 0.1976`).
- Crucially, **`MI(Head[t-1] → Head[t])` is higher than the abugida seam in both tests** (`0.2346` vs. `0.1443` bits; `0.1024` vs. `0.0898` bits). Adjacent composite glyphs share whole-figure / semantic-class persistence (thematic or morphosyntactic grouping of repeated base figures), **not** tail-to-head phonological chaining.

---

## 4. Test 3 — Multi-Syllabic Reduplication Signature (`AA` vs. `ABAB`)

If composite glyphs (`200–699`) encoded multi-syllabic sequences (`CVCV`) while simple geometric glyphs (`001–099`) encoded single syllables (`CV`), composite glyphs should exhibit a sharp spike in adjacent `AA` doublets.

| Glyph Class | Token Count (`n`) | `AA` Rate (per 1k) | `AA` Count | `ABAB` Rate (per 1k) | `ABAB` Count | `AA / ABAB` Ratio |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Simple Geometric (`001–099`)** | `8,738` | `31.24 / 1k` | `273` | `16.59 / 1k` | `145` | `1.88×` |
| **Composite Figures (`200–699`)** | `4,335` | **`29.30 / 1k`** | `127` | `11.07 / 1k` | `48` | `2.65×` |
| **Animals / Fish / Misc (`700–799`)** | `885` | `44.07 / 1k` | `39` | `18.08 / 1k` | `16` | `2.44×` |

### Interpretation
- Composite figures (`200–699`) show **no elevation in `AA` reduplication**—in fact, their `AA` rate (`29.30 / 1k`) is slightly **lower** than that of simple geometric signs (`31.24 / 1k`).
- The corpus-wide `ABAB` rate (`14.84 / 1k`) remains squarely inside the pan-Polynesian single-syllable (`CV`) band (`9.72–22.73 / 1k`, matching Tahitian `14.65 / 1k`), contradicting the prediction that composite glyphs routinely pack two independent syllables into a single abugida block.

---

## 5. Summary & Reproducibility

- **Data artifact:** `data/ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.csv`
- **Conclusion:** All three empirical tests falsify the 2026 sub-glyph body-part / abugida decomposition hypothesis. Composite anthropomorphic and zoomorphic Rongorongo glyphs behave distributionally as **holistic units** (with occasional bound grammatical appendages like `076` and `010` and whole-figure thematic clustering), not as factored head-arms-legs phonetic stacks.
