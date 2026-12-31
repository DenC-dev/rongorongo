# Annotation Guide

## 1. General rule

Record what is visible and what a source claims separately. Do not let an interpretation determine the transcription that is then used to support that same interpretation.

## 2. Required identifiers

Every record should identify, where known:
- object identifier and source-specific alternate name;
- side/face;
- line or sequence;
- occurrence order within that line;
- image or edition reference;
- source transcription layer.

If a location cannot be established, leave it unknown and explain why. Do not invent line numbers.

## 3. Sign and segmentation fields

Use distinct fields for:
- raw source token;
- source sign number or label;
- proposed internal grapheme ID;
- alternative grapheme IDs;
- segmentation status;
- visual description;
- damage/legibility status.

A compound or ligature should not be split merely because a source's font or transcription convention makes it convenient.

## 4. Uncertainty labels

Recommended controlled values:

- `clear`: form is sufficiently legible for the stated transcription purpose;
- `uncertain`: visible form admits more than one plausible identification;
- `damaged`: physical damage obscures part of the form;
- `illegible`: no defensible sign identification can be made;
- `editorial`: supplied or reconstructed by an editor rather than directly observed;
- `not_applicable`: field does not apply.

These labels describe the evidence state, not a numeric probability.

## 5. Confidence

If numerical confidence is used, define the scale and the target judgment. Do not combine visual, graphemic, phonetic, and semantic confidence into one score.

## 6. Alternative readings

Store competing readings as separate, attributed annotations. Each should include:
- author/source;
- exact location;
- proposed reading;
- rationale;
- evidence cited;
- known counterevidence;
- whether the proposal makes testable predictions elsewhere.

## 7. Image handling

Retain stable source URLs or repository identifiers, access dates, rights statements, and image checksums when permitted. Do not commit copyrighted scans or photographs unless the license or permission clearly allows redistribution. Prefer metadata and links when rights are uncertain.

## 8. Cultural review

Do not publish restricted, sacred, or culturally sensitive material without appropriate consultation. Include Rapa Nui perspectives and expertise in decisions about terminology, interpretation, and dissemination.
