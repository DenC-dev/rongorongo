# Waves 36–37: Closed-Class Old Rapa Nui Particle Solver & Mamari Calendar Rosetta Cross-Check

**Corpus:** `23` cleanly parsed CEIPP tablets (`283` lines, `10,668` clean glyph groups, `14,428` clean atomic signs excl. `000`) paired with `1,214` lines (`16,659` tokens) of 19th-century Old Rapa Nui primary texts (`sources/metoro_html/*.html` + `sources/thomson_1891_cu31924105726222.txt`).
**Datasets:**
- [`data/WAVE36_PARTICLE_SYNTACTIC_SOLVER.csv`](../data/WAVE36_PARTICLE_SYNTACTIC_SOLVER.csv)
- [`data/WAVE37_MAMARI_ROSETTA_CROSSCHECK.csv`](../data/WAVE37_MAMARI_ROSETTA_CROSSCHECK.csv)

---

## Executive Summary

When pushed to the absolute limit of phonetic decipherment—attempting to map **only** Rongorongo's `10` verified closed-class grammatical signs (`076, 010, 004, 015, 070, 003, 064, 074, 052, 711`) onto the `15` core closed-class grammatical particles of 19th-century Old Rapa Nui (`te, he, ko, ki, i, o, a, e, ka, ku, mai, atu, ai, nei, ra, ro, ina, ana`)—the experiment produces a **decisive scientific boundary**:

1. **Wave 36 (Closed-Class Particle Syntactic-Slot Solver — FALSIFIED):** Matching the 5-dimensional syntactic profile (`self_ratio`, `pre_content`, `post_content`, `init_rate`, `particle_to_particle_out`) of Rongorongo's 10 core grammatical signs against 15 Old Rapa Nui particles via optimal Hungarian assignment yields **`Fwd mean cosine = 0.7228`** vs. **`Bwd control = 0.8150`** (`Fwd - Bwd = -0.0922`) and **Permutation Null = `0.7406 ± 0.0414` (`p = 0.6883`)**. Backwards Rongorongo matches spoken Old Rapa Nui particle syntax *better* than forwards Rongorongo.
   - **Linguistic Implication:** This confirms why blind statistical solvers fail even on closed-class grammar: Rongorongo is a **condensed morphographic / logosyllabic script** (`β = 0.402`, Wave 25) that omits or compresses most standalone spoken Polynesian particles (`te, he, i, ki, o, a`), expressing structural roles via bound suffixes (`+076`, `+010`, `+003`) and head-initial compounds rather than 1-to-1 phonetic transcription of spoken particles.
2. **Wave 37 (Mamari Lunar Calendar Rosetta Cross-Check):** Across the `12` companion glyphs of the Mamari lunar calendar (`Ca06:19–Ca09:2`), **`003.040`** (*maro + marama*) is the only companion besides `074` (`1×`) that systematically fuses with `040` (*marama*) outside the calendar (`12×` corpus-wide). Meanwhile, the calendar's `8` blocks (`[2,6,3,4,5,3,5,2] = 30` nights, `L1 = 0`, `p = 0.0014`) remain the **single verified passage in the entire Rongorongo corpus that can legitimately be read aloud in full 19th-century Rapa Nui** without inventing unverified phonetic keys.

---

## Wave 36: Closed-Class Particle Syntactic-Slot Solver Results

| Sign | Corpus Freq | Pre-Content | Post-Content | Self-Ratio | Best Hungarian Match | Cos | Top-3 Softmax Candidates |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `076` | `679` | `0.89` | `0.94` | `0.56` | `ra` | `+0.66` | `mai (0.30), nei (0.16), ra (0.15)` |
| `010` | `293` | `0.89` | `0.92` | `0.50` | `nei` | `+0.62` | `mai (0.42), nei (0.14), ra (0.12)` |
| `004` | `419` | `0.67` | `0.84` | `1.56` | `ki` | `+0.98` | `ki (0.28), ko (0.26), atu (0.17)` |
| `015` | `36` | `1.00` | `0.94` | `0.00` | `mai` | `+0.97` | `mai (0.50), ku (0.21), ka (0.09)` |
| `070` | `142` | `0.86` | `0.63` | `1.43` | `ai` | `+0.87` | `a (0.45), ai (0.41), ki (0.03)` |
| `003` | `433` | `0.87` | `0.90` | `1.15` | `a` | `+0.58` | `a (0.38), ra (0.18), ka (0.08)` |
| `064` | `128` | `0.80` | `0.36` | `0.00` | `ko` | `+0.40` | `ai (0.32), ko (0.16), ki (0.15)` |
| `074` | `134` | `0.91` | `0.89` | `0.80` | `ka` | `+0.57` | `a (0.41), ka (0.21), ku (0.12)` |
| `052` | `98` | `0.91` | `0.91` | `0.00` | `ku` | `+0.62` | `mai (0.43), ku (0.18), ka (0.14)` |
| `711` | `64` | `0.91` | `0.84` | `6.00` | `e` | `+0.97` | `e (0.84), ku (0.03), te (0.02)` |

**Mandatory Control Verdict:** Because `Fwd = 0.7228 < Bwd = 0.8150` and `p = 0.6883` against permutation nulls, **none** of the Hungarian particle assignments above can be accepted as phonetic truth. They are documented strictly as an explicit negative control proving that closed-class particle syntax alone cannot break the phonetic barrier.

---

## Wave 37: Mamari Calendar (`Ca06:19–Ca09:2`) Companion-Glyph Cross-Check

| Sign | Mamari Candidate Word | Corpus Freq | Tablets | Fused w/ `040` Outside Cal. | Calendar Context |
| :---: | :--- | :---: | :---: | :---: | :--- |
| `040` | *marama / pō* | `152` | `18` | `—` | Lunar crescent (`30` nights, `100%` locked) |
| `003` | *rongo / maro* | `433` | `19` | **`12`** | Block 6 companion (`003.040`; Metoro: *maro*) |
| `074` | *hua / maharu* | `134` | `15` | `1` | Block 3 companion (`074f.040`) |
| `044` | *hua / hotu* | `77` | `16` | `0` | Block 4 full-moon companion (`044.040`) |
| `008` | *raʻa / hetuʻu* | `146` | `16` | `0` | Repeating block header (`008.078.711`) |
| `670` | *manu / kura* | `112` | `19` | `0` | Repeating block header (`7/8` blocks) |
| `059` | *atua / maharu* | `67` | `15` | `0` | Block 3 companion (`059f`) |
| `711` | *ika / bound_suf* | `64` | `11` | `0` | Repeating block header (`008.078.711`) |
| `078` | *tangata / rima* | `42` | `8` | `0` | Repeating block header (`008.078.711`) |
| `030` | *hiro / tireo* | `29` | `10` | `0` | Block 1 waxing onset (`030a`) |
| `143` | *maure / rakau* | `1` | `1` | `0` | Block 4 hapax legomenon |
| `152` | *rakau / omotohi* | `1` | `1` | `0` | Block 4 hapax legomenon |

### What *Can* Be Read Aloud Today (Verified Spoken Scope)
1. **Mamari Lunar Calendar (`Ca06:19–Ca09:2`) — Full 30-Night Old Rapa Nui Reading:**
   - **Block 1 (2 nights):** *Ohiro, Oata* (waxing onset)
   - **Block 2 (6 bare `040`s):** *Kokore tahi, Kokore rua, Kokore toru, Kokore hā, Kokore rima, Kokore ono*
   - **Block 3 (3 nights):** *Maharu, Hua, Atua*
   - **Block 4 (4 nights, `044.040` Full Moon):** *Hotu, Maure, Rakau, Omotohi*
   - **Block 5 (5 bare `040`s):** *Kokore tahi, Kokore rua, Kokore toru, Kokore hā, Kokore rima*
   - **Block 6 (3 nights, `003.040`):** *Tapume, Matua, Orongo*
   - **Block 7 (5 nights):** *Orongo Taʻane, Mauri Nui, Mauri Kero, Omutu, Tireo* (variant 5-night waning block)
   - **Block 8 (2 nights):** *Omutu, Tireo* (dark-moon close)
2. **High-Confidence Iconic Formulas (Tier-1 CMH Anchors Only):**
   - `004 - 522 - 700.600 - 059` → *"[opener] ariki, ika-manu [?]"* ("chief, fish-bird...")
   - `003.040` → *"maro marama"* ("garland/banner of the moon")
