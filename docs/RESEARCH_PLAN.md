# Research Plan

## 1. Main question

What structural properties of the surviving Rongorongo inscriptions can be established robustly, and which proposed interpretations survive tests that distinguish genuine regularities from artefacts of transcription, sampling, and editorial choice?

## 2. Subquestions

1. How stable are sign inventories and sequence statistics across competing published transcriptions?
2. Which recurring sequences are robust to alternative sign segmentation and uncertain readings?
3. Do signs and sequences exhibit positional, distributional, or cross-object patterns that are difficult to explain under appropriate null models?
4. Can image-based comparison distinguish recurring graphemes from allographs, ligatures, damage, and drawing conventions?
5. How well do proposed calendrical, genealogical, narrative, mnemonic, or linguistic interpretations predict material not used to formulate them?
6. What conclusions remain justified when the corpus is restricted to the best-documented objects and least-disputed readings?

## 3. Competing hypotheses

These are working model classes, not mutually exclusive conclusions:

- **H1: Linguistic writing.** Signs encode language, potentially through logographic, syllabic, phonetic, or mixed principles.
- **H2: Structured mnemonic notation.** Signs and sequences encode information systematically but do not represent ordinary speech in the manner of a full writing system.
- **H3: Specialized notation.** Some objects or passages encode bounded domains such as calendars, genealogies, ritual sequences, or other ordered knowledge.
- **H4: Non-linguistic or predominantly iconic system.** Much of the observed structure is not best explained as encoding spoken language.
- **H5: Mixed or historically changing system.** Different practices, functions, or stages may coexist.

A model must make predictions that can be tested on evidence not used to construct it. A hypothesis should not be protected from counterexamples by changing the interpretation after each test.

## 4. Staged work plan

### Stage A — Source and corpus audit
- Inventory extant objects and the provenance of published photographs, drawings, squeezes, and transcriptions.
- Record object identifiers, alternate names, repositories, line/side conventions, image references, and known condition issues.
- Identify which source editions can be legally and technically used.
- Compare the scope and conventions of Barthel, Fischer, CEIPP, and other published/digital transcriptions.
- Keep source-specific transcriptions separate; do not manufacture a single consensus text.

### Stage B — Data model and annotation
- Separate object, side, line, sign occurrence, normalized grapheme, and interpretation.
- Record uncertainty and competing segmentations explicitly.
- Preserve the original source notation alongside any machine-readable mapping.
- Track the provenance of every normalized sign identity.

### Stage C — Descriptive analysis
- Reproduce basic counts and frequency distributions for each transcription layer.
- Measure sequence repetition, positional distributions, and cross-object recurrence.
- Test sensitivity to corpus inclusion, damaged sections, and normalization choices.
- Use object- and line-aware statistics rather than treating every sign as an independent observation.

### Stage D — Image and grapheme analysis
- Assemble permitted, provenance-linked image crops.
- Compare proposed grapheme identities against visual evidence.
- Distinguish shape similarity from functional identity: visually similar forms need not be the same sign, and variants need not be identical in every context.
- Use automated clustering only to generate review candidates, not final epigraphic decisions.

### Stage E — Hypothesis testing
- Define predictions for each proposed model before running the test.
- Use null models that preserve relevant properties (for example, per-line frequencies or object-level composition) rather than simplistic random shuffles alone.
- Separate exploratory analysis from confirmatory evaluation.
- Use held-out objects or passages where feasible.
- Report negative results and sensitivity analyses.

### Stage F — Independent review
- Seek review from specialists in Rapa Nui language, history, archaeology, and epigraphy.
- Invite correction of object metadata and culturally sensitive interpretations.
- Publish reproducible data transformations and clearly bounded conclusions.

## 5. Evaluation standards

A proposed reading gains support only when it:
- is tied to identifiable visual evidence;
- explains more than one isolated occurrence;
- predicts additional occurrences not selected to fit the reading;
- remains plausible under alternative transcriptions and segmentation;
- is compatible with relevant linguistic, historical, and archaeological evidence;
- outperforms simpler competing explanations.

A high frequency, an attractive pictorial resemblance, or a plausible story is not sufficient evidence of a decipherment.

## 6. Initial deliverables

1. A documented object and source inventory.
2. A versioned, provenance-aware transcription dataset.
3. A reproducible baseline of descriptive corpus statistics.
4. A sensitivity report comparing transcription traditions.
5. A documented evaluation protocol for proposed interpretations.

## 7. Explicit non-goals

- Announcing a decipherment before the evidence warrants it.
- Treating a single published sign list as a definitive inventory.
- Treating the age of an inscribed wooden object as automatically identical to the date when its signs were carved.
- Converting uncertain or damaged signs into confident values for computational convenience.
- Presenting computational pattern discovery as a substitute for epigraphic and linguistic expertise.
