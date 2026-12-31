# Independent Audit Plan: Diener 2026, “The Rapa Nui Register”

**Source inspected:** Łukasz Diener, *Excel in Clay IV: The Rapa Nui Register*, version 1.0 (September 2026), 47-page PDF, CC BY 4.0.  
**DOI:** https://doi.org/10.5281/zenodo.23030356  
**PDF:** https://perceptualcontroltheory.org/research/Excel_in_Clay_IV_v1.0.pdf  
**Code deposit:** https://zenodo.org/records/23030356

## 1. What the paper actually tests

The paper analyzes the Santiago Staff (I), Honolulu Tablet (T), and Small Santiago verso (Gv). It explicitly does not assign sound or meaning to signs and does not claim to decipher Rongorongo.

Its five validation targets are: H–P–Q parallel text; G–K repeated passages; Harrison's divider 380.1.3 in Gr3–7; Butinov and Knorozov's Gv6 genealogy pattern; and Guy's Mamari lunar sequence. The fifth target is recovered in seven of Guy's eight repetitions because the eighth is a distorted composite sign absent from Barthel's transcription. This illustrates how a transcription-derived test cannot recover information absent from its input.

## 2. Data sources and exact limitations

The paper uses three transcription sources:
- de Souza's rongopy tablet files, commit f7f6e80de273d756f68215b351c05df986e1fa70 (3 September 2023), GPL-3.0, covering 13 texts;
- de Souza's Santiago Staff data, commit ac2f97e5a2216f9dcff2699b19578f9e9ac85fc (30 November 2024), archived as Zenodo DOI 10.5281/zenodo.14251061, CC BY 4.0;
- Corpus.txt, converted from Kohaumotu by an unidentified GitHub user, commit c2693b0153ee18789fa990d24abf4029bdb7510 (13 October 2025), with no repository license and undocumented provenance.

The paper reports that Corpus.txt has an unlabeled first block that is Tahua (A); reverses stacked-sign order and drops a separator; labels Santiago Staff lines in file order rather than Barthel order; and supplies T and Great Vienna where the other inputs do not. Its reported SHA-256 is 3beb9be79ffb486138a1246dcd7d759fb6c1cb4a1d8270d3a12f157f1a34067b.

All transcriptions descend from Barthel (1958), so multiple transcriptions are not independent observations of the carved objects. For T, two transcriptions share only 58% of word bigrams and 24% of word 5-grams.

## 3. Core processing choices to reproduce

- A word is a string between hyphens.
- Periods join ligature components; colons join stacked signs.
- Lowercase affix letters are removed; uppercase V is retained; leading zeros are removed.
- Stacked signs are sorted because their order is not consistent across sources.
- Words containing !, ?, _, or 000 are flagged damaged.
- Every test is run with damaged words removed and retained.
- 999 bars are removed from the word stream and their positions recorded.
- A 76-word is a word whose final ligature component is sign 76, or sign 76 alone. Internal 76s inside a ligature are not boundaries in the main convention; a sensitivity run tests de Souza's alternative.
- Components are split for alignment and n-gram tests.

The principal null model preserves the inventory and destroys ordering. For the unit-spacing test, positions of 76-words are permuted 1,000 times while other words remain fixed. For bar alignment, 76-word positions are permuted while carved bars remain fixed. The smallest attainable permutation fraction is 0.001.

## 4. Reported findings worth independently reproducing

- Staff (I): standard deviation of gaps between 76-words is 1.13–1.21, compared with null SD 2.38–2.48; reported fraction of nulls at least as regular is ≤0.001 across two transcriptions and two damage treatments.
- Honolulu (T): corresponding SD is 1.32–1.71, compared with null SD 2.45–2.82; ≤0.001.
- Gv does not show the same regularity (reported null fractions 0.92–0.93).
- 91–93% of Staff bars stand immediately before a 76-word, against 33% expected under the stated positional null.
- I and T share short phrases and vocabulary, but not long sequences; T's small size and extensive damage are major limitations.
- A five-component skeleton 4 522 700 X 59 is reported on six tablets, seven counting a damaged Great Vienna text available only in Corpus.txt.

These are the paper's results, not yet results independently reproduced by this repository.

## 5. Replication questions and potential weaknesses to test

### A. Null model realism
The positional null fixes the non-76 word stream and relocates the 76-words. This is a clear conditional null, but may not preserve local dependencies, line boundaries, carving constraints, or the observed distribution of word forms. Compare within-line permutations, circular shifts, block permutations preserving local clusters, constrained permutations preserving counts per line/section, Markov or renewal-process nulls, and exact enumeration where feasible. State what each null preserves and destroys.

### B. Multiple testing and selection
Reconstruct the complete family of tested statistics and choices from the code, then assess multiplicity and selection effects. Pre-register new confirmatory tests before running them.

### C. Transcription dependency
The two Staff transcriptions are not independent object readings. The paper's own T comparison demonstrates large transcription disagreement. The decisive next source is Horley's 2021 object catalogue/tracings and original photographs, not another transcription derived from Barthel.

### D. Damaged signs and boundary decisions
Binary removal/retention of all damaged words brackets rather than models uncertainty. Build sign-level confidence and uncertainty masks, then run multiple plausible reconstructions. Test alternate handling of stacked signs, lowercase affixes, internal 76, and bars fused with ligatures.

### E. Control comparability
The negative control uses 2,508 words of connected Rapa Nui chants/recitations and treats frequent particles as delimiters. The paper acknowledges that these are not necessarily the same genre as the inscriptions and that alphabetic particles are not equivalent to signs in a logosyllabic script. Add genre-matched Polynesian lists/genealogies where source quality permits, plus synthetic controls with known structure.

### F. Small and damaged T
The paper reports 114 legible words and 147 of 261 transcribed words flagged damaged in T, with only one source transcription used for the main tests. Reconstruct a neutral T word stream from de Souza's segmented data if possible, but document the reconstruction and avoid treating it as a wholly independent witness.

### G. F1 sequence
The 4 522 700 X 59 skeleton occurs across multiple objects, but copied or genealogically related passages are not independent. Trace all occurrences, compare image witnesses and parallel-text dependencies, and use leave-one-object-out analysis.

## 6. Immediate reproducibility workflow

1. Retrieve Zenodo record 23030356, version 1.0, including the code ZIP and all deposited outputs.
2. Record file names, byte sizes, licenses, and SHA-256 hashes.
3. Retrieve exact rongopy commit and de Souza dataset commit cited above.
4. Reconstruct the undocumented Corpus.txt only for comparison; do not redistribute it or assume its license.
5. Implement the paper's preprocessing from scratch in this repository, with unit tests for the known conversion defects.
6. Reproduce the five positive controls before testing the novel findings.
7. Reproduce every reported table and figure; differences must be explained, not silently tuned away.
8. Run the alternative nulls and transcription sensitivity analyses listed above.
9. Publish a replication report that distinguishes exact reproduction, partial reproduction, and failure.

## 7. Key strategic implication

This paper raises the bar for our Santiago Staff work. We should not present the existing de Souza notebook execution or descriptive statistics as a new structural result. The best contribution is an image-grounded, transcription-sensitive independent replication, followed by more realistic null models and held-out predictions. Horley's tracings, Smithsonian Thomson photographs, and the physical bar positions on the Staff become especially important.
