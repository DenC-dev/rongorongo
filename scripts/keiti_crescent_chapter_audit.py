#!/usr/bin/env python3
"""
keiti_crescent_chapter_audit.py
-------------------------------
Wave 70 (Frontier Wave 9) Audit 2:
Forensic astronomical/calendrical audit of Keiti `E_ch1 (Er01-Er05)` (which
spiked to 10.9% crescent `40/41` density in Wave 69.1, #1 outside Mamari)
compared directly against Mamari's verified lunar calendar (`Ca06-Ca09`,
20.7% crescent density), plus Mamari `Cb11-Cb14` (7.5%), `R_ch1` (4.5%), and
`H_ch5` (4.1%):
  1. Extracts every `40`/`41` occurrence in `Er01-Er05` with verbatim line,
     block, and +/-2 flanking context.
  2. Tests crescent-run clustering (consecutive `40-40` runs) and inter-crescent
     gap distribution vs. a 1,000x within-chapter permutation null (comparing
     Keiti `Er01-Er05` directly to Mamari `Ca06-Ca09`).
  3. Measures flanking-vocabulary overlap (Jaccard & cosine) between Keiti
     `Er01-Er05` crescent contexts and Mamari `Ca06-Ca09` calendar contexts
     (`390, 381, 670, 270, 470, 8, 74, 700`).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/keiti_crescent_chapter_audit.py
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
from stem_paradigm_kober_grid_audit import canon_atom

random.seed(42)

OUT_JSON = "results/KEITI_CRESCENT_CHAPTER_AUDIT.json"
MAMARI_CAL_MARKERS = {"390", "381", "670", "270", "470", "8", "74", "700", "22", "52"}


def load_line_range(tab, start_l, end_l):
    fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
    fp = os.path.join(CEIPP_DIR, fn)
    seq = []
    in_r = False
    for l in parse_ceipp_file_fixed(fp):
        lid = l["line_id"]
        if lid == start_l:
            in_r = True
        if in_r:
            for idx, b in enumerate(l["blocks"]):
                ra = [a for a in b.split(".") if a and a != "0"]
                if not ra:
                    continue
                ca = [canon_atom(a) for a in ra]
                seq.append((lid, idx, ".".join(ca), ca))
        if lid == end_l:
            in_r = False
    return seq


def is_crescent(ca):
    return ("40" in ca) or ("41" in ca)


def analyze_crescent_passage(seq, label):
    n = len(seq)
    c_pos = [i for i, x in enumerate(seq) if is_crescent(x[3])]
    bare_c_pos = [i for i, x in enumerate(seq) if len(x[3]) == 1 and x[3][0] in ("40", "41")]

    # Adjacent crescent pairs & run lengths
    adj_pairs = sum(1 for k in range(len(c_pos) - 1) if c_pos[k + 1] == c_pos[k] + 1)
    gaps = [c_pos[k + 1] - c_pos[k] for k in range(len(c_pos) - 1)]

    # Extract run lengths
    runs = []
    i = 0
    while i < len(c_pos):
        j = i
        while j + 1 < len(c_pos) and c_pos[j + 1] == c_pos[j] + 1:
            j += 1
        runs.append(j - i + 1)
        i = j + 1

    # 1,000x permutation null for adjacent crescent clustering
    null_adj = []
    flags = [1 if is_crescent(x[3]) else 0 for x in seq]
    for _ in range(1000):
        p = flags[:]
        random.shuffle(p)
        null_adj.append(sum(1 for k in range(n - 1) if p[k] == 1 and p[k + 1] == 1))
    mu = statistics.mean(null_adj)
    sd = statistics.stdev(null_adj) if len(null_adj) > 1 else 0.0
    z = (adj_pairs - mu) / sd if sd > 0 else 0.0
    emp_p = (sum(1 for x in null_adj if x >= adj_pairs) + 1) / 1001.0

    # Flanking +/-2 context atoms (excluding 40/41)
    flank_atoms = collections.Counter()
    loci = []
    for pos in c_pos:
        lid, idx, blk, ca = seq[pos]
        left = [seq[k][2] for k in range(max(0, pos - 2), pos)]
        right = [seq[k][2] for k in range(pos + 1, min(n, pos + 3))]
        loci.append({"loc": f"{lid}@{idx}", "block": blk, "left": left, "right": right})
        for d in (-2, -1, 1, 2):
            j = pos + d
            if 0 <= j < n and not is_crescent(seq[j][3]):
                for a in seq[j][3]:
                    flank_atoms[a] += 1

    # Share of flanking atoms that are Mamari calendar markers
    tot_flank = sum(flank_atoms.values())
    cal_marker_hits = sum(flank_atoms[m] for m in MAMARI_CAL_MARKERS)

    return {
        "label": label,
        "n_blocks": n,
        "n_crescent_blocks": len(c_pos),
        "n_bare_crescents": len(bare_c_pos),
        "crescent_rate": round(len(c_pos) / n, 4) if n else 0.0,
        "bare_crescent_share": round(len(bare_c_pos) / len(c_pos), 4) if c_pos else 0.0,
        "run_lengths": sorted(runs, reverse=True),
        "max_run": max(runs) if runs else 0,
        "adjacent_crescent_pairs": adj_pairs,
        "adj_null_mean": round(mu, 2),
        "adj_null_sd": round(sd, 2),
        "adj_z": round(z, 2),
        "adj_emp_p": round(emp_p, 4),
        "gap_median": statistics.median(gaps) if gaps else None,
        "gap_mean": round(statistics.mean(gaps), 2) if gaps else None,
        "mamari_cal_marker_flank_share": round(cal_marker_hits / tot_flank, 4) if tot_flank else 0.0,
        "top_12_flanking_atoms": flank_atoms.most_common(12),
        "sample_loci": loci[:25],
        "_flank_counter": flank_atoms,
    }


def cosine_counter(c1, c2):
    common = set(c1.keys()) & set(c2.keys())
    num = sum(c1[k] * c2[k] for k in common)
    if num == 0:
        return 0.0
    d1 = math.sqrt(sum(v * v for v in c1.values()))
    d2 = math.sqrt(sum(v * v for v in c2.values()))
    return num / (d1 * d2)


def main():
    mamari = analyze_crescent_passage(load_line_range("C", "Ca06", "Ca09"), "Mamari_Ca06-Ca09_Calendar")
    keiti = analyze_crescent_passage(load_line_range("E", "Er01", "Er05"), "Keiti_Er01-Er05")
    mamari_end = analyze_crescent_passage(load_line_range("C", "Cb11", "Cb14"), "Mamari_Cb11-Cb14")
    small_wash = analyze_crescent_passage(load_line_range("R", "Ra01", "Rb05"), "SmallWash_Ra01-Rb05")
    santiago_h = analyze_crescent_passage(load_line_range("H", "Hv10", "Hv12"), "GreatSantiago_Hv10-Hv12")

    comparisons = {}
    for rep in (keiti, mamari_end, small_wash, santiago_h):
        c1, c2 = mamari["_flank_counter"], rep["_flank_counter"]
        cos = cosine_counter(c1, c2)
        s1 = {k for k, _ in c1.most_common(15)}
        s2 = {k for k, _ in c2.most_common(15)}
        jacc15 = len(s1 & s2) / len(s1 | s2) if (s1 | s2) else 0.0
        comparisons[rep["label"]] = {
            "flank_cosine_vs_mamari_calendar": round(cos, 4),
            "top15_flank_jaccard": round(jacc15, 4),
            "shared_top15_flank_atoms": sorted(s1 & s2),
        }

    # Strip internal counter before JSON dump
    passages = {}
    for rep in (mamari, keiti, mamari_end, small_wash, santiago_h):
        clean = {k: v for k, v in rep.items() if k != "_flank_counter"}
        passages[rep["label"]] = clean

    out = {
        "passages": passages,
        "flank_comparison_vs_mamari_calendar": comparisons,
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 70.2: KEITI Er01-Er05 CRESCENT CHAPTER AUDIT ===")
    for name, p in passages.items():
        print(f"  {name:26s}: {p['n_crescent_blocks']:2d}/{p['n_blocks']:3d} ({p['crescent_rate']*100:4.1f}%, bare={p['bare_crescent_share']*100:4.1f}%) | max_run={p['max_run']} | adj={p['adjacent_crescent_pairs']:2d} vs {p['adj_null_mean']:4.2f} (Z={p['adj_z']:+5.2f}, p={p['adj_emp_p']}) | cal_flank={p['mamari_cal_marker_flank_share']*100:4.1f}%")
    print("\nFlanking-context similarity vs Mamari Calendar (Ca06-Ca09):")
    for name, c in comparisons.items():
        print(f"  {name:26s}: cos={c['flank_cosine_vs_mamari_calendar']:.4f} | jacc15={c['top15_flank_jaccard']:.3f} | shared={c['shared_top15_flank_atoms']}")
    print("\nKeiti Er01-Er05 top 8 flanking atoms:", passages["Keiti_Er01-Er05"]["top_12_flanking_atoms"][:8])


if __name__ == "__main__":
    main()
