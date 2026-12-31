# Structural & Lexical Comparison: Honolulu Fragment (`T`) vs. Santiago Staff (`I`)

**Verdict:** After filtering out damaged-glyph (`000`) placeholders, **Honolulu Fragment (`T`)** is confirmed as an **independent companion text in the exact same `076`-delimited list/stanza genre as the Santiago Staff (`I`)**. Even with `076` completely removed, `I` is `T`'s **#1 closest lexical match in the entire 23-tablet CEIPP corpus** (`unigram cosine = 0.5919`; `bigram cosine = 0.0821`, nearly `2×` the runner-up; `12` shared verbatim trigrams vs. `0–1` on every other tablet). Both objects share an almost identical `3.4`-sign stanza architecture and a statistically significant **stanza-closing (`Tail` before `076`) grammar** (`cos = 0.5759` vs. `0.3895` null, `p = 0.0100`), while sharing **0 exact multi-sign stanzas**—proving `T` is a distinct catalog/list text rather than a duplicate fragment of `I`.

---

## 1. Identical `076` Attachment & Stanza Architecture

| Structural Metric | Honolulu Fragment (`T`) | Santiago Staff (`I`) | Other 21 Tablets |
| :--- | :---: | :---: | :---: |
| **`076` Suffix Rate** | **`84.4%`** (`27/32`) | **`85.3%`** (`481/564`) | `86.7%` (`72/83`) |
| **`076` Standalone Rate** | **`12.5%`** (`4/32`) | **`10.8%`** (`61/564`) | `4.8%` (`4/83`) |
| **`076` Prefix Rate** | `3.1%` (`1/32`) | `2.0%` (`11/564`) | `7.2%` (`6/83`) |
| **Clean `076`-Delimited Stanzas** | `33` | `550` | — |
| **Mean Stanza Length (excl. `000`)** | **`3.45` signs** (`sd = 2.19`) | **`3.40` signs** (`sd = 1.57`) | — |
| **Median / Max Stanza Length** | **`3` / `10`** | **`3` / `11`** | — |
| **Stanza Uniqueness (TTR)** | **`1.000`** (`100%` unique) | **`0.956`** | — |
| **Adjacent-Stanza Sign Overlap** | **`18.75%`** | **`19.13%`** | — |
| **Linear Genealogy Chaining (`Tail[i] == Head[i+1]`)** | **`0.00%`** | **`1.28%`** | — |

### Key Observation
The quantitative match between `T` and `I` is striking: mean stanza length (`3.45` vs. `3.40`), median (`3` vs. `3`), `076` suffix vs. standalone split (`84.4%/12.5%` vs. `85.3%/10.8%`), and adjacent-stanza overlap (`18.75%` vs. `19.13%`) are nearly indistinguishable. Like `I`, `T` shows **`0.0%` linear father→son chaining**, reinforcing that the `076`-list genre is **not** a linear `A→B, B→C` genealogy.

---

## 2. Corpus-Wide Lexical Similarity (Excluding `000` Damaged Placeholders)

To prevent the shared `076` delimiter from inflating similarity, we ranked all tablets (`n >= 100` clean signs) by **unigram and bigram cosine similarity to `T` with both `000` and `076` excluded**:

| Rank | Tablet | Clean Signs (`n`) | Unigram Cos (excl. `076`) | Unigram Cos (incl. `076`) | Bigram Cos (excl. `076`) | Bigram Cos (incl. `076`) | Verbatim Shared 3-grams |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **I** (Santiago Staff) | `2,433` | **`0.5919`** | **`0.9146`** | **`0.0821`** | **`0.3440`** | **`12`** |
| 2 | **H** (Great Santiago) | `1,600` | `0.5130` | `0.2895` | `0.0314` | `0.0338` | `0` |
| 3 | **S** (Great Washington) | `769` | `0.4921` | `0.2667` | `0.0429` | `0.0407` | `1` |
| 4 | **P** (Large St. Petersburg) | `1,565` | `0.4626` | `0.2557` | `0.0289` | `0.0233` | `0` |
| 5 | **B** (Aruku Kurenga) | `1,297` | `0.4462` | `0.2644` | `0.0408` | `0.0565` | `0` |
| 6 | **Q** (Small St. Petersburg B) | `902` | `0.4370` | `0.2698` | `0.0253` | `0.0347` | `0` |
| 7 | **A** (Tahua) | `1,683` | `0.4149` | `0.2039` | `0.0135` | `0.0098` | `0` |

*Note on data hygiene:* Including CEIPP's `'000'` damaged-glyph placeholder creates a spurious similarity artifact between damaged fragments (`O`, `S`, `D`, `R`, `N`); filtering `'000'` cleanly isolates true lexical affinity and places **Santiago Staff (`I`) #1 on every metric**.

---

## 3. Stanza-Boundary (`Head` & `Tail`) Slot Alignment

Testing whether `T` and `I` share the same stanza-opening (`Head` = first clean sign after `076`) or stanza-closing (`Tail` = last clean sign before `076`) vocabulary against `500` within-stanza order-shuffle permutations:

| Boundary Slot | `cos(T, I)` | Shuffled-Order Null | `p`-value | Top Signs in `T` | Top Signs in `I` |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Head (after `076`)** | `0.3977` | `0.3942` | `0.4451` | `126` (3), `530` (3), `055` (3), `070` (2) | `071` (43), `011` (27), `006` (23), `070` (19), `530` (17) |
| **Tail (before `076`)** | **`0.5759`** | `0.3895` | **`0.0100`** | **`090`** (3), `069` (2), **`430`** (2) | **`090`** (69), **`430`** (30), `700` (25), `071` (22) |

### Interpretation
- **Constrained Closing Slot (`Tail` before `+076`, `p = 0.0100`):** Both `T` and `I` converge on the exact same top pre-`076` closing stems—led by **`090`** (#1 on both) and **`430`** (#2 on `I`, tied #2 on `T`). This confirms that the `076`-list genre enforces a specific grammatical/formulaic closing slot before the `076` marker.
- **Open Content Slot (`Head` after `076`, `p = 0.4451`) & `0` Exact Shared Stanzas:** While `T` shares `12` verbatim clean trigrams with `I` (vs. `0–1` with every other tablet), it shares **0 exact multi-sign stanzas** with `I`. Thus `T` is **not** a missing piece or copy of the Santiago Staff, but a second, independent surviving specimen of Rapa Nui's `076`-delimited catalog/list genre.

- **Data artifact:** `data/STAFF_HONOLULU_T_COMPARISON.csv`
