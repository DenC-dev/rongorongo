#!/usr/bin/env python3
"""
suffix_chain_list_extractor_audit.py
------------------------------------
Wave 68 (Frontier Wave 7) Audit 1:
Dissects the massive Wave 67 consecutive suffix-chaining signal:
  - .3  -> .3  (Z = +24.86)
  - .10 -> .10 (Z = +6.82)
  - .6  -> .6  (Z = +6.24)
Tests the decisive grammatical question:
  Are consecutive `.X -> .X` chains made of DISTINCT stems (`A.X - B.X - C.X`,
  i.e., a true enumeration / list / grammatical agreement marker) or IDENTICAL
  stems (`A.X - A.X`, i.e., reduplication/emphasis)?
Benchmarks distinct-stem vs. identical-stem pair rates against a 1,000x
permutation null, extracts the longest chains verbatim with tablet/line IDs,
and computes within-chain stem co-occurrence (semantic list clusters).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/suffix_chain_list_extractor_audit.py
"""
import collections
import json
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

OUT_JSON = "results/SUFFIX_CHAIN_LIST_EXTRACTOR_AUDIT.json"
CHAIN_SUFFS = ["3", "10", "6", "76", "1"]


def main():
    tab_streams = {}
    for tab in DEDUP_TABS:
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
                ls = sf.split(".")[-1] if sf != "BARE" else "BARE"
                seq.append((lid, idx, ".".join(ca), st, ls))
        if seq:
            tab_streams[tab] = seq

    results = {}
    for s in CHAIN_SUFFS:
        runs = []
        adj_same = 0
        adj_diff = 0
        adj_fig_fig = 0
        adj_geo_geo = 0
        adj_cross = 0
        tab_counts = collections.Counter()
        co_stems = collections.Counter()
        all_stems_with_s = []

        for tab, seq in tab_streams.items():
            i = 0
            n = len(seq)
            while i < n:
                if seq[i][4] == s:
                    all_stems_with_s.append(seq[i][3])
                    j = i + 1
                    while j < n and seq[j][4] == s:
                        all_stems_with_s.append(seq[j][3])
                        j += 1
                    rlen = j - i
                    if rlen >= 2:
                        stems = [seq[k][3] for k in range(i, j)]
                        blks = [seq[k][2] for k in range(i, j)]
                        tab_counts[tab] += 1
                        runs.append({
                            "tablet": tab,
                            "start_line": seq[i][0],
                            "start_idx": seq[i][1],
                            "length": rlen,
                            "unique_stems": len(set(stems)),
                            "stems": stems,
                            "blocks": blks,
                        })
                        for k in range(len(stems) - 1):
                            a, b = stems[k], stems[k + 1]
                            if a == b:
                                adj_same += 1
                            else:
                                adj_diff += 1
                                pair = tuple(sorted([a, b]))
                                co_stems[pair] += 1
                            fa, fb = is_fig(a.split(".")[0]), is_fig(b.split(".")[0])
                            if fa and fb:
                                adj_fig_fig += 1
                            elif (not fa) and (not fb):
                                adj_geo_geo += 1
                            else:
                                adj_cross += 1
                    i = j
                else:
                    i += 1

        # 1,000x null: randomly pair stems drawn from all_stems_with_s to test if
        # identical-stem vs distinct-stem adjacency is enriched vs random pairing
        tot_adj = adj_same + adj_diff
        null_same = []
        if tot_adj > 0 and len(all_stems_with_s) >= 2:
            for _ in range(1000):
                same_c = 0
                for _k in range(tot_adj):
                    a, b = random.sample(all_stems_with_s, 2)
                    if a == b:
                        same_c += 1
                null_same.append(same_c)
            mu = statistics.mean(null_same)
            sd = statistics.stdev(null_same) if len(null_same) > 1 else 0.0
            z_same = (adj_same - mu) / sd if sd > 0 else 0.0
            p_same_ge = (sum(1 for x in null_same if x >= adj_same) + 1) / 1001.0
        else:
            mu = sd = z_same = 0.0
            p_same_ge = 1.0

        runs.sort(key=lambda r: (-r["length"], -r["unique_stems"]))
        results[s] = {
            "n_runs_ge2": len(runs),
            "max_run_length": runs[0]["length"] if runs else 0,
            "total_adjacent_pairs": tot_adj,
            "distinct_stem_pairs": adj_diff,
            "distinct_stem_rate": round(adj_diff / tot_adj, 4) if tot_adj else None,
            "identical_stem_pairs": adj_same,
            "identical_stem_null_mean": round(mu, 2),
            "identical_stem_z": round(z_same, 2),
            "identical_stem_emp_p_ge": round(p_same_ge, 4),
            "graphic_class_pairs": {
                "FIG_FIG": adj_fig_fig,
                "GEO_GEO": adj_geo_geo,
                "CROSS": adj_cross,
            },
            "runs_by_tablet": dict(tab_counts.most_common()),
            "top_10_cooccurring_distinct_stem_pairs": [
                {"pair": list(p), "count": c} for p, c in co_stems.most_common(10)
            ],
            "top_12_longest_chains": runs[:12],
        }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("=== WAVE 68.1: SUFFIX-CHAIN LIST EXTRACTOR AUDIT ===")
    for s in CHAIN_SUFFS:
        r = results[s]
        print(f"  .{s:2s}: runs={r['n_runs_ge2']:2d} (max={r['max_run_length']:2d}) | pairs={r['total_adjacent_pairs']:2d} | DISTINCT={r['distinct_stem_pairs']} ({str(round(r['distinct_stem_rate']*100,1))+'%' if r['distinct_stem_rate'] is not None else 'NA'}) | SAME={r['identical_stem_pairs']} (null={r['identical_stem_null_mean']}, Z={r['identical_stem_z']:+.2f}) | class={r['graphic_class_pairs']}")
        for ch in r["top_12_longest_chains"][:3]:
            print(f"      {ch['tablet']}:{ch['start_line']} (len={ch['length']}, uniq={ch['unique_stems']}): {' - '.join(ch['blocks'])}")


if __name__ == "__main__":
    main()
