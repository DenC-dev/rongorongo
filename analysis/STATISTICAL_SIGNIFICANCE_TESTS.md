# Statistical Significance Tests on Verified Rongorongo Corpora

Executed on `2026-12-31` across verified local snapshots of `jgregoriods/rongopy` (`tablets_simple.json`, `corpus.txt`), CEIPP 26-object numerical transliterations (`kohaumotu.org`), and Grey (1854) Māori comparative text (`kongamahingaang00greygoog_djvu.txt`, phonotactically mapped `wh→h`, `w→v`, `ng→g`, length-matched to `9,237` syllables).

---

## Test 1: Bigram Mutual Information Permutation Test ($N = 500$ Shuffles)

Tests whether observed bigram mutual information $I(X_{t-1}; X_t) = H_1 - H_2$ exceeds a frequency-preserving token-shuffled null distribution (one-sided empirical $p$-value, floor $p = 1/501 = 0.0020$).

| Corpus / Object | $n$ | Unique $V$ | $H_1$ (bits) | $H_2$ (bits) | Obs. MI | Null MI | Excess MI | $z$-score | Empirical $p$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Rapa Nui chant (syllables) | `1,500` | `47` | `4.971` | `3.882` | `1.089` | `0.760` | `+0.328` | `+18.85` | `0.0020` |
| Māori Grey 1854 (syllables) | `1,500` | `46` | `4.888` | `3.551` | `1.337` | `0.720` | `+0.617` | `+32.87` | `0.0020` |
| `rongopy` Tablet A | `2,364` | `116` | `5.335` | `3.758` | `1.577` | `1.006` | `+0.571` | `+39.08` | `0.0020` |
| `rongopy` Tablet B | `1,626` | `104` | `5.343` | `3.689` | `1.655` | `1.277` | `+0.377` | `+19.57` | `0.0020` |
| `rongopy` Tablet C | `1,200` | `87` | `5.089` | `3.303` | `1.786` | `1.221` | `+0.565` | `+27.64` | `0.0020` |
| `CEIPP` Tablet A | `942` | `218` | `6.563` | `2.730` | `3.833` | `3.568` | `+0.265` | `+11.81` | `0.0020` |
| `CEIPP` Tablet B | `1,138` | `212` | `6.724` | `2.905` | `3.819` | `3.507` | `+0.312` | `+19.55` | `0.0020` |
| `CEIPP` Tablet C | `867` | `174` | `6.217` | `2.613` | `3.605` | `3.058` | `+0.546` | `+23.05` | `0.0020` |
| `CEIPP` Text I (Staff) | `2,048` | `258` | `5.773` | `3.508` | `2.264` | `2.128` | `+0.136` | `+5.75` | `0.0020` |

**Result:** Strong, statistically significant sequential structure ($p = 0.0020$) holds across every tablet and both encoding layers (`rongopy` and `CEIPP`), ruling out memoryless/i.i.d. sign generation.

---

## Test 2: Santiago Staff (`CEIPP` Text I) Divider `076` Boundary Enrichment & Bootstrap

Addresses open items in `analysis/SANTIAGO_STAFF_REPLICATION.md` using `CEIPP` Text I (`2,048` bare 3-digit tokens; `560` occurrences of divider `076`; `533` non-empty stanzas; mean stanza length `2.79` tokens).

- **Stanza-level bootstrap ($B = 1,000$):** Internal sign-repetition rate = **`8.1%`** (95% CI: **`[6.0%, 10.7%]`**).
- **Positional entropy permutation test ($N = 1,000$ shuffles preserving stanza lengths):**
  - **Stanza-final entropy:** `6.174` bits vs. null `6.520` bits (**$z = -4.91$, $p = 0.0010$**) — highly significant right-edge constraint.
  - **Stanza-initial entropy:** `6.403` bits vs. null `6.517` bits ($z = -1.65$, $p = 0.0569$) — borderline left-edge constraint.

### Single-Sign Boundary Enrichment (One-Sided Fisher's Exact Test)

| Position | Sign | Boundary Count / `533` | Total in Text I | Odds Ratio | Fisher $p$-value |
| --- | --- | ---: | ---: | ---: | ---: |
| Stanza-initial | `011` | `28` (`5.3%`) | `34` | `8.77` | `2.41e-08` |
| Stanza-initial | `530` | `21` (`3.9%`) | `25` | `9.75` | `8.39e-07` |
| Stanza-initial | `070` | `19` (`3.6%`) | `31` | `2.90` | `3.11e-03` |
| Stanza-initial | `071` | `45` (`8.4%`) | `93` | `1.74` | `6.90e-03` |
| Stanza-final | `090` | `70` (`13.1%`) | `109` | `3.55` | `3.53e-10` |
| Stanza-final | `604` | `16` (`3.0%`) | `16` | `inf` (`100%` final) | `6.34e-08` |
| Stanza-final | `430` | `30` (`5.6%`) | `42` | `4.69` | `2.07e-06` |
| Stanza-final | `606` | `13` (`2.4%`) | `15` | `11.91` | `6.91e-05` |

**Result:** Divider `076` exhibits strong directional asymmetry: signs `090`, `604` (`16/16`), `430`, and `606` are heavily concentrated immediately *before* `076`, while `011` and `530` are concentrated immediately *after* `076`.

---

## Test 3: Korovina (2026) GA Significance, Reversed-Sequence & Māori Controls

Evaluated per `analysis/KOROVINA_REPLICATION.md` (`rank_penalty_weight = 0.0`, `population = 70`, `generations = 40`/stage, `6` paired seeds per condition).

### 3A. Positive Control (Held-Out Rapa Nui 1-to-1 Cipher, $n = 1,000$, 85/15 Train/Test Split)
- Mean sign accuracy: **`13.4%`** · Mean token coverage: **`25.1%`** · Top-20 cross-chain agreement: **`25.0%`**.
- **Interpretation boundary:** Per `analysis/KOROVINA_REPLICATION.md`, because this lightweight zero-rank-penalty GA recovers only `25.1%` coverage on a known held-out Rapa Nui cipher, low Rongorongo recovery alone cannot falsify the syllabic hypothesis without a stronger optimizer (e.g., simulated annealing + full trigram LM on a larger Rapa Nui corpus).

### 3B. Rongorongo GA vs. Shuffled, Reversed & Māori Controls (6 Paired Seeds)

| Condition | Real Mean | Shuffled Mean | Cohen's $d$ (vs. Shuf) | Paired $t$ $p$ | Wilcoxon $p$ | Reversed Mean | Diff (Real−Rev) | Rev $t$ $p$ | Top-20 Agree |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rongopy` A vs. Rapa Nui | `60,659` | `55,131` | `3.87` | `2.2e-04` | `0.0156` | `60,235` | `+424` | `0.442` | `25.0%` |
| `rongopy` A vs. Māori | `56,709` | `51,207` | `2.57` | `1.5e-03` | `0.0156` | `56,667` | `+42` | `0.883` | `16.3%` |
| `rongopy` B vs. Rapa Nui | `41,555` | `38,910` | `3.51` | `3.5e-04` | `0.0156` | `40,897` | `+658` | `0.139` | `33.3%` |
| `rongopy` B vs. Māori | `40,389` | `37,819` | `3.92` | `2.1e-04` | `0.0156` | `40,825` | `-436` | `0.172` | `23.0%` |
| `CEIPP` A vs. Rapa Nui | `14,016` | `12,883` | `2.23` | `2.8e-03` | `0.0156` | `13,633` | `+383` | `0.061` | `38.0%` |
| `CEIPP` B vs. Rapa Nui | `13,077` | `12,077` | `2.08` | `3.8e-03` | `0.0156` | `13,414` | `-337` | `0.014` | `16.7%` |

**Key Takeaways:**
1. **Real vs. Shuffled:** Strongly significant across all 6 conditions ($d = 2.08\text{–}3.92$, $p \le 0.0038$), reflecting non-random sequential structure (consistent with Test 1).
2. **Real vs. Reversed (Directionality Null):** None of the Rongorongo tablets significantly outperform their own **reversed** sequences ($p = 0.061\text{–}0.883$; `CEIPP B` actually scores higher reversed, $p = 0.014$). This indicates the GA is fitting undirected bigram co-occurrence density rather than directional Rapa Nui syntax/phonotactics.
3. **Māori Control:** `rongopy B` shows an even larger effect size against Māori ($d = 3.92$) than against Rapa Nui ($d = 3.51$), confirming that GA score elevation over shuffled controls is not specific to Rapa Nui.
