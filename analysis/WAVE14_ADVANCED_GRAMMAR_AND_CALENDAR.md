# Wave 14 — Advanced Linguistic & Epigraphic Suite

**Repository:** `DenC-dev/rongorongo`  
**Corpus:** Full clean CEIPP transcription (`283` lines across `23` tablets; `10,668` clean glyph groups; `14,428` clean atomic signs, excluding `000` damaged placeholders)  
**Data Outputs:**
- `data/WAVE14_PARALLEL_SUBSTITUTIONS.csv` (`109` strict 1-to-1 parallel-passage substitutions)
- `data/WAVE14_EXTENDED_SIGN_CLASSIFIER.csv` (`143` newly classified unanchored signs, ranks 51–193)
- `data/WAVE14_MULTISIGN_LIGATURE_GRAMMAR.csv` (`L = 3` and `L = 4` slot profiles, medial linkers, and top ligatures)
- `data/WAVE14_MAMARI_ETHNOGRAPHY_AUDIT.csv` (4-ethnography block alignment matrix on `Ca06–Ca09`)

---

## 1. Parallel-Passage Substitution Audit (`H–P–Q` & `G–K`)

Using exact 3-group seed-and-extend local alignment across the two major parallel tablet families (`H–P`, `H–Q`, `P–Q`, and `G–K`), we aligned `1,660` parallel glyph groups (`55.8%–61.8%` exact group identity) and extracted **`109` strict 1-to-1 single-slot substitutions** flanked on both left and right by identical matching context groups (`A [X / Y] B`).

### Alignment Summary

| Parallel Pair | Parallel Blocks | Aligned Groups | Exact Group Identity | Strict 1-to-1 Substitutions | Single-Group Indels |
|---|---:|---:|---:|---:|---:|
| **`H–P`** | 19 | 728 | 55.8% | 51 | 6 |
| **`H–Q`** | 19 | 482 | 61.8% | 32 | 3 |
| **`P–Q`** | 12 | 313 | 57.2% | 20 | 4 |
| **`G–K`** | 3 | 137 | 61.3% | 6 | 4 |
| **Total** | **53** | **1,660** | **58.3%** | **109** | **17** |

### Substitution Taxonomy & Grammatical Locking Proof

| Substitution Category | Count | Share | Linguistic Interpretation |
|---|---:|---:|---|
| `LEXICAL_ROOT_SWAP` | 42 | 38.5% | Distinct signs in identical frame (includes cross-series allographs like `400↔600`) |
| `GRAPHICAL_ALLOGRAPH` | 26 | 23.9% | Same Barthel graphical series (`280↔290`, `214↔215/216`, `430↔431`, `090↔091`) |
| `FULL_GROUP_SWAP` | 9 | 8.3% | Multi-sign group replaced by distinct group/ligature |
| `ALLOGRAPH_HEAD_SWAP` | 8 | 7.3% | Left head alternates between graphic variants while suffix stays fixed |
| `RIGHT_MOD_SWAP` | 7 | 6.4% | Non-bound right modifier swaps on identical head |
| `COMPOUND_MOD_DROP` | 6 | 5.5% | Optional non-bound modifier added/dropped |
| `LEXICAL_HEAD_SWAP` | 5 | 4.6% | Distinct left heads sharing identical suffix |
| `LIGATURE_RECONFIG` | 3 | 2.8% | Partial overlap reconfiguration |
| `HEAD_PREFIX_DROP` | 1 | 0.9% | Prefix element dropped |
| **`BOUND_SUF_SWAP`** | **1** | **0.9%** | **Bound grammatical suffixes (`076, 010, 003, 064, 074, 052`) almost never swap** |
| **`AFFIX_DROP_BOUND_SUF`** | **1** | **0.9%** | **Bound grammatical suffixes are almost never dropped** |

**Key Linguistic Finding:** Across `109` strict parallel substitutions, bound grammatical suffixes are **`98.2%` locked** (only `1` swap and `1` drop). By contrast, scribes routinely alternate graphical allographs (`31.2%` combined) and **bird-man vs. bird icons** (`400 ↔ 600` `4×`, `431 ↔ 631` `3×`), confirming that `400/600` and `431/631` function as equivalent allographic heads in parallel contexts alongside `280 ↔ 290` (`3×`), `002 ↔ 021` (`3×`), `214 ↔ 215/216` (`4×`), `430 ↔ 431` (`2×`), `045 ↔ 046` (`2×`), `090 ↔ 091` (`2×`), `008 ↔ 081` (`2×`), and `730 ↔ 790` (`2×`).

---

## 2. Distributional Classification of Unanchored Signs (Ranks 51–193)

Every atomic sign with `n >= 10` (`193` signs covering `13,136 / 14,428 = 91.0%` of all clean tokens) was embedded into a 15-dimensional distributional vector capturing morphological slot rates (`alone`, `left_head`, `medial`, `right_suffix`), genre distribution (`staff`, `calendar`), local context rates around verified Wave 11–12 anchors (`076`, `010`, ritual suffixes, `070`, `200/300`, free roots), `AA` reduplication rate, figurative/geometric class, and log-frequency.

- **5-NN Leave-One-Out Cross-Validation (LOOCV) on the 50 Wave 12 Anchors:** **`46 / 50 = 92.0%`** accuracy vs. `61.6%` permutation null (`500` shuffles; **`z = +6.20, p = 0.0020`**).
- **Expansion Beyond Top-50:** Classified all `143` remaining signs (`ranks 51–193`), with **`126` high-confidence (`>= 0.60`)** assignments:
  - `INANIMATE_MOD_ICON`: `114` signs
  - **`BOUND_SUFFIX`**: `17` signs — newly identifying high-frequency bound suffixes including **`711`** (`n = 64`, `82.8%` right-bound, `conf = 1.00`, nearest anchors `074, 003, 010`) and **`077`** (`n = 53`, `50.9%` right-bound, `conf = 1.00`, nearest anchors `052, 063, 074`).
  - `STAFF_CATALOG`: `12` signs
- **Corpus Group Coverage Jump:**
  - Wave 12 Top-50 anchors: `7,105 / 10,668` (**`66.6%`**)
  - Wave 12 + High-Confidence Wave 14 (`176` signs): `9,502 / 10,668` (**`89.1%`**)
  - All `n >= 10` classified (`193` signs): `9,711 / 10,668` (**`91.0%`**)

---

## 3. 3-Sign & 4-Sign Ligature Internal Grammar & Constituency

Across `10,668` clean groups, multi-sign fused ligatures comprise `2,799` 2-sign (`L = 2`), **`429` 3-sign (`L = 3`)**, **`29` 4-sign (`L = 4`)**, and `4` 5+-sign groups.

### Slot-by-Slot Composition (`L = 3` and `L = 4`)

| Ligature Length | Slot | Figurative (`200–799`) | Simple Geometric (`001–099`) | Bound Suffix | Top 3 Signs |
|---|---|---:|---:|---:|---|
| **`L = 3` (`n = 429`)** | **Slot 1 (Left)** | **40.6%** | 58.7% | 9.1% | `380` (58), `001` (28), `200` (22) |
| | **Slot 2 (Medial)** | 20.7% | 78.3% | 10.0% | **`001` (79), `009` (42), `006` (22)** |
| | **Slot 3 (Right)** | **13.5%** | 85.1% | **44.5%** | **`003` (96), `076` (49), `005` (29)** |
| **`L = 4` (`n = 29`)** | **Slot 1 (Left)** | **72.4%** | 27.6% | 6.9% | `200` (9), `430` (2), `450` (2) |
| | **Slot 2** | 31.0% | 69.0% | 24.1% | `200` (6), `052` (3), `021` (2) |
| | **Slot 3** | 48.3% | 51.7% | 24.1% | `200` (5), `240` (4), `010` (3) |
| | **Slot 4 (Right)** | **13.8%** | 86.2% | **44.8%** | `003` (6), `052` (3), `069` (3) |

- **Head-Initial Permutation Test (`L = 3`, `1,000` within-ligature permutations):**
  - Figurative Head-Initial Gradient (`Slot 1 − Slot 3`): **`+27.0 pp` (`p = 0.0010`)**.
  - Bound-Suffix Finality Gradient (`Slot 3 − Slot 1`): **`+35.4 pp` (`p = 0.0010`)**.
- **Dedicated Medial Linking Morphemes (`L = 3` Slot 2):** A small set of signs is overwhelmingly specialized for the medial bridge slot rather than Left Head or Right Suffix:
  - **`001`** (`79 / 114 = 69.3%` medial — e.g., `380.001.003` `49×`, `380.001.052` `7×`)
  - **`009`** (`42 / 54 = 77.8%` medial — e.g., `025.009.005` `16×`, `001.009.005` `12×`, `045.009.037` `5×`)
  - **`065`** (`21 / 28 = 75.0%` medial — e.g., `003.065.200` `7×`, `071.065.071` `4×`)
  - **`042`** (`12 / 15 = 80.0%` medial), **`700`** (`12 / 14 = 85.7%` medial)
- **Constituency Test (`(A.B)+C` vs. `A+(B.C)`):** Across all `429` 3-sign ligatures, right sub-compounds `(B.C)` are attested standalone more often than left sub-compounds `(A.B)` (`57.3%` vs. `48.0%`; `Right-only = 117` vs. `Left-only = 77`) because `Medial + BoundSuffix` pairs (like `001.003`) are independently productive. Excluding bound suffixes (`n = 238`), Left `(A.B)` (`40.8%`) and Right `(B.C)` (`42.0%`) are balanced—confirming **linear Head-Initial modifier stacking** (`[Head] + [Medial Linker/Mod] + [Final Suffix]`).

---

## 4. Multi-Ethnography Cross-Check on the Mamari Lunar Calendar (`Ca06–Ca09`)

Parsing the exact CEIPP sequence of `Ca06:19–Ca09:2` recovers **8 `390.041` divider-bounded blocks**, each carrying one divider-internal crescent (`041`) plus **`[2, 6, 3, 4, 5, 3, 5, 2]` = 30 lunar nights**, with the waxing/waning inversion marked directly in the CEIPP glyph orientation (`378` upright before Full Moon vs. `378y` inverted across Blocks IV–VIII).

### Ethnographic Fit Matrix vs. Mamari `[2, 6, 3, 4, 5, 3, 5, 2]`

| Ethnographic / Reconstructed Source | Total Nights | 8-Block Night Vector | Exact Blocks (of 8) | L1 Error | Kokore `(6, 5)` Match | Structural Discrepancy |
|---|---:|---|---:|---:|:---:|---|
| **Thomson (1891)** (raw) | 29 | `2-6-3-5-5-2-5-1` | 5/8 | 3 | Yes | Includes *Ina-ira* ("not there") in Block IV (+1); omits *Hiro* in VIII (-1); VI=2 |
| **Métraux (1940)** (Buck rev.) | 30 | `2-6-3-5-5-2-5-2` | 6/8 | 2 | Yes | Restores *Hiro* in VIII (=2); retains *Ina-ira* in IV (+1); VI=2 |
| **Englert (1948)** | 28 | `2-6-3-4-5-2-5-1` | 6/8 | 2 | Yes | Omits *Hotu* (making IV=4) & merges *Hiro/Ari* (VIII=1); VI=2 |
| **Horley (2011) Recon A** | **30** | **`2-6-3-4-5-3-5-2`** | **8/8** | **0** | **Yes** | Removes *Ina-ira* in IV (=4) & restores 3-night Block VI (=3) |

### Explanatory Marker Specificity Test (Named vs. Unnamed *Kokore* Nights)

In Rapa Nui ethnography (Thomson 1891; Métraux 1940; Englert 1948), the two *Kokore* runs (`Kokore tahi–ono` = 6 nights in Block II; `Kokore tahi–rima` = 5 nights in Block V) are **nameless numbered nights** (*kokore* = "without [a name]"). Testing where the `11` non-crescent explanatory markers (`040.010`, `030a`, `074f.040`, `059f`, `044.040`, `143`, `152`, `003.040`, `600`, `280-385y-385*`) fall in `Ca06–Ca09`:

- **Unnamed *Kokore* nights (Blocks II + V = `11` nights):** **`0 / 11` (`0.0%`)** carry explanatory markers.
- **Named lunar nights (Blocks I, III, IV, VI, VII, VIII = `19` nights):** **`11 / 19` (`57.9%`)** carry explanatory markers.
- **Exact Hypergeometric Test:** `P(0 of 11 markers land in the 11 Kokore nights) = C(19, 11) / C(30, 11) =` **`0.001384` (`p = 0.0014`)**.

This provides an independent statistical proof that the Mamari explanatory glyphs track **named lunar nights** rather than random ornament or uniform astronomical ticks, while confirming that the 19th-century *Ina-ira* entry in Thomson/Métraux is an ethnographic artifact ("not there") absent from the carved 30-night Mamari sequence.
