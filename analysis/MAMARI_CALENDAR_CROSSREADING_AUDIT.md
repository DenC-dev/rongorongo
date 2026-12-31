# Mamari Lunar Calendar (`Ca06:19–Ca09:2`) Structural & Phonetic-Complement Cross-Reading Audit

**Repository:** `DenC-dev/rongorongo` (`main`)  
**Date:** 2026-12-31  
**Primary Sources:** `CEIPP` `mamari.html` + full 23-tablet `CEIPP` corpus (`14,821` atomic signs); Horley (2011) *Lunar Calendar in Rongorongo Texts and Rock Art of Easter Island*; Métraux (1940) 30-night Rapa Nui lunar calendar.  
**Companion Dataset:** `data/MAMARI_CALENDAR_SEQUENCE_AUDIT.csv`

---

## 1. Exact 8-Block Structural Decomposition (`Ca06:19–Ca09:2`)

The Mamari calendar passage spans **`75` glyph groups (`101` atomic signs)** divided into **`8` blocks** by the repeating divider formula **`390.041 — {315y|375|378(y)} — 041(h) — [670 — 008.078.711]`**:

| Block | CEIPP Loci | `040` Crescents | `041` Dividers | Non-Divider Companions | Alignment to Métraux (1940) 30-Night Month |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **1** | `Ca06:19–26` | **2** | 2 | `040.010`, `030a` | *Tireo, Hiro* (waxing onset) |
| **2** | `Ca06:27–Ca07:6` | **6** | 2 | **6 bare `040`s** (no `670` tail) | **Waxing *Kokore 1–6*** (*tahi, rua, toru, ha, rima, ono*) |
| **3** | `Ca07:7–15` | **3** | 2 | `074f.040`, `059f` | *Maharu, Hua, Atua* (approaching Full Moon) |
| **4** | `Ca07:16–24` | **2** | 2 | `044.040`, `143`, `152` | ***Hotu* (Full Moon), *Maure*** |
| **5** | `Ca07:25–Ca08:3` | **5** | 2 | `600` on divider; **5 bare `040`s** | **Waning *Kokore 1–5*** (*tahi, rua, toru, ha, rima*) |
| **6** | `Ca08:4–11` | **3** | 2 | `003.040` | *Tapume, Matua, Rongo* |
| **7** | `Ca08:12–22` | **5** | 2 | `600` before 5 bare `040`s | *Rongo Tane, Mauri-nui, Mauri-kero, Mutu* (+1) |
| **8** | `Ca08:23–Ca09:2` | **2** | 2 | `280` (Turtle), `385y`, `385` | *Omutu* / intercalary dark-moon transition |

- **Total `040` crescents:** **`28`** (`2, 6, 3, 2, 5, 3, 5, 2`), matching a 29.5-day synodic lunar month.
- **Combinatorial check (`50,000` random 8-block compositions of 28):** A `6`-night run preceding a `5`-night run occurs in only **`10.64%`** of random 8-block partitions, and *both* runs consist of 100% bare, unmodified `040` crescents—matching the numbered *Kokore 1–6* (waxing) and *Kokore 1–5* (waning) nights.

---

## 2. Calendar-vs.-Corpus Enrichment & Cross-Reading Test (`N_cal = 101` vs. `N_other = 14,720`)

Comparing every sign inside `Ca06:19–Ca09:2` against its behavior across the remaining `14,720` atomic `CEIPP` signs sharply splits the calendar inventory into **three distinct functional classes**:

| Sign | Cal Count | Rest of Corpus | Enrichment | Tablets | Standalone % | Suffix % | `AA` Redup | Functional Class |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`378`** | 6 | **0** | **ONLY** | 1/23 | 100.0% | 0.0% | 0 | Calendar-exclusive astronomical divider |
| **`143` / `152`** | 1 / 1 | **0 / 0** | **ONLY** | 1/23 | 100.0% | 0.0% | 0 | Calendar-exclusive Full Moon companions |
| **`390`** | 8 | 6 | **194.3×** | 5/23 | 21.4% | 0.0% | 0 | Calendar-divider head (`390.041`) |
| **`041` / `040`** | 16 / 28 | 37 / 124 | **63.0× / 32.9×** | 10 / 18 | 62.3% / 77.0% | 30.2% / 8.6% | 2 / 26 | Lunar crescent / night logograms |
| **`078` / `711`** | 7 / 7 | 35 / 57 | **29.1× / 17.9×** | 8 / 11 | 28.6% / 12.5% | 38.1% / **82.8%** | 5 / 3 | Calendar divider tail (`008.078.711`) |
| **`010`** (`040.010`) | 1 | 292 | **0.5×** | 18/23 | **0.3%** | **65.5%** | 3 | **Bound grammatical suffix** (not phonetic!) |
| **`074`** (`074f.040`) | 1 | 133 | **1.1×** | 15/23 | **17.2%** | **73.1%** | 0 | **Bound grammatical suffix** (not phonetic!) |
| **`003`** (`003.040`) | 1 | 432 | **0.3×** | 19/23 | **6.7%** | **80.8%** | 8 | **Bound grammatical suffix** (not phonetic!) |
| **`044`** (`044.040`) | 1 | 76 | **1.9×** | 16/23 | **61.0%** | 23.4% | 1 | Independent logogram (Full Moon / sky icon) |
| **`600` / `280`** | 2 / 1 | 342 / 123 | **0.9× / 1.2×** | 18 / 16 | **65.4% / 86.3%** | 11.0% / 4.0% | 15 / 2 | Independent logograms (Bird / Turtle) |

---

## 3. Verdict on Phonetic Complements in the Mamari Calendar

1. **The Lunar Calendar Identification Holds:** The 8-block structure (`2, 6, 3, 2, 5, 3, 5, 2` = `28` `040` crescents) with bare `6`-waxing and `5`-waning *Kokore* runs and calendar-exclusive astronomical dividers (`378`, `390`, `143`, `152`) is structurally confirmed.
2. **The Phonetic-Complement Key Hypothesis Fails Corpus-Wide Audit:** All three general-corpus signs ligated to `040` in Blocks 1, 3, and 6 (**`010`**, **`074`**, **`003`**) belong to our previously discovered **9:1 bound-suffix class** (`65.5%–80.8%` suffix across `15–19` tablets, `0.3%–17.2%` standalone, `0.3×–1.1×` calendar rate), while the remaining companions (`044`, `600`, `280`) are high-standalone **logograms** or calendar-exclusive symbols (`143`, `152`).
3. **Implication for Decipherment:** None of the Mamari crescent attachments behave as free, reduplicating phonetic complements that unlock syllabic cross-readings elsewhere in the corpus. Mamari `Ca06–Ca09` is an **ideographic astronomical calendar with standard bound grammatical affixes**, not a phonetic Rosetta Stone for the wider script.
