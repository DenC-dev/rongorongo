# ABVD Glottal-Preserving Polynesian Benchmark & Barthel (1958) Primary Check

**Date:** 2027-01-01  
**Script:** [`scripts/abvd_and_barthel_audit.py`](../scripts/abvd_and_barthel_audit.py) (pure Python stdlib, runs on `lexibank/abvd` CLDF)  
**Data:** [`data/SWARM_ABVD_AND_BARTHEL_AUDIT.csv`](../data/SWARM_ABVD_AND_BARTHEL_AUDIT.csv)  
**Primary Monograph Checked:** `research_materials/downloads/barthel_1958_grundlagen_2013reprint.pdf` (`432 pp.`, `837,719` chars, unpadded Barthel codes)

---

## 1. ABVD CLDF (`15` Polynesian Varieties): Cognate & Syllable Benchmark vs. Rapanui (`264`)

| Variety | Forms | `ʔ%` (kept) | Bare `V%` (kept) | Bare `V%` (stripped) | `H1` (kept) | `r` vs. RN (kept) | JSD vs. RN (kept) | Cognate % vs. RN |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Rapanui (264)`** | 444 | `2.86%` | `25.1%` | `27.9%` | `5.222` | `1.0000` | `0.0000` | **`100.0%`** |
| **`Mangareva (239)`** | 364 | `8.48%` | `23.5%` | `32.0%` | `5.169` | `0.8510` | `0.0691` | **`87.5%`** |
| **`Marquesan (38)`** | 380 | `8.31%` | `23.4%` | `31.7%` | `5.214` | `0.7804` | `0.1069` | **`85.1%`** |
| **`Tuamotu (246)`** | 289 | `0.53%` | `26.9%` | `27.5%` | `5.072` | **`0.9125`** | **`0.0494`** | `84.4%` |
| **`Hawaiian (52)`** | 246 | `12.58%` | `22.4%` | `35.0%` | `5.071` | `0.5185` | `0.2853` | `83.5%` |
| **`Rarotongan (58)`** | 356 | `6.06%` | `26.8%` | `32.9%` | `4.989` | `0.8549` | `0.0859` | `82.6%` |
| **`Tahitian 18c (130)`** | 208 | `15.37%` | `25.9%` | `41.3%` | `5.025` | `0.7180` | `0.1362` | `81.1%` |
| **`Penrhyn (1628)`** | 201 | `0.00%` | `21.2%` | `21.2%` | `5.197` | `0.8953` | `0.0573` | `75.8%` |
| **`Maori (85)`** | 230 | `0.00%` | `30.5%` | `30.5%` | `5.046` | **`0.9139`** | `0.0812` | `75.8%` |
| **`Samoan (118)`** | 310 | `11.58%` | `22.5%` | `34.0%` | `5.183` | `0.4525` | `0.3618` | `74.6%` |
| **`Old Rapa (1214)`** | 198 | `9.09%` | `18.2%` | `27.3%` | `5.177` | `0.6749` | `0.1114` | `70.5%` |
| **`Tongan (136)`** | 226 | `9.06%` | `16.6%` | `25.6%` | `5.398` | `0.5078` | `0.2316` | `65.0%` |

*(Note: `Maori_1773` has only `31` forms and `Tahitian_1773` has `125` — small historical wordlists, excluded from ranking.)*

### Key Takeaways
1. **Phylogenetic match:** `Mangareva` (**`87.5%`** cognates, `JSD = 0.0691`) and `Marquesan` (**`85.1%`**) are Rapanui's closest sister languages in `ABVD`, matching **Valério, Tamburini & Corazza (2026, *PLOS ONE*)**'s Distal East Polynesian branch (`RPN–MGV–MRQ`) — whereas `Māori` (`75.8%`) is more distant lexically despite matching syllable distributions when `ʔ` is dropped!
2. **Even `ABVD` under-records Rapanui `ʔ`:** `ABVD Rapanui` shows **`2.86%`** `ʔ`-initial syllables vs. **`IDS Rapa Nui 238`** (`5.93%` of segments, Kieviet `6.2%`). Future phonetic benchmarks should prefer **`IDS 238` / Kieviet (2017)** over `ABVD` or 19th-century Bible prose when glottal stops matter.

---

## 2. Barthel (1958 / 2013 Reprint) Full 432-Page Spot-Check

- **Verified:** **`432` pages** total via macOS `PDFKit` (full monograph, NOT an excerpt).
- **Notation:** Barthel uses **unpadded integers** (`76`, `70`, `1`, `3`, `6`, `711`, `380`) — searching for `076` returns `0` hits!
- **Direct primary check of contested sequences:**
  - `p. 54` (`Aa1`): `... 670 - 711.2 - 741 - 1.6 ...` (matches `rongopy Aa1` `670-711y.002-741-001.006y`).
  - `p. 55` (`Aa7` parallel): **`1.9:5`** and **`9:5.10`** — confirms **`9:5` colon-stack order** matches `rongopy` rather than `phspaelti`'s reversed `005j.009`! Also shows **`386.711`** and **`256.711`**, matching our discovery of `711` as a pure Slot-3 outer suffix.
