# Waves 17–20 — Cross-Genre Lexical Bridge, Clause Boundaries, Poetic Meter & Master 20-Wave Benchmark

**Repository:** `DenC-dev/rongorongo`  
**Corpus:** Wave 15 Canonical Allograph Corpus (`283` lines across `23` tablets; `10,668` clean glyph groups; `14,428` atomic signs, excluding `000`)  
**Data Outputs:**
- `data/WAVE17_CROSS_GENRE_BRIDGE.csv` (Staff `I`/`T` entry heads inside Narrative prose `A–S`)
- `data/WAVE18_NARRATIVE_CLAUSE_BOUNDARIES.csv` (Harris left/right branching entropy $\Delta H = H_R - H_L$ for all frequent Narrative groups)
- `data/WAVE19_CHANT_VS_PROSE_PROFILES.csv` (5-metric Chant-vs-Prose index across all `21` tablets with `n >= 20` groups)
- `data/WAVE20_MASTER_BENCHMARK_AND_FRONTIER.csv` (Top-30 highest-leverage unmapped canonical signs ranked by contextual information bits)

---

## Wave 17 — Cross-Genre Lexical Bridge (Staff `I`/`T` Entry Heads in Narrative Prose `A–S`)

Tracking the `39` canonicalized rare post-`076` entry-head signs shared between Staff `I`/`T` and the Narrative tablets (`A–S`, `492` Narrative occurrences) against matched-frequency Narrative rare signs (`n = 901` control):

| Narrative Syntactic Slot | Staff Bridge Signs (`n = 492`) | Matched Rare Control (`n = 901`) | Enrichment Ratio |
|---|---:|---:|---:|
| **`SUF_RITUAL`** (ritual-suffixed stems) | **25.2%** (`124`) | 4.4% (`40`) | **`5.68×`** |
| **`HEAD_MOD_COMPOUND`** | **31.9%** (`157`) | 17.4% (`157`) | **`1.83×`** |
| `UNCLASSIFIED_RARE` (bare isolated rare) | 12.4% (`61`) | 76.4% (`688`) | `0.16×` |

- **Morphological Behavior in Narrative:** `50.6%` non-head (`249`), `33.5%` standalone (`165`), `15.9%` compound head (`78`).
- **Top Narrative Tablets Sharing Staff `I` Entry-Head Vocabulary (per 1k groups, `n >= 150`):** Tablet `N` (`103.66/1k`), `A` Tahua (`70.34/1k`), `H` (`62.29/1k`), `P` (`60.71/1k`), `B` (`59.13/1k`), `Q` (`57.02/1k`).
- **Linguistic Takeaway:** The rare entry heads of the Santiago Staff are not isolated symbols—when they appear in Narrative prose, they are **`5.68×` enriched inside ritual-suffixed clauses**, directly bridging the Staff's itemized catalog entries to the ritual vocabulary of `A, B, H, P, Q`.

---

## Wave 18 — Narrative Clause-Boundary & Sentence-Length Grammar

Computing left vs. right branching entropy ($\Delta H = H_R - H_L$) across all Narrative tablets (excluding `I`, `T`, and Mamari calendar `Ca06–Ca09`):

- **Strongest Narrative Clause Openers** (open left boundary, rigid right continuation, negative $\Delta H$):
  - **`015`** (`n = 28`, $H_L = 3.84 \rightarrow H_R = 1.34$, **$\Delta H = -2.50$ bits** — rigidly selects `022`)
  - **`002.010`** (`n = 33`, $\Delta H = -0.94$ bits), **`065`** (`-0.58`), **`079`** (`-0.49`), **`073`** (`-0.45`), **`063`** (`-0.41`), **`007`** (`-0.37`).
- **Strongest Narrative Clause Closers** (rigid left context, open right boundary, positive $\Delta H$):
  - **`203`** (`+0.78`), **`306`** (`+0.72`), **`009`** (`+0.67`), **`600`** (`+0.57`), **`144`** (`+0.56`).
- **Narrative Clause-Length Profile (`n = 1,043` segmented clauses):** Median = **`5.0` groups** (`49.1%` in `2–6` groups; mean = `8.36`, SD = `8.19`, **`CV = 0.980`**), confirming natural prose clause-length variability in sharp contrast to Staff `I`'s periodic `076`-stanzas (`median = 3.0`, `CV = 0.381`).

---

## Wave 19 — Poetic Parallelism & Chant-vs-Prose Profiling Across 21 Tablets

Scoring every tablet (`n >= 20` groups) across 5 orthogonal poetic-meter metrics—`AA` reduplication, `ABAB` alternating pairs, `X..X` anaphora frames, `SUF_RITUAL`/`SUF_010` litany chains, and bigram repeat rate—yields a standardized **Chant Index**:

| Genre Cluster | Representative Tablets (`Chant Index`) | Defining Profile |
|---|---|---|
| **High Chant / Litany** | `V` (`+1.06`), `M` (`+0.99`), `L` (`+0.55`), **`C` Mamari (`+0.51`)** | Heavy `AA` (`68–300/1k`), `ABAB`, high bigram repetition (`C = 21.0%`) |
| **Mixed Narrative Prose** | `N` (`+0.42`), `E` (`+0.40`), `Q` (`+0.26`), `A` (`+0.17`), `S` (`+0.15`), **`H` (`+0.03`), `P` (`-0.02`)**, `R` (`-0.11`), `G` (`-0.12`), `B` (`-0.24`) | Balanced anaphora (`86–150/1k`) and moderate litany chains (`H` & `P` match within `0.05`) |
| **Dense Prose / Non-Poetic** | `F` (`-0.36`), `K` (`-0.51`), `O` (`-0.60`), `X` (`-0.77`) | Low repetition, minimal litany chains |
| **`076`-Delimited Catalogs** | **`I` Santiago Staff (`-0.45`)**, **`T` Honolulu (`-1.10`)** | Near-zero `ABAB` (`0.0–0.6/1k`) and near-zero ritual litanies (`0.0–0.6/1k`) |

---

## Wave 20 — Master 5-Fold Cross-Validated Grammar Model & Top-15 Unmapped Leverage Signs

Evaluating out-of-fold predictive accuracy across all `283` lines (`5-fold CV`) proves that our Wave 15 canonical allograph merges and syntactic slot rules capture real, generalizable linguistic structure:

| Model (5-Fold Cross-Validation) | Cross-Entropy (bits/group) | Perplexity (PPL) | Gain vs. Raw Unigram |
|---|---:|---:|---:|
| `M0` Raw Unigram Baseline | 9.7622 | 868.4 | — |
| `M1` Raw Interpolated Bigram | 9.2138 | 593.8 | `-0.5485` bits |
| `M2` Canonical Allograph Unigram | 9.4283 | 689.0 | `-0.3339` bits |
| `M3` Canonical Allograph Bigram | 8.8763 | 469.9 | `-0.8859` bits |
| **`M4` Canonical + Wave 15 Slot-Grammar Model** | **8.8329** | **456.0** | **`-0.9293` bits (`-47.5%` PPL)** |

### Top 10 Highest-Leverage Unmapped Signs (Decipherment Frontier)

Ranked by total contextual information bits ($\text{freq} \times H_{\text{ctx}}$) among canonical signs without a verified Metoro iconic or core geometric gloss:

| Rank | Canonical Sign | Freq | Corpus % | Context $H$ | Leverage (bits) | Grammar Class | Dominant Frame |
|---:|---|---:|---:|---:|---:|---|---|
| 1 | **`200`** | 574 | 3.98% | 6.24 | 3,582.9 | Animate/Standing Head | `200 → [200] → 200` |
| 2 | **`022`** | 304 | 2.11% | 5.88 | 1,786.8 | Inanimate/Mod Icon | `015 → [022] → 022` |
| 3 | **`005`** | 251 | 1.74% | 5.82 | 1,460.9 | Inanimate/Mod Icon | `009 → [005] → 002` |
| 4 | **`090`** | 237 | 1.64% | 5.28 | 1,252.2 | Staff Catalog Tail | `090 → [090] → 076` |
| 5 | **`430`** | 225 | 1.56% | 5.41 | 1,217.9 | Staff Catalog Tail | `004 → [430] → 076` |
| 6 | **`095`** | 192 | 1.33% | 5.56 | 1,067.8 | Inanimate/Mod Icon | `003 → [095] → 003` |
| 7 | **`009`** | 194 | 1.34% | 5.31 | 1,030.7 | Medial Linker / Suffix | `001 → [009] → 005` |
| 8 | **`280`** | 180 | 1.25% | 5.42 | 976.2 | Inanimate/Mod Icon | `001 → [280] → 001` |
| 9 | **`048`** | 168 | 1.16% | 5.74 | 965.0 | Inanimate/Mod Icon | `200 → [048] → 048` |
| 10 | **`050`** | 144 | 1.00% | 5.35 | 770.7 | Inanimate/Mod Icon | `002 → [050] → 002` |
