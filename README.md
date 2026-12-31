# Rongorongo Research

A reproducible, evidence-led investigation of the Rongorongo inscriptions of Rapa Nui.

## Research objective

This project investigates what can and cannot be inferred from the surviving Rongorongo corpus. It combines epigraphic documentation, corpus construction, image-based sign comparison, and computational tests of competing hypotheses about the system.

The project does **not** assume that Rongorongo is phonetic writing, that any proposed decipherment is correct, or that statistical regularity alone establishes linguistic meaning. Those are hypotheses to test.

## Core principles

- **Evidence before interpretation.** Preserve the observed inscription separately from normalized readings and proposed interpretations.
- **Traceability.** Every transcription, sign identification, and claim should point to a source, object, line, and (where possible) image.
- **Competing hypotheses.** Evaluate linguistic, mnemonic, calendrical, and other notation models without deciding the answer in advance.
- **Uncertainty is data.** Damaged, disputed, ambiguous, and unclassified signs must remain explicitly marked.
- **Reproducibility.** Record corpus versions, preprocessing decisions, parameters, random seeds, and evaluation splits.
- **Cultural responsibility.** Treat Rapa Nui heritage and the knowledge and perspectives of Rapa Nui people as central, not incidental.

## Project structure

- `docs/RESEARCH_PLAN.md` — research questions, hypotheses, and staged work plan.
- `docs/METHODS.md` — transcription, segmentation, and computational methodology.
- `docs/ANNOTATION_GUIDE.md` — rules for recording signs and uncertainty.
- `docs/BIBLIOGRAPHY.md` — primary literature and digital resources.
- `docs/PRIOR_WORK_AUDIT.md` — audit of existing computational work and research gaps.
- `docs/LITERATURE_REVIEW.md` — expanded literature review, historical sources, language resources, corpora, and computational projects.
- `docs/RESEARCH_ACQUISITION_REGISTER.md` — access, download, licensing, and acquisition tracker.
- `analysis/KOROVINA_REPLICATION.md` — protocol for independently testing a recent syllabic-hypothesis benchmark.
- `data/README.md` — corpus policy, provenance, and data layout.
- `data/schema/occurrence.schema.json` — proposed record format for inscription occurrences.
- `analysis/README.md` — planned reproducible analyses.

## Current status

The repository now has a research framework, provenance-aware occurrence schema, bibliography, and prior-work audit. No primary corpus has yet been ingested and no new sign values, translations, or decipherment claims are being asserted. The first empirical priority is to reconcile incompatible corpus totals and then independently reproduce the 2026 computational benchmark.

## How to contribute

Do not silently overwrite a source transcription. Add a separately attributed transcription layer and document the exact source. Do not turn an uncertain reading into a confirmed value merely to make the data easier to process. See the annotation guide before adding records.

## Scope

Rongorongo is a culturally significant and still-undeciphered script associated with Rapa Nui. This project is a research investigation, not an authoritative account of Rapa Nui language, history, or cultural knowledge.
