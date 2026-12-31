# Prior-Work Audit: Existing Computational Rongorongo Research

**Audit date:** 2026-12-31  
**Purpose:** Establish what this repository must not duplicate and identify testable gaps.

## 1. Public computational project inspected

**Piotr Rochala, [rochal/rongorongo](https://github.com/rochal/rongorongo)**

The repository describes itself as a scripted structural analysis of Rongorongo using Barthel's transliteration. Its public README and visible project files show a substantial analysis pipeline, including:
- corpus fetching and parsing from CEIPP/Kohaumotu;
- repeated passages, parallel sequences, and text classification;
- lists and candidate affix/attachment behavior;
- allograph candidates and sign-inventory questions;
- sign-shape and tracing analysis;
- comparisons with Rapa Nui and other Polynesian material;
- Mamari calendar analysis;
- a simulated-annealing test of a simple one-sign/one-syllable substitution model;
- control tests, robustness checks, and a generated synthesis.

The repository's README reports 29 sections of analysis and describes revisions to claims after checks run on 28 December 2026. Those are the author's reported results, not independently verified findings in this project.

### Initial assessment

This is not a small toy repository. It is a serious and unusually broad computational treatment. Repeating its frequency tables, collocation analysis, simple affix tests, or Mamari calendar reconstruction without a genuinely different question would add little value.

Its README also makes many substantive claims about the corpus and individual tablets. Those claims should be treated as research propositions, not as established facts, until checked against the underlying data, code, and specialist literature.

The repository metadata reports a non-standard/unspecified license ("Other"). Do not copy its code, data, images, or generated material into this project unless the relevant permissions are established. Cite and independently reproduce published claims instead.

## 2. Important corpus-count discrepancy

The accessible sources and computational projects report different totals:

- The Korovina 2026 paper, citing Horley (2021), gives 12,289 glyphs and says 10,879 occur on twelve inscriptions longer than 400 glyphs.
- The CEIPP digitized corpus documentation describes a fixed-width record system and an extended Barthel transliteration; the online corpus inventory describes 26 objects.
- Rochala's README reports 26 objects, 301 lines, and 11,216 units for its parsed dataset.
- A separate recent digital-library description reports 25 objects, 314 lines, and 15,273 coded glyphs.

These numbers may count different things: objects versus accepted inscriptions, individual elements versus Barthel units/compounds, alternate line conventions, or different corpus snapshots. They must not be averaged or treated as interchangeable.

**First empirical task:** reconstruct the totals from raw source records and document exactly what each count means. In particular, distinguish:
1. physical objects;
2. inscribed sides;
3. source-defined lines;
4. individual visual sign elements;
5. Barthel/CEIPP transcription units;
6. compound units and their components;
7. uncertain, damaged, and editorially supplied units.

## 3. How this project will be distinct

The initial contribution should be **independent replication and evidence-level validation**, not another all-purpose descriptive pipeline.

Priority work:

1. **Corpus reconciliation.** Rebuild a parser from CEIPP's documented record format and independently reproduce object/line/unit counts. Preserve original records and compare parser output against the online viewer.
2. **Korovina replication.** Reconstruct the 2026 syllabic-hypothesis experiment, including language-model construction, syllabification, sign inventory, search budget, random seeds, and all positive/negative controls. Do not report a result until the positive control is passed.
3. **Sign-inventory sensitivity.** Test how conclusions change under clearly specified inventories, including Barthel/CEIPP and proposed reduced inventories. Distinguish visual allograph merges from purely statistical merges.
4. **Candidate-reading validation.** Build a ledger of published sign-value proposals, beginning with Wieczorek (2025). For each proposal, record the evidence used to propose it, independent occurrences, predictions, counterexamples, and whether the proposal can be tested without reusing its discovery evidence.
5. **Held-out testing.** Test candidate readings on objects/lines not used to construct the reading. Avoid leakage through copied passages and dependent witnesses.
6. **Image-grounded audit.** Where lawful images or 3D models are available, compare source transcriptions and disputed sign identifications against the physical/photographic evidence.

## 4. Specific cautions

- A high n-gram score is not a decipherment. A low score for a simple syllabic model does not rule out logographic, mixed, mnemonic, or specialized notation.
- A sign's frequency or distribution cannot establish its sound or meaning by itself.
- A visually similar shape is not necessarily the same grapheme; a shared catalogue number is not necessarily a single grapheme.
- Copied texts are not independent observations.
- Modern Rapa Nui is an imperfect proxy for historical language; every language model needs an explicit date, genre, orthography, and source audit.
- Mamari's calendrical interpretation is a strong candidate for investigation but must be evaluated against alternative segmentation and marker-placement rules, not treated as a known translation.
- Wood dating dates the sampled wood, not necessarily the carving event.

## 5. Sources inspected

- Rochala, Piotr. [rongorongo repository](https://github.com/rochal/rongorongo), including README, `run_all.py`, corpus parser/fetcher, and selected analysis scripts, inspected 2026-12-31.
- Korovina, Evgeniya. 2026. “A Computational Evaluation of Syllabic Hypotheses for Rongorongo: Evidence from N-gram Analysis,” LT4HALA 2026, pp. 177–183.
- CEIPP/Kohaumotu. [Digitized corpus format](https://kohaumotu.org/rongorongo_org/corpus/digit.html) and [object inventory](https://kohaumotu.org/rongorongo_org/corpus/1.html).
- Wieczorek, Rafał. 2025. “Aspects of Rongorongo Decipherment,” *Waka Kuaka* 134(3): 343–392.

## 6. Decision

Do not begin by claiming a new decipherment or by duplicating the existing broad structural analysis. The first defensible contribution is an auditable corpus reconstruction, followed by an independent replication of Korovina's benchmark and a held-out evaluation of selected published sign proposals.
