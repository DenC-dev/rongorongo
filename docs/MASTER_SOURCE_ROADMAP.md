# Master Rongorongo Source Catalog & Acquisition Roadmap

Updated: `2026-12-31`  
Status: **34 locally verified sources** logged in `data/ACQUISITION_MANIFEST_VERIFIED_2026-12-31_v5.csv` (strictly separating Tier A/B peer-reviewed, corpus, and historical sources from Tier C unverified decipherment preprints).

---

## 1. Already Acquired & Verified Locally (Not Committed to Repo)

### Tier A — Primary Corpora, Reproducible Code & Core Peer-Reviewed Papers
1. **Korovina (2026)** — *A Computational Evaluation of Syllabic Hypotheses for Rongorongo* (`2026.lt4hala-1.16.pdf` + full LT4HALA proceedings `2026.lt4hala-1.pdf`, CC BY-NC 4.0).
2. **Ferrara et al. (2024)** — *New radiocarbon dates on the Rongorongo script* (publisher PDF `s41598-024-53063-7.pdf` + ETH copy + Supplementary Information `41598_2024_53063_MOESM1_ESM.docx`, CC BY 4.0).
3. **de Souza (2024)** — Santiago Staff replication archive (`santiago-staff-master.zip`, Zenodo `14251061`).
4. **CEIPP / Barthel Numerical Corpus** — All 26 inscribed objects (`a–z`, `mamari`) from `kohaumotu.org/rongorongo_org/translit/`.
5. **`jgregoriods/rongopy`** — Simplified transliterations (`tablets_simple.json`), `horley_parallels.csv`, and Rapa Nui chant corpus (`9,237` open CV/V syllables, GPL-3.0).
6. **`rochal/rongorongo` v1.1.0** — *Structure Without Reading* (`2026-09-07`, MIT, full reproducible structural pipeline).
7. **`john-agentic-ai-tools/rongorongo-lab`** — Trigram-LM annealing negative-control pipeline (GPL-3.0).
8. **`skolachi/rongorongo`** — Barthel/CEIPP parsing & BERT MLM notes (MIT).
9. **Lastilla, Ravanelli, Valério & Ferrara (2019)** — *3D Modelling of the Mamari Tablet* (ISPRS Archives OA PDF).
10. **Pozdniakov & Pozdniakov (2007)** — *Rapanui Writing and the Rapanui Language: Preliminary Results of a Statistical Analysis* (author PDF).
11. **Pozdniakov (2016/2019)** — *Correlation of Graphical "Distinctive Features" in Rongorongo* (author PDF).
12. **Kieviet (2017)** — *A Grammar of Rapa Nui* (Language Science Press, CC BY 4.0).
13. **Schoch & Melka (2020)** — *A "Sacred Amulet from Easter Island---1885/6---"* (OA PDF).
14. **Zenil & Uthamacumaran (2026)** — *Reconstruction of Geometric and Structural Aspects of Undeciphered Messages* (`arXiv:2610.08861`).

### Tier B — Public-Domain Historical & Comparative Linguistic Sources
15. **Palmer (1869)** — *Observations on the Inhabitants and the Antiquities of Easter Island* (Internet Archive PDF).
16. **Thomson (1891)** — *Te Pito te Henua; or, Easter Island* (Internet Archive OCR text).
17. **Jaussen (1893) / Metoro Readings** — All 83 line-by-line HTML pages for Tablets A, B, C, E (`kohaumotu.org/rongorongo_org/metoro/`).
18. **Churchill (1912)** — *Easter Island: the Rapanui Speech* (~2,500 headwords, Internet Archive OCR text).
19. **Routledge (1919)** — *The Mystery of Easter Island* (Project Gutenberg `#69807`).
20. **Grey (1854)** — *Ko nga mahinga a nga tupuna Maori* (Internet Archive OCR text, East Polynesian comparative control).

### Tier C — Preprints & Unverified Decipherment Claims (Audit Only — Not Ground Truth)
21. **Methodological preprints:** Väätäinen (2026) *Sign inventory sensitivity* (`zenodo.21964265`), Diener (2026) *Excel in Clay IV: Rapa Nui Register* (null-tested Santiago Staff).
22. **Unverified 2026 decipherment preprints logged for skepticism/audit only:** Ross (2026), Dunn (2026), Berrett (2026), James (2026), Wikaira (2026), Opitz (2026), Sokoloff (2026), Marchezetti (2026), Welch (2026).

---

## 2. Roadmap for Acquiring Remaining Sources

### Stage 1 — Free Open-Access Papers Blocked Only by Browser Anti-Bot Gates (Immediate, $0)
Download directly in a standard desktop browser (automated `curl` hit JS/Cloudflare 403 or HTML wrappers):

| Priority | Source | Venue / License | Direct URL / DOI |
| --- | --- | --- | --- |
| **P1** | **Wieczorek et al. (2021)** *The rongorongo tablet from Berlin and the time-depth…* | *J. Island & Coastal Archaeol.* (CC BY-NC-ND) | `https://doi.org/10.1080/15564894.2021.1950874` |
| **P1** | **Lastilla et al. (2022)** *A new transcription of the Échancrée tablet* | *Digital Scholarship in the Humanities* (CC BY-NC) | `https://doi.org/10.1093/llc/fqab045` |
| **P1** | **Valério (2024)** *The Rongorongo 'Lunar Calendar' and the Type of Script* | OUP *Writing from Invention to Decipherment* | `https://doi.org/10.1093/oso/9780198908746.003.0011` |
| **P1** | **Horley (2011)** *Palaeographic analysis of the Santiago Staff* | *Rapa Nui Journal* 25(1), UH Manoa eVols | `https://evols.library.manoa.hawaii.edu/items/b786fd44-9643-4eb8-8fee-16dbc0decf7f` |
| **P1** | **Horley (2005)** *Allographic Variations and Statistical Analysis* | *Rapa Nui Journal* 19(2), eVols | `https://evols.library.manoa.hawaii.edu/items/af73d1dc-60df-4143-ab68-770a56d81d82` |
| **P1** | **Horley (2009)** *Carving Techniques and Scribal Corrections* | *JSO* 129 (CC BY-NC-ND) | `https://doi.org/10.4000/jso.5813` |
| **P1** | **Horley (2011)** *Lunar calendar in rongorongo texts and rock art* | *JSO* 132 (CC BY-NC-ND) | `https://doi.org/10.4000/jso.6314` |
| **P2** | **Horley (2012)** *Rongorongo tablet from the Ethnological Museum, Berlin* | *JSO* 134 (CC BY-NC-ND) | `https://doi.org/10.4000/jso.6695` |
| **P2** | **Davletshin (2012)** *Name in the Kohau Rongorongo script* | *JSO* 134 (CC BY-NC-ND) | `https://doi.org/10.4000/jso.6658` |
| **P2** | **Wieczorek (2011)** *Astronomical Content in Tablet Keiti* | *JSO* 132 (CC BY-NC-ND) | `https://doi.org/10.4000/jso.6272` |
| **P2** | **Wieczorek & Horley (2015)** *Replicas in Musée du Quai Branly* | *JSO* 140 (CC BY-NC-ND) | `https://doi.org/10.4000/jso.7298` |
| **P2** | **Pozdniakov (1996)** *Les bases du déchiffrement* | *JSO* 103 (Persée OA) | `https://doi.org/10.3406/jso.1996.1995` |
| **P2** | **Sproat (2024)** *Reply to Ferrara et al.* | LingBuzz `008013` | `https://lingbuzz.net/lingbuzz/008013` |
| **P2** | **Laurière (2014)** *Mission Métraux-Lavachery (1934–1935)* | HAL-SHS | `https://shs.hal.science/halshs-01147860` |
| **P2** | **Wieczorek (2021)** *Review of Horley (2021)* | UH Manoa eVols | `https://evols.library.manoa.hawaii.edu/bitstreams/0069c37c-a50b-495e-9b76-f582909040d3/download` |
| **P3** | **Benseddik (2026)** *Testing the Untestable: Auditing Decipherment Claims* | OSF | `https://doi.org/10.17605/osf.io/wdh5m` |
| **P3** | **Frostbyrne (2026)** *Rongorongo under statistical controls* | Zenodo | `https://doi.org/10.5281/zenodo.25011786` |

### Stage 2 — Paywalled Peer-Reviewed Journals (University Library / ILL / Author Request)
Request via university library proxy, interlibrary loan (ILL), or direct author email:
1. **Davletshin (2022)** *The script of Rapa Nui is logosyllabic, the language is East Polynesian* — *JPS* 131(2):185–220 (`10.15286/jps.131.2.185-220`) — **highest-priority linguistic paper**.
2. **Wieczorek (2025)** *Aspects of Rongorongo Decipherment* — *Waka Kuaka / JPS* 134(3):343–392 (`thepolynesiansociety.org/index.php/JPS/article/view/791`) — **latest 25-year survey (~100 works, ~80 sign proposals)**.
3. **Davletshin (2017)** *Allographs, graphic variants and iconic formulae* — *JPS* 126(1):61–92 (`10.15286/jps.126.1.61-92`).
4. **Davletshin (2012)** *Numerals and phonetic complements* — *JPS* 121(3):243–274 (`10.15286/jps.121.3.243-274`).
5. **Orliac (2005)** *Botanical identification and 14C dating* — *Archaeology in Oceania* 40:115–119 (`10.1002/j.1834-4453.2005.tb00597.x`).
6. **Harris & Melka (2011a, 2011b)** *On a Listed Sequence in the Recto of Tablet 'Mamari' I & II* — *J. Quantitative Linguistics* 18 (`10.1080/09296174.2011.556003`, `581850`).
7. **Melka (2008, 2009a–c, 2012, 2013)** & **Melka & Schoch (2020, 2023)** — *Cryptologia*, *Glottotheory*, *Writing Systems Research*.
8. **Wieczorek (2016)** *Putative duplication glyph* — *Cryptologia* (`10.1080/01611194.2016.1196052`).
9. **Valério, Lastilla & Ravanelli (2022)** *The Rongorongo Tablet C* — *Lingue e linguaggio* 21:333–367 (`10.1418/105968`).

### Stage 3 — Core Reference Monographs (Library / Controlled Digital Lending / Purchase)
1. **Horley (2021)** *Rongorongo: Inscribed Objects from Rapa Nui* (Rapanui Press, ISBN `9789569337581`) — **single most important epigraphic reference**; complete modern tracings of all 27 objects (academic reproduction rights granted by publisher).
2. **Barthel (1958)** *Grundlagen zur Entzifferung der Osterinselschrift* (Walter de Gruyter) — foundational sign catalog.
3. **Fischer (1997)** *Rongorongo: The Easter Island Script* (Oxford University Press).
4. **Métraux (1940)** *Ethnology of Easter Island* (Bishop Museum Bulletin 160 — borrow via Internet Archive CDL `ethnologyofeaste0000metr`).
5. **Englert (1948 / 1980)** *La tierra de Hotu Matu'a* & *Leyendas de Isla de Pascua* (Universidad de Chile / Memoria Chilena).
6. **Fedorova (2001)** *Govoryashchie doshchechki s ostrova Paskhi* (MAE RAS, St. Petersburg).

### Stage 4 — Permission-Gated Data, Author Bundles & Museum Archives
1. **Korovina (2026) Rapa Nui 5-Subcorpus & GA Code:** Email `jekorovina@gmail.com` to request exact fitness weights, decay schedule, and normalized 5-subcorpus texts (`Manuscript E`, `Campbell 1970`, `Englert 1980`, `Weber & Weber 1990`, `Matthew`) for exact benchmark reproduction.
2. **INSCRIBE ERC 3D Models (Tablets A–D):** Request written research license from Silvia Ferrara (`s.ferrara@unibo.it`) before downloading/processing meshes outside `inscribercproject.com/3d_viewer_home.php`.
3. **Vanvyve (2026) Thesis:** Set calendar reminder for embargo lift on **`2027-06-30`**.
4. **Museum High-Resolution Photography / Archival Plates:**
   - **Smithsonian NAA:** `sova-naa-photolot-75-13` (William J. Thomson glass-plate photographs of tablets; request digital reproduction).
   - **British Museum:** Tablet K (`Oc1903,-.150`, London).
   - **Other holding institutions:** SSCC Rome (A–D), MNHN Santiago (G, H, I), Kunstkamera St. Petersburg (P, Q), Ethnologisches Museum Berlin (O), Weltmuseum Wien (M, N), Bishop Museum Honolulu (T–W).
