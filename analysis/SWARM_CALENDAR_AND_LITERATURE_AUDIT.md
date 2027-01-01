# Calendar & New 2024–2026 Literature Audit

**Worker:** `calendar-deep-dive` (Round 2 Swarm)
**Script:** [audit_mamari_multi_transcriptions.py](file:///Users/denniscrowley/.gemini/antigravity/scratch/rongorongo/scripts/audit_mamari_multi_transcriptions.py) (pure Python stdlib, reproducible)
**Data Output:** [SWARM_CALENDAR_AND_LITERATURE_AUDIT.csv](file:///Users/denniscrowley/.gemini/antigravity/scratch/rongorongo/data/SWARM_CALENDAR_AND_LITERATURE_AUDIT.csv) (240 rows) & [SWARM_CALENDAR_AND_LITERATURE_AUDIT.json](file:///Users/denniscrowley/.gemini/antigravity/scratch/rongorongo/data/SWARM_CALENDAR_AND_LITERATURE_AUDIT.json)

---

## 1. PDF Extraction Integrity Report

All 7 assigned PDFs were extracted page-by-page using native macOS `PDFKit` (Swift). Every statistic, quote, and claim below is strictly drawn from successfully extracted text (images/figures such as Horley 2011 Fig. 3 and Berthin & Schoch 2024 Fig. 12 are flagged as image-only where applicable).

| PDF | Pages | Chars Extracted | Venue & Status | Tier |
|-----|------:|----------------:|----------------|------|
| `valerio_tamburini_corazza_2026_plosone_e0353287.pdf` | 18 | 58,782 | *PLOS ONE* 21(7):e0353287 (July 29, 2026; CC BY 4.0) | Tier A (OA) |
| `horley_2011_lunar_calendar_s2.pdf` | 23 | 73,921 | *Journal de la Société des Océanistes* 132:17–38 (2011) | Tier A (OA) |
| `berthin_schoch_2024_gla12.pdf` | 36 | 78,386 | *Grapholinguistics and Its Applications* Vol. 12:597–632 (pub. 2026) | Tier B |
| `schoch_melka_2019_rangitoki_aas.pdf` | 41 | 102,955 | *Asian and African Studies* 28(2):113–148, 413–417 (2019) | Tier B |
| `schoch_melka_2020_rangitoki_aas.pdf` | 24 | 42,499 | *Asian and African Studies* 29(1):26–41, 113–118 (2020) | Tier B |
| `melka_schoch_2021_lutz_terasaki_aas.pdf` | 41 | 102,435 | *Asian and African Studies* 30(1):137–172, 249–253 (2021) | Tier B |
| `benseddik_2026_osf__Manuscript_anonymous__3_.pdf` | 18 | 42,206 | OSF preprint `wdh5m` (anonymous; Claude-assisted, disclosed) | Tier C (Preprint) |

---

## 2. Forensic Multi-Transcription Audit of Mamari `Ca06–Ca09`

We compared Mamari lines `Ca06–Ca09` line-by-line across **all 6 available digital files** (representing 4 distinct upstream pipelines plus 2 derived outputs) against `phspaelti_C_xml` as reference:

1. `phspaelti_C_xml`: `/Users/denniscrowley/.gemini/antigravity/scratch/rr_external/phspaelti_RR-corpus/C.xml`
2. `kohaumotu_corpus_xml`: `KubaFracek.../data/external/rongorongo/kohaumotu_corpus.xml` (image-strip boundary empty `<ceipp />` tags at `glyph-num` `00`/`99` excluded)
3. `kubafracek_unified`: `KubaFracek.../data/processed/rongorongo_unified.json` (`CEIPP_XML`)
4. `rongorongo_top_json`: `KubaFracek.../data/external/rongorongo/rongorongo_top_corpus.json` (`rongorongo.top`)
5. `rongopy_C_csv`: `/Users/denniscrowley/.gemini/antigravity/scratch/rongopy/ga_lstm/tablets/raw/C.csv`
6. `rochal_calendar_seq`: `rochal_rongorongo/out/calendar_sequence.csv`

### Line-by-line Counts & Calendar Rules (A / B / C)

| Source | Ca06 atoms (no `_`) / units / `040` | Ca07 atoms (no `_`) / units / `040` | Ca08 atoms (no `_`) / units / `040` | Ca09 atoms (no `_`) / units / `040` | Markers | Rule A (crescents) | Rule B (all units) | Rule C (excl. `600`) |
|---|---:|---:|---:|---:|---:|---|---|---|
| `phspaelti_C_xml` | 41 (40) / 30 / 2 | 46 (43) / 33 / 13 | 40 (40) / 30 / 11 | 33 (33) / 27 / 2 | **8** | `[2,6,3,2,5,3,5]` (**26+2**) | `[3,6,4,4,5,3,6]` (**31**) | `[3,6,4,4,5,3,5]` (**30**) |
| `kohaumotu_corpus_xml` | 40 (40) / 29 / 2 | 43 (43) / 32 / 13 | 40 (40) / 30 / 11 | 32 (32) / 27 / 2 | **8** | `[2,6,3,2,5,3,5]` (**26+2**) | `[3,6,4,4,5,3,6]` (**31**) | `[3,6,4,4,5,3,5]` (**30**) |
| `kubafracek_unified` | 40 (40) / 29 / 2 | **42 (42)** / 32 / 13 | 40 (40) / 30 / 11 | 32 (32) / 27 / 2 | **8** | `[2,6,3,2,5,3,5]` (**26+2**) | `[3,6,4,4,5,3,6]` (**31**) | `[3,6,4,4,5,3,5]` (**30**) |
| `rongorongo_top_json` | 40 (40) / 30 / 2 | 43 (43) / 33 / 13 | 40 (40) / 30 / 11 | **30 (30)** / 27 / 2 | 6* | `[6,2,1,4,7]` (20+2)* | `[6,3,3,4,13]` (29)* | `[6,3,3,4,13]` (29)* |
| **`rongopy_C_csv`** | 40 (40) / 29 / 2 | 43 (43) / 32 / 13 | **35 (35) / 26 / 8** | 32 (32) / 27 / 2 | **7** | **`[2,6,3,2,5,5]` (23+2)** | **`[3,6,4,4,9,6]` (32)** | **`[3,6,4,4,9,5]` (31)** |
| `rochal_calendar_seq` | 40 (40) / 29 / 2 | 43 (43) / 32 / 13 | 40 (40) / 30 / 11 | 32 (32) / 27 / 2 | **8** | `[2,6,3,2,5,3,5]` (**26+2**) | `[3,6,4,4,5,3,6]` (**31**) | `[3,6,4,4,5,3,5]` (**30**) |

*\*`rongorongo_top_json` yields 6 detected markers under the standard `390.041` rule strictly because of an off-by-one `<link>` shift bug (below) that breaks `390.041-378` into `390` + `041.378`.*

### Complete Catalog of Every Structural Glyph Discrepancy (Non-Placeholder)

Every single non-placeholder base-code, insertion/deletion, and systemic bug across all 5 sources compared to `phspaelti_C_xml` is listed below (full 240-row table including all modifier/variant and ligature-boundary diffs is in [SWARM_CALENDAR_AND_LITERATURE_AUDIT.csv](file:///Users/denniscrowley/.gemini/antigravity/scratch/rongorongo/data/SWARM_CALENDAR_AND_LITERATURE_AUDIT.csv)):

| Line | Source | Type | `phspaelti_C_xml` | Source | Impact / Root Cause |
|---|---|---|---|---|---|
| **Ca08** (`Ca08-001`) | **`rongopy_C_csv`** | `MISSING_IN_SOURCE` | **`040 040 040 390 041`** | *(omitted)* | **SEVERE.** `rongopy C.csv` begins `Ca8` directly at `378y-041h-670-8.78.711`, omitting **5 atomic signs / 4 compound units** (3 crescents + Delimiter VI opener `390.041`). Cuts markers 8→7, crescents 26+2→23+2, merges Runs 5+6 (`[5,3]`→`[9]`), inflates Rule C 30→31! |
| **Ca07** (`Ca07-036..037`) | `kohaumotu`, `rongopy`, `rochal` | Order swap | `390:600.041` (vert. stack `:` in phspaelti) | `600.390.041` | Order of `600` bird vs `390` in Delimiter Group V (`kohaumotu` encodes `<ceipp>600.390</ceipp>` + `.041`). Same atomic set; zero effect on Rule A/B/C counts. |
| **Ca07** (`Ca07-036`) | **`kubafracek_unified`** | `MISSING_IN_SOURCE` | `390` (in `390:600.041`) | *(omitted)* | Parser drop: `kubafracek_unified` reduces Delimiter V opener to `600.041`. |
| **Ca09** (`Ca09-018`) | All 5 other sources | `MISSING_IN_SOURCE` | `003` (in `003.299`) | *(omitted)* | Outside the calendar (after `520-70`). `phspaelti_C_xml` has an extra `003.` fused before `299`; all other 5 sources agree on standalone `299`. |
| **Ca09** (`Ca09-032`) | **`rongorongo_top_json`** | `MISSING_IN_SOURCE` | `200.200.205` | `200` (truncated) | Drops the last 2 atomic glyphs (`200`, `205`) at end of `Ca09` (outside calendar). |
| **Ca06–Ca09** | **`rongorongo_top_json`** | **Systemic `LIGATURE_BOUNDARY`** (59 diffs) | e.g. `001.006-005`, `008.078.711-040`, `390.041-378` | e.g. `001-006.005`, `008-078-711.040`, `390-041.378` | **SEVERE PIPELINE BUG.** Every single `.` ligature boundary is shifted right by 1 position — classic off-by-one `<link>` parser bug treating CEIPP's *trailing* `<link>` as a *leading* link! |
| **Ca06–Ca09** | `kubafracek_unified` | `MODIFIER_OR_VARIANT` (24 diffs) | Preserves `y`, `h`, `f`, `V`, `a`, `?` | Strips modifiers | Loses paleographically critical `041h` (Groups IV & VI) and `711` vs `670y` details. |
| **Ca06–Ca07** | `phspaelti_C_xml` | Placeholders (`_`) | `Ca06-041` (`_`), `Ca07-001..002` (`_ _`), `Ca07-011` (`_`) | Dropped (all 5) | Corresponds to edge/damaged positions; cf. Horley (2011:23) confirming Fischer (1997:418)'s edge glyph `v631By.78` on the edge starting `Ca7` completing Delimiter Group II! |

**Actionable warning for future analyses:** Do **NOT** use `rongopy C.csv` for Mamari calendar line-boundary work (`Ca8` truncation) and do **NOT** use `rongorongo_top_corpus.json` for ligature-boundary statistics (`59` shifted boundaries on `Ca06–Ca09` alone — likely affects the entire corpus!). Use `phspaelti_RR-corpus` or `kohaumotu_corpus.xml` (stripping `00`/`99` image-strip empty tags).

### Cross-Check Against Horley (2011, *JSO* 132:17–38)
Horley (2011) examines the original Mamari tablet (Galerie Louise Leiris, Paris, 2008) and Rapa Nui petroglyph panel `31-44` near Ahu Ra'ai (note: Fig. 3 drawing is image-only in the PDF; text findings extracted cleanly):
- **30-night count & `520-70` boundary:** Calendar consists of 30 nights with 8 delimiter groups `I–VIII`, ending at the two crescents in `Ca9` (`29, 30`). Rejects Rjabchikov (1989) & Berthin (2006) inclusion of `520-70` because `520-70` enters parallel passages across `Ca9`, `Cb14`, and `Bv2` (p. 22).
- **Edge glyph (`Ca7`):** Confirms Fischer (1997:418)'s `v631By.78` carved on the tablet edge starting `Ca7`, completing omitted delimiter group `II` (p. 23).
- **Superscript crescents `41h` are scribal corrections, NOT apogee markers:** In Groups `IV` and `VI`, `41h` was squeezed into narrow spaces between existing signs; in Group `V` between them, an abandoned hairline contour of bird `670` was discarded and re-carved nearby to make room for a full-size `41`. Thus three consecutive delimiters (`IV–VI`) had omitted crescents re-inserted (p. 23) — undermining Guy (1990)'s intercalary/apogee-diameter reading and Englert's 28-night "basic month" (likely an accidental omission of *Hotu*, pp. 19, 24).
- **Waxing/waning fish `711` vs `711x`:** Reaffirms Guy (1990:140–141) — upward `711` precedes full moon `152` (*Motohi*), downward `711x` follows it (pp. 22–23, 29), and links the two halves to dusk vs dawn twilight observation (pp. 28–29).
- **Thomson (1891) critique:** *USS Mohican* stayed only Dec 18–31, 1886, yet Thomson's list starts Nov 27 and ends "Etc." on Dec 26 — unlikely to be a day-by-day log (pp. 18–19).
- **Esteban Atan (1936) manuscript:** Shuffled names (invented `Popo` ×4, `Hiro` ×7), yet still remembered **30 nights** (pp. 19–20); Juan Haoa confirms alternating 29/30-day months (*Maro*, *Anakena* = 29; *Hora iti* = 30).

---

## 3. Valério, Tamburini & Corazza (2026 *PLOS ONE*): Reconciliation with `rochal` Rule C & `Frostbyrne`

### Exact Findings from Valério, Tamburini & Corazza (2026, *PLOS ONE* 21(7):e0353287)
- **Dataset:** 48 East Polynesian 'nights of the moon' lists across 11 archipelagos/islands (NZ Māori `n=10`, Moriori `n=1`, Hawai'i `n=2`, Mangareva `n=1`, Marquesas `n=8`, Raivavae/Austral `n=1`, Rapa Nui `n=4`, S. Cook `n=5`, N. Cook `n=3`, Tahiti `n=4`, Tuamotu `n=9`; Zenodo `20702913`, CC BY 4.0).
- **Method:** Normalized Generalized Edit Distance (`w_D=w_I=1, w_S=2`) with permutation-minimized compound forms, matched via Linear Sum Assignment (`Lex`), combined with rotation-minimized normalized Lee Distance (`Struct`) into metric `Dist = Lex + (1 − Lex) * Struct`; NeighborNet + Neighbor-Joining + MAD rooting + Waddell & Azad residual resampling.
- **Tree-likeness:** Average **delta score = 0.2544** (lower than the Indo-European and Austronesian datasets reported in Gray et al. 2010), indicating low overall conflict outside historically interacting central archipelagos (Society, Austral, S. Cook, Tuamotu; plus Tongareva–Rarotonga 1864–1929 contact).
- **Primary two-way phylogenetic split:**
  - **Branch 1 (`Distal`, n=13 in our parsed dataset):** Rapa Nui (`RPN1–4`), Mangareva (`MGV`), Marquesas (`MRQ1–8`).
  - **Branch 2 (`Proximal`, n=35):** Aotearoa/NZ (`MAO`), Moriori (`MORI`), Hawai'i (`HAW`), N. & S. Cook, Austral (`AUSTR_RAI`), Tahiti (`TAH`), Tuamotu (`TUA`).
  - **Diagnostic lexical-structural verification (independently computed on Zenodo/Frostbyrne JSON):**
    - `*Tamatea`: **0/13** in Branch 1 vs **31/35** in Branch 2 (paper notes only Hawai'i lacks it within Branch 2; check `HAW1a/b` + any variant).
    - `*Raakau`: **11/13** in Branch 1 have a **single** *Raakau* night vs **34/35** in Branch 2 have **≥2** *Raakau* nights forming a series.
- **Linguistic implication:** Mirrors Wilson (2021)'s **Distal vs Proximal** subgrouping (not traditional Tahitic vs Marquesic or Walworth's Rapanui-first split), though within Proximal the calendar tree separates Māori/Moriori earlier than Wilson's Northern/Southern split.
- **Corrupted/reconstructed lists placed accurately:** `RPN4` (Esteban Atan 1936), `TUA1` (highest delta score `0.317640`), and `RARO3` correctly cluster with their archipelagos on long branches.
- **Rapa Nui delta scores (Table 2):** `RPN1=0.237830`, `RPN2=0.246460`, `RPN3=0.242550`, `RPN4=0.248860`.

### Exact Reconciliation of `rochal` Rule C (`14/17`) vs `Frostbyrne` (`31.5/48`)

Running **both** rules independently across all 48 calendars in `Frostbyrne/data/lunar_calendars.json` completely resolves the apparent contradiction:

| Test | Definition | Result on 48 Calendars | Verdict |
|---|---|---|---|
| **Rule C `>=4`-night series framing (`rochal` test)** | Does *some* cyclic offset of Mamari Rule C `[3,6,4,4,5,3,5]` frame **every** `>=4`-night same-root run strictly at both ends without splitting any run? | **14 / 17 calendars with `>=4`-night runs PASS!** (`HAW1a/b`, `MAO1/2/3/4/5/8/AWA/WAI`, `MORI`, `NCOOK_MANI`, **`RPN1` [offset=27]**, **`RPN2` [offset=1]**). Failures: **`MGV`**, **`RPN3`**, **`RPN4`**. | **Reconciled exact 14/17!** |
| **Random 7-cut framing p-value (our 10,000x MC)** | Probability that 7 random cuts strictly frame all `>=4`-night runs of that list | `RPN1` (`n=29`, `ko#kore` 2–7 & 16–20): **`p=0.0004`**; `RPN2` (`n=30`, `ko#kore` 5–10 & 19–23): **`p=0.0003`**; (`RPN3`/`RPN4`: fail Rule C at every offset). | Very specific to `[6,5]`-spaced lists — *not* unique to RPN (`12` other lists also pass!) |
| **`kore`/`ʔole`-only `>=4`-night runs** | Restricting specifically to `*Korekore`/`*ʔOle` runs of length `>=4` | **7** calendars (`HAW1a/b`, `MGV`, `RPN1–4`): **5/7** unsplit-contained (`HAW1a/b`, `MGV`, `RPN1`, `RPN2`; `RPN3` & `RPN4` fail) and **4/7** unsplit + strictly framed at both ends (`HAW1a/b`, `RPN1`, `RPN2`; `MGV`, `RPN3`, `RPN4` fail). *(Note: `RPN4`'s 7-night `ko#kore` places cuts at both ends at `offset=4` only while splitting its interior.)* | Note: `>=4`-night *generic* runs = **17** (`14/17` pass) |
| **`Frostbyrne` all-group-edge rank test** | Max overlap across all cyclic offsets with **all** `>=2`-night group edges (including 2-night pairs like *Rongo/Rongo Tane*) | Rule C: RPN ranks **20, 21, 38, 47 of 48** (mean **31.5**, `p=0.85`; only 1 list `p<0.05`: `NCOOK_MANI`). Rule A: mean **30.75** (`p=0.82`). Planted RPN2 control: rank **~5.35** (jitter=0) → **~22.6** (jitter=2). | **No excess agreement on *non-Kokore* minor edges** |

**Bottom-line reconciliation:**
`rochal` and `Frostbyrne` do **not** contradict each other — they test different null hypotheses!
- **For `RPN1` and `RPN2` (Métraux 1940), Rule C `[3,6,4,4,5,3,5]` strictly frames both *Kokore* stretches (`6` and `5`) at a single offset** (`RPN2` offset=1; `RPN1` offset=27), **matching 14 of 17** East Polynesian calendars that have any `>=4`-night run (and 10 of them — including `RPN2`, `MORI`, and 8 Māori lists — avoid splitting at offset `1`!).
- **However**, `RPN3` and `RPN4` (Atan 1936) and `MGV` (the only other Branch 1 list with `>=4`-night runs!) fail Rule C, and once Frostbyrne evaluates **all** name-group boundaries (including short 2-night pairs) across the calibrated 48-calendar panel, Rapa Nui does **not** outrank Proximal calendars (mean rank 31.5/48, `p=0.85`). Thus, Mamari's **astronomical 30-night structure and *Kokore* 6+5 framing** remain plausible for `RPN1`/`RPN2`, while **close boundary alignment across the full month** is unconfirmed.

---

## 4. Paleography, Provenance & Antiquity Audit (2019–2026)

### A. Berthin & Schoch (2024, *GLA* 12:597–632, pub. 2026) — Antiquity & Timeframe
- **Important authorship caveat (p. 628):** Explicit *"Note on Authorship"* states the paper is **primarily Gordon G. Berthin (GGB)**; Robert M. Schoch (RMS) explicitly distances himself from several speculative proposals (e.g., Madrid Fish as rongorongo, some pre-1770 readings).
- **14C Classical Window:** Summarizes 6 radiocarbon-dated artifacts (Ferrara et al. 2024 for `A, B, C, D`; Wieczorek et al. 2023 for `O, Q`). Excludes **Échancrée (`D`, `1476 CE`)** from inscription dating because it is non-native *Podocarpus* (potential driftwood/reused old wood; pp. 616). Multi-peak calibration curves are filtered by selecting the youngest significant peak prior to museum collection (note: *caveat* — this is an interpretive heuristic, not a Bayesian deposition model!).
- **Regression Model (Table 5, p. 623; 17 tablets ≥85 glyphs):** Combines 3 physical attributes (Spaelti condition, GGB handling wear, native vs foreign wood) + 3 paleographic attributes (Wieczorek 2011 older/newer scores, `RR76` presence, `RR28/RR29` family count 0–4, with `+0.5` bonus for short `O` and `Y`). Reports **R = 0.94** across the **n = 5** non-D 14C anchors (tiny sample size — high overfitting risk!).
  - **Best predictor:** `RR28/RR29` presence (Top-8 / Bottom-8 ratio **5.8**); **weakest:** Wood Species (ratio **1.0**).
  - **Notable outlier:** London tablet **`K`** scores oldest (**1806**), contradicting Barthel/Fischer/Wieczorek's late *Verfallszeit* classification — GGB notes a mediocre lexicon could look either early or degenerate (fn. 6, p. 621).
  - **Relative copy order agreement:** Model outputs `Q (1828) < P (1836) < H (1848)` and `K (1806) < G (1829)`, matching Horley (2021)'s editing direction (`P/Q → H`).
- **Pre-1770 / early evidence (treat cautiously):** Pukao 36 at Ahu Akahanga (`RR680`, `RR600`, `RR385Vy`), 1770 Spanish treaty signatures (line 2: 4 symmetrical marks; line 3: `RR400`), Agüera's 1770 numbers table, palm glyph `RR67` (pre-extinction ~1600s–1700s), *hare paenga* glyphs (`RR27x`, `RR25`, `RR22`), Kotzebue Hair Amulet (1816, `RR24.RR400`), HMS *Topaze* fragment (1868, 3 glyphs). Concludes surviving tablets mostly flourish **~1800–1860**.
- **Strengths / Caveats:** Useful synthesis of 14C + paleography + `RR28/RR29` marker; however `n=5` linear regression (`R=0.94`) with ad hoc bonuses (`+0.5`) and selective peak picking should **not** be treated as precision calendar dating.

### B. Schoch & Melka (2019 *AAS* 28(2):113–148; 2020 *AAS* 29(1):26–41) — *Raŋitoki* Bark-Cloth Fragment
- **Artifact:** Off-white bark-cloth (*mahute*, *Broussonetia papyrifera*), **15.5 × 4.5 cm**, red-pigment painted sequence (tentatively **`50 - 95h - 600 - 46.76 - 700 - V76 - 7? - 200 - 87/88?/127?`**, revised in 2020 to consider `26x?` for `7?` and `V95x?` for final sign).
- **Provenance & Scientific Limits:** Acquired Nov 2018 via dealer from an anonymous Zurich family claiming descent from seaman Albrecht Van Houten (March 1869); stored in an **"undisclosed secure institutional location"** (2019:117) / anonymous owner (2020:34). **Neither Van Houten nor his ship could be located in historical shipping records** (2019:119). **NO destructive 14C dating, ink chemistry, or fiber testing was permitted** by the owner (2020:34).
- **2020 Watchcase Note Update:** Two competing readings of the German note (*überulicht* vs *überreicht* — *"Offered / given to me as a present — March, 1869"*); visual photo inspection argues for an "old nib pen" rather than a ball-point pen.
- **2020 Forgery Section:** Useful comparisons flagging Mazière's tablet, Wenger & Duflon's scratched/torched board, a 1941/42 auction piece, and MAPSE pumice stone `17-00-00244` as modern/spurious.
- **Audit Verdict:** Plausible and carefully documented, **but unverified** — lacks independent provenance, public museum access, 14C, and chemical pigment analysis. Should **not** be added to our statistical benchmark corpus until independently dated and imaged.

### C. Melka & Schoch (2021 *AAS* 30(1):137–172) — *Lutz–Terasaki* Fragment (Part I)
- **Artifact:** Tiny cut hardwood piece (**3.7 × 3.4 × 2.5 cm**), sawn from a larger object, modern wood putty repair on verso, bearing **a single bird/human-like glyph** compared to `664`/`674` (closest visual match: **`Gv4`**, Small Santiago verso line 4).
- **Provenance & Scientific Limits:** **Unknown pre-1970s history** (first surfaced at a Basel tribal arts fair, early 1970s; Lutz family, then George Terasaki; now undisclosed location). **NO botanical wood ID** (visually guessed as *mako'i* / *Thespesia populnea* without sectioning, p. 158) and **NO radiocarbon dating**. Authenticity argument rests on subjective patina inspection covering the engraved lines (contra Sydney *rei miro* 1882 scratches).
- **Audit Verdict:** **Single glyph with zero pre-1970s provenance and no lab testing.** Useful only as comparative iconography (`664`/`670`/`Gv4`), **zero** evidentiary weight for linguistic or structural corpus modeling.

---

## 5. Skeptical Audit of Benseddik (2026, OSF `wdh5m`, Tier C Preprint)

**Important correction of expectations:** Benseddik (2026, *"Testing the Untestable: Auditing Two Recent Decipherment Claims for the Rongorongo Script and the Phaistos Disc"*, `DOI:10.17605/OSF.IO/WDH5M`) is **NOT** a decipherment claim — it is a **methodological rebuttal/audit preprint** examining Erik Kiley (2025, academia.edu self-published Rongorongo syllabary) and Phaistos Disc claims (Owens & Coleman 2014/2018; 2025 academia.edu "Symbiotic AI" report).

- **Transparency & AI disclosure:** Fully anonymous preprint; explicitly discloses that **Claude (Anthropic)** drafted all prose, wrote all Python analysis code, and verified references (Aug 27–29, 2026; p. 18).
- **Solid findings (verified):**
  1. Exposes Kiley (2025)'s cherry-picked 120-token sample: Kiley claims Barthel `041` (*te*) is the "most common glyph," yet on `rongopy` (13 tablets, 11,739 base-code tokens, 568 types) **`041` occurs 52 times (0.44%), ranking 60th/568** (top is `001` with 732).
  2. Exposes Barthel catalogue-number frequency bias (**Spearman `ρ = −0.396, p = 9.9 × 10⁻²³`**) — low catalog numbers systematically hold higher-frequency signs, creating an illusion when syllabaries assign CV rows sequentially to codes `001–040+`.
  3. Sound **6-step statistical audit checklist** (Independent Reconstruction, Reproducibility, Null Specification, Power, Discrimination, Analytical Selection).
  4. Good Phaistos Disc power analysis (`N=241`, `df=44`: only **8.5%** power for Cohen's `w=0.1`, 63.3% for `w=0.3`, 99.7% for `w=0.5`).
- **Methodological caveats we flag (why it remains Tier C):**
  1. **No `K/P/Q` deduplication** — pools all 13 `rongopy` tablets (`11,739` tokens) instead of `DEDUP_10` (and inherits `rongopy C.csv`'s `Ca8` omission, though negligible on global rank).
  2. **Approximate Zipf null mismatch** — simulates `N=12,000` tokens on `120` uniform symbols (`r²=0.803±0.040`), explicitly conceding in Appendix A.3/A.6 that Kiley never disclosed his vocabulary size; *also*, OLS log-log `r²=0.98` is still ~4.4 SD above `0.803` — the real flaw with Kiley's Zipf test is *not* that uniform noise hits `0.98`, it's that **random Zipfian/non-linguistic processes** hit `0.98` easily (and `r²` fails to discriminate languages from non-linguistic codes).
  3. **Un-peer-reviewed preprint** (no independent human reviewer yet) — cite only as a secondary methodological audit alongside Sproat (2003, 2010), never as primary data.
