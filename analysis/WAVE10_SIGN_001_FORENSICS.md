# Wave 10 Forensic Linguistic Study: Barthel Sign `001` (#1 Most Frequent Sign in Rongorongo)

**Verdict:** Forensic distributional analysis of **Barthel `001`** (`n = 770` clean tokens, `53.37 / 1k`, the #1 most frequent sign in the CEIPP corpus) **falsifies the common hypothesis that `001` is Rapa Nui's definite article *te* or a pre-verbal TAM particle (*he/ka/e/i*)**. Instead, `001` exhibits four unmistakable structural signatures:
1. **`5.02×` Narrative Enrichment:** Abundant on narrative/chant tablets (`62.28 / 1k`, peaking on `K` `178.1`, `N` `123.9`, `G` `97.7`, `E` `86.4`) and heavily depleted in the `076`-catalog genre (`I` `12.7 / 1k`, `T` `6.8 / 1k`).
2. **Sharp Left-vs.-Right Semantic Asymmetry (`74.0%` Figurative Left → `41.7%` Bound Suffix Right):** In fused `X.001` (`n = 235`), `X` is **`74.0%` Composite/Figurative icons (`200–799`)**—dominated by `380` (`106×`), `260` (`18×`), and `200` (`17×`). In fused `001.Y` (`n = 276`), `Y` flips to **`41.7%` Bound Grammatical Suffixes** (`003` `59×`, `052` `19×`, `010` `17×`, `076` `14×`) and only `15.9%` figurative icons.
3. **Medial Anchor of `380.001.003` (`49×`):** `001` sits directly between a figurative stem (`380`) and a bound grammatical suffix (`003` `49×`, `052` `7×`).
4. **Productive Standalone Reduplication (`001-001` = `29×`, `0` Fused `001.001`) + #1 `ABAB` Hub (`11` pairs):** Pure Polynesian function particles (*te, he, ka, i, ki*) neither reduplicate (`AA`/`ABAB`) nor carry bound suffixes (`+003/+010/+076`). `001` behaves as a **core content/modifier stem or open `CV` syllable** (consistent paleographically with the vertical staff/stick held by figures `380/260/200` and used productively in compounds and reduplications).

---

## 1. Genre & Tablet Distribution (`5.02×` Narrative vs. `076`-Catalog)

| Genre / Tablet | `001` Count | Clean Tokens (`n`) | Rate (per 1k) |
| :--- | :---: | :---: | :---: |
| **Narrative / Chant Tablets (21 tablets)** | **`738`** | `11,849` | **`62.28 / 1k`** |
| **`076`-Catalog Genre (`I` + `T`)** | `32` | `2,579` | `12.41 / 1k` |
| **Top Narrative Tablets:** `K` / `N` / `G` / `E` / `R` / `C` / `S` | `39–77` | `219–985` | **`78.0–178.1 / 1k`** |
| **Bottom Tablets:** `I` (Santiago Staff) / `T` (Honolulu) | `31` / `1` | `2,433` / `146` | **`12.7` / `6.8 / 1k`** |

---

## 2. Ligature Role & Directional Class Asymmetry

- **Ligature Roles (`n = 770`):** Standalone `340` (`44.2%`), Prefix `195` (`25.3%`), Suffix `154` (`20.0%`), Medial `81` (`10.5%`).
- **Line Position:** Line-initial `15` (`1.9%`), Mid-line `737` (`95.7%`), Line-final `18` (`2.3%`).

| Fused Slot | `n` | Composite / Figurative (`200–799`) | Bound Suffix (`076,010,003,064,074,052`) | Other Simple (`001–099`) | Top Partners |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`X` before `.001`** | `235` | **`74.0%`** | `9.4%` | `16.6%` | `380` (106), `260` (18), `200` (17), `062` (16), `010` (14) |
| **`Y` after `001.`** | `276` | `15.9%` | **`41.7%`** | `42.4%` | `003` (59), `006` (29), `052` (19), `062` (18), `009` (18), `010` (17), `076` (14) |

**Top 3-Sign Medial Chains (`X.001.Y`):** `380.001.003` (`49×`), `380.001.052` (`7×`), `006.001.006` (`3×`), `062.001.003` (`3×`), `061.001.061` (`3×`).

---

## 3. Why `001` Cannot Be Rapa Nui *te* ("the") or *he/ka* (TAM)

| Test Criterion | Spoken Rapa Nui *te* / *he* / *ka* | Barthel `001` | Match? |
| :--- | :--- | :--- | :---: |
| Takes bound grammatical suffixes (`+003, +052, +010, +076`) | Never | **115 times (`41.7%` of `001.Y`)** | **No** |
| Follows figurative icons as a fused right-hand element (`380.001`, `200.001`) | Never (pre-posed) | **`74.0%` of `X.001` (`174` tokens)** | **No** |
| Doubles standalone (`AA`) & acts as #1 `ABAB` reduplication hub | Never (`AA ≈ 0–1.5%`, never `ABAB`) | **`29×` standalone `001-001` (`3.8%`), `0` fused, `11` `ABAB` types** | **No** |

- **Data artifact:** `data/WAVE10_SIGN_001_FORENSICS.csv`
