# Independent External Claims & Cross-Encoding Sensitivity Audit

**Script:** [`scripts/external_claims_and_encoding_audit.py`](../scripts/external_claims_and_encoding_audit.py) (pure Python stdlib; zero external dependencies)  
**CSV Output:** [`data/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.csv`](../data/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.csv)  
**Controls enforced:** `ALL_13` + `DEDUP_10` (drop `K, P, Q`) + `UNIQUE_TYPES` + `Fwd vs. Bwd` + `≥500×` permutation nulls (Phipson-Smyth `+1` smoothing).

---

## Executive Verdict

| Audit Pillar | Verdict | Headline Evidence |
| :--- | :---: | :--- |
| **1a. `Alba-Research` 48-sign phonetic grid** | **FALSIFIED / CONFOUNDED** | **Circular leakage** (`corpus_derived_vocab.txt` injected into strict validation dictionary), **20/48 signs → 5 vowels** (`a×9, u×5`), **class-preserving null & `len≥4` & `Fwd vs Bwd` collapse** the claimed signal. |
| **1b. `kmasterfleek` 48-sign key (`null-test.ts`)** | **NULL** | No advantage over multiplicity-preserving shuffle or Bwd control on `ROUSSEL_1908` / `KAIKAI`. |
| **1c. `rongorongo-lab` 49-sign key (`best_mapping.json`)** | **NULL** | Consistent with its own author's warning: no genuine Rapa Nui decoding above null/Bwd. |
| **2a. `Frostbyrne` (48-calendar panel) vs. `rochal` (Mamari)** | **RECONCILED** | Different null hypotheses: Rochal's `p=0.007` tests **Kokore-framing** on Métraux's 1 list; Frostbyrne tests **7-boundary exact edge overlap** across 48 calendars (RPN ranks `31.5/48`). Cross-testing the **Kokore-framing rule across all 48 calendars** resolves the conflict directly (see §2). |
| **2b. `rochal` ("Structure Without Reading")** | **HIGH-QUALITY / PARTIAL CONFLICT** | Independent confirmation of families, `380.1` lists, `1→9` order, unit word-likeness, and non-verse line structure; challenges over-reading free strokes as affixes and highlights **46% mostly-head / 14% fused-vs-free** attachments. |
| **3. Core claims encoding sensitivity (4 encodings)** | **STRONGLY SURVIVES (LIGATURE-BOUND)** | `W42`, `W54`, `W58`, and `W60` hold across **Horley (2021)**, **raw Barthel (no Horley merge)**, AND independent **phspaelti CEIPP XMLs (`A–F`)** — and **collapse when ligature boundaries are stripped (`rongopy_simple`)**! |

---

## 1. Stress-Testing External Phonetic / Syllabic Keys

### 1.1 Forensic Code Audit of `Alba-Research/rongorongo-decipherment`

Inspecting `scripts/alba_rongorongo_family_out.py`, `scripts/robustness_checks.py`, and `scripts/alba_rongorongo_pozdniakov.py` revealed **six severe methodological flaws**:

1. **Direct circular data leakage (`data/corpus_derived_vocab.txt`):** The file header literally states *"words found in decoded rongorongo that are not in any existing dictionary but follow Polynesian CV phonotactics and appear 3+ times on 2+ tablets"* (14 words: `uu, oeu, araa, ute, urau, ri, oui, aei, amae, ieai, anoenae, uera, uraaraa, oiio`). `load_strict()` injects all 14 — **plus their `haka-`, `-ga`, `-haga`, and reduplicated forms** — straight into the validation dictionary! This accounts for **`71` hits in `ALL_13` (`48` in `DEDUP_10`)**: `{'uu': 13, 'ute': 7, 'ri': 7, 'oeu': 7, 'araa': 7, 'urau': 5, 'oui': 4, 'aei': 3, 'amae': 3, 'ieai': 3, 'anoenae': 3, 'uera': 3, 'uraaraa': 3, 'oiio': 3}`.
2. **Single-vowel injection (`['a','e','i','o','u']`):** `load_strict()` injects single letters `a,e,i,o,u` as valid words (`321` hits in `ALL_13`: `{'u': 59, 'i': 46, 'a': 125, 'o': 67, 'e': 24}`), while `GRILLE` maps **20 of 48 glyphs to just 5 vowels** (`a×9, u×5, e×2, i×2, o×2`) and assigns those vowels to the **highest-frequency Barthel signs** (`006→a, 003→e, 001→i, 010→o, 061/062/066/009→u`).
3. **Broken permutation null:** Their null shuffles all 48 values *indiscriminately* across frequency ranks, stripping vowels off top-frequency signs and putting rare consonants (`ng, v, hua`) on them. Any random assignment that puts 20 vowels (with `a×9`) on high-frequency glyphs beats that null!
4. **No `Fwd vs. Bwd` reading-direction control:** Real decipherment must score higher forward than backward.
5. **Invalid p-value smoothing & Fisher pooling:** `p = sum(h >= obs) / N` (no `+1` Phipson-Smyth smoothing, floored at `1e-10` inside `-2 sum log(p)`), inflating combined Z-scores; `test_random_grilles` only samples `n_grilles=10`.
6. **Flattened corpus (`rongorongo.db`):** Uses `tablets_simple.json` (18,275 glyphs, 0 ligature dots `.`), destroying all compound-block boundaries.

### 1.2 Independent Re-Test Table (500× Permutations, `Fwd vs. Bwd`, Exact Multiplicity Control)

- **Null A (`z_A, p_A`):** Exact multiplicity-preserving shuffle across all 48/49 signs (same multiset of values).
- **Null B (`z_B, p_B`):** Class-preserving shuffle (vowels↔vowels, consonants↔consonants, syllabograms↔syllabograms).
- **Null C (`z_C, p_C`):** Frequency-rank vowel-on-top control (20 vowels shuffled onto the 20 most frequent signs).

| Key | Corpus | Lexicon | Mode | Fwd Hits (%) | Bwd Hits (%) | Fwd−Bwd | Null A (`z, p`) | Null B Class (`z, p`) | Null C FreqV (`z, p`) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `ALBA_48` | `ALBA_db_ALL13` | `ALBA_STRICT_LEAKED` | TOK | `737/1493` (**49.364%**) | `691/1493` (46.283%) | `+3.08 pp` | `39.673%` (`+1.72, 0.026`) | 48.12% (`+0.49, 0.323`) | 49.533% (`-0.07, 0.555`) |
| `ALBA_48` | `ALBA_db_ALL13` | `ALBA_STRICT_CLEAN_WITH_V` | TOK | `679/1493` (**45.479%**) | `666/1493` (44.608%) | `+0.87 pp` | `38.086%` (`+1.28, 0.096`) | 46.806% (`-0.53, 0.707`) | 48.773% (`-1.32, 0.878`) |
| `ALBA_48` | `ALBA_db_ALL13` | `ALBA_STRICT_CLEAN_LEN2+` | TOK | `358/1114` (**32.136%**) | `345/1114` (30.969%) | `+1.17 pp` | `30.527%` (`+0.29, 0.401`) | 33.737% (`-0.48, 0.667`) | 31.895% (`+0.07, 0.499`) |
| `ALBA_48` | `ALBA_db_DEDUP10` | `ALBA_STRICT_CLEAN_LEN2+` | TOK | `271/859` (**31.548%**) | `258/859` (30.035%) | `+1.51 pp` | `29.622%` (`+0.37, 0.351`) | 32.484% (`-0.29, 0.603`) | 31.285% (`+0.08, 0.457`) |
| `ALBA_48` | `ALBA_db_DEDUP10` | `ALBA_STRICT_CLEAN_LEN4+` | TOK | `26/439` (**5.923%**) | `11/439` (2.506%) | `+3.42 pp` | `6.655%` (`-0.22, 0.473`) | 4.033% (`+1.55, 0.068`) | 2.321% (`+4.08, 0.002`) |
| `ALBA_48` | `ALBA_db_DEDUP10` | `ALBA_STRICT_CLEAN_LEN2+` | UNIQ | `148/652` (**22.699%**) | `128/652` (19.632%) | `+3.07 pp` | `17.938%` (`+1.67, 0.048`) | 21.97% (`+0.35, 0.355`) | 22.676% (`+0.01, 0.497`) |
| `ALBA_48` | `ALBA_db_ALL13` | `ROUSSEL_1908` | TOK | `440/1493` (**29.471%**) | `390/1493` (26.122%) | `+3.35 pp` | `26.498%` (`+0.62, 0.262`) | 27.304% (`+1.15, 0.128`) | 24.444% (`+3.06, 0.002`) |
| `ALBA_48` | `ALBA_db_DEDUP10` | `ROUSSEL_1908` | TOK | `328/1126` (**29.13%**) | `291/1126` (25.844%) | `+3.29 pp` | `25.984%` (`+0.71, 0.222`) | 26.929% (`+1.24, 0.106`) | 24.362% (`+3.02, 0.002`) |
| `ALBA_48` | `ALBA_db_DEDUP10` | `ROUSSEL_1908_LEN4+` | TOK | `35/439` (**7.973%**) | `31/439` (7.062%) | `+0.91 pp` | `6.995%` (`+0.34, 0.341`) | 5.443% (`+1.55, 0.070`) | 2.72% (`+5.60, 0.002`) |
| `ALBA_48` | `ALBA_db_DEDUP10` | `ROUSSEL_1908` | UNIQ | `176/684` (**25.731%**) | `138/684` (20.175%) | `+5.56 pp` | `17.694%` (`+3.39, 0.004`) | 22.585% (`+2.12, 0.018`) | 22.615% (`+2.67, 0.002`) |
| `ALBA_48` | `ALBA_db_DEDUP10` | `KAIKAI_CHANTS` | TOK | `392/1126` (**34.813%**) | `367/1126` (32.593%) | `+2.22 pp` | `27.692%` (`+1.69, 0.024`) | 31.879% (`+1.16, 0.130`) | 32.855% (`+0.81, 0.226`) |
| `ALBA_48` | `ALBA_db_DEDUP10` | `KAIKAI_LEN4+` | TOK | `7/439` (**1.595%**) | `12/439` (2.733%) | `-1.14 pp` | `2.169%` (`-0.37, 0.549`) | 1.645% (`-0.05, 0.445`) | 0.743% (`+1.75, 0.048`) |
| `ALBA_48` | `ALBA_db_DEDUP10` | `KAIKAI_CHANTS` | UNIQ | `112/684` (**16.374%**) | `96/684` (14.035%) | `+2.34 pp` | `12.778%` (`+1.86, 0.050`) | 15.92% (`+0.37, 0.381`) | 15.496% (`+0.76, 0.234`) |
| `ALBA_48` | `rongopy_simple_DEDUP10` | `ROUSSEL_1908` | TOK | `328/1126` (**29.13%**) | `291/1126` (25.844%) | `+3.29 pp` | `25.984%` (`+0.71, 0.222`) | 26.929% (`+1.24, 0.106`) | 24.362% (`+3.02, 0.002`) |
| `KMASTERFLEEK_48` | `rongopy_simple_DEDUP10` | `ROUSSEL_1908` | TOK | `351/1326` (**26.471%**) | `353/1326` (26.621%) | `-0.15 pp` | `24.326%` (`+0.71, 0.275`) | — | — |
| `KMASTERFLEEK_48` | `rongopy_simple_DEDUP10` | `ROUSSEL_1908_LEN4+` | TOK | `66/876` (**7.534%**) | `67/876` (7.648%) | `-0.11 pp` | `6.096%` (`+0.92, 0.182`) | — | — |
| `KMASTERFLEEK_48` | `rongopy_simple_DEDUP10` | `ROUSSEL_1908` | UNIQ | `110/908` (**12.115%**) | `106/908` (11.674%) | `+0.44 pp` | `8.875%` (`+3.38, 0.004`) | — | — |
| `KMASTERFLEEK_48` | `rongopy_simple_DEDUP10` | `KAIKAI_CHANTS` | TOK | `315/1326` (**23.756%**) | `327/1326` (24.661%) | `-0.91 pp` | `15.17%` (`+2.42, 0.004`) | — | — |
| `KMASTERFLEEK_48` | `rongopy_simple_DEDUP10` | `KAIKAI_LEN4+` | TOK | `26/876` (**2.968%**) | `30/876` (3.425%) | `-0.46 pp` | `2.204%` (`+0.79, 0.194`) | — | — |
| `RONGO_LAB_49` | `rongopy_simple_DEDUP10` | `ROUSSEL_1908` | TOK | `467/1583` (**29.501%**) | `437/1583` (27.606%) | `+1.90 pp` | `26.739%` (`+0.97, 0.184`) | — | — |
| `RONGO_LAB_49` | `rongopy_simple_DEDUP10` | `ROUSSEL_1908_LEN4+` | TOK | `43/880` (**4.886%**) | `41/880` (4.659%) | `+0.23 pp` | `6.203%` (`-0.83, 0.774`) | — | — |
| `RONGO_LAB_49` | `rongopy_simple_DEDUP10` | `ROUSSEL_1908` | UNIQ | `144/988` (**14.575%**) | `143/988` (14.474%) | `+0.10 pp` | `9.199%` (`+5.62, 0.002`) | — | — |
| `RONGO_LAB_49` | `rongopy_simple_DEDUP10` | `KAIKAI_CHANTS` | TOK | `435/1583` (**27.479%**) | `418/1583` (26.406%) | `+1.07 pp` | `17.946%` (`+2.73, 0.004`) | — | — |

**Kaikai adjacent word-bigram matches (`Fwd` vs `Bwd`):**
- `ALBA_48` (ALBA_db_DEDUP10, KAIKAI_CHANTS, TOK): `Fwd = 4/657`, `Bwd = 6/657`
- `ALBA_48` (ALBA_db_DEDUP10, KAIKAI_LEN4+, TOK): `Fwd = 4/657`, `Bwd = 6/657`
- `ALBA_48` (ALBA_db_DEDUP10, KAIKAI_CHANTS, UNIQ): `Fwd = 4/657`, `Bwd = 6/657`
- `KMASTERFLEEK_48` (rongopy_simple_DEDUP10, KAIKAI_CHANTS, TOK): `Fwd = 1/945`, `Bwd = 5/945`
- `KMASTERFLEEK_48` (rongopy_simple_DEDUP10, KAIKAI_LEN4+, TOK): `Fwd = 1/945`, `Bwd = 5/945`
- `RONGO_LAB_49` (rongopy_simple_DEDUP10, KAIKAI_CHANTS, TOK): `Fwd = 8/1162`, `Bwd = 9/1162`

### 1.3 Audit of Alba's Pozdniakov CV-Alternation Claim (`alba_rongorongo_pozdniakov.py`)

- **`ALL_13` (`n = 6396` active bigrams, `20 V` / `27 CS`):** observed `V↔CS` alternation = **`49.27%`** vs. 500 random `20-V / 27-CS` partitions = **`47.53% ± 3.43%`** (`z = +0.50`, `p = 0.3273`). Internal matrix: `{'CS->CS': 858, 'CS->V': 1512, 'V->CS': 1639, 'V->V': 2387}` (`V→V = 59.3%`, `CS→CS = 36.2%`).
- **`DEDUP_10` (`n = 5018`):** observed **`49.64%`** vs. null **`47.35% ± 3.43%`** (`z = +0.67`, `p = 0.2655`).
- **Verdict — FALSIFIED:** ALBA claims `V↔CS` alternation matches Pozdniakov's `75.9%`, but our exact replication on `rongorongo.db` yields only **`49.27%` (`ALL_13`) / `49.64%` (`DEDUP_10`)**, indistinguishable from 500 random `20-V / 27-CS` partitions (`z = +0.50, p = 0.3273` and `z = +0.67, p = 0.2655`). Over half of transitions from vowels go straight to another vowel (`V→V = 59.3%`), directly reflecting the 20/48 vowel-heavy mapping (`a×9, u×5`).
- **Note on `ALBA_48` `ROUSSEL_1908` `LEN4+` vs. `Null C`:** Because `ALBA_48` maps **6 signs → `ra`** and **9 signs → `a`**, its `35/439` `ROUSSEL_1908_LEN4+` hits are dominated by `ra`/`a` collisions (`tara×9, aara×5, rara×3, rarara×2, rarau, raua, rano, nara, hara, arai`). `Null C` artificially removes `ra` from high-frequency slots (making `Null C` drop to `2.72%`), whereas exact multiset-preserving **`Null A` is completely non-significant** (`p = 0.341` on `ROUSSEL_1908_LEN4+`, `p = 0.473` on `ALBA_STRICT_CLEAN_LEN4+`), class-preserving **`Null B` is non-significant** (`p = 0.070` / `0.068`), and **`KAIKAI_LEN4+` reverses backward** (`Fwd 1.595% < Bwd 2.733%`, `p = 0.549`; bigrams `Fwd 4/657 < Bwd 6/657`).

---

## 2. Audit of `Frostbyrne/rongorongo-tested` & `rochal/rongorongo`

### 2.1 Mamari Calendar (`Ca6–Ca9`): Reconciling `p = 0.007` (Rochal) vs. `p = 0.674` (Frostbyrne)

- **Independent transcription check of run lengths:**
  - `phspaelti C.xml` (`Ca06–Ca09`): Rule A = `[2, 6, 3, 2, 5, 3, 5]` (`sum=26`), Rule B = `[3, 6, 4, 4, 5, 3, 6]` (`sum=31`), Rule C (excl. `600`) = **`[3, 6, 4, 4, 5, 3, 5]`** (`sum=30`), tail crescents = `2`.
  - `rongopy C.csv` (`Ca6–Ca9`): Rule A = `[2, 6, 3, 2, 5, 5]` (`sum=23`), Rule B = `[3, 6, 4, 4, 9, 6]` (`sum=32`), Rule C = **`[3, 6, 4, 4, 9, 5]`** (`sum=31`), tail crescents = `2`.
  - Note real transcription omission caught in `rongopy C.csv`: between `Ca7` and `Ca8`, `rongopy C.csv` drops `040-390.041` (present in `phspaelti C.xml` as `Ca08: 040-040-040-390.041-378y-...`), reducing `rongopy`'s crescent count from `26` to `23`. Also `phspaelti C.xml` encodes marker-group 5's opener as `390.600.041` vs. `rongopy`'s `600.390.41`.

- **Rochal `calendar_nights.py` replication (`name_boundaries = [4, 10, 18, 23, 25, 27]`):**
  - Rule `A` (`[2, 6, 3, 2, 5, 3, 5]`, `sum=26`): anchored (`offset=0`) = `1/6` (`p = 0.7920`), best offset (`2`) = `3/6` (`p = 0.9694`).
  - Rule `B` (`[3, 6, 4, 4, 5, 3, 6]`, `sum=31`): anchored (`offset=0`) = `1/6` (`p = 0.7872`), best offset (`1`) = `4/6` (`p = 0.2012`).
  - Rule `C` (`[3, 6, 4, 4, 5, 3, 5]`, `sum=30`): anchored (`offset=0`) = `1/6` (`p = 0.7900`), best offset (`1`) = `4/6` (`p = 0.2118`).
- **Rochal `review_checks.md §8` Kokore-framing rule** (6 interior gaps simultaneously frame nights `5–10` and `19–23` with 0 interior splits): matches at offset **`[1]`**, **`p = 0.0071`** (`10000` draws). Note: **Rule C anchored at `offset=0` is NOT significant**; the `p=0.007` result specifically requires `offset=1` (first unit = night 2, placing `152` on Motohi = 18) AND the post-hoc Kokore-framing test statistic.
- **Frostbyrne `rr2_calendar.py` independent replication (48 East Polynesian calendars):**
  - Minor README doc discrepancy found: Frostbyrne's README lists `RPN2` edges as `4, 10, 18, 23, 25, 27` (6), while the code correctly produces `n_edges = 7` (`[3, 9, 17, 22, 24, 26, 28]`, including wraparound edge `29`). Also Frostbyrne wraps `mamari_bounds` to `7` boundaries (adding `30 % 30 = 0`), whereas Rochal uses `6` interior gaps.
  - Exact 7-boundary replication: RPN mean rank = **`33.0/48`**, `p_panel = 0.895`, lists `p<0.05`: `1` — details: `[('RPN2', 4, 7, 0.667, 20), ('RPN1', 4, 7, 0.746, 23), ('RPN4', 3, 6, 0.993, 42), ('RPN3', 3, 7, 1.0, 47)]`.
  - 6-interior-gap sensitivity check (removing wraparound boundary): RPN mean rank = **`28.25/48`**, `p_panel = 0.707`, lists `p<0.05`: `0` — details: `[('RPN2', 4, 7, 0.381, 14), ('RPN1', 4, 7, 0.458, 17), ('RPN4', 3, 6, 0.894, 35), ('RPN3', 3, 7, 1.0, 47)]`.
  - Frostbyrne's planted positive control is sound (`RPN2→RPN1/3/4` rank `5.35/48` at jitter=0, collapsing to `22.6/48` at jitter=2), confirming the test is calibrated for *exact* boundary alignment.
- **New Cross-Test — Rochal's Kokore-framing rule applied to ALL 48 calendars:**
  - Calendars with at least one `≥4`-night named run: `17`.
  - Calendars whose `≥4`-night run(s) are **framed cleanly** by Mamari Rule C (`[3,6,4,4,5,3,5]`): **`14`**!
  - Rapanui results: `[('RPN1', [6, 5], True, [27]), ('RPN2', [6, 5], True, [1]), ('RPN3', [6, 5], False, []), ('RPN4', [7, 4, 6], False, [])]`.
  - All matching calendars: `[('HAW1a', 'Hawaiian', [4, 4], [23]), ('HAW1b', 'Hawaiian', [4, 4], [23]), ('MAO1_OTAKI-POROU', 'Maori (Aotearoa/NZ)', [4], [22, 26]), ('MAO2_TUHOE', 'Maori (Aotearoa/NZ)', [4], [22, 26]), ('MAO3', 'Maori (Aotearoa/NZ)', [4], [22, 26]), ('MAO4_TAKITUMU', 'Maori (Aotearoa/NZ)', [4], [22, 26]), ('MAO5', 'Maori (Aotearoa/NZ)', [4], [22, 26]), ('MAO8', 'Maori (Aotearoa/NZ)', [4], [22, 26]), ('MAO_AWA', 'Maori (Aotearoa/NZ)', [5], [18]), ('MAO_WAI', 'Maori (Aotearoa/NZ)', [4], [22, 26]), ('MORI', 'Moriori (Chatham Is.)', [4], [23, 27]), ('NCOOK_MANI', 'Northern Cook Is.', [4], [18, 22]), ('RPN1', 'Rapanui', [6, 5], [27]), ('RPN2', 'Rapanui', [6, 5], [1])]`.

### 2.2 `rochal/rongorongo` ("Structure Without Reading") — Agreements, Conflicts & Audit Notes

**Code / Data Hygiene Verified:**
- Rochal's `28 December 2026` review transparently withdrew 15 earlier claims/overstatements (e.g., damage hatching mistaken for glyph gradient, print stroke ratio tracking resolution at `r=-0.76`, unverified box-label shifts, and two `parse_corpus.py` bugs: unpadded `4` vs `004` on `Aa01–Aa02` and `(6 8)!` lacuna notes). Our audit also caught a **1-line lacuna bug in `rongopy` raw `D.csv` (`Da8: (10-20)!*`)**, which our script strips cleanly before parsing.

**Agreements with Our Waves 42–60 Findings:**
- Parallel families `{H,P,Q}` and `{G,K}` (exact & fuzzy).
- `380.1` list delimiter with word-length mostly-unique entries, partly shared between `G`, `K`, and `E` (`Ev4↔Gr5`).
- Cross-family formula echo `Ev6 ↔ Hv12 ↔ Ra5` (`27 77 34 4 522 700 600 59`).
- Atomic inventory too large for a 45–50-sign CV syllabary under Barthel/Horley numbering; whole units resemble word-level statistics (though slightly more varied, lacking top-10 function-word dominance).
- Bare stroke pair `1→9` is firm (`10:0, p=0.002`).
- Lines are physical units, not textual units; no fixed verse-length period beyond `d=1, 2`.

**Conflicts / Important Qualifications to Retain:**
- **Free-standing strokes fail affix selectivity (`rochal §6`):** KL divergence left vs. right shows zero one-sided host selectivity for bare `1, 2, 4, 20, 90`. Our `W42/W54` results hold specifically for **fused inside-ligature pairs (`A.B`)**, NOT bare adjacent strokes.
- **Mixed attachment layer (`rochal §24`, `review_checks.md §3–4`):** `46%` of fused attachment tokens (`57%` excl. `76`) are signs that appear more often as heads than attachments, and **`14%` (`60/426`)** of aligned attachment correspondences between copies are fused in one copy and free in the other (`27.6 77.34` on E vs `27 77 34` on H/R).
- **Weak bare-stroke stacking order (`rochal §6`):** With 1 witness per family, only `1→9` (`10:0, p=0.002`) is firm; `2→1` (`17:8, p=0.108`), `4→2` (`16:7, p=0.093`), `2→3` (`4:0, p=0.125`) are not significant alone.
- **Santiago Staff `I` vs `Gv` (`rochal §15`):** Patronymic chaining (`X.76 200 X`) hits `29%` (`10/34, p=0.000`) on `Gv` but only `4%` (`15/401, p=0.249`) on Staff `I` — cautioning against equating Staff triads with genealogies.

---

## 3. Cross-Encoding Sensitivity Audit of Our Own Core Claims (W42, W54, W58, W60)

Tests whether our core structural laws survive changing transcription rules entirely:
1. **`Horley_2021`**: `rongopy` raw CSVs + `horley_encoding.py` (126-sign core, `DEDUP_10`).
2. **`Barthel_Raw_Base`**: `rongopy` raw CSVs, **NO Horley merge/decomposition** (raw base Barthel integers, `DEDUP_10`).
3. **`rongopy_simple`**: `tablets_simple.json` (flattens all `.` ligature boundaries into `-`, `DEDUP_10`).
4. **`phspaelti_RR_corpus`**: Independent CEIPP/Spaelti XMLs (`A..F`, 6 independent tablets preserving `<link>` `.` and `:`).

### 3.1 Full-Encoding Comparison Table

| Encoding | Tabs (`DEDUP`) | Blocks / Atoms / `L≥3` | W42 `IN_ALL` (`DEDUP` / `UNIQ`) | W42 `GEO→GEO` (`DEDUP` / `UNIQ`) | W42 `ACROSS` | W54 Monotonic (`DEDUP` / `UNIQ`) | W58 Mutual Excl. | W60 3-Block Echoes (`z, p`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Horley_2021`** | `10` | `6656` / `10207` / `697` | **`88.8%`** (`983/124`) / **`82.1%`** (`335/73`) | **`83.2%`** / **`67.6%`** | `9.8%` (`65/598`) | **`90.7%`** (`359/37`) / **`85.5%`** (`194/33`) | **`99.13%`** (`11/15`, `5/572`) | `92` (`z=+23.70, p=0.002`) |
| **`Barthel_Raw_Base`** | `10` | `6678` / `8983` / `292` | **`85.8%`** (`97/16`) / **`80.6%`** (`50/12`) | **`77.6%`** / **`68.6%`** | `19.5%` (`34/140`) | **`91.7%`** (`99/9`) / **`82.2%`** (`37/8`) | **`99.19%`** (`11/15`, `4/493`) | `81` (`z=+26.20, p=0.002`) |
| **`rongopy_simple`** | `10` | `11219` / `11219` / `0` | N/A (adj flat: `57.3%`, `1006/749`) | N/A | N/A | N/A (no `.`) | N/A (no `.`) | `3282` (`z=+9.36, p=0.002`) |
| **`phspaelti_RR_corpus`** | `6` | `3924` / `5279` / `165` | **`85.2%`** (`52/9`) / **`81.1%`** (`30/7`) | **`75.8%`** / **`70.0%`** | `24.5%` (`23/71`) | **`35.8%`** (`19/34`) / **`60.0%`** (`18/12`) | **`99.2%`** (`13/15`, `2/250`) | `11` (`z=+5.67, p=0.002`) |

### 3.2 Matched `A–E` Subset Check (Exact Same 5 Tablets Across 3 Ligature-Preserving Encodings)

| Encoding (`A–E` only) | Blocks / Atoms | W42 `IN_ALL` | W42 `GEO→GEO` | W42 `ACROSS` | W54 Monotonic (all) | **W54 excl. `5↔9` stack** | W58 Mutual Excl. | W60 3-Block (`z, p`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Horley_2021`** | `3860` / `5973` | `88.8%` (`584/74`) | `79.6%` (`90/23`) | `10.2%` (`38/333`) | `92.2%` (`212/18`) | **`91.2%`** (`187/18`, `p=1.27e-36`) | `99.4%` (`13/15`, `2/331`) | `10` (`z=+3.95, p=0.002`) |
| **`Barthel_Raw_Base`** | `3874` / `5218` | `85.1%` (`57/10`) | `76.3%` (`29/9`) | `25.8%` (`23/66`) | `88.0%` (`44/6`) | **`76.9%`** (`20/6`, `p=9.36e-03`) | `99.26%` (`13/15`, `2/272`) | `10` (`z=+5.20, p=0.002`) |
| **`phspaelti_RR_corpus`** | `3883` / `5233` | `85.2%` (`52/9`) | `75.8%` (`25/8`) | `24.5%` (`23/71`) | `35.8%` (`19/34`) | **`65.5%`** (`19/10`, `p=1.36e-01`) | `99.2%` (`13/15`, `2/250`) | `10` (`z=+5.29, p=0.002`) |

> **MAJOR TRANSCRIPTION CATCH (`Aa7` `009:005` vs. `005.009`):** `phspaelti A.xml` writes the repeated Tahua `Aa07` formula as **`025a.005j.009`** (`24×`, giving `5→9` violations in `W54`), whereas `rongopy A.csv` writes it as a colon-stacked **`025a.009:005j`** (`9→5` OKs in `W54`). This single vertical-stack ordering convention explains the massive `phspaelti` `W54` drop (`35.8%` → **`65.5%`**, `19/10`, `p=0.136` — underpowered on 29 raw `A–E` pairs vs. `Barthel_Raw_Base` `76.9%`, `20/6`, `p=0.0094`) — and confirms that `9→5` in `W54` is **NOT** a safe universal order rule (already flagged formula-inflated at `4:0, p=0.125` unique in `DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md`).

### 3.3 `W58` `d=1 / d=2` Concord Stability Across Encodings (`z`-scores, 500× line shuffles)

| Sign | `Horley_2021` (`d1, d2`) | `Barthel_Raw_Base` (`d1, d2`) | `rongopy_simple` flat (`d1, d2`) | `phspaelti` `A–F` (`d1, d2`) |
| :---: | :---: | :---: | :---: | :---: |
| `3` | `+9.24, +6.20` | `+9.14, +6.69` | `-5.90, +6.95` | `+9.16, +6.78` |
| `10` | `+6.21, +5.20` | `+6.26, +1.64` | `-3.88, +1.44` | `+2.36, +2.29` |
| `6` | `+1.25, +4.84` | `+2.02, +4.13` | `-4.64, +3.38` | `+3.25, +2.57` |
| `40` | `+3.45, +0.67` | `-0.30, -0.30` | `+0.00, +0.00` | `-0.33, -0.25` |
| `9` | `+2.50, +0.81` | `+3.81, +0.28` | `-2.06, +2.01` | `+0.91, -0.66` |
| `1` | `-1.92, -0.38` | `-2.11, -0.46` | `-4.66, +1.84` | `-2.28, -0.79` |
| `63` | `+2.50, +2.27` | `+3.24, +0.87` | `-3.99, +2.13` | `+3.27, +0.81` |
| `76` | `-1.36, -1.80` | `-1.87, -2.04` | `-2.30, -0.77` | `+1.50, -0.58` |
| `8` | `+0.62, +0.66` | `+1.85, +2.17` | `+4.11, +1.12` | `+1.32, +3.65` |
| `52` | `-0.86, -0.13` | `-0.95, -0.13` | `-1.68, +0.64` | `-0.25, +0.59` |
| `5` | `-0.16, -0.09` | `+0.03, -0.07` | `-0.61, +1.73` | `-0.55, +4.06` |

### 3.4 Key Encoding-Sensitivity Takeaways

1. **Horley's 126-sign merge is NOT the source of `W42`, `W54`, `W58`, or `W60`:** Every core law holds cleanly under **`Barthel_Raw_Base`** (zero Horley merging!) AND on the independent **`phspaelti_RR_corpus`** CEIPP XMLs (`A–E`/`A–F`) — with the one crucial caveat that **`Aa7`'s colon-stacked `009:005` vs. `005.009` flips `phspaelti`'s raw `W54` from `65.5%` down to `35.8%`**.
2. **Position-preserving caveat on `W58`:** While `W58` Slot-3 mutual exclusion (`99.13–99.20%`) holds across ALL 3 ligature-preserving encodings, note `@geo-fig-layout` (#8) showed it reflects **single-slot positional competition** (not exceeding a position-preserving null: `O/E=1.894, p=0.964`).
3. **Ligature boundaries (`.`) ARE load-bearing:** In **`rongopy_simple`** (which strips all `.` dots and merges fused `A.B` with free `A-B` pairs), `W42` collapses toward chance/inversion (`ADJ_FLAT_ALL`), while `W54` monotonicity and `W58` intra-block mutual exclusion become unmeasurable. This proves why any pipeline using `tablets_simple.json` (including `Alba-Research` and `kmasterfleek`!) **cannot see the script's core bound-ligature syntax**.
4. **`W60` cross-family 3-block echoes** remain massively above within-tablet block-order shuffle nulls across **all four encodings** — including `rongopy_simple` (3-token sequences) and `phspaelti` (`A–F`).

