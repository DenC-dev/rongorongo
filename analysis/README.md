# Analysis

This directory will contain reproducible scripts and reports. The first analysis should be a descriptive baseline on a small, source-audited pilot corpus.

## Planned modules

1. `corpus_audit/` — coverage, missing metadata, and transcription comparisons.
2. `frequencies/` — token/type counts and frequency distributions.
3. `sequences/` — n-gram recurrence and positional statistics.
4. `null_models/` — controlled randomization and baseline comparisons.
5. `images/` — image-derived candidate matching, subject to image rights.
6. `reports/` — dated outputs with exact data and code versions.

## Requirements

- No script should silently normalize source data.
- Every run should identify the dataset version and configuration.
- Randomized procedures must expose and record their seed.
- Train/test splits must be grouped to prevent line/object leakage.
- Results must be reproducible from repository data and documented dependencies.

No quantitative result should be reported until the input corpus and transformations are auditable.
