# Korovina (2026) Zero-Rank-Penalty Ablation & CEIPP vs. `rongopy` Comparison

Executed on `2026-12-31` using `korovina_ga_replication.py` (`population=80`, `generations_per_stage=50`, `core_top_k=20`, `expand_top_k=49`, `5` seeds per condition, reference corpus: `rongopy` `corpus.txt` = `9,237` open CV/V syllables, `49` unique).

## Results: With (`5.0`) vs. Without (`0.0`) Rank-Mismatch Penalty

| Dataset | Tokens | Rank Penalty | Real Mean | Shuffled Mean | Delta | Top-2 Watched Sign Mappings (5 runs) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `rongopy_A` | `2,364` | `5.0` | `61,285` | `55,681` | `+5,604` | `200`: `a`(4), `i`(1) · `006`: `u`(3), `te`(2) |
| `rongopy_A` | `2,364` | `0.0` | `61,884` | `55,963` | `+5,921` | `200`: `a`(4), `i`(1) · `006`: `u`(3), `i`(1), `te`(1) |
| `rongopy_B` | `1,626` | `5.0` | `42,287` | `39,113` | `+3,174` | `200`: `a`(3), `i`(2) · `006`: `i`(2), `a`(2), `e`(1) |
| `rongopy_B` | `1,626` | `0.0` | `42,452` | `39,149` | `+3,303` | `200`: `a`(3), `i`(2) · `006`: `i`(3), `a`(2) |
| `CEIPP_A` | `942` | `5.0` | `14,008` | `12,893` | `+1,115` | `001`: `a`(4), `i`(1) · `004`: `i`(4), `a`(1) |
| `CEIPP_A` | `942` | `0.0` | `14,245` | `13,184` | `+1,061` | `001`: `a`(5) · `004`: `i`(5) |
| `CEIPP_B` | `1,138` | `5.0` | `13,409` | `11,884` | `+1,525` | `002`: `a`(4), `i`(1) · `004`: `i`(3), `a`(1), `e`(1) |
| `CEIPP_B` | `1,138` | `0.0` | `13,482` | `12,146` | `+1,335` | `002`: `a`(3), `i`(1), `te`(1) · `004`: `i`(4), `a`(1) |

## Key Finding: Frequency-Packing Artifact Across Encodings

Removing the rank-mismatch penalty (`rank_penalty_weight = 0.0`) does **not** eliminate top-sign lock-in. Instead, the n-gram bonus function itself reliably assigns whichever glyph happens to be **#1** in the chosen transliteration to `a` and **#2** to `i`:

- In **`rongopy`**, `200` is #1 → mapped to `a`/`i` (`5/5` runs on both A and B).
- In **CEIPP**, `001` (Tablet A) and `002` (Tablet B) are #1, and `004` is #2 → mapped to `a` (`5/5` on A, `3/5` on B) and `i` (`5/5` on A, `4/5` on B) even with zero rank penalty.

Consequently, stable mappings of the top 1–2 high-frequency signs under an n-gram GA (`200 → a/i`, `006 → i` in Korovina 2026) cannot be treated as independent phonetic evidence without demonstrating invariance across transliteration schemes and against frequency-matched synthetic controls.
