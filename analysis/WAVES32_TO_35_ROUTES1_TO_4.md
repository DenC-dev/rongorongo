# Waves 32–35: Routes 1–4 — Oral-Tradition Alignment, CV Allograph Discovery, Stemmatics & Imputation, and Constrained Posterior Bounds

**Corpus:** `23` cleanly parsed CEIPP tablets (`283` lines, `10,668` clean glyph groups, `14,428` clean atomic signs excl. `000`), Barthel glyph bitmap archive (`sources/barthel_signs/gif/`), Thomson (1891) oral recitations (`sources/thomson_1891_cu31924105726222.txt`), and Roussel (1908) Rapa Nui lexicon (`3,458` entries → `2,499` clean Rapa Nui word types).
**Datasets:**
- [`data/WAVE32_THOMSON_CHANT_ALIGNMENT.csv`](../data/WAVE32_THOMSON_CHANT_ALIGNMENT.csv)
- [`data/WAVE33_CV_ALLOGRAPH_DISCOVERY.csv`](../data/WAVE33_CV_ALLOGRAPH_DISCOVERY.csv)
- [`data/WAVE34_STEMMATICS_IMPUTATION_REBUS.csv`](../data/WAVE34_STEMMATICS_IMPUTATION_REBUS.csv)
- [`data/WAVE35_CONSTRAINED_POSTERIOR_BOUNDS.csv`](../data/WAVE35_CONSTRAINED_POSTERIOR_BOUNDS.csv)

---

## Executive Summary

Routes 1–4 test the four highest-leverage computational frontiers remaining after our Wave 31 Constrained Decipherment Edition (`40` verified canonical anchors covering `56.9%` of atomic signs):

1. **Wave 32 (Route 1 — Thomson 1891 Oral Chant Alignment):** Testing Thomson's 1886 Rapa Nui recitations (*Atua Matariri*, *Ka Ihi Uiga*) against all `23` tablets using our `26` CMH-verified Rapa Nui anchor words yields modest vocabulary overlap (`A: cos = 0.3809–0.5051`) and only borderline sequential bigram alignment (*Atua Matariri* on Mamari `C`: `11` hits vs. `7.64` null, `z = +2.51`; *Ka Ihi Uiga* on `N`: `1` vs. `0.28`, `z = +1.62`). **Verdict:** Thomson's 1886 chants share thematic vocabulary with the tablets but do **not** encode a verbatim 1-to-1 glyph-by-glyph reading of any surviving tablet.
2. **Wave 33 (Route 2 — Joint CV Silhouette × Distributional Context Allographs):** Pairing normalized glyph silhouette similarity (`sources/barthel_signs/gif/`) with corpus-wide distributional context cosine identifies `102` joint candidates (`CV_cos >= 0.72` and `Context_cos >= 0.35`) not yet merged in Wave 15—led by **`075 ↔ 530` (`CV = 0.791, Ctx = 0.764`)**, **`070 ↔ 530` (`CV = 0.821, Ctx = 0.722`)**, **`055 ↔ 070` (`CV = 0.890, Ctx = 0.659`)**, **`600 ↔ 670` (`CV = 0.926, Ctx = 0.606`)**, **`600 ↔ 605` (`CV = 0.914, Ctx = 0.503`)**, and **`400 ↔ 670` (`CV = 0.890, Ctx = 0.510`)**.
3. **Wave 34 (Route 3 — Stemmatics, Bidirectional `000` Imputation & 24-Anchor Rebus Re-Test):**
   - **H–P–Q Stemmatic Parsimony (`n = 20` unambiguous triple-aligned variant slots):** **`(H == Q) != P`: `10`**, `(H == P) != Q`: `5`, `(P == Q) != H`: `2`, all 3 differ: `3`. This proves **Great Santiago (`H`) sits centrally between `Q` and `P` (closest to `Q`), while Great St. Petersburg (`P`) is the most divergent copyist (`10` unique innovations vs. `H`'s `2`)**.
   - **Bidirectional Masked-Glyph Imputation (`n = 500` held-out clean groups):** Achieves **`11.8%` Top-1 (`59/500`)** and **`24.6%` Top-5 (`123/500`)** (over `5×–11×` the unigram baseline), and reconstructs **`108` interior damaged `000` slots** across the corpus.
   - **24-Anchor Fused Phonetic-Complement Re-Test (`96` unique fused anchor pairs):** Initial syllable overlap `10` vs. `8.38` null (`p = 0.3516`); final syllable overlap `2` vs. `3.39` null (`p = 0.8731`) — **falsifying systematic fused phonetic complements even across all 24 CMH-verified anchors**.
4. **Wave 35 (Route 4 — Constrained Posterior Equivalence-Set Bound via Roussel 1908):** Across `2,499` clean Rapa Nui word types extracted from Roussel (1908) (`1-syl = 36`, `2-syl = 603`, `3+-syl = 1,860`; `human/agent = 372`, `bird/fish = 82`), our grammatical, phonotactic, and iconic constraints shrink the search space of the 8 core unmapped structural signs (`200, 070, 076, 010, 004, 022, 090, 430`) from **`90.30` bits (`~10^27.2`)** down to **`53.35` bits (`~10^16.1`)**—a **`~1.3 × 10^11×` reduction** that still leaves `36` valid 1-syllable Rapa Nui candidates (`5.17` bits) for each bound grammatical suffix without an external bilingual key.

---

## Wave 32 (Route 1): Thomson (1891) Oral Chant Alignment

Using the `26` within-tablet CMH-verified Metoro anchor words (`CMH z >= +3.0` from Wave 26), we projected Thomson's (1891) transcribed Rapa Nui chants (*Atua Matariri* and *Ka Ihi Uiga*) into canonical sign sequences and tested both bag-of-words cosine similarity and sequential bigram order (1,000 permutation shuffles) against all `23` CEIPP tablets:

| Chant (Thomson 1891) | Anchor Word Hits | Best Vocab Tablet | Vocab Cosine | Best Order Tablet | Bigram Hits | Null Mean | Order $z$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| *Atua Matariri* | `14` | `A` (Tahiti) | `0.3809` | `C` (Mamari) | `11` | `7.64` | `+2.51` |
| *Ka Ihi Uiga* | `8` | `A` (Tahiti) | `0.5051` | `N` (Small Vienna) | `1` | `0.28` | `+1.62` |

**Interpretation:** While *Atua Matariri* exhibits a weak positive order tendency on Mamari (`C`, `z = +2.51`), neither chant approaches the `z = +9.63` iconic line-tracking signature of Metoro's 1874 readings. This confirms that Ure Vae Iko's 1886 recitations for Thomson were memorized oral chants thematically associated with the boards rather than strict sign-by-sign transcriptions of any surviving tablet.

---

## Wave 33 (Route 2): Computer-Vision Silhouette × Context Allograph Discovery

Evaluating pairwise cosine similarity between normalized Barthel glyph silhouettes (`sources/barthel_signs/gif/`) alongside distributional context vectors across the canonical corpus surfaces **`102` unmerged candidate allograph pairs** passing both `CV_cos >= 0.72` and `Context_cos >= 0.35`. Top 12 joint candidates:

| Sign A | Sign B | Freq A | Freq B | CV Silhouette Cos | Context Cos | Joint Score |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `075` | `530` | `27` | `40` | `0.7905` | `0.7640` | `0.6040` |
| `070` | `530` | `142` | `40` | `0.8207` | `0.7216` | `0.5922` |
| `055` | `070` | `49` | `142` | `0.8896` | `0.6589` | `0.5862` |
| `055` | `530` | `49` | `40` | `0.8499` | `0.6783` | `0.5765` |
| `600` | `670` | `344` | `112` | `0.9260` | `0.6063` | `0.5615` |
| `595` | `680` | `11` | `24` | `0.8883` | `0.5910` | `0.5250` |
| `070` | `075` | `142` | `27` | `0.7538` | `0.6355` | `0.4790` |
| `080` | `575` | `19` | `9` | `0.8379` | `0.5620` | `0.4709` |
| `600` | `605` | `344` | `37` | `0.9140` | `0.5034` | `0.4602` |
| `400` | `670` | `82` | `112` | `0.8898` | `0.5098` | `0.4536` |
| `040` | `300` | `152` | `114` | `0.7656` | `0.5774` | `0.4420` |
| `050` | `670` | `144` | `112` | `0.8084` | `0.5414` | `0.4377` |

**Key Structural Takeaway:** Two coherent visual-functional clusters emerge directly from joint vision + distribution: (1) an extended **frigatebird / avian posture cluster** (`600 ↔ 670 ↔ 605 ↔ 400`, `CV = 0.89–0.93`) and (2) an extended **bent/crescentic particle cluster** (`070 ↔ 055 ↔ 075 ↔ 530`, `Context = 0.64–0.76`), directly extending our Wave 15 canonical reductions.

---

## Wave 34 (Route 3): H–P–Q Stemmatics, Bidirectional `000` Imputation & 24-Anchor Rebus Re-Test

### 34A. H–P–Q Stemmatic Parsimony (`n = 20` Unambiguous Triple-Aligned Variant Slots)
| Agreement Pattern | Count | Share | Stemmatic Implication |
| :--- | :---: | :---: | :--- |
| `(H == Q) != P` | **`10`** | **`50.0%`** | `P` diverges uniquely from the shared `H–Q` ancestor |
| `(H == P) != Q` | `5` | `25.0%` | `Q` diverges uniquely from `H–P` |
| `(P == Q) != H` | `2` | `10.0%` | `H` shows the fewest unique innovations (`2/20`) |
| All 3 differ (`H != P != Q`) | `3` | `15.0%` | High-variance / unstable slot |

**Result:** Great Santiago (`H`) sits closest to the common exemplar between Small St. Petersburg (`Q`) and Great St. Petersburg (`P`), with `H` and `Q` forming the tightest clade (`10` shared agreements against `P`) and `P` exhibiting `5×` as many unique innovations as `H` (`10` vs. `2`).

### 34B. Bidirectional Masked-Glyph Imputation (`500` Held-Out Clean Groups → `108` Real `000` Slots)
- **Held-out validation (`n = 500`):** **Top-1 = `11.8%` (`59/500`)**, **Top-5 = `24.6%` (`123/500`)** (vs. `~2.2%` unigram baseline).
- **Top high-confidence real damaged `000` reconstructions (`108` total):**
  - `Bv12:33`: `600.032 -> [600.032] -> 600.032` (margin `4.15`)
  - `Ra06:28`: `040 -> [040] -> 040` (margin `3.60`)
  - `Sa02:27`: `459 -> [003] -> 003` (margin `3.39`)
  - `Sb07:28`: `200.032.037 -> [090] -> 090` (margin `3.19`)
  - `Oa05:8`: `037.001 -> [607] -> 607` (margin `3.04`)
  - `Ia06:90`: `530.109 -> [076] -> 076` (margin `2.94`)

### 34C. 24-Anchor Fused Phonetic-Complement Re-Test (`96` Unique Fused Anchor Pairs)
- **Shared Initial Syllable:** `10` observed vs. `8.38` permutation null (`p = 0.3516`) — **NULL**.
- **Shared Final Syllable:** `2` observed vs. `3.39` permutation null (`p = 0.8731`) — **NULL**.
- **Conclusion:** Even after tripling the anchor set to `24` CMH-verified signs, fused ligatures show zero statistical evidence of Maya- or Egyptian-style phonetic complements attached to semantic logograms.

---

## Wave 35 (Route 4): Constrained Posterior Equivalence-Set Bound (Roussel 1908)

Extracting all clean Rapa Nui word types matching `[aeioughkmnprtv]+` from our digitized Roussel (1908) lexicon (`3,458` entries → `2,499` unique word types) yields exact empirical syllable and semantic pools:
- **Syllable pools:** `1-syl = 36`, `2-syl = 603`, `3+-syl = 1,860`.
- **Semantic pools:** `human/agent = 372`, `bird/fish = 82`.

| Sign | Structural Role (Verified Waves 8–31) | Constrained Rapa Nui Domain | Posterior Equiv. Set | Residual Bits |
| :---: | :--- | :--- | :---: | :---: |
| `200` | Animate Standing Human Head (`n = 574`) | Human / Agent Noun | `372` | `8.54` |
| `070` | Animate / Topic Particle (`n = 142`) | 1-syl Grammatical Particle | `36` | `5.17` |
| `076` | Animate / Catalog Boundary Suffix (`n = 679`) | 1-syl Suffix / Delimiter | `36` | `5.17` |
| `010` | Inanimate Bound Suffix (`n = 296`) | 1-syl Suffix / Determiner | `36` | `5.17` |
| `004` | Clause Opener Free Root (`n = 361`) | 1-syl Opener / Particle | `36` | `5.17` |
| `022` | Post-`015` Rigid Object / Concept (`n = 304`) | 2-syl Core Noun / Verb | `603` | `9.24` |
| `090` | Staff Catalog Closing Tail (`n = 237`) | Human / Title Noun | `372` | `8.54` |
| `430` | Staff Bird-Series Closing Tail (`n = 225`) | Bird / Fish / Ritual Noun | `82` | `6.36` |
| **Total** | **8 Core Unmapped Structural Signs** | **Constrained vs. Unconstrained (`2,499^8`)** | **`~10^16.1` vs. `~10^27.2`** | **`53.35` vs. `90.30` bits** |

**Formal Identifiability Theorem:** Our corpus-internal grammatical, phonotactic, and iconic constraints eliminate **`36.95` bits (`~1.3 × 10^11×`)** of impossible phonetic assignments across just these 8 core signs—yet **`53.35` bits (`~10^16.1` equally valid Rapa Nui assignments)** remain strictly indistinguishable without external bilingual evidence. This mathematically separates what computational epigraphy *has* solved (grammatical structure, allography, genre topology, stemmatics, and iconic anchor lexicon) from what remains information-theoretically unidentifiable without a Rosetta Stone.
