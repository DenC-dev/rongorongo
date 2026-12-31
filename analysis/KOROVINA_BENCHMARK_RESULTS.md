# Korovina (2026) Benchmark Results (`rongopy` Tablets A & B)

Executed on `2026-12-31` using `korovina_ga_replication.py` against `jgregoriods/rongopy` (`ga_lstm/tablets/tablets_simple.json`) and its bundled Rapa Nui chant corpus (`ga_lstm/language/corpus.txt`: `4,951` words -> `9,237` open CV/V syllables, `49` unique syllables).

## Parameters

- `population_size`: `90`
- `generations_per_stage`: `60`
- `core_top_k`: `20`
- `expand_top_k`: `49` (capped to unique syllable inventory in `corpus.txt`)
- `runs`: `10` independent seeds (`100–109`) per tablet
- `control`: frequency-preserving token-shuffled copy of each tablet (`seeds 500–509`)

## Results

| Tablet | Tokens | Unique Glyphs | Real Score (min–max, mean) | Shuffled Ctrl (min–max, mean) | Mean Delta | Glyph `200` | Glyph `006` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **A** (*Tahua*) | `2,364` | `116` | `59,892–63,184` (`61,422`) | `55,261–57,165` (`56,040`) | **`+5,383`** | `a`: 9/10, `i`: 1/10 | `u`: 4, `e`: 2, `ko`: 2, `i`: 1, `te`: 1 |
| **B** (*Aruku Kurenga*) | `1,626` | `104` | `41,509–43,553` (`42,595`) | `38,588–40,239` (`39,509`) | **`+3,086`** | `a`: 8/10, `i`: 2/10 | `i`: 6/10, `e`: 2, `a`: 2 |

Top glyph frequencies in `rongopy`'s `tablets_simple.json`:
- **Tablet A:** `200` (214), `400` (174), `003` (171), `006` (145), `010` (127), `001` (117), `002` (105), `004` (86)
- **Tablet B:** `200` (214), `006` (120), `400` (99), `010` (95), `003` (80), `002` (58), `001` (56), `066` (55)

## Methodological Interpretation

1. **Above-noise sequential signal:** Both Tablet A (`+5,383`) and Tablet B (`+3,086`) exceed their frequency-matched shuffled controls across all 10 seeds, confirming non-random sequential structure in the sign stream.
2. **Replication of Korovina (2026) stability pattern:** On Tablet B, glyph `200` maps to `a` in `80%` of runs (matching Korovina's `80%`) and glyph `006` maps to `i` in `60%` of runs (comparable to Korovina's `53%`).
3. **Frequency-rank confound:** Because `200` is the **#1** most frequent glyph on both tablets (`a` is the **#1** syllable in the chant corpus) and `006` is **#2** on Tablet B (`i` is **#2**), the decaying rank-mismatch penalty strongly biases those mappings. Future runs must include a **zero-rank-penalty ablation** and cross-transliteration tests (`CEIPP` and Horley-mapped variants) alongside `rongorongo-lab`'s negative-control suite.
4. **Corpus mismatch note:** This run used `rongopy`'s `9,237`-syllable chant corpus rather than Korovina's five-subcorpus normalized Rapa Nui dataset (`23k–70k` syllables each); exact numeric scores (`1.0M–2.7M`) are therefore not directly comparable without the exact fitness weights and corpora.
