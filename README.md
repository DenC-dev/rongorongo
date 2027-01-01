# Rongorongo Corpus Project

**Live Workbench:** [https://denc-dev.github.io/rongorongo/](https://denc-dev.github.io/rongorongo/)  
**Repository:** [https://github.com/DenC-dev/rongorongo](https://github.com/DenC-dev/rongorongo)  
**Author:** Dennis Crowley

The first browser-native computational epigraphy workbench for Rapa Nui's undeciphered Rongorongo script. Built for the **Gemini API New Year Virtual Hackathon**, it pairs **Gemini 2.5 multimodal tool calling** with deterministic Monte Carlo permutation testing across all **20 deduplicated Rongorongo tablets (8,801 sign blocks, 1,383 stripped stems)**, and opens the same statistical engine to Linear A or any uploaded CSV/JSON script corpus.

## Why This Matters: Five Independent Origins of Writing

Direct radiocarbon dating of Tablet D (Échancrée) by Ferrara et al. (2024, Scientific Reports 14:2794) dates the wood to **1493 to 1509 cal AD**, more than two centuries before European arrival in 1722. Pairing that pre-contact date with our Wave 1 to 73 computational results demonstrates that Rongorongo encodes structured, word-level Rapa Nui writing rather than mnemonic pictography or syllables, supporting Rapa Nui as humanity's fifth independent invention of writing alongside Mesopotamia, Egypt, China, and Mesoamerica.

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

## Headline Verified Findings (Waves 1 to 73)

Every result below is verified by pure-stdlib Python scripts (`scripts/`, 63 scripts, 45 JSON outputs) and reproducible live inside the browser workbench:

| Structural Finding | Rongorongo Observed | Benchmark / Null | Statistical Evidence |
| :--- | :--- | :--- | :--- |
| Word-level entropy (H1) | 8.15 bits | Rapa Nui oral words: 8.13 bits | Matches words; diverges from CV syllables (5.06 bits) |
| Heaps' Law growth (beta) | 0.6491 | Rapa Nui oral words: 0.6438 | Diverges from CV syllables (0.1974) |
| Good-Turing unseen mass | 9.21% | Rapa Nui oral words: 9.49% | 811 of 1,383 stems (58.6%) are hapax legomena |
| Immediate reduplication (X-X) | 42.72 per 1k | Rapa Nui combined: 47.98 per 1k | Z = +22.58 (AB-AB: 10.45 per 1k, Z = +67.53) |
| Reading direction (fused vs. linear) | 28 of 29 forward | 50% chance baseline | 96.6% left-to-right (p = 1.12e-7) |
| Suffix .3 enumeration lists | 86.2% to 87.9% distinct stems | Permutation null | Z = +24.86 consecutive distinct-stem chaining |
| Suffix .10 reduplicative mark | 61.9% identical stems | Permutation null | Z = +6.60 |
| Suffix .76 stanza opener (Staff I) | 91 of 98 stanzas | Permutation null | Z = +12.70 spaced clause/stanza delimiter |
| Sacred refrain 380.1 (C, E, G, N) | 0 self-adjacencies | 7.47 expected by chance | Z = -3.09 spacing; 69 of 71 tokens carry .1 (97.2%) |
| Mamari (C) Moon Calendar boundary | Auto-detected at Ca06 | Unsupervised JSD (W = 40) | Z = +4.73; refutes second calendar on Keiti (cos = 0.0274) |
| Corpus-internal decipherment ceiling | 141 stems >= 10x (74.0% tokens) | Lag-1 MI: 0.256 vs. 0.658 bits | Proves telegraphic register; phonetic reading requires external anchors |

## Repository Layout

- `docs/index.html`: Self-contained live web application published via GitHub Pages.
- `scripts/`: 63 pure-stdlib Python analysis, benchmark, and falsification scripts across Waves 1 to 73.
- `results/`: 45 structured JSON outputs verifying every reported metric.
- `DATED_RECORD.md`: Chronological log of research waves and falsified hypotheses.
- `docs/LITERATURE_BENCHMARK_AUDIT.md`: Literature audit comparing corpus-internal findings against published Rongorongo scholarship.
- `.github/workflows/ci_verify.yml`: Automated CI verification workflow.

## Quick Start

1. **Use online:** Open [https://denc-dev.github.io/rongorongo/](https://denc-dev.github.io/rongorongo/) in any modern browser.
2. **Run with Gemini 2.5:** Click **Gemini Key** in the top navigation bar, paste a Gemini API key (stored locally in your browser only), select **Gemini 2.5 Flash** or **Gemini 2.5 Pro**, and click **Ask Gemini**.
3. **Run local Python verification:**
   ```bash
   git clone https://github.com/DenC-dev/rongorongo.git
   cd rongorongo
   python3 -m unittest discover -s tests
   ```

## Citation and References

- Barthel, T. S. (1958). Grundlagen zur Entzifferung der Osterinselschrift. Hamburg: Cram, de Gruyter.
- Ferrara, S., Tassone, L., Kromer, B., Talamo, S., et al. (2024). The invention of writing on Rapa Nui (Easter Island): New radiocarbon dates on the Rongorongo script. Scientific Reports, 14, 2794. [https://doi.org/10.1038/s41598-024-53063-7](https://doi.org/10.1038/s41598-024-53063-7)
- Pozdniakov, K. (1996). Les bases du dechiffrement de l'ecriture de l'ile de Paques. Journal de la Societe des Oceanistes, 103(2), 289 to 303.
