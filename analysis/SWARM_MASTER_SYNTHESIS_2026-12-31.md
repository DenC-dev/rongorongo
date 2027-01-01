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
3. **Barthel compound boundaries (`-`) are real — with INVERTED branching polarity vs. spoken Rapa Nui:** On dash-stripped `DEDUP_10` Horley tokens under 10-tablet LOTO CV, unsupervised `-PMI` (`0.5884, z = +15.1, circ_z = +14.4`) and combined branching entropy (`0.5822, z = +15.6`) recover `-` boundaries on **10/10 held-out tablets** and **all 4 graphic strata** (incl. `GEO→GEO` `BE_bwd = 0.6148`). **Crucial polarity discovery:** *kaikai* Rapa Nui is **forward-branching** (`BE_fwd = 0.6025 > BE_bwd = 0.5372`), whereas **Rongorongo is backward-branching (`BE_bwd = 0.6352 >> BE_fwd = 0.4996`)**.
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

## 3. What Remains to Advance Decipherment (Next Step: FSU Library SSO)

The single biggest leverage point now is pulling the **Tier 1 P0 paywalled/library sources** listed in [`docs/FSU_LIBRARY_ACQUISITION_QUEUE.md`](../docs/FSU_LIBRARY_ACQUISITION_QUEUE.md) via FSU Libraries SSO (saved to untracked `research_materials/downloads/`):
1. **Wieczorek (2025)** *Aspects of Rongorongo Decipherment* (*Waka Kuaka / JPS* 134(3):343–392) — 80 confidence-graded proposals
2. **de Souza (2025)** (*DSH* 40(4):1126–1142) — `I / Gv / T` statistical reassessment
3. **Valério, Lastilla & Ravanelli (2022)** (*Lingue e linguaggio* XXI(2):333–367) — 3D Tablet C (*Mamari*)
4. **Davletshin (2012)** (*JPS* 121(3):243–274) — numerals & phonetic complements
5. **Horley (2021)**, **Barthel (1958)**, **Fischer (1997)**, **Fuentes (1960)**, **Englert (1948/1978/1980)**
