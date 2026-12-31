# Roussel (1908) 1860s Lexicon Digitization, Davletshin (2022) Cross-Reading Audit & GitHub Benchmark

**Repository:** `DenC-dev/rongorongo` (`main`)  
**Date:** 2026-12-31  
**Primary Sources Audited:**
- **Roussel, Hippolyte (1908):** *Vocabulaire de la langue de l'Île-de-Pâques ou Rapanui*, *Le Muséon* n.s. 9 / Vol. 27 (`roussel_1908_museon.txt`, SHA-256 `4cf1f1bbc12ba989f888955451b99a053cef00f6fc13917d4c5b9aa41dbc2722`).
- **Davletshin, Albert (2022):** *The script of Rapa Nui (Easter Island) is logosyllabic, the language is East Polynesian: Evidence from cross-readings*, *Journal of the Polynesian Society* 131(2): 185–220 (`davletshin_2022_jps_logosyllabic.pdf`, SHA-256 `92f19e12221210c6b27641818337610e9b3f00f9676a909331a20a5cee2b22a2`).
- **Corpora:** `CEIPP` full Barthel transliteration (26 objects, 283 lines, 10,998 glyph groups, 14,821 atomic 3-digit signs, 632 unique base codes) vs. `rongopy` `tablets_simple.json` (14,904 tokens).

---

## 1. Roussel (1908) 1860s Rapa Nui Lexicon Digitization

Hippolyte Roussel compiled his French–Rapa Nui vocabulary during the 1864–1871 Picpus mission, making it the earliest substantial lexicon of Rapa Nui prior to heavy late-19th/20th-century Tahitian lexical drift. We extracted the full dictionary section (`A, — kii, kia.` through `Zinc, — raparapa.`), stripped running headers and French sub-glosses, and applied a strict Polynesian open-syllable phonotactic filter (`(?:[hkmnpgtrv]?[aeiou])+`).

- **Output dataset:** `data/ROUSSEL_1908_LEXICON_EXTRACTED.csv`
- **Coverage:** **3,458** parsed French–Rapa Nui entries; **12,075** filtered Rapa Nui word tokens (**2,499** unique lexical types); **33,257** `(C)V` syllables (**30,749** excluding the causative prefix `haka-`) across **50** unique `(C)V` syllable types.
- **Diachronic Comparison vs. Modern Rapa Nui Chants (`3,262` syllables):**
  - **All Roussel tokens vs. Modern chants:** Pearson $r = 0.7615$, Jensen–Shannon divergence $\text{JSD} = 0.1830$ bits.
  - **Roussel (`no-haka`) vs. Modern chants:** Pearson $r = 0.7500$, $\text{JSD} = 0.1968$ bits.
  - The divergence is driven primarily by genre/register differences between dictionary citation forms (low function-word rate: `te` is only `1.75%` [#23] vs. `6.35%` [#5] in running chants; `he` is `0.68%` [#42] vs. `2.21%` [#18]) and high dictionary frequency of causative `haka-` (`279` entries, pushing `ka` to #1 at `6.49%` and `ha` to #3 at `6.34%`).

| Syllable | Roussel 1908 (All) | Roussel 1908 (No `haka-`) | Modern Rapa Nui Chants |
| :--- | :---: | :---: | :---: |
| `te` | #23 (`1.75%`) | #23 (`1.89%`) | #5 (`6.35%`) |
| `ka` | #1 (`6.49%`) | #12 (`2.94%`) | #3 (`8.03%`) |
| `ki` | #15 (`2.22%`) | #15 (`2.40%`) | #11 (`3.56%`) |
| `pa` | #20 (`1.98%`) | #20 (`2.14%`) | #16 (`2.42%`) |
| `ko` | #17 (`2.15%`) | #17 (`2.32%`) | — (`0.00%`) |
| `ma` | #8 (`3.76%`) | #6 (`4.07%`) | #12 (`3.56%`) |
| `ra` | #6 (`3.78%`) | #4 (`4.09%`) | #13 (`3.10%`) |
| `a` | #2 (`6.38%`) | #1 (`6.90%`) | #1 (`14.96%`) |
| `i` | #4 (`5.38%`) | #2 (`5.82%`) | #2 (`8.68%`) |

### Attestation of Davletshin (2022) Key Lexemes in Roussel (1908)
- **Directly attested in 1860s Roussel:** `ki` (118 entries; `kii` 2), `mea` (56; `meamea` 9: *écarlate, jaunir, arc-en-ciel*), `kai` (49), `ko` (28), `ka` (14), `ariki` (10: *Chef, Maître, Monarque*), `tahi` (10), `ura` (8: *Crevette, Écrevisse*), `pure` (8), `manu` (8), `toki` (2: *Hache, Ardoise*), `honu` (1: *Tortue*), `hetuke` (1: *Hérisson [de mer]*).
- **Absent from Roussel (1908) (relying on Proto-East Polynesian or later Englert 1978):** `pakia` ("seal"), `patuki` ("blenny"), `pakipaki`/`papaki` ("jellyfish / Portuguese man-of-war"), `karakama` ("seaweed/coral"), `raaraa` ("twig"), and `papa` as "genealogy" (in Roussel, `papa` appears in only 3 entries: *Cuisse, Omoplate, Pape*). This empirically supports Davletshin's claim that several proposed cross-readings match reconstructed **Proto-East Polynesian** more closely than 1860s–20th-century Rapa Nui.

---

## 2. Quantitative Corpus Audit of Davletshin (2022)'s Cross-Read Signs

By aligning Davletshin's cited parallel passages (`Hv09:17–53 × Pv10:29–Pv11:1`, `Sb06:12–19`, `Ra04:13–16`, `Ev06:22–23`, `Gv01:1–19`) directly against `CEIPP`, we recover exact Barthel base codes and measure each sign's distribution across **CEIPP (`14,821` atomic signs)** vs. **`rongopy` (`14,904` tokens)**.

| Barthel Code | Davletshin (2022) Sign & Reading | CEIPP Count (Rank / Share) | Tablets | Standalone % | `AA` / `AAA` / `ABAB` | `rongopy` Count (Share) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`001`** | `"*Staff"` — **`ki`** (syllabic) | **770** (#1 / `5.20%`) | 20/26 | `44.2%` | `27` / `1` / `33` | 820 (`5.50%`) |
| **`730`** | `"Blenny"` — **`pa`** (syllabic) | **43** (#75 / `0.29%`) | 13/26 | `60.5%` | `2` / `0` / `3` | 217 (`1.46%`) |
| **`790`** | `"Seal"` — **`pa`** (syllabic allograph) | **7** (#236 / `0.05%`) | 3/26 | `85.7%` | `3` / `2` / `1` | **0 (`0.00%`)** |
| **`380`** | `"Eating Man"` (ligated) — **`ka`** | **156** (#18 / `1.05%`) | 16/26 | `3.8%` | `1` / `0` / `1` | **0 (`0.00%`)** |
| **`381`** | `"Eating Man"` (standalone) — **`ka`** | **87** (#42 / `0.59%`) | 13/26 | `82.8%` | `4` / `1` / `6` | **0 (`0.00%`)** |
| **`011`** | `"Hatched Staff"` — **`MEA RED`** | **109** (#31 / `0.74%`) | 15/26 | `56.0%` | `1` / `0` / `2` | **0 (`0.00%`)** |
| **`010`** | `"?Sprout"` — grammatical marker | **293** (#11 / `1.98%`) | 18/26 | `0.3%` | `3` / `0` / `23` | 744 (`4.99%`) |
| **`280`** | `"Turtle"` — **`TURTLE`** (`honu?`) | **124** (#26 / `0.84%`) | 16/26 | `86.3%` | `2` / `0` / `4` | 236 (`1.58%`) |
| **`076`** | `"Cane"` — **`ko?`** (provisional) | **679** (#2 / `4.58%`) | 10/26 | `10.2%` | `16` / `1` / `9` | 86 (`0.58%`) |
| **`600`** | `"Bird"` — **`ma?`** (provisional) | **344** (#7 / `2.32%`) | 18/26 | `65.4%` | `15` / `2` / `9` | **0 (`0.00%`)** |

### Key Pairwise Co-Occurrence & PMI Tests (`CEIPP`)
| Pair | Davletshin Context | Observed | Expected | Enrichment | PMI (bits) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`380 -> 001`** | Seated figure holding staff (`380.001` list introducer) | **107** | 8.26 | **12.95×** | **+3.75** |
| **`011 -> 010`** | `MEA RED` + `?Sprout` ("abounds" list marker in `Hv09`/`Pv10`) | **14** | 2.20 | **6.37×** | **+2.73** |
| **`790 -> 001`** | `Seal-*Staff` (`pa-ki` in `Hv09:23–26`) | **2** | 0.37 | **5.39×** | **+2.49** |
| **`730 -> 001`** | `Blenny-*Staff` (`pa-ki` in `Pv10:33–36`) | **5** | 2.28 | **2.20×** | **+1.19** |
| **`063 -> 001`** | Adze-type sign + `*Staff` | **8** | 5.24 | **1.53×** | **+0.67** |
| **`381 -> 600`** | `ka-ma?` (`karakama` hapax in `Hv09:46–47`) | **1** | 2.06 | **0.49×** | **-0.99** |
| **`076 -> 001`** | `Cane` (`ko?`) + `*Staff` (`ki`) | **14** | 35.96 | **0.39×** | **-1.31** |

### Four Principal Audit Findings
1. **Critical `rongopy` Sign-Collapse Artifact:** Five core Davletshin signs (**`790`, `380`, `381`, `011`, `600`**) have **literally `0` occurrences** in `rongopy`'s `tablets_simple.json` because its lossy code reduction merges them into parent buckets (`001`, `200`, `400`, `730`), while `076` drops by 87% (`679 → 86`) because the Santiago Staff (`I`) is omitted. Any logosyllabic or phonetic-complement test MUST use `CEIPP` (or Horley 2021), never `tablets_simple.json`.
2. **`001` (`*Staff = ki`) Rank-1 Inflation:** `001` is Rank #1 in `CEIPP` (`5.20%`), more than double `ki`'s share in 1860s Roussel (`2.22%`, #15). However, **`107` of `770` occurrences (`13.9%`)** are locked inside the iconic **`380.001` list-introducer ligature** (`12.95×` expected, PMI `+3.75 bits`), and `001` strongly avoids `076` (`0.39×`, PMI `-1.31 bits`).
3. **Strong Structural Confirmation for `010` and `011.010`:** `010` (`"?Sprout"`) is standalone in only **`0.3%`** (`1/293`) of occurrences—behaving overwhelmingly as a bound suffix/determinative—and `011 -> 010` is enriched **`6.37×`** (`+2.73 bits`), quantitatively supporting Davletshin's grammatical-marker interpretation.
4. **Extreme Sparsity of `pa` (`730`/`790`) and `karakama` (`381->600`):** While `790` genuinely exhibits an `AAAA` quadruplication (`1` hit in `CEIPP`) and substitutes cleanly for `730` in `Hv09:23–26 × Pv10:33–36`, `790` appears only **7 times** corpus-wide (`0.05%`, 3 tablets), and `730 + 790` combined represent just **`0.34%`** of `CEIPP` (vs. `1.98%–2.42%` for `pa` in Rapa Nui). Similarly, `381 -> 600` is a **single hapax** (`0.49×` expected, PMI `-0.99 bits`). Thus, Davletshin's parallel-context logic is structurally sound, but the corpus sample sizes for `pa` and `ka-ra?-ka-ma?` remain too small for standalone statistical confirmation.

---

## 3. Benchmark vs. Public Rongorongo GitHub Repositories

| Repository | Scope & Corpus | Key Strengths | Comparison to `DenC-dev/rongorongo` |
| :--- | :--- | :--- | :--- |
| **`rochal/rongorongo`** (*Structure Without Reading*, 2026) | 26 objects, `CEIPP` + Barthel tracings (`11,216` units) | Best-in-class structural & visual analysis: stroke/shape similarity, photogrammetric hand IDs, automated parallel-passage alignment (`parallel_blocks.csv`), `380.1` list extractor. | **Convergent negative result** on syllabary (`real -3.6738` vs. `reversed -3.6713`). However, Rochala's solver recovers only `25%` at `1k–2k` syllables (`100%` only at `8k+`), whereas our C-accelerated trigram SA solver recovers **`97.8%–99.8%` at `1k–2k` tokens** and **`93.3%–99.5%` under 65% `<UNK>` masking**—a much tighter falsification at true tablet lengths. |
| **`john-agentic-ai-tools/rongorongo-lab`** | `rongopy` (`barthel`) + `CEIPP` policy toggles | Rigorous falsification mindset; explicitly retracts vowel-separability claims after permutation control ($p \approx 0.14$). | Notes `CEIPP` cross-chain noise floor was not yet established; **we already established it on both `rongopy` and `CEIPP`** (`8.8%–18.0%` top-20 agreement, forward vs. reversed $p_t$ tests). |
| **`KubaFracek/rongorongo-decipherment-lab`** | 26 tablets, annotated plates & Python labs | 55 high-scoring parallel passage matches, Mamari crescents, Santiago Staff triads, modular lab structure. | Focuses on passage alignment and structural exploration without our 47-source cryptographic manifest, 1860s Roussel lexicon, or 65%-masked logosyllabic SA controls. |
| **`jgregoriods/rongopy`** | `tablets_simple.json` + `rapanui_chants.txt` | Foundational open-source Python dataset used across the community. | Our audit proves `tablets_simple.json` silently zeroes out 5 core Davletshin signs (`790`, `380`, `381`, `011`, `600`) and omits Santiago Staff (`I`). |
| **`skolachi/rongorongo`** & **`Ecm83/millstone`** | BERT MLM (`7,441` tokens) / cross-script MDL grammar | Useful exploratory MLM / cross-script echo benchmarks (noting $n \le 9$ verbatim echoes). | No positive/negative decipherment controls, no 1860s lexical baseline, no peer-reviewed 2021–2026 primary synthesis. |

**Bottom Line:** `DenC-dev/rongorongo` currently leads public GitHub repositories in **primary-source provenance & cryptographic curation (47 verified sources, including 2021–2024 peer-reviewed breakthroughs and 1860s Roussel)**, **statistical falsification sensitivity at realistic tablet lengths (`n=1,000–2,000`, including 65% `<UNK>` logosyllabic controls)**, and **quantitative auditing of Davletshin (2022) & Tier C preprints**. The main capability where `rochal/rongorongo` is currently ahead is **image-based stroke/allograph clustering and automated corpus-wide parallel-passage alignment**.
