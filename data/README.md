# Data and Corpus Policy

## Status

No primary inscription corpus has yet been imported into this repository. The initial dataset should be assembled only after source conventions, provenance, and reuse rights have been audited.

## Planned layout

- `objects.csv`: object-level metadata and alternate names.
- `sources.csv`: bibliographic and digital source records.
- `transcriptions/<source_id>/`: source-specific transcription files.
- `occurrences.jsonl`: occurrence-level records conforming to the schema.
- `mappings/`: explicit source-token to internal-ID mappings.
- `images/README.md`: image provenance and rights inventory; image files only where redistribution is permitted.

## Data rules

1. Never silently merge transcription traditions.
2. Preserve source notation exactly.
3. Record the version/date of online corpora.
4. Keep raw and normalized data separate.
5. Document exclusions and missing objects.
6. Do not infer missing sequences from an interpretation.
7. Check licensing and cultural permissions before redistribution.

## Minimum provenance

Every occurrence must be traceable to a source and a location on an object, or explicitly marked as lacking that information. Derived datasets must identify the exact source files and transformations used to create them.

## First ingestion target

Begin with a small, well-documented pilot rather than bulk-importing a large corpus. Select one object with accessible images and at least one published transcription, then compare the transcription against the image and record discrepancies. Expand only after the workflow is validated.
