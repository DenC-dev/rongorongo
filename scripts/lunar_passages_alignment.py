#!/usr/bin/env python3
"""
lunar_passages_alignment.py
Extracts and aligns the non-Mamari lunar/crescent passages on H (Hv10-Hv11,
plus P/Q parallels), A (Ab06-Ab07), B (Bv02), and R (Ra02) against Mamari
Ca06-Ca09 to test whether they share Mamari's calendar-marker grammar
(375, 378, 390, 41, 670, 8.78.711, 74.40).
"""
import os
import json
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/LUNAR_PASSAGES_ALIGNMENT.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed

CAL_MARKERS = {"375", "378", "390", "40", "41", "42", "670", "711", "78", "8", "74", "741", "742"}

def main():
    corpus = {}
    for fn in sorted(os.listdir(CEIPP_DIR)):
        if fn.endswith(".html"):
            tab = fn.split("_")[0]
            corpus[tab] = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, fn))

    targets = [
        ("C", ["Ca06", "Ca07", "Ca08", "Ca09"]),
        ("H", ["Hv10", "Hv11"]),
        ("P", ["Pv10", "Pv11", "Pv09"]),
        ("Q", ["Qv09", "Qv10", "Qv11"]),
        ("A", ["Ab06", "Ab07"]),
        ("B", ["Bv02"]),
        ("R", ["Ra02"]),
    ]

    report = {}
    print("=== LUNAR / CRESCENT PASSAGE ALIGNMENT VS. MAMARI (Ca06-Ca09) ===")
    for tab, lids in targets:
        tab_recs = []
        for l in corpus.get(tab, []):
            if l["line_id"] in lids:
                at = l["atoms"]
                markers_found = collections.Counter(a for a in at if a in CAL_MARKERS)
                cres = sum(markers_found[x] for x in ("40", "41", "42"))
                # Check specifically for Mamari calendar-frame signs: 375, 378, 390, 670, 711, 74
                mam_hits = {k: markers_found[k] for k in ("375", "378", "390", "670", "711", "74", "8") if markers_found[k] > 0}
                print(f"\n[{tab} {l['line_id']}] ({len(l['blocks'])} blocks, {cres} crescents) | Mamari markers: {mam_hits}")
                # Print compact block window around crescents
                c_idxs = [i for i, b in enumerate(l["blocks"]) if any(x in b.split(".") for x in ("40", "41", "42"))]
                if c_idxs:
                    lo = max(0, c_idxs[0] - 3)
                    hi = min(len(l["blocks"]), c_idxs[-1] + 4)
                    seg = " - ".join(l["blocks"][lo:hi])
                    print(f"  Span: {seg[:260]}{' ...' if len(seg) > 260 else ''}")
                tab_recs.append({"line": l["line_id"], "blocks": len(l["blocks"]), "crescents": cres, "mamari_markers": mam_hits})
        report[tab] = tab_recs

    # Check if 375 appears ANYWHERE else in the 26-object corpus!
    print("\n=== FULL 26-OBJECT CONCORDANCE OF MAMARI CALENDAR MARKERS 375, 378, 390 ===")
    for sign in ("375", "378", "390"):
        occs = []
        for tab in sorted(corpus):
            for l in corpus[tab]:
                for i, b in enumerate(l["blocks"]):
                    if sign in b.split("."):
                        ctx = " - ".join(l["blocks"][max(0,i-2):min(len(l["blocks"]),i+4)])
                        occs.append((tab, l["line_id"], ctx))
        print(f"Sign {sign}: {len(occs)} total occurrences across {sorted({t for t,_,_ in occs})}")
        for tab, lid, ctx in occs[:8]:
            print(f"  [{tab} {lid}] {ctx}")

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"\nSaved {OUT_JSON}")

if __name__ == "__main__":
    main()
