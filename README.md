# Rongorongo Computational Research Lab

[![Corpus](https://img.shields.io/badge/CEIPP_Corpus-23%2F26_Tablets_%C2%B7_14%2C821_Signs-2563eb)](#corpus--benchmark-scale)
[![Reference LM](https://img.shields.io/badge/Polynesian_LM-12.37M_Syllables_%C2%B7_7_Languages-4f46e5)](#corpus--benchmark-scale)
[![Dedup Audit](https://img.shields.io/badge/Audit-DEDUP__10_%2B_Unique--Type_%2B_GEO%E2%86%92GEO-10b981)](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md)
[![Methodology](https://img.shields.io/badge/Control-Reversed--Corpus_%2B_Monte_Carlo-f59e0b)](#scientific-standard)

**Reproducible computational epigraphy, structural linguistics, and falsification-first analysis of the undeciphered Rongorongo script of Rapa Nui (Easter Island).**

---

## Scientific Standard

Every quantitative claim in this repository is evaluated against four controls (with **[`analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md`](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md)** explicitly auditing Waves 42, 54, and 56–60 under all of them):
1. **Monte Carlo permutation nulls** (`200–1,000` shuffles).
2. **Reversed-order directionality control (`Bwd` vs. `Fwd`)**—a phonetic or sequential model is rejected if running it on *backwards* Rongorongo scores as well as forward text.
3. **Deduplication & unique-type checks**—dropping parallel copies **`K, P, Q`** (`DEDUP_10`) and counting each distinct compound block **once** (`UNIQUE_TYPES`) so repeated formulas cannot inflate binomial p-values.
4. **Graphic-stratified controls (`GEO→GEO` vs. `FIG→GEO` / `GEO→FIG`)**—testing whether linear ordering holds even without large anthropomorphic/bird figures carrying small right-side appendages.

---

## Reproducible Code

- **[`scripts/rerun_waves_dedup_audit.py`](scripts/rerun_waves_dedup_audit.py)** — Zero-dependency script independently regenerating Waves **42, 54, 56–60** under `ALL_13`, `DEDUP_10`, `UNIQUE_TYPES_DEDUP_10`, and `GEO→GEO` controls directly from [`jgregoriods/rongopy`](https://github.com/jgregoriods/rongopy).
- **[`scripts/geo_fig_and_slot_audit.py`](scripts/geo_fig_and_slot_audit.py)** — Unsupervised 5-fold cross-tablet Bradley–Terry slot discovery, `GEO→FIG` circumfix resolution, position-preserving mutual-exclusion null, and out-of-sample Tablet `D`.
- **[`scripts/metoro_particle_rebus_null.py`](scripts/metoro_particle_rebus_null.py)** — Full 23×38 Metoro-gloss vs. Rapa Nui particle phonetic, functional-slot (`Fwd vs. Bwd`), Roussel homophony, and semantic-entropy permutation nulls.
- **[`scripts/external_claims_and_encoding_audit.py`](scripts/external_claims_and_encoding_audit.py)** — Audits `Alba-Research`, `kmasterfleek`, `rongorongo-lab`, `Frostbyrne`, and `rochal`, plus encoding-sensitivity across `Horley_2021`, `Barthel_Raw_Base`, `phspaelti_RR_corpus`, and `rongopy_simple`.
- **[`scripts/morphosyntactic_breakthrough_tests.py`](scripts/morphosyntactic_breakthrough_tests.py)** — Clause template, Kober/Ventris flanking minimal pairs, dash-stripped LOTO Harris branching-entropy boundary discovery, and BH-FDR calendar/tally scan.
- **[`rongorongo_lab.py`](rongorongo_lab.py)** — Standalone Python CLI & library (`--self-test` passes).
- **[`rongorongo_explorer.html`](rongorongo_explorer.html)** — Offline interactive browser explorer synced to `DEDUP_10`.
- *Note:* `scripts/acquire_sources.py` handles primary source acquisition; historical per-wave Python scripts from Waves 1–55 are not yet checked into `scripts/`.

---

## Latest Master Audit: Swarm Synthesis (Rounds 1–3, 2026-12-31 / 2027-01-01)

Start with **[`analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md`](analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md)** for the full results across **11 swarm workers, 9 reproducible pure-stdlib scripts, and 6 newly acquired FSU Library PDFs** (incl. **Barthel 1958/2013, Davletshin 2012 & 2022, Valério 2024, de Souza 2025, Orliac 2005**):
- **25-tablet confirmations (`22` independent):** `W42` strengthens (`89.7%` Horley / `89.1%` raw Barthel); **5-fold CV Bradley–Terry rises to `82.9%` (`UNSEEN 80.9%`, `CLASSIC_10 → I/T/new = 87.8%`)**; `I.csv` `999` dividers precede `076` **`92/97` (`94.8%, p = 2.12e-41`)**; **`711`** independently matches **Valério (2024)**'s `?rava` postverbal intensifier; **both Valério (2024) and de Souza (2025)** now reject pure ~50-sign CV syllabaries in favor of predominantly logographic/morphemic models.
- **Critical corrections & falsifications:** W58 Slot-3 exclusion (`99.13%`) is pure single-slot competition (**strict pos-preserving null `O/E = 1.00, p = 0.605`** on 25 tablets!); **Harris `BE_bwd >> BE_fwd` and `-PMI` are encoding-dependent** (collapse/invert on raw `Barthel` / `phspaelti`; `SPLIT_ONLY` drives 91% of `-PMI`); **omitting `ʔ` in 19th-c. Rapa Nui drops `a` from `#1 → #6` (`IDS 238`)**; **`0/144` phonetic-key tests pass robustly across encodings & LMs**; **all Metoro→particle rebus claims (`8=ai, 5=hau, 3, 6`)** and **all 3 external grids (`Alba-Research`, `kmasterfleek`, `rongorongo-lab`)** falsified; **`70` is suffix-like (`EOS = 0.667`)**, not an opener; caught **`rongopy C.csv` omitting `040-040-040-390.041`**, **`rongorongo_top_corpus.json` 59-mismatch `<link>` shift**, and **Davletshin (2012) `040→200 = 0/0` in raw CEIPP**.
- **Top-40 Sign Role Atlas:** [`data/SWARM_SIGN_ROLE_ATLAS.csv`](data/SWARM_SIGN_ROLE_ATLAS.csv) · **Submission Checklist:** [`docs/SUBMISSION_CHECKLIST.md`](docs/SUBMISSION_CHECKLIST.md).

---

## Executive Scorecard: Supported vs. Falsified vs. Open

| Claim / Question | Verdict | Key Quantitative Proof | Report |
| :--- | :---: | :--- | :--- |
| **Logosyllabic / compound-logographic scale** *(NOT a pure CV syllabary)* | **SUPPORTED** | Compound blocks (`DEDUP_10`): `H2/H1 = 0.446`, `TTR@1k = 0.351` (vs. *kaikai* words `0.337`, `0.365`). Horley atomic signs (`V = 125`, `ABAB = 19.59/1k`) sit *between* *kaikai* syllables (`V = 49, ABAB = 40.12/1k`) and words (`6.78/1k`); CEIPP raw `ABAB = 14.84/1k` matches Tahitian Bible prose (`14.65/1k`), while **Wave 25 rules out a pure ~45–50-sign CV syllabary** (`β = 0.402` vs. Māori CV `0.065`) | [Dedup Audit](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md) · [Wave 25](analysis/WAVES21_TO_30_EXHAUSTIVE_COMPENDIUM.md) · [Non-Māori Benchmark](analysis/NON_MAORI_POLYNESIAN_BENCHMARK.md) |
| **4-slot compound morphology & Slot-3 exclusion** | **SUPPORTED** *(slot competition, not taboo)* | Unsupervised 5-fold CV Bradley–Terry **`80.9%`** (`76.2%` unseen blocks, `ρ=0.9285`); `GEO→FIG` solved (`8/8` OK=`711`, `6/10` viol=circumfix). W58 `99.13%` (`5/572`) beats position-free null **but NOT position-preserving null (`p = 0.964`)** — pure single-slot competition. `1→3` / `9→5` formula-inflated (`4:1, 4:0` uniq) | [Swarm Synthesis](analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md) · [Slot/GEO→FIG](analysis/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md) · [Dedup Audit](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md) |
| **Animate (`+076`) vs. Inanimate (`+010`) grammar** | **SUPPORTED** | $\chi^2 = 1237.0, p = 2.77 \times 10^{-178}$, Fisher OR `15.71×`; `010` is strictly bound (`0.7%` standalone) | [Kober Morphosyntax](analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md) |
| **Polynesian Head-Initial (`Noun + Mod`) compounds** | **SUPPORTED** | `83.9%` one-way order (`1,473` `A.B` compounds); figurative icons `2.16×` Left Head (`flip p = 0.0020`) | [Wave 9](analysis/WAVE9_MORPHEME_COMPOUNDS_REBUS.md) |
| **Continuous prose across boustrophedon turns** | **SUPPORTED** | Cross-line PMI `-0.450` vs. `-0.902` null (`z = +4.69, p = 0.0020`); strongest on `C, P, H`; `I` line-independent | [Wave 6](analysis/WAVE6_SCRIBAL_LINEWRAP_TOPICS_CROSSSCRIPT.md) |
| **Cross-family formulaic echoes across unrelated tablets** | **SUPPORTED** | `DEDUP_10`: `92` shared cross-family 3-block shingle types vs. `10.39 ± 3.17` null (`z = +25.76, p = 0.005`); `ALL_13` stanza-pair count `106` (`z = +14.45`) | [Dedup Audit](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md) · [Waves 60–61](analysis/WAVES60_TO_61_STANZA_GENEALOGY_AND_CV_CLUSTERING.md) |
| **Honolulu `T` is a companion to Santiago Staff `I`** | **SUPPORTED** | Only `I` (`z = -14.04`) & `T` (`z = -2.26`) share periodic `076`; `I` is #1 match to `T` excl. `000/076` (`0.5919`), `Tail p = 0.0100`, NMF Topic 6 | [Periodicity](analysis/CALENDAR_PERIODICITY_LAYOUT_SCAN.md) · [T vs. I](analysis/STAFF_HONOLULU_T_COMPARISON.md) |
| **Metoro (1874) forward iconic alignment** | **SUPPORTED** | `82` lines (`A, B, C, E`), `z = +9.63, p = 0.0020` (`003` *maro* `+0.953`, `067` *niu* `+0.891`, `040` *marama* `+0.887`). Shows accurate *pictorial naming*, not syllabic reading | [Metoro & Kober](analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md) |
| **Pre-contact origin via 15th-c. Tablet `D`** | **OPEN** *(uniformity only)* | `D` matches 19th-c. grammar (`90.7%` `rongopy` / `93.8%` 3D; `17/0` slot order), but text statistics cannot rule out 19th-c. carving on old *Podocarpus* driftwood | [Dedup Audit](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md) · [Waves 56–57](analysis/WAVES56_TO_57_ORIGIN_AND_GLOTTOGRAPHIC_PROOF.md) |
| **Metoro-gloss → particle phonetic rebus (`8=ai, 5=hau, 3, 6`)** | **FALSIFIED** | All 4 permutation nulls fail (`exact=0/23 p=1.00`, `BWD > FWD`, `0/12` Roussel homophony metrics sig., token-level semantic entropy null; `5` `cos=-0.238`, `6` `-0.510`). Dual-function suffixes are productive grammatical markers, **not** proven rebuses | [Rebus Null Test](analysis/SWARM_REBUS_PARTICLE_NULL_TEST.md) · [Swarm Synthesis](analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md) |
| **External phonetic grids (`Alba-Research`, `kmasterfleek`, `rongorongo-lab`)** | **FALSIFIED** | `Alba-Research`: circular leakage (`corpus_derived_vocab.txt`), `20/48` vowels, `KAIKAI Fwd 1.60% < Bwd 2.73%`; `kmasterfleek` `Fwd < Bwd`; `rongorongo-lab` `len≥4 p = 0.774` | [External Claims Audit](analysis/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md) |
| **Compound boundaries (`-`) are real linguistic/structural units** | **MIXED** *(encoding-dependent)* | Under **Horley**, dash-stripped 10-tablet LOTO Harris hits **`10/10` tablets** (`-PMI = 0.5884`, `BE_bwd 0.6350 >> BE_fwd 0.4994`), **but collapses/inverts on raw `Barthel` (`-PMI = 0.4997, Δ = -0.0682`) & `phspaelti` (`Δ = -0.0610`)** (`SPLIT_ONLY` drives 91%). Omitting `ʔ` shifts Rapa Nui `IDS 238` `Δ` negative by `-0.043` to `-0.070` | [Round 3 Tests](analysis/SWARM_ROUND3_TESTS.md) · [25-Tablet Audit](analysis/SWARM_25TABLET_AND_STAFF_AUDIT.md) · [Morphosyntactic Tests](analysis/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.md) |
| **Recto vs. Verso corpus-wide genre shift** | **BORDERLINE** | `χ² = 10.03, p = 0.040` (`ALL_13`) drops to **`χ² = 8.73, p = 0.0683` (`DEDUP_10`)**; single-tablet flips (`G`: `3→76`, `H`: `Prose→10`) remain clear | [Dedup Audit](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md) · [Waves 58–59](analysis/WAVES58_TO_59_SUFFIX_PARADIGM_AND_DISCOURSE_MAP.md) |
| **2026 Sub-Glyph Abugida / Body-Part Stack (Dunn)** | **FALSIFIED** | Null Head→Left (`p = 0.6547`), null `Tail→Head` seam MI (`p = 0.2854` / `0.1976`), lower composite `AA` (`29.30` vs. `31.24/1k`) | [Abugida Test](analysis/ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md) |
| **Published phonetic keys & 960k-state blind SA** | **FALSIFIED** | Davletshin Core 7 (`p = 0.1229`), Freq-Rank (`BWD!`), 960k SA (`Fwd - Bwd = -0.0107`, `35.3%` agree); Horley-2021 + *kaikai* SA (`Fwd -3.4114 < Bwd -3.3890`) | [Phonetic Exhaustion](analysis/PHONETIC_EXHAUSTION_REPORT.md) · [Wave 39](analysis/WAVE39_RONGOPY_HORLEY2021_BENCHMARK.md) |
| **Barthel `001` = Rapa Nui *te* ("the")** | **FALSIFIED** | `001` takes bound suffixes `115×`, sits after figures `74.0%` (`380.001.003` `49×`), doubles standalone `29×` | [Wave 10](analysis/WAVE10_SIGN_001_FORENSICS.md) |
| **Santiago Staff (`I`) linear father→son king list** | **FALSIFIED** | Linear chaining `Tail[i]==Head[i+1]` is `1.28%` on `I` / `0.0%` on `T` vs. `0.94%` null (`p = 0.3127`) | [Wave 2](analysis/FRONTIER_WAVE2_COMPLETE_REPORT.md) · [T vs. I](analysis/STAFF_HONOLULU_T_COMPARISON.md) |
| **Maya/Egyptian-style initial phonetic complements** | **FALSIFIED** | Iconic signs sharing initial Rapa Nui syllables (`ma-`) show zero prefix sharing (`z = -0.11, p = 0.4910`; Wave 40 `p = 0.20–0.81`) | [Wave 7](analysis/WAVE7_LINGUISTIC_DECIPHERMENT_SUITE.md) · [Waves 40–42](analysis/WAVES40_TO_42_HYBRID_LOGOSYLLABIC_AND_LIGATURE_MORPHOLOGY.md) |

---

## Decoded Pre-Phonetic Grammar

Our Top-50 Grammar Lexicon covers **`63.7%`** of clean signs (`9,195 / 14,428`), and our Wave 13 interlinear parser anchors **`49.2%`** of all glyph groups (`5,247 / 10,668`) without assuming unverified phonetic values.

### Functional Dictionary of the Top 8 Geometric Signs (`24.3%` of Corpus)

*Note on glosses:* Grammatical roles come from distributional/morphosyntactic tests; italicized words (*maro*, *rima*, *henua*, etc.) are Metoro (1874) **pictorial/iconic labels**—not proven phonetic readings.

| Sign | Freq | Narr / Staff | Role Profile | Structural Role *(+ Metoro pictorial label)* |
| :---: | :---: | :---: | :--- | :--- |
| **`001`** | `770` | `5.02×` Narr | `44%` alone · `74%` after figure | Narrative core stem/modifier (`380.001.003` `49×`); falsified as *te* *(Metoro: henua)* |
| **`002`** | `443` | `2.19×` Narr | `76%` alone · `AA = 31` (`0` fused) | Free inanimate/abstract root (`+010` `30×`) *(Metoro: maitaki)* |
| **`004`** | `419` | `5.48×` Narr | `44%` alone · `40%` pre (`ΔH -0.79`) | Narrative opener root (locks onto `+064` `79×`) |
| **`006`** | `333` | `1.15×` Univ | `43%` suf · `50/50` animacy split | Genre-universal medial/bivalent suffix (`6→3` `11:0` unique) *(Metoro: rima)* |
| **`003`** | `433` | **`31.2×` Narr** | `79%` suf (`ΔH +0.62`) | Narrative-exclusive Slot-3 outer suffix (`3/59` unique, `d1 z=+9.57`) *(Metoro: maro)* |
| **`010`** | `293` | `1.17×` Univ | **`0.7%` alone** · `65%` suf | Strictly bound Inanimate medial/phrase-closer (`10→3` `11:0` unique) |
| **`076`** | `679` | **`33.0×` Staff** | `85%` suf | Animate Slot-3 suffix & periodic `I/T` stanza delimiter (`1/26` unique) |
| **`070`** | `142` | `0.57×` Both | `71%` alone · `ΔH +0.53` · `AA = 2` | Standalone pre-nominal particle/opener (`1.68×` Animate next) |

*(Similarly, `008` carries Metoro labels `ra'a` "sun" / `ahi` "fire"; any link to the Rapa Nui particle `ai` remains unverified speculation.)*

### Empirical Clause-Transition Rules (Wave 12)
- **Clause-Boundary Handoff:** `SUF_076_ANIM → PART_070` (**`4.54×`, `z = +8.14`**)
- **Parallel Chaining:** `SUF_RITUAL → SUF_RITUAL` (**`3.82×`, `z = +16.90`**) · `BARE_INAN → BARE_INAN` (**`2.58×`, `z = +8.05`**) · `COMPOUND_AB → COMPOUND_AB` (**`1.58×`, `z = +8.22`**)
- **Mutual Exclusions:** `SUF_076_ANIM` strongly repels both `SUF_RITUAL` (**`0.18×`, `z = -4.73`**) and `BARE_INAN` (**`0.14×`, `z = -4.57`**)

### Live Interlinear Gloss Sample (Wave 13)
- **Honolulu `T` (`Ta02`):** `[FIG(382)] [FIG(480)] [ROOT:opener(004)+ANIM] [GEO(073)] [REBUS:hand/five(rima)+RIT(074)] [GEO(048)+ANIM] → [PART:070] [GEO(053)] [FIG(322)+ANIM]`
- **Great Santiago (`Hr01`):** `[HEAD:person(200)] [GEO(009)] [FAUNA(755)] [GEO(050)+INAN] [GEO(005)] [ROOT:free_inan(002)] [ROOT:staff/mod(001)] [FIG(207) ← GEO(069)] [ICON:fish(ika)]`

---

## Corpus & Benchmark Scale

| Resource | Scale | Notes |
| :--- | :--- | :--- |
| **CEIPP Corpus** | `26/26` objects · `23/26` cleanly parsed | `283` lines · `10,998` groups · `14,821` atomic signs (`14,428` clean excl. `000`) |
| **Horley (2021) Core (`rongopy`)** | `13` tablets (`10` indep. in `DEDUP_10`) | `229` lines (`179` dedup) · `8,626` blocks (`6,658` dedup) · `13,260` clean atoms (`10,209` dedup) |
| **Pan-Polynesian LM** | `12,366,954` mapped syllables (`7` languages) | 6 19th-c. Bibles + Roussel (`12.20M` in `NON_MAORI_POLYNESIAN_BENCHMARK.md`) + Churchill + Thomson (`12.37M` total) |
| **Old Rapa Nui *Kaikai* Chants** | `603` lines (`2,508` words · `4,985` syls) | Barthel 1960, Blixen 1979, Fischer 1994 (via `rongopy`) |
| **Barthel Drawings** | `477` extracted glyph bitmaps | Paired with CEIPP vectors (`147` signs `freq ≥ 10`, `10,731` pairs; `r = +0.0564`) |
| **Damaged Restorations** | `1,446` calibrated restorations | 5-fold MLM + parallel witnesses (`Tier-1 Parallel`: `55.2%` Top-1 / `59.1%` Top-3) |
| **Primary Source Archive** | `49` verified primary sources | Manifest in [`data/ACQUISITION_MANIFEST_VERIFIED_2026-12-31_v7.csv`](data/ACQUISITION_MANIFEST_VERIFIED_2026-12-31_v7.csv) |

---

## Repository Map

### Key Audit & Synthesis Reports
- **[`DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md`](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md)** — **Start here.** Independent reproducible rerun of Waves 42, 54, and 56–60 under `DEDUP_10`, `UNIQUE_TYPES`, and `GEO→GEO` controls + `ABAB` resolution.
- [`PREPRINT_RONGORONGO_BENCHMARK_2026.md`](analysis/PREPRINT_RONGORONGO_BENCHMARK_2026.md) — 2026 benchmark preprint (12.37M-syllable pan-Polynesian control & identifiability ceiling)
- [`PHONETIC_EXHAUSTION_REPORT.md`](analysis/PHONETIC_EXHAUSTION_REPORT.md) — Hypothesis exhaustion + 960,000-state global SA identifiability proof
- [`NON_MAORI_POLYNESIAN_BENCHMARK.md`](analysis/NON_MAORI_POLYNESIAN_BENCHMARK.md) — Cross-Polynesian Bible benchmark (Māori, Rarotongan, Tahitian, Hawaiian, Samoan, Tongan)
- [`ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md`](analysis/ABUGIDA_SUBGLYPH_HYPOTHESIS_TEST.md) — 3-test empirical falsification of the 2026 sub-glyph body-part / abugida hypothesis
- [`METORO_1874_AND_KOBER_MORPHOSYNTAX.md`](analysis/METORO_1874_AND_KOBER_MORPHOSYNTAX.md) — Metoro 1874 iconic alignment (`z = +9.63`) & Kober Animate/Inanimate grid (`p = 2.77e-178`)

### Full Wave Index (`analysis/` + `data/`)

| Wave(s) | Focus | Report | Data / Code |
| :--- | :--- | :--- | :--- |
| **Swarm Master** | Complete 2026-12-31 swarm: sources, FSU queue, unsupervised 5-fold CV slots, `GEO→FIG` fix, rebus nulls, external audits, Harris boundaries | [`SWARM_MASTER_SYNTHESIS_2026-12-31.md`](analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md) | [`ACQUISITION_MANIFEST_SWARM.csv`](data/ACQUISITION_MANIFEST_SWARM.csv) · [`FSU_LIBRARY_ACQUISITION_QUEUE.md`](docs/FSU_LIBRARY_ACQUISITION_QUEUE.md) |
| **Swarm Round 2–3** | 25-tablet & Staff `I/Gv/T` · Phonemic `IDS 238` / `Kieviet 2017` · Calendar & 2019–2026 audit · FSU P0 deep read · Polarity controls & Top-40 atlas | [`25-TABLET`](analysis/SWARM_25TABLET_AND_STAFF_AUDIT.md) · [`IDS/KIEVIET`](analysis/SWARM_KIEVIET_IDS_BENCHMARK.md) · [`CALENDAR`](analysis/SWARM_CALENDAR_AND_LITERATURE_AUDIT.md) · [`FSU P0`](analysis/SWARM_FSU_P0_DEEP_READ.md) · [`ROUND 3`](analysis/SWARM_ROUND3_TESTS.md) | [`audit_25tablet`](scripts/audit_25tablet_and_staff.py) · [`kieviet_ids`](scripts/kieviet_ids_phonemic_benchmark.py) · [`mamari_diff`](scripts/audit_mamari_multi_transcriptions.py) · [`round3`](scripts/round3_decisive_controls.py) · [`SIGN_ATLAS`](data/SWARM_SIGN_ROLE_ATLAS.csv) |
| **Swarm Audits** | Slot/GEO→FIG CV · Rebus/particle nulls · External claims & encoding sensitivity · Morphosyntax & Harris boundaries | [`SLOT/GEO→FIG`](analysis/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.md) · [`REBUS NULL`](analysis/SWARM_REBUS_PARTICLE_NULL_TEST.md) · [`EXTERNAL`](analysis/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md) · [`MORPHOSYNTAX`](analysis/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.md) | [`geo_fig_and_slot_audit.py`](scripts/geo_fig_and_slot_audit.py) · [`metoro_particle_rebus_null.py`](scripts/metoro_particle_rebus_null.py) · [`external_claims_and_encoding_audit.py`](scripts/external_claims_and_encoding_audit.py) · [`morphosyntactic_breakthrough_tests.py`](scripts/morphosyntactic_breakthrough_tests.py) |
| **Dedup Audit** | Independent rerun of W42, W54, W56–60 (`DEDUP_10`, `UNIQUE_TYPES`, `GEO→GEO`) & *kaikai* typology resolution | [`DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md`](analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md) | [`DEDUP_AUDIT_WAVES42_TO_60.csv`](data/DEDUP_AUDIT_WAVES42_TO_60.csv) · [`rerun_waves_dedup_audit.py`](scripts/rerun_waves_dedup_audit.py) |
| **Waves 60–61** | Cross-tablet stanza genealogy (`DEDUP_10`: `92` cross-family 3-block types, `z=+25.76`) & multi-feature CV allograph audit (`AUROC 0.5818`) | [`WAVES60_TO_61_STANZA_GENEALOGY_AND_CV_CLUSTERING.md`](analysis/WAVES60_TO_61_STANZA_GENEALOGY_AND_CV_CLUSTERING.md) | [`WAVE60`](data/WAVE60_STANZA_GENEALOGY_NETWORK.csv) · [`WAVE61`](data/WAVE61_CV_ALLOGRAPH_CLUSTERING.csv) · [`rongorongo_lab.py`](rongorongo_lab.py) · [`rongorongo_explorer.html`](rongorongo_explorer.html) |
| **Waves 58–59** | Slot-3 mutual exclusion (`99.13%` dedup) & concord paradigm; 13-tablet discourse genre map (`χ²=8.73, p=0.068` dedup) | [`WAVES58_TO_59_SUFFIX_PARADIGM_AND_DISCOURSE_MAP.md`](analysis/WAVES58_TO_59_SUFFIX_PARADIGM_AND_DISCOURSE_MAP.md) | [`WAVE58`](data/WAVE58_SUFFIX_PARADIGM_DECODING.csv) · [`WAVE59`](data/WAVE59_TABLET_DISCOURSE_GENRE_MAP.csv) |
| **Waves 56–57** | Tablet `D` grammatical uniformity (old-wood caveat open); block-level compression (`H2/H1=0.446` dedup) & `9` dual-function picture-word suffixes | [`WAVES56_TO_57_ORIGIN_AND_GLOTTOGRAPHIC_PROOF.md`](analysis/WAVES56_TO_57_ORIGIN_AND_GLOTTOGRAPHIC_PROOF.md) | [`WAVE56`](data/WAVE56_PRECONTACT_GRAMMAR_CONTINUITY.csv) · [`WAVE57`](data/WAVE57_GLOTTOGRAPHIC_AND_REBUS_AUDIT.csv) |
| **Waves 54–55** | 4-slot morphological template (`90.7%` dedup / `85.5%` unique; `GEO→GEO 82%`, `GEO→FIG 41–44%`) & stanza segmentation (`140` stanzas) | [`WAVES54_TO_55_TEMPLATE_AND_STANZA_GRAMMAR.md`](analysis/WAVES54_TO_55_TEMPLATE_AND_STANZA_GRAMMAR.md) | [`WAVE54`](data/WAVE54_MULTISUFFIX_SLOT_TEMPLATE.csv) · [`WAVE55`](data/WAVE55_STANZA_SEGMENTATION.csv) |
| **Waves 51–53** | `HEAD×SUFFIX` selection, poetic couplet concord (`d=1 z=+11.22`; `d=2 z=+25.24`), & 6-class phrase templates | [`WAVES51_TO_53_COMPOUND_GRAMMAR_AND_COUPLET_SYNTAX.md`](analysis/WAVES51_TO_53_COMPOUND_GRAMMAR_AND_COUPLET_SYNTAX.md) | [`WAVE51`](data/WAVE51_HEAD_SUFFIX_SELECTION.csv) · [`WAVE52`](data/WAVE52_POETIC_COUPLET_GRAMMAR.csv) · [`WAVE53`](data/WAVE53_COMPOUND_PHRASE_SYNTAX.csv) |
| **Waves 46–50** | Non-HPQ diffs, compound semantics, even-lag MI peaks (`d=2,4`), line-wrap continuity (`z=+2.58`), & 3D Tablet `D` JSD (`z=+0.82`) | [`WAVES46_TO_50_GRAND_CLOSURE_SUITE.md`](analysis/WAVES46_TO_50_GRAND_CLOSURE_SUITE.md) | [`WAVE46`](data/WAVE46_NONHPQ_PARALLEL_DIFFS.csv) · [`WAVE47`](data/WAVE47_COMPOUND_DISTRIBUTIONAL_SEMANTICS.csv) · [`WAVE48`](data/WAVE48_LONG_RANGE_MI_DECAY.csv) · [`WAVE49`](data/WAVE49_COMPOUND_LINE_WRAP_CONTINUITY.csv) · [`WAVE50`](data/WAVE50_DIACHRONIC_TABLET_D_OUTLIER.csv) |
| **Waves 43–45** | `H–P–Q` variant diffs, compound-block word grammar, & Staff `I` roster forensics (`512` entries, `0.78%` chain) | [`WAVES43_TO_45_FINAL_COMPUTATIONAL_FRONTIER.md`](analysis/WAVES43_TO_45_FINAL_COMPUTATIONAL_FRONTIER.md) | [`WAVE43`](data/WAVE43_VARIANT_SPELLING_DIFFS.csv) · [`WAVE44`](data/WAVE44_COMPOUND_WORD_LEVEL_GRAMMAR.csv) · [`WAVE45`](data/WAVE45_STAFF_PROPER_NAME_FORENSICS.csv) |
| **Waves 40–42** | Hybrid logosyllabic model (nulls), bound-affix morphology, & fused vs. unfused directional symmetry resolution (`88.8%` vs. `9.8%` dedup) | [`WAVES40_TO_42_HYBRID_LOGOSYLLABIC_AND_LIGATURE_MORPHOLOGY.md`](analysis/WAVES40_TO_42_HYBRID_LOGOSYLLABIC_AND_LIGATURE_MORPHOLOGY.md) | [`WAVE40`](data/WAVE40_HYBRID_LOGOSYLLABIC_MODEL.csv) · [`WAVE41`](data/WAVE41_BOUND_AFFIX_MORPHOLOGY.csv) · [`WAVE42`](data/WAVE42_FUSED_VS_UNFUSED_CONTROL.csv) |
| **Wave 39** | `rongopy` + Horley (2021) 126-sign encoding, 146 parallels (`290` starter, `711` ender), & *kaikai* SA control (`Fwd < Bwd`) | [`WAVE39_RONGOPY_HORLEY2021_BENCHMARK.md`](analysis/WAVE39_RONGOPY_HORLEY2021_BENCHMARK.md) | [`WAVE39`](data/WAVE39_RONGOPY_HORLEY2021_BENCHMARK.csv) |
| **Wave 38** | 2021–2026 external literature audit: 3D Tablet `D` (`0.9442` cos), Davletshin `530` title slot, & Korovina (2026) stress-test | [`WAVE38_EXTERNAL_2021_2026_LITERATURE_BENCHMARK.md`](analysis/WAVE38_EXTERNAL_2021_2026_LITERATURE_BENCHMARK.md) | [`WAVE38`](data/WAVE38_EXTERNAL_2021_2026_BENCHMARK.csv) |
| **Waves 36–37** | Old Rapa Nui particle solver (null: `Fwd < Bwd, p=0.6883`) & Mamari calendar cross-check | [`WAVE36_37_OLD_RAPANUI_PARTICLE_SOLVER_AND_MAMARI_ROSETTA.md`](analysis/WAVE36_37_OLD_RAPANUI_PARTICLE_SOLVER_AND_MAMARI_ROSETTA.md) | [`WAVE36`](data/WAVE36_PARTICLE_SYNTACTIC_SOLVER.csv) · [`WAVE37`](data/WAVE37_MAMARI_ROSETTA_CROSSCHECK.csv) |
| **Waves 32–35** | Thomson chants, CV allographs, `H–P–Q` stemmatics, `000` imputation, & posterior bounds (`53.35` bits) | [`WAVES32_TO_35_ROUTES1_TO_4.md`](analysis/WAVES32_TO_35_ROUTES1_TO_4.md) | [`WAVE32`](data/WAVE32_THOMSON_CHANT_ALIGNMENT.csv) · [`WAVE33`](data/WAVE33_CV_ALLOGRAPH_DISCOVERY.csv) · [`WAVE34`](data/WAVE34_STEMMATICS_IMPUTATION_REBUS.csv) · [`WAVE35`](data/WAVE35_CONSTRAINED_POSTERIOR_BOUNDS.csv) |
| **Wave 31** | Constrained decipherment edition (`40` verified anchors, `27` 100%-anchored passages) | [`WAVE31_CONSTRAINED_DECIPHERMENT_EDITION.md`](analysis/WAVE31_CONSTRAINED_DECIPHERMENT_EDITION.md) | [`DECODED_PASSAGES`](data/WAVE31_DECODED_PASSAGES.csv) |
| **Waves 21–30** | Compendium: `26` CMH Metoro anchors, PPMI-SVD, `Gv↔I↔T`, typology closure (`β=0.402`), & entropy ceiling | [`WAVES21_TO_30_EXHAUSTIVE_COMPENDIUM.md`](analysis/WAVES21_TO_30_EXHAUSTIVE_COMPENDIUM.md) | [`WAVE21`](data/WAVE21_TOP3_FRAMES_FORENSICS.csv)–[`WAVE30`](data/WAVE30_ENTROPY_CEILING_COMPENDIUM.csv) |
| **Waves 17–20** | Cross-genre bridge, clause boundaries, 21-tablet chant index, & 5-fold CV benchmark | [`WAVES17_TO_20_SYNTHESIS_AND_BENCHMARK.md`](analysis/WAVES17_TO_20_SYNTHESIS_AND_BENCHMARK.md) | [`WAVE17`](data/WAVE17_CROSS_GENRE_BRIDGE.csv)–[`WAVE20`](data/WAVE20_MASTER_BENCHMARK_AND_FRONTIER.csv) |
| **Wave 16** | Staff `I` & Honolulu `T` entry-head forensics & genealogy chaining falsification | [`WAVE16_STAFF_ENTRY_HEAD_FORENSICS.md`](analysis/WAVE16_STAFF_ENTRY_HEAD_FORENSICS.md) | [`STAFF_CHAINING_TESTS`](data/WAVE16_STAFF_CHAINING_TESTS.csv) · [`POST076`](data/WAVE16_POST076_RARE_ENTRY_HEADS.csv) |
| **Wave 15** | Canonical allograph corpus (`54→22`), hidden formulas, & `89.7%` syntactic parse | [`WAVE15_CANONICAL_ALLOGRAPH_PARSER.md`](analysis/WAVE15_CANONICAL_ALLOGRAPH_PARSER.md) | [`ALLOGRAPH_CLUSTERS`](data/WAVE15_CANONICAL_ALLOGRAPH_CLUSTERS.csv) · [`FORMULAS`](data/WAVE15_CANONICAL_CROSSFAMILY_FORMULAS.csv) · [`SYNTAX`](data/WAVE15_CANONICAL_CLAUSE_SYNTAX.csv) |
| **Wave 14** | Parallel substitutions, 143-sign classifier, `L=3/4` ligatures, & Mamari ethnography | [`WAVE14_ADVANCED_GRAMMAR_AND_CALENDAR.md`](analysis/WAVE14_ADVANCED_GRAMMAR_AND_CALENDAR.md) | [`SUBS`](data/WAVE14_PARALLEL_SUBSTITUTIONS.csv) · [`CLS`](data/WAVE14_EXTENDED_SIGN_CLASSIFIER.csv) · [`LIG`](data/WAVE14_MULTISIGN_LIGATURE_GRAMMAR.csv) · [`MAM`](data/WAVE14_MAMARI_ETHNOGRAPHY_AUDIT.csv) |
| **Waves 7–13** | Grammar, syntax, `001` forensics, head-initial compounds, & Top-50 lexicon | [`WAVE13`](analysis/WAVE13_INTERLINEAR_GRAMMAR_GLOSSES.md) · [`WAVE12`](analysis/WAVE12_FULL_GRAMMAR_SYNTAX.md) · [`WAVE11`](analysis/WAVE11_CORE_GEOMETRIC_DICTIONARY.md) · [`WAVE10`](analysis/WAVE10_SIGN_001_FORENSICS.md) · [`WAVE9`](analysis/WAVE9_MORPHEME_COMPOUNDS_REBUS.md) · [`WAVE8`](analysis/WAVE8_PARTICLES_AND_PHRASE_SEGMENTATION.md) · [`WAVE7`](analysis/WAVE7_LINGUISTIC_DECIPHERMENT_SUITE.md) | `data/WAVE7_*.csv`–`data/WAVE13_*.csv` |
| **Waves 1–6** | Paleography, line-wrap, topics, `I` vs. `T`, calendar, HMM, & solvers | [`WAVE6`](analysis/WAVE6_SCRIBAL_LINEWRAP_TOPICS_CROSSSCRIPT.md) · [`T vs. I`](analysis/STAFF_HONOLULU_T_COMPARISON.md) · [`Periodicity`](analysis/CALENDAR_PERIODICITY_LAYOUT_SCAN.md) · [`Wave 4`](analysis/WAVE4_HMM_POS_AND_TRIGRAM_SOLVER.md) · [`Wave 2`](analysis/FRONTIER_WAVE2_COMPLETE_REPORT.md) · [`Six Frontier`](analysis/SIX_FRONTIER_EXPERIMENTS.md) · [`Mamari`](analysis/MAMARI_CALENDAR_CROSSREADING_AUDIT.md) · [`Imputation`](analysis/DAMAGED_GLYPH_IMPUTATION_REPORT.md) · [`Gap Suite`](analysis/GAP_CLOSING_STRUCTURAL_SUITE.md) | `data/WAVE6_*.csv`, `data/STAFF_*.csv`, `data/CALENDAR_*.csv`, `data/ROUSSEL_1908_LEXICON_EXTRACTED.csv`, etc. |
