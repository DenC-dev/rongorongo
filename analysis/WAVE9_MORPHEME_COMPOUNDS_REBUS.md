# Wave 9 Linguistic Frontier Suite: Rapa Nui Morphemes, Head-Initial Compounds & Rebus Detection

**Verdict:** Three targeted linguistic tests on the `14,428`-sign clean CEIPP corpus and the `3,459`-entry **Roussel (1908)** Rapa Nui lexicon deliver three major findings:
1. **Strict Polynesian Head-Initial (`Noun + Modifier`) Compound Order (`p = 0.0020`):** Across `1,473` non-suffix 2-sign fused compounds (`A.B`), **`83.9%`** (`193/230` recurring types) are strictly one-way (no `B.A` reverse), with **Composite/Figurative icons (`200–799`) occurring `2.16×` more often in the Left Head slot (`51.9%`) than the Right Modifier slot (`24.0%`, `flip p = 0.0020`)**, while Simple Geometric signs (`001–099`) dominate the Right Modifier slot (`74.1%` vs. `46.6%`).
2. **Telegraphic / Post-Posed Enclitic Register vs. Spoken Rapa Nui:** In Roussel (1908) Rapa Nui, `te` ("the") is the dominant right-branching pre-posed determiner ($\Delta H = +1.68$, `AA = 1.5%`), matching standalone **`070`** ($\Delta H = +0.53$, `72.1%` standalone). However, Rongorongo's heavy bound suffixing (`076, 010, 003, 064, 074, 052`, `70–89%` suffix) indicates either a telegraphic poetic register (omitting many unstressed pre-verbal particles *he/ka/e/i*) or overt attachment of post-posed enclitics/classifiers.
3. **Internal Rebus / Grammaticalization Separation (`14` Metoro Icons):** Concrete icons split cleanly into **Literal-Dominant Icons** (`600` *manu*, `380` *kiore*, `760` *moko*, `060` *vae*, `0.0%` animacy mismatch, `5–11%` suffix) versus **6 Strong Rebus / Grammaticalized Candidates** led by **`003` (*maro*, `81.1%` suffix)**, **`063` (*toki*, `49.5%` suffix)**, **`006` (*rima*, `46.0%` suffix, `50%` animacy split)**, and **`700` (*ika*, `22` `+076` Animate vs. `10` `+010` Inanimate = `31.2%` mismatch)**.

---

## 1. Test 1 — 1860s Rapa Nui Morpheme vs. Rongorongo Slot Profiles

| Rapa Nui Morpheme (Roussel 1908) | Grammatical Role | `n` | `H_L` | `H_R` | `ΔH (R-L)` | `AA %` | Structural Parallel in CEIPP |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`te`** | Pre-posed Determiner ("the") | `131` | `4.34` | `6.02` | **`+1.68`** | `1.5%` | Standalone **`070`** (`ΔH = +0.53`, `72.1%` alone, `1.68×` Animate next) |
| **`mai` / `atu` / `nei` / `ra` / `no`** | Post-posed Dir/Deic Enclitics | `12–172` | `3.10–6.22` | `2.81–6.26` | `-0.29 to +0.04` | `0–2.2%` | Bound phrase-closing suffixes `076, 010, 003, 064, 074, 052` |
| **`ki`** | Pre-posed Preposition ("to") | `132` | `6.06` | `3.88` | `-2.18` | `0.8%` | Tightly bound openers `380` (`-3.27`), `073` (`-2.37`), `090` (`-1.65`) |
| **`haka`** | Causative Prefix | `338` | `7.39` | `7.12` | `-0.28` | `0.3%` | High-frequency prefix/standalone `004` (`41.7%` pre, `ΔH = -0.79`) |

---

## 2. Test 2 — Compound Ligature Head-Initial Order (`1,473` Non-Suffix `A.B` Compounds)

Excluding all six verified bound suffixes (`076, 010, 003, 064, 074, 052`) isolates `1,473` 2-sign lexical compounds (`853` unique types, `230` occurring `>= 2` times):

| Structural Metric | Left Slot (`A`, Head) | Right Slot (`B`, Modifier) | Statistical Test |
| :--- | :---: | :---: | :--- |
| **Composite / Figurative Icons (`200–799`)** | **`764` (`51.9%`)** | `353` (`24.0%`) | **`2.16×` Head-Initial (`flip p = 0.0020`, 500 perms)** |
| **Simple Geometric Signs (`001–099`)** | `687` (`46.6%`) | **`1,091` (`74.1%`)** | Modifier slot strongly geometric |
| **Slot Entropy & Inventory** | `6.422 bits` (`231` types) | `6.155 bits` (`177` types) | Narrower modifier vocabulary |
| **Strict One-Way Order (`n >= 2`)** | **`193 / 230` (`83.9%`)** | — | Non-commutative syntax |

**Top Non-Suffix Compounds:** `380.001` (`50×`), `073.006` (`37×`), `001.006` (`23×`), `001.062` (`16×`), `260.001` (`15×`), `004.430` (`15×`), `001.063` (`14×`), `200.001` (`14×`), `022.380` (`13×`), `004.600` (`12×`).

---

## 3. Test 3 — Internal Rebus & Grammaticalization Detector (`14` Metoro Icons)

| Sign | Metoro Gloss | Semantic Class | Freq (`n`) | Bound Suffix % | Fused `+076` | Fused `+010` | Animacy Mismatch % | Classification |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`003`** | *maro* | INAN | `433` | **`81.1%`** | `2` | `0` | `100.0%` | **`STRONG_REBUS_CANDIDATE`** (grammaticalized suffix) |
| **`006`** | *rima* | INAN | `333` | **`46.0%`** | `5` | `5` | **`50.0%`** | **`STRONG_REBUS_CANDIDATE`** (*rima* "hand / five") |
| **`063`** | *toki* | INAN | `99` | **`49.5%`** | `0` | `0` | `0.0%` | **`STRONG_REBUS_CANDIDATE`** (bound suffix / modifier) |
| **`700`** | *ika* | ANIM | `288` | `10.5%` | `22` | **`10`** | **`31.2%`** | **`STRONG_REBUS_CANDIDATE`** (dual Animate/Inanimate) |
| **`067`** | *niu* | INAN | `83` | `7.4%` | `5` | `13` | `27.8%` | **`STRONG_REBUS_CANDIDATE`** |
| **`007`** | *rei* | INAN | `170` | `18.6%` | `3` | `8` | `27.3%` | **`STRONG_REBUS_CANDIDATE`** |
| **`600`** | *manu* | ANIM | `344` | `11.2%` | `9` | `0` | **`0.0%`** | `LITERAL_ICON_DOMINANT` |
| **`380`** | *kiore* | ANIM | `156` | `10.9%` | `0` | `0` | **`0.0%`** | `LITERAL_ICON_DOMINANT` |
| **`060`** | *vae* | INAN | `86` | `8.4%` | `0` | `0` | **`0.0%`** | `LITERAL_ICON_DOMINANT` |
| **`760`** | *moko* | ANIM | `39` | `5.3%` | `0` | `0` | **`0.0%`** | `LITERAL_ICON_DOMINANT` |

- **Data artifact:** `data/WAVE9_MORPHEME_COMPOUNDS_REBUS.csv`
