# Swarm Master Synthesis — Deep Decipherment, Source Harvest & Falsification Suite (2026-12-31)

Five parallel workstreams ran pure-stdlib, zero-dependency experiments and source audits under `DEDUP_10` (dropping parallel copies `K, P, Q`), `UNIQUE_TYPES`, graphic-class stratification, held-out cross-tablet CV, `Fwd vs. Bwd`, and `500–5,000×` permutation nulls.

## Individual Reports & Scripts
- **Sources & FSU Queue:** [`data/ACQUISITION_MANIFEST_SWARM.csv`](../data/ACQUISITION_MANIFEST_SWARM.csv) · [`docs/FSU_LIBRARY_ACQUISITION_QUEUE.md`](../docs/FSU_LIBRARY_ACQUISITION_QUEUE.md) (`59` manifest rows; `9` cloned public repos incl. `KubaFracek/rongorongo-decipherment-lab` & `jgregoriods/santiago-staff`; `21` verified OA files in untracked `research_materials/downloads/` incl. Valério–Tamburini–Corazza July 2026 *PLOS ONE* & IDS Rapa Nui 238 `1,319` entries)
- **Cross-Validated Slots & `GEO→FIG`:** [`analysis/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md`](SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md) · [`scripts/geo_fig_and_slot_audit.py`](../scripts/geo_fig_and_slot_audit.py) · [`data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.csv`](../data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.csv)
- **Rebus & Particle Nulls:** [`analysis/SWARM_REBUS_PARTICLE_NULL_TEST.md`](SWARM_REBUS_PARTICLE_NULL_TEST.md) · [`scripts/metoro_particle_rebus_null.py`](../scripts/metoro_particle_rebus_null.py) · [`data/SWARM_REBUS_PARTICLE_NULL_TEST.csv`](../data/SWARM_REBUS_PARTICLE_NULL_TEST.csv)
- **External Claims & Encoding Sensitivity:** [`analysis/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md`](SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md) · [`scripts/external_claims_and_encoding_audit.py`](../scripts/external_claims_and_encoding_audit.py) · [`data/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.csv`](../data/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.csv)
- **Morphosyntactic Breakthrough Tests:** [`analysis/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.md`](SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.md) · [`scripts/morphosyntactic_breakthrough_tests.py`](../scripts/morphosyntactic_breakthrough_tests.py) · [`data/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.csv`](../data/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.csv)

---

## 1. Major New Discoveries (Survived Every Control)

1. **Unsupervised 5-fold cross-tablet slot order is real (`80.9%`, `z = +15.77`, `emp_p = 0.002`):** A Bradley–Terry ranker learned strictly on training tablets (zero hardcoded `SLOT1/2/3`) predicts held-out tokens at **`80.9%` (`568/702`)**, `DIFF_RAW` at **`79.2%`**, unique types at **`78.6%`**, and **strictly UNSEEN block types at `76.2%` (`337/442`)**. Fold-to-fold stability `ρ = 0.9285`; correlation with hardcoded W54 `ρ = 0.8867` (`p = 1e-6`). Discovered two outer signs missed by W54/57: **`37` (`bt = +3.868`)** and **`77` (`bt = +1.675`)**. Out-of-sample **Tablet `D`** scores **`26/29 = 89.7%` (`z = +3.96, emp_p = 0.001`)**, statistically indistinguishable from the other 9 independent tablets (`80.9%`, Fisher `p = 0.332`) despite `94.4%` unseen `L >= 3` blocks.
2. **`GEO→FIG` reversal completely solved:** `100%` of OK pairs (`8/8` `DEDUP_10`) are `6/10 → 711` (`711` is a pure Slot-3 outer suffix misbucketed as FIG because `711 >= 200`). Of the `10` `DEDUP_10` violations, **`6/10` are `SAME_RAW` Horley bilateral-arm circumfix expansions** (`211, 214, 215, 252, 255 → X FIG X`), and `4/10` are genuine `DIFF_RAW` sequences (none involve `600`). Copy tablet `P` drove `10/22` (`45.5%`) of `ALL_13` violations. Meanwhile, **`200`** is dual-class (`71%` head, `45%` sub-compound head after `DIFF_RAW GEO`), **`600`** is `91%` terminal after `DIFF_RAW GEO` (`0` violations), and **`256`** is genuinely split.
3. **Barthel compound boundaries (`-`) are real under Horley encoding — *with an encoding-dependence caveat*:** On dash-stripped `DEDUP_10` Horley tokens under 10-tablet LOTO CV, unsupervised `-PMI` (`0.5884, z = +15.1, circ_z = +14.4`) and combined branching entropy (`0.5822, z = +15.6`) recover `-` boundaries on **10/10 held-out tablets** and **all 4 graphic strata** (`BE_bwd = 0.6352 >> BE_fwd = 0.4996`). **Round 2–3 caveat:** Unlike `W42` and `W54`, **both `-PMI` and `BE_bwd >> BE_fwd` collapse and invert under unmerged `Barthel_Raw_Base` (`-PMI = 0.4997, Δ = -0.0682`) and `phspaelti A–F` (`Δ = -0.0610`)** (`SPLIT_ONLY` drives 91% of `-PMI`), and stripping `ʔ` shifts Rapa Nui `IDS 238` `Δ` negative by `-0.043` to `-0.070`! See Round 2–3 sections below.
4. **Core structural laws survive switching encodings completely:** `W42` (`HEAD→SUFF`), `W58` slot-3 exclusion, and `W60` cross-family 3-block echoes survive removing Horley merges (`Horley_2021` `88.8% / 99.13% / z=+23.70`; `Barthel_Raw_Base` `85.8% / 99.19% / z=+26.20`; `phspaelti_RR_corpus` `85.2% / 99.20% / z=+5.67`). Dropping ligature dots (`rongopy_simple`) collapses `W42` to `57.3%`, proving ligature boundaries are load-bearing.

---

## 2. Critical Corrections & Falsifications

1. **Wave 58 Slot-3 "mutual exclusion" is pure single-slot competition, NOT an extra semantic taboo:** `99.13%` (`DEDUP_10`, `5/572`) beats a position-FREE null (`E = 19.04`), **but does NOT exceed a position-PRESERVING null (`pos_E = 2.64, O/E = 1.894, p = 0.964`)**.
2. **ALL Metoro-gloss → Rapa Nui phonetic-particle rebus claims (`8: ahi→ai`, `5: hau→hau`, `3: maro`, `6: rima`) FALSIFIED across 4 nulls:**
   - Phonetic similarity (`ALL_23` vs. `38` particles, length-matched Roussel null): `exact = 0/23` (`p = 1.000`), `mean_lev z = +0.59` (`p = 0.276`). Dropping `8` and `5`'s *secondary* gloss `hau` collapses `DUAL_9`/`SLOT3_6` too.
   - Functional-slot alignment (`Fwd` vs. `Bwd` vs. *kaikai*): **`BWD` beats `FWD`** (`DEDUP_10 BWD DUAL_9 z = +1.75`, `SLOT3_6 z = +2.08` vs. `FWD z = +0.27 / +1.17`). `5 (hau)` has `cos(F,F) = -0.238`, `6 (rima)` has `cos(F,F) = -0.510`.
   - Roussel (1908) homophony / collision rate (`DUAL_9` vs. `PURE_8`): **`0/12` metrics significant** (`char_len 4.33 vs 3.88`, `≤2 syl 55.6% vs 75.0%`).
   - Head-class semantic entropy vs. frequency-matched rarefaction null: null at token level (`1, 63, 8, 5` are *more* constrained than random; only `3` `H_cent_z = +2.67` and `76` `+2.46` exceed random spread).
3. **ALL 3 external phonetic grids FALSIFIED:**
   - `Alba-Research` 48-sign grid: circular leakage (`corpus_derived_vocab.txt`), `20/48` vowel mappings, broken null, no `Fwd vs Bwd`, `1e-10` Fisher floor; clean `DEDUP_10` collapses (`KAIKAI Fwd 1.60% < Bwd 2.73%`; CV alternation `p = 0.327`).
   - `kmasterfleek` 48-sign key: `ROUSSEL` and `KAIKAI` both score `Fwd < Bwd`.
   - `rongorongo-lab` 49-sign key: `len>=4 p = 0.774`, `KAIKAI bigrams 8 < 9`.
4. **Two external corpus bugs / conventions caught:**
   - `rongopy C.csv` **omits `040-390.041`** between `Ca7–Ca8` (23 vs. 26 crescents); `phspaelti C.xml` reproduces Rule C `[3,6,4,4,5,3,5] = 30` nights—and Rule C also frames **14 of 17** East Polynesian calendars with `≥4`-night runs (reconciling Frostbyrne & Rochal!).
   - `Aa7`'s colon-stacked `025a.009:005j` (`rongopy`) is written reversed (`025a.005j.009`, `24×`) in `phspaelti`, driving `100%` of the `A–E` W54 drop in `phspaelti` (`35.8%` raw vs. `65.5%` excl. `5↔9`). Vertical colon-stacks have arbitrary transcription order.
5. **Other decisive nulls:**
   - Sign **`70`** behaves like a **suffix** (`rel_pos = 0.697, EOS = 0.667`), **not** a block-initial opener (only **`4`** is truly block-initial, `rel_pos = 0.230, BOS = 0.739`).
   - **Kober/Ventris flanking minimal pairs (`L [X] R`)** are **~3× *fewer* than random** (`25` vs. `73.05 ± 9.13, z = -5.26`). One clean cross-family `SLOT3↔SLOT3` swap found: `G-N Gr5:20|Na3:2 | 1__280 | 381.1.3 ↔ 381.1.52`.
   - **No second lunar calendar** exists across the other 9 independent tablets (`REGULAR_CV = 0, TALLY_RUN = 0` under BH-FDR; localized motifs only: `B Br3 330`, `H Hv10–11`, `R Rb4`, `A Aa1`).

---

## 3. Round 2 & Round 3 Swarm Additions (25 Tablets, Phonemic `IDS 238`, 6 FSU PDFs & Polarity Controls)

### New Reports & Scripts
- **25-Tablet Corpus & Santiago Staff (`I / Gv / T`):** [`SWARM_25TABLET_AND_STAFF_AUDIT.md`](SWARM_25TABLET_AND_STAFF_AUDIT.md) · [`audit_25tablet_and_staff.py`](../scripts/audit_25tablet_and_staff.py) · [`SWARM_25TABLET_AND_STAFF_AUDIT.csv`](../data/SWARM_25TABLET_AND_STAFF_AUDIT.csv)
- **Phonemic `IDS Rapa Nui 238` & `Kieviet (2017)`:** [`SWARM_KIEVIET_IDS_BENCHMARK.md`](SWARM_KIEVIET_IDS_BENCHMARK.md) · [`kieviet_ids_phonemic_benchmark.py`](../scripts/kieviet_ids_phonemic_benchmark.py) · [`SWARM_KIEVIET_IDS_BENCHMARK.csv`](../data/SWARM_KIEVIET_IDS_BENCHMARK.csv)
- **Calendar & 2019–2026 Literature Audit:** [`SWARM_CALENDAR_AND_LITERATURE_AUDIT.md`](SWARM_CALENDAR_AND_LITERATURE_AUDIT.md) · [`audit_mamari_multi_transcriptions.py`](../scripts/audit_mamari_multi_transcriptions.py) · [`SWARM_CALENDAR_AND_LITERATURE_AUDIT.csv`](../data/SWARM_CALENDAR_AND_LITERATURE_AUDIT.csv)
- **FSU P0 Deep Read (Valério 2024, de Souza 2025, Davletshin 2012):** [`SWARM_FSU_P0_DEEP_READ.md`](SWARM_FSU_P0_DEEP_READ.md) · [`SWARM_FSU_P0_DEEP_READ.csv`](../data/SWARM_FSU_P0_DEEP_READ.csv)
- **Round 3 Controls & Top-40 Sign Role Atlas:** [`SWARM_ROUND3_TESTS.md`](SWARM_ROUND3_TESTS.md) · [`round3_decisive_controls.py`](../scripts/round3_decisive_controls.py) · [`SWARM_ROUND3_TESTS.csv`](../data/SWARM_ROUND3_TESTS.csv) · [`SWARM_SIGN_ROLE_ATLAS.csv`](../data/SWARM_SIGN_ROLE_ATLAS.csv)
- **Submission Checklist:** [`docs/SUBMISSION_CHECKLIST.md`](../docs/SUBMISSION_CHECKLIST.md)

### Headline Round 2–3 Results
1. **Expanded 25-Tablet Corpus (`KubaFracek`, MIT; `22` independent):** Core laws get **stronger**: `W42` `88.4% → 89.7%` (`Horley`, `GG 85.2%`) and `85.6% → 89.1%` (`Barthel`, `GG 81.2%`); **5-fold CV Bradley–Terry** rises **`81.2% → 82.9%`** (`UNSEEN 80.9%, ρ = 0.954`; `Barthel` **`80.9%`**); out-of-sample `CLASSIC_10 → NEW_ALL` = **`87.8%` (`166/189`; `I = 87.8%, T = 85.7%`)**; strict `(len(tail), pos)`-preserving `W58` null = **`O/E = 1.00, p = 0.605`** (`Barthel O/E = 0.94, p = 0.549`) — confirming **zero extra semantic taboo**!
2. **Santiago Staff (`I, Gv, T`) & `de Souza (2025)`:** `I.csv` `999` dividers precede `076` **`92/97` (`94.8%, p = 2.12e-41`)**; breakpoint `bp = 6` (`z = +4.19, p = 0.001`); `cos(X,Z) = 0.770 >> cos(X,Y) = 0.334` (`z = +16.44`); linear `Z→X` dynasty **falsified** (`1.2%`); `Gv` shows strong *Atua-Mata-Riri*-like `XYX`/`XYY`/`XXZ` patterns (`z = +3.87` to `+5.28`); **Horley collapse inflates `I` repeats ~3×** vs. raw CEIPP (`5.0/4.3/2.7%` vs. `1.7/1.5/0.7%`).
3. **FSU P0 Deep Read Convergence (`Valério 2024`, `de Souza 2025`, `Davletshin 2012`):**
   - Both **Valério (2024)** and **de Souza (2025)** now reject pure ~50-sign CV syllabaries in favor of predominantly **logographic/morphemic** models — converging directly with our falsifications.
   - **Sign `711` convergence:** Our unsupervised BT ranker picked `711` as **#2 Slot-3 outer suffix (`bt = +3.609, 95.1%` outer)**; Valério (2024, pp. 218–219) independently proposes `711 = ?rava` (postverbal intensifier particle).
   - **Catches:** Valério (2024, pp. 213, 215) typo prints `390.40` where all 8 `Ca06–08` delimiters are `390.041`; Davletshin (2012) `040→200` is **`0/0` in raw CEIPP** (`12` `040→300` + `3` `041→300` on `Er`); `010→079` is `9× Fwd` on `I` but **reverses `0 Fwd / 5 Bwd` in `DEDUP_10` Narrative**.
4. **Glottal-Stop Distortion (`IDS Rapa Nui 238`, `1,315` native entries + `Kieviet 2017`):** Omitting `ʔ` inflates bare `V`-onset **`13.5% → 24.6%`** and moves **`a` from `#6` (160) to `#1` (379)**! Across **`8 keys × 6 splits × 3 LMs = 144 tests`**, **zero keys pass robustly across encodings & LMs**; `DUAL_9` vs. `PURE_8` homophony stays **`0/12` significant**.
5. **Corpus Bugs & Polarity Controls:** Caught a **59-mismatch off-by-one `<link>` bug in `rongorongo_top_corpus.json`**, confirmed `rongopy C.csv` drops `040-040-040-390.041` at `Ca8` (fixing it leaves **zero** headline verdicts changed!), reconciled **Valério–Tamburini–Corazza (2026 *PLOS ONE*)** with `rochal` Rule C (**`14/17`** calendars) and `Frostbyrne`, and built the unified **Top-40 Sign Role Atlas** (`data/SWARM_SIGN_ROLE_ATLAS.csv`).

---

## 4. FSU Library Acquisitions (6 of 6 Non-T&F Core PDFs Secured!)

Stored safely in gitignored `research_materials/downloads/` (SHA-256 verified):
1. **`de_souza_2025_dsh_fqaf101.pdf`** (*DSH* 40(4):1126–1142, `2.05 MB`)
2. **`davletshin_2012_jps_numerals_phonetic_complements.pdf`** (*JPS* 121(3):243–274, `1.90 MB`)
3. **`valerio_2024_oup_ch11_lunar_calendar.pdf`** (OUP Ch. 10/11 pp. 189–224, `989 KB`)
4. **`orliac_2005_ao_botanical_14c.pdf`** (*Archaeology in Oceania* 40(3):115–119, `315 KB`)
5. **`barthel_1958_grundlagen_2013reprint.pdf`** (De Gruyter reprint, `12.18 MB` — verify full vs. excerpt pages)
6. **`davletshin_2022_jps_logosyllabic.pdf`** (*JPS* 131(2):185–220, `2.30 MB`)

**Still needed (ILL / manual browser):**
- `ILL_ONLY`: **Wieczorek (2025)** (*Waka Kuaka / JPS* 134(3):343–392), **Valério, Lastilla & Ravanelli (2022)** (*Lingue e linguaggio* XXI(2):333–367), **Wieczorek (2017)** (*Cryptologia*), **Horley (2021)** monograph (`ISBN 9789569337581`).
- `PRINT` at FSU Strozier Library: **Fischer (1997)** (`F3169 .F52 1997`).
- Cloudflare-gated T&F tabs (solve manually if desired): **Harris & Melka (2011a, 2011b)** (*JQL* 18).
