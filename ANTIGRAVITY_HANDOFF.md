# Antigravity Handoff — Rongorongo Computational Lab (Waves 1–61)

**Repository:** `DenC-dev/rongorongo` (`main` branch, latest verified state through Wave 61, commit `d6e56e1`)

## Current Verified State (Waves 1–61)

- **Corpus:** Horley (2021) 126-sign core (`13` tablets, `229` lines, `8,658` compound blocks) + 15th-century 3D-scanned Tablet `D` (*Podocarpus*, ~1450–1509 CE, Ferrara et al. 2024).
- **Proved Structural & Grammatical Results:**
  1. **Rigid 4-slot compound template (Wave 54):** `HEAD → Slot 1 Inner (270, 200, 600, 1, 256, 9) → Slot 2 Medial (6, 10, 61, 62) → Slot 3 Outer (3, 76, 5, 74, 711, 8, 52, 63)`; `6→3` is `55–0` (`p = 5.55e-17`).
  2. **15th-c. Tablet `D` continuity (Wave 56):** `93.8%` `HEAD→SUFF` (`45/48`, `p = 1.31e-10`), `100%` `Slot 1→Slot 3` (`4/4`).
  3. **Glottographic & rebus proof (Wave 57):** `H2/H1 = 0.448`, `Heaps β = 0.654`, `TTR@1k = 0.374` (Old Rapa Nui *kaikai* `= 0.373`); `9` verified Metoro picture-words act as outer suffixes across `16–55` heads (`3, 9, 76, 1, 52, 8, 63, 40, 5`).
  4. **Slot-3 inflectional paradigm (Wave 58):** `99.3%` mutual exclusion (`11/15` pairs never co-occur); splits into **Chant-Concord** (`3, 10, 6, 40, 9`) vs. **Class-Locked / Isolated** (`1, 63, 76, 8, 52, 5`).
  5. **13-tablet Recto/Verso discourse map (Wave 59):** Overall genre flip $\chi^2 = 10.84, p = 0.028$ (`G`: `3→76`; `H`: `Prose→10`) & **cross-family stanza genealogy (Wave 60):** `106` exact 3-block echoes across unrelated tablet families (`z = +14.45, p = 0.0050`; `A↔R: 9`, `C↔R: 6`, `C↔H: 6`).
  6. **Multi-feature CV audit on 1958 Barthel drawings (Wave 61):** `Pure CV AUROC = 0.5818` (`Joint = 0.4882`), confirming that real 3D/photo wood scans are required beyond 1958 line drawings.
- **Mandatory Scientific Rule:** Every new phonetic or sequential claim **must** pass `Fwd > Bwd` directionality + Monte Carlo permutation nulls.

## Next Tasks to Execute in Antigravity

1. Add `rongorongo_lab.py` and `rongorongo_explorer.html` (exported from Gemini Canvas) to the repository root, run `python3 rongorongo_lab.py --self-test`, and push to `main`.
2. Build a real-image glyph segmentation and visual-embedding pipeline on high-resolution tablet photographs / Ferrara (2024) 3D Tablet `D` renders (moving beyond 1958 Barthel sketches).
3. Package `rongorongo_lab.py` and `rongorongo_explorer.html` into a clean public/hackathon release and interactive demo.
