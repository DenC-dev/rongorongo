# Research Acquisition Register

**Updated:** 2026-12-31

This register distinguishes sources that are immediately accessible from sources that require purchase, library access, author permission, or an embargo release. "Accessible" does not imply redistribution rights.

| Resource | Type | Access status | Project use | Action |
|---|---|---|---|---|
| Korovina 2026 LT4HALA paper | Peer-reviewed proceedings paper | Open proceedings/PDF | Benchmark replication | Download paper; extract exact methods, tables, parameters |
| Ferrara et al. 2024 | Open-access journal article | Open access; PMC copy | Dating, materials, 3D methodology | Download article and supplements; inspect object table |
| Wieczorek 2025 | Journal article | Publisher DOI; author copy may be requested | Proposal inventory | Obtain full text and appendices; transcribe all 80 proposals |
| de Souza 2025 | Journal article | Publisher DOI; dataset open | Statistical reassessment | Download paper; clone/inspect associated Zenodo and GitHub data |
| de Souza 2024 dataset | Code/data | Zenodo DOI | Replication | Download archive; record checksum and license |
| Horley 2009 | Journal article | Public PDF located | Paleography and corrections | Download PDF; extract cited tablet passages |
| Melka 2009 corpus paper | Journal article | Metadata/abstract open; full text may require access | Corpus design | Obtain via library or author |
| Melka 2009 linearity paper | Journal article | Metadata/abstract open | Structural observations | Obtain via library or author |
| Harris & Melka 2011, Parts I–II | Journal articles | Publisher access may be restricted | Mamari sequence proposal | Obtain through library; inspect source texts |
| Valério 2024 | Book chapter | Publisher access may be restricted | Mamari lunar calendar | Obtain chapter; compare calendar sequence and criteria |
| Horley 2021 catalogue | Book | Purchase/library | Object-level reference | Obtain physical or licensed digital copy |
| Barthel 1958 | Book | Library/rare-book access | Sign catalogue and legacy numbering | Obtain full copy; map catalogue conventions |
| Fischer 1997 | Book | OUP/library | Historical corpus and transcription | Obtain full copy; compare transcription layer |
| Thomson 1891 | Historical report | Public text and digitized scan | Historical texts, vocabulary, object history | Download scan; retain page references |
| Routledge 1919 | Historical monograph | Public domain text | Oral traditions and historical context | Download eBook; annotate source-critical caveats |
| Métraux 1940 | Ethnography | Library; selected corpus texts online | Historical Rapa Nui texts | Obtain full book; identify relevant oral texts |
| Englert 1948 | Historical/linguistic source | Digitized catalogue and partial preview | Oral text and language references | Obtain full text through library |
| Kieviet 2017 grammar | Linguistic reference | Open access via Zenodo | Rapa Nui phonology and grammar | Download and cite version |
| Rapa Nui Corpus | Language corpus | Public online, under construction | Historical language model | Download/record corpus snapshot; annotate source, genre, orthography |
| CEIPP corpus | Inscription corpus | Public website; legacy format | Primary transcription layer | Archive exact source files, parse format, record checksum |
| RR-corpus XML | Inscription corpus | Public GitHub repository; license unclear | Independent transcription layer | Contact maintainer; inspect README and metadata before reuse |
| INSCRIBE 3D models | 3D artifact data | Viewer public; restrictive terms | Image-based epigraphy | Use viewer; request written permission for file reuse |
| Vanvyve 2026 thesis | Master's thesis | PDF embargo until 2027-06-30 | Computer-vision segmentation | Request copy from author/supervisor; otherwise wait |
| Rochala computational repo | Code and reports | Public repository; license unclear | Prior-work comparison | Read and cite; do not copy code until rights confirmed |
| Rongopy | Code and data | Public; GPL-3.0 repository | Alternative encoding and ML baseline | Clone and audit code/data; preserve license obligations |
| Santiago Staff analysis | Code and data | Public GitHub and Zenodo | Focused statistical replication | Download release and reproduce notebook |

## Acquisition update (2026-12-31)

Added a reproducible local acquisition script, source manifest, and handling guide:
- `scripts/acquire_sources.py`
- `data/ACQUISITION_MANIFEST.csv`
- `docs/DOWNLOAD_AND_ACQUIRE.md`

The script targets the de Souza 2024 Zenodo archive, Ferrara et al. 2024 full text, Horley 2009 hosted PDF, and Routledge's public-domain text. Landing-page resources are flagged for manual acquisition. No download is claimed until a local acquisition log records its checksum.

## Downloading and archival rules

1. Save papers and public-domain historical works as research materials only where their terms permit.
2. Keep copyrighted PDFs out of the public Git repository unless redistribution is explicitly allowed.
3. Store metadata, DOI/URL, access date, and SHA-256 checksum for each local file.
4. Preserve the source filename and original page numbering.
5. Record whether the file is complete, a preprint, a publisher version, a scan, or only an abstract.
6. Keep a separate log of unsuccessful access attempts and requests to authors/libraries.


## Acquisition update: user-supplied files (2026-12-31)

Two source files were received and checked locally.

- **de Souza 2024 Santiago Staff archive**: `santiago-staff-master.zip`, 3,608,838 bytes. MD5 `3850170ed83327c9d2054670158e9d12`, matching the Zenodo record. SHA-256 `db0ff921861c16491ae2c4a153052c1f7fc63e47abc923028154c5cdc8552680`. ZIP integrity test passed; 31 entries. The archive contains the authors' notebook, source modules, stanza transcriptions, a glyph encoding table, figures, and name lists. The archive is held locally for analysis; it has not been committed to this repository.
- **Ferrara et al. 2024 article**: `content.pdf`, 1,513,294 bytes, 10 pages. SHA-256 `a2d703f8dd15695c650d2e394123516ccd1485875b2fa86aef7c24387f8d55bf`. The ETH cover sheet identifies the article as CC BY 4.0. The received PDF contains the article, not the supplementary information files. The PDF has not been committed to this repository.

A first execution of the Santiago Staff authors' published notebook workflow is documented in `analysis/SANTIAGO_STAFF_REPLICATION.md`. This is a reproduction of selected computations in the supplied code archive, not yet an independent replication of the separate 2025 de Souza paper.


## Expanded research sweep (2026-12-31)

New source leads and audit targets:
- Diener 2026 null-tested structural audit of Text I and T (Zenodo DOI 10.5281/zenodo.23030356; CC BY 4.0).
- Ross 2026 “Deciphering Rongorongo” (Zenodo DOI 10.5281/zenodo.19355299; preprint; proprietary method inputs reported).
- Scott Dunn 2026 “The Decipherment of RongoRongo” (latest located Zenodo version 12, DOI 10.5281/zenodo.22922060; preprint).
- López 2026 AI-assisted visual analysis of three Mamari glyphs (DOI 10.22259/2642-8237.0601002; exploratory qualitative study).
- Schoch & Melka 2019/2020 Raŋitoki bark-cloth papers; Melka & Schoch 2021 Lutz–Terasaki fragment; 2025 Topaze stick fragment; 2026 Boucher pendant.
- Smithsonian William J. Thomson photograph collection, NAA Photo Lot 75-13.
- Kohaumotu's Barthel scans/tables/tracings and CEIPP concordance, which states that its later concordance superseded a 2001 error-containing version.
- INSCRIBE individual object pages, including newly digitized Vienna tablets. Licensing must be checked per object page; general viewer terms are restrictive, while individual Vienna pages list CC BY-NC-SA 4.0.

See `docs/EXPANDED_RESEARCH_AUDIT_2026-12-31.md` and `data/EXTENDED_CORPUS_CANDIDATES.csv`. New objects are provisional candidates, not silently added to the core corpus.


## Acquisition status audit (2026-12-31)

A detailed per-source status audit is maintained in [ACQUISITION_STATUS_2026-12-31.md](ACQUISITION_STATUS_2026-12-31.md). It distinguishes:
- full texts read through the browser from files actually downloaded to disk;
- open-access endpoints from verified local copies;
- bibliographic leads from confirmed full-text access;
- online museum metadata from acquired object images;
- sources requiring library access, author requests, or archival appointments.

During the latest pass, direct file downloads of Horley 2009, Lastilla et al. 2021, and Korovina 2026 failed because the working container could not resolve external hosts. The Korovina 2026 seven-page PDF was fully readable in the browser; the Lastilla repository exposes an open-access PDF; Horley's PDF endpoint is publicly indexed. These are not recorded as local downloads. Existing user-provided Santiago Staff and Ferrara files remain the only locally verified research acquisitions recorded above.
