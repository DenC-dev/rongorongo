# Methods

## 1. Unit of analysis

The primary observational unit is a **sign occurrence**: one sign-like unit identified at a particular location on a particular object in a particular source representation. This is distinct from:

- a physical object;
- an inscribed side or face;
- a line or sequence;
- a normalized grapheme category;
- a graphical variant or allograph;
- a proposed phonetic or semantic value.

These levels must not be collapsed.

## 2. Transcription layers

Maintain separate, immutable source layers for each published transcription. Each layer must record:

- source author/editor and publication or dataset version;
- exact notation and sign-numbering convention;
- object and side naming convention;
- line segmentation convention;
- treatment of ligatures, compounds, damage, and uncertain signs;
- date retrieved and a checksum or version identifier where possible.

Any conversion into a common internal representation must be a documented transformation. Never overwrite the source string.

## 3. Normalization

Normalization is a hypothesis-bearing operation. It can change apparent frequencies and sequence structure. Therefore:

1. preserve raw source tokens;
2. create a separate normalized token field;
3. document every mapping;
4. allow one source token to map to multiple candidate graphemes where justified;
5. retain unresolved mappings;
6. rerun analyses under alternative mappings.

Do not equate a sign catalogue number, a drawing number, and a grapheme identity without evidence that the systems correspond.

## 4. Corpus statistics

Initial descriptive measures may include:
- token and type counts under each transcription convention;
- frequency and rank-frequency distributions;
- within-line and between-line repetition;
- bigram and trigram frequencies;
- sequence recurrence across objects;
- positional distributions (line-initial, medial, final);
- conditional entropy and related measures, with assumptions stated.

These measures describe encoded sequences. They do not, by themselves, prove that the system represents language.

## 5. Null models and controls

A null model must preserve the properties that could otherwise create a misleading result. Candidate controls include:
- permutations within lines, preserving line-level composition;
- permutations within objects, preserving object-specific inventories;
- Markov baselines fitted on training data only;
- comparisons against synthetic sequences matched for length and token frequency;
- sensitivity checks excluding uncertain, damaged, or disputed occurrences.

No single null model is universally appropriate. State the question each null model answers and what it fails to preserve.

## 6. Train/test separation

Do not randomly split individual signs when neighboring signs from the same line or object can leak information across sets. Prefer held-out lines, sides, or entire objects, depending on corpus size and the claim being tested. Report when the available corpus is too small for a meaningful independent test.

## 7. Image analysis

Image processing may assist with:
- crop alignment and scale normalization;
- candidate shape retrieval;
- comparison of repeated forms;
- detection of damage or uncertain outlines.

Automated similarity is not equivalent to sign identity. Every proposed merge or split must be reviewable against the original image and annotated with the reviewer, rationale, and confidence.

## 8. Interpretation scoring

Keep confidence dimensions separate:
- visual observation confidence;
- segmentation confidence;
- grapheme identity confidence;
- phonetic-value confidence;
- semantic/functional interpretation confidence.

A strong visual identification does not imply a known sound or meaning. An interpretation should also have an explicit evidence set, counterexamples, and predictions.

## 9. Reproducibility

Every analysis should record:
- code version / commit;
- data version and source layers;
- inclusion/exclusion criteria;
- preprocessing and normalization mappings;
- parameters and random seed;
- software environment;
- output tables and figures;
- known limitations.

Exploratory results must be labeled as exploratory. Do not describe an exploratory pattern as independently confirmed.
