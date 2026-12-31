# Santiago Staff Analysis: Reproduction and Audit

**Run date:** 2026-12-31
**Source archive:** de Souza, Jonas Gregorio. Santiago Staff code and data, Zenodo record 14251061.
**Archive checksum:** MD5 3850170ed83327c9d2054670158e9d12; SHA-256 db0ff921861c16491ae2c4a153052c1f7fc63e47abc923028154c5cdc8552680.

## Scope

This is an execution of selected computations from the supplied SantiagoStaff.ipynb and accompanying Python modules. It is not a full replication of de Souza's separate 2025 article, and it does not establish any decipherment. The archive passed its ZIP integrity test (31 entries). The archive itself is not redistributed in this repository.

The notebook analyzes Text I (Santiago Staff), Gv (verso of the Small Santiago Tablet), and T (Honolulu Tablet). Its pipeline converts source transcriptions to the archive's Horley-oriented encoding, extracts stanza sequences, computes collocations around sign 76, measures positional repetition patterns, and applies text segmentation and glyph-distribution analyses.

## Reproduced outputs

The following values were obtained by executing the supplied processing, encoding, and NLTK collocation modules against the included files.

| Dataset | Stanzas in file | Stanzas retained by supplied filter | XYX | XXZ | XYY |
|---|---:|---:|---:|---:|---:|
| Text I (Santiago Staff) | 509 | 440 | 5.00% | 4.32% | 2.73% |
| Text Gv (Small Santiago verso) | 44 | 37 | 16.22% | 10.81% | 16.22% |
| Text T (Honolulu Tablet) | 32 | 25 | 4.00% | 0.00% | 0.00% |

For Text I, the supplied loader and processing functions produced 14 encoded line records, 1,646 encoded tokens, and 459 distinct encoded units. Retained stanza sequences had a mean length of 4.23 units (median 4; range 4–9).

### Text I: highest-ranked collocations around sign 76

Likelihood-ratio ranking returned by the supplied NLTK implementation:

| Left context | Center | Score |
|---|---|---:|
| 90 | 76 | 96.953 |
| 600.6 | 76 | 78.147 |
| 430 | 76 | 47.135 |
| 76 | 76 | 30.014 |
| 4 | 76 | 14.665 |

| Center | Right context | Score |
|---|---|---:|
| 76 | 532 | 98.830 |
| 76 | 11 | 53.906 |
| 76 | 71 | 50.430 |
| 76 | 70 | 40.193 |
| 76 | 4f | 26.956 |

These are associations under the notebook's specific encoding, segmentation, filtering, and scoring choices. They are not readings or lexical translations.

## Methodological audit and limitations

1. This is not a blind replication. The archive contains the authors' own processing and analysis code. Re-running it checks computational execution against the supplied materials, not the validity of the underlying transcription or interpretive choices.
2. The Horley conversion is many-to-one and partly editorial. The mapping collapses several input labels to common output values and includes compound mappings. This is a normalization layer, not a neutral preservation of the source transcription. Repeat analyses on unnormalized source units and alternative mappings.
3. The CSV loader is fragile. It splits each physical line on commas and takes the second field; it does not use a CSV parser. It can misread quoted fields or embedded commas. Its line slicing also assumes newline-terminated records.
4. Sequence filtering is consequential. The processing function inserts a special sign-76 token when the first token ends in .76, then retains only sequences whose first token is nonempty and whose length is at least four. Results describe a filtered subset, not every stanza in the file.
5. The repetition labels are operational definitions. The function compares sets of components split on periods, not exact sign identity. Its XYX, XXZ, and XYY labels should not be interpreted as proof of syntactic or linguistic structure. It also assumes every sequence has at least three positions.
6. Collocation scores depend on implementation choices. The code pads sequence boundaries, filters candidate n-grams by position relative to sign 76, and applies a minimum frequency of two. Likelihood-ratio scores and raw frequencies answer different questions; neither establishes a sign's meaning.
7. Some notebook analyses were not rerun. Text segmentation depends on ruptures, which was not installed in the execution environment. The supplied nearest-neighbour significance routine also needs a statistical audit before its labels are treated as inferential evidence; it uses adjacent gaps and a normal approximation, with no correction for testing many glyphs.
8. Corpus and historical-language controls remain essential. These analyses need sensitivity checks against alternative transcription layers, stanza boundaries, sign inventories, and matched Rapa Nui language samples. The notebook output alone does not test a complete syllabic or linguistic decipherment hypothesis.

## Recommended next experiments

- Re-run the same pipeline on raw source labels, the supplied Horley mapping, and at least one independently documented transcription layer.
- Preserve unknown and damaged readings instead of silently removing them; quantify how their treatment changes the results.
- Compare sign-76 associations with frequency-matched shuffled controls and equivalent analyses around other frequent signs.
- Bootstrap at stanza level and report uncertainty intervals for collocation rankings and repetition rates.
- Reproduce the segmentation stage in a pinned environment, then test breakpoint stability across line-level and stanza-level representations.
- Keep the de Souza/Santiago Staff analysis separate from the Korovina 2026 syllabic-model benchmark. They are different analyses with different questions.

## Reproduction environment

The computations reported above used the Python modules included in the archive and NLTK's collocation implementation. The text segmentation component was not run because ruptures was unavailable. Record exact package versions and provide an environment lockfile before treating this as a fully portable reproduction.