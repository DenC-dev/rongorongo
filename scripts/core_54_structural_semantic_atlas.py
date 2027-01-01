#!/usr/bin/env python3
"""
core_54_structural_semantic_atlas.py
Builds a unified 54-Sign Structural-Semantic Atlas across the deduplicated
26-object CEIPP corpus (DEDUP_TABS), combining:
  - Pozdniakov distinctive-feature reduction + verified allograph merges
    (400=600, 2=21, 700=710, 254=256, 430=431, 48=49, 8=81, 6=64, 280=290,
     405=605, 10=52=62, 50=132, 604=606, 70=71)
  - Slot positional profile (standalone, initial, medial, final) & functional role
  - Top locked Slot-2 attachments / heads
  - Genre enrichment (log2 fold-change across Calendar C, Roster I/Gv/T, Ritual Chants A/B/E/H/R/S)
  - Top-3 distributional semantic neighbors (+/-2 window cosine similarity)
"""
import os
import json
import math
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/CORE_54_STRUCTURAL_SEMANTIC_ATLAS.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed
from pozdniakov_feature_reduction_audit import decompose_pozdniakov

DEDUP_TABS = [
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "J",
    "L", "M", "N", "O", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"
]

ALLOGRAPH_MAP = {
    "600": "400", "21": "2", "710": "700", "256": "254",
    "431": "430", "49": "48", "81": "8", "64": "6", "290": "280",
    "605": "405", "52": "10", "62": "10", "132": "50",
    "606": "604", "71": "70"
}

def norm(a: str) -> str:
    return ALLOGRAPH_MAP.get(a, a)

def cosine(c1, c2):
    if not c1 or not c2:
        return 0.0
    if len(c1) > len(c2):
        c1, c2 = c2, c1
    dot = sum(v * c2[k] for k, v in c1.items() if k in c2)
    if dot == 0:
        return 0.0
    return dot / (math.sqrt(sum(v*v for v in c1.values())) * math.sqrt(sum(v*v for v in c2.values())))

def main():
    counts = collections.Counter()
    pos_counts = collections.defaultdict(lambda: [0, 0, 0, 0])  # standalone, init, med, final
    head_to_suf = collections.defaultdict(collections.Counter)
    suf_to_head = collections.defaultdict(collections.Counter)
    ctx = collections.defaultdict(collections.Counter)
    genre_counts = {"CALENDAR": collections.Counter(), "ROSTER": collections.Counter(), "CHANT": collections.Counter()}
    genre_totals = collections.Counter()

    for tab in DEDUP_TABS:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        for l in parse_ceipp_file_fixed(fp):
            lid = l["line_id"]
            if tab == "C" and lid in ("Ca06", "Ca07", "Ca08", "Ca09"):
                g = "CALENDAR"
            elif tab in ("I", "T") or (tab == "G" and lid.startswith("Gv")):
                g = "ROSTER"
            elif tab in ("A", "B", "C", "E", "H", "R", "S"):
                g = "CHANT"
            else:
                g = None

            line_atoms = []
            for blk in l["blocks"]:
                raw_atoms = [a for a in blk.split(".") if a and a != "0"]
                # Apply Pozdniakov feature decomposition + verified allograph map
                dec = []
                for ra in raw_atoms:
                    for p in decompose_pozdniakov(ra)[1]:
                        dec.append(norm(p))
                if not dec:
                    continue
                if len(dec) == 1:
                    pos_counts[dec[0]][0] += 1
                else:
                    pos_counts[dec[0]][1] += 1
                    for m in dec[1:-1]:
                        pos_counts[m][2] += 1
                    pos_counts[dec[-1]][3] += 1
                    for s in dec[1:]:
                        head_to_suf[dec[0]][s] += 1
                        suf_to_head[s][dec[0]] += 1
                for a in dec:
                    counts[a] += 1
                    line_atoms.append(a)
                    if g:
                        genre_counts[g][a] += 1
                        genre_totals[g] += 1

            for i, a in enumerate(line_atoms):
                if i > 0: ctx[a][f"L1:{line_atoms[i-1]}"] += 1
                if i > 1: ctx[a][f"L2:{line_atoms[i-2]}"] += 1
                if i + 1 < len(line_atoms): ctx[a][f"R1:{line_atoms[i+1]}"] += 1
                if i + 2 < len(line_atoms): ctx[a][f"R2:{line_atoms[i+2]}"] += 1

    total_tokens = sum(counts.values())
    top54 = [s for s, _ in counts.most_common(54)]
    cov54 = sum(counts[s] for s in top54) / max(1, total_tokens)

    atlas = []
    for rank, s in enumerate(top54, 1):
        c = counts[s]
        p = pos_counts[s]
        ptot = sum(p) or 1
        st, ini, med, fin = [round(x / ptot, 3) for x in p]
        if st >= 0.50:
            role = "FREE_ROOT"
        elif ini >= 0.50:
            role = "BOUND_HEAD"
        elif fin >= 0.50:
            role = "BOUND_SUFFIX"
        else:
            role = "MIXED_FLEXIBLE"

        # Genre log2 fold-change vs corpus baseline
        base_rate = (c + 0.5) / (total_tokens + 1.0)
        g_enrich = {}
        for g in ("CALENDAR", "ROSTER", "CHANT"):
            grate = (genre_counts[g][s] + 0.5) / (genre_totals[g] + 1.0)
            g_enrich[g] = round(math.log2(grate / base_rate), 2)
        dom_genre = max(g_enrich, key=g_enrich.get)

        # Top-3 semantic neighbors among top-54
        nbrs = []
        for other in top54:
            if other == s:
                continue
            sim = cosine(ctx[s], ctx[other])
            nbrs.append((other, round(sim, 3)))
        nbrs.sort(key=lambda x: -x[1])

        atlas.append({
            "rank": rank,
            "sign": s,
            "count": c,
            "share_pct": round(100 * c / total_tokens, 2),
            "graphic_class": "FIG" if (s.isdigit() and int(s) >= 200) else "GEO",
            "role": role,
            "pos_st_in_me_fi": [st, ini, med, fin],
            "top3_sufs_taken": head_to_suf[s].most_common(3),
            "top3_heads_attached_to": suf_to_head[s].most_common(3),
            "genre_log2_fc": g_enrich,
            "dominant_genre": dom_genre,
            "top3_neighbors": nbrs[:3],
        })

    role_dist = collections.Counter(r["role"] for r in atlas)
    genre_dist = collections.Counter(r["dominant_genre"] for r in atlas)
    print(f"=== 54-SIGN STRUCTURAL-SEMANTIC ATLAS (DEDUP_TABS, N={total_tokens}, top-54 cov={cov54*100:.1f}%) ===")
    print("  Role breakdown:", dict(role_dist))
    print("  Dominant genre breakdown:", dict(genre_dist))
    print("\n  Top 20 Core Signs:")
    for r in atlas[:20]:
        print(f"  #{r['rank']:2d} {r['sign']:>4s} ({r['graphic_class']}, n={r['count']:4d}, {r['share_pct']:4.1f}%) | "
              f"{r['role']:14s} pos={r['pos_st_in_me_fi']} | genre={r['dominant_genre']:8s}({r['genre_log2_fc'][r['dominant_genre']]:+.2f}) "
              f"| nbrs={r['top3_neighbors'][:2]}")

    # Highlight strongest genre-specific markers (log2 FC >= +1.5)
    print("\n  Strongest Genre-Enriched Core Signs (log2 FC >= +1.5):")
    for g in ("CALENDAR", "ROSTER", "CHANT"):
        hits = [(r["sign"], r["genre_log2_fc"][g], r["role"]) for r in atlas if r["genre_log2_fc"][g] >= 1.2]
        hits.sort(key=lambda x: -x[1])
        print(f"    {g:8s}: {hits[:8]}")

    os.makedirs(os.path.dirname(OUT_JSON) or ".", exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump({
            "total_tokens": total_tokens,
            "top54_coverage": round(cov54, 4),
            "role_counts": dict(role_dist),
            "genre_counts": dict(genre_dist),
            "atlas_54": atlas,
        }, f, indent=2)
    print(f"\nSaved -> {OUT_JSON}")

if __name__ == "__main__":
    main()
