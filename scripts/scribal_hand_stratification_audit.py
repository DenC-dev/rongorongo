#!/usr/bin/env python3
"""
scribal_hand_stratification_audit.py
Measures per-tablet orthographic/paleographic fingerprints across all major
CEIPP tablets (A, B, C, D, E, G, H, I, K, N, P, Q, R, S, T):
  - Allograph preference ratios: 400/(400+600), 2/(2+21), 6/(6+64),
    200/(200+300), 604/(604+606), 70/(70+71), 280/(280+290)
  - Ligature fusion rate (mean atoms/block, % multi-atom blocks)
  - HEAD->SUFF rate (excluding .76)
  - Pairwise orthographic distance & nearest scribal-school neighbor per tablet
"""
import os
import json
import math
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/SCRIBAL_HAND_STRATIFICATION_AUDIT.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed

TABS = ["A", "B", "C", "D", "E", "G", "H", "I", "K", "N", "P", "Q", "R", "S", "T"]
PAIRS = [("400", "600"), ("2", "21"), ("6", "64"), ("200", "300"), ("604", "606"), ("70", "71"), ("280", "290")]

def is_fig(a):
    return a.isdigit() and int(a) >= 200

def main():
    profiles = {}
    for tab in TABS:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        lines = parse_ceipp_file_fixed(fp)
        atom_c = collections.Counter()
        n_blocks = 0
        n_multi = 0
        tot_atoms = 0
        head_suff_ok = 0
        head_suff_tot = 0

        for l in lines:
            for blk in l["blocks"]:
                atoms = [a for a in blk.split(".") if a and a != "0"]
                if not atoms:
                    continue
                n_blocks += 1
                tot_atoms += len(atoms)
                if len(atoms) >= 2:
                    n_multi += 1
                    # HEAD->SUFF excl .76: FIG before GEO or non-76 compound
                    a_no76 = [a for a in atoms if a != "76"]
                    if len(a_no76) >= 2:
                        if is_fig(a_no76[0]) != is_fig(a_no76[-1]):
                            head_suff_tot += 1
                            if is_fig(a_no76[0]) and not is_fig(a_no76[-1]):
                                head_suff_ok += 1
                for a in atoms:
                    atom_c[a] += 1

        ratios = {}
        for a, b in PAIRS:
            ca, cb = atom_c[a], atom_c[b]
            ratios[f"{a}/{a}+{b}"] = round(ca / (ca + cb), 3) if (ca + cb) >= 3 else None

        profiles[tab] = {
            "n_blocks": n_blocks,
            "mean_atoms_per_block": round(tot_atoms / max(1, n_blocks), 3),
            "multi_atom_pct": round(100 * n_multi / max(1, n_blocks), 1),
            "fig_before_geo_pct": round(100 * head_suff_ok / max(1, head_suff_tot), 1) if head_suff_tot else None,
            "allograph_ratios": ratios,
            "count_400_600": [atom_c["400"], atom_c["600"]],
            "count_200_300": [atom_c["200"], atom_c["300"]],
            "count_6_64": [atom_c["6"], atom_c["64"]],
        }

    # Compute pairwise L1 distance across available allograph ratios + fusion rate
    nearest = {}
    for t1 in profiles:
        dists = []
        p1 = profiles[t1]
        for t2 in profiles:
            if t1 == t2:
                continue
            p2 = profiles[t2]
            diffs = [abs(p1["mean_atoms_per_block"] - p2["mean_atoms_per_block"])]
            for k in p1["allograph_ratios"]:
                v1, v2 = p1["allograph_ratios"][k], p2["allograph_ratios"][k]
                if v1 is not None and v2 is not None:
                    diffs.append(abs(v1 - v2))
            if len(diffs) >= 3:
                dists.append((t2, round(sum(diffs) / len(diffs), 3), len(diffs) - 1))
        dists.sort(key=lambda x: x[1])
        nearest[t1] = dists[:3]

    print("=== SCRIBAL-HAND & ORTHOGRAPHIC-SCHOOL STRATIFICATION (15 TABLETS) ===")
    print(f"  {'Tab':3s} {'Blks':>5s} {'A/Blk':>5s} {'Multi%':>6s} {'FIG>GEO':>7s} | {'400/(4+6)':>9s} {'200/(2+3)':>9s} {'6/(6+64)':>8s} | Nearest Schools")
    for t in TABS:
        p = profiles[t]
        r = p["allograph_ratios"]
        fmt = lambda v: f"{v:5.2f}" if v is not None else "  n/a"
        fg = f"{p['fig_before_geo_pct']:5.1f}%" if p["fig_before_geo_pct"] is not None else "   n/a"
        nb = ", ".join(f"{x[0]}({x[1]:.2f})" for x in nearest[t][:3])
        print(f"  {t:3s} {p['n_blocks']:5d} {p['mean_atoms_per_block']:5.2f} {p['multi_atom_pct']:5.1f}% {fg:>7s} | "
              f"    {fmt(r['400/400+600'])}     {fmt(r['200/200+300'])}    {fmt(r['6/6+64'])} | {nb}")

    os.makedirs(os.path.dirname(OUT_JSON) or ".", exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump({"tablet_profiles": profiles, "nearest_scribal_neighbors": nearest}, f, indent=2)
    print(f"\nSaved -> {OUT_JSON}")

if __name__ == "__main__":
    main()
