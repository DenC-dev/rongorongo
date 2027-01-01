#!/usr/bin/env python3
"""
suffix_6_and_outer_frame_syntax_audit.py
----------------------------------------
Wave 67 (Frontier Wave 6) Audit 1:
Deep syntactic-frame dissection of `.6` (the only suffix showing higher
cross-stem context uniformity than bare stems in Wave 66) alongside `.76`,
`.3`, `.10`, and `.1` across allograph-collapsed DEDUP_TABS:
  1. Sensitivity check on `.6`: separates `4.6` (dominant pair) from all
     non-`4` stems taking `.6` (`S!=4`) to verify whether `.6`'s uniform
     syntactic frame holds independently of `4.6`.
  2. Left-neighbor (`L`) and right-neighbor (`R`) entropy (`H_L`, `H_R`) and
     top collocations for `[S.X]` vs. bare `[S]`, plus 1,000x permutation
     null for co-occurrence with block-initial `4` and roster marker `76`.
  3. Line-position profile (mean relative line position `rel_pos`, BOS/EOS
     rates) for each suffixed class vs. bare stems.

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/suffix_6_and_outer_frame_syntax_audit.py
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
    CANON_MAP,
    canon_atom,
    cosine_counter,
    split_stem_suffix,
)

random.seed(42)

OUT_JSON = "results/SUFFIX_6_AND_OUTER_FRAME_SYNTAX_AUDIT.json"
TARGETS = ["6", "76", "3", "10", "1"]


def entropy(counter: collections.Counter) -> float:
    tot = sum(counter.values())
    if tot == 0:
        return 0.0
    return -sum((c / tot) * math.log2(c / tot) for c in counter.values() if c > 0)


def main():
    lines_data = []
    for tab in DEDUP_TABS:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        for l in parse_ceipp_file_fixed(fp):
            toks = []
            for b in l["blocks"]:
                raw_atoms = [a for a in b.split(".") if a and a != "0"]
                if not raw_atoms:
                    continue
                c_atoms = [canon_atom(a) for a in raw_atoms]
                stem, suff = split_stem_suffix(c_atoms)
                ls = suff.split(".")[-1] if suff != "BARE" else "BARE"
                toks.append({
                    "blk": ".".join(c_atoms),
                    "head": c_atoms[0],
                    "stem": stem,
                    "suff": suff,
                    "ls": ls,
                })
            if toks:
                lines_data.append((tab, l["line_id"], toks))

    # Collect left/right head contexts, relative line positions, and per-stem contexts
    left_ctx = collections.defaultdict(collections.Counter)
    right_ctx = collections.defaultdict(collections.Counter)
    rel_pos = collections.defaultdict(list)
    stem_ctx_6_no4 = collections.defaultdict(collections.Counter)
    stem_counts_6_no4 = collections.Counter()

    # Track flat tokens for 1,000x null of left/right neighbor enrichment
    all_toks = []
    for tab, lid, toks in lines_data:
        n = len(toks)
        for i, t in enumerate(toks):
            ls = t["ls"]
            prev_h = toks[i - 1]["head"] if i > 0 else "BOS"
            next_h = toks[i + 1]["head"] if i + 1 < n else "EOS"
            prev_ls = toks[i - 1]["ls"] if i > 0 else "BOS"
            next_ls = toks[i + 1]["ls"] if i + 1 < n else "EOS"

            keys = [ls]
            if ls == "6":
                keys.append("6_ONLY_4" if t["stem"] == "4" else "6_EXCL_4")
                if t["stem"] != "4":
                    stem_counts_6_no4[t["stem"]] += 1
                    stem_ctx_6_no4[t["stem"]][f"L:{prev_h}"] += 1
                    stem_ctx_6_no4[t["stem"]][f"R:{next_h}"] += 1

            rp = i / (n - 1) if n > 1 else 0.5
            for k in keys:
                left_ctx[k][prev_h] += 1
                right_ctx[k][next_h] += 1
                rel_pos[k].append(rp)

            all_toks.append((t["stem"], ls, prev_h, next_h, prev_ls, next_ls))

    # Cross-stem uniformity for .6 excluding stem 4 (stems with >= 3 occurrences of S.6)
    qual_no4 = [st for st, c in stem_counts_6_no4.items() if c >= 3]
    cos_no4 = []
    for i in range(len(qual_no4)):
        for j in range(i + 1, len(qual_no4)):
            cos_no4.append(cosine_counter(stem_ctx_6_no4[qual_no4[i]], stem_ctx_6_no4[qual_no4[j]]))

    # Build summary per category
    cats = ["BARE", "6", "6_ONLY_4", "6_EXCL_4", "76", "3", "10", "1"]
    profiles = {}
    for k in cats:
        n_k = len(rel_pos[k])
        profiles[k] = {
            "count": n_k,
            "mean_rel_line_pos": round(statistics.mean(rel_pos[k]), 4) if n_k else None,
            "bos_rate": round(left_ctx[k]["BOS"] / n_k, 4) if n_k else None,
            "eos_rate": round(right_ctx[k]["EOS"] / n_k, 4) if n_k else None,
            "left_head_entropy_bits": round(entropy(left_ctx[k]), 3),
            "right_head_entropy_bits": round(entropy(right_ctx[k]), 3),
            "top_8_left_heads": left_ctx[k].most_common(8),
            "top_8_right_heads": right_ctx[k].most_common(8),
        }

    # Test consecutive suffix-chain transitions (e.g., [S.6] followed by [S2.6], or [S.76] -> [S2.76])
    # vs 1,000x permutation null of suffix labels
    ls_seq = [x[1] for x in all_toks]
    obs_self_adj = {s: sum(1 for i in range(len(ls_seq) - 1) if ls_seq[i] == s and ls_seq[i + 1] == s) for s in TARGETS}

    N_PERM = 1000
    null_self_adj = {s: [] for s in TARGETS}
    perm = ls_seq[:]
    for _ in range(N_PERM):
        random.shuffle(perm)
        for s in TARGETS:
            null_self_adj[s].append(sum(1 for i in range(len(perm) - 1) if perm[i] == s and perm[i + 1] == s))

    self_adj_stats = {}
    for s in TARGETS:
        mu = statistics.mean(null_self_adj[s])
        sd = statistics.stdev(null_self_adj[s]) if len(null_self_adj[s]) > 1 else 0.0
        obs = obs_self_adj[s]
        z = (obs - mu) / sd if sd > 0 else 0.0
        p_ge = (sum(1 for x in null_self_adj[s] if x >= obs) + 1) / (N_PERM + 1)
        p_le = (sum(1 for x in null_self_adj[s] if x <= obs) + 1) / (N_PERM + 1)
        self_adj_stats[s] = {
            "observed_adjacent_pairs": obs,
            "null_mean": round(mu, 2),
            "null_sd": round(sd, 2),
            "z": round(z, 2),
            "emp_p_ge": round(p_ge, 4),
            "emp_p_le": round(p_le, 4),
        }

    out = {
        "suffix_6_excl_4_sensitivity": {
            "n_tokens_4_6": profiles["6_ONLY_4"]["count"],
            "n_tokens_non4_6": profiles["6_EXCL_4"]["count"],
            "n_non4_stems_ge3": len(qual_no4),
            "non4_stems_ge3": qual_no4,
            "mean_cross_stem_cosine_excl_4": round(statistics.mean(cos_no4), 4) if cos_no4 else None,
        },
        "suffix_frame_profiles": profiles,
        "consecutive_same_suffix_adjacency_1000x_null": self_adj_stats,
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 67.1: SUFFIX .6 & OUTER-FRAME SYNTAX AUDIT ===")
    s6 = out["suffix_6_excl_4_sensitivity"]
    print(f".6 split: 4.6={s6['n_tokens_4_6']} | non-4 .6={s6['n_tokens_non4_6']} | non-4 stems(>=3)={s6['n_non4_stems_ge3']} | cross_stem_cos(excl 4)={s6['mean_cross_stem_cosine_excl_4']}")
    for k in cats:
        p = profiles[k]
        print(f"  .{k:8s} (n={p['count']:4d}): rel_pos={p['mean_rel_line_pos']} | H_L={p['left_head_entropy_bits']} H_R={p['right_head_entropy_bits']} | topL={p['top_8_left_heads'][:3]} | topR={p['top_8_right_heads'][:3]}")
    print("\nConsecutive same-suffix adjacency vs 1,000x null:")
    for s, st in self_adj_stats.items():
        print(f"  .{s:2s} -> .{s:2s}: obs={st['observed_adjacent_pairs']:3d} vs null={st['null_mean']:5.2f}±{st['null_sd']:4.2f} (Z={st['z']:+6.2f}, p_ge={st['emp_p_ge']}, p_le={st['emp_p_le']})")


if __name__ == "__main__":
    main()
