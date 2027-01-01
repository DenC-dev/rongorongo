#!/usr/bin/env python3
"""
a_ch4_r_ch1_and_global_text_families_audit.py
---------------------------------------------
Wave 71 (Frontier Wave 10) Audit 2:
1. Forensic alignment of A_ch4 (Aa06-Ab03) <-> R_ch1 (Ra01-Rb05) (the second
   high-Z chapter pair from Wave 69, cos=0.6358, Z=+3.40): tests shared 3/4-stem
   formulas vs. 1,000x permutation null and top enriched stems.
2. Exhaustive pan-corpus scan of ALL 990 cross-tablet chapter pairs (45
   unsupervised chapters from Wave 68) for exact shared 3-stem and 4-stem
   passages, mapping 100% of canonical cross-tablet text families in DEDUP_TABS.

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/a_ch4_r_ch1_and_global_text_families_audit.py
"""
import collections
import json
import math
import os
import random
import statistics

from phonetic_complement_and_rebus_audit import (
    CEIPP_DIR,
    DEDUP_TABS,
    parse_ceipp_file_fixed,
)
from stem_paradigm_kober_grid_audit import (
    canon_atom,
    split_stem_suffix,
)

random.seed(42)

SEG_JSON = "results/MACRO_DISCOURSE_SEGMENTATION_AUDIT.json"
OUT_JSON = "results/A_CH4_R_CH1_AND_GLOBAL_TEXT_FAMILIES_AUDIT.json"


def load_tablet_seq(tab):
    fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
    fp = os.path.join(CEIPP_DIR, fn)
    seq = []
    if not os.path.exists(fp):
        return seq
    for l in parse_ceipp_file_fixed(fp):
        lid = l["line_id"]
        for idx, b in enumerate(l["blocks"]):
            ra = [a for a in b.split(".") if a and a != "0"]
            if not ra:
                continue
            ca = [canon_atom(a) for a in ra]
            st, sfx = split_stem_suffix(ca)
            seq.append((lid, idx, st))
    return seq


def ngrams(stems, k):
    return set(tuple(stems[i : i + k]) for i in range(len(stems) - k + 1))


def perm_test_pair(s1, s2, k=3, n_iter=1000):
    obs = len(ngrams(s1, k) & ngrams(s2, k))
    null = []
    a = list(s1)
    b = list(s2)
    for _ in range(n_iter):
        random.shuffle(a)
        random.shuffle(b)
        null.append(len(ngrams(a, k) & ngrams(b, k)))
    nm = statistics.mean(null)
    ns = statistics.pstdev(null) or 1e-9
    z = (obs - nm) / ns
    emp_p = (sum(1 for x in null if x >= obs) + 1) / (n_iter + 1)
    return {
        "observed": obs,
        "null_mean": round(nm, 2),
        "null_sd": round(ns, 2),
        "z": round(z, 2),
        "emp_p": round(emp_p, 4),
    }


def main():
    os.makedirs("results", exist_ok=True)
    with open(SEG_JSON, "r", encoding="utf-8") as f:
        seg = json.load(f)

    # Reconstruct exact 45 chapters from Wave 68 segmentation JSON
    chapters = {}
    corpus_stems = collections.Counter()
    total_corpus_blocks = 0

    for tab in sorted(DEDUP_TABS):
        seq = load_tablet_seq(tab)
        if not seq:
            continue
        total_corpus_blocks += len(seq)
        for _, _, st in seq:
            corpus_stems[st] += 1
        if tab not in seg.get("tablet_boundaries", {}):
            continue
        bnds = seg["tablet_boundaries"][tab].get("top_boundaries", [])
        peaks = sorted({p["pos"] for p in bnds if p["z_vs_null"] >= 2.0})
        cuts = [0] + peaks + [len(seq)]
        for ci in range(len(cuts) - 1):
            sub = seq[cuts[ci] : cuts[ci + 1]]
            if len(sub) < 25:
                continue
            cid = f"{tab}_ch{ci + 1}"
            chapters[cid] = {
                "tab": tab,
                "start": sub[0][0],
                "end": sub[-1][0],
                "n": len(sub),
                "stems": [r[2] for r in sub],
                "loci": [(r[0], r[1]) for r in sub],
            }

    # 1. Forensic A_ch4 <-> R_ch1 audit
    a_id, r_id = "A_ch4", "R_ch1"
    ar_3 = perm_test_pair(chapters[a_id]["stems"], chapters[r_id]["stems"], k=3, n_iter=1000)
    ar_4 = perm_test_pair(chapters[a_id]["stems"], chapters[r_id]["stems"], k=4, n_iter=1000)
    shared_3_ar = sorted(ngrams(chapters[a_id]["stems"], 3) & ngrams(chapters[r_id]["stems"], 3))
    shared_4_ar = sorted(ngrams(chapters[a_id]["stems"], 4) & ngrams(chapters[r_id]["stems"], 4))

    # Enriched stems in A_ch4 + R_ch1 vs rest of corpus
    ar_counts = collections.Counter(chapters[a_id]["stems"]) + collections.Counter(chapters[r_id]["stems"])
    ar_total = chapters[a_id]["n"] + chapters[r_id]["n"]
    rest_total = total_corpus_blocks - ar_total
    a_set = set(chapters[a_id]["stems"])
    r_set = set(chapters[r_id]["stems"])
    enriched_ar = []
    for st, c in ar_counts.items():
        if c < 5 or st not in a_set or st not in r_set:
            continue
        rest_c = corpus_stems[st] - c
        rate_in = (c + 0.5) / (ar_total + 1.0)
        rate_out = (rest_c + 0.5) / (rest_total + 1.0)
        fc = math.log2(rate_in / rate_out)
        enriched_ar.append({
            "stem": st,
            "ar_count": c,
            "a_count": chapters[a_id]["stems"].count(st),
            "r_count": chapters[r_id]["stems"].count(st),
            "rest_count": rest_c,
            "log2_fc": round(fc, 2),
        })
    enriched_ar.sort(key=lambda x: (-x["log2_fc"], -x["ar_count"]))

    # 2. Exhaustive cross-tablet chapter pair scan (all pairs with different tablets)
    cids = sorted(chapters.keys())
    ng3 = {cid: ngrams(chapters[cid]["stems"], 3) for cid in cids}
    ng4 = {cid: ngrams(chapters[cid]["stems"], 4) for cid in cids}

    pair_hits = []
    total_cross_pairs = 0
    for i in range(len(cids)):
        for j in range(i + 1, len(cids)):
            c1, c2 = cids[i], cids[j]
            if chapters[c1]["tab"] == chapters[c2]["tab"]:
                continue
            total_cross_pairs += 1
            s3 = ng3[c1] & ng3[c2]
            s4 = ng4[c1] & ng4[c2]
            if len(s4) >= 1 or len(s3) >= 3:
                pair_hits.append({
                    "ch1": f"{c1} ({chapters[c1]['start']}-{chapters[c1]['end']})",
                    "ch2": f"{c2} ({chapters[c2]['start']}-{chapters[c2]['end']})",
                    "shared_3stems": len(s3),
                    "shared_4stems": len(s4),
                    "sample_4stems": [" - ".join(x) for x in sorted(s4)[:5]],
                    "sample_3stems": [" - ".join(x) for x in sorted(s3)[:5]],
                })

    pair_hits.sort(key=lambda x: (-x["shared_4stems"], -x["shared_3stems"]))

    # Connected components of pairs with >= 1 shared 4-stem OR >= 4 shared 3-stems
    adj = collections.defaultdict(set)
    for p in pair_hits:
        if p["shared_4stems"] >= 1 or p["shared_3stems"] >= 4:
            u = p["ch1"].split()[0]
            v = p["ch2"].split()[0]
            adj[u].add(v)
            adj[v].add(u)

    visited = set()
    families = []
    for node in sorted(adj.keys()):
        if node in visited:
            continue
        comp = []
        q = [node]
        visited.add(node)
        while q:
            cur = q.pop()
            comp.append(cur)
            for nxt in sorted(adj[cur]):
                if nxt not in visited:
                    visited.add(nxt)
                    q.append(nxt)
        families.append(sorted(comp))
    families.sort(key=lambda x: -len(x))

    out = {
        "n_chapters_scanned": len(chapters),
        "n_cross_tablet_pairs_scanned": total_cross_pairs,
        "a_ch4_vs_r_ch1": {
            "a_ch4_range": f"{chapters[a_id]['start']}-{chapters[a_id]['end']} (n={chapters[a_id]['n']})",
            "r_ch1_range": f"{chapters[r_id]['start']}-{chapters[r_id]['end']} (n={chapters[r_id]['n']})",
            "shared_3stems_vs_null": ar_3,
            "shared_4stems_vs_null": ar_4,
            "shared_3stems": [" - ".join(x) for x in shared_3_ar],
            "shared_4stems": [" - ".join(x) for x in shared_4_ar],
            "top_10_enriched_shared_stems": enriched_ar[:10],
        },
        "global_cross_tablet_chapter_hits_count": len(pair_hits),
        "top_20_cross_tablet_chapter_pairs": pair_hits[:20],
        "canonical_text_families_connected_components": families,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 71.2: A_ch4 <-> R_ch1 & GLOBAL CROSS-TABLET TEXT FAMILIES AUDIT ===")
    print(f"Chapters scanned: {len(chapters)} | Cross-tablet pairs: {total_cross_pairs}")
    print(f"A_ch4 <-> R_ch1 3-stems: {ar_3}")
    print(f"A_ch4 <-> R_ch1 4-stems: {ar_4}")
    print("Top enriched shared stems in A_ch4 + R_ch1:")
    for e in enriched_ar[:8]:
        print(f"  stem {e['stem']:8s}: A={e['a_count']:2d}, R={e['r_count']:2d}, rest={e['rest_count']:3d} | log2FC={e['log2_fc']:+.2f}")
    print(f"\nGlobal cross-tablet pairs with >=1 4-stem or >=3 3-stems: {len(pair_hits)}")
    for p in pair_hits[:12]:
        print(f"  {p['ch1']:24s} <-> {p['ch2']:24s} | 4-stems={p['shared_4stems']} | 3-stems={p['shared_3stems']} | ex={p['sample_4stems'][:2]}")
    print("\nCanonical text families (connected components):", families)


if __name__ == "__main__":
    main()
