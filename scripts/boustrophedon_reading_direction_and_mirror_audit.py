#!/usr/bin/env python3
"""
boustrophedon_reading_direction_and_mirror_audit.py
---------------------------------------------------
Wave 69 (Frontier Wave 8) Audit 3:
Per-tablet & odd-vs-even-line boustrophedon reading-direction verification
across all 14 major CEIPP tablets (A, B, C, D, E, G, H, I, K, N, P, Q, R, S):
  1. Tests whether Rongorongo's two strongest directional laws:
       (a) Intra-block HEAD -> SUFF ordering (core suffixes 76, 3, 10, 6, 74
           in final vs. initial position), and
       (b) Inter-block backward-branching entropy polarity (`BE_bwd > BE_fwd`,
           i.e., `H(X_{t-1} | X_t) > H(X_{t+1} | X_t)`)
     hold identically on ODD lines (1, 3, 5...) vs. EVEN lines (2, 4, 6...)
     and across EVERY individual tablet!
  2. Flags any individual tablet or tablet side (recto vs. verso) whose
     directional polarity is inverted (which would indicate a reversed
     transliteration/reading direction in CEIPP).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/boustrophedon_reading_direction_and_mirror_audit.py
"""
import collections
import json
import math
import os
import re

from phonetic_complement_and_rebus_audit import (
    CEIPP_DIR,
    parse_ceipp_file_fixed,
)
from stem_paradigm_kober_grid_audit import canon_atom

OUT_JSON = "results/BOUSTROPHEDON_READING_DIRECTION_AND_MIRROR_AUDIT.json"
ALL_14 = ["A", "B", "C", "D", "E", "G", "H", "I", "K", "N", "P", "Q", "R", "S"]
OUTER_SUFFS = {"76", "3", "10", "6", "74"}


def cond_entropy_fwd_bwd(block_seqs):
    """Compute forward H(next|cur) and backward H(prev|cur) over list of line block lists."""
    fwd = collections.defaultdict(collections.Counter)
    bwd = collections.defaultdict(collections.Counter)
    tot = 0
    for seq in block_seqs:
        for i in range(len(seq) - 1):
            a, b = seq[i], seq[i + 1]
            fwd[a][b] += 1
            bwd[b][a] += 1
            tot += 1
    if tot == 0:
        return None, None
    h_fwd = 0.0
    for a, cnts in fwd.items():
        ca = sum(cnts.values())
        h_a = -sum((c / ca) * math.log2(c / ca) for c in cnts.values())
        h_fwd += (ca / tot) * h_a
    h_bwd = 0.0
    for b, cnts in bwd.items():
        cb = sum(cnts.values())
        h_b = -sum((c / cb) * math.log2(c / cb) for c in cnts.values())
        h_bwd += (cb / tot) * h_b
    return round(h_fwd, 4), round(h_bwd, 4)


def suffix_order_rate(atom_lists):
    ok = 0
    viol = 0
    for ca in atom_lists:
        if len(ca) < 2:
            continue
        first_s = ca[0] in OUTER_SUFFS
        last_s = ca[-1] in OUTER_SUFFS
        if last_s and not first_s:
            ok += 1
        elif first_s and not last_s:
            viol += 1
    tot = ok + viol
    return ok, viol, round(ok / tot, 4) if tot else None


def main():
    odd_lines_blks = []
    even_lines_blks = []
    odd_atoms = []
    even_atoms = []

    per_tablet = {}
    for tab in ALL_14:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        t_blks = []
        t_atoms = []
        t_odd_atoms = []
        t_even_atoms = []
        side_blks = collections.defaultdict(list)
        side_atoms = collections.defaultdict(list)

        for l in parse_ceipp_file_fixed(fp):
            lid = l["line_id"]
            m = re.search(r"(\d+)$", lid)
            lnum = int(m.group(1)) if m else 1
            side = "v" if ("v" in lid.lower() or "b" in lid.lower()) else "r"

            lblks = []
            latoms = []
            for b in l["blocks"]:
                ra = [a for a in b.split(".") if a and a != "0"]
                if not ra:
                    continue
                ca = [canon_atom(a) for a in ra]
                lblks.append(".".join(ca))
                latoms.append(ca)
            if not lblks:
                continue

            t_blks.append(lblks)
            t_atoms.extend(latoms)
            side_blks[side].append(lblks)
            side_atoms[side].extend(latoms)
            if lnum % 2 == 1:
                odd_lines_blks.append(lblks)
                odd_atoms.extend(latoms)
                t_odd_atoms.extend(latoms)
            else:
                even_lines_blks.append(lblks)
                even_atoms.extend(latoms)
                t_even_atoms.extend(latoms)

        hf, hb = cond_entropy_fwd_bwd(t_blks)
        ok, viol, rate = suffix_order_rate(t_atoms)
        _, _, odd_r = suffix_order_rate(t_odd_atoms)
        _, _, even_r = suffix_order_rate(t_even_atoms)

        sides_out = {}
        for sd in sorted(side_blks):
            shf, shb = cond_entropy_fwd_bwd(side_blks[sd])
            sok, svi, sr = suffix_order_rate(side_atoms[sd])
            sides_out[sd] = {
                "n_lines": len(side_blks[sd]),
                "suff_ok": sok,
                "suff_viol": svi,
                "suff_rate": sr,
                "H_fwd": shf,
                "H_bwd": shb,
                "bwd_minus_fwd": round(shb - shf, 4) if (shf is not None and shb is not None) else None,
            }

        per_tablet[tab] = {
            "n_lines": len(t_blks),
            "suff_ok": ok,
            "suff_viol": viol,
            "suff_rate": rate,
            "odd_line_suff_rate": odd_r,
            "even_line_suff_rate": even_r,
            "H_fwd": hf,
            "H_bwd": hb,
            "bwd_minus_fwd": round(hb - hf, 4) if (hf is not None and hb is not None) else None,
            "sides": sides_out,
        }

    odd_hf, odd_hb = cond_entropy_fwd_bwd(odd_lines_blks)
    even_hf, even_hb = cond_entropy_fwd_bwd(even_lines_blks)
    odd_ok, odd_vi, odd_rate = suffix_order_rate(odd_atoms)
    even_ok, even_vi, even_rate = suffix_order_rate(even_atoms)

    out = {
        "global_odd_vs_even_boustrophedon_check": {
            "odd_lines": {
                "n_lines": len(odd_lines_blks),
                "suff_ok": odd_ok,
                "suff_viol": odd_vi,
                "suff_rate": odd_rate,
                "H_fwd": odd_hf,
                "H_bwd": odd_hb,
                "bwd_minus_fwd": round(odd_hb - odd_hf, 4),
            },
            "even_lines": {
                "n_lines": len(even_lines_blks),
                "suff_ok": even_ok,
                "suff_viol": even_vi,
                "suff_rate": even_rate,
                "H_fwd": even_hf,
                "H_bwd": even_hb,
                "bwd_minus_fwd": round(even_hb - even_hf, 4),
            },
        },
        "per_tablet_direction_audit": per_tablet,
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 69.3: BOUSTROPHEDON READING-DIRECTION & MIRROR AUDIT ===")
    g = out["global_odd_vs_even_boustrophedon_check"]
    print(f"ODD  lines ({g['odd_lines']['n_lines']}): suff={g['odd_lines']['suff_rate']*100:.1f}% ({g['odd_lines']['suff_ok']}/{g['odd_lines']['suff_ok']+g['odd_lines']['suff_viol']}) | H_bwd-H_fwd={g['odd_lines']['bwd_minus_fwd']:+.4f}")
    print(f"EVEN lines ({g['even_lines']['n_lines']}): suff={g['even_lines']['suff_rate']*100:.1f}% ({g['even_lines']['suff_ok']}/{g['even_lines']['suff_ok']+g['even_lines']['suff_viol']}) | H_bwd-H_fwd={g['even_lines']['bwd_minus_fwd']:+.4f}")
    print("\nPer-tablet directional audit (all 14 major tablets):")
    for tab, d in per_tablet.items():
        flag = " <-- INVERTED?" if (d["suff_rate"] is not None and d["suff_rate"] < 0.5) else ""
        print(f"  {tab}: suff={d['suff_rate']*100:5.1f}% (odd={d['odd_line_suff_rate']*100 if d['odd_line_suff_rate'] is not None else 0:5.1f}%, even={d['even_line_suff_rate']*100 if d['even_line_suff_rate'] is not None else 0:5.1f}%) | H_bwd-H_fwd={d['bwd_minus_fwd']:+.4f}{flag}")


if __name__ == "__main__":
    main()
