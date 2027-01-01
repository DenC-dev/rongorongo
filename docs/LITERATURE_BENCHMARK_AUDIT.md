# Literature Benchmark Audit (`DEDUP_10` + `UNIQUE_TYPES`)

Reproducible computational cross-checks of four primary Rongorongo structural/epigraphic studies against `DenC-dev/rongorongo` (`DEDUP_10` + *kaikai* controls, `UNIQUE_TYPES`, graphic-class stratification, and `2,000×` permutation nulls).

## 1. Lastilla, Ravanelli, Valério & Ferrara (2022) — 3D Tablet `D` Verification
- **Source:** *Digital Scholarship in the Humanities* 37(2):497–516 (`10.1093/llc/fqab045`), 3D-scanned transcription of Tablet `D` (`Da1–Da8, Db1–Db6`, pp. 509–510; 212 graphic units).
- **Script:** `scripts/fsu_papers_audit.py`
- **Results:**
  - `HEAD→SUFF` order: **`34/41` tokens (`82.9%`)**, **`27/33` unique blocks (`81.8%`)**.
  - Pure `GEO→GEO` pairs: **`17/20` (`85.0%`)**.
  - Slot `2→3` ordering: **`3/4` (`75.0%`)**.
- **Convergence:** Independently notes (p. 513) the absence of high-frequency Rapa Nui grammatical particles (`te, ki, i`), matching our `branching_polarity_benchmark.py` finding that `GEO→GEO` is backward-branching (`Δ = +0.0852`) whereas natural and particle-stripped *kaikai* remain forward-branching (`Δ = -0.0659` to `-0.1587`).

## 2. de Souza (2025) — Texts `I, Gv, T`, `.76 → 70`, & Name Logograms
- **Source:** *Digital Scholarship in the Humanities* 40(4):1126–1142 (`10.1093/llc/fqaf101`); open dataset archived at Zenodo (`10.5281/zenodo.14251061`, GitHub `jgregoriods/santiago-staff`, CC-BY-4.0).
- **Script:** `scripts/fsu_papers_audit.py`
- **Results:**
  - Explains our `076 → 070` anomaly: `.76 70` is a top Position-2 collocation across `I` (`LR=40.19, n=21`), `Gv` (`LR=8.22`), and `T` (`LR=2.02`), consistent with our falsification of `004`/`070` clause bracketing (`outer_signs_and_brackets_audit.py`, `emp_p = 0.4905`).
  - Benchmarking de Souza's 10 explicit name/cosmogony logogram proposals (`76=ure, 600=manu, 430=moa, 10=tu'u, 71=pua, 70=vai, 59=atua, 790=patuki, 87=ao, 700=ika`) against general *kaikai* prose across `130` mapped adjacent pairs in `DEDUP_10`: `Fwd LL = -9.3379` (`1` hit) vs. `Bwd LL = -9.3408` (`2` hits), `Fwd − Bwd = +0.0028`, `500×` permutation `p = 0.4830` (**null on general prose**, consistent with genre-restricted name/cosmogony logograms).

## 3. Davletshin (2012) — Optional Final Phonetic Complements & Reduplication
- **Source:** *Journal of the Polynesian Society* 121(3):243–274.
- **Scripts:** `scripts/fsu_papers_audit.py`, `scripts/davletshin_complement_audit.py`
- **Results (all three proposed final complement pairs tested with `2,000×` permutation nulls):**
  1. **Crescent (`40/41/42`) + Standing Man (`300`, and `200/300`):**
     - `18` tokens of `C+300` (`16/18` across-block, `2/18` within-block) restricted to **`2/10` tablets** (`E: 15` on `Er1–6`, `B: 3` on `Bv5–6`). Adding `200` gives `20` tokens across `3/10` tablets (`S: +2`).
     - **`8/18` (`44.4%`)** are the bound compound `300.28x` (*Man holding Shield*), which appears `0/186` times after bare `C` and `0/67` times after non-C `300`.
     - **Bilateral `(L, R)` frame overlap:** **`1` shared frame** (`63 _ 40`, confined to `Er1–2` vs. `Er3`) — **null** under `2,000×` permutation (`emp_p = 0.3833` vs. non-C `300`; `emp_p = 0.4883` vs. corpus).
     - **Right-context cosine ablation:** Unfiltered `cos(R[C+300], R[bare C]) = 0.3347` is an artifact of repeated `40` chains; excluding `40/41/42` collapses it to **`0.0183`** (`4.5×` *below* `cos(R[C+300], R[non-C 300]) = 0.0821`).
  2. **Man holding Shield (`300+28`) + Leaved Vine (`3`):**
     - `300.28x` occurs only `8×` in `DEDUP_10` (all `Er1–6`) and is followed `8/8` (`100%`) by `4` in `rongopy` Barthel encoding (`0/8` by `3`).
  3. **Adze (`63`) + Suspended Poker (sweeping all 9 top successors `1, 4, 61, 2, 62, 16, 5, 670, 41`):**
     - `8/9` candidates have **`0` shared `(L, R)` frames** (`p = 1.0000`); `63 + 62` (`n=3`) has `1` shared frame (`('1', '1')`, `p = 0.2519`) with `cosR(62) = 0.796 > cosR(63) = 0.476`.
  4. **Reduplication diagnostic:** `63` (proposed word-sign) unexpectedly forms `5` `ABAB` sequences in `DEDUP_10` (`freq=87, AA=1`).

## 4. Davletshin (2013/14) — Opening Sequences & Multi-Text Tablet Boundaries
- **Source:** *Baessler-Archiv* 61:43–58.
- **Results:**
  - Across Davletshin's exact opening-sequence boundaries on `E, S, R, N`, sign-distribution shift is markedly higher than unsplit control tablets `A` and `B`:
    - `E` (`Er1–9` vs. `Ev1–8`): `JSD = 0.4037`, `Jaccard = 0.317`
    - `S` (`Sa1–7` vs. `Sa8–Sb9`): `JSD = 0.4017`, `Jaccard = 0.318`
    - `R` (`Ra1–5` vs. `Ra6–Rb9`): `JSD = 0.3940`, `Jaccard = 0.303`
    - `N` (`Na1–5` vs. `Nb1–5`): `JSD = 0.5166`, `Jaccard = 0.232`
    - Controls: `A` (`JSD = 0.2516, Jaccard = 0.355`), `B` (`JSD = 0.3153, Jaccard = 0.344`).
  - Contextualizes our sole strict 3-block cross-tablet suffix substitution frame `1 - [380.1.X] - 280` (`outer_signs_and_brackets_audit.py`): `380.1` (*Sitting Man + Stick*, `79` tokens across `C, E, G, S`) is an attested list/enumeration introducer.

## 5. Valério (2024) — Selective/Morphemic Script Model & 21-Sign Benchmark
- **Source:** *Writing from Invention to Decipherment*, Oxford University Press (Open Access), pp. 189–224 (`10.1093/oso/9780198908746.003.0011`).
- **Script:** `scripts/valerio_2024_pozdniakov_2011_audit.py`
- **Results:**
  - **Typological convergence:** Argues Rongorongo encodes **polysyllabic `(C)V(C)V` lexical morphemes** (logograms, rebus phonograms, semanto-phonetic compounds, and dual-semantic compounds such as `59.81` = `WEAVE.FIRE → raraŋa`) as an *écriture sélective / attachée*. Because true monosyllabic `(C)V` words in Rapanui are exclusively grammatical particles (`te, ki, 'i, he, 'a`), they are omitted—independently explaining our `branching_polarity_benchmark.py` particle-absence result.
  - **21-sign morpheme benchmark vs. *kaikai* (`DEDUP_10`, `342` mapped adjacent pairs, `2,508` *kaikai* words):** `Fwd LL = -6.4404` (`2` hits) vs. `Bwd LL = -6.4540` (`0` hits), `Fwd − Bwd = +0.0136`, **`500×` permutation `p = 0.0579`** (**suggestive/borderline, not significant**; driven by `2` bigram hits).
  - **Commuting within-block pairs (`DEDUP_10`):** `3.40 = 3` vs. `40.3 = 7`; `9.42 = 1` vs. `42.9 = 2`; `74.40 = 1` vs. `40.74 = 1`; `1.6 = 26` vs. `6.1 = 8`.

## 6. Pozdniakov (2011) — Tablet Keiti `E`, `1.6`/`6.1` Framing & 50-Sign Catalogue
- **Source:** *Journal de la Société des Océanistes* 132:39–74 (`10.4000/jso.6371`, OpenEdition Open Access).
- **Script:** `scripts/valerio_2024_pozdniakov_2011_audit.py`
- **Results:**
  - **Keiti `E` sign `63` (Adze) recto concentration:** Confirmed in `DEDUP_10` (`29` on `Er` vs. `4` on `Ev`, **`87.9%` recto**, out of `87` corpus-wide), paralleling Pozdniakov's `42` vs. `5` in his 50-sign catalogue.
  - **`1.6` (open) vs. `6.1` (close) within-line framing:** `1.6 = 23` blocks, `6.1 = 5` blocks across `DEDUP_10`; only `2` lines contain both (`1.6→6.1 = 1` vs. `6.1→1.6 = 1`, `1,000×` within-line permutation `emp_p = 0.7403`, **null** as a general within-line bracket).
  - **Catalogue rank correlation:** Pozdniakov Table 2 (50-sign merged catalogue, `12,414` signs) vs. `DEDUP_10` Barthel base-sign % (`n = 51`): **Spearman `ρ = 0.6700`**, quantifying the sensitivity of frequency-rank analyses to sign-list merging.

## 7. Korovina (2026) — Syllabic Cipher Evaluation & Zipfian Rank-Locking Audit
- **Source:** *Proceedings of LT4HALA 2026 @ LREC 2026*, pp. 177–183 (11 May 2026), Institute of Linguistics, RAS.
- **Script:** `scripts/desouza_horley_korovina_audit.py`
- **Paper Findings:** Tested a 1-sign = 1-syllable substitution cipher via genetic algorithm on Tablets `A` (`1,361` glyphs) and `B` (`948` glyphs) across five Rapa Nui subcorpora (noise floor `< 2.5M`, gray zone `2.5M–4.0M`). Under **CEIPP (Barthel)**, fitness collapsed to **`1.0M–1.3M`** across all subcorpora. Under **`rongopy` (Horley-encoded)**, fitness reached **`2.0M–2.7M`** (lower edge of gray zone), with only **`200 → a/i`** (`a` in `80%` of Tablet `B` runs) and **`006 → i/te`** (`i` in `53%` of Tablet `B` runs) stabilizing.
- **Our `DEDUP_10` + Graphic-Class Audit (Zipfian Rank-Locking Mechanism):**
  - **Rank jump under Horley encoding:** In raw Barthel, `200` is rank `#34` on `A` (`0.77%`) and `#9` on `B` (`2.40%`), while `006` is `#13` on `A` (`1.59%`) and `#5` on `B` (`3.01%`). Horley encoding collapses anthropomorphic variants into `200` and hand/arm modifiers into `006`, jumping them to **Rank `#1` (`7.97%`, `FIG #1`) and Rank `#2` (`5.88%`, `GEO #1`) on Tablet `B`** (and `#1` `006` / `#1 FIG` `200` on Tablet `A`; `#1` `200` / `#3` `006` on `DEDUP_10`). In Rapa Nui *kaikai* (`N=5,196` syllables), **`a` is Rank `#1` (`10.33%`)** and **`i` is Rank `#2` (`5.43%`)**.
  - **Positional falsification (`Top-10 Horley DEDUP_10` vs. `Top-10 Kaikai Syllables`):** Mean rank-paired positional divergence across `(standalone, initial, medial, final)` is **`JSD = 0.2380` bits, `L1 = 0.9242`**. Specifically:
    - `200` (`FIG` head): `79.5%` block-initial, `3.6%` block-final in multi-atom blocks (`DEDUP_10`), whereas *kaikai* `a` is `30.0%` initial and **`48.2%` word-final** (`JSD = 0.211, L1 = 0.869`).
    - `006` (`GEO` Slot-2 modifier): `14.8%` initial, **`64.5%` block-final**, `9.8%` standalone, whereas *kaikai* `te` is **`83.6%` standalone** (`173/207`) and `14.7%` word-final.
    - Across the top 10 Horley signs, Rongorongo splits rigidly into `FIG` heads (`200, 381, 600`: `65.6%–87.7%` initial), `GEO` suffixes (`6, 10, 3`: `61.3%–85.2%` final, `1.0%–9.8%` standalone), and free `GEO` signs (`2, 22, 1, 4`: `41.6%–69.6%` standalone), contradicting a flat 1-to-1 CV syllabary.

## 8. de Souza (2025) Full Zenodo Dataset (`santiago-staff-master.zip`) — Horley Grammar & Chaining Audit
- **Source:** Zenodo `10.5281/zenodo.14251061` (`I.csv`, `I_stanzas.txt`, `Gv_stanzas.txt`, `T_stanzas.txt`, `male_names.txt`, `female_names.txt`, `src/horley_encoding.py`).
- **Script:** `scripts/desouza_horley_korovina_audit.py`
- **Results:**
  - **`HEAD→SUFF` on Santiago Staff (`I.csv`, Horley-encoded):**
    - With `.76`: **`625/689 (90.7%)`** tokens / **`188/232 (81.0%)`** unique types (`GEO→GEO = 307/353, 87.0%`; `Slot 2→3 = 109/111, 98.2%`).
    - **Excluding `.76`**: **`252/299 (84.3%)`** tokens / **`102/138 (73.9%)`** unique types (`GEO→GEO = 63/93, 67.7%`; `Slot 2→3 = 5/5, 100.0%`).
    - **Uniformity across halves (excl. `.76`):** `Ia01–Ia06` = `107/125 (85.6%)` tok / `50/63 (79.4%)` uniq; `Ia07–Ia14` = `145/174 (83.3%)` tok / `73/97 (75.3%)` uniq.
  - **Branching polarity nuance (`I.csv`, excl. `.76`):** Overall polarity stays backward (`BE_fwd=0.5388, BE_bwd=0.5917, Δ=+0.0528`, `n=492`), driven by `FIG→GEO` (`Δ=+0.0615`, `n=252`), whereas pure `GEO→GEO` (`n=170`) tilts slightly forward (`Δ=-0.0423`) compared to general `DEDUP_10` prose (`Δ=+0.0852`), while `Gv_stanzas` (`n=21`) stays backward (`Δ=+0.0548`).
  - **Cross-tablet `.76` stanzas & patronymic chaining (`1,000×` stanza-order permutation null):**
    - Position-1 `.76` attachment: `I` `508/509 (99.8%)` (`376/509 = 73.9%` exact 3-block triads), `Gv` `44/44 (100%)`, `T` `32/32 (100%)`; `HEAD→SUFF` excl. `.76` holds across all three (`I`: `85.1%`/`75.6%`; `Gv`: `71.4%`/`69.2%`; `T`: `75.0%`/`76.9%`).
    - **Patronymic chaining on `I_stanzas` (`n=509`):** `Slot 2 → next Slot 1`: `obs=2` vs. `null=4.59` (`emp_p=0.9481`); `Slot 3 → next Slot 1`: `obs=8` vs. `null=7.48` (`emp_p=0.4845`); combined `Slot 2/3 → next Slot 1`: `obs=10` vs. `null=12.04` (`emp_p=0.7912`, **null**); reverse `Slot 1 → next Slot 2/3`: `obs=17` vs. `null=12.04` (`emp_p=0.0899`, not significant). `T_stanzas` (`n=32`) is null (`emp_p=0.4496–1.0000`); `Gv_stanzas` (`n=44`) has only `2` `Slot 3 → next Slot 1` hits (`null=0.15`, `emp_p=0.0070`, too small for generalization).
    - **Cross-tablet stem overlap:** `39/44 (88.6%)` of `T` stems and `41/71 (57.7%)` of `Gv` stems recur on `I`, with `18` stems shared across all three (`1, 2, 11, 22, 48, 70, 90, 200, 200.10, 200.678, 226, 226.62, 290, 430, 532, 600, 670, 700`).
  - **Rapa Nui name lists:** `male_names.txt` (`478` names: `73.6%` 2–3 words, top words `ko=288, a=54, kote=46, mata=25`) and `female_names.txt` (`57` names: `71.9%` 2–3 words, top words `renga=17, a=16, pua=12, ko=10`).

## 9. Full 26-Object CEIPP Corpus, Rapa Nui Lexicon, Kieviet (2017) & Exhaustive Falsification Battery
- **Sources Acquired Directly:** Full 26-object CEIPP transliterations (`A`–`Z`, `10,800` blocks, `14,361` atoms, `kohaumotu.org`), `kohaumotu` Rapa Nui Dictionary (`1,758` headwords), Kieviet (2017) *A Grammar of Rapa Nui* (`665` pp., Zenodo `235525`), Walworth (2018) *Polynesian Segmented Data* (`252` Rapa Nui cognates across `31` doculects), `rochal/rongorongo`, `rongorongo-lab`, Pozdniakov (2016), Horley (2009), Fluxus GLA10.
- **Scripts:** `ceipp_26_substitution_miner.py`, `rapanui_lexicon_decipherment_audit.py`, `decipherment_deep_probes.py`, `phonetic_constraint_solver.py`, `propagate_10_62_audit.py`, `multisyllable_and_chants_audit.py`, `exhaustive_decipherment_battery.py`, `pan_corpus_parallel_atlas.py`, `lunar_passages_alignment.py`, `formulas_and_abab_solver.py`, `pozdniakov_feature_reduction_audit.py`, `final_deep_audit_pozdniakov_horley_rochal.py`.
- **Key Verified Findings:**
  - **Mixed logosyllabic / morphosyllabic proof:** `DEDUP` blocks average **`1.33` atoms/block** (`70.9%` 1-sign, `25.6%` 2-sign) vs. **`1.87` sylls/word** in Rapa Nui chants (`n=4,951`) and **`2.97` sylls/word** in dictionary headwords (`n=1,758`). Collapsing `17` verified multi-frame allograph classes leaves **`86` signs (80% cov) / `159` signs (90% cov)** vs. Rapa Nui's `55` open syllables. Independently corroborated by `rongorongo-lab` annealing failure at `120×` unicity (`48/48` recovered on syllabic Rapa Nui control vs. unconverged on Rongorongo).
  - **Exhaustive phonetic-cluster permutation nulls (Falsified):** Due to Rapa Nui's dense 55-syllable CV inventory (`555` 2-syllable words = `18.3%` density), both `S(10)=S(62)` propagation (`real_mean=9.462` vs. `null=8.677`, `emp_p=0.1010`, `max p=1.0000`) and the 6-anchor linked `(1, 6=64, 4, 2, 3)` solver (`10,086` distinct-syllable tuples; `real_mean=6.897` vs. `null=6.821`, `emp_p=0.5310`, `max p=1.0000`) fail optimization-matched `1,000×` permutation nulls. Internal statistical solvers alone cannot lock phonetic values without an external bilingual/phonetic anchor.
  - **Unified `X.76 — [Title/Pred] — X` & `200 = 62.73`:** `19` exact sandwich chains across `G` (`8`), `I` (`9`), and `T` (`2`), directly confirming **`200 = 62.73`** on `Gv06` (`280.76-200-280`, `730.76-200-730`, `517.76-200-517`, `222.76-62.73-222`), Davletshin (2012)'s `530`, `20.10`, and `10.79` titles inside the identical slot on `I`, and a shared `-79` title suffix (`10.79` on `Ia04`, `530-79` on `Ta08`). Against Kieviet (2017) (§3.3.1–3.3.2, pp. 42, 123–124: strictly prepositional proper nouns `a`/`ko`, no nominal case suffixes), `76` (`79.5%–84.4%` right-attached, `10/13 = 76.9%` stanza-first-block on `I`, `0×` on 11 other fragments) functions as a post-posed personal-name/lineage determinative or bound patronymic logogram.
  - **Pan-island formulas & new equations:**
    - Canonical 16-sign opening (`C, H, P, E`): `[1/200/1-200] - 9-755-50-10 - [5-37-45] - 1 - [208.69/207.69/577/561] - 700 - [280/290] - 1-7`, proving **`208.69 = 207.69 = 577 = 561`** and `280 = 290`.
    - 7-tablet ritual formula (`B, E, G, H, K, M, R`, incl. fragment `M`): `[27-77-34] - 4-522-700-600/400-59 - [4-64/6-132]`, proving **`6 = 64`** and **`405 = 605`** (`Gr02` vs. `Kr03`).
    - Fragment `V` (`Va01`) shares `200.200.11 - 2` with `A` and `G`; `O` shares `4-6-6-700` with `R`; `T` shares `90-76-70`, `76-10-44`, `76-73-6` with `I`.
  - **Register & calendar findings:** Chant tablets `A/B/C` match Rapa Nui chant `ABAB` reduplication (`1.32%–2.04%` vs. `2.40%`), while `I` drops 8× (`0.26%`). `61.X.61`, `6.X.6`, and `3.X.3` are productive symmetric graphic frames, whereas frozen `71.65.71` (`E, I`) is the sole clean lexical `ABA` candidate. Mamari's `378` is exclusive to `Ca07–Ca08` (`6/6`), while **`375`** recurs in the identical pre-crescent slot on **`H Hv10`** (`375-41-41-40-40`) and **`390` + `670` + `41` + `74` + `40`** recur on **`A Ab06–Ab07`**.

  - **Pozdniakov (2016) distinctive-feature reduction & `380` list cadence (`pozdniakov_feature_reduction_audit.py`):** Collapsing `200/300` (human frontal/profile) and `400/600` (bird frontal/profile) plus decomposing units-digit hand/appendage features (`1–7`) reduces the deduplicated 26-object inventory from `605` to `410` signs, cutting **80% coverage from `100` → `54` core signs** (matching Pozdniakov-Pozdniakov 2007's `52`-sign syllabic core and Rapa Nui's `55` open syllables) and **90% coverage from `177` → `91`**, while raising mean atoms/block from `1.33` → `1.45`. Across `G, K, E, C, N`, `380`-headed list items average `3.24–6.43` blocks (`mode = 3–4` blocks on `G, K, E`), matching short-cadence list/triad recitations.

  - **54-sign Pozdniakov information-theoretic paradox & `rochal` cross-check (`final_deep_audit_pozdniakov_horley_rochal.py`):** On chant tablets (`N=7,559` tokens), the 54-sign Pozdniakov-decomposed stream matches the 9,237-syllable Rapa Nui chant stream in bigram mutual information (`I = 0.6393` vs. `0.6339` bits, `Δ = 0.005` bits; `H(X)=5.1824`, `H(Xt|Xt-1)=4.5431` vs. `4.9784` / `4.3445`) and top-50 Zipf shape (`JSD = 0.0159` bits, `L1 = 0.196`), yet remains sharply falsified on rank-paired positional structure (`top-15 JSD = 0.2094` bits, `L1 = 0.8629`: `200` `71%` initial/`5%` final vs. `i` `49%` final; `6` `59%` final vs. `e` `59%` standalone; `2` `69%` standalone vs. `u` `0%` standalone). Cross-checks against `rochal/rongorongo` confirm attached components sit `8.3×` closer to Rapa Nui particles (`0.30`) than content words (`2.48`), while `I` segments at `76` (`median 3`, `56%` exact 3-block) mirror Thomson's *Atua Matariri* creation chant (`median 3`, `72%` exact 3-word).

## 10. Remaining Acquisition Queue
- **Wieczorek (2025):** *Waka Kuaka | JPS* 134(3):343–392 (`10.15286/jps.134.3.343-392`), live URL `https://thepolynesiansociety.org/index.php/JPS/article/view/791` (subscriber-only; 10 high-confidence decipherments). `scripts/wieczorek_2025_benchmark.py` is ready once obtained via ILL or author request.
