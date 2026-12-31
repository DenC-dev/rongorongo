# Corpus Reconciliation Cross-Check: `rongopy` vs. CEIPP (`kohaumotu.org`) vs. `rochal/rongorongo`

Generated on `2026-12-31` from verified local copies of `jgregoriods/rongopy` (`tablets_simple.json`), the 26-object CEIPP numerical transliteration set (`http://kohaumotu.org/rongorongo_org/translit/`), and `rochal/rongorongo` v1.1.0 (`out/inventory.md`).

## Per-Tablet Comparison (`rongopy` vs. Raw CEIPP 3-Digit Codes)

| Tablet | `rongopy` Tokens (Unique) | CEIPP Bare 3-Digit Codes (Unique) | Top-3 `rongopy` | Top-3 CEIPP (3-digit) |
| --- | --- | --- | --- | --- |
| **A** (*Tahua*) | `2,364` (`116`) | `942` (`218`) | `200`: 214, `400`: 174, `003`: 171 | `001`: 82, `004`: 67, `600`: 49 |
| **B** (*Aruku Kurenga*) | `1,626` (`104`) | `1,138` (`212`) | `200`: 214, `006`: 120, `400`: 99 | `002`: 51, `004`: 42, `003`: 41 |
| **C** (*Mamari*) | `1,200` (`87`) | `867` (`174`) | `200`: 145, `003`: 84, `001`: 81 | `001`: 72, `002`: 61, `040`: 45 |
| **I** (*Santiago Staff*) | *Absent* | `2,048` (`258`) | `n/a` | `076`: 560, `090`: 109, `071`: 93 |

*Note: Bare 3-digit extraction on CEIPP HTML (`\b\d{3}\b`, excluding `000`/`999`) excludes suffixed/ligatured tokens such as `522fy` or `380.001` when punctuation/letters are attached, so it serves as a lower-bound structural comparison against `rochal/rongorongo`'s full parser (`10,693` head-sign tokens, `674` distinct heads, `2,295` distinct ligature units; top-3 head signs corpus-wide: `001` 5.0%, `002` 4.2%, `004` 3.3%).*

## Key Methodological Implications

1. **Explaining Korovina (2026)'s CEIPP vs. `rongopy` divergence:** `rongopy`'s `tablets_simple.json` collapses many `2xx`/`4xx` Barthel codes and decomposes ligatures into constituent codes, cutting unique sign counts roughly in half (`212–218` → `104–116`) while promoting `200`, `400`, and `006` to the top ranks. This structural simplification directly accounts for why Korovina (2026) observed higher GA scores (`2.0M–2.7M`) and stable `200`/`006` mappings on `rongopy` compared to CEIPP (`1.0M–1.3M`).
2. **Required corpus reconciliation safeguard:** Any computational decipherment or n-gram benchmark must be reported across **all three** representation layers—(a) uncollapsed CEIPP units/heads (`rochal`), (b) `rongopy` simplified codes, and (c) an independently documented Horley-based taxonomy—rather than drawing conclusions from a single encoding.
3. **Santiago Staff (`I`) coverage:** `rongopy`'s `tablets_simple.json` omits Text `I`, whereas CEIPP preserves `2,048` bare 3-digit tokens dominated by the divider sign `076` (`560` occurrences), aligning with de Souza (2024)'s standalone Santiago Staff archive.
