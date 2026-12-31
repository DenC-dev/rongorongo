# Download and acquisition workflow

Run `python scripts/acquire_sources.py` from the repository root. Direct files are saved to `research_materials/downloads/`; a local JSON log records status, byte count, and SHA-256. This material folder is intended to remain untracked.

## Handling rules

- A public URL is not a redistribution license. Verify the exact version's terms.
- The script treats landing pages as manual tasks, not as downloadable source files.
- Horley (2009) is publicly hosted, but no redistribution license has been verified; keep any copy local.
- INSCRIBE 3D models are not included. Published terms restrict reuse; request written permission before downloading/rehosting.
- CEIPP transcription and sign catalogue data require careful provenance and rights review; public access is not blanket redistribution permission.
- Vanvyve's 2026 thesis PDF is embargoed until 2027-06-30. Do not bypass the embargo.

## Validation

1. Confirm file type and completeness.
2. Record version, URL, access date, byte count, and SHA-256.
3. Inspect archives before extraction and reject path traversal entries.
4. Preserve original filenames and page numbering.
5. Separate source data, derived data, and annotations.
6. Maintain explicit crosswalks among Barthel, Fischer, CEIPP, Spaelti XML, and Horley readings.
