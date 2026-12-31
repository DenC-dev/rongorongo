# Replication Protocol: Korovina (2026)

## Target

Korovina, Evgeniya. 2026. “A Computational Evaluation of Syllabic Hypotheses for Rongorongo: Evidence from N-gram Analysis.” *Proceedings of LT4HALA 2026*, 177–183.

The paper evaluates a restricted model: a simple syllabic substitution in which one sign corresponds to one syllable, using a genetic algorithm and n-gram statistics from Rapa Nui. It is not a general test of every possible linguistic or non-linguistic model.

## Replication questions

1. Can the reported controlled-text baseline be reproduced?
2. Does the result change when corpus units are defined as Barthel units, component signs, or alternative normalized graphemes?
3. How sensitive are scores to the choice and genre of Rapa Nui training material?
4. Do the CEIPP and Rongopy transliteration layers produce materially different outcomes under identical settings?
5. Are the search algorithm, fitness function, stopping criterion, and random seeds sufficient to reproduce the reported threshold?
6. Do positive and negative controls distinguish a recoverable signal from optimizer overfitting?

## Required inputs

- Exact Rongorongo sequence files and version identifiers.
- Exact sign inventory and normalization rules.
- Exact Rapa Nui reference texts, with bibliographic provenance.
- Explicit orthographic normalization and syllabification rules.
- Exact n-gram order, smoothing, vocabulary cutoff, and fitness function.
- Search algorithm, population/iteration settings, restart count, mutation/crossover settings, and random seeds.
- The paper's exact control datasets and reported metrics.

Do not substitute a convenient corpus or inferred parameter when the published setting is unavailable. Mark the corresponding experiment as a partial replication.

## Required controls

### Positive controls
- Synthetic Rapa Nui text encoded with a known one-to-one syllable/sign key.
- Synthetic text with controlled noise levels.
- Held-out known text not used to train the language model.

### Negative controls
- Sign-order shuffles preserving the inventory and frequency distribution.
- Reversed sequences where directionality is relevant.
- Matched synthetic sequences generated without a linguistic mapping.
- Wrong-language or genre-mismatched models, interpreted cautiously.

### Leakage controls
- Keep copied or near-identical passages in the same data split.
- Fit language-model parameters on training data only.
- Do not select signs or tune thresholds using the final held-out result.
- Run multiple disclosed random seeds and report the full score distribution, not only the best run.

## Reporting

Report:
- exact data snapshot and checksums;
- number of objects, lines, tokens, and unique units under each representation;
- sign-inventory definition;
- language-model source and token counts;
- full parameter configuration;
- positive-control recovery rate;
- negative-control distribution;
- held-out performance;
- sensitivity to alternative transcriptions and segmentation;
- failures to reproduce and likely causes.

A failed positive control invalidates a negative result on Rongorongo: the optimizer may simply be unable to recover the known key under the tested conditions.

## Interpretation boundary

If a simple one-sign/one-syllable mapping performs poorly, the conclusion is limited to that model under the tested assumptions. It does not exclude mixed systems, logographic systems, mnemonic notation, or a language model poorly matched to the historical language represented.
