# Rongorongo Source Audit & Replication Brief

Generated from verified primary files downloaded/attached on `2026-12-31`.

## 1. Ferrara et al. (2024) Dating & Supplement Audit

**Files audited**
- Main publisher PDF: `s41598-024-53063-7.pdf` (`1,462,029` bytes, 9 pp., SHA-256 `0c12ba4476523fe63bf871df46519685ed79f4a100d159f1e56895500ae4c0f4`)
- Supplementary Information DOCX: `41598_2024_53063_MOESM1_ESM.docx` (`3,722,519` bytes, SHA-256 `b2b2ec344bc0822b7c309a33845b7131b0b715acfaf8fe417bd97032e16dae2f`)

### Verified Core Measurements (Main Table 1 & Supp. Table 2)

| Object | Sample | Lab / AMS Codes | 14C Age (BP) | Wood Species | Preserved Rings | Est. Rings to Felling (`+N`) | Sapwood / Waney Edge |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tablet A (*Tahua*) | P001 | `BRA-6125` / `ETH-125842.1.1` | `122 ± 13` | *Fraxinus cf. excelsior* | ~90 | `50` (`N(50,5)`) | `n.d.` |
| Tablet B (*Aruku Kurenga*) | P002 | `BRA-6126` / `ETH-125843.1.1` | `125 ± 13` | *Thespesia cf. populnea* | 30–40 | `10–30` (`N(20,5)`) | `n.d.` |
| Tablet C (*Mamari*) | P004 | `BRA-6129` / `ETH-125845.1.1` | `189 ± 13` | *Thespesia cf. populnea* | 40 | `20–30` (`N(25,5)`) | `n.d.` |
| Tablet D (*Échancrée*) | P003 | `BRA-6127` / `ETH-125844.1.1` | `474 ± 13` | *Podocarpus cf. latifolia* | 60–120 | `25–80` (`N(50,5)`) | `n.d.` |

### External Dates Added in Supp. Note 6 CQL Only

- St. Petersburg (`Beta-1841112_St Petersburg` in CQL): `80 ± 40` 14C BP
- Berlin (`Wk50491_Berlin` in CQL): `117 ± 14` 14C BP

### Discrepancies Identified (Actionable Audit Items)

1. **Missing 5-tablet table in Supplementary Table 3 (High):** Supplementary Note 3 states that Supplementary Table 3 shows the Bayesian model incorporating Berlin and St. Petersburg, reducing the Rongorongo duration from `163` years to `43` years. However, the actual **Supplementary Table 3** in `MOESM1_ESM.docx` duplicates the 4-tablet main-text Table 2 (`Amodel 70.2`, `Aoverall 71.1`, duration `1722–1843`) and omits both external dates.
2. **Duration arithmetic inconsistency (High):** Main text (p. 4) reports the Rongorongo phase duration as `1722–1843 cal AD` (`121` years), while Supplementary Note 3 refers to the baseline span as `163` years (`1712–1865` at 95.4% is `153` years, neither matching `163`).
3. **Bayesian boundary prior mismatch (Medium):** Main text (p. 4) and Supp. Note 6 CQL code both constrain `Start Boundary` and `End Boundary` with `U(1694,1869)`, whereas both main Table 2 and Supp. Table 3 print `(between 1675 and 1869)` / `(between 1675-1869)`.
4. **Calibration curve naming typos (Low–Medium):** Main text, Table 2 caption, Supp. Table 3 caption, and Supp. Note 6 CQL (`shcal20.14c`) all use **SHCal20**. Main Fig. 3 caption and Supp. Fig. 6 caption print `SHcal2011`, and Supp. Note 3 text prints `SHcal2010` (likely superscript concatenation with reference numbers).
5. **Lab code & historical wording checks (Low):** Verify `Beta-1841112` (7 digits) in Supp. Note 6 CQL against Orliac (2005). Main text p. 4 describes Tablet A's `1862–1887 cal AD` interval as pre-dating the Peruvian slave raids (1862–1863) and script decline (collection date cited as 1869).
6. **Epistemic constraint:** No sapwood or bark/waney edge (`n.d.`) was detected on any of the four tablets; all radiocarbon + ring-offset ranges are strictly *termini post quem* for tree felling and subsequent carving.

---

## 2. Korovina (2026) Syllabic-Model Replication Specification

**Source:** `2026.lt4hala-1.16.pdf` (LT4HALA 2026 @ LREC 2026, pp. 177–183, SHA-256 `d862860ff4917adfdeb25c9aba447d84daf19b0e51fcbe86641e4e69ee52d4a4`).

### Experimental Design

- **Hypothesis tested:** Pure 1-to-1 monoalphabetic syllabic substitution (one glyph = one Rapa Nui syllable; homophony excluded).
- **Rongorongo inputs:** Tablet A (`1,361` glyphs) and Tablet B (`948` glyphs) in **two** transliterations: `CEIPP` and `rongopy`.
- **Rapa Nui reference subcorpora (normalized: no punctuation, no vowel length, no glottal stop):**
  - Manuscript E: `29,422` syllables
  - Campbell (1970): `23,274` syllables
  - Englert (1980): `67,146` syllables
  - *Mai ki hāpī…* (Weber & Weber 1990): `54,289` syllables
  - Gospel of Matthew: `70,394` syllables
  - Joined aggregate of all 5 subcorpora
- **Control test setup:** Random contiguous `1,000`-syllable fragment encrypted with a random bijection (`syllable -> numeric code`).
- **Two-stage Genetic Algorithm:**
  - **Phase 1 (Core):** Top `20` most frequent signs.
  - **Phase 2 (Expansion):** Remaining signs up to top `50`.
  - Population: `80–110` individuals; `110` generations per stage; elitist selection + swap mutation.
- **Fitness function components:** Reference bigram/trigram bonuses; boosted bonus on first occurrence of `"golden fund"` chains (frequency `> 0.5%`); dynamically decaying penalty for rank-frequency mismatch.
- **Metrics recorded:** `Score` (internal fitness), `Accuracy` (% unique signs mapped correctly), `Coverage` (% text tokens mapped correctly).

### Published Benchmark Targets to Reproduce

- Fitness score vs. accuracy correlation: `r = 0.75`
- Thresholds: `< 2.5M` noise; `2.5M–4.0M` gray zone; `> 4.0M` high accuracy
- Same-corpus controls: ~`26` correct syllables (`>80%` coverage; Matthew `31.7` / `93.8%`)
- Cross-corpus controls: ~`10` correct syllables (`37%` coverage; lowest: Manuscript E vs. Matthew `4.6` / `23.3%`)
- Joined-corpus controls: ~`17` correct syllables (`62%` coverage)
- Rongorongo `CEIPP`: `1.0M–1.3M` across all 5 subcorpora
- Rongorongo `rongopy`: `2.0M–2.7M` (glyph `200` -> `a`/`i`, `80%` `a` on Tablet B; glyph `006` -> `i`/`te`, `53%` `i` on Tablet B)

### Under-Specified Parameters (Must Be Swept in Replication)

Korovina (2026) omits exact values for:
1. Bigram vs. trigram bonus weights and `"golden fund"` first-occurrence multiplier
2. Rank-mismatch penalty formula and generation-based decay schedule
3. Exact population size (range given: `80–110`), elitism ratio/count, and swap mutation probability
4. Number of repeated runs per fragment and random seeds
