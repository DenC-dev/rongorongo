#!/usr/bin/env python3
"""
cross_tablet_formulaic_network_audit.py
---------------------------------------
Wave 67 (Frontier Wave 6) Audit 3:
Pan-corpus (all 26 CEIPP objects A..Z) formulaic network and hidden-parallel
discovery after verified allograph collapse + optional-suffix stripping:
  1. Mines all 3-stem and 4-stem formulas recurring across >= 2 DEDUP tablets,
     benchmarked against a 1,000x within-tablet stem-order permutation null.
  2. Builds the full 26-object shared-3-stem formula network, specifically
     testing whether minor fragments (J, L, M, O, T, U, V, W, X, Y, Z) lock
     onto major tablets once scribal allographs and optional suffixes are
     normalized away.

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/cross_tablet_formulaic_network_audit.py
"""
import collections
import glob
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
    split_stem_suffix,
)

random.seed(42)

OUT_JSON = "results/CROSS_TABLET_FORMULAIC_NETWORK_AUDIT.json"
MINOR_FRAGS = {"J", "L", "M", "O", "T", "U", "V", "W", "X", "Y", "Z"}


def load_all_26_stem_streams():
    streams = {}
    for fp in sorted(glob.glob(os.path.join(CEIPP_DIR, "*.html"))):
        bn = os.path.basename(fp)
        tab = bn.split("_")[0]
        if len(tab) != 1 or not tab.isalpha():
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
                seq.append((lid, idx, st, ".".join(ca)))
        if seq:
            streams[tab] = seq
    return streams


def count_cross_tablet_ngrams(tab_stems, k=3):
    gram_tabs = collections.defaultdict(set)
    for tab, seq in tab_stems.items():
        for i in range(len(seq) - k + 1):
            gram_tabs[tuple(seq[i : i + k])].add(tab)
    return {g: tabs for g, tabs in gram_tabs.items() if len(tabs) >= 2}


def main():
    all_streams = load_all_26_stem_streams()
    dedup_stems = {t: [x[2] for x in all_streams[t]] for t in DEDUP_TABS if t in all_streams}

    # 1. Cross-tablet 3-stem and 4-stem formulas on DEDUP_TABS vs 1,000x null
    obs_3 = count_cross_tablet_ngrams(dedup_stems, 3)
    obs_4 = count_cross_tablet_ngrams(dedup_stems, 4)

    N_PERM = 1000
    null_3 = []
    null_4 = []
    for _ in range(N_PERM):
        perm_tabs = {}
        for t, seq in dedup_stems.items():
            p = seq[:]
            random.shuffle(p)
            perm_tabs[t] = p
        null_3.append(len(count_cross_tablet_ngrams(perm_tabs, 3)))
        null_4.append(len(count_cross_tablet_ngrams(perm_tabs, 4)))

    def summarize(obs_n, nulls):
        mu = statistics.mean(nulls)
        sd = statistics.stdev(nulls) if len(nulls) > 1 else 0.0
        z = (obs_n - mu) / sd if sd > 0 else 0.0
        p = (sum(1 for x in nulls if x >= obs_n) + 1) / (len(nulls) + 1)
        return {
            "observed": obs_n,
            "null_mean": round(mu, 2),
            "null_sd": round(sd, 2),
            "z": round(z, 2),
            "emp_p": round(p, 4),
        }

    # Rank top universal 3-stem and 4-stem formulas across DEDUP_TABS
    top_3 = sorted(
        [(list(g), sorted(tabs), len(tabs)) for g, tabs in obs_3.items()],
        key=lambda x: (-x[2], x[0]),
    )[:25]
    top_4 = sorted(
        [(list(g), sorted(tabs), len(tabs)) for g, tabs in obs_4.items()],
        key=lambda x: (-x[2], x[0]),
    )[:25]

    # 2. Full 26-object shared 3-stem links, especially minor fragments -> major tablets
    all_stems_only = {t: [x[2] for x in seq] for t, seq in all_streams.items()}
    all_3 = count_cross_tablet_ngrams(all_stems_only, 3)

    pair_shared_3 = collections.Counter()
    frag_links = collections.defaultdict(list)
    for g, tabs in all_3.items():
        tlist = sorted(tabs)
        for i in range(len(tlist)):
            for j in range(i + 1, len(tlist)):
                pair_shared_3[(tlist[i], tlist[j])] += 1
        # Check if any minor fragment shares this 3-stem formula with a major tablet
        frags = [t for t in tlist if t in MINOR_FRAGS]
        majors = [t for t in tlist if t not in MINOR_FRAGS]
        if frags and majors:
            for fr in frags:
                frag_links[fr].append({
                    "formula_3stem": list(g),
                    "matched_majors": majors,
                })

    # Deduplicate and rank minor-fragment anchors
    frag_summary = {}
    for fr in sorted(MINOR_FRAGS):
        if fr not in all_streams:
            continue
        hits = frag_links.get(fr, [])
        major_counts = collections.Counter()
        for h in hits:
            for m in h["matched_majors"]:
                major_counts[m] += 1
        frag_summary[fr] = {
            "n_blocks": len(all_streams[fr]),
            "n_shared_3stem_formulas_with_majors": len(hits),
            "top_matched_majors": major_counts.most_common(5),
            "sample_formulas": hits[:5],
        }

    out = {
        "n_objects_loaded": len(all_streams),
        "dedup_tablets": sorted(dedup_stems.keys()),
        "dedup_cross_tablet_3stem_vs_1000x_null": summarize(len(obs_3), null_3),
        "dedup_cross_tablet_4stem_vs_1000x_null": summarize(len(obs_4), null_4),
        "top_25_universal_3stem_formulas": [
            {"formula": g, "tablets": t, "n_tablets": n} for g, t, n in top_3
        ],
        "top_25_universal_4stem_formulas": [
            {"formula": g, "tablets": t, "n_tablets": n} for g, t, n in top_4
        ],
        "top_25_tablet_pairs_by_shared_3stems": [
            {"pair": f"{a}-{b}", "shared_3stems": c}
            for (a, b), c in pair_shared_3.most_common(25)
        ],
        "minor_fragment_anchors_after_collapse": frag_summary,
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 67.3: PAN-CORPUS FORMULAIC NETWORK AUDIT ===")
    print(f"Objects loaded: {len(all_streams)} | DEDUP 3-stem formulas: {out['dedup_cross_tablet_3stem_vs_1000x_null']}")
    print(f"DEDUP 4-stem formulas: {out['dedup_cross_tablet_4stem_vs_1000x_null']}")
    print("Top 8 universal 3-stem formulas:")
    for item in out["top_25_universal_3stem_formulas"][:8]:
        print(f"  {' - '.join(item['formula']):20s} ({item['n_tablets']} tabs: {item['tablets']})")
    print("\nMinor fragment anchors (>=1 shared 3-stem with major tablets):")
    for fr, info in frag_summary.items():
        if info["n_shared_3stem_formulas_with_majors"] > 0:
            print(f"  {fr} ({info['n_blocks']:3d} blks): {info['n_shared_3stem_formulas_with_majors']:2d} formulas -> {info['top_matched_majors']}")


if __name__ == "__main__":
    main()
