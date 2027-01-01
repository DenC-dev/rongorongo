# Round 3 Deep Read & Verification of the Three FSU P0 PDFs

**Worker:** `fsu-p0-deep-read`  
**Extraction Method:** Native macOS Swift `PDFKit` page-by-page extraction into `/tmp/fsu_p0_extract/` (outside repo; zero low-char/failed pages).  
**Structured Data Output:** [`data/SWARM_FSU_P0_DEEP_READ.csv`](../data/SWARM_FSU_P0_DEEP_READ.csv)  
**Cross-Checked Repo Benchmarks:** [`SWARM_MASTER_SYNTHESIS_2026-12-31.md`](SWARM_MASTER_SYNTHESIS_2026-12-31.md) · [`SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md`](SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md) · [`SWARM_REBUS_PARTICLE_NULL_TEST.md`](SWARM_REBUS_PARTICLE_NULL_TEST.md) · [`SWARM_CALENDAR_AND_LITERATURE_AUDIT.md`](SWARM_CALENDAR_AND_LITERATURE_AUDIT.md) · [`SWARM_KIEVIET_IDS_BENCHMARK.md`](SWARM_KIEVIET_IDS_BENCHMARK.md) · [`SANTIAGO_STAFF_REPLICATION.md`](SANTIAGO_STAFF_REPLICATION.md) · [`STAFF_HONOLULU_T_COMPARISON.md`](STAFF_HONOLULU_T_COMPARISON.md) · [`WAVE16_STAFF_ENTRY_HEAD_FORENSICS.md`](WAVE16_STAFF_ENTRY_HEAD_FORENSICS.md) · [`WAVE38_EXTERNAL_2021_2026_LITERATURE_BENCHMARK.md`](WAVE38_EXTERNAL_2021_2026_LITERATURE_BENCHMARK.md)

---

## 1. Extraction Integrity

| PDF | Printed Venue & Pages | PDF Pages | Chars Extracted | Low-Char Pages |
| :--- | :--- | :---: | :---: | :---: |
| `valerio_2024_oup_ch11_lunar_calendar.pdf` | OUP *Writing from Invention to Decipherment*, **Ch. 10** (header `10`, DOI `.0011`), pp. 189–224 | 36 | 99,015 | `[]` |
| `de_souza_2025_dsh_fqaf101.pdf` | *DSH* 40(4):1126–1142 (advance access Oct 3, 2025; `fqaf101`) | 17 | 61,764 | `[]` |
| `davletshin_2012_jps_numerals_phonetic_complements.pdf` | *JPS* 121(3):243–274 (2012; p. 275 copyright sheet) | 33 | 72,241 | `[]` |

*(Direct corpus cross-checks ran in pure Python stdlib against `kohaumotu_corpus.xml` — 25 objects `A–Y`, `DEDUP_10 = 8,862` non-`000` atomic signs, `ALL_25 = 14,482` — and `rongopy/horley_encoding.py`.)*

---

## 2. Executive Synthesis: How the Three P0 Papers Converge with Our Findings

1. **Major field-wide pivot away from pure CV syllabaries:** Both **Valério (2024, pp. 200–202, 222–224)** and **de Souza (2025, p. 1137 §3.4.2)** now reject the assumption that Rongorongo is primarily a ~50-sign CV syllabary and endorse a **predominantly logographic / morpheme-based (*écriture sélective et attachée*)** model — directly contradicting de Souza's own earlier `rongopy` syllabic GA framing and matching our falsification of all published CV syllabic keys (`Korovina_2026_Core`, `Horley_Pozdniakov_1to1`, `Alba_48`, `kmasterfleek_48`, `rongorongo_lab_49`, `Davletshin_2012_2022`).
2. **Stunning independent convergence on Sign `711`:** Our unsupervised 5-fold CV Bradley–Terry ranker (`SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md`) discovered **`711`** is the **#2 deepest Slot-3 outer suffix in the corpus (`bt = +3.609`, `39/41 = 95.1%` outer, `97%` terminal after `DIFF_RAW GEO`)**. Independently, **Valério (2024, pp. 218–219, 222–223)** derives **`711 = ?rava`**, a disyllabic **postverbal intensifier particle** (*"very, much"*) — matching its exact empirical slot!
3. **Two critical Barthel/CEIPP vs. Horley (2021) encoding divergences exposed:**
   - **`040-200` (Davletshin 2012, p. 264):** Raw CEIPP (`DEDUP_10` & `ALL_25`) has **`0` hits** of `040→200`! All 15 Keiti `Er` hits are **`040/041→300`** (`040→300 = 12, 041→300 = 3`, plus `Sb06: 041→200`). `Horley_DEDUP10` showed `40-200 = 26×` solely because `horley_encoding.py` collapses **`300` + 64 other Barthel codes into `200`**. (Davletshin's Appendix p. 269 explicitly lists `"Standing Man": 200, 300`, so the Keiti motif is real under `300`, not `200`.)
   - **`59f.81` & `78.275` (Valério 2024, pp. 211, 217) & `200f / 760 / 633 / 87` (de Souza 2025, pp. 1133–1136):** In CEIPP `kohaumotu_corpus.xml`, `Cb10` reads `059f.008` and `Pr03` reads `455f.008h` (**`0` hits** of `059/451/455/456→081` corpus-wide), `Bv11` reads **`079.275a`** (**`0` hits** of `078→275/376` in `DEDUP_10`), `Ja01` reads **`522.088`** (not `087`), and `Gv` has **`0` occurrences** of `200f`, `760`, or `633`. These readings depend strictly on Horley (2021) paleographic re-identifications.
4. **Sharp encoding trap on `010-079` (Davletshin `TITLE3`):** In `ALL_25`, `010→079` is `9× Fwd` on Staff `I`, **but in `DEDUP_10` Narrative tablets it reverses to `0 Fwd / 5 Bwd` ligatures (`079.010`)** — proving `010.079` is a Staff-genre-specific construction!

---

## 3. Valério (2024) — *OUP Ch. 10 (DOI `.0011`), pp. 189–224*

### Core Typological Argument & Direct Cross-Check
- **Definition of writing vs. semasiography (pp. 189–191, 200–202, 224):** Writing proper uses both semantic and phonetic signs to notate all words including grammatical words; **Dongba** (Naxi) and early Sumerian cuneiform are *écritures sélectives et attachées* (Déléage 2013) that underrepresent grammatical particles and rely on oral ritual knowledge. Valério explicitly refutes Davletshin (2012a:244; 2022:188)'s syllogism that "all known hieroglyphic scripts are logosyllabic" (p. 200, fn. 9: Chinese lacks a self-contained CV syllabary grid).
- **Polynesian phonology favors morphemic rebus over CV acrophony (p. 201):** Rapa Nui lexical morphemes are overwhelmingly disyllabic `(C)V(C)V`; Davletshin (2019:418) lists only **22** modern monosyllabic lexical words (all `(C)V̄ < (C)VV`, fn. 11), while true `(C)V` words are **all grammatical particles** (`ʔa, he, ʔi, ki, te`).
  - **Cross-check vs. `SWARM_KIEVIET_IDS_BENCHMARK.md` & `SWARM_REBUS_PARTICLE_NULL_TEST.md`:** **EXACT AGREEMENT** on why Rongorongo lacks spoken Rapa Nui's obligatory pre-nuclear TAM/article slots (Kieviet Tables 5.1–5.2, 7.1–7.2: NP 7 pre / VP 5 pre vs. only `4` BOS in RR!) and why Metoro-gloss → CV particle rebus claims fail (`0/12` homophony, `exact=0/23`, `Bwd > Fwd`).
  - **Tension with `HEAD→Slot1→Slot2→Slot3` & `BE_bwd >> BE_fwd`:** Valério's "telegram / particles omitted" framing explains missing *pre-nuclear* particles, **not** why Rongorongo compound blocks exhibit **80.9% out-of-sample cross-tablet `HEAD→Slot1→Slot2→Slot3` order** (`z=+15.77`), **inverted boundary branching (`BE_bwd = 0.6352 >> BE_fwd = 0.4996` vs. *kaikai* `BE_fwd = 0.6025 > BE_bwd = 0.5372`)**, and **domain-selective Slot-3 suffixes** (`3, 5, 8, 52, 63, 76, 711`). The script encodes **productive post-nuclear suffixing morphology**, not bare uninflected stems.
- **Calendar boundary criteria (`Ca6–Ca8`, pp. 194–196):** Exact agreement with Horley (2011) and our `SWARM_CALENDAR_AND_LITERATURE_AUDIT.md`: **27** crescents in `Ca6–8` (`2` in `Ca9` excluded as outside `280-385y-385` frame and part of `520-70` parallel `Ca9/Cb14/Bv2`, citing Wieczorek 2016:187–8); Atan 1936 (`RPN4`) flagged as eroded (fn. 3). **Typo caught (pp. 213, 215):** Text twice prints **`390.40 – 378 – 41`** while arguing `41 = marama`; all **8** `Ca06–Ca08` delimiters in `kohaumotu` & `phspaelti` are **`390.041`** (`0` `390→040` ligatures in `DEDUP_10`).

### Proposed Sign & Ligature Readings Cross-Checked on CEIPP (`kohaumotu_corpus.xml`)

| Sign / Ligature | Valério (2024) Reading & Page | CEIPP `DEDUP_10` / `ALL_25` | Repo Audit / Verdict |
| :--- | :--- | :--- | :--- |
| **`74f.40`** | `?hua.night` → *Hua* (pp. 199–200) | Line `4 Fwd / 2 Bwd`; lig **`1 Fwd / 1 Bwd`** (`Ca07` only) | `HAPAX_UNFALSIFIABLE` (reversible `040-074f` in `Ca07/Gv04`) |
| **`30`** | `?hiro` 'twist fibres' → *Hiro* (p. 200) | `16` / `28` (`AA=2, ABAB=0`) | `HYPOTHESIS_UNVERIFIED_CORPUS` |
| **`40` vs `41`** | `40` = *poo* 'night'; `41` = *marama/mahina* 'moon' (p. 202) | `040=123/156`, `041=48/56`, `042=3/6`, `043=6/9` | Matches Davletshin's `159 vs 54`; Horley collapses all 4 → `40` |
| **`40.10`** | `?night.tu(ʔ)u` → unattested `*Tu(ʔ)u` (pp. 203–205) | Line `1/1`; lig **`1 Fwd / 0 Bwd`** (`Ca06` hapax) | `HAPAX_AND_SLOT_TENSION` (`*Tuu` vs *Tireo* conflict noted p. 205) |
| **`3.40 / 40.3 / 40:6.3`** | `?ro(ʔ)oŋaa` (*Rongo*) vs `?poo(.hand).cord` (pp. 205–207) | Line `10/8`; lig **`7 Fwd (u=1) / 3 Bwd (u=1)`** | Reversible in same cordage parallel (`Ab3/5, Cb10/12, Hr3, Pr3, Qr3`) |
| **`59` & `59.81`** | `59 = ?hatu` (*Hotu*); `59.81 = ?weave.fire → raraŋa` (pp. 208–211) | `059→081 =` **`0 / 0`** (`Cb10=059f.008`, `Pr03=455f.008h`) | `CONFLATED_ENCODING_NOT_IN_CEIPP` (fn. 25 notes `8` possible) |
| **`44.40`** | `?break/twist+night → *maure` (pp. 211–212) | Line `1/1`; lig **`1 Fwd / 0 Bwd`** (`Ca07` only) | `HAPAX_SPECULATIVE` (author flags "very tentatively") |
| **`390.41-378-41`** | `[kua] tea, [ku] tikeʔa [te] marama` (pp. 213–216) | `390→041 = 7 Fwd / 0 Bwd`; `378 = 6×` total | `PLAUSIBLE_CALENDAR_ONLY` (typo `390.40` pp. 213, 215) |
| **`78.275 = 376.78`** | `?thread.?carry → *kave` (pp. 216–217) | `DEDUP_10`: **`0`** (`Pv11`: `1`; `Bv11` = **`079.275a`**) | `CONFLATED_ENCODING_NOT_IN_CEIPP` (`horley` merges `078→79`) |
| **`8.78.711`** | `?huero.?rava → [ku] huero rava` (pp. 218–219) | `008→078 = 7/0`; `078→711 = 7/0`; `711 = 45/63` | **`STRONG_CONVERGENCE_SLOT3`** (`711` = #2 BT Slot-3 suffix `bt=+3.609`!) |
| **`280-385y-385`** | `?honu – ?taha` 'horizon turtle' (p. 219) | `2 Fwd / 0 Bwd` (`Ca05`, `Ca08`) | `PLAUSIBLE_SPARSE` (matches Ahu Ra'ai framing turtles) |
| **`38-7-600`** | `38 = ?peka` 'guiding star' (pp. 219–220) | `038 = 3 / 6`; `038→007 = 1` | `PLAUSIBLE_SPARSE` |
| **`9:42-81-81`** | `raŋi ahiahi / uraura` or `ʔao uraura` (pp. 221–222) | `Ca05 = 042:009`, `Db06 = 009:042`, `Ua03` | Confirms Round 1 arbitrary vertical colon-stack order (`:`) |

---

## 4. de Souza (2025) — *DSH 40(4):1126–1142 (`fqaf101`)*

### Exact Claims & Agreements / Disagreements with Our Repo Audit

- **Segmentation of `76` (`STRONG_AGREEMENT` — terminology only!):** de Souza (pp. 1128, 1131) states `76` *"is appended to the first element in the triads"* (`X.76 Y Z`), rejecting Butinov–Knorozov's triad-final split. Our [`STAFF_HONOLULU_T_COMPARISON.md`](STAFF_HONOLULU_T_COMPARISON.md) states `076 Suffix Rate = 85.3% (I), 84.4% (T)`. **Zero contradiction:** `76` is suffixed onto the *end of glyph 1* (`X.76`), marking the *start of the triad* (`kohaumotu` raw: `I: 467/551 = 84.8%` suffix + `65` standalone; `T: 25/31 = 80.6%` suffix + `5` standalone; `Gv: 39/42 = 92.9%`).
- **Positional asymmetry & `I↔T` match (`STRONG_AGREEMENT`):** Both de Souza (Tables 1–3, 7–9, pp. 1130–1131) and our [`WAVE16`](WAVE16_STAFF_ENTRY_HEAD_FORENSICS.md) / [`STAFF_HONOLULU_T_COMPARISON.md`](STAFF_HONOLULU_T_COMPARISON.md) independently find `090, 430, 700` dominate closing/outer positions (`Tail before 076`: `cos(T,I) = 0.5759` vs `0.3895` null, `p = 0.0100`), while `532/530, 11, 71, 70, 2a.10 (020.010)` occupy position 2.
- **Line-7 breakpoint & Horley (2011b) line order (`STRONG_AGREEMENT`):** Directly verified in raw CEIPP `Ia01–Ia14`! In Barthel's wraparound order, **`011`** is **`[7,5,4,1,1 | 0,0,0,0,0,0 | 5,3,6]`** (`32/32 = 100%` in `Ia12–14 + Ia01–05`), **`020.010`** (`2a.10`) is **`[2,2,0,2,2 | 1,0,0,0,0,0 | 2,3,4]`** (`17/18 = 94.4%`), and **`075`** is **`[0,0,0,0,0 | 3,3,2,2,4,0 | 0,0,0]`** (`14/14 = 100%` in `Ia06–10`). Horley (2011b)'s order cleanly joins `Ia12–14 + Ia01–05` into a single segment!
- **No strict `A→B, B→C` chaining (`STRONG_AGREEMENT`):** de Souza (p. 1133) rejects adjacent-stanza father→son chaining (*"which is not the case"*), matching our `WAVE16` falsification (`Tail[k]==Head[k+1] = 9/520 = 1.7%` vs `7.1` null, `p = 0.2727`; `T = 0/22`).
- **Key Disagreements & Methodological Audit Flags:**
  1. **~3× inflation of `I` repetition rates (`XYX'`, `XX'Z`, `XYY'`):** de Souza Table 10 (p. 1132) reports `I = 5.0% / 4.3% / 2.7%` (`T = 4.0% / 0% / 0%`). On **raw CEIPP** (`kohaumotu`, `reg ≥ 3`), `I` drops ~3× to **`1.7% / 1.5% / 0.7%`** (`n=405`), and `T` drops to **`0.0% / 0.0% / 0.0%`** (`n=21`) — directly confirming our [`SANTIAGO_STAFF_REPLICATION.md`](SANTIAGO_STAFF_REPLICATION.md) critique of Horley's many-to-one collapse + dot-split component-set matching. Meanwhile, **`Gv`** stays genuinely ~6–10× more repetitive in **both** encodings (`CEIPP`: **`17.1% / 8.6% / 11.4%`**, `n=35`; de Souza Horley: `16.2% / 10.8% / 16.2%`, `n=37`).
  2. **Horley-only codes on `J`, `L`, `Gv`:** `La01` **`051`** ×8 with `020.010` and `011` ×2 is **confirmed verbatim** in CEIPP, and `Gv06` **`790f` ×4** is **confirmed verbatim**. However, `Ja01` reads **`522.088`** (not `87` *'ao*), and `Gv` has **`0`** hits of **`200f`, `760`, `633`** (and `Gv03` has `092...092`, no `92f.70`).
  3. **No multiple-testing correction on NNR & no null on *Atua-Mata-Riri*:** Clark–Evans NNR (p. 1129, §2.4) uses consecutive-gap normal approximation without FDR/Bonferroni across all glyphs `freq ≥ 4`. The *Atua-Mata-Riri* parallel (`41` procreations / `3` breaks / `12` repeats vs `Gv` `46 / 3 / 14`) has **no permutation null**, and de Souza admits `Gv6` sea animals *"do not entirely match"* verses 26–29 (p. 1136).
  4. **Sign `70` conflict:** de Souza (p. 1137) reads `70` as female name *Vai* ("water"); in our Narrative `DEDUP_10` corpus, **`70` behaves as a suffix (`rel_pos = 0.697, EOS = 66.7%`)**.
  5. **Notable typology reversal:** de Souza (2025, p. 1137) **explicitly abandons** pure-syllabary framing and adopts Valério (2024)'s *predominantly logographic* interpretation (`76 = Ure`, `600.6 = Manu`, `430 = Moa`, `200.10 = Tu'u`, `71 = Pua`, `532 = Veri/Renga`, `70 = Vai` — all unverified statistically).

---

## 5. Davletshin (2012) — *JPS 121(3):243–274* (Numerals & Phonetic Complements)

*(Note: This JPS 121 PDF covers numerals, Mamari/Keiti structure, and phonetic complements. Davletshin's separate 2012 paper in `JSO` 134:71–85/95–110 on `I/T` titles is cited in its bibliography p. 271 and audited in `WAVE38B` + the final table row below.)*

### Complete Catalog of Proposed Numerals & Phonetic-Complement Pairs

| Sign / Pair (Davletshin Nickname) | Proposed Value & Page | CEIPP `DEDUP_10` / `ALL_25` | `Horley` / `SWARM_KIEVIET` / `Fwd vs Bwd` | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **`040 / 041 / 042`** (*Crescent / Boat*) | Numerals `1–6` (`TAHI..ONO`) + indef. art. `e tahi` (pp. 250–258); `040 vs 041 = 159 vs 54` (p. 253) | `040=123/156`, `041=48/56`, `042=3/6`; **`runs_040={2:12,3:3,4:1,5:1,6:1}`** | `040→040=27×/30×` (non-syllabic!); **but** Rule C frames `14/17` EP lists (`RPN1 p=.0004, RPN2 p=.0003`), weakening calendar dismissal | `PARTIAL_CONFIRM_NUMERAL_RUNS` |
| **`043` vs `027b`** (*Above/Below Arc*) | Independent sign `Arc`, separate from `Crescent` (p. 253) | `043=6/9`, `027=47/92 (b=1)` | `horley_encoding` **over-merges `043→40`** while keeping `027→27` | `ENCODING_AUDIT_CONFIRMED` |
| **`040-200` / `040-300`** (*Crescent + Standing Man*) | `TAHI-hi/i → tahi-tahi` 'scrape/cut wood' (`Er γ'`, `Pr08×Hr08×Qr08`, `Da3`; pp. 261–264); App. p. 269: `Standing Man = 200, 300` | **`040→200 = 0 / 0`!** **`040→300 = 12 / 12`**, `041→300 = 3`, `041→200 = 1` (**`15/16` on `Er`**) | `Horley_DEDUP10` `40-200=26×` (artifact of collapsing `300+64` codes→`200`). `Tahi_Hi`: `exact=1/6 (p=0.167)`; **raw Barthel `Bwd > Fwd` (`d=-0.084` to `-0.102`)** | **`FAILS_RAW_200_AND_NULL__REAL_ON_300`** |
| **`004 + 430?`** (*Knife + Nestling*) | `004` syllabic (`ABAB`) `motu?`; rejects `430?` as complement (pp. 260–264) | `004 AA=21, AAA=2, ABAB=22`; `004→430` lig **`15 Fwd (u=1) / 2 Bwd (u=1)`** (`15×` on `Er01–08`) | `004` is `#1` true `BOS` opener (`73.9%`) in `DEDUP_10` Narrative | `STRUCTURAL_CONFIRMED_PHONETIC_UNPROVEN` |
| **`022a-b` vs `022c-d`** (*Tablet vs Tuber*) | `22a-b` = word-sign `KOHAU`; `22c-d` = phonetic (`AAA` in `Hv10×Pv11`; p. 261) | `022_ab: AAA=2, ABAB=8`; `022_cd: AAA=0, ABAB=0` (`Hv10/Pv11` coded **`022bfy`**!) | Barthel/CEIPP modifier tags (`bfy`) diverge from Davletshin's `22c-d` | `CONFLATED_VARIANT_TAG` |
| **`300+28` + `3/37`** (*Man w/ Shield + Leaved Vine?*) | Optional terminal complement in `Er γIX` (missing in Barthel; pp. 263–264) | `028=21/32` (`8×` on `Er`); unencoded in Barthel/CEIPP | Both **`003`** and **`037` (`bt=+3.868`)** are top-6 Slot-3 outer suffixes in our unsupervised BT CV! | `UNVERIFIABLE_NOT_IN_CEIPP` |
| **`063` + Suspended Poker** (*Adze + Poker*) | `063` = word-sign `ADZE`; optional poker on `Er`, `Br03/05/06` = phonetic complement (pp. 263–264) | `063=87/100` (`AA=4, ABAB=7`; `Br06` uses `063` `15×` as list delimiter!) | Our audit: `63` is an `ANTHRO`-locked **Slot-3 outer suffix** (`rel=0.876, H_c3_z=-3.68`), not a head noun; Poker unencoded | `CONFLICT_SLOT3_SUFFIX_AND_UNENCODED` |
| **`040+445/16+040`** (*Bv2×Pv11*) | Tests `ru`/`a` complement vs postverbal particle (p. 265) | Obliterated / unique in `Pv11` | Author explicitly rejects as inconclusive | `INCONCLUSIVE_BY_AUTHOR` |
| **`280`** (*Turtle*) | Checks Barthel 1962 *honu* = '30' / 'full' (pp. 266–267) | `280=81/125` | Author explicitly rejects coercive informant data | `REJECTED_BY_AUTHOR` |
| **`711` vs `711x`** (*Fishing Line Up/Down*) | Incomplete substitution → opposite word-signs (`up/down`, pp. 251–253) | `711=45/63` (no `x` tag in `kohaumotu`) | Converges with Valério (`?rava`) & our BT `#2` Slot-3 outer suffix (`bt=+3.609`) | `AGREEMENT_DIRECTIONAL_PAIR` |
| **`530, 021-530, 020-010, 010-079`** *(cross-ref JSO 134 via de Souza/WAVE38B)* | `TITLE1–3` slots after `76` (`ko`) on `I/T` (p. 271 ref) | `ALL_25`: `020→010` lig **`27/5`**, `010→079` lig **`9/5`**, `021→530` `2× (Ia02, Ia06)` | **`DEDUP_10` Narrative reverses `010→079` to `0 Fwd / 5 Bwd` lig (`079.010`)!** | `STAFF_PASSES__NARRATIVE_REVERSES` |

### Key Takeaway for Next-Stage Research
All three P0 papers converge on **the exact structural boundaries our pure-stdlib Round 1–2 pipeline independently discovered**:
1. Rongorongo's basic sign inventory (`~125–130`), reduplication profile (`0.3/1k` intra-block `ABAB`, `6×` `040` runs), and missing pre-nuclear TAM/articles **disfavor a pure ~50-sign CV syllabary** and align with **morphemic / logographic + productive post-nuclear morphology** (`HEAD→Slot1→Slot2→Slot3`, `BE_bwd >> BE_fwd`).
2. **Sign `711`** is a standout candidate for cross-reading verification: independently flagged as a **Slot-3 outer suffix (`bt=+3.609, 95.1%` outer)** in our blind CV ranker *and* as a **postverbal intensifier (`?rava`)** by Valério (2024).
3. **Never conflate `horley_encoding.py` with raw Barthel/CEIPP** — doing so fabricates `040→200` (`0` raw vs `26` Horley), erases `043` vs `040`, masks `008` vs `081`, masks `079` vs `078`, masks `088` vs `087`, and inflates Staff `I` repetition rates **~3×**. Future decipherment tests must run on **both** verified 3D/Horley (2021) transcriptions **and** raw CEIPP XMLs simultaneously.
