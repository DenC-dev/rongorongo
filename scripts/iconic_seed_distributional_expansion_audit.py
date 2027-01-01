#!/usr/bin/env python3
"""
iconic_seed_distributional_expansion_audit.py
---------------------------------------------
Wave 68 (Frontier Wave 7) Audit 2:
Word-level PPMI distributional neighborhood expansion around 10 high-consensus
iconic Rongorongo logogram seeds on the Wave 67 word-level stripped-stem stream
(DEDUP_TABS, window = +/-2 blocks):
  Seeds:
    700 (ika / fish), 71 (honu / turtle), 280 (moko / lizard),
    40 (mahina / crescent moon), 400 (manu / bird), 200 (tangata / human),
    63 (toki / adze), 380 (seated figure w/ staff), 670 (henua/ritual?),
    730 (palm/plant?)
Tests:
  1. Which abstract/geometric (GEO) and figurative (FIG) stems share the
     highest PPMI cosine neighborhood with each iconic seed?
  2. Does the known marine/fauna triad (700-71-280) and calendar/ritual pair
     (40-670) tighten after allograph collapse + suffix stripping, vs. a 1,000x
     random-stem-pair null?

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/iconic_seed_distributional_expansion_audit.py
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
    is_fig,
    split_stem_suffix,
)

random.seed(42)

OUT_JSON = "results/ICONIC_SEED_DISTRIBUTIONAL_EXPANSION_AUDIT.json"

ICONIC_SEEDS = {
    "700": "FISH (ika)",
    "71": "TURTLE (honu)",
    "280": "LIZARD (moko)",
    "40": "MOON (mahina)",
    "400": "BIRD (manu)",
    "200": "HUMAN (tangata)",
    "63": "ADZE (toki)",
    "380": "SEATED_STAFF",
    "670": "CALENDAR_ASSOCIATE",
    "730": "PLANT_PALM",
}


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
    streams = []
    stem_freq = collections.Counter()
    for tab in DEDUP_TABS:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        for l in parse_ceipp_file_fixed(fp):
            seq = []
            for b in l["blocks"]:
                ra = [a for a in b.split(".") if a and a != "0"]
                if not ra:
                    continue
                ca = [canon_atom(a) for a in ra]
                st, _ = split_stem_suffix(ca)
                seq.append(st)
                stem_freq[st] += 1
            if seq:
                streams.append(seq)

    # Build +/-2 directional context co-occurrence counts for stems with freq >= 8
    active_stems = sorted([st for st, c in stem_freq.items() if c >= 8])
    active_set = set(active_stems)

    ctx_counts = collections.defaultdict(collections.Counter)
    ctx_totals = collections.Counter()
    stem_ctx_totals = collections.Counter()
    grand_total = 0

    for seq in streams:
        n = len(seq)
        for i, st in enumerate(seq):
            if st not in active_set:
                continue
            for d in (-2, -1, 1, 2):
                j = i + d
                if 0 <= j < n:
                    ck = f"{d:+d}:{seq[j]}"
                    ctx_counts[st][ck] += 1
                    ctx_totals[ck] += 1
                    stem_ctx_totals[st] += 1
                    grand_total += 1

    # Compute PPMI vectors
    ppmi_vecs = {}
    for st in active_stems:
        vec = {}
        st_tot = stem_ctx_totals[st]
        if st_tot == 0:
            continue
        for ck, cnt in ctx_counts[st].items():
            pmi = math.log2((cnt * grand_total) / (st_tot * ctx_totals[ck]))
            if pmi > 0:
                vec[ck] = pmi
        ppmi_vecs[st] = vec

    # 1. Expand each iconic seed into top-8 overall and top-5 GEO neighbors
    expansions = {}
    for seed, gloss in ICONIC_SEEDS.items():
        if seed not in ppmi_vecs:
            continue
        svec = ppmi_vecs[seed]
        scored = []
        for other in active_stems:
            if other == seed:
                continue
            c = cosine_dict(svec, ppmi_vecs[other])
            if c > 0:
                scored.append({
                    "stem": other,
                    "class": "FIG" if is_fig(other.split(".")[0]) else "GEO",
                    "freq": stem_freq[other],
                    "ppmi_cosine": round(c, 4),
                })
        scored.sort(key=lambda x: -x["ppmi_cosine"])
        geo_only = [x for x in scored if x["class"] == "GEO"][:5]
        expansions[seed] = {
            "gloss": gloss,
            "freq": stem_freq[seed],
            "top_8_neighbors": scored[:8],
            "top_5_geo_neighbors": geo_only,
        }

    # 2. Check marine/fauna triad (700, 71, 280) and calendar pair (40, 670) vs 1,000x random active stem pairs
    triad_pairs = [("700", "71"), ("700", "280"), ("71", "280")]
    triad_cos = {
        f"{a}-{b}": round(cosine_dict(ppmi_vecs.get(a, {}), ppmi_vecs.get(b, {})), 4)
        for a, b in triad_pairs
    }
    obs_triad_mean = statistics.mean(triad_cos.values())
    cal_cos = round(cosine_dict(ppmi_vecs.get("40", {}), ppmi_vecs.get("670", {})), 4)

    null_pair_cos = []
    null_triad_means = []
    for _ in range(1000):
        a, b, c = random.sample(active_stems, 3)
        c1 = cosine_dict(ppmi_vecs[a], ppmi_vecs[b])
        c2 = cosine_dict(ppmi_vecs[a], ppmi_vecs[c])
        c3 = cosine_dict(ppmi_vecs[b], ppmi_vecs[c])
        null_pair_cos.append(c1)
        null_triad_means.append((c1 + c2 + c3) / 3.0)

    triad_mu = statistics.mean(null_triad_means)
    triad_sd = statistics.stdev(null_triad_means)
    triad_z = (obs_triad_mean - triad_mu) / triad_sd if triad_sd > 0 else 0.0
    triad_p = (sum(1 for x in null_triad_means if x >= obs_triad_mean) + 1) / 1001.0

    pair_mu = statistics.mean(null_pair_cos)
    pair_sd = statistics.stdev(null_pair_cos)
    cal_z = (cal_cos - pair_mu) / pair_sd if pair_sd > 0 else 0.0
    cal_p = (sum(1 for x in null_pair_cos if x >= cal_cos) + 1) / 1001.0

    out = {
        "n_active_stems_ge8": len(active_stems),
        "marine_fauna_triad_test": {
            "pairs": triad_cos,
            "observed_mean_cosine": round(obs_triad_mean, 4),
            "null_mean": round(triad_mu, 4),
            "null_sd": round(triad_sd, 4),
            "z": round(triad_z, 2),
            "emp_p": round(triad_p, 4),
        },
        "calendar_40_670_test": {
            "observed_cosine": cal_cos,
            "null_mean": round(pair_mu, 4),
            "null_sd": round(pair_sd, 4),
            "z": round(cal_z, 2),
            "emp_p": round(cal_p, 4),
        },
        "seed_expansions": expansions,
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 68.2: ICONIC SEED DISTRIBUTIONAL EXPANSION ===")
    print(f"Active stems (>=8): {len(active_stems)}")
    print("Marine/Fauna Triad (700-71-280):", out["marine_fauna_triad_test"])
    print("Calendar Pair (40-670):", out["calendar_40_670_test"])
    for seed, info in expansions.items():
        top4 = [(x["stem"], x["class"], x["ppmi_cosine"]) for x in info["top_8_neighbors"][:4]]
        top2g = [(x["stem"], x["ppmi_cosine"]) for x in info["top_5_geo_neighbors"][:2]]
        print(f"  {seed:3s} ({info['gloss']:18s}, n={info['freq']:3d}): top4={top4} | topGEO={top2g}")


if __name__ == "__main__":
    main()
