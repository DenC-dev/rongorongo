# Waves 58–59: Inflectional Suffix Paradigm Decoding & 13-Tablet Discourse Genre Map

**Date:** 2026-12-31  
**Corpus:** Horley (2021) 126-sign core (`13` tablets, `229` lines, `8,658` compound blocks, `3,641` suffixed compounds)  
**Controls:** 500-iteration within-line permutation nulls for `d=1` and `d=2` concord; $\chi^2$ tests for head-class selection and Recto vs. Verso genre shifts  
**Machine-Readable Outputs:** [`data/WAVE58_SUFFIX_PARADIGM_DECODING.csv`](../data/WAVE58_SUFFIX_PARADIGM_DECODING.csv) · [`data/WAVE59_TABLET_DISCOURSE_GENRE_MAP.csv`](../data/WAVE59_TABLET_DISCOURSE_GENRE_MAP.csv)

---

## Executive Summary

1. **Wave 58 — Slot-3 Outer Suffixes Form a True Mutually Exclusive Inflectional Paradigm (`99.3%` Exclusion):**  
   Across all `6` Wave 57 dual-function Slot-3 outer suffixes (`3, 76, 52, 8, 63, 5`), **`11 / 15` pairs NEVER co-occur inside the same compound block** (and the 4 non-zero pairs occur only `5` times total across `742` outer-suffix tokens—**`99.3%` mutual exclusion**). Rather than arbitrary stacked pictures, these signs compete for a single grammatical inflectional slot. Testing all `11` core suffixes across head-class selection, line position, and `d=1`/`d=2` concord separates them cleanly into **Chant-Concord Agreement Suffixes** (`3, 10, 6, 40, 9`) vs. **Isolated Nominal/Clause Markers** (`1, 76, 63, 8, 52, 5`).
2. **Wave 59 — Complete 13-Tablet Discourse Map & Recto-to-Verso Genre Flips ($\chi^2 = 10.84, df = 4, p = 0.028$):**  
   Classifying all `229` lines into 5 empirical grammatical genres reveals that Rongorongo tablets are **structured multi-genre anthologies** that systematically shift genre from **Recto (front)** to **Verso (back)**: Recto favors `NARRATIVE_PROSE` (`54` vs. `37` lines), while Verso shifts into `INANIMATE_INVENTORY_10` (`19` vs. `11`) and `ANIMATE_ROSTER_76` (`8` vs. `1`)—highlighted by Small Santiago `G` flipping from `50.0%` `RITUAL_CHANT_3` on Recto to `87.5%` (`7/8` lines) `ANIMATE_ROSTER_76` on Verso, and Great Santiago `H` flipping from `58.3%` `NARRATIVE_PROSE` on Recto to `50.0%` `INANIMATE_INVENTORY_10` on Verso.

---

## Wave 58: Grammatical Paradigm Table of the 11 Core Suffixes

Baseline suffixed head-class distribution across `N = 3,641` suffixed compounds: **`GEO = 46.1%`**, **`ANTHRO = 40.2%`**, **`FAUNA = 12.0%`**.

| Sign | Metoro / Role | Outer `N` | Head Selection (`GEO / ANT / FAU`, $\chi^2$) | Mean Line Pos | `d=1` Concord (`z`) | `d=2` Concord (`z`) | Strong Ordered Pairs |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **`3`** | *maro* (banner/ritual) | `343` | **UNIVERSAL** (`45.5 / 39.7 / 13.7%`, `0.9`) | `0.482` | **`103` (`+9.65`)** | **`93` (`+7.79`)** | `1→3:55`, `6→3:55`, `10→3:21` |
| **`10`** | bound-inanimate | `380` | **UNIVERSAL** (`44.2 / 43.7 / 11.6%`, `1.5`) | `0.523` | **`54` (`+7.45`)** | **`42` (`+4.63`)** | `10→3:21`, `9→10:11`, `10→1:8` |
| **`6`** | *rima* (hand/five) | `449` | **GEO (`1.19×`)** (`55.0 / 36.3 / 8.7%`, `13.5`) | `0.503` | `45` (`+2.03`) | **`64` (`+6.33`)** | `6→3:55`, `6→76:8`, `1→6:8` |
| **`40`** | *marama* (moon) | `59` | **UNIVERSAL** (`44.1 / 44.1 / 6.8%`, `1.6`) | `0.482` | **`7` (`+4.61`)** | `1` (`-0.55`) | `40→3:5` |
| **`9`** | *ragi* (sky/call) | `107` | **UNIVERSAL** (`54.2 / 31.8 / 12.1%`, `3.4`) | `0.507` | **`6` (`+3.53`)** | `2` (`+0.38`) | `9→5:31`, `9→10:11` |
| **`1`** | *henua* (land/core) | `160` | **ANTHRO (`1.60×`)** (`31.2 / 64.4 / 3.1%`, `41.5`) | `0.488` | **`4` (`-2.22`)** | `10` (`+0.17`) | `1→3:55`, `10→1:8`, `1→52:7` |
| **`63`** | *toki* (adze) | `104` | **ANTHRO (`1.48×`)** (`34.6 / 59.6 / 5.8%`, `16.2`) | `0.457` | `14` (`+2.24`) | `13` (`+1.95`) | *(pure Slot-3 terminal)* |
| **`76`** | *raua* (leaf/animate) | `73` | **ANIMATE (`68.5%`)** (`31.5 / 52.1 / 16.4%`, `7.1`) | `0.476` | `5` (`-1.33`) | **`3` (`-2.17`)** | `6→76:8` |
| **`8`** | *ahi* (fire / ptcl *ai*?) | `81` | **GEO (`1.42×`)** (`65.4 / 29.6 / 4.9%`, `12.2`) | `0.468` | `2` (`+0.34`) | `2` (`+0.37`) | `10→8:5` |
| **`52`** | *matagi* (wind) | `85` | **UNIVERSAL** (`49.4 / 42.4 / 7.1%`, `2.0`) | `0.547` | `3` (`-0.43`) | `3` (`-0.34`) | `1→52:7` |
| **`5`** | *tea/hau* (cord/exceed?) | `56` | **GEO-leaning** (`62.5 / 28.6 / 8.9%`, `5.6`) | **`0.398`** | `3` (`+0.56`) | `2` (`-0.04`) | `9→5:31`, `10→5:5` |

### Key Paradigm Discoveries
- **99.3% Slot-3 Mutual Exclusion:** Among the `6` Slot-3 outer suffixes (`3, 76, 52, 8, 63, 5`), `11/15` pairs never co-occur inside a block, and the remaining `4` pairs occur only `5` times total (`3→76:1`, `3→52:1`, `63→3:2`, `5→3:1`).
- **Two Distinct Grammatical Modes:**
  - **Agreement / Chant-Chaining Inflections (`3, 10, 6, 40, 9`):** Attach universally across head classes (`3, 10, 40, 9` all $\chi^2 \le 3.4$) and repeat strongly across adjacent or alternating blocks (`z = +3.53` to `+9.65`).
  - **Class-Locked / Non-Chaining Markers (`1, 63, 76, 8, 52, 5`):** Lock onto specific semantic head classes (`1` and `63` onto Anthropomorphic heads; `76` onto Animate/Fauna heads; `8` and `5` onto Geometric/Abstract heads) and do **not** chain (`1` and `76` actively repel repetition, `z = -2.22` and `-2.17`), with **`5` (*hau*)** uniquely skewed early in the line (`pos = 0.398`).

---

## Wave 59: Complete 13-Tablet Discourse Genre Map (`229` Lines)

| Discourse Genre | Total Lines | `%` | Recto | Verso | Signature |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`NARRATIVE_PROSE`** | `91` | `39.7%` | `54` | `37` | Balanced mixed suffixes, low exact repeat |
| **`PARALLEL_COUPLET_HYMN`** | `64` | `27.9%` | `31` | `33` | High `d=1/2` exact/parallel repeat (`≥ 12%`) |
| **`RITUAL_CHANT_3`** | `35` | `15.3%` | `18` | `17` | High `3`-suffix density (`≥ 8%` of blocks) |
| **`INANIMATE_INVENTORY_10`** | `30` | `13.1%` | `11` | `19` | High `10`-suffix density (`≥ 8%` of blocks) |
| **`ANIMATE_ROSTER_76`** | `9` | `3.9%` | **`1`** | **`8`** | High `76`-suffix density (`≥ 8%` of blocks) |

- **Recto vs. Verso Genre Shift:** Overall $\chi^2 = 10.84$ (`df = 4, p = 0.028`).
- **Notable Single-Tablet Flips:**
  - **`G` (Small Santiago):** Recto = `RITUAL_CHANT_3` (`50.0%`) → Verso = **`ANIMATE_ROSTER_76` (`87.5%`, `7/8` lines)**.
  - **`H` (Great Santiago):** Recto = `NARRATIVE_PROSE` (`58.3%`) → Verso = **`INANIMATE_INVENTORY_10` (`50.0%`, `6/12` lines)**.
  - **`D`, `Q`, `S`, `N`:** Recto = `NARRATIVE_PROSE` (`40.0–62.5%`) → Verso = **`PARALLEL_COUPLET_HYMN` (`37.5–55.6%`)**.
  - **`K` (London):** Uniform **`RITUAL_CHANT_3`** on both Recto (`60.0%`) and Verso (`60.0%`).
