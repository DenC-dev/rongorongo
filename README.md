# Rongorongo Corpus Project

**Live Workbench:** [https://denc-dev.github.io/rongorongo/](https://denc-dev.github.io/rongorongo/)  
**Repository:** [https://github.com/DenC-dev/rongorongo](https://github.com/DenC-dev/rongorongo)  
**Author:** Dennis Crowley

The first browser-native computational epigraphy workbench for Rapa Nui's undeciphered Rongorongo script. Built for the **Gemini API New Year Virtual Hackathon**, it pairs **Gemini 2.5 multimodal tool calling** with deterministic Monte Carlo permutation testing across **20 deduplicated Rongorongo tablets (8,801 sign blocks, 1,383 stripped stems)**, and opens the same statistical engine to Linear A or any uploaded CSV/JSON script corpus.

## Why This Matters: Five Independent Origins of Writing

Direct radiocarbon dating of Tablet D (Échancrée) by Ferrara et al. (2024, *Scientific Reports* 14:2794) dates the wood to **1493–1509 cal AD**, more than two centuries before European arrival in 1722. Across our Waves 1–73 and Swarm Round 1–3 audits, Tablet D matches the exact morphosyntactic grammar of 19th-century tablets (**`89.7%` out-of-sample Bradley–Terry slot accuracy**, `26/29, z = +3.96, p = 0.001`), demonstrating a mature, standardized script — while noting honestly that wood dating alone cannot physically exclude later reuse of old *Podocarpus* driftwood. Combined with **Valério (2024)** and **de Souza (2025)**, the evidence points to a structured, predominantly **logographic/morphemic** writing system rather than a pure ~50-sign CV syllabary.

## How Gemini 2.5 Powers the Workbench

The live web application runs entirely in the browser (`docs/index.html`) with no backend server required:

- **3-Tool Agentic Loop (Up to 5 Rounds):** Using Gemini 2.5 Flash or Gemini 2.5 Pro with function calling, a researcher types any natural-language epigraphic question and Gemini autonomously selects, runs, and cross-checks three deterministic browser tools:
  1. `execute_epigraphy_kernel`: Runs exact Monte Carlo permutation nulls (200 to 5,000 seeded shuffles) across 8 statistical kernels (suffix chaining, stem spacing, JSD boundary scans, word vs. syllable typology, reduplication, directed pairs, suffix lock, and tablet enrichment).
  2. `inspect_sign_concordance`: Queries live frequencies, tablet distributions, suffix profiles, and left/right neighbors for any Barthel stem.
  3. `compare_tablets`: Computes shared 4-stem formulas and vocabulary overlap across tablets.
- **Multimodal Vision Specimen Analysis:** Upload any tablet photograph (or load built-in 1-click museum specimens for Birdman and Santiago Staff I). Gemini 2.5 visually inspects the carved signs, identifies candidate Barthel stems, and immediately runs live statistical verification against the 8,801-block corpus.
- **Zero-Key Live Mode + Reproducible Python Export:** Judges and visitors can test all 6 guided investigations, run a 3-step live demo, inspect all 20 digitized tablets, or export any statistical test as a standalone pure-stdlib `.py` reproduction script without entering an API key.
- **Universal Script Engine:** Switch instantaneously from Rongorongo to the built-in Linear A sample or upload any custom CSV/JSON transcription to run the same permutation kernels.

## Complete Digitized Tablets Edition

The **Tablets** view provides a full digital edition of all 20 deduplicated Rongorongo artifacts (`A, B, C, D, E, F, G, H, I, J, L, M, N, O, R, S, T, U, V, X`, excluding parallel copies `K, P, Q`):

- **Individual Archival Photographs:** All 20 tablets display their own artifact photograph in both the 20-tablet index and the full detail plate.
- **Authentic Barthel (1958) Tracings:** Digitized tablet lines render using 52 published Barthel museum vector tracings with authentic suffix ligature attachments, reverse-boustrophedon 180-degree alternating line orientation, optional Barthel code overlays, live sign highlighting, and `.txt` export.

## Headline Verified Findings (Waves 1–73)

Verified by pure-stdlib Python scripts (`scripts/`, `results/`) and reproducible live inside the browser workbench:

| Structural Finding | Rongorongo Observed | Benchmark / Null | Statistical Evidence |
| :--- | :--- | :--- | :--- |
| Word-level entropy (H1) | 8.15 bits | Rapa Nui oral words: 8.13 bits | Matches words; diverges from CV syllables (5.06 bits) |
| Heaps' Law growth (beta) | 0.6491 | Rapa Nui oral words: 0.6438 | Diverges from CV syllables (0.1974) |
| Good-Turing unseen mass | 9.21% | Rapa Nui oral words: 9.49% | 811 of 1,383 stems (58.6%) are hapax legomena |
| Immediate reduplication (X-X) | 42.72 per 1k | Rapa Nui combined: 47.98 per 1k | Z = +22.58 (AB-AB: 10.45 per 1k, Z = +67.53) |
| Reading direction (fused vs. linear) | 28 of 29 forward | 50% chance baseline | 96.6% left-to-right (`p = 1.12e-7`) |
| Suffix `.3` enumeration lists | 86.2%–87.9% distinct stems | Permutation null | Z = +24.86 consecutive distinct-stem chaining |
| Suffix `.10` reduplicative mark | 61.9% identical stems | Permutation null | Z = +6.60 |
| Suffix `.76` stanza opener (Staff `I`) | 91 of 98 stanzas (`I.csv`: `92/97` post-`999`) | Permutation null | Z = +12.70 (`p = 2.12e-41` post-`999`) |
| Sacred refrain `380.1` (`C, E, G, N`) | 0 self-adjacencies | 7.47 expected by chance | Z = -3.09 spacing; 69/71 tokens carry `.1` (97.2%) |
| Mamari (`C`) Moon Calendar boundary | Auto-detected at `Ca06` | Unsupervised JSD (`W = 40`) | Z = +4.73; refutes second calendar on Keiti (`cos = 0.0274`) |
| Corpus-internal decipherment ceiling | 141 stems `≥ 10×` (74.0% tokens) | Lag-1 MI: 0.256 vs. 0.658 bits | Telegraphic register; phonetic reading requires external anchors |

## Swarm Master Audit & FSU P0 Deep Read (Rounds 1–3, 2026-12-31 / 2027-01-01)

Start with **[`analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md`](analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md)** for our independent **11-worker, 9-script** cross-audit and **6 newly acquired FSU Library PDFs** (untracked in `research_materials/downloads/`: **Barthel 1958/2013, Davletshin 2012 & 2022, Valério 2024, de Souza 2025, Orliac 2005**):

- **Strong confirmations across 25 tablets (`22` independent):**
  - `W42` `HEAD→SUFF` strengthens (`89.7%` Horley, `GG = 85.2%`; `89.1%` raw Barthel, `GG = 81.2%`).
  - **Unsupervised 5-fold CV Bradley–Terry slot order** (zero hardcoded slots!) rises **`81.2% → 82.9%` (`UNSEEN 80.9%`, `ρ = 0.954`; raw Barthel `80.9%`)**; out-of-sample `CLASSIC_10 → NEW_ALL` = **`87.8%` (`166/189`; `I = 87.8%`, `T = 85.7%`)**, and **Tablet `D` = `89.7%` (`26/29`, `p = 0.001`)**.
  - **`GEO→FIG` reversal solved:** `8/8` `DEDUP_10` OK = `6/10→711` (`711` is a pure Slot-3 outer suffix — independently matching **Valério 2024's `?rava`** postverbal intensifier!); `6/10` violations = `SAME_RAW` Horley bilateral-arm circumfixes; copy `P` drove `45.5%` of `ALL_13` violations.
  - **Field convergence:** Both **Valério (2024)** and **de Souza (2025)** reject pure ~50-sign CV syllabaries in favor of predominantly logographic/morphemic models.
- **Essential corrections & falsifications (avoid overclaiming):**
  - **W58 Slot-3 mutual exclusion (`99.13%`)** is **pure single-slot positional competition** — strict `(len(tail), pos)`-preserving null gives **`O/E = 1.00, p = 0.605`** on 25 tablets (no extra semantic taboo).
  - **Harris `BE_bwd >> BE_fwd` & `-PMI` are encoding-dependent:** Strong on Horley (`0.6350 vs. 0.4994, -PMI = 0.5881`), **collapse/invert on raw Barthel (`Δ = -0.0682, -PMI = 0.4997`) & `phspaelti` (`Δ = -0.0610`)** (`SPLIT_ONLY` drives 91%).
  - **Glottal-stop distortion (`IDS Rapa Nui 238`, `1,315` native entries):** Omitting `ʔ` inflates bare `V`-onset `13.5% → 24.6%` and moves `a` from `#6 (160) → #1 (379)`. Across **`144` phonetic-key tests**, zero pass robustly across encodings & LMs.
  - **Falsified hypotheses:** All Metoro→particle phonetic rebus claims (`8=ai, 5=hau, 3, 6`; `exact = 0/23`, `BWD > FWD`, `0/12` homophony sig.), all 3 external phonetic grids (`Alba-Research`, `kmasterfleek`, `rongorongo-lab`), `70` as opener (actually suffix-like, `EOS = 66.7%`), and `1→3`/`9→5` token-level pairs (formula-inflated: `4:1, 4:0` unique).
  - **Corpus bugs caught:** `rongopy C.csv` drops `040-040-040-390.041` at `Ca8` start (fixing leaves **zero** headline verdicts changed); `rongorongo_top_corpus.json` has a **59-mismatch off-by-one `<link>` shift** on `Ca06–Ca09`; `Davletshin (2012)` `040→200` is `0/0` in raw CEIPP (`12` `040→300` + `3` `041→300`); `Valério (2024)` prints `390.40` typo twice for `390.041`.

## Repository Layout

- `docs/index.html`: Self-contained live web application published via GitHub Pages.
- `rongorongo_lab.py` & `rongorongo_explorer.html`: Standalone Python CLI parser (`--self-test` passes) and offline interactive explorer synced to `DEDUP_10` / Round 1 findings.
- `scripts/`: Pure-stdlib Python analysis, benchmark, and falsification scripts across Waves 1–73 + Swarm Rounds 1–3 (`rerun_waves_dedup_audit.py`, `geo_fig_and_slot_audit.py`, `metoro_particle_rebus_null.py`, `external_claims_and_encoding_audit.py`, `morphosyntactic_breakthrough_tests.py`, `audit_25tablet_and_staff.py`, `kieviet_ids_phonemic_benchmark.py`, `audit_mamari_multi_transcriptions.py`, `round3_decisive_controls.py`).
- `results/` & `data/`: Structured JSON/CSV outputs including [`data/SWARM_SIGN_ROLE_ATLAS.csv`](data/SWARM_SIGN_ROLE_ATLAS.csv) (Top-40 Sign Role Atlas) and [`data/ACQUISITION_MANIFEST_SWARM.csv`](data/ACQUISITION_MANIFEST_SWARM.csv).
- `analysis/`: Full technical reports, led by [`SWARM_MASTER_SYNTHESIS_2026-12-31.md`](analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md), [`SWARM_25TABLET_AND_STAFF_AUDIT.md`](analysis/SWARM_25TABLET_AND_STAFF_AUDIT.md), [`SWARM_FSU_P0_DEEP_READ.md`](analysis/SWARM_FSU_P0_DEEP_READ.md), [`SWARM_KIEVIET_IDS_BENCHMARK.md`](analysis/SWARM_KIEVIET_IDS_BENCHMARK.md), [`SWARM_CALENDAR_AND_LITERATURE_AUDIT.md`](analysis/SWARM_CALENDAR_AND_LITERATURE_AUDIT.md), [`SWARM_ROUND3_TESTS.md`](analysis/SWARM_ROUND3_TESTS.md), and [`PREPRINT_RONGORONGO_BENCHMARK_2026.md`](analysis/PREPRINT_RONGORONGO_BENCHMARK_2026.md).
- `docs/FSU_LIBRARY_ACQUISITION_QUEUE.md` & `docs/SUBMISSION_CHECKLIST.md`: Source queue and venue submission checklist.
- `DATED_RECORD.md`, `docs/LITERATURE_BENCHMARK_AUDIT.md`, and `.github/workflows/ci_verify.yml`: Chronological log, literature audit, and CI verification.

## Quick Start

1. **Use online:** Open [https://denc-dev.github.io/rongorongo/](https://denc-dev.github.io/rongorongo/) in any modern browser.
2. **Run with Gemini 2.5:** Click **Gemini Key** in the top navigation bar, paste a Gemini API key (stored locally in your browser only), select **Gemini 2.5 Flash** or **Gemini 2.5 Pro**, and click **Ask Gemini**.
3. **Run local Python verification:**
   ```bash
   git clone https://github.com/DenC-dev/rongorongo.git
   cd rongorongo
   python3 -m unittest discover -s tests
   python3 rongorongo_lab.py --self-test
   ```

## Citation and References

- Barthel, T. S. (1958 / 2013 reprint). *Grundlagen zur Entzifferung der Osterinselschrift*. Hamburg / De Gruyter Mouton.
- Davletshin, A. (2012). Numerals and phonetic complements in the *kohau rongorongo* script of Easter Island. *JPS*, 121(3), 243–274.
- Davletshin, A. (2022). The script of Rapa Nui (Easter Island) is logosyllabic, the language is East Polynesian. *JPS*, 131(2), 185–220.
- de Souza, J. G. (2025). A statistical reassessment of rongorongo texts I, Gv, and T. *DSH*, 40(4), 1126–1142.
- Ferrara, S., Tassone, L., Kromer, B., Talamo, S., et al. (2024). The invention of writing on Rapa Nui (Easter Island): New radiocarbon dates on the Rongorongo script. *Scientific Reports*, 14, 2794. [https://doi.org/10.1038/s41598-024-53063-7](https://doi.org/10.1038/s41598-024-53063-7)
- Kieviet, P. (2017). *A Grammar of Rapa Nui*. Language Science Press.
- Orliac, C. (2005). The Rongorongo tablets from Easter Island: Botanical identification and 14C dating. *Archaeology in Oceania*, 40(3), 115–119.
- Pozdniakov, K. (1996). Les bases du déchiffrement de l'écriture de l'île de Pâques. *JSO*, 103(2), 289–303.
- Valério, M. (2024). The Rongorongo 'Lunar Calendar' of Rapa Nui and the Type of Script. In *Writing from Invention to Decipherment*, Oxford University Press, pp. 189–224.
- Valério, M., Tamburini, F., & Corazza, M. (2026). Computational phylogenetics of East Polynesian lunar calendars. *PLOS ONE*, 21(7), e0353287.
