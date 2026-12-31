# Corpus-Wide Spatial/Tabular Layout & Calendar-Ring Periodicity Scan

**Verdict:** Across all `23` parsed CEIPP tablets (`283` lines, `14,821` atomic signs), **no second lunar calendar** survives outside Mamari (`Ca06–Ca09`), **only two objects in the entire corpus** exhibit statistically regular periodic delimiter spacing—**Santiago Staff (`I`)** and **Honolulu Fragment (`T`)**, both using delimiter **`076`** at a `4.4–5.2`-sign stanza beat—and narrative/chant tablets exhibit strong short-range `k = 2` (`ABAB`) and `k = 3–9` refrain cadences.

---

## 1. Test 1 — Lag Autocorrelation Scan (`k = 1..40`, `200` Shuffles per Tablet)

For every tablet with `n >= 150` atomic signs (`15` tablets), we measured the exact lag-`k` self-match rate $A(k) = P(s_t = s_{t+k})$ across `k = 1..40` and standardized against `200` within-tablet sign-shuffle permutations.

| Tablet | Atomic Signs (`n`) | `z(k=1)` (`AA`) | `z(k=2)` (`ABAB`) | Peak Lag (`k=3..40`) | Lunar Band (`k=24..36`) | Lags with `z >= 3` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** (Tahua) | `1,694` | `+6.10` | `+25.47` | `k=3` (`+12.95`) | `k=33` (`+5.99`) | `23` |
| **B** (Aruku Kurenga) | `1,306` | `+0.08` | `+21.35` | `k=9` (`+11.01`) | `k=27` (`+3.95`) | `24` |
| **C** (Mamari) | `1,004` | `+11.31` | `+25.72` | **`k=12` (`+14.65`)** | **`k=27` (`+8.65`)** | **`36`** |
| **D** (Échancrée) | `266` | `+3.66` | `+7.64` | `k=8` (`+2.78`) | `k=31` (`+2.37`) | `0` |
| **E** (Keiti) | `887` | `+2.25` | `+23.59` | `k=4` (`+11.26`) | `k=36` (`+6.32`) | `17` |
| **G** (Small Santiago) | `716` | `+1.35` | `+6.73` | `k=6` (`+12.56`) | `k=26` (`+6.39`) | `29` |
| **H** (Great Santiago) | `1,606` | `+7.70` | **`+31.15`** | `k=4` (`+15.12`) | `k=30` (`+3.29`) | `13` |
| **I** (Santiago Staff) | `2,471` | **`-10.34`** | **`-6.26`** | **`k=4` (`+9.77`)** | `k=27` (`+2.55`) | `3` |
| **K** (London) | `230` | `-0.23` | `-0.79` | `k=9` (`+4.29`) | `k=25` (`+1.91`) | `11` |
| **N** (Small St. Petersburg) | `257` | `+1.29` | `+4.60` | `k=4` (`+5.44`) | `k=26` (`+1.80`) | `3` |
| **P** (Large St. Petersburg) | `1,571` | `+6.67` | `+23.22` | `k=3` (`+15.63`) | `k=34` (`+4.42`) | `16` |
| **Q** (Small St. Petersburg B) | `932` | `+7.92` | `+29.63` | `k=3` (`+15.20`) | `k=29` (`+2.70`) | `8` |
| **R** (Small Washington) | `491` | `+6.86` | `+10.21` | `k=38` (`+2.85`) | `k=32` (`+1.96`) | `0` |
| **S** (Great Washington) | `835` | `+4.28` | `+15.69` | `k=4` (`+10.75`) | `k=27` (`+2.10`) | `9` |
| **T** (Honolulu Fragment) | `172` | `+0.42` | `-0.51` | `k=25` (`+2.12`) | `k=25` (`+2.12`) | `0` |

### Key Takeaways
- **Santiago Staff (`I`) is structurally inverted from narrative tablets:** It actively suppresses `AA` (`z = -10.34`) and `ABAB` (`z = -6.26`) and spikes at **`k = 4` (`z = +9.77`)**, matching its `4.4`-sign `076`-delimited stanza rhythm.
- **Mamari (`C`) has the highest lunar-band and multi-lag autocorrelation in the corpus** (`k = 12, z = +14.65`; `k = 27, z = +8.65`; `36/38` lags `z >= 3`), driven by its localized calendar and block-structured passages.
- **Standard narrative/chant tablets (`A, B, E, G, H, P, Q, S`)** share massive `k = 2` (`ABAB`) reduplication (`z = +15.69` to `+31.15`) and short `k = 3–9` refrain cadences.

---

## 2. Test 2 — Regular Delimiter-Spacing (Low-CV Periodic Divider) Scan

To detect *any* hidden tabular, list, or calendar-ring divider on *any* tablet—even using a sign other than `076` or `390.041`—we tested every sign occurring `>= 12` times on every tablet (`n >= 150`) by comparing its inter-arrival Coefficient of Variation (`CV = sd/mean`) against `500` uniform random-placement permutations.

| Tablet | Sign | Freq (`n`) | Mean Gap | Observed CV | Null CV | `z`-score | `p` (Regular) | Regime |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **I** (Santiago Staff) | **`076`** | `564` | `4.4` | **`0.381`** | `0.876` | **`-14.04`** | **`0.0020`** | **`REGULAR_PERIODIC`** |
| **T** (Honolulu Fragment) | **`076`** | `32` | `5.2` | **`0.543`** | `0.868` | **`-2.26`** | **`0.0040`** | **`REGULAR_PERIODIC`** |
| **C** (Mamari) | `041` | `21` | `27.1` | `1.615` | `0.917` | `+3.91` | `0.9980` | `BURSTY_CLUMPED` |
| **C** (Mamari) | `040` | `45` | `17.5` | `2.383` | `0.947` | `+11.22` | `1.0000` | `BURSTY_CLUMPED` |

### Key Takeaways
- **Only two objects in the entire corpus** pass `p_regular <= 0.01`, and **both use `076`** at a nearly identical **`4.4–5.2`-sign** cadence: the **Santiago Staff (`I`)** and the **Honolulu Fragment (`T`)**. This quantitatively confirms `T` as a second `076`-delimited stanza/list object from the same structural genre as the Staff.
- On **Mamari (`C`)**, `040` and `041` are strongly **bursty/clumped** (`z = +11.22`, `z = +3.91`), proving the lunar calendar is a tightly localized inset (`Ca06–Ca09`) rather than a tablet-wide periodic grid.

---

## 3. Test 3 — Secondary Lunar-Calendar Window Scan (`040`/`041` & `390`)

We ran a sliding 60-sign window across all `23` tablets to test whether any second lunar calendar or crescent-dense table survives outside Mamari (`Ca06–Ca09`).

| Tablet | Atomic Signs (`n`) | Total `040`/`041` | Rate (`/1k`) | Total `390` | Max `040`/`041` in 60-Sign Window |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **C** (Mamari) | `1,004` | **`66`** | **`65.7`** | **`9`** | **`28`** (at idx `218`, `Ca06–Ca09`) |
| **E** (Keiti) | `887` | `26` | `29.3` | `0` | `9` (at idx `102`) |
| **B** (Aruku Kurenga) | `1,306` | `15` | `11.5` | `0` | `7` (at idx `597`) |
| **A** (Tahua) | `1,694` | `20` | `11.8` | `2` | `4` (at idx `1445`) |
| **H** (Great Santiago) | `1,606` | `16` | `10.0` | `0` | `4` (at idx `1358`) |
| **R** (Small Washington) | `491` | `12` | `24.4` | `0` | `4` (at idx `19`) |
| **G, P, Q** | `716–1,571` | `5–12` | `7.0–10.7` | `0` | `3` |

### Conclusion
- **Mamari (`Ca06–Ca09`) is unique in the surviving corpus:** its 60-sign peak (`28` crescents + `9` `390` dividers) is more than **3× denser** than the next-highest window anywhere in CEIPP (`E` Keiti, `9` crescents, zero `390` dividers).
- **Data artifact:** `data/CALENDAR_PERIODICITY_LAYOUT_SCAN.csv`
