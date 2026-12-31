# Expanded Rongorongo Research Audit: Recent Work, Objects, and Data

**Research sweep:** 31 December 2026  
**Scope:** Newly surfaced publications, extended-corpus candidates, primary visual archives, computational claims, and immediate verification tasks.

This file supplements `docs/LITERATURE_REVIEW.md`. It deliberately separates (a) recognized core corpus objects, (b) proposed or disputed extended-corpus objects, and (c) publications that make claims about either. A publication's appearance here is not an endorsement of its conclusions.

## 1. Newer publications and preprints to audit

### 1.1 Null-tested structural analysis of Text I and Text T

Łukasz Diener. 2026. “Excel in Clay IV — The Rapa Nui Register: A Null-Tested Structural Audit of Rongorongo Texts I and T.” Preprint, version 1.0, 29 September 2026. DOI: https://doi.org/10.5281/zenodo.23030356. CC BY 4.0. Landing page: https://perceptualcontroltheory.org/research/excel-in-clay-iv.html

- Objects: Santiago Staff (I), Honolulu Tablet (T), with Small Santiago verso (Gv) as comparison.
- Method as described by the author: null models that preserve sign inventory while destroying order; replication of five previously reported structures; multiple transcriptions where available; scripts and run outputs deposited.
- Main reported interpretation: a register-like structure with an open identifier slot; the paper does not claim a decipherment and leaves open whether this is administrative or a traditional list of names/titles.
- Why this matters: it provides a new, falsifiable structural baseline and publicly deposited code/data. It overlaps with the project's existing Santiago Staff work, so do not duplicate its descriptive tests. Instead, reproduce it independently, audit its null model and test design, then identify genuinely independent predictions.
- Tasks: download version 1.0 and all supplementary files; checksum every input; map source commits; reproduce all five validation targets; inspect whether null permutations preserve line, stanza, positional, and copy-dependence constraints; test sensitivity to alternate segmentation and transcription.

### 1.2 Logan Ross: “Deciphering Rongorongo”

Logan Ross. 2026. “Deciphering Rongorongo.” Zenodo, version 1, 31 March 2026. DOI: https://doi.org/10.5281/zenodo.19355299. Landing page: https://zenodo.org/records/19355299

- Claims a 119-entry dictionary covering 96.9% of tokens, an eclipse-predictor interpretation for Mamari, and liturgical readings for narrative tablets.
- The record says the decipherment method uses proprietary data; it says some structural measurements are reproducible from public corpus data.
- Status: preprint and high-impact claim, not an established decipherment.
- Tasks: inspect the PDF; enumerate every sign-value and translation claim; identify the proprietary inputs and undocumented decisions; test the dictionary on genuinely held-out inscriptions; check for circularity in selecting readings and matching astronomical cycles; distinguish reproducible structural statistics from non-reproducible semantic claims.

### 1.3 Jessica Scott Dunn: “The Decipherment of RongoRongo”

Jessica Scott Dunn. 2026. “The Decipherment of RongoRongo.” Zenodo, version 12, 23 September 2026. DOI: https://doi.org/10.5281/zenodo.22922060. Landing page: https://zenodo.org/records/22922060

- Proposes a composite, multi-syllabic, left-to-right model with abugida-like behaviour, decomposing bird glyph anatomy into syllabic units.
- The record has multiple versions. Use the latest version and archive its metadata; do not cite an earlier version if the latest is available.
- Status: preprint. The proposal is specific enough to be tested, but its broad decipherment claims are not independently established.
- Tasks: transcribe all proposed component-to-sound correspondences; define the visual segmentation rules before looking at phonetic matches; test whether the same anatomical parts are consistently segmented across variants, orientations, and objects; test all predicted sequences on held-out signs and passages; compare against a null model and alternative iconographic decompositions.

### 1.4 Robmarie López: AI-assisted visual analysis of Mamari signs

Robmarie López. 2026. “Birdman Celebration Possibly Described in Rongorongo Tablet C: Use of AI to Assist in Visual Analysis of n=3 Glyphs from Lunar Calendar.” *Journal of Cultural and Social Anthropology* 6(1): 6–20. Published 23 October 2026. DOI: https://doi.org/10.22259/2642-8237.0601002. Landing page: https://sryahwapublications.com/index.php/article/abstract/2642-8237.0601002

- Reports qualitative comparison of image descriptions produced by two AI models for three glyphs (Barthel 002, 008, 040), then relates one interpretation to the Birdman ceremony.
- This is not a controlled decipherment experiment: model impressions and qualitative interpretation are not independent evidence for phonetic or semantic values.
- Tasks: inspect the full paper and figures; record the exact images/prompts/models; assess whether the claimed sign identifications are grounded in object-level evidence; do not import the proposed Birdman meaning into the sign-value ledger without independent cross-context predictions.

### 1.5 Korovina (2026): syllabic-model benchmark

Evgeniya Korovina. 2026. “A Computational Evaluation of Syllabic Hypotheses for Rongorongo: Evidence from N-gram Analysis.” LT4HALA 2026, pp. 177–183. DOI: https://doi.org/10.63317/2os436inpm37. https://lrec.elra.info/lrec2026-ws-lt4hala-16

- Treat as a required replication target, not as a universal test of all possible writing-system models.
- The project's immediate replication still depends on obtaining and auditing the actual proceedings PDF and exact source versions/parameters.

## 2. Extended-corpus candidates and disputed objects

The conventional core corpus should remain separate from the following items until each item's material, provenance, inscription status, and comparability have been independently evaluated.

### 2.1 Raŋitoki / Rangitoki bark-cloth fragment

Robert M. Schoch and Tomi S. Melka. 2019. “The Raŋitoki (Rangitoki) Bark-Cloth Piece: A Newly Recognized Rongorongo Fragment from Easter Island.” *Asian and African Studies* 28(2): 113–148. Full text: https://www.sav.sk/?doc=journal-list&journal_article_no=17609&lang=en&part=article_response_page. Publisher marks the article CC BY.

Robert M. Schoch and Tomi S. Melka. 2020. “The Raŋitoki (Rangitoki) Fragment: Further Analysis of a Short Rongorongo Sequence on Bark-Cloth from Easter Island.” *Asian and African Studies* 29(1). PDF: https://www.sav.sk/journals/uploads/05281419AAS_20-1_Melka-2.pdf

- Reports painted glyphs on bark-cloth, said to have been collected in March 1869.
- The 2020 paper further discusses ambiguous glyphs and the German note associated with the watchcase.
- Tasks: compare both papers' images and readings; create a claim-by-claim provenance timeline; distinguish family tradition, contemporaneous documentation, material analysis, and author inference; obtain independent conservation/material assessment if feasible.

### 2.2 Kell Hand artifact

Schoch and Melka (2025) refer to a separate item collected during HMS *Topaze*'s 1868 visit, called the “Kell Hand” artifact. It is also referenced by Melka and Schoch's Topaze stick-fragment article.

- Treat as a separate candidate from the Topaze stick fragment.
- Task: locate the original publication and full object documentation; trace the collector, custody, and current location; avoid treating two objects from the same expedition as one item.

### 2.3 Topaze stick fragment

Tomi S. Melka and Robert M. Schoch. 2025. “The ‘Topaze stick fragment’—a newly discovered rongorongo-inscribed artifact collected during the Rapa Nui (Easter Island) visit of HMS *Topaze* in 1868.” *Cryptologia* 49(3): 209–251. DOI: https://doi.org/10.1080/01611194.2024.2340478. Full text landing page: https://www.tandfonline.com/doi/full/10.1080/01611194.2024.2340478

- Reports a short inscription on a small wooden relic acquired by a crew member during the 1868 visit.
- Tasks: obtain full article/figures; independently transcribe from images; compare proposed glyphs with Barthel/Fischer/CEIPP conventions; build provenance chain; do not assume the inscription shares the genre of long tablets.

### 2.4 Boucher wooden pendant

Tomi S. Melka and Robert M. Schoch. 2026. “A rongorongo-inscribed artifact collected by Pascal Boucher, a crewmember of the whaling ship *Margaret Rait* during her call to Easter Island (Rapa Nui) in December 1843.” *Cryptologia* 50(4): 289–373. Published online 9 July 2026. DOI: https://doi.org/10.1080/01611194.2026.2668384. Abstract: https://www.tandfonline.com/doi/abs/10.1080/01611194.2026.2668384

- Reports a pendant acquired during a five-day stopover in late December 1843, before the better-documented nineteenth-century collecting era.
- Tasks: inspect the full article, figures, and references; reconstruct the ship itinerary and collector identity from independent historical records; check whether the inscription is physically and palaeographically compatible with the core corpus; keep the author's proposed readings separate from observations.

### 2.5 Lutz–Terasaki fragment

Tomi S. Melka and Robert M. Schoch. 2021. “The Quest for Information Retrieval: An Inscribed Relic from Ancient Rapa Nui (Easter Island) – Part I.” *Asian and African Studies* 30(1): 137–172. DOI: https://doi.org/10.31577/aassav.2021.30.1.07. Full text: https://www.sav.sk/?doc=journal-list&journal_article_no=25984&lang=en&part=article_response_page

- Concerns a wooden fragment with one reported glyph.
- Tasks: inspect the original images and material/provenance discussion; decide whether a one-glyph mark can be classified as Rongorongo rather than an isolated motif; record uncertainty explicitly.

### 2.6 Boucher, Topaze, Raŋitoki, Kell Hand, and other small items

The 2019–2026 literature indicates that the extended corpus debate is active. Do not automatically accept or reject all such objects. Create a candidate record for each, with independent evidence fields and an explicit status: candidate, disputed, rejected, or accepted after review. Avoid double counting objects, alternate names, and publications about the same item.

## 3. Primary visual and archival sources

### 3.1 Smithsonian: William J. Thomson photograph collection

Smithsonian National Anthropological Archives, “William J. Thomson photograph collection of Easter Island Rongorongo boards,” NAA Photo Lot 75-13. Finding aid: https://www.si.edu/object/archives/sova-naa-photolot-75-13

- The finding aid identifies photographs of the Oar, Keiti, Aruku Kurenga, Mamari, Échancrée, Small Santiago, and Large Santiago.
- It says the photographs were probably collected by Thomson for his report *Te Pito Te Henua*.
- Usage conditions apply. Request access and rights information before reusing images.
- High-priority task: request high-resolution scans and item-level descriptions; compare photographs with Barthel tracings and modern object photographs, especially for destroyed/lost objects such as Keiti.

### 3.2 Barthel original scans, OCR, tables, and tracings

Kohaumotu's Barthel archive: https://www.kohaumotu.org/Rongorongo/Barthel/index.html

It provides an OCR text, scans of Barthel's 1958 thesis, tables of glyph forms, and tracings. The site warns that OCR can contain errors and recommends checking scans. This is a critical source for separating Barthel's written argument from his catalogue drawings and tracing evidence.

Tasks:
- Acquire the original scans and tables where access/rights permit.
- Preserve page and table identifiers.
- Compare OCR with page images before citing.
- Build a stable Barthel glyph catalogue dataset from the tables, not from OCR alone.
- Record whether each shape is an original tracing, a normalized drawing, or a later redraw.

### 3.3 CEIPP concordance and corrected numerical corpus

CEIPP/Kohaumotu concordance: https://kohaumotu.org/rongorongo_org/concord/index.html  
Digitized corpus documentation: https://kohaumotu.org/rongorongo_org/corpus/digit.html  
Current corpus viewer: https://www.kohaumotu.org/Rongorongo_new/views/index.php

The concordance page says it supersedes a 2001 version generated from late-1997 CEIPP files containing uncorrected errors, and that major texts were checked against Barthel's original rubbings and corrected by the CEIPP Rongorongo Commission. It also says the Commission was still processing Santiago Staff line 6 at the time of that page's statement.

Tasks:
- Preserve the exact current downloadable files and page snapshot.
- Find the concordance version/date and identify which texts/lines had been checked.
- Compare the corrected concordance with the corpus viewer and Barthel originals.
- Do not assume the online text is a single frozen version.

### 3.4 Kohaumotu / Spaelti legacy site

Legacy site and corpus resources: https://www.kohaumotu.org/Rongorongo/index.html

Contains XML corpus pages, Fischer SVG pages, a copy of the defunct rongorongo.org site, and discussion of corpus errors. The page notes copyright and historical update status. Use for version comparison and provenance; do not assume the old site is current or freely redistributable.

### 3.5 INSCRIBE 3D viewer

Main viewer: https://www.inscribercproject.com/Rongorongo.php  
3D viewer home: https://www.inscribercproject.com/3d_viewer_home.php

The viewer lists Rome-held Tahua, Aruku Kurenga, Mamari, and Échancrée, as well as Vienna objects. General terms state that models are copyrighted and restrict reproduction/publication/commercial use without written permission. Individual object pages can specify different licenses. For example, the Great and Small Vienna tablet pages report CC BY-NC-SA 4.0, while Rome tablet pages show museum copyright notices. Check each object page and its institution-specific terms; never assume one blanket license.

Tasks:
- Create an object-to-model index with page URL, museum, digitization date, resolution, geometry/texture method, and exact license.
- Use in-browser viewing for visual audit where permitted.
- Request written permission for high-resolution download, rehosting, redistribution, or publication where required.
- Record the exact model version used in any measurement.

## 4. Historical language and ethnographic sources

### 4.1 Rapa Nui Corpus

https://rapanui.polycorpora.org/ and https://rapanui.polycorpora.org/text

Compiled by Albert Davletshin, Artem Kozmin, and Evgeniya Korovina. The site says parallel texts retain original orthography and translations from original sources, and include texts published before 1941; it also warns that the materials contain errors and remain under construction.

Tasks:
- Build a source-level index of each text, original publication, date, genre, orthography, translator, and availability of a scan.
- Preserve raw text and normalized text as separate layers.
- Exclude or flag uncertain translations and duplicated text witnesses.
- Build separate historical and modern language models; do not blend without an explicit experiment.

### 4.2 Englert dictionary and oral texts

Kohaumotu provides an OCR/translation of Father Sebastian Englert's Rapa Nui dictionary. Treat OCR as a discovery aid, not a verified lexical source. Locate the original Spanish edition and check headwords and glosses against scans. The oral texts cited in decipherment proposals should be traced to their earliest available source, not merely copied from later quotations.

### 4.3 Thomson 1891

William J. Thomson, *Te Pito te Henua, or Easter Island* (1891): https://archive.org/details/tepitotehenuaor00thomgoog

Use original page images for text, vocabulary, tablet descriptions, and collection history. Pair the text with the Smithsonian Thomson photograph finding aid; do not assume all surviving images correspond exactly to the published illustrations.

### 4.4 Métraux, Routledge, and Englert

Acquire and index:
- Alfred Métraux, *Ethnology of Easter Island* (1940).
- Katherine Routledge, *The Mystery of Easter Island* (1919).
- Sebastian Englert, *La tierra de Hotu Matu'a* (1948) and dictionary material.

For each quoted oral text, retain the original language, transcription, translation, collector, informant if named, date/place of collection, and later editorial changes. Colonial collection context and translation history are part of the evidence.

## 5. Further object and collection research

### 5.1 Peter Arup collection, Oslo and Leipzig

Arne Perminow, “Peter Arup's Collection from Rapa Nui (Easter Island)” (2025), University of Oslo Museum of Cultural History: https://www.khm.uio.no/english/collections/rapanui/index.html

The catalogue describes 14 Rapa Nui objects collected by Captain Peter Arup in 1869 and donated in 1871; it records an exchange of seven objects with the Godeffroy Museum in 1878, with six now at the GRASSI Museum in Leipzig.

Tasks:
- Export or manually catalogue all 14 object records, images, dimensions, material, and provenance.
- Search GRASSI records for the six transferred objects.
- Do not classify any Arup item as Rongorongo without visible inscription evidence and specialist review.
- Search the associated accession registers and correspondence for the 1871 donation and 1878 exchange.

### 5.2 Broader museum survey

Build a complete object-location table from Horley (2021), Fischer (1997), museum catalogues, and the Smithsonian archive. At minimum, verify holdings and image permissions for:
- Congregation of the Sacred Hearts archives, Rome;
- Weltmuseum Wien / KHM, Vienna;
- GRASSI Museum für Völkerkunde zu Leipzig;
- Musée du quai Branly–Jacques Chirac, Paris;
- British Museum, London;
- Smithsonian National Museum of Natural History / National Anthropological Archives, Washington;
- Vatican and other ecclesiastical archives where historical collection records point;
- other institutions listed in the catalogues.

The list is a research checklist, not a claim that every institution currently holds an original inscribed object. Confirm object-level records before making that claim.

## 6. Critical evaluation of new decipherment claims

Every decipherment proposal, including those in this document, must be entered into a claim ledger with:
1. exact sign/object/line reference;
2. image or transcription witness used;
3. proposed grapheme segmentation;
4. proposed phonetic or semantic value;
5. linguistic source and historical date;
6. independent occurrences used to support the value;
7. occurrences used to generate the hypothesis;
8. held-out predictions;
9. counterexamples and contradictory contexts;
10. dependence on copied texts, editorial choices, or disputed objects;
11. reproducibility status and code/data availability.

### Required comparison set

- Butinov and Knorozov: early structural and rebus proposals.
- Pozdniakov and Pozdniakov: statistical/structural and phonetic proposals.
- Jacques Guy: Mamari lunar calendar and related structural analyses.
- Steven Fischer: cosmogonic and other proposed readings.
- Albert Davletshin: names, allographs, graphic variants, and cross-readings.
- Rafał Wieczorek: survey and grading of 80 decipherment proposals.
- Jacques Guy, Paul Horley, Tomi Melka, and other Mamari calendar analyses.
- Logan Ross (2026), Jessica Scott Dunn (2026), and all newer proposals identified in the bibliography.
- Korovina (2026): simple one-sign/one-syllable model as a restricted computational test, not a universal model of writing.

No proposal should be accepted because it produces a plausible narrative. The decisive question is whether it makes constrained, independent predictions that survive held-out tests.

## 7. Project work queue

### P0 — Secure primary evidence
- Obtain the missing Korovina proceedings PDF and Ferrara supplementary information.
- Obtain full-text PDFs and figures for the 2026 Boucher article and 2025 Topaze article through legitimate access.
- Request Smithsonian Thomson photographs and rights information.
- Acquire Barthel scans/tables and the latest CEIPP concordance; record versions and checksums.
- Download the Diener 2026 deposit, scripts, outputs, and exact inputs.
- Obtain latest Dunn and Ross preprint versions; archive metadata and checksums, respecting licenses.

### P1 — Build a defensible object register
- Reconcile the 25-item Kohaumotu core corpus with the 26-object CEIPP/Rochala counts and Horley/Fischer catalogues.
- Add Raŋitoki, Kell Hand, Topaze fragment, Boucher pendant, Lutz–Terasaki, and other proposed items to an extended candidate table.
- De-duplicate aliases and publications referring to the same physical item.
- Keep disputed items out of core-corpus statistical tests unless explicitly included as a sensitivity analysis.

### P2 — Reproduce existing computational work
- Korovina 2026 syllabic model.
- Diener 2026 null-tested structural audit.
- de Souza 2025 Text I/Gv/T statistical reassessment.
- Existing Rochala pipeline, as a prior-work audit only; do not copy code/data absent license permission.
- Test all results under alternate transcriptions and segmentation policies.

### P3 — Image-grounded paleography
- Compare Barthel tracings, Smithsonian historical photographs, Fischer photographs, Horley catalogue plates, and INSCRIBE models.
- Start with Keiti (destroyed), Mamari (calendar), Tahua, Aruku Kurenga, and Santiago Staff.
- Record damage, carving corrections, allography, orientation, and uncertain signs separately.

### P4 — Linguistic and interpretive tests
- Build source-verified historical Rapa Nui subcorpora.
- Reconstruct Davletshin cross-readings and Wieczorek's proposal inventory.
- Audit Mamari calendar proposals against independent historical lunar-night lists.
- Test all new decipherment proposals using held-out occurrences and counterexamples.

### P5 — Provenance, community, and publication ethics
- Seek guidance from Rapa Nui scholars, cultural institutions, and knowledge holders.
- Do not treat colonial-era transcriptions as transparent or complete records of Rapa Nui knowledge.
- Respect image/model licenses and museum access conditions.
- Publish raw observations, annotation decisions, and uncertainty; separate them from interpretation.

## 8. Explicit limitations of this audit

This is a discovery and planning document, not a completed exhaustive review of every item ever published or every museum holding. Some sources were identified from abstracts, catalogues, and repository metadata; full texts and original artefacts still need inspection. All new objects remain candidates until verified. Search completeness is not proof that no further sources exist.
