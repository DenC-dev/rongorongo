# Round 2 Deep Audit: 25-Tablet Corpus & Santiago Staff (`I, Gv, T`)

**Script:** [`scripts/audit_25tablet_and_staff.py`](../scripts/audit_25tablet_and_staff.py) · **CSV:** [`data/SWARM_25TABLET_AND_STAFF_AUDIT.csv`](../data/SWARM_25TABLET_AND_STAFF_AUDIT.csv) (446 rows) · Pure Python stdlib, `SEED=42`, `500×`–`1000×` permutation nulls.

**External Sources Audited:**
- `KubaFracek/rongorongo-decipherment-lab` (MIT License, 2026 Kuba Fracek; CEIPP/Kohau Motu XML + `rongorongo.top` API v1 JSON: 25 transcribed tablets `A–Y`, stub `Z`, 314 lines, 10,716 intact tokens, 14,325 elementary glyphs).
- `jgregoriods/santiago-staff` (mirror of Zenodo `14251061`, companion to de Souza 2024 SocArXiv / **2025 *DSH* 40(4):1126–1142**, `doi:10.1093/llc/fqaf101`, verified locally in `research_materials/downloads/de_souza_2025_dsh_fqaf101.pdf`).

---

## 1. Audit of `KubaFracek/rongorongo-decipherment-lab`

### 1.1 Corpus Format, License, & Exact Reconciliation vs. `rongopy`
- **License & Reproducibility:** Clean MIT license (`LICENSE`), deterministic `seed=42`, frozen blind holdout (`C, I, N, O, V, X, Y` = 26.0% glyphs; cross-split 5-gram overlap `0.14%`), and zero fabricated translations (`exp03`–`exp06` honestly report 0/7 published phonetic keys passing blind holdout and expose their own `reduced_p52` unidirectional splitting artifact against Mycenaean Linear B Greek).
- **Two Corpus Conventions to Flag:**
  1. **All ligature separators (`:`, `;`, `+`) flattened to `.`** in `intact` (`dot=3200, colon=0, plus=0`) — vertical colon-stack ordering differences can affect `SLOT2/SLOT3` tests (cf. Round 1 `Aa7` finding).
  2. **`999` vertical dividers and `000` lacunae are stripped** from `intact` (e.g., on Tablet `I`, losing `999` section bars preserved in `jgregoriods/I.csv`). Tablet `W` has `4` lines / `0` intact tokens; `Z` has `0` lines.

| Tablet | `KubaFracek` toks | `rongopy` toks | Diff | `Kuba` compounds | `rongopy` compounds |
|---|---:|---:|---:|---:|---:|
| `A` | 1347 | 1344 | +3 | 396 | 406 |
| `B` | 936 | 945 | -9 | 283 | 299 |
| `C` | 762 | 757 | +5 | 192 | 196 |
| `D` | 179 | 180 | -1 | 47 | 51 |
| `E` | 646 | 650 | -4 | 215 | 218 |
| `G` | 484 | 486 | -2 | 158 | 164 |
| `H` | 1202 | 1205 | -3 | 347 | 359 |
| `N` | 162 | 164 | -2 | 60 | 61 |
| `R` | 356 | 357 | -1 | 85 | 87 |
| `S` | 589 | 592 | -3 | 144 | 150 |

*(Matches `rongopy` `ga_lstm/tablets/raw/*.csv` within `±1–9` tokens across all 10 independent tablets; `C` is `+5` in KubaFracek, matching the Round 1/2 `rongopy C.csv` `Ca8` omission!)*

**Newly Added Tablets Beyond `rongopy` (`A–S`):**

| Tablet | Name | Lines | Intact toks | Elementary glyphs | Compounds (`.`) | Compound % |
|---|---|---:|---:|---:|---:|---:|
| **`I`** | Santiago Staff | 14 | 1619 | 2280 | 619 | 38.2% |
| **`T`** | Honolulu 1 | 11 | 110 | 145 | 34 | 30.9% |
| **`Y`** | Snuff Box | 13 | 79 | 91 | 12 | 15.2% |
| **`O`** | Boomerang | 7 | 78 | 90 | 11 | 14.1% |
| **`M`** | Great Vienna | 9 | 45 | 48 | 3 | 6.7% |
| **`L`** | Reimiro 2 | 1 | 43 | 49 | 6 | 14.0% |
| **`F`** | Chauvet Fragment | 10 | 41 | 45 | 4 | 9.8% |
| **`X`** | Tangata Manu | 7 | 23 | 24 | 1 | 4.3% |
| **`V`** | Honolulu 3 | 2 | 20 | 26 | 5 | 25.0% |
| **`U`** | Honolulu 2 | 4 | 18 | 22 | 3 | 16.7% |
| **`J`** | Reimiro 1 | 1 | 1 | 2 | 1 | 100.0% |
| **`W`** | Honolulu 4 | 4 | 0 | 0 | 0 | 0.0% |

### 1.2 Independent Stress-Test of KubaFracek's Headline Claims

| Claim (`REPORT.md`) | KubaFracek Reported | Our Audit (`DEDUP_FULL` / `500×` null) | Verdict |
|---|---|---|---|
| Ligature-internal excess MI (`exp01`, `n_shuf=10`) | `0.9249` vs `0.3746` (`2.47×`) | `ALL_25` matched `N=3609`: `0.9236` vs `0.2233` (**`4.14×`**, MM `2.8805` vs `3.6470` = **`0.79×`**); `DEDUP_FULL` matched: **`4.66×`** (MM `0.78×`, `p=0.0020`) | **REAL, BUT OVERSTATED BY `MI_null` & `N`-MISMATCH** (raw MI inside vs across full is `2.680` vs `2.566`; sample-size-matched ratio shrinks!) |
| Mamari `Ca6–Ca9` crescents `041/042` (`exp03`) | `18.21×` vs C, `36.83×` vs other, `p=3.60e-20` | `ALL_25`: `17/154` (`040=28`), `18.21×` vs C (`p=1.30e-10`), `36.83×` vs other (`p=3.60e-20`); `DEDUP_FULL`: `35.76×` (`p=1.04e-19`) | **CONFIRMED** (note: `390.041` followed by `041` yields 17 `041/042` tokens; KubaFracek text says "other 25" meaning 24) |
| Pan-corpus `ABAB` reduplication (`exp02`) | `1.52%` (`218` hits, `150` unique, TTR `0.688`) | `ALL_25`: `1.52%` (`217`, TTR `0.724`, `z=124.0`); `DEDUP_FULL`: **`1.53%`** (`179`, `z=114.6`, `p=0.0020`); `DEDUP_NO_I`: **`1.85%`** (`z=119.7`) | **CONFIRMED** (strong under `DEDUP_FULL` & without `I`; within-line `DEDUP_FULL` = `1.62%`) |
| Tablet `I` step-3 `076` triads (`exp02`) | `56.2%` (`309/550`), `z=+25.85` | `56.18%` (`309/550`) vs null `14.70%`, **`z=+28.17`** (`p=0.0020`) | **CONFIRMED** |
| `exp03`–`exp06` published phonetic keys | `0/7` pass blind holdout; `p52` artifact exposed | Consistent with our Round 1 falsifications (`Alba`, `kmasterfleek`, `rongorongo-lab`); caveat: `exp03` `Tahitian` had `z_SG=+4.55` only caught by `Fwd-Rev` (`+0.006`) | **CONFIRMED** (exemplary negative-result discipline) |

**Critical `reduced_core` Conflation Audit (`DEDUP_FULL`):** KubaFracek's `to_pozdniakov_core` merges several **distributionally distinct** signs:

| Merged Pair | Sign A (`tot`, `I`, `C`, stnd/head/tail) | Sign B (`tot`, `I`, `C`, stnd/head/tail) | Risk |
|---|---|---|---|
| `70<->71` | `70`: 131 (I=32, C=17, 94/12/23) | `71`: 114 (I=90, C=2, 53/31/29) | Conflates distinct contexts |
| `10<->11` | `10`: 222 (I=42, C=22, 2/70/138) | `11`: 93 (I=32, C=4, 57/23/13) | Conflates distinct contexts |
| `41<->42` | `41`: 51 (I=1, C=21, 33/4/14) | `42`: 4 (I=0, C=1, 3/0/0) | Conflates distinct contexts |
| `76<->77` | `76`: 656 (I=554, C=0, 81/12/553) | `77`: 45 (I=2, C=3, 11/6/25) | Conflates distinct contexts |
| `62<->63` | `62`: 78 (I=9, C=8, 2/30/40) | `63`: 90 (I=1, C=2, 42/7/39) | Conflates distinct contexts |

**Sign `076` Concentration (`DEDUP_FULL`):** `I`: 554 (24.3%), `G`: 44 (6.3%), `T`: 31 (21.4%), `H`: 8 (0.5%), `B`: 7 (0.6%), `E`: 5 (0.6%), `A`: 3 (0.2%), `S`: 3 (0.4%)

---

## 2. Core Structural Discoveries on Expanded 25-Tablet Corpus

We tested all five Round 1 structural laws across `CLASSIC_10` (overlapping `rongopy`), `DEDUP_FULL` (22 independent tablets incl. `I, T, M, O, V, U, Y, L, F, X, J`; dropping `K, P, Q`), `DEDUP_NO_I` (21 independent, isolating `I`'s 1,619 tokens), and `ALL_25` (24 non-empty tablets), under **both** `Barthel_Raw_Base` (no Horley merge) and `Horley_Mapped`.

### 2.1 Encoding: `Horley_Mapped`

**W42 `HEAD→SUFF` & `GEO→GEO` (`DIFF_RAW`) + Hardcoded W54 Slot Monotonicity:**

| Subset | Blocks | W42 In (tok) | W42 In (uniq) | W42 Across | `GEO→GEO` DIFF_RAW | W54 tok (uniq) |
|---|---:|---:|---:|---:|---:|---:|
| `CLASSIC_10` | 6638 | 88.4% (953/1078) | 81.5% (317/389) | 10.2% (68/667) | 82.7% (167/202) | 89.5% (325/363) / u:85.0% |
| `DEDUP_FULL` | 8706 | 89.7% (1208/1347) | 82.3% (354/430) | 10.5% (91/870) | 85.2% (207/243) | 91.6% (447/488) / u:85.8% |
| `DEDUP_NO_I` | 7093 | 88.5% (993/1122) | 81.6% (324/397) | 10.3% (71/690) | 83.4% (176/211) | 89.4% (337/377) / u:84.6% |
| `ALL_25` | 10671 | 89.6% (1515/1691) | 81.6% (386/473) | 10.7% (121/1131) | 86.6% (264/305) | 90.7% (563/621) / u:83.2% |
| `I` | 1613 | 95.6% (215/225) | 87.7% (64/73) | 11.1% (20/180) | 96.9% (31/32) | 99.1% (110/111) / u:97.5% |
| `T` | 110 | 90.0% (18/20) | 88.2% (15/17) | 8.3% (1/12) | 100.0% (3/3) | 85.7% (6/7) / u:85.7% |
| `M` | 45 | 100.0% (1/1) | 100.0% (1/1) | 0.0% (0/0) | 100.0% (1/1) | 0.0% (0/0) / u:0.0% |
| `O` | 75 | 100.0% (5/5) | 100.0% (4/4) | 0.0% (0/2) | 100.0% (2/2) | 100.0% (1/1) / u:100.0% |
| `V` | 20 | 0.0% (0/0) | 0.0% (0/0) | 50.0% (1/2) | 0.0% (0/0) | 0.0% (0/0) / u:0.0% |
| `U` | 18 | 100.0% (5/5) | 100.0% (5/5) | 0.0% (0/1) | 100.0% (2/2) | 100.0% (2/2) / u:100.0% |
| `Y` | 79 | 75.0% (3/4) | 75.0% (3/4) | 0.0% (0/1) | 0.0% (0/0) | 50.0% (1/2) / u:50.0% |
| `L` | 43 | 75.0% (3/4) | 75.0% (3/4) | 0.0% (0/2) | 0.0% (0/0) | 100.0% (2/2) / u:100.0% |

**Unsupervised 5-Fold Cross-Tablet CV Bradley–Terry Slot Order (NO hardcoded slots):**

| Subset | ALL | DIFF_RAW | UNIQUE | UNSEEN | `FIG→GEO` | `GEO→GEO` | `FIG→FIG` | `GEO→FIG` | Null | z | Fold ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `CLASSIC_10` | 81.2% (630/776) | 80.2% (453/565) | 78.7% (488/620) | 78.6% (473/602) | 95.3% (243/255) | 79.4% (350/441) | 68.4% (13/19) | 39.3% (24/61) | 49.9% | +15.87 | 0.954 |
| `DEDUP_FULL` | 82.9% (803/969) | 82.3% (604/734) | 80.5% (582/723) | 80.9% (588/727) | 96.8% (275/284) | 81.3% (491/604) | 68.4% (13/19) | 38.7% (24/62) | 50.0% | +19.43 | 0.954 |
| `DEDUP_NO_I` | 81.2% (644/793) | 79.9% (461/577) | 78.5% (496/632) | 78.2% (474/606) | 96.2% (251/261) | 79.4% (358/451) | 57.9% (11/19) | 38.7% (24/62) | 50.2% | +16.67 | 0.954 |
| `ALL_25` | 80.2% (993/1238) | 78.1% (737/944) | 76.7% (696/907) | 74.7% (605/810) | 96.0% (364/379) | 79.0% (573/725) | 76.7% (23/30) | 31.7% (33/104) | 50.1% | +19.37 | 0.922 |

- **Top-10 outer BT signs (`DEDUP_FULL`):** `3` (+3.51, n=121), `76` (+3.35, n=156), `75` (+3.17, n=16), `74` (+2.39, n=34), `711` (+2.31, n=16), `109` (+2.14, n=10), `77` (+2.05, n=13), `37` (+2.03, n=11), `8` (+1.93, n=12), `52` (+1.92, n=18)
- **Out-of-sample transfer (`CLASSIC_10` BT → `NEW_ALL`):** ALL=166/189 (87.8%), DIFF_RAW=146/165 (88.5%), UNSEEN=121/143 (84.6%)
- **Out-of-sample transfer (`CLASSIC_10` BT → `I`):** ALL `151/172` (`87.8%`), DIFF_RAW `136/153` (`88.9%`)
- **Out-of-sample transfer (`CLASSIC_10` BT → `T`):** ALL `6/7` (`85.7%`)

**W58 Mutual Exclusion (`position-FREE` vs. STRICT `(len(tail), pos)`-PRESERVING Null, `500×`):**

| Subset | Sign Set | Excl % (cooc/n) | pos-FREE E (O/E, p) | STRICT `(L,pos)` E (O/E, z, p_low) | Extra Taboo? |
|---|---|---:|---:|---:|---|
| `CLASSIC_10` | `W57_SIX` | 99.25% (4/535) | 14.92 (0.27×, `p=0.0040`) | 3.78 (1.06×, `z=+0.15`, `p=0.6946`) | **NO** (positional only) |
| `CLASSIC_10` | `DISC_TOP6` | 99.55% (2/448) | 12.39 (0.16×, `p=0.0020`) | 1.68 (1.19×, `z=+0.30`, `p=0.8024`) | **NO** (positional only) |
| `DEDUP_FULL` | `W57_SIX` | 99.24% (8/1046) | 34.73 (0.23×, `p=0.0020`) | 7.99 (1.00×, `z=+0.00`, `p=0.6048`) | **NO** (positional only) |
| `DEDUP_FULL` | `DISC_TOP6` | 98.76% (12/966) | 28.18 (0.43×, `p=0.0020`) | 5.15 (2.33×, `z=+3.64`, `p=1.0000`) | **NO** (co-occurs *more* than chance on `I`) |
| `DEDUP_NO_I` | `W57_SIX` | 99.29% (4/564) | 15.95 (0.25×, `p=0.0020`) | 3.79 (1.06×, `z=+0.15`, `p=0.7146`) | **NO** (positional only) |
| `DEDUP_NO_I` | `DISC_TOP6` | 99.58% (2/479) | 10.45 (0.19×, `p=0.0040`) | 1.70 (1.17×, `z=+0.28`, `p=0.7964`) | **NO** (positional only) |
| `ALL_25` | `W57_SIX` | 99.34% (8/1213) | 41.43 (0.19×, `p=0.0020`) | 8.72 (0.92×, `z=-0.29`, `p=0.4830`) | **NO** (positional only) |
| `ALL_25` | `DISC_TOP6` | 98.92% (12/1106) | 32.52 (0.37×, `p=0.0020`) | 5.78 (2.07×, `z=+3.16`, `p=1.0000`) | **NO** (co-occurs *more* than chance on `I`) |

> [!NOTE]
> *Null-stratification check:* `DISC_TOP6` in the strict `(L,pos)` audit used the fixed `DEDUP_FULL` top-6 (`{3,76,75,74,711,109}`); pooling `L=1` tails into `L>=2` positions artificially inflated `pos_E` to `18–57` and was corrected above and in `scripts/audit_25tablet_and_staff.py`.

**W60 Cross-Family 3-Block Echoes & Harris Branching-Entropy Polarity (`LOTO`, dash-stripped):**

| Subset | W60 Echoes (null, z, p) | New-tab echoes | Harris `-PMI` AUC (z, p) | `BE_bwd` | `BE_fwd` | Gap (`bwd-fwd`) | `GEO→GEO` `BE_bwd`/`BE_fwd` | Tabs `bwd>fwd` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `CLASSIC_10` | 88 (23.0, `z=14.2`, `p=0.0020`) | 0 | 0.5900 (`z=14.9`, `p=0.0020`) | **0.6387** | 0.5026 | **+0.1361** | 0.6349/0.4473 | 10/10 (`p=0.0020`) |
| `DEDUP_FULL` | 93 (28.6, `z=12.9`, `p=0.0020`) | 11 | 0.5902 (`z=17.0`, `p=0.0020`) | **0.6273** | 0.5215 | **+0.1058** | 0.5889/0.4641 | 19/20 (`p=0.0000`) |
| `DEDUP_NO_I` | 91 (26.7, `z=13.0`, `p=0.0020`) | 8 | 0.5927 (`z=15.9`, `p=0.0020`) | **0.6383** | 0.5093 | **+0.1289** | 0.6363/0.4455 | 18/19 (`p=0.0001`) |
| `ALL_25` | 106 (37.3, `z=11.8`, `p=0.0020`) | 11 | 0.5974 (`z=20.7`, `p=0.0020`) | **0.6517** | 0.5265 | **+0.1252** | 0.6273/0.4690 | 22/23 (`p=0.0000`) |

- **Per-new-tablet LOTO Harris polarity (`DEDUP_FULL`):** `I`: -PMI=0.538, `bwd/fwd=0.537/0.534` (+0.003, n=1599/962) · `T`: -PMI=0.631, `bwd/fwd=0.485/0.632` (-0.147, n=101/51) · `Y`: -PMI=0.638, `bwd/fwd=0.577/0.558` (+0.019, n=66/20) · `O`: -PMI=0.771, `bwd/fwd=0.718/0.509` (+0.209, n=68/16) · `M`: -PMI=0.744, `bwd/fwd=0.615/0.519` (+0.096, n=39/4) · `L`: -PMI=0.365, `bwd/fwd=0.498/0.377` (+0.121, n=42/11) · `F`: -PMI=0.595, `bwd/fwd=0.591/0.474` (+0.117, n=33/11) · `X`: -PMI=0.853, `bwd/fwd=0.853/0.669` (+0.184, n=17/4) · `V`: -PMI=0.276, `bwd/fwd=0.586/0.559` (+0.026, n=19/8) · `U`: -PMI=0.625, `bwd/fwd=0.832/0.531` (+0.301, n=16/8)
- **Top new-tablet W60 cross-family 3-block echoes:** `40 - 40 - 40` (C:Ca7, H:Hv10, R:Ra2, Y:Ya2) · `700 - 700 - 700` (C:Ca5, G:Gv5, R:Rb4, Y:Yc1) · `2 - 2 - 2` (C:Ca6, D:Da5, I:Ia1) · `4 - 522 - 700.600` (B:Bv12, G:Gr2, M:Ma2) · `522 - 700.600 - 59` (B:Bv12, G:Gr2, M:Ma2)

### 2.2 Encoding: `Barthel_Raw_Base`

**W42 `HEAD→SUFF` & `GEO→GEO` (`DIFF_RAW`) + Hardcoded W54 Slot Monotonicity:**

| Subset | Blocks | W42 In (tok) | W42 In (uniq) | W42 Across | `GEO→GEO` DIFF_RAW | W54 tok (uniq) |
|---|---:|---:|---:|---:|---:|---:|
| `CLASSIC_10` | 6663 | 85.6% (95/111) | 80.0% (48/60) | 19.3% (34/176) | 76.9% (50/65) | 88.5% (69/78) / u:80.0% |
| `DEDUP_FULL` | 8740 | 89.1% (131/147) | 82.6% (57/69) | 18.3% (44/240) | 81.2% (65/80) | 89.7% (78/87) / u:83.3% |
| `DEDUP_NO_I` | 7121 | 86.1% (99/115) | 80.6% (50/62) | 19.1% (34/178) | 77.3% (51/66) | 88.8% (71/80) / u:81.0% |
| `ALL_25` | 10716 | 89.4% (169/189) | 81.7% (67/82) | 18.6% (59/318) | 84.0% (89/106) | 91.5% (108/118) / u:84.9% |
| `I` | 1619 | 100.0% (32/32) | 100.0% (11/11) | 16.1% (10/62) | 100.0% (14/14) | 100.0% (7/7) / u:100.0% |
| `T` | 110 | 100.0% (2/2) | 100.0% (2/2) | 0.0% (0/1) | 100.0% (1/1) | 0.0% (0/0) / u:0.0% |
| `M` | 45 | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) / u:0.0% |
| `O` | 78 | 100.0% (1/1) | 100.0% (1/1) | 0.0% (0/1) | 0.0% (0/0) | 100.0% (1/1) / u:100.0% |
| `V` | 20 | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) / u:0.0% |
| `U` | 18 | 100.0% (1/1) | 100.0% (1/1) | 0.0% (0/0) | 0.0% (0/0) | 100.0% (1/1) / u:100.0% |
| `Y` | 79 | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) / u:0.0% |
| `L` | 43 | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) | 0.0% (0/0) / u:0.0% |

**Unsupervised 5-Fold Cross-Tablet CV Bradley–Terry Slot Order (NO hardcoded slots):**

| Subset | ALL | DIFF_RAW | UNIQUE | UNSEEN | `FIG→GEO` | `GEO→GEO` | `FIG→FIG` | `GEO→FIG` | Null | z | Fold ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `CLASSIC_10` | 78.2% (151/193) | 78.2% (151/193) | 76.0% (111/146) | 77.7% (139/179) | 79.3% (23/29) | 83.4% (121/145) | 80.0% (4/5) | 21.4% (3/14) | 49.8% | +7.51 | 0.888 |
| `DEDUP_FULL` | 80.9% (186/230) | 80.9% (186/230) | 78.7% (140/178) | 79.8% (166/208) | 77.1% (27/35) | 85.7% (150/175) | 83.3% (5/6) | 28.6% (4/14) | 49.9% | +9.31 | 0.929 |
| `DEDUP_NO_I` | 78.2% (154/197) | 78.2% (154/197) | 76.0% (114/150) | 77.5% (141/182) | 80.6% (25/31) | 83.0% (122/147) | 80.0% (4/5) | 21.4% (3/14) | 49.9% | +7.90 | 0.868 |
| `ALL_25` | 82.1% (280/341) | 82.1% (280/341) | 78.8% (204/259) | 77.3% (187/242) | 85.5% (53/62) | 87.1% (202/232) | 75.0% (9/12) | 45.7% (16/35) | 49.8% | +11.37 | 0.945 |

- **Top-10 outer BT signs (`DEDUP_FULL`):** `3` (+3.10, n=61), `75` (+2.87, n=10), `76` (+2.34, n=38), `711` (+2.15, n=10), `52` (+1.75, n=14), `74` (+1.40, n=11), `64` (+1.31, n=15), `61` (+1.28, n=17), `10` (+1.16, n=24), `9` (+0.90, n=17)
- **Out-of-sample transfer (`CLASSIC_10` BT → `NEW_ALL`):** ALL=33/45 (73.3%), DIFF_RAW=33/45 (73.3%), UNSEEN=29/41 (70.7%)
- **Out-of-sample transfer (`CLASSIC_10` BT → `I`):** ALL `30/41` (`73.2%`), DIFF_RAW `30/41` (`73.2%`)
- **Out-of-sample transfer (`CLASSIC_10` BT → `T`):** ALL `1/1` (`100.0%`)

**W58 Mutual Exclusion (`position-FREE` vs. STRICT `(len(tail), pos)`-PRESERVING Null, `500×`):**

| Subset | Sign Set | Excl % (cooc/n) | pos-FREE E (O/E, p) | STRICT `(L,pos)` E (O/E, z, p_low) | Extra Taboo? |
|---|---|---:|---:|---:|---|
| `CLASSIC_10` | `W57_SIX` | 99.34% (3/453) | 7.93 (0.38×, `p=0.0519`) | 2.28 (1.32×, `z=+0.58`, `p=0.8224`) | **NO** (positional only) |
| `CLASSIC_10` | `DISC_TOP6` | 99.60% (2/494) | 15.92 (0.25×, `p=0.0020`) | 2.61 (0.77×, `z=-0.48`, `p=0.4990`) | **NO** (positional only) |
| `DEDUP_FULL` | `W57_SIX` | 99.48% (5/961) | 20.17 (0.25×, `p=0.0020`) | 5.30 (0.94×, `z=-0.16`, `p=0.5489`) | **NO** (positional only) |
| `DEDUP_FULL` | `DISC_TOP6` | 98.81% (12/1009) | 23.86 (0.50×, `p=0.0080`) | 6.65 (1.81×, `z=+2.86`, `p=1.0000`) | **NO** (co-occurs *more* than chance on `I`) |
| `DEDUP_NO_I` | `W57_SIX` | 99.38% (3/481) | 8.53 (0.35×, `p=0.0160`) | 2.24 (1.34×, `z=+0.63`, `p=0.8663`) | **NO** (positional only) |
| `DEDUP_NO_I` | `DISC_TOP6` | 99.62% (2/524) | 13.90 (0.14×, `p=0.0020`) | 2.51 (0.80×, `z=-0.41`, `p=0.5030`) | **NO** (positional only) |
| `ALL_25` | `W57_SIX` | 99.55% (5/1114) | 26.19 (0.19×, `p=0.0020`) | 6.70 (0.75×, `z=-0.84`, `p=0.2774`) | **NO** (positional only) |
| `ALL_25` | `DISC_TOP6` | 98.98% (12/1172) | 24.35 (0.49×, `p=0.0040`) | 7.85 (1.53×, `z=+2.07`, `p=0.9900`) | **NO** (co-occurs *more* than chance on `I`) |

**W60 Cross-Family 3-Block Echoes & Harris Branching-Entropy Polarity (`LOTO`, dash-stripped):**

| Subset | W60 Echoes (null, z, p) | New-tab echoes | Harris `-PMI` AUC (z, p) | `BE_bwd` | `BE_fwd` | Gap (`bwd-fwd`) | `GEO→GEO` `BE_bwd`/`BE_fwd` | Tabs `bwd>fwd` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `CLASSIC_10` | 66 (11.8, `z=15.9`, `p=0.0020`) | 0 | 0.4956 (`z=-0.6`, `p=0.7285`) | **0.4366** | 0.5012 | **-0.0645** | 0.5421/0.4603 | 1/10 (`p=0.0215`) |
| `DEDUP_FULL` | 69 (14.7, `z=14.3`, `p=0.0020`) | 7 | 0.4915 (`z=-1.4`, `p=0.9281`) | **0.3956** | 0.5281 | **-0.1325** | 0.4859/0.5100 | 5/19 (`p=0.0636`) |
| `DEDUP_NO_I` | 68 (13.8, `z=15.2`, `p=0.0020`) | 6 | 0.4974 (`z=-0.4`, `p=0.6846`) | **0.4373** | 0.5045 | **-0.0672** | 0.5501/0.4619 | 5/18 (`p=0.0963`) |
| `ALL_25` | 78 (17.7, `z=14.8`, `p=0.0020`) | 7 | 0.4900 (`z=-1.8`, `p=0.9661`) | **0.4135** | 0.5165 | **-0.1030** | 0.5046/0.5080 | 6/22 (`p=0.0525`) |

> [!WARNING]
> **MAJOR ENCODING-SENSITIVITY CATCH — Harris `BE_bwd >> BE_fwd` & `-PMI` Boundary Recovery:**
> - Under **`Horley_Mapped`** (even after stripping `SAME_RAW` Horley expansions!): `CLASSIC_10` `DIFF_RAW` retains **`BE_bwd=0.6239 >> BE_fwd=0.4724`** (`-PMI=0.5269`, `n_i=2,142`); `DEDUP_FULL` `DIFF_RAW` retains **`BE_bwd=0.6070 >> BE_fwd=0.4832`** (`-PMI=0.5348`, `n_i=2,878`). All tokens: **`19/20` independent tablets** show `BE_bwd > BE_fwd` (`p < 1e-4`), the sole exception being **`T`** (`0.485 vs 0.632`; **`I`** is nearly flat `0.537 vs 0.534`).
> - Under **`Barthel_Raw_Base`** (ZERO Horley merges!): **BOTH `-PMI` (`0.4915`, `p=0.928`) AND `BE_bwd > BE_fwd` (`0.3956 < 0.5281`, `5/19` tabs `bwd>fwd`) COLLAPSE & INVERT!** (`DIFF_RAW` identical: `0.4900, 0.3957 vs 0.5288`). Why? Unmerged Barthel `2XX/3XX/4XX/5XX/6XX` head codes split recurring core heads into 100+ distinct low-count codes, driving `H(pred | suffix)` **up** inside compounds (and making `BE_bwd` lower at boundaries!). Thus `W42`, `5-fold CV BT`, `W58`, and `W60` are **encoding-invariant**, whereas **Harris `-PMI` and `BE_bwd >> BE_fwd` require Horley head-normalization** — a crucial caveat for Round 1 & Round 3!

- **Per-new-tablet LOTO Harris polarity (`DEDUP_FULL`):** `I`: -PMI=0.452, `bwd/fwd=0.219/0.601` (-0.383, n=1605/661) · `T`: -PMI=0.417, `bwd/fwd=0.171/0.646` (-0.475, n=101/35) · `Y`: -PMI=0.593, `bwd/fwd=0.408/0.628` (-0.220, n=66/12) · `O`: -PMI=0.664, `bwd/fwd=0.583/0.369` (+0.215, n=71/12) · `M`: -PMI=0.838, `bwd/fwd=0.774/0.714` (+0.060, n=39/3) · `L`: -PMI=0.385, `bwd/fwd=0.389/0.474` (-0.085, n=42/6) · `F`: -PMI=0.462, `bwd/fwd=0.508/0.420` (+0.087, n=33/4) · `V`: -PMI=0.377, `bwd/fwd=0.478/0.338` (+0.140, n=19/6) · `U`: -PMI=0.375, `bwd/fwd=0.406/0.516` (-0.109, n=16/4)
- **Top new-tablet W60 cross-family 3-block echoes:** `700 - 700 - 700` (C:Ca5, G:Gv5, R:Rb4, Y:Yc1) · `4 - 522 - 700.600` (B:Bv12, G:Gr2, M:Ma2) · `40 - 40 - 40` (C:Ca7, R:Ra2, Y:Ya2) · `522 - 700.600 - 59` (B:Bv12, G:Gr2, M:Ma2) · `2 - 2 - 2` (C:Ca6, I:Ia1)

---

## 3. Deep Audit of `jgregoriods/santiago-staff` (`I, Gv, T`) vs. de Souza (2025)

### 3.1 `I.csv` `999`-Divider Alignment & Cosine Breakpoint Segmentation
- **`999` vertical dividers (`I.csv`, Horley 2011b order):** `97` dividers split `I` into `98` sections (`1648` non-divider tokens). **`92/97` (`94.8%`) immediately precede a `076`-marked head** vs `32.1%` base rate (**hypergeometric `p = 2.124e-41`**); only `8` follow a `076` token. This independently confirms Horley (2021) / de Souza (2025) that `076` marks stanza-**initial** heads, NOT stanza-final patronyms.
- **Single-breakpoint cosine DP segmentation (replicating de Souza 2025 Fig. 5, 1,000× line-order shuffle):** Best break is **`bp = 6`** (separating `['Ia11', 'Ia10', 'Ia09', 'Ia08', 'Ia07', 'Ia06']` from `['Ia05', 'Ia04', 'Ia03', 'Ia02', 'Ia01', 'Ia14', 'Ia13', 'Ia12']`; `obs_gain = 1.2735` vs null `0.7727 ± 0.1194`, **`z = +4.19, p = 0.0010`**). Exact marker shift across the break: `11` (0→34), `532` (11→10), `530` (7→18), `71` (19→74), `70` (13→19), `600` (26→30), `430` (22→21), `90` (32→82), `700` (33→29), `20` (3→18), `21` (12→13), `79` (3→7).

### 3.2 Entry Profile Comparison (`I` vs `Gv` vs `T`) & Slot-Overlap Test

| Text | Stanzas (`L>=3` / `L==3`) | `% L<3` | Len (min/med/mean/max) | `H(X)` (no `76`) | `H(Y)` | `H(Z)` | `cos(X,Z)` vs `cos(X,Y)` | `XZ-XY` (`z`, `p`) | AA% / ABAB% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`I`** | 509 (435 / 365 = 71.7%) | 14.5% | 1/3/3.03/8 | 6.19 | 6.47 | 7.03 | 0.770 vs 0.334 | +0.436 (`z=+16.44`, `p=0.0010`) | 3.54% / 0.22% |
| **`Gv`** | 44 (35 / 13 = 29.5%) | 20.5% | 1/4/4.07/10 | 4.73 | 4.84 | 4.76 | 0.216 vs 0.118 | +0.098 (`z=+0.96`, `p=0.1678`) | 3.50% / 0.39% |
| **`T`** | 32 (20 / 11 = 34.4%) | 37.5% | 1/3/3.09/9 | 4.12 | 3.88 | 4.12 | 0.292 vs 0.149 | +0.143 (`z=+1.01`, `p=0.1558`) | 2.96% / 0.00% |

**Cross-Text Overlap (`I, Gv, T`, excluding `76`):** `I-T`: 45 base signs (Jacc `0.162`), 48 compounds (Jacc `0.093`) · `I-Gv`: 64 base signs (Jacc `0.213`), 53 compounds (Jacc `0.094`) · `Gv-T`: 29 base signs (Jacc `0.248`), 17 compounds (Jacc `0.098`). Reference Rapa Nui name lists: `478` male / `57` female lines.

### 3.3 Title-Slot Grammar (`530`, `532`, `020`, `021`, `079` + de Souza Top Signs)

> [!IMPORTANT]
> **Code correction (`530` vs `532`):** de Souza (2025) Table 2 highlights **`532`** (not `530`) as the #1 Slot-2 title/female-name candidate on `I` (`n=33, LR=98.83`) and `T` (`LR=11.93`). Below we test **ALL** of `530, 532, 020, 021, 079, 071, 070, 011` explicitly against a uniform 1/3 slot null.

| Text | Sign | Slot 1 (`X`) | Slot 2 (`Y`) | Final (`Z`) | Slot 2 % | Dominant | Binomial `p` (vs 33.3%) |
|---|---|---:|---:|---:|---:|---|---:|
| `I` | **`530`** | 0 | 14 | 1 | 93.3% | `SLOT2` | `2.160e-06` |
| `I` | **`532`** | 0 | 16 | 1 | 94.1% | `SLOT2` | `2.710e-07` |
| `I` | **`20`** | 2 | 10 | 5 | 58.8% | `SLOT2` | `3.693e-02` |
| `I` | **`21`** | 7 | 8 | 5 | 40.0% | `SLOT2` | `6.357e-01` |
| `I` | **`79`** | 0 | 9 | 0 | 100.0% | `SLOT2` | `5.081e-05` |
| `I` | **`71`** | 18 | 41 | 14 | 56.2% | `SLOT2` | `8.726e-05` |
| `I` | **`70`** | 3 | 20 | 5 | 71.4% | `SLOT2` | `5.435e-05` |
| `I` | **`11`** | 1 | 21 | 3 | 84.0% | `SLOT2` | `2.621e-07` |
| `Gv` | **`530`** | 1 | 0 | 0 | 0.0% | `SLOT1` | `1.000e+00` |
| `Gv` | **`21`** | 0 | 0 | 1 | 0.0% | `SLOT3` | `1.000e+00` |
| `Gv` | **`70`** | 0 | 3 | 0 | 100.0% | `SLOT2` | `3.704e-02` |
| `T` | **`530`** | 0 | 3 | 0 | 100.0% | `SLOT2` | `3.704e-02` |
| `T` | **`20`** | 0 | 0 | 1 | 0.0% | `SLOT3` | `1.000e+00` |
| `T` | **`70`** | 0 | 2 | 1 | 66.7% | `SLOT2` | `2.593e-01` |
| `T` | **`11`** | 1 | 0 | 0 | 0.0% | `SLOT1` | `1.000e+00` |

**Top Dunning G² Slot-2 (`Y`) Markers:**
- **`I`:** `71` (n=32, G²=43.4), `11` (n=21, G²=31.1), `530` (n=14, G²=24.5), `532` (n=14, G²=24.5), `10.79` (n=9, G²=19.9), `70` (n=18, G²=19.9)
- **`Gv`:** `200` (n=4, G²=9.1), `70` (n=2, G²=4.5)
- **`T`:** `530` (n=3, G²=6.9), `430` (n=2, G²=4.5), `70` (n=2, G²=1.5)

### 3.4 Patronymic Chaining & Within-Stanza Repetition (`1,000×` Shuffled Null)

| Text | Mode | `Z→X` (dynasty) | `X→X` (sibling/same P1) | `Y→Y` (same title/P2) | `XY→XY` (same couple) | `Z→Z` | `Y→X` |
|---|---|---:|---:|---:|---:|---:|---:|
| `I` | `exact` | 1.2% (5/7.0, `z=-0.8`) | 3.0% (13/12.0, `z=+0.3`) | 2.5% (11/7.6, `z=+1.3`) | 0.5% (2/0.5, `z=+2.1`) | 1.6% (7/5.5, `z=+0.7`) | 0.2% (1/3.5, `z=-1.4`) |
| `I` | `shared_base` | 1.4% (6/8.4, `z=-0.8`) | 4.1% (18/12.5, `z=+1.7`) | 3.5% (15/11.4, `z=+1.1`) | 0.5% (2/0.5, `z=+2.0`) | 2.1% (9/7.6, `z=+0.5`) | 0.7% (3/4.9, `z=-0.9`) |
| `Gv` | `exact` | 2.9% (1/0.2, `z=+1.8`) | 5.9% (2/0.5, `z=+2.2`) | 8.8% (3/0.4, `z=+4.6`) | 0.0% (0/0.0, `z=+0.0`) | 8.8% (3/0.4, `z=+4.4`) | 0.0% (0/0.2, `z=-0.4`) |
| `Gv` | `shared_base` | 2.9% (1/0.6, `z=+0.6`) | 8.8% (3/0.6, `z=+3.3`) | 8.8% (3/1.0, `z=+2.2`) | 0.0% (0/0.0, `z=+0.0`) | 11.8% (4/0.8, `z=+3.9`) | 2.9% (1/0.4, `z=+1.0`) |
| `T` | `exact` | 5.3% (1/0.3, `z=+1.2`) | 0.0% (0/0.2, `z=-0.5`) | 5.3% (1/0.5, `z=+0.8`) | 0.0% (0/0.0, `z=+0.0`) | 0.0% (0/0.2, `z=-0.4`) | 0.0% (0/0.2, `z=-0.5`) |
| `T` | `shared_base` | 10.5% (2/0.2, `z=+4.0`) | 0.0% (0/0.1, `z=-0.3`) | 5.3% (1/0.7, `z=+0.4`) | 0.0% (0/0.0, `z=+0.0`) | 0.0% (0/0.2, `z=-0.5`) | 0.0% (0/0.2, `z=-0.5`) |

**Within-Stanza Repetition (replicates de Souza 2025 Table 10 vs `1,000×` null):**

- **`I`:** `XYX` = 2.3% (10, null `8.41`, `z=+0.58`, `p=0.3367`) · `XXZ` = 1.6% (7, null `4.82`, `z=+1.04`, `p=0.2128`) · `XYY` = 1.6% (7, null `5.76`, `z=+0.52`, `p=0.3626`)
- **`Gv`:** `XYX` = 14.3% (5, null `0.67`, `z=+5.28`, `p=0.0020`) · `XXZ` = 8.6% (3, null `0.44`, `z=+3.87`, `p=0.0120`) · `XYY` = 11.4% (4, null `0.67`, `z=+4.38`, `p=0.0040`)
- **`T`:** `XYX` = 0.0% (0, null `0.20`, `z=-0.47`, `p=1.0000`) · `XXZ` = 0.0% (0, null `0.22`, `z=-0.49`, `p=1.0000`) · `XYY` = 5.0% (1, null `0.51`, `z=+0.72`, `p=0.4146`)

### 3.5 `Fwd` vs `Bwd` on Entry-Internal Sign Order (`I, Gv, T`)

| Text | `H(next|prev)` | `H(prev|next)` | `bwd - fwd` | `H(Y|X)` vs `H(X|Y)` | `H(Z|Y)` vs `H(Y|Z)` | Entry 5-fold `-PMI` | `BE_bwd` vs `BE_fwd` | `W42` (no `76`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`I`** | 2.980 | 2.804 | -0.176 | 2.17 vs 1.91 | 2.15 vs 1.58 | 0.420 | **0.146** vs 0.777 | 4/0 |
| **`Gv`** | 1.310 | 1.440 | +0.130 | 0.40 vs 0.29 | 0.29 vs 0.36 | 0.380 | **0.225** vs 0.668 | 1/0 |
| **`T`** | 0.966 | 1.067 | +0.102 | 0.10 vs 0.44 | 0.44 vs 0.20 | 0.338 | **0.100** vs 0.697 | 0/0 |

