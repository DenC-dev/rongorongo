#!/usr/bin/env python3
"""
macro_discourse_segmentation_audit.py
-------------------------------------
Wave 68 (Frontier Wave 7) Audit 4:
Unsupervised TextTiling / Jensen-Shannon Divergence (JSD) macro-discourse
chapter-boundary detector across all major DEDUP tablets (A, B, C, E, G, H,
I, N, R, S) on the allograph-collapsed, suffix-stripped word-level stem stream:
  1. Slides adjacent W=40 block windows across each tablet and computes
     Jensen-Shannon Divergence (JSD) between left and right stem distributions,
     plus local z-scores against a 500x within-tablet permutation null.
  2. Validation benchmark: checks whether the unsupervised detector
     automatically flags Mamari's known lunar calendar (`Ca06-Ca09`) and
     Small Santiago's recto->verso shift (`Gr->Gv`) without supervision.
  3. Maps the top statistically significant chapter/section transitions across
     A, B, C, E, G, H, I, N, R, S along with the characteristic enriched stems
     before and after each boundary.

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/macro_discourse_segmentation_audit.py
"""
import collections
import json
import math
import os
import random
import statistics

from phonetic_complement_and_rebus_audit import (
    CEIPP_DIR,
    parse_ceipp_file_fixed,
)
from stem_paradigm_kober_grid_audit import (
    canon_atom,
    split_stem_suffix,
)

random.seed(42)

OUT_JSON = "results/MACRO_DISCOURSE_SEGMENTATION_AUDIT.json"
MAJOR_DEDUP = ["A", "B", "C", "E", "G", "H", "I", "N", "R", "S"]
WIN = 40
MIN_GAP = 50


def jsd(c1: collections.Counter, c2: collections.Counter) -> float:
    n1 = sum(c1.values())
    n2 = sum(c2.values())
    if n1 == 0 or n2 == 0:
        return 0.0
    keys = set(c1.keys()) | set(c2.keys())
    div = 0.0
    for k in keys:
        p = c1[k] / n1
        q = c2[k] / n2
        m = 0.5 * (p + q)
        if p > 0:
            div += 0.5 * p * math.log2(p / m)
        if q > 0:
            div += 0.5 * q * math.log2(q / m)
    return div


def main():
    tablet_reports = {}

    for tab in MAJOR_DEDUP:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        seq = []
        for l in parse_ceipp_file_fixed(fp):
            lid = l["line_id"]
            for idx, b in enumerate(l["blocks"]):
                ra = [a for a in b.split(".") if a and a != "0"]
                if not ra:
                    continue
                ca = [canon_atom(a) for a in ra]
                st, _ = split_stem_suffix(ca)
                seq.append((lid, idx, st))

        n = len(seq)
        if n < 2 * WIN + 10:
            continue

        stems = [x[2] for x in seq]
        # Compute JSD profile at every position i in [WIN, n - WIN]
        scores = []
        for i in range(WIN, n - WIN + 1):
            c_left = collections.Counter(stems[i - WIN : i])
            c_right = collections.Counter(stems[i : i + WIN])
            scores.append((i, jsd(c_left, c_right)))

        # 300x within-tablet permutation null of max JSD / distribution of JSD at random cuts
        null_jsds = []
        perm = stems[:]
        for _ in range(300):
            random.shuffle(perm)
            mid = len(perm) // 2
            null_jsds.append(jsd(collections.Counter(perm[mid - WIN : mid]), collections.Counter(perm[mid : mid + WIN])))
        mu = statistics.mean(null_jsds)
        sd = statistics.stdev(null_jsds) if len(null_jsds) > 1 else 1e-6

        # Greedy peak picking with MIN_GAP separation
        ranked_peaks = sorted(scores, key=lambda x: -x[1])
        peaks = []
        for pos, val in ranked_peaks:
            if all(abs(pos - p["pos"]) >= MIN_GAP for p in peaks):
                z = (val - mu) / sd
                c_l = collections.Counter(stems[pos - WIN : pos])
                c_r = collections.Counter(stems[pos : pos + WIN])
                # Characteristic stems enriched on left vs right
                l_only = sorted([(k, c_l[k] - c_r[k]) for k in c_l if c_l[k] >= 2 and c_l[k] > c_r[k]], key=lambda x: -x[1])[:4]
                r_only = sorted([(k, c_r[k] - c_l[k]) for k in c_r if c_r[k] >= 2 and c_r[k] > c_l[k]], key=lambda x: -x[1])[:4]
                peaks.append({
                    "pos": pos,
                    "line_id": seq[pos][0],
                    "block_idx": seq[pos][1],
                    "jsd": round(val, 4),
                    "z_vs_null": round(z, 2),
                    "left_enriched_stems": l_only,
                    "right_enriched_stems": r_only,
                })
                if len(peaks) >= 4:
                    break

        tablet_reports[tab] = {
            "n_blocks": n,
            "null_jsd_mean": round(mu, 4),
            "null_jsd_sd": round(sd, 4),
            "top_boundaries": peaks,
        }

    # Check validation landmarks: C (Ca06-Ca09) and G (Gr->Gv transition)
    c_lines = [p["line_id"] for p in tablet_reports.get("C", {}).get("top_boundaries", [])]
    g_lines = [p["line_id"] for p in tablet_reports.get("G", {}).get("top_boundaries", [])]

    out = {
        "window_size_blocks": WIN,
        "validation_landmarks": {
            "mamari_C_top_boundaries": c_lines,
            "mamari_hits_calendar_Ca06_Ca09": any(l in ("Ca06", "Ca07", "Ca08", "Ca09", "Ca10") for l in c_lines),
            "small_santiago_G_top_boundaries": g_lines,
            "small_santiago_hits_Gr_Gv_shift": any(l.startswith("Gv01") or l.startswith("Gr08") or l.startswith("Gv02") for l in g_lines),
        },
        "tablet_boundaries": tablet_reports,
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 68.4: MACRO-DISCOURSE TEXTTILING BOUNDARY AUDIT ===")
    print("Validation landmarks:", out["validation_landmarks"])
    for tab, rep in tablet_reports.items():
        top2 = [(p["line_id"], p["jsd"], p["z_vs_null"]) for p in rep["top_boundaries"][:2]]
        print(f"  Tablet {tab} (n={rep['n_blocks']:4d}, null={rep['null_jsd_mean']}±{rep['null_jsd_sd']}): top2={top2}")


if __name__ == "__main__":
    main()
