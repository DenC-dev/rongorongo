# Wave 16 — Proper-Name & Entry-Head Forensics on `076`-Delimited Stanzas (Santiago Staff `I` & Honolulu `T`)

**Repository:** `DenC-dev/rongorongo`  
**Corpus:** Wave 15 Canonical Allograph Corpus (`534` closed `076`-delimited stanzas on Staff `I`; `31` on Honolulu `T`; `468` Staff `I` stanzas with `len >= 2`)  
**Data Outputs:**
- `data/WAVE16_STAFF_CHAINING_TESTS.csv` (5 permutation-controlled chaining tests across `520` adjacent same-line stanza pairs)
- `data/WAVE16_POST076_RARE_ENTRY_HEADS.csv` (`79` rare post-`076` entry heads with morphology and Narrative cross-attestation)

---

## 1. Slot-by-Slot Lexical Diversity & Entropy (Entry Head vs. Closing Tail)

Segmenting Staff `I` on every `076` stanza boundary reveals a statistically significant **asymmetric entry structure**: open, high-entropy entry heads tapering into lower-entropy formulaic closing tails (`090`, `430`, `700` + `076`).

| Stanza Slot (Staff `I`, `len >= 2`) | Tokens | Unique Types | TTR | Hapax Rate | Entropy $H_1$ | Top 3 Canonical Forms |
|---|---:|---:|---:|---:|---:|---|
| **Slot 1 (Raw Entry Head)** | 468 | 167 | 35.7% | 20.3% | **6.597 bits** | `071` (30), `011` (19), `070` (18) |
| **Slot 1 (Content Head, excl. `071/070`)** | 468 | **182** | **38.9%** | **23.3%** | **6.791 bits** | `600` (23), `011` (19), `532` (17) |
| **Medial Slots (`2..N-1`)** | 637 | 233 | 36.6% | 22.8% | 6.608 bits | `999` (86), `600` (37), `090` (34) |
| **Final Tail (Stem on `076`)** | 468 | **155** | **33.1%** | **18.6%** | **6.228 bits** | **`090` (60), `430` (25), `700` (21)** |

- **Within-Stanza Shuffle Control (`500` permutations):** $\Delta H = H_{\text{head}} - H_{\text{tail}} =$ **`+0.369 bits`** vs. `-0.004` null (**`p = 0.0040`**).
- **Compact Triad Preference:** `46.3%` of Staff `I` stanzas have exactly `3` groups (median = `3.0` groups; Honolulu `T` median = `2.0`).

---

## 2. Canonical Genealogy Chaining Test (Butinov–Knorozov Falsification)

Testing `520` adjacent same-line stanza pairs on Staff `I` against `1,000` within-line stanza-order permutations—even after Wave 15 allograph merging—**falsifies every form of stanza-to-stanza genealogical chaining**:

| Chaining Hypothesis | Observed (`n = 520`) | Rate | Null Mean | $z$-Score | $p$-Value | Verdict |
|---|---:|---:|---:|---:|---:|---|
| **Butinov–Knorozov `A→B, B→C`** (`Tail[k] == Head[k+1]`) | 9 | 1.7% | 7.1 | +0.75 | 0.2727 | **FALSIFIED (chance)** |
| **Reverse Chaining** (`Head[k] == Tail[k+1]`) | 7 | 1.3% | 7.2 | -0.07 | 0.5884 | **FALSIFIED (chance)** |
| **Identical Entry-Head Run** (`Head[k] == Head[k+1]`) | 8 | 1.5% | 12.1 | -1.28 | 0.9381 | **FALSIFIED (repelled)** |
| **Identical Closing-Tail Run** (`Tail[k] == Tail[k+1]`) | 14 | 2.7% | 17.2 | -0.88 | 0.8551 | **FALSIFIED (chance)** |
| **Any Non-Boilerplate Overlap** (`Stanza[k] ∩ [k+1]`) | 67 | 12.9% | 60.6 | +0.96 | 0.1838 | **FALSIFIED (chance)** |

Honolulu `T` (`22` adjacent pairs) shows **`0`** `Tail→Head` chains and **`0`** `Head→Head` repeats, confirming that each `076`-delimited stanza is an **independent, non-chained entry**.

---

## 3. Morphology & Cross-Tablet Attestation of the `79` Rare Post-`076` Entry Heads

Extracting every post-`076` entry head across `I` and `T` containing a rare sign (`corpus_freq < 10`, `n = 79`):

- **Cross-genre overlap:** **`58.2%` (`46 / 79`)** also appear in the standard Narrative tablets (`A–S`), while **`41.8%` (`33 / 79`)** are exclusive to Staff `I` / Honolulu `T`.
- **Iconic dominance:** Rare entry heads are overwhelmingly rare pictographs (`100–199` / `800+`: `31 / 79 = 39.2%`), anthropomorph/bird-man icons (`200–699`: `30 / 79 = 38.0%`), and marine animals (`700–799`: `8 / 79 = 10.1%`), with almost zero simple geometric signs (`4 / 79 = 5.1%`).
- **Overall Staff `I` morphology:** Compound ligatures are nearly twice as common in Entry Heads (`15.0%`) as in Closing Tails (`8.5%`), whereas anthropomorph/bird icons concentrate in the Closing Tail (`39.5%`, driven by `430`).

**Synthesis:** The Santiago Staff (`I`) and Honolulu fragment (`T`) are **independent-entry itemized catalogs or ritual rosters** (`[High-Entropy Iconic/Pictographic Entry Head] — [Medial/999] — [Fixed Closing Formula 090/430/700 + 076]`), not a linked father-to-son genealogy.
