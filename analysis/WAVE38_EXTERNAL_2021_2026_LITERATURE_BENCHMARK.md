# Wave 38: External 2021–2026 Literature Acquisition, 3D Tablet D Audit & Phonetic Hypothesis Benchmark

**External Open-Access Papers & Corpora Acquired and Audited:**
1. **Evgeniya Korovina (May 2026, LT4HALA @ LREC 2026, pp. 177–183):** *"A Computational Evaluation of Syllabic Hypotheses for Rongorongo: Evidence from N-gram Analysis"* (`https://aclanthology.org/2026.lt4hala-1.16.pdf`)
2. **Lorenzo Lastilla, Roberta Ravanelli, Miguel Valério & Silvia Ferrara (2021/2022, *Digital Scholarship in the Humanities* 37(2):497–516):** *"Modelling the Rongorongo tablets: A new transcription of the Échancrée tablet and the foundation for decipherment attempts"* (`https://academic.oup.com/dsh/article/37/2/497/6387816`)
3. **Albert Davletshin (2012, *Journal de la Société des Océanistes* 134:95–110):** *"Name in the Kohau Rongorongo script (Easter Island)"* (`https://journals.openedition.org/jso/6658`) + **Davletshin (2022, *JPS* 131(2):185–220)** cross-reading summary
4. **Hector Zenil & Abicumaran Uthamacumaran (Oct 2026, `arXiv:2610.08861v1`):** *"Reconstruction of Geometric and Structural Aspects of Undeciphered Messages by Information-theoretic Methods"* (`https://arxiv.org/html/2610.08861v1`)
5. **Jonas Gregorio de Souza (`github.com/jgregoriods/rongopy`):** Horley-based reduced transliteration & Seq2Seq/GA decipherment benchmark
6. **Silvia Ferrara et al. (Feb 2024, *Scientific Reports* 14:2794):** *"The invention of writing on Rapa Nui (Easter Island). New radiocarbon dates on the Rongorongo script"* (`PMID: 38307972`)

**Dataset:** [`data/WAVE38_EXTERNAL_2021_2026_BENCHMARK.csv`](../data/WAVE38_EXTERNAL_2021_2026_BENCHMARK.csv)

---

## 1. Wave 38A: 3D-Scanned Tablet D (*Échancrée*, Lastilla et al. 2021/2022) vs. CEIPP

Integrating the full 3D structured-light + photogrammetry transcription of Tablet `D` (`Da1–Da8`, `Db1–Db6`) against our CEIPP Tablet `D` encoding demonstrates how much transcription noise modern 3D imaging removes:

| Metric | CEIPP Tablet `D` | 3D-Scanned Tablet `D` (Lastilla et al.) | Delta |
| :--- | :---: | :---: | :---: |
| Transcribed lines | `13` (`Da8` missing) | **`14`** (recovers `Da8`) | `+1` line |
| Clean atomic signs | `240` (`26` damaged `000`) | **`254`** | `+14` signs |
| Sign-frequency cosine | — | **`0.9442`** | `~5.6%` distributional shift |

**Largest Sign-Count Corrections (CEIPP → 3D):** `600` (`11 → 7`), `001` (`9 → 13`), `741` (`3 → 0`), `445` (`0 → 3`), `400` (`0 → 3`), `381` (`1 → 4`), `095` (`5 → 2`), `093` (`3 → 6`), `680` (`2 → 0`), `522` (`4 → 2`).

---

## 2. Wave 38B: Empirical Audit of Davletshin (2012) Structural Title Claims on Staff `I` & Honolulu `T`

Davletshin (2012) proposed that on `076`-delimited lists (`I`, `T`, `Gv`), `076` acts as an initial entry marker (`ko`), followed immediately by optional titles: `TITLE1` (`530` and `021-530`), `TITLE2` (`020-010`), and `TITLE3` (`010-079`). Testing these exact positional predictions on our full CEIPP corpus **strongly confirms the structural slot locking**:

| Sign / Pair | Davletshin Role | Staff `I+T` Count | Immediately After `076` | Within `+2` of `076` | Narrative Count (`A–S`) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| `530` | `TITLE1a` (*man in headdress*) | `29` | **`20` (`69.0%`)** | **`24` (`82.8%`)** | `11` |
| `020` | `TITLE2` head (`020-010`: `18×` Staff vs `9×` Narr) | `23` | **`12` (`52.2%`)** | **`17` (`73.9%`)** | `120` |
| `079` | `TITLE3` tail (`010-079`: `9×` Staff vs `4×` Narr) | `11` | `1` (`9.1%`) | **`10` (`90.9%`)** | `42` |
| `021` | `TITLE1b` (`021-530`: `2×` Staff vs `0×` Narr) | `25` | `8` (`32.0%`) | `15` (`60.0%`) | `66` |

This independently validates Davletshin's structural title-slot discovery and links directly to our Wave 33 CV × Context cluster (`070 ↔ 530` at `CV = 0.821, Ctx = 0.722`; `075 ↔ 530` at `0.791, 0.764`).

---

## 3. Wave 38C: Phonetic Syllable Stress-Test (`Fwd vs. Bwd` + `500×` Permutation Null)

Testing published phonetic syllable keys from Davletshin (2012/2022), Korovina (May 2026, LT4HALA) / `rongopy`, and Horley/Pozdniakov against our 19th-century Old Rapa Nui syllable bigram model (`1,202` lines, `30,373` syllables):

| Hypothesis | Proposed Core Mapping | Pairs (`n`) | Fwd Log2-Prob | Bwd Control | `Fwd - Bwd` | Perm. `p` | Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Davletshin (2012/2022)** | `001=ki, 076=ko, 002=e, 600=ma, 021=a, 200=te` | `2,379` | `-5.3805` | `-5.4115` | `+0.0310` | `0.4132` | **NULL** |
| **Korovina (2026) / `rongopy` Core** | `200=a, 006=i, 004=ka, 001=e, 010=ko` | `1,864` | `-5.0446` | `-5.0470` | `+0.0024` | `0.3812` | **NULL** |
| **Korovina (2026) / `rongopy` Alt** | `200=i, 006=te, 004=i, 001=a, 010=e` | `1,864` | `-4.8272` | `-4.7982` | `-0.0291` | `0.0978` | **FAIL (Bwd > Fwd)** |
| **Horley / Pozdniakov Core** | `006=a, 002=a, 600=ta, 001=e, 200=te` | `1,936` | `-5.1630` | `-5.1938` | `+0.0308` | `0.0339` | **Borderline*** |

*\*Note on Horley/Pozdniakov Core:* Mapping two high-frequency signs (`006` and `002`) simultaneously onto Rapa Nui's single most frequent syllable (`a`) inflates raw bigram likelihood relative to 1-to-1 shuffles; it does not establish a unique phonetic key.

---

## 4. Cross-Validation Against 2026 Independent Literature

- **Korovina (May 2026, LT4HALA @ LREC 2026):** Independently confirms our Wave 4 & Wave 30 findings—pure syllabic genetic algorithms on CEIPP score `1.0M–1.3M` (pure noise, well below the `2.5M` threshold). On `rongopy`'s reduced Horley encoding, scores reach the lower gray zone (`2.0M–2.7M`), but as Wave 38C shows, the proposed `200=a/i, 006=i/te` assignments do not beat permutation nulls or backward controls on 19th-century Old Rapa Nui.
- **Zenil & Uthamacumaran (Oct 2026, `arXiv:2610.08861v1`):** Independently confirms our Waves 6 & 29 results on `rongopy` (`13` tablets, `11,666` tokens): consistent line traversal beats mixed orientation (`p = 0.001`, surviving `H/P/Q` removal at Holm `p = 0.010`), fully reversed text is nearly identical in cost (`8.115` vs. `8.117` bits/token), and held-out line-boundary transfer is null (`AUC = 0.510, p = 0.382`).
- **Remaining Paywalled / Offline Works Not Yet Digitized:** Paul Horley (2021) book (*Rongorongo: Inscribed Objects from Rapa Nui*, 637 pp.), Rafał Wieczorek (Oct 2025, *Waka Kuaka* 134(3):343–392, *"Aspects of Rongorongo Decipherment"* — subscriber-only), and the 2024/2026 *Cryptologia* articles (*Topaze* stick fragment & 1843 *Margaret Rait* pendant).
