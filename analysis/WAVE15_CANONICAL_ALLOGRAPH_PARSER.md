# Wave 15 — Canonical Allograph-Merged Corpus & 89.7%-Coverage Syntactic Parser

**Repository:** `DenC-dev/rongorongo`  
**Corpus:** Full clean CEIPP transcription (`283` lines across `23` tablets; `10,668` clean glyph groups; `14,428` clean atomic signs, excluding `000`)  
**Data Outputs:**
- `data/WAVE15_CANONICAL_ALLOGRAPH_CLUSTERS.csv` (`22` empirically merged allograph clusters collapsing `54 → 22` signs)
- `data/WAVE15_CANONICAL_CROSSFAMILY_FORMULAS.csv` (pan-corpus 2-, 3-, and 4-group formulas across `>= 3` independent tablet families)
- `data/WAVE15_CANONICAL_CLAUSE_SYNTAX.csv` (within-line permutation-verified clause transition rules at `89.7%` coverage)

---

## 1. Empirical Allograph Equivalence Graph (`54 → 22` Canonical Signs)

Using only strict 1-to-1 parallel-passage substitutions (`H–P–Q` and `G–K` from Wave 14)—and strictly excluding verified bound grammatical suffixes (`076, 010, 003, 064, 074, 052`)—Union-Find clustering builds **`22` canonical allograph clusters** collapsing `54` signs into `22` canonical representatives (`-32` sign types).

### Major Canonical Allograph Clusters

| Canonical Sign | Merged Members | Total Tokens | Parallel Hits | Evidence Basis |
|---|---|---:|---:|---|
| **`200`** | `200 \| 300 \| 205 \| 301 \| 305` | 574 | 4 | Graphic & head allograph swaps |
| **`002`** | `002 \| 021` | 534 | 3 | Recurring parallel root swap |
| **`600`** | `600 \| 400 \| 606 \| 405` | 483 | 6 | Bird / bird-man parallel swaps |
| **`700`** | `700 \| 710 \| 702` | 329 | 2 | Graphic fish-series allographs |
| **`090`** | `090 \| 091` | 237 | 2 | Graphic allograph swap |
| **`430`** | `430 \| 631 \| 431` | 225 | 5 | Bird / bird-man & graphic swaps |
| **`008`** | `008 \| 081` | 207 | 2 | Recurring parallel root swap |
| **`040`** | `040 \| 041` | 205 | 1 | Verified crescent orientation allograph |
| **`095`** | `095 \| 093 \| 099` | 192 | 2 | Graphic allograph swap |
| **`280`** | `280 \| 290` | 180 | 3 | Graphic allograph swap |
| **`034`** | `034 \| 045 \| 046` | 140 | 4 | Graphic & recurring root swaps |

---

## 2. Corpus Compression, Entropy Shift & Parallel-Passage Alignment Gain

Merging these `22` verified scribal clusters removes spelling noise while preserving sequential structure:

| Metric | Raw Clean Corpus | Canonical Allograph Corpus | Delta |
|---|---:|---:|---:|
| Unique atomic signs | `631` | **`599`** | `-32` (`-5.1%`) |
| Unique glyph groups | `2,191` | **`2,054`** | `-137` (`-6.3%`) |
| Unigram entropy $H_1$ | `7.2549` bits | **`6.9605` bits** | `-0.2943` bits |
| Conditional entropy $H_{2\|1}$ | `4.8786` bits | **`4.8992` bits** | `+0.0205` bits (invariant) |

### Parallel-Passage Exact Group Identity (Raw vs. Canonical)

| Parallel Pair | Raw Exact Identity | Canonical Exact Identity | Gain |
|---|---:|---:|---:|
| **`H–P`** | `55.8%` (`406/728`, 19 blocks) | **`61.1%`** (`513/840`, 20 blocks) | **`+5.3 pp`** |
| **`H–Q`** | `61.8%` (`298/482`, 19 blocks) | **`67.4%`** (`360/534`, 20 blocks) | **`+5.6 pp`** |
| **`P–Q`** | `57.2%` (`179/313`, 12 blocks) | **`57.0%`** (`278/488`, 15 blocks) | `+3` new blocks (`+99` matches) |
| **`G–K`** | `61.3%` (`84/137`, 3 blocks) | **`63.5%`** (`87/137`, 3 blocks) | **`+2.2 pp`** |

---

## 3. Hidden Pan-Corpus Formulas Unlocked (`>= 3` Independent Families)

Grouping related tablets into independent families (`H–P–Q` = 1 family, `G–K` = 1 family, `I–T` = 1 family) and comparing raw vs. canonical n-grams:

- **2-group pan-corpus formulas:** `127` → **`167`** (**`+49` newly unlocked cross-family formulas**).
- **3-group pan-corpus formulas:** `10` → **`13`** (**`+3` newly unlocked**):
  - **`070 - 090 - 090`** across **`C` (Mamari), `H` (Great Santiago), and `T` (Honolulu)** — bridging Narrative, Calendar-bearing, and Staff-genre tablets.
  - **`040 - 040 - 040`** across `C, H, R` (`12×`).
  - **`280 - 001 - 280`** across `C, E, N` (`4×`).
- **4-group pan-corpus formulas:** `3` invariant pan-corpus formulas (`004 - 522 - 700.600 - 059`, `004 - 522 - 700 - 600`, `522 - 700 - 600 - 059`) spanning `B, E, G, H, K, M, R`.

---

## 4. 89.7%-Coverage Syntactic Parse & Within-Line Clause Rules

Combining Wave 12 (`50` anchors), Wave 14 (`126` high-confidence signs, including new bound suffixes `711` and `077`), and Wave 15 canonical allographs classifies **`9,569 / 10,668` (`89.7%`)** of all clean glyph groups into explicit syntactic slots (leaving only `1,099` / `10.3%` in the unclassified rare tail).

### Permutation-Verified Clause Transitions (`300` Within-Line Shuffles)

| From Slot | To Slot | Observed | Null Exp. | O/E Ratio | $z$-Score | Structural Interpretation |
|---|---|---:|---:|---:|---:|---|
| `SUF_076_ANIM` | `SUF_076_ANIM` | 51 | 186.3 | **0.27×** | **-14.30** | **Strict boundary delimiter** (`076` strongly repels consecutive `076`) |
| `STAFF_CATALOG` | `SUF_076_ANIM` | 136 | 69.8 | **1.95×** | **+9.97** | Catalog tail stems (`090`, `430`) close into `076` |
| `SUF_010_INAN` | `SUF_010_INAN` | 25 | 6.1 | **4.13×** | **+7.87** | Inanimate `010` chains in parallel litany runs |
| `SUF_RITUAL` | `SUF_RITUAL` | 139 | 82.5 | **1.69×** | **+7.73** | Ritual suffixes (`003, 064, 074, 052`) chain in parallel runs |
| `SUF_076_ANIM` | `STAFF_OPENER_071` | 33 | 14.6 | **2.26×** | **+6.32** | `076` stanza boundary opens directly into `071` |
| `HEAD_MOD_COMPOUND` | `HEAD_MOD_COMPOUND` | 392 | 317.5 | **1.23×** | **+5.57** | Compound phrases cluster in parallel sequences |
| `SUF_076_ANIM` | `PART_070` | 24 | 10.1 | **2.39×** | **+5.55** | `076` boundary opens directly into topic/animate particle `070` |
| **`SUF_076_ANIM`** | **`UNCLASSIFIED_RARE`** | **116** | **80.4** | **1.44×** | **+5.17** | **Proper-name / unique-item slot immediately after `076` boundary** |
| `CLASSIFIED_ANIM_ICON` | `SUF_076_ANIM` | 147 | 105.8 | **1.39×** | **+5.12** | Animate icons precede `076` boundary |
| `SUF_RITUAL` | `FREE_ROOT` | 30 | 56.8 | **0.53×** | **-4.21** | Ritual-suffixed clauses repel bare free roots |

**Headline Linguistic Discovery (`SUF_076_ANIM -> UNCLASSIFIED_RARE`, `O/E = 1.44×, z = +5.17`):** Rare/hapax signs (`n < 10`) are not randomly scattered—they cluster significantly in the **first slot immediately after a `076` stanza boundary**. In a structured catalog or genealogy, that is the exact distributional signature of **proper names or unique entry-head nouns** opening each `076`-delimited entry.
