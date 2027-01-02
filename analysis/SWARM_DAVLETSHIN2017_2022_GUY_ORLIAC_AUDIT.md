# Deep Read & Cross-Check of FSU Batch-2 PDFs: Davletshin (2017, 2022), Guy (1982, 1985, 1988), Orliac (2005), Barthel (1958) & Robinson–Stevenson (2017)

**Date:** 2027-01-02  
**Data Output:** [`data/SWARM_DAVLETSHIN2017_2022_GUY_ORLIAC_AUDIT.csv`](../data/SWARM_DAVLETSHIN2017_2022_GUY_ORLIAC_AUDIT.csv) (`106` rows)  
**Extraction Scope:** Extracted strictly to `/tmp/fsu_batch2/` (no PDFs or full extracted texts committed; `README.md` untouched).  
**Corpora Cross-Checked:** `rongopy` (raw Barthel CSVs `ALL_13` / `DEDUP_10`, `horley_encoding.py`, `rapa_nui_texts/`), `KubaFracek/rongorongo-decipherment-lab` (`26` tablets `CEIPP`, `14,325` non-zero base tokens, `631` unique base codes, `empirical_allographs.json`), `phspaelti/RR-corpus` (`A–F` XML, `5,279` tokens), `IDS Rapa Nui 238` (`1,319` native entries, `4,265` syllables), `ROUSSEL_1908_LEXICON_EXTRACTED.csv` (`3,458` entries, `16,391` tokens, `43,394` syllables), `SWARM_SIGN_ROLE_ATLAS.csv`, and `SWARM_MASTER_SYNTHESIS_2026-12-31.md`.

---

## 1. Exact `PDFKit` Integrity Audit (All 8 Target PDFs)

| File | Bytes | `PDFKit` Pages | Non-Empty | `PDFKit` Chars | Status / Completeness |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `davletshin_2017_jps_allographs.pdf` | 1,662,656 | 33 | 33 | 83,882 | **FULL** *JPS* 126(1):61–92 (cover + 32 pp.) |
| `davletshin_2022_jps_logosyllabic.pdf` | 2,302,527 | 37 | 37 | 16,902* | **FULL** *JPS* 131(2):185–220 (cover + 36 pp.) — *broken embedded text layer; **macOS Vision OCR recovered 92,617 chars (`5.5×`)*** |
| `guy_1982_jps_fused_glyphs.pdf` | 409,751 | 4 | 4 | 7,599 | **FULL** *JPS* 91(3):445–447 (cover + 3 pp.) |
| `guy_1985_jps_tahua_fragment.pdf` | 1,830,192 | 23 | 23 | 47,074 | **FULL** *JPS* 94(4):367–388 (cover + 22 pp.) |
| `guy_1988_jps_rjabchikov.pdf` | 453,479 | 4 | 4 | 9,743 | **FULL** *JPS* 97(3):321–323 (cover + 3 pp.) |
| `orliac_2005_ao_botanical_14c.pdf` | 314,648 | 6 | 5 | 21,569 | **FULL** *Archaeol. Oceania* 40(3):115–119 (5 pp. + 1 blank trailing page) |
| `barthel_1958_grundlagen_2013reprint.pdf` | 12,183,402 | 432 | 425 | 837,719 | **FULL BOOK CONFIRMED** (NOT a 20-pp. preview!): Vorwort, Ch. 1–17, Literaturverzeichnis (PDF pp. 350–356), Formentafeln & all 64 Tafeln through Tablet `X` (PDF p. 430) |
| `jpa_2017_birdman_cult_orongo.pdf` | 1,446,686 | 15 | 15 | 70,918 | **FULL** *J. Pacific Archaeology* 8(2):88–102 (Robinson & Stevenson 2017) |

---

## 2. Davletshin (2017) Allographs & Seeming Variants vs. `horley_encoding.py` & `KubaFracek`

Davletshin (2017) rigorously separates **allographs** (visually different, same reading value), **graphic variants** (same iconic formula, same sign), and **seeming graphic variants** (visually similar, *never* substitute — **must NOT be merged**). Cross-checking every pair against `horley_encoding.py` and `KubaFracek` reveals **7 concrete over-merges or mis-merges** plus **confirmed agreements**:

### A. Critical Conflicts (Over-Merges / Mis-Merges)
| Source Claim | Pair | `horley_encoding.py` | `KubaFracek` (`to_pozdniakov_core`) | Corpus Positional Reality (`DEDUP_10` / `CEIPP26`) | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| D2017 `#M ≠ #O` | `700` vs. `710` (Fish vs. Upside Down) | **MERGES `710 → 700`** | Separate (`emp_top40 = 4`) | **`700`: `67.9%` st / `10.0%` tail** vs. **`710`: `0.0%` st / `66.7–100%` tail** | **CONFLICT: Horley over-merges opposite roles** |
| D2017 `#X ≠ #Y` | `440` vs. `451` (Worm vs. Eel) | **MERGES `440 → 451`** (and `791 → 451`) | Separate | `#XXXX` attested `4×` (`Pr5:12–15`, `Aa1:5–8`); D2017 says syllabic vs. word-sign | **CONFLICT: Horley destroys `#X ≠ #Y` (note: Guy 1985 also transcribes `Pr5`/`Aa1` `440` as Head 300)** |
| D2017 `#E ≠ #S` | `3a` vs. `3b` (Vine Up vs. Down) | **COLLAPSES BOTH → `3`** | **COLLAPSES BOTH → `003`** | In `rongopy`, `3a` (`n=113`) = **`91.2%` tail** vs. bare `3` (`n=192`) = `70.8%` tail, `17.7%` head (`3b` not encoded) | **CONFLICT: Subcode dropped in both** |
| D2017 `#T ≠ #U` | `6` vs. `6x` (Arm Up vs. Down) | **COLLAPSES `6x → 6`** | **COLLAPSES `6x → 006`** | `6x` occurs `7×` `rongopy`, `5×` `phspaelti A–F`, `0×` kept in `KubaFracek` (`st=0, h=4, m=1, t=4`) | **CONFLICT: Subcode dropped in both** |
| D2017 `#F = #G` | `34` = `?73b` (Berried = Stripped Stem) | **Maps `73 → 4`, NOT `34`!** | Separate | **`73`: `0.0%` st / `91.9%` head** vs. **`34`: `74.1%` st / `11.1%` head** vs. `4`: `43.0%` st / `41.4%` head | **CONFLICT: Horley mis-merges `73 → 4` against D2017** |
| Guy 1988 / Rjab. | `6` vs. `64` (hand shapes) | **MERGES `64 → 6`** | Separate (`006↔061` `3×` in `emp_top40`, NOT `64`) | **`64`: `76.8%` tail / `10.1%` st** vs. **`6`: `41.9%` tail / `30.6%` st** | **Horley merges; `KubaFracek` separates** |
| Guy 1985 | `40` vs. `41/42/43` & `65` vs. `66` | **MERGES `41,42,43 → 40`; `65 → 66`** | Separate | `40`: `81.3%` st vs. **`42`: `2.9%` st / `71.4%` tail / `22.9%` med** vs. **`43`: `0.0%` st / `80.0%` head**; `65`: `25.7%` st / `22.9%` med vs. `66`: `87.9%` st | **CONFLICT: Horley merges sharply different positional profiles** |

### B. Agreements & What Survives Unmerging (`W42`)
- **Agreed separate (both Horley & `KubaFracek`):** `#I ≠ #J` (`99 ≠ 522`), `#K ≠ #L` (`74 ≠ 45/46`), `#M ≠ #Q` (`700 ≠ 711`), `#O ≠ #Q` (`710 ≠ 711`). Note `#Q` (`711`, "Fish on Fishing Line") is **`86.7%` tail** (`CEIPP26`; `88.2%` in `SWARM_SIGN_ROLE_ATLAS.csv`, `bt3_rank=7`, `bt2_rank=1`) — completely opposite to `#M` (`700`, `67.9%` standalone).
- **Agreed allographs kept separate by design (graphic level):** `#A = #B` (`730 = 790`) and `#C = #D` (`?30b = 22c`).
- **Fedorova (1982) list (D2017 n. 3, p. 87):** Horley merges `7/14` (`041→040`, `081→008` [`emp_top40=4`], `091→090` [`emp=2`], `246→256` [`emp=3`], `356→256`, `421→430`, `606/604→600 6`), leaves `7/14` separate (`011/001` [`emp=4`], `056/027`, `102/003`, `174/015`, `205/204`, `386/385`, `651/680`). `KubaFracek` leaves **all `14/14`** separate!
- **Does `W42` (`HEAD→SUFF`) break if we undo Horley's disputed merges?** **NO — it gets slightly *stronger*:**
  - `HORLEY`: `941 / 1,130 = 83.27%`
  - `HORLEY_NO_710_440_64_65`: **`940 / 1,127 = 83.41%`** (`+0.14 pp`)
  - `RAW_BASE`: `221 / 274 = 80.66%`
  - `RAW_3a3b_SPLIT`: `211 / 264 = 79.92%`

---

## 3. Davletshin (2022) — Exact 11 Signs / 9 Reading Values Cross-Checked

Vision OCR (`92,617` chars) recovers the exact inventory on pp. 210–214 (`20` signs discussed: `1×1-ctx`, `8×2-ctx`, `5×3-ctx`, `6×4-ctx` → **`11` established signs = `9` reading values**: `3` syllabic + `6` logographic):

| Value | Type | Ctx | Sign(s) & Barthel Code | `CEIPP26` (`14,325`) | `AA/AAA/AAAA/ABAB` | `Horley13` | Audit Verdict |
| :--- | :--- | :---: | :--- | :--- | :---: | ---: | :--- |
| **`ki`** | Syll. | 4 | `*Staff` (`001`) | **`787` (`5.49%`, #1, `21t`)** | `28/1/0/33` | `758` | Rank-1 inflation: `111` (`14.1%`) in `380.001` (`12.47×`); **see frequency & `I`/`T` catches below** |
| **`pa`** | Syll. | 3 | `Seal` (`730`) = `Blenny` (`790`) | `43` (`0.30%`) + `7` (`0.05%`) = **`50` (`0.35%`)** | `730: 2/0/0/3`, `790: 0/0/1/1` | `62` + `6` | `790` really has `AAAA` (`Gv6:21–24`); `730→001` `5×` (`2.12×`), `790→001` `2×` (`5.20×`), ultra-sparse |
| **`ka`** | Syll. | 3 | `Eating Man` (`380`/`381`) | `162` (`1.13%`) + `87` (`0.61%`) = **`249` (`1.74%`)** | `380: 1/0/0/1`, `381: 2/1/0/6` | `0` + `426` | `380` merged into `381` in Horley; `380→001` `111×` (`12.47×`), **`381→001` `1×` (`0.21×`)** |
| **`MEA RED`** | Logo. | 3 | `Hatched Staff` (`011`) = `?Fish Gills` | `114` (`0.80%`, `16t`, `60.5%` st) | `1/0/0/2` | `78` | **`011→010` = `14 Fwd / 0 Bwd` (`5.96×`)** — strong structural support for bound grammatical marker `010` (`0.7%` st) |
| **`TOKI ADZE`** | Logo. | 3 | `Hafted Adze` (`063`) | `100` (`0.70%`, `11t`, `43.0%` st) | `4/0/0/7` | `159` | `063→001`: **`8 Fwd / 17 Bwd`** (`1.46×` Fwd); note `toki` absent as primary headword in `IDS 238` (`ʔohio`) |
| **`TURTLE`** | Logo. | 3 | `Turtle` (`280`; `HONU?` prov.) | `125` (`0.87%`, `16t`, `86.4%` st) | `2/0/0/4` | `107` | High standalone rate matches logograph; `honu` attested in both `IDS 238` (`4×`) & Roussel (`1×`) |
| **`SHELLFISH` / `SMALL SHELL` / `URCHIN`** | Logo. | 4 | `Large Shell`, `Shells` (`PIPI?`), `Urchin` (`VANA?`) | Low-freq. iconographic lists (`Sb5:15`, `Hv9/Pv10`, `Aa8`) | — | — | `pipi`: `IDS 2×`, Roussel `17×`; `vana`: **absent** from both `IDS 238` & Roussel (fieldwork term) |

### Three New Discrepancies Caught by Cross-Checking OCR vs. `CEIPP` / `IDS 238` / `Roussel 1908`
1. **CV Frequency Inversion (`ki` vs. `ka` vs. `pa`):**
   - `CEIPP 26`: **`ki` (`001`, `5.49%`) > `ka` (`380+381`, `1.74%`) > `pa` (`730+790`, `0.35%`)** — a `15.7 : 5.0 : 1` ratio.
   - `IDS 238` (`4,265` syl., kept / stripped): **`ka` `#4/#5` (`4.64%`) > `pa` `#15/#16` (`2.25%`) > `ki` `#37/#32` (`1.08%`)**.
   - `Roussel 1908` (`43,394` syl.): **`ka` `#6` (`4.98%`) > `pa` `#18` (`1.83%`) > `ki` `#20` (`1.70%`)**.
   - `rongopy` *kaikai* chants (`5,077` syl.): **`ka` `#3` (`5.55%`) > `ki` `#16` (`2.36%`) > `pa` `#21` (`1.79%`)**.
   - Davletshin (2022, p. 209) states `ki` is "the fifth most frequent [syllable] in Rapanui texts" — running prose narratives with repeated *he kī* / *ki te* may raise `ki` above chants/wordlists, yet even *excluding* the `111` `380.001` occurrences, `001` remains `4.72%`.
2. **Provisional Sign Identification Checks:**
   - **`CHIEF? 'ARIKI?`** matches Barthel **`090`** (`I=104, T=5`, sum `109`, aligning with Davletshin's `"98 times in two texts"`), **NOT `522`** (`I=8, T=0`; `522` carries Metoro's *pictorial* `ariki` gloss in `SWARM_SIGN_ROLE_ATLAS.csv`).
   - **`*Staff` (`001`) on `I` and `T`:** Davletshin (p. 209) reports `4` on `I` and `2` on `T`; **`CEIPP` encodes `31` `001` on `I` (`Ia1, Ia3, Ia4, Ia6, Ia7, Ia8`) and `1` on `T`** — a major encoding divergence from Horley (2011).
   - **`karakama` (`381-054-381-600`):** In `CEIPP26`, `Hv9` reads `309 054 381 068 381 600` and `Pv10` reads `309 054 380 054 401`. `"Twig"` is Barthel **`054`** (`n=15` corpus-wide; **`horley_encoding.py` maps `54 → 77`**, *not* `3`), not `003` — and `381→600` (`1 Fwd / 1 Bwd`, `0.48×`) and `380→600` (`0 Fwd / 4 Bwd`) show zero positive enrichment.
3. **Glottal-Stop & Proto-East Polynesian Lexical Test (`IDS 238` kept vs. stripped + `Roussel 1908`):**
   - `e` jumps **`#31` (`1.41%`) → `#10` (`2.91%`)** when `ʔ` is stripped (relevant to D2022's `*Diamonds` = `e?`, `002`, `3.12%`!).
   - **`ariki`** goes **`0` kept → `4` stripped** (`ʔariki`), and `a` jumps **`#6` → `#1`**.
   - **Absent from BOTH `IDS 238` and `Roussel 1908`:** `pakia`, `patuki`, `paroko`, `pakipaki`, `papaki`, `vana`, `karakama`, `raaraa`, `raakau` (while `kohe` is Roussel `1×`, `IDS 0`). Thus Davletshin's key cross-readings depend critically on **PEP / Englert (1978) / fieldwork** rather than the earliest wordlist.

---

## 4. Guy (1982, 1985, 1988) Verification

1. **Guy (1982) — Fused Glyphs & Bottom-to-Top Colon-Stack Proof:**
   - **Barthel `231` (`Br3:8`):** `CEIPP` `Br3` literally has `330.004 231 330.015` in the `a`-series parallel to `384 004 **384 061.022.061** 384 015` in the `b`-series, and `horley_encoding.py` expands `231 → 61 230 61` — **directly validating both Guy (1982) and our `GEO→FIG` circumfix finding** (`18` Horley `X FIG X` circumfix codes drive `6/10` `DEDUP_10` `GEO→FIG` violations!).
   - **Colon-stack `:` reversal confirmed on `B`:** `rongopy Br1` writes **`211s:42`** (top-to-bottom), **`phspaelti Br01` writes `042:211s`** (bottom-to-top = Guy's reading order `40-211s`), and **`rongopy Br3` writes `43:50`** vs. **`phspaelti Br03` `050:043`**! **CRITICAL `CEIPP` BUG:** `KubaFracek` (`CEIPP`) **drops `:42` on `Br1` entirely** (coding plain `211`, `0×` `042` on `B`)! This confirms that colon-stack reversal across transcriptions (cf. `Aa7` `025a.009:005j` in `SWARM_MASTER_SYNTHESIS`) reflects **top-to-bottom vs. bottom-to-top encoding convention**.
2. **Guy (1985) — Tahua Fragment (`Aa1 × Hr5–6 × Pr5 × Qr5–6`):** Verified directly in `CEIPP`: `Aa1` contains `440@[3,4,5]` → `008@[23,27,29]` → `065/66@[34,35,36]`, whereas `Hr5–6`, `Pr5`, and `Qr5–6` all have `440` → **`065/66`** → **`008`** (exact transposition of `10(Ax)` and `10(By)` on `A`). Also notes Guy's `40A/41A`, `220/320`, and `65/66` observations — the latter two over-merged in `horley_encoding.py` (Section 2).
3. **Guy (1988) — Rjabchikov Examined:** Notes `B6`/`B61`/`B64` (confirms Guy's caution: `64` is `76.8%` tail vs. `6` `41.9%` tail) and `B755` (`Hina` hypothesis via crescent top vs. `B42`), while rejecting Rjabchikov's uncontextualized substitutions.

---

## 5. Orliac (2005) vs. Ferrara (2024) Wood IDs & ¹⁴C Dates + Robinson–Stevenson (2017) Context

| Object | Wood ID (Orliac 2005 / Ferrara 2024) | Lab Code | ¹⁴C Age (BP) | Calibrated Range (AD) | Key Note |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **Small St Petersburg (`Q`)** | *Thespesia populnea* (`makoi`) | `Beta-184112` (Orliac 2005) | `80 ± 40` | `2σ`: `1680–1740` / `1800–1930` / `1950–1960` | Collected 1871; pre-Ferrara baseline |
| **Large Santiago (`H`), Small Santiago (`G`), London (`K`), London *rei miro* (`L`), Large Vienna (`M`)** | *Thespesia populnea* (`makoi`) | *(undated in Orliac 2005)* | — | — | Sacred East Polynesian wood (≤80 yr lifespan; big 19.5 cm trunks pre-deforestation) |
| **Tablet `C` (*Mamari*)** | *Thespesia populnea* (corrects 1934 *Myrtaceae*) | `BRA-6129 / ETH-125845.1.1` (Ferrara 2024) | `189 ± 13` | `1694–1840` (unmod., `68.3%`, `+25–50 yr` felling) | `19.5 cm` trunk with sapwood; overlaps pre-contact / 18th c. |
| **Tablet `B` (*Aruku Kurenga*)** | *Thespesia populnea* | `BRA-6126 / ETH-125843.1.1` (Ferrara 2024) | `125 ± 13` | `1832–1857` (`20.7%`) / `1732–1736` (`2.1%`) | Convergent 19th c. (or early 18th c.) |
| **Tablet `A` (*Tahua*)** | *Fraxinus excelsior* (European ash oar; Guy 1985) | `BRA-6125 / ETH-125842.1.1` (Ferrara 2024) | `122 ± 13` | `1862–1887` (`19.7%`; collected 1869/70) | Non-native European oar (reused wood) |
| **Tablet `D` (*Échancrée*)** | *Podocarpus* sp. (cf. *latifolia*; non-native) | `BRA-6127 / ETH-125844.1.1` (Ferrara 2024) | **`474 ± 13`** | **`1493–1509` (`68.3%`)** / `1483–1520` (`95.4%`) | Earliest wood *terminus post quem*; non-native timber / old-wood reuse caveat |

**Robinson & Stevenson (2017, *J. Pacific Archaeology* 8(2):88–102) Quick Context:** Dates initial activity at `'Orongo` to ~AD 1600 with intensification near AD 1800 (post-1770 Spanish contact & disease); *tangata manu* (profiled crouching human with bird head, bas-relief canonical form) and *komari* (superimposed *later*) characterize Mata Ngarau, reserved for specialized *rongorongo* chanters/priests — matching Davletshin (2017, p. 81) rejecting the common identification of rongorongo sign `#V` as *komari* due to inverted orientation.
