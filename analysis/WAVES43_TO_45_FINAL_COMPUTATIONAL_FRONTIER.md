# Waves 43–45: Final Computational Frontier — Parallel Variant-Spelling Diffs, Compound-Block Word Grammar & Staff `I` Proper-Name Forensics

**Date:** 2026-12-31  
**Script:** `waves_43_to_45_final_computational_frontier.py`  
**Data:** `data/WAVE43_VARIANT_SPELLING_DIFFS.csv` · `data/WAVE44_COMPOUND_WORD_LEVEL_GRAMMAR.csv` · `data/WAVE45_STAFF_PROPER_NAME_FORENSICS.csv`

## Executive Summary

Waves 43–45 complete the remaining computational frontiers identified after Wave 42:

1. **Wave 43 (`H–P–Q` Automated Variant-Spelling Diff):** Across the `H–P–Q` parallel text in Horley's (2021) 126-sign encoding, scribes produce `195` `1-to-1` substitutions (`103` types) and `70` `1-to-2` substitutions (`57` types). Only **`3/70` (`4.3%`)** of `1-to-2` substitutions replace a pictorial sign with two geometric signs—refuting widespread phonetic-complement respelling in `H–P–Q` and showing instead that scribal variation consists primarily of **residual unmerged allographs** (`21↔2a` `14×`, `10↔62` `8×`, `10↔6` `8×`, `1↔11` `6×`, `280↔290` `5×`, `700↔711` `4×`) and **visual compound splits** (`670↔270+678` `3×`, `208↔256+256` `2×`, `260↔10+430` `2×`).
2. **Wave 44 (Compound-Block `[HEAD.SUFFIX]` Word-Level Grammar):** Treating each fused compound block as a single word (`N = 8,658`, `V = 1,542`) yields a 1,000-token type-token ratio (**`TTR@1,000 = 0.374`**) that **matches archaic Rapa Nui *kaikai* chants at the word level (`TTR@1,000 = 0.373`)**—nearly `4×` higher than atomic signs (`0.096`). However, whereas spoken *kaikai* words are strongly asymmetric (`H2_fwd − H2_bwd = +0.745` bits) due to preposed particles (`te, e, a, ka, i, ko, o, he`), Rongorongo compound blocks remain symmetric (`H2_fwd = 3.792` vs `H2_bwd = 3.804`, `d = -0.012`) and are headed by standalone content/mixed blocks (`1, 2, 600, 4, 700, 40, 2a, 430`).
3. **Wave 45 (Staff `I` & Honolulu `T` Proper-Name Forensics vs. 19th-c. *Ariki* King Lists):** Staff `I` contains **`512` `076`-delimited entries** (`90.4%` unique, `463/512`) with a mean length of **`2.27` glyph groups/entry**—matching the exact mean word length of Thomson's (1891) historical Rapa Nui *Ariki* king list (`2.27` words/name across `55` kings). Yet exact end-to-start patronymic chaining (`A son of B`) occurs in only **`4/511` (`0.78%`)** of adjacent entries (adjacent sign overlap `z = +1.96`), and Staff `I` is `9.3×` longer than the royal king list with only `41/512` (`8.0%`) carrying the locked `530 / 020-010 / 010-079` titles—identifying Staff `I` as a **large roster/inventory of ~500 distinct individual entries** (with a ~8% titled subset) rather than a strict patronymic royal genealogy.

## Wave 43: `H–P–Q` Variant-Spelling Diff (Horley 2021 Encoding)
- **Alignment ratios:** `H vs P = 0.667`, `H vs Q = 0.497`, `P vs Q = 0.515`.
- **Top residual `1-to-1` allographs (still unmerged in Horley 2021):** `21 ↔ 2a` (`14×`), `10 ↔ 62` (`8×`), `10 ↔ 6` (`8×`), `1 ↔ 11` (`6×`), `2 ↔ 2a` (`5×`), `280 ↔ 290` (`5×`), `2 ↔ 21` (`5×`), `6 ↔ 61` (`4×`), `72 ↔ 75` (`4×`), `700 ↔ 711` (`4×`).
- **Top `1-to-2` compound decompositions:** `670 ↔ 270 + 678` (`3×`), `208 ↔ 256 + 256` (`2×`), `1 ↔ 226 + 11` (`2×`), `260 ↔ 10 + 430` (`2×`), `21 ↔ 430 + 2` (`2×`), `256 ↔ 200 + 6` (`1×`), `2a ↔ 2 + 10` (`1×`). Only `3/70` (`4.3%`) are `Pictorial → 2 Geometric`.

## Wave 44: Word-Level Typology Comparison

| Corpus | Tokens (`N`) | Types (`V`) | Hapax / `V` | `TTR@1,000` | `H1` (bits) | `H2_fwd` | `H2_bwd` | `H2_fwd − H2_bwd` | Zipf Slope (Top 50) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `RR_Horley_CompoundBlocks` | 8,658 | 1,542 | 59.0% | **0.374** | 8.466 | 3.792 | 3.804 | `-0.012` | -0.581 |
| `RR_Horley_AtomicSigns` | 13,395 | 126 | 0.8% | 0.096 | 5.953 | 4.918 | 4.916 | `+0.002` | -0.728 |
| `OldRN_Kaikai_Words` | 2,502 | 570 | 33.5% | **0.373** | 7.694 | 2.760 | 2.015 | `+0.745` | -0.849 |

## Wave 45: Staff `I` & Honolulu `T` Roster Forensics
- **Staff `I`:** `512` `076`-delimited entries (`mean = 2.27` groups, `median = 2.0`, `max = 7`), `463/512` (`90.4%`) unique, `41` (`8.0%`) title-marked (`530 / 020-010 / 010-079`, `mean = 2.51` groups), exact patronymic chain `4/511` (`0.78%`), adjacent entry sign overlap `49/511` (`9.6%`) vs. permutation null `38.6 ± 5.3` (`z = +1.96`).
- **Honolulu `T`:** `28` `076`-delimited entries (`mean = 2.79` groups).
- **Historical *Ariki* King List (Thomson 1891, `n = 55`):** `mean = 2.27` words/name, `40.0%` carrying explicit title/particle prefixes (`te, ko, tuhunga, puna, ariki, tiki`).
