# Submission Readiness Checklist — Rongorongo Benchmark Paper

**Manuscript:** [`analysis/PREPRINT_RONGORONGO_BENCHMARK_2026.md`](../analysis/PREPRINT_RONGORONGO_BENCHMARK_2026.md)  
**Target Venues:** arXiv (`cs.CL`) · *LT4HALA @ LREC* · *Cryptologia* · *Rapa Nui Journal*  
**Updated:** `2026-12-31` (post–Round 1 swarm audit)

---

## 1. Scientific & Statistical Consistency

- [x] Every structural claim reports **`DEDUP_10`** (dropping `K, P, Q`) and **`UNIQUE_TYPES_DEDUP_10`** alongside `ALL_13`.
- [x] Unsupervised **5-fold CV Bradley–Terry** slot accuracy reported (`80.9%`, `79.2%` `DIFF_RAW`, `78.6%` uniq, `76.2%` unseen; `ρ = 0.9285`; new outer signs `37, 77`).
- [x] **Tablet `D`** framed strictly as *grammatical uniformity* (`26/29 = 89.7%`, Fisher `p = 0.332` vs. `OTHER_9`), with old-wood driftwood caveat explicit.
- [x] **`GEO→FIG` reversal** documented and resolved (`8/8` OK = `6/10→711`, `6/10` viol = `SAME_RAW` circumfixes, `4/10` `DIFF_RAW`, copy `P` = `45.5%` of `ALL_13` viols).
- [x] **W58 mutual exclusion** corrected against **position-preserving null** (`pos_E = 2.64, O/E = 1.894, p = 0.964` — single-slot competition, no extra semantic taboo).
- [x] **Rebus/particle claims** (`8: ahi→ai`, `5: hau→hau`, `3: maro`, `6: rima`) explicitly falsified across all 4 nulls; Metoro (1874) glosses labeled **strictly pictorial**.
- [x] **Sign `70`** corrected (`rel_pos = 0.697, EOS = 0.667`; only **`4`** is truly block-initial, `BOS = 0.739`).
- [x] **Harris boundary polarity inversion** reported (`10/10` LOTO tablets, RR `BE_bwd = 0.6352 >> BE_fwd = 0.4996` vs. *kaikai* `BE_fwd = 0.6025 > BE_bwd = 0.5372`).
- [x] **External phonetic grids** (`Alba-Research`, `kmasterfleek`, `rongorongo-lab`) independently audited and reported transparently with exact code-leakage/control findings.
- [x] **Cross-encoding sensitivity** verified (`Horley_2021`, `Barthel_Raw_Base`, `phspaelti_RR_corpus` A–F, `rongopy_simple`), incl. `Aa7` `025a.009:005j` vs. `025a.005j.009` and `rongopy C.csv` omission of `040-390.041`.
- [ ] **Integrate Round 2 swarm outputs** once finalized (`@kuba-staff-audit` 25-tablet & Staff `I/Gv/T`, `@kieviet-ids-lex` IDS Rapa Nui 238 & Kieviet 2017, `@calendar-deep-dive` Mamari multi-transcription & 2024–2026 papers).
- [ ] **Verify every number in final LaTeX/DOCX tables** against regenerated `data/*.csv` outputs via a single check script.

---

## 2. Reproducibility & Code Hygiene

- [x] All Round 1 swarm scripts (`scripts/geo_fig_and_slot_audit.py`, `scripts/metoro_particle_rebus_null.py`, `scripts/external_claims_and_encoding_audit.py`, `scripts/morphosyntactic_breakthrough_tests.py`, `scripts/rerun_waves_dedup_audit.py`) are **pure Python stdlib** (zero external dependencies) with fixed seeds and deterministic outputs.
- [x] `rongorongo_explorer.html` synced to Round 1 findings and JS syntax verified via `node --check`.
- [ ] Commit/tag a clean reproducibility snapshot (`v1.0-benchmark`) on GitHub and mint a **Zenodo archival DOI** before submission.
- [ ] Add top-level `REPRODUCE.md` (or single `Makefile` / shell snippet) mapping each paper table to its exact `python3 scripts/*.py` command and runtime.
- [ ] Document external repo commits/SHAs pinned for `rongopy`, `phspaelti/RR-corpus`, `KubaFracek/rongorongo-decipherment-lab`, `jgregoriods/santiago-staff`, `rochal/rongorongo`, `Frostbyrne/rongorongo-tested`, `Alba-Research/rongorongo-decipherment`, `kmasterfleek/rongorongo`, and `john-agentic-ai-tools/rongorongo-lab`.
- [ ] Verify historical Wave 1–55 reproduction scripts for the CEIPP baseline stats (`12.37M` PEP LM, SA falsification, Metoro 82-line alignment, 477-drawing CV, 145-block scribal confusion) are all checked in or explicitly archived.

---

## 3. Licensing, Copyright & Data Governance

- [x] `research_materials/.gitignore` contains `*` so copyrighted PDFs, monographs, and large downloads are **never committed** to Git.
- [ ] Add an explicit root **`LICENSE`** file (e.g., **MIT** for code, **CC BY 4.0** for original benchmark CSVs/docs) and note third-party upstream licenses in `THIRD_PARTY_NOTICES.md`.
- [ ] Confirm **zero copyrighted Barthel (1958) / Horley (2021) / Fischer (1997) scans or full book texts** are redistributed in the repo or supplementary archive (cite tracings/catalog codes; distribute derived statistical tables and scripts only).
- [ ] Verify license terms for external open datasets before bundling any excerpts:
  - `IDS Rapa Nui 238` — CC BY 4.0 (safe with attribution).
  - `Valério, Tamburini & Corazza (2026 PLOS ONE)` — CC BY 4.0.
  - `KubaFracek/rongorongo-decipherment-lab` — MIT.
  - `INSCRIBE ERC` 3D models — require written permission from Silvia Ferrara (`s.ferrara@unibo.it`) if images/meshes are shown.
  - 19th-century Polynesian Bibles, Roussel (1908), Churchill (1912), Thomson (1891) — public domain (verify edition dates).

---

## 4. Ethical, Cultural & Rapa Nui Community Context

- [ ] Include an explicit **Cultural Heritage & Community Stewardship Statement** acknowledging that Rongorongo tablets are ancestral *taonga* / cultural heritage of the **Rapa Nui people** (dispersed largely in 19th-century museum collections outside Rapa Nui).
- [ ] Frame findings respectfully and soberly: distinguish **statistical/structural observations** from living Rapa Nui linguistic/cultural authority, avoid sensationalist "cracked/deciphered" language, and avoid reductive claims about oral tradition.
- [ ] Credit **Rapa Nui language revitalization & scholarly resources** accurately (e.g., *kaikai* string-figure chants, Englert, Fuentes, Kieviet 2017, contemporary Rapa Nui scholars and Museo Antropológico Padre Sebastián Englert / MAPSE where relevant).
- [ ] Consider outreach / courtesy sharing of the open benchmark preprint with Rapa Nui cultural/academic contacts and *Rapa Nui Journal* editors.
- [ ] Disclose AI-assisted computational tooling transparently per venue policy (*arXiv*, *LREC/LT4HALA*, *Cryptologia*, *Rapa Nui Journal* author guidelines).

---

## 5. Citations & Venue-Specific Formatting

- [ ] Build a clean, deduplicated **`references.bib`** verifying every DOI, volume, issue, page range, and author spelling — especially:
  - Barthel (1958), Fischer (1997), Horley (2005, 2009, 2011, 2012, 2021), Orliac (2005), Pozdniakov (1996), Pozdniakov & Pozdniakov (2007), Guy (1982, 1990, 2006)
  - Davletshin (2012, 2016, 2022), Melka (2008, 2009a–c, 2013), Harris & Melka (2011a/b), Melka & Schoch (2020, 2024, 2025, 2026)
  - Wieczorek (2011, 2017, 2021, 2025), Wieczorek et al. (2023), Lastilla et al. (2022), Valério, Lastilla & Ravanelli (2022), Valério (2024), Valério, Tamburini & Corazza (2026 *PLOS ONE*)
  - Ferrara et al. (2024), Sproat (2010, 2024), de Souza (2024, 2025), Korovina (2026), Kieviet (2017), Roussel (1908), Englert (1948/1978/1980), Fuentes (1960), Métraux (1940)
  - Open-source repositories cited honestly (`rongopy`, `phspaelti/RR-corpus`, `rochal/rongorongo`, `Frostbyrne/rongorongo-tested`, `KubaFracek/rongorongo-decipherment-lab`, `Alba-Research`, `kmasterfleek`, `rongorongo-lab`).
- [ ] **arXiv (`cs.CL`):** LaTeX source bundle, vector PDF figures (e.g., BT slot ranking w/ fold error bars, Harris `BE_bwd` vs. `BE_fwd` polarity plot, `GEO→FIG` breakdown, cross-encoding robustness bar chart), <= 15 MB, accessible alt text/captions.
- [ ] ***LT4HALA @ LREC*:** Check double-blind anonymization rules (strip GitHub username/self-identifying links for review copy) and page limit.
- [ ] ***Cryptologia* (T&F):** Check single/double-blind policy, word/figure limits, and include explicit falsification/negative-result framing (strong fit for `Alba`/`kmasterfleek`/`rongorongo-lab` + SA reversal audits!).
- [ ] ***Rapa Nui Journal*:** Emphasize cultural/epigraphic significance, accessible non-jargon summary, accurate Rapa Nui diacritics/orthography (*ʻokina*/macrons checked against Kieviet 2017), and open-source companion repo link.

---

## 6. Open FSU Library SSO / Author-Request Items (Blocking Final Literature Review)

Full details & DOIs in [`docs/FSU_LIBRARY_ACQUISITION_QUEUE.md`](FSU_LIBRARY_ACQUISITION_QUEUE.md):

- [ ] **P0 Journals (must read before final submission):**
  - [ ] Wieczorek (2025) *Aspects of Rongorongo Decipherment* (*Waka Kuaka / JPS* 134(3):343–392, `10.15286/jps.134.3.343-392`) — check all 80 confidence-graded proposals against our findings.
  - [ ] de Souza (2025) (*DSH* 40(4):1126–1142, `10.1093/llc/fqaf101`) — cross-check `I, Gv, T`.
  - [ ] Valério, Lastilla & Ravanelli (2022) Tablet C (*Lingue e linguaggio* XXI(2):333–367, `10.1418/105968`) — resolve `040-390.041` on Mamari.
  - [ ] Davletshin (2012) Numerals & phonetic complements (*JPS* 121(3):243–274, `10.15286/jps.121.3.243-274`).
- [ ] **P1 Journals:** Wieczorek (2017) duplication glyph (*Cryptologia*), Harris & Melka (2011a/b) Mamari, Orliac (2005) wood ID/14C, Davletshin (2016) *Word-Signs*; verify local copies of Davletshin (2022), Valério (2024 OUP), and Lastilla et al. (2022 *DSH*).
- [ ] **P0–P1 Monographs:** Horley (2021, ISBN `9789569337581`), Barthel (1958), Fischer (1997), Fuentes (1960), Englert (1948/1978/1980).
- [ ] **Browser-click OA PDFs (free, anti-bot gated):** OpenEdition JSO ×6, Persée ×2, eVols ×3, LingBuzz (Sproat 2024), HAL-SHS (Laurière 2014), Zenodo records, `thepolynesiansociety.org` (when 502 clears).
- [ ] **Author / Archive requests:** Korovina (2026) normalized Rapa Nui subcorpora (`jekorovina@gmail.com`); INSCRIBE ERC 3D model permissions (`s.ferrara@unibo.it`); Smithsonian NAA Photo Lots 75-13 & 127; Vanvyve (2026) thesis embargo lifts `2027-06-30`.
