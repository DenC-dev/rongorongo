#!/usr/bin/env python3
"""
litany_380_stanza_template_audit.py
-----------------------------------
Wave 71 (Frontier Wave 10) Audit 1:
Dissects the exact stanza grammar, periodic spacing, and slot entropy around
stem 380 inside the 4-tablet canonical clique (C_ch3, E_ch4, G_ch1, N_ch2)
vs. outside occurrences:
  1. Inter-380 gap distribution & periodicity Z-score vs. 1,000x within-chapter
     permutation null (tests whether 380 is a periodic refrain/delimiter like
     999/.76 on Santiago Staff I).
  2. Suffix profile of 380 tokens (bare vs. .1 vs. .6/.10/.3/.76) inside vs.
     outside the clique.
  3. Positional slot entropy H(slot) at offsets -2, -1, +1, +2, +3 relative to
     380 vs. 1,000x random-anchor baseline (tests fixed memorized chant vs.
     fixed-frame refrain with variable content slots).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/litany_380_stanza_template_audit.py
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

OUT_JSON = "results/LITANY_380_STANZA_TEMPLATE_AUDIT.json"

CLIQUE_SPEC = {
    "E": ("Er08", "Ev06"),
    "G": ("Gr01", "Gr07"),
    "C": ("Ca14", "Cb04"),
    "N": ("Na03", "Na05"),
}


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
            seq.append((lid, idx, ".".join(ca), st, sfx))
    return seq


def slice_lines(seq, start_lid, end_lid):
    out = []
    in_seg = False
    for row in seq:
        if row[0] == start_lid:
            in_seg = True
        if in_seg:
            out.append(row)
        if row[0] == end_lid:
            # include rest of end_lid
            pass
    # Keep up to last token of end_lid
    end_idx = -1
    for i, row in enumerate(out):
        if row[0] == end_lid:
            end_idx = i
    return out[: end_idx + 1] if end_idx >= 0 else out


def shannon_entropy(items):
    n = len(items)
    if n == 0:
        return 0.0
    c = collections.Counter(items)
    return -sum((v / n) * math.log2(v / n) for v in c.values())


def main():
    os.makedirs("results", exist_ok=True)
    clique_seqs = {}
    outside_380 = []
    for tab in sorted(DEDUP_TABS):
        seq = load_tablet_seq(tab)
        if not seq:
            continue
        if tab in CLIQUE_SPEC:
            s_lid, e_lid = CLIQUE_SPEC[tab]
            cseq = slice_lines(seq, s_lid, e_lid)
            clique_seqs[tab] = cseq
            c_loci = {(r[0], r[1]) for r in cseq}
            for r in seq:
                if (r[0], r[1]) not in c_loci and r[3] == "380":
                    outside_380.append((tab, r[0], r[1], r[2], r[4]))
        else:
            for r in seq:
                if r[3] == "380":
                    outside_380.append((tab, r[0], r[1], r[2], r[4]))

    # 1. Inter-380 gaps & periodicity vs 1,000x null
    obs_gaps = []
    per_tab_stats = {}
    suffix_in_clique = collections.Counter()
    block_in_clique = collections.Counter()
    for tab, cseq in sorted(clique_seqs.items()):
        pos = [i for i, r in enumerate(cseq) if r[3] == "380"]
        gaps = [pos[i + 1] - pos[i] for i in range(len(pos) - 1)]
        obs_gaps.extend(gaps)
        for p in pos:
            suffix_in_clique[cseq[p][4] or "BARE"] += 1
            block_in_clique[cseq[p][2]] += 1
        per_tab_stats[tab] = {
            "n_blocks": len(cseq),
            "n_380": len(pos),
            "rate_pct": round(100.0 * len(pos) / len(cseq), 2) if cseq else 0.0,
            "n_gaps": len(gaps),
            "median_gap": statistics.median(gaps) if gaps else None,
            "mean_gap": round(statistics.mean(gaps), 2) if gaps else None,
            "short_gaps_le4": sum(1 for g in gaps if g <= 4),
        }

    obs_gap_sd = statistics.pstdev(obs_gaps) if len(obs_gaps) > 1 else 0.0
    obs_cv = obs_gap_sd / statistics.mean(obs_gaps) if obs_gaps else 0.0
    obs_le4 = sum(1 for g in obs_gaps if g <= 4)
    obs_adj = sum(1 for g in obs_gaps if g == 1)

    null_cvs, null_le4s, null_adjs = [], [], []
    for _ in range(1000):
        ng = []
        for tab, cseq in clique_seqs.items():
            n = len(cseq)
            k = per_tab_stats[tab]["n_380"]
            if k < 2:
                continue
            rpos = sorted(random.sample(range(n), k))
            ng.extend(rpos[i + 1] - rpos[i] for i in range(k - 1))
        null_cvs.append(statistics.pstdev(ng) / statistics.mean(ng))
        null_le4s.append(sum(1 for g in ng if g <= 4))
        null_adjs.append(sum(1 for g in ng if g == 1))

    cv_z = (obs_cv - statistics.mean(null_cvs)) / (statistics.pstdev(null_cvs) or 1e-9)
    cv_p_low = (sum(1 for x in null_cvs if x <= obs_cv) + 1) / 1001.0
    le4_z = (obs_le4 - statistics.mean(null_le4s)) / (statistics.pstdev(null_le4s) or 1e-9)
    adj_z = (obs_adj - statistics.mean(null_adjs)) / (statistics.pstdev(null_adjs) or 1e-9)
    adj_p_low = (sum(1 for x in null_adjs if x <= obs_adj) + 1) / 1001.0

    # 2. Slot-by-slot template & entropy around 380 (-2, -1, +1, +2, +3)
    offsets = [-2, -1, 1, 2, 3]
    slot_items = {o: [] for o in offsets}
    all_positions_by_tab = {}
    for tab, cseq in clique_seqs.items():
        all_positions_by_tab[tab] = len(cseq)
        for i, r in enumerate(cseq):
            if r[3] == "380":
                for o in offsets:
                    j = i + o
                    if 0 <= j < len(cseq):
                        slot_items[o].append(cseq[j][3])

    # Baseline entropy from 1,000x random anchors of same count per tablet
    slot_summary = {}
    for o in offsets:
        obs_h = shannon_entropy(slot_items[o])
        null_hs = []
        for _ in range(1000):
            sample_vals = []
            for tab, cseq in clique_seqs.items():
                n = len(cseq)
                k = per_tab_stats[tab]["n_380"]
                for idx in random.sample(range(n), k):
                    j = idx + o
                    if 0 <= j < n:
                        sample_vals.append(cseq[j][3])
            null_hs.append(shannon_entropy(sample_vals))
        nm = statistics.mean(null_hs)
        ns = statistics.pstdev(null_hs) or 1e-9
        z = (obs_h - nm) / ns
        p_low = (sum(1 for x in null_hs if x <= obs_h) + 1) / 1001.0
        top8 = collections.Counter(slot_items[o]).most_common(8)
        slot_summary[str(o)] = {
            "n": len(slot_items[o]),
            "obs_entropy_bits": round(obs_h, 3),
            "null_mean_bits": round(nm, 3),
            "null_sd_bits": round(ns, 3),
            "z": round(z, 2),
            "emp_p_lower_entropy": round(p_low, 4),
            "top_8_stems": top8,
        }

    # Suffix distribution outside clique
    suffix_out = collections.Counter(r[4] or "BARE" for r in outside_380)

    out = {
        "per_tablet_380_stats": per_tab_stats,
        "total_clique_380": sum(v["n_380"] for v in per_tab_stats.values()),
        "total_outside_380": len(outside_380),
        "clique_380_suffix_profile": dict(suffix_in_clique.most_common()),
        "clique_380_top_blocks": block_in_clique.most_common(10),
        "outside_380_suffix_profile": dict(suffix_out.most_common()),
        "inter_380_gap_distribution": dict(sorted(collections.Counter(obs_gaps).items())),
        "periodicity_vs_1000x_null": {
            "n_gaps": len(obs_gaps),
            "mean_gap": round(statistics.mean(obs_gaps), 2),
            "median_gap": statistics.median(obs_gaps),
            "obs_cv": round(obs_cv, 3),
            "null_cv_mean": round(statistics.mean(null_cvs), 3),
            "cv_z": round(cv_z, 2),
            "cv_emp_p_more_periodic": round(cv_p_low, 4),
            "obs_adjacent_380_380": obs_adj,
            "null_adjacent_mean": round(statistics.mean(null_adjs), 2),
            "adjacent_z": round(adj_z, 2),
            "adjacent_emp_p_repulsion": round(adj_p_low, 4),
            "obs_gaps_le4": obs_le4,
            "null_gaps_le4_mean": round(statistics.mean(null_le4s), 2),
            "gaps_le4_z": round(le4_z, 2),
        },
        "slot_entropy_around_380": slot_summary,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 71.1: 380-LITANY STANZA TEMPLATE & SLOT ENTROPY AUDIT ===")
    print(f"Total 380: clique={out['total_clique_380']}, outside={out['total_outside_380']}")
    print("Clique 380 suffixes:", out["clique_380_suffix_profile"])
    print("Outside 380 suffixes:", out["outside_380_suffix_profile"])
    p = out["periodicity_vs_1000x_null"]
    print(
        f"Inter-380 gaps (n={p['n_gaps']}): mean={p['mean_gap']}, median={p['median_gap']}, "
        f"CV={p['obs_cv']} vs {p['null_cv_mean']} (Z={p['cv_z']}, p={p['cv_emp_p_more_periodic']})"
    )
    print(
        f"Adjacent 380-380: {p['obs_adjacent_380_380']} vs {p['null_adjacent_mean']} "
        f"(Z={p['adjacent_z']}, p_repul={p['adjacent_emp_p_repulsion']})"
    )
    print("\nSlot entropy around 380 vs 1,000x random anchor:")
    for o in offsets:
        s = slot_summary[str(o)]
        print(
            f"  slot {o:+d}: H={s['obs_entropy_bits']:.3f} vs {s['null_mean_bits']:.3f} "
            f"(Z={s['z']:+.2f}, p_low={s['emp_p_lower_entropy']:.4f}) | top={s['top_8_stems'][:5]}"
        )


if __name__ == "__main__":
    main()
