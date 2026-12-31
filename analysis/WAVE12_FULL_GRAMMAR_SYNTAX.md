# Wave 12 Deep Grammar & Syntax Suite: Clause Transitions, Prefix Scan & Top-50 Grammar Lexicon

**Verdict:** Expanding our structural grammar from the Top 8 geometric signs (`24.3%`) to the **Top 50 signs (`9,195 / 14,428 = 63.7%` of the entire clean CEIPP corpus)** establishes three foundational rules of Rongorongo syntax:
1. **No Geometric `haka-` Causative Prefix—Anthropomorphic Figures Are the Productive Left-Hand Heads:** Scanning all signs (`n >= 30`) with `>= 40%` prefix rate reveals that **no simple geometric sign** acts as a broad causative prefix; instead, human figures **`200`** (`49.4%` pre, **`61` distinct right-hand elements, `H_Y = 5.29` bits**) and **`300`** (`64.0%` pre, **`45` distinct elements, `H_Y = 5.21` bits**) are the productive left-hand compound heads.
2. **Hard Empirical Clause-Transition Rules & Prohibitions:** At group boundaries, **`SUF_076_ANIM → PART_070`** is **`4.54×` enriched (`z = +8.14`)**, **`SUF_RITUAL → SUF_RITUAL`** chains at **`3.82×` (`z = +16.90`)**, and **Animate `+076` clauses strongly repel both Ritual suffixes (`0.18×, z = -4.73`) and Bare Inanimate nouns (`0.14×, z = -4.57`)**.
3. **Top-50 Sign Grammar Lexicon (`63.7%` Corpus Coverage):** Classifies the 50 most frequent signs into `7` empirical syntactic slots (`20` Free Geometric Roots, `11` Figurative Content Stems, `7` Bound Suffixes, `5` Bivalent Rebus/Suffixes, `3` Productive Prefix Stems, `3` Catalog Genre Markers, `1` Pre-Nominal Particle `070`).

---

## 1. Test 1 — Productive Prefix (`haka-` Causative) Scan (`n >= 30`, `pre >= 40%`)

| Sign | Freq (`n`) | Prefix % | Suffix % | Distinct Fused Stems (`Y`) | `H_Y` (bits) | Top Fused Partners | Structural Role |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **`200`** | `314` | `49.4%` | `7.0%` | **`61`** | **`5.29`** | `200(20), 001(17), 022(10), 052(8)` | Productive anthropomorphic head ("person + X") |
| **`300`** | `114` | **`64.0%`** | `2.6%` | **`45`** | **`5.21`** | `028(8), 022(4), 052(4), 027(3)` | Productive anthropomorphic head |
| **`004`** | `419` | `40.1%` | `11.7%` | `38` | `3.52` | `064(79), 430(15), 003(13), 600(12)` | Narrative bound-opener root |
| **`380`** | `156` | **`85.3%`** | `10.9%` | `20` | `1.56` | **`001(106)`**, `020(3), 061(3)` | Seated figure holding staff (`380.001`) |
| **`073`** | `94` | `62.8%` | `7.4%` | `10` | `1.58` | **`006(43)`**, `064(8)` | Narrow geometric opener |
| **`090`** | `170` | `42.4%` | `8.8%` | `8` | `0.69` | **`076(71)`** | `076`-catalog closing stem |

---

## 2. Test 2 — Empirical Clause-Level Syntactic Transition Matrix

### Strongly Enriched Syntactic Rules (`Group[t] → Group[t+1]`)
| Transition | Observed | Expected | `O/E` Ratio | `z`-score | Linguistic Meaning |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`SUF_RITUAL → SUF_RITUAL`** | `137` | `35.8` | **`3.82×`** | **`+16.90`** | Parallel chaining of ritual suffixed phrases (`+003/+052/+064/+074`) |
| **`COMPOUND_AB → COMPOUND_AB`** | `322` | `204.4` | `1.58×` | `+8.22` | Lexical compounds cluster in compound-heavy descriptive passages |
| **`SUF_076_ANIM → PART_070`** | `24` | `5.3` | **`4.54×`** | **`+8.14`** | Clause-boundary handoff: Animate `+076` closes → `070` opens next phrase |
| **`BARE_INAN → BARE_INAN`** | `67` | `26.0` | `2.58×` | `+8.05` | Parallel inanimate noun enumeration |
| **`SUF_010_INAN → BARE_INAN`** | `16` | `9.4` | `1.71×` | `+2.17` | Inanimate suffix leads into bare inanimate noun |

### Hard Grammatical Prohibitions (Strongly Repelled)
| Transition | Observed | Expected | `O/E` Ratio | `z`-score | Linguistic Meaning |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`SUF_076_ANIM → SUF_RITUAL`** | `6` | `33.3` | **`0.18×`** | **`-4.73`** | Mutually exclusive syntactic registers |
| **`SUF_076_ANIM → BARE_INAN`** | `4` | `28.3` | **`0.14×`** | **`-4.57`** | Animate `+076` does not introduce bare inanimate nouns |
| **`SUF_RITUAL → SUF_076_ANIM`** | `9` | `33.3` | **`0.27×`** | **`-4.21`** | Bidirectional mutual exclusion |
| **`FREE_ROOT → SUF_076_ANIM`** | `21` | `46.0` | `0.46×` | `-3.68` | Free narrative roots (`001, 002, 004`) avoid `+076` frames |

---

## 3. Test 3 — Top-50 Sign Grammar Lexicon (`63.7%` of Clean CEIPP Corpus)

Full machine-readable lexicon in `data/WAVE12_50SIGN_GRAMMAR_LEXICON.csv` (`9,195 / 14,428` tokens):
- **Free Geometric Roots (`20` signs)** · **Figurative Content Stems (`11`)** · **Bound Suffixes (`7`)** · **Bivalent Rebus/Suffixes (`5`)** · **Productive Prefix Stems (`3`)** · **Catalog Genre Markers (`3`)** · **Pre-Nominal Particle (`1`: `070`)**.

- **Data artifacts:** `data/WAVE12_50SIGN_GRAMMAR_LEXICON.csv`, `data/WAVE12_CLAUSE_SYNTAX_TRANSITIONS.csv`
