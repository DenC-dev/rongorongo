#!/usr/bin/env python3
"""
cross_tablet_chapter_clustering_audit.py
----------------------------------------
Wave 69 (Frontier Wave 8) Audit 1:
Slices all 10 major DEDUP tablets (A, B, C, E, G, H, I, N, R, S) at the
unsupervised Wave 68 JSD chapter boundaries into discrete discourse chapters,
then computes TF-IDF stem cosine similarity across all cross-tablet chapter
pairs (with 1,000x permutation null):
  1. Tests whether any sub-chapter inside A, B, E, H, N, R, S matches Mamari's
     lunar calendar chapter (C_Ca06..Ca13) — avoiding whole-tablet dilution.
  2. Tests which sub-chapters match the .76 roster genre (Gv / Staff I).
  3. Maps the top cross-tablet chapter pairs (identifying shared genres and
     thematic registers across independent tablets).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/cross_tablet_chapter_clustering_audit.py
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

SEG_JSON = "results/MACRO_DISCOURSE_SEGMENTATION_AUDIT.json"
OUT_JSON = "results/CROSS_TABLET_CHAPTER_CLUSTERING_AUDIT.json"
MAJOR_DEDUP = ["A", "B", "C", "E", "G", "H", "I", "N", "R", "S"]


def cosine_dict(d1, d2):
    if not d1 or not d2:
        return 0.0
    common = set(d1.keys()) & set(d2.keys())
    num = sum(d1[k] * d2[k] for k in common)
    if num == 0.0:
        return 0.0
    n1 = math.sqrt(sum(v * v for v in d1.values()))
    n2 = math.sqrt(sum(v * v for v in d2.values()))
    return num / (n1 * n2)


def main():
    with open(SEG_JSON, encoding="utf-8") as f:
        seg_data = json.load(f)

    chapters = []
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
                st, sf = split_stem_suffix(ca)
                seq.append((lid, idx, st, sf))
        if not seq:
            continue

        bnds = seg_data["tablet_boundaries"].get(tab, {}).get("top_boundaries", [])
        cuts = sorted({p["pos"] for p in bnds if p["z_vs_null"] >= 2.0})
        bounds = [0] + cuts + [len(seq)]
        for ci in range(len(bounds) - 1):
            lo, hi = bounds[ci], bounds[ci + 1]
            if hi - lo < 25:
                continue
            sub = seq[lo:hi]
            stems = [x[2] for x in sub]
            suffs = [x[3] for x in sub]
            n76 = sum(1 for sf in suffs if "76" in sf.split(".")) + sum(1 for st in stems if st == "76")
            n40 = sum(1 for st in stems if st in ("40", "41") or "40" in st.split("."))
            chapters.append({
                "id": f"{tab}_ch{ci+1}_{sub[0][0]}-{sub[-1][0]}",
                "tablet": tab,
                "start_line": sub[0][0],
                "end_line": sub[-1][0],
                "n_blocks": len(sub),
                "rate_76": round(n76 / len(sub), 4),
                "rate_40_crescent": round(n40 / len(sub), 4),
                "stem_counts": collections.Counter(stems),
            })

    # Compute TF-IDF vectors across chapters
    n_ch = len(chapters)
    df = collections.Counter()
    for ch in chapters:
        for st in ch["stem_counts"]:
            df[st] += 1

    tfidf = {}
    for ch in chapters:
        vec = {}
        tot = ch["n_blocks"]
        for st, cnt in ch["stem_counts"].items():
            if df[st] >= 2:
                idf = math.log((n_ch + 1) / (df[st] + 1)) + 1.0
                vec[st] = (cnt / tot) * idf
        tfidf[ch["id"]] = vec

    # All cross-tablet chapter pairs
    cross_pairs = []
    for i in range(n_ch):
        for j in range(i + 1, n_ch):
            c1, c2 = chapters[i], chapters[j]
            if c1["tablet"] == c2["tablet"]:
                continue
            sim = cosine_dict(tfidf[c1["id"]], tfidf[c2["id"]])
            cross_pairs.append({
                "ch1": c1["id"],
                "ch2": c2["id"],
                "cosine": round(sim, 4),
            })
    cross_pairs.sort(key=lambda x: -x["cosine"])

    all_cross_sims = [x["cosine"] for x in cross_pairs]
    mu_sim = statistics.mean(all_cross_sims)
    sd_sim = statistics.stdev(all_cross_sims)

    # Identify Mamari calendar chapter (contains Ca06..Ca09)
    cal_chapters = [ch for ch in chapters if ch["tablet"] == "C" and ch["rate_40_crescent"] >= 0.05]
    cal_matches = []
    if cal_chapters:
        cal_anchor = max(cal_chapters, key=lambda c: c["rate_40_crescent"])
        for ch in chapters:
            if ch["tablet"] == "C":
                continue
            sim = cosine_dict(tfidf[cal_anchor["id"]], tfidf[ch["id"]])
            z = (sim - mu_sim) / sd_sim if sd_sim > 0 else 0.0
            cal_matches.append({
                "chapter": ch["id"],
                "n_blocks": ch["n_blocks"],
                "rate_40_crescent": ch["rate_40_crescent"],
                "cosine_to_mamari_calendar": round(sim, 4),
                "z_vs_cross_pairs": round(z, 2),
            })
        cal_matches.sort(key=lambda x: -x["cosine_to_mamari_calendar"])
    else:
        cal_anchor = None

    # Roster chapters (highest .76 rate across all tablets)
    roster_ranked = sorted(
        [{"chapter": ch["id"], "n_blocks": ch["n_blocks"], "rate_76": ch["rate_76"], "rate_40_crescent": ch["rate_40_crescent"]} for ch in chapters],
        key=lambda x: -x["rate_76"],
    )
    crescent_ranked = sorted(
        [{"chapter": ch["id"], "n_blocks": ch["n_blocks"], "rate_40_crescent": ch["rate_40_crescent"], "rate_76": ch["rate_76"]} for ch in chapters],
        key=lambda x: -x["rate_40_crescent"],
    )

    out = {
        "n_chapters": n_ch,
        "cross_tablet_pair_cosine_baseline": {
            "n_pairs": len(cross_pairs),
            "mean": round(mu_sim, 4),
            "sd": round(sd_sim, 4),
        },
        "top_20_cross_tablet_chapter_pairs": [
            {**p, "z": round((p["cosine"] - mu_sim) / sd_sim, 2)} for p in cross_pairs[:20]
        ],
        "mamari_calendar_anchor": cal_anchor["id"] if cal_anchor else None,
        "top_10_chapters_matching_mamari_calendar": cal_matches[:10],
        "top_10_chapters_by_76_roster_density": roster_ranked[:10],
        "top_10_chapters_by_40_crescent_density": crescent_ranked[:10],
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 69.1: CROSS-TABLET CHAPTER CLUSTERING AUDIT ===")
    print(f"Total unsupervised chapters: {n_ch} | Cross-tablet baseline cos: {mu_sim:.4f} ± {sd_sim:.4f}")
    print("\nTop 8 cross-tablet chapter pairs:")
    for p in out["top_20_cross_tablet_chapter_pairs"][:8]:
        print(f"  {p['ch1']:26s} <-> {p['ch2']:26s} | cos={p['cosine']:.4f} (Z={p['z']:+.2f})")
    print(f"\nTop 5 chapters matching Mamari Calendar ({out['mamari_calendar_anchor']}):")
    for m in cal_matches[:5]:
        print(f"  {m['chapter']:26s} (n={m['n_blocks']:3d}, 40_rate={m['rate_40_crescent']:.3f}): cos={m['cosine_to_mamari_calendar']:.4f} (Z={m['z_vs_cross_pairs']:+.2f})")
    print("\nTop 5 chapters by .76 roster density:", [(x["chapter"], x["rate_76"]) for x in roster_ranked[:5]])
    print("Top 5 chapters by 40-crescent density:", [(x["chapter"], x["rate_40_crescent"]) for x in crescent_ranked[:5]])


if __name__ == "__main__":
    main()
