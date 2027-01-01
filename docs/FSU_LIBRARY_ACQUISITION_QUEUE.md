# FSU Library Acquisition Queue (One-Sweep SSO Checklist)

Updated: `2026-12-31`  
Purpose: Every paywalled, library-gated, or browser-gated Rongorongo primary source prioritized for a single Florida State University (FSU) Libraries SSO session, plus a quick companion table of **free OA papers** blocked only by automated anti-bot gates (`Anubis` / `Cloudflare` / `403`).  
Storage rule: Save all PDFs into `research_materials/downloads/` (already gitignored via `research_materials/.gitignore` containing `*`). Do **not** commit copyrighted PDFs to Git.

---

## Tier 1 — Highest-Priority Paywalled Journal Articles & Chapters (FSU SSO / ILL)

| Priority | Authors & Year | Exact Title | Venue / Vol / Pages | DOI / Direct URL | Why It Matters | Status vs. v7 |
| --- | --- | --- | --- | --- | --- | --- |
| **P0** | **Wieczorek, Rafał (2025)** | *Aspects of Rongorongo Decipherment* | *Waka Kuaka: The Journal of the Polynesian Society* 134(3): 343–392 | `10.15286/jps.134.3.343-392` · [JPS](https://thepolynesiansociety.org/index.php/JPS/article/view/791) | **Single highest-priority unacquired paper.** Surveys 25 years (>100 works), confidence-grades **80 sign decipherment proposals** (10 high-confidence), and proposes 15 new readings. | **MISSING** (JPS returned 502 today; grab PDF via FSU/ILL or author copy) |
| **P0** | **de Souza, Jonas Gregorio (2025)** | *A statistical reassessment of rongorongo texts I, Gv, and T: implications for genre and content* | *Digital Scholarship in the Humanities* 40(4): 1126–1142 | `10.1093/llc/fqaf101` · [OUP](https://doi.org/10.1093/llc/fqaf101) | Peer-reviewed statistical reassessment of Santiago Staff (I), Small Santiago verso (Gv), and Honolulu (T); complements our cloned `jgregoriods/santiago-staff` archive. | **MISSING** |
| **P0** | **Valério, Miguel, Lorenzo Lastilla & Roberta Ravanelli (2022)** | *The Rongorongo Tablet C: New technologies and conventional approaches to an undeciphered text* | *Lingue e linguaggio* XXI(2): 333–367 | `10.1418/105968` · [DOI](https://doi.org/10.1418/105968) | Full 3D-assisted epigraphic re-transcription & analysis of **Tablet C (Mamari)** — directly tests Barthel/Horley segmentation on the lunar calendar tablet. | **MISSING** |
| **P0** | **Davletshin, Albert (2012)** | *Numerals and phonetic complements in the kohau rongorongo script of Easter Island* | *Journal of the Polynesian Society* 121(3): 243–274 | `10.15286/jps.121.3.243-274` · [DOI](https://doi.org/10.15286/jps.121.3.243-274) | Core argument for phonetic complements and numeral notation — must be checked directly against our rebus/morphosyntactic tests. | **MISSING** |
| **P1** | **Lastilla, Lorenzo, Roberta Ravanelli, Miguel Valério & Silvia Ferrara (2022 [online 2021])** | *Modelling the Rongorongo Tablets: A New Transcription of the Échancrée Tablet and the Foundation for Decipherment Attempts* | *Digital Scholarship in the Humanities* 37(2): 497–516 | `10.1093/llc/fqab045` · [OUP](https://doi.org/10.1093/llc/fqab045) · [IRIS OA](https://iris.uniroma1.it/handle/11573/1611101) | 3D-scan re-transcription of **Tablet D (Échancrée)** — needed to test Tablet D uniformity independently of Barthel/Horley. | In v7 (`iris` hit Cloudflare 403 today) |
| **P1** | **Davletshin, Albert (2022)** | *The script of Rapa Nui (Easter Island) is logosyllabic, the language is East Polynesian: Evidence from cross-readings* | *Journal of the Polynesian Society* 131(2): 185–220 | `10.15286/jps.131.2.185-220` · [JPS](https://thepolynesiansociety.org/index.php/JPS/article/view/579) | Major peer-reviewed logosyllabic cross-reading claim (11 signs / 9 values). | Verify local copy (v7 logs FSU copy) |
| **P1** | **Valério, Miguel (2024)** | *The Rongorongo 'Lunar Calendar' of Rapa Nui (Easter Island) and the Type of Script* | In *Writing from Invention to Decipherment*, ed. Ferrara, Montecchi & Valério (OUP), Ch. 11, pp. 189–224 | `10.1093/oso/9780198908746.003.0011` · [OUP](https://doi.org/10.1093/oso/9780198908746.003.0011) | Key typological synthesis on Mamari calendar & whether Rongorongo encodes full speech. | Verify local copy (v7 logs FSU copy) |
| **P1** | **Wieczorek, Rafał M. (2017 [online 2016])** | *Putative duplication glyph in the rongorongo script* | *Cryptologia* 41(1): 55–72 | `10.1080/01611194.2016.1196052` · [T&F](https://doi.org/10.1080/01611194.2016.1196052) | Directly tests putative reduplication/duplication sign marking — vital for Polynesian reduplication tests. | **MISSING** |
| **P1** | **Harris, Martyn & Tomi S. Melka (2011a)** | *The Rongorongo Script: On a Listed Sequence in the Recto of Tablet 'Mamari'* (Part I) | *Journal of Quantitative Linguistics* 18(2): 122–173 | `10.1080/09296174.2011.556003` · [T&F](https://doi.org/10.1080/09296174.2011.556003) | Extended quantitative/sequence analysis of Mamari recto. | **MISSING** |
| **P1** | **Harris, Martyn & Tomi S. Melka (2011b)** | *The Rongorongo Script: On a Listed Sequence in the Recto of Tablet 'Mamari'. Part II* | *Journal of Quantitative Linguistics* 18(3): 256–295 | `10.1080/09296174.2011.581850` · [T&F](https://doi.org/10.1080/09296174.2011.581850) | Continuation of Mamari sequence inventory and statistical arguments. | **MISSING** |
| **P1** | **Orliac, Catherine (2005)** | *The Rongorongo Tablets from Easter Island: Botanical Identification and 14C Dating* | *Archaeology in Oceania* 40(3): 115–119 | `10.1002/j.1834-4453.2005.tb00597.x` · [Wiley](https://doi.org/10.1002/j.1834-4453.2005.tb00597.x) | Primary botanical ID (*Thespesia populnea*) and pre-Ferrara radiocarbon dating of 7 tablets + 1 pectoral. | **MISSING** |
| **P1** | **Davletshin, Albert (2016)** | *Word-Signs and Sign Groups in the Kohau Rongorongo Script of Easter Island* | In *Easter Island: Cultural and Historical Perspectives* (LIT Verlag), pp. 201–216 | [HSE record](https://publications.hse.ru/en/chapters/216971693) | Core combinatorial argument for logographic word-signs vs. phonetic complements. | **MISSING** |

---

## Tier 2 — Methodological, Structural & Extended-Corpus Journal Papers (FSU SSO)

| Priority | Authors & Year | Exact Title | Venue / Vol / Pages | DOI / Direct URL | Why It Matters |
| --- | --- | --- | --- | --- | --- |
| **P2** | **Melka, Tomi S. (2008)** | *Structural observations regarding RongoRongo tablet 'Keiti'* | *Cryptologia* 32(2): 155–179 | `10.1080/01611190801911361` · [T&F](https://doi.org/10.1080/01611190801911361) | Key structural baseline for destroyed Tablet E (*Keiti*). |
| **P2** | **Melka, Tomi S. (2009a)** | *Some considerations about the Kohau Rongorongo script in the light of a statistical analysis of the 'Santiago Staff'* | *Cryptologia* 33(1): 24–73 | `10.1080/01611190802434603` · [T&F](https://doi.org/10.1080/01611190802434603) | Early full-length statistical analysis of Text I (*Santiago Staff*). |
| **P2** | **Melka, Tomi S. (2009b)** | *The corpus problem in the rongorongo studies* | *Glottotheory* 2(1): 111–136 | `10.1515/glot-2009-0010` · [De Gruyter](https://doi.org/10.1515/glot-2009-0010) | Documents transcription divergence across Barthel, Fischer, and CEIPP. |
| **P2** | **Melka, Tomi S. (2009c)** | *Linearity, calligraphy and syntax in the rongorongo script* | *Glottotheory* 2(2): 70–96 | `10.1515/glot-2009-0022` · [De Gruyter](https://doi.org/10.1515/glot-2009-0022) | Addresses visual layout vs. syntactic order constraints. |
| **P2** | **Melka, Tomi S. (2013 [online 2012])** | *On a "kinetic"-like sequence in rongorongo tablet "Mamari"* | *Writing Systems Research* 5(1) | `10.1080/17586801.2012.742005` · [T&F](https://doi.org/10.1080/17586801.2012.742005) | Structural analysis of recurring sequence motifs on Tablet C. |
| **P2** | **Melka, Tomi S. (2013)** | *"Harmonic"-like structures in the rongorongo script* | *Glottotheory* 4(2): 115–139 | `10.1515/glot-2013-0018` · [De Gruyter](https://doi.org/10.1515/glot-2013-0018) | Repetition/symmetry patterns across inscriptions. |
| **P2** | **Melka, Tomi S. & Robert M. Schoch (2020)** | *Exploring a mysterious tablet from Easter Island: the issues of authenticity and falsifiability in rongorongo studies* | *Cryptologia* 44(6): 481–544 | `10.1080/01611194.2019.1706065` · [T&F](https://doi.org/10.1080/01611194.2019.1706065) | Establishes authenticity/falsifiability criteria for disputed objects. |
| **P2** | **Melka, Tomi S. & Robert M. Schoch (2024 [online 2023])** | *Review of Rongorongo: Inscribed Objects from Rapa Nui* (review of Horley 2021) | *Cryptologia* 48(4): 352–380 | `10.1080/01611194.2023.2175186` · [T&F](https://doi.org/10.1080/01611194.2023.2175186) | Detailed critical audit of Horley (2021)'s catalogue & conventions. |
| **P2** | **Melka, Tomi S. & Robert M. Schoch (2025)** | *The 'Topaze stick fragment'—a newly discovered rongorongo-inscribed artifact collected during the Rapa Nui (Easter Island) visit of HMS Topaze in 1868* | *Cryptologia* 49(3): 209–251 | `10.1080/01611194.2024.2340478` · [T&F](https://doi.org/10.1080/01611194.2024.2340478) | New extended-corpus candidate (1868 HMS *Topaze* provenance). |
| **P2** | **Melka, Tomi S. & Robert M. Schoch (2026)** | *A rongorongo-inscribed artifact collected by Pascal Boucher, a crewmember of the whaling ship Margaret Rait during her call to Easter Island (Rapa Nui) in December 1843* | *Cryptologia* 50(4): 289–373 | `10.1080/01611194.2026.2668384` · [T&F](https://doi.org/10.1080/01611194.2026.2668384) | Earliest claimed 1843 whaling-era inscribed pendant (audit provenance carefully). |
| **P2** | **Wieczorek, Rafał M., Kamil E. Frankiewicz, Alexei A. Oskolski & Paul Horley (2023 [online 2021])** | *The rongorongo tablet from Berlin and the time-depth of Easter Island's writing system* | *J. Island & Coastal Archaeology* 18(2): 309–328 | `10.1080/15564894.2021.1950874` · [T&F](https://doi.org/10.1080/15564894.2021.1950874) | CC BY-NC-ND but blocked by T&F Cloudflare today (verify if v7 local copy already exists). |
| **P2** | **Melka, Tomi S. (2016)** | *Distinctive Sequences in Rongorongo Texts C, G, and B* | In *Rapa Nui – Easter Island: Cultural and Historical Perspectives*, pp. 217+ | [Preview record](https://api.pageplace.de/preview/DT0400.9783732997619_A34278154/preview-9783732997619_A34278154.pdf) | Recurring sequences across Tablets C, G, and B. |
| **P3** | **Guy, Jacques B. M. (1982, 1985, 1988) & Rjabchikov (1988)** | *Fused Glyphs* (JPS 91), *Fragment of 'Tahua'* (JPS 94), *Rjabchikov's Decipherments Examined* (JPS 97), *Allographic Variations* (JPS 97) | *Journal of the Polynesian Society* 91, 94, 97 | Search FSU/JPS archive | Classic early ligature/allograph & falsification analyses. |
| **P3** | **Guy, Jacques B. M. (2006)** | *General Properties of the Rongorongo Writing* | *Rapa Nui Journal* 20(1): 53–66 | Search FSU/eVols | Concise structural properties overview. |
| **P3** | **Sproat, Richard (2010)** | *The Sound of Writing* (or *Language, Technology, and Society*) | Cambridge University Press | FSU Library catalog | Criteria separating writing systems from non-linguistic sign systems. |

---

## Tier 3 — Core Reference Monographs & Lexicons (FSU Library / ILL / Purchase)

| Priority | Author & Year | Title | Publisher / Identifier | Why It Matters |
| --- | --- | --- | --- | --- |
| **P0** | **Horley, Paul (2021)** | *Rongorongo: Inscribed Objects from Rapa Nui* | Rapanui Press (ISBN `9789569337581`) | **Single most important epigraphic reference.** Complete modern tracings of all 27 inscribed objects + palaeographic commentary. |
| **P1** | **Barthel, Thomas S. (1958)** | *Grundlagen zur Entzifferung der Osterinselschrift* | Cram, de Gruyter (Hamburg) | Foundational sign catalogue and original corpus numbering. |
| **P1** | **Fischer, Steven Roger (1997)** | *Rongorongo: The Easter Island Script: History, Traditions, Texts* | Oxford University Press (`10.1093/oso/9780198237105.001.0001`) | Full historical synthesis, transcriptions of 25 objects, extensive photographs & archival bibliography. |
| **P1** | **Fuentes, Jordi (1960)** | *Diccionario y gramática de la lengua de la Isla de Pascua* | Editorial Andrés Bello (Santiago) | Standard bilingual Rapa Nui dictionary (supplements Roussel 1908 + IDS Rapa Nui 238 downloaded today). |
| **P1** | **Englert, Sebastián (1948 / 1978 / 1980)** | *La tierra de Hotu Matu'a*; *Idioma Rapanui*; *Leyendas de Isla de Pascua* | Univ. de Chile / Memoria Chilena | Authoritative 20th-c. Rapa Nui grammar, dictionary, and oral narrative corpus. |
| **P2** | **Métraux, Alfred (1940)** | *Ethnology of Easter Island* | Bishop Museum Bulletin 160 (also IA CDL `ethnologyofeaste0000metr`) | Definitive mid-century ethnography & oral traditions (complements 1957 book in v7). |
| **P2** | **Fedorova, Irina K. (2001)** | *Govoryashchie doshchechki s ostrova Paskhi* | MAE RAS (St. Petersburg) | Russian-school documentation of St. Petersburg tablets P & Q and lexical hypotheses. |

---

## Companion Quick-Click List — FREE Open-Access Papers Blocked Only by Browser Anti-Bot Gates (`curl` Stopped Honestly)

These are **free ($0)** and need **no FSU subscription**, only a normal desktop browser click (our automated script stopped immediately on Anubis PoW / Cloudflare / HTTP 403 without bypassing):

1. **OpenEdition JSO (6 papers — Anubis JS gate):**
   - Horley (2009) *Carving Techniques and Scribal Corrections*, JSO 129: `https://doi.org/10.4000/jso.5813`
   - Horley (2011) *Lunar calendar...*, JSO 132: `https://doi.org/10.4000/jso.6314` *(note: Semantic Scholar mirror PDF already downloaded locally!)*
   - Horley (2012) *Ethnological Museum, Berlin*, JSO 134: `https://doi.org/10.4000/jso.6695`
   - Davletshin (2012) *Name in the Kohau Rongorongo script*, JSO 134: `https://doi.org/10.4000/jso.6658`
   - Wieczorek (2011) *Astronomical Content in Tablet Keiti*, JSO 132: `https://doi.org/10.4000/jso.6272`
   - Wieczorek & Horley (2015) *Replicas in Musée du Quai Branly*, JSO 140: `https://doi.org/10.4000/jso.7298`
2. **Persée OA (2 papers — HTTP 403):**
   - Pozdniakov (1996) *Les bases du déchiffrement*, JSO 103: `https://www.persee.fr/doc/jso_0300-953x_1996_num_103_2_1995`
   - Guy (1990) *The Lunar Calendar of Tablet Mamari*, JSO 91: `https://www.persee.fr/doc/jso_0300-953x_1990_num_91_2_2882`
3. **UH Manoa eVols (3 PDFs — Cloudflare JS challenge):**
   - Horley (2005) *Allographic Variations*, RNJ 19(2): `https://evols.library.manoa.hawaii.edu/items/af73d1dc-60df-4143-ab68-770a56d81d82`
   - Horley (2011) *Palaeographic analysis of the Santiago Staff*, RNJ 25(1): `https://evols.library.manoa.hawaii.edu/items/b786fd44-9643-4eb8-8fee-16dbc0decf7f`
   - Wieczorek (2021) *Review of Horley (2021)*: `https://evols.library.manoa.hawaii.edu/bitstreams/0069c37c-a50b-495e-9b76-f582909040d3/download`
4. **LingBuzz (HTTP 403):** Sproat (2024) *Reply to Ferrara et al.*: `https://lingbuzz.net/lingbuzz/008013`
5. **HAL-SHS (Anubis gate):** Laurière (2014) *Mission Métraux-Lavachery (1934–1935)*: `https://shs.hal.science/halshs-01147860`
6. **Zenodo (HTTP 403/429 rate-limit today — retry in browser):**
   - Frostbyrne (2026): `https://doi.org/10.5281/zenodo.25011786` *(code repo already cloned in `rr_external/`!)*
   - Alba / Sivan (2026): `https://doi.org/10.5281/zenodo.19352914` *(repo already cloned in `rr_external/`!)*
   - de Souza (2024): `https://zenodo.org/records/14251061` *(GitHub mirror `jgregoriods/santiago-staff` already cloned in `rr_external/`!)*
7. **BYUH Pacific Studies (Cloudflare 403):** Tumarkin & Fedorova (1990): `https://digitalcollections.byuh.edu/cgi/viewcontent.cgi?article=1967&context=pacific-studies-journal` *(verify if v7 copy already exists)*
8. **Temporarily 502 Bad Gateway today (retry later, free):**
   - `thepolynesiansociety.org` (Davletshin 2017, 2021, 2023 OA PDFs)
   - `rapanui.polycorpora.org` (Davletshin/Kozmin/Korovina Rapa Nui Corpus)
   - `kohaumotu.org/rongorongo/Papers/Horley_2009.pdf`

---

## Author / Permission Requests (Beyond FSU SSO)

- **Korovina (2026) Rapa Nui 5-subcorpus & GA code:** email `jekorovina@gmail.com` for exact normalized texts (`Manuscript E`, `Campbell 1970`, `Englert 1980`, `Weber & Weber 1990`, `Matthew`) and GA weights.
- **INSCRIBE ERC 3D Models (Tablets A–D, Vienna):** request written license from Silvia Ferrara (`s.ferrara@unibo.it`) — note Vienna tablet pages individually list CC BY-NC-SA 4.0.
- **Smithsonian NAA Photo Lots 75-13 & 127:** request digital scans & rights (`sova-naa-photolot-75-13`; Photo Lot 127 holds 34 prints of two Rapa Nui manuscript copies of Rongorongo boards!).
- **Vanvyve (2026) Master's Thesis:** embargo lifts **`2027-06-30`**.
