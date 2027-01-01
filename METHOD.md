# Methodology & Falsification Standard

This document defines the methodological rules and statistical controls governing every quantitative claim in `DenC-dev/rongorongo`. It consolidates the foundational epigraphic architecture in `docs/METHODS.md` with the four mandatory statistical controls established in `analysis/DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md` and `analysis/SWARM_MASTER_SYNTHESIS_2026-12-31.md`.

## 1. The Four Mandatory Statistical Controls

No structural, grammatical, or phonetic claim is accepted as supported unless it passes all applicable controls below:

1. **Deduplication & Unique-Type Counting (`DEDUP_10` + `UNIQUE_TYPES`):**
   - Parallel copy tablets (`K`, `P`, `Q`) are excluded from primary statistical tests, yielding the 10 independent tablets (`A, B, C, D, E, G, H, N, R, S`; 179 lines, 6,658 blocks, 10,209 clean Horley atoms).
   - Formulaic repetition is controlled by counting each distinct compound block type once (`UNIQUE_TYPES`) alongside token-level totals so repeated litanies cannot inflate binomial p-values.
2. **Graphic-Class Stratification (`FIG→GEO`, `GEO→GEO`, `GEO→FIG`, `FIG→FIG`):**
   - Because Barthel/Horley transcriptions record large anthropomorphic/bird base figures before smaller right-side appendages, flat left-to-right statistics conflate syntax with drawing convention.
   - Ordering and boundary tests must be stratified by graphic class and checked separately on `SAME_RAW` (single-glyph bilateral circumfix expansions) vs. `DIFF_RAW` (distinct sign sequences).
3. **Directionality Control (`Fwd vs. Bwd`) & Matched Null Models:**
   - Every sequential, morphological, or phonetic model must be evaluated against reversed Rongorongo (`Bwd`) and 200–5,000× Monte Carlo permutation nulls (position-preserving, length-matched, or frequency-matched as appropriate).
   - A phonetic or sequential hypothesis is rejected if reversed text scores as well as or better than forward text, or if it fails a position-preserving null.
4. **Cross-Tablet Held-Out Validation & Encoding Sensitivity:**
   - Never randomly split adjacent signs from the same line or tablet. Use held-out tablets (e.g., 5-fold cross-tablet CV or 10-tablet leave-one-tablet-out CV).
   - Verify core structural laws across independent transcription layers (`Horley_2021`, `Barthel_Raw_Base`, `phspaelti_RR_corpus`, and ligature-stripped `rongopy_simple`).

## 2. Epigraphic Architecture (From `docs/METHODS.md`)

1. **Unit of analysis:** Keep *sign occurrence* (one sign-like unit at a location in a source transcription) strictly separate from physical object, side/face, line, normalized grapheme category, graphical allograph, and proposed phonetic or semantic value.
2. **Immutable transcription layers:** Preserve raw source strings verbatim with author/version, notation, retrieval date, and checksum. Never overwrite source strings during normalization.
3. **Hypothesis-bearing normalization:** Treat every sign merge or split as a testable hypothesis; rerun core metrics under alternative normalizations.
4. **Corpus statistics are descriptive, not proof of glottography:** Entropy, Zipf/Heaps scaling, and reduplication rates (`ABAB`) must be compared at matched granularity and genre (e.g., Horley atoms vs. spoken Rapa Nui *kaikai* syllables and words, not mixed across Bible prose and raw Barthel codes).
5. **Null-model specificity:** State explicitly what each null preserves (frequency, length, position, line boundaries) and what it does not.
6. **Strict train/test separation:** Hold out entire lines, sides, or tablets; report corpus-size ceilings transparently.
7. **Image analysis discipline:** Automated shape similarity (e.g., CV embeddings on Barthel 1958 drawings) is not sign identity; every merge requires visual review against real-wood photography or 3D scans.
8. **Five-axis interpretation scoring:** Track confidence independently across (a) visual observation, (b) segmentation, (c) grapheme identity, (d) phonetic value, and (e) semantic/functional role. A confirmed iconic gloss (e.g., Metoro 1874 pictorial naming) is not a phonetic reading.
9. **Reproducibility & labeling:** Every headline claim must map to a deterministic, zero-dependency script in `scripts/`. Pre-audit exploratory logs are archived under `analysis/archive/` and must never be cited as independently confirmed.

## 3. Canonical Reproducible Scripts

| Script | What It Independently Reproduces |
| :--- | :--- |
| `scripts/rerun_waves_dedup_audit.py` | Waves 42, 54, 56–60 under `ALL_13`, `DEDUP_10`, `UNIQUE_TYPES`, and `GEO→GEO` controls |
| `scripts/geo_fig_and_slot_audit.py` | Unsupervised 5-fold cross-tablet Bradley–Terry slot order, `GEO→FIG` circumfix resolution, position-preserving Slot-3 null, and out-of-sample Tablet `D` |
| `scripts/metoro_particle_rebus_null.py` | Full 23×38 Metoro-gloss vs. Rapa Nui particle phonetic, functional-slot (`Fwd vs. Bwd`), Roussel homophony, and semantic-entropy nulls |
| `scripts/external_claims_and_encoding_audit.py` | Audits of external phonetic grids (Alba-Research, kmasterfleek, rongorongo-lab), calendar conventions, and cross-encoding sensitivity (`Horley_2021`, `Barthel_Raw_Base`, `phspaelti_RR_corpus`, `rongopy_simple`) |
| `scripts/morphosyntactic_breakthrough_tests.py` | Clause-position profiles (`004` vs. `070`), Kober/Ventris flanking minimal pairs, dash-stripped 10-tablet LOTO Harris branching-entropy boundary discovery, and BH-FDR calendar/tally scan |
| `rongorongo_lab.py` | Standalone CLI and verification library (`python3 rongorongo_lab.py --self-test`) |
