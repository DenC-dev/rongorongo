#!/usr/bin/env python3
"""
reduplication_grammar_and_polynesian_match_audit.py
---------------------------------------------------
Wave 72 (Frontier Wave 11) Audit 1:
Exhaustive grammar of reduplication (X-X, X-X-X, AB-AB, and suffixed X.s - X.s)
across DEDUP_TABS vs. 1,000x permutation nulls and direct comparison against
spoken Rapa Nui oral texts:
  1. Exact stem reduplication (X-X), triplication (X-X-X), and alternating
     couplets (AB-AB) rates per 1,000 tokens in Rongorongo stripped stems vs.
     spoken Rapa Nui oral words (and vs. 1,000x within-tablet permutation null).
  2. Graphic-class stratification of reduplicating stems (FIG vs. GEO) and top
     reduplicating stems.
  3. Suffix-specific reduplication test: checks every core suffix (.76, .10, .3,
     .6, .63, .1, .74, .549, .61) for exact X.s - X.s identical-stem chaining vs.
     1,000x null (verifying whether .10's reduplication lock is unique).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/reduplication_grammar_and_polynesian_match_audit.py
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
from rapanui_oral_corpus_semantic_audit import load_expanded_rapanui_oral_tokens
from stem_paradigm_kober_grid_audit import (
    CORE_SUFFIXES,
    canon_atom,
    split_stem_suffix,
)

random.seed(42)

OUT_JSON = "results/REDUPLICATION_GRAMMAR_AND_POLYNESIAN_MATCH_AUDIT.json"


def is_fig(atom):
    try:
        return int(atom) >= 200
    except ValueError:
        return False


def count_patterns(seq):
    n = len(seq)
    xx = sum(1 for i in range(n - 1) if seq[i] == seq[i + 1])
    xxx = sum(1 for i in range(n - 2) if seq[i] == seq[i + 1] == seq[i + 2])
    abab = sum(
        1
        for i in range(n - 3)
        if seq[i] == seq[i + 2] and seq[i + 1] == seq[i + 3] and seq[i] != seq[i + 1]
    )
    return xx, xxx, abab


def main():
    os.makedirs("results", exist_ok=True)
    tab_stems = {}
    tab_pairs = {}  # (stem, sfx)
    for tab in sorted(DEDUP_TABS):
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        stems, pairs = [], []
        for l in parse_ceipp_file_fixed(fp):
            for b in l["blocks"]:
                ra = [a for a in b.split(".") if a and a != "0"]
                if not ra:
                    continue
                ca = [canon_atom(a) for a in ra]
                st, sfx = split_stem_suffix(ca)
                stems.append(st)
                pairs.append((st, sfx))
        if stems:
            tab_stems[tab] = stems
            tab_pairs[tab] = pairs

    total_n = sum(len(v) for v in tab_stems.values())
    obs_xx = obs_xxx = obs_abab = 0
    xx_stems = collections.Counter()
    xx_fig = xx_geo = 0
    all_fig = all_geo = 0

    for tab, stems in tab_stems.items():
        x2, x3, ab = count_patterns(stems)
        obs_xx += x2
        obs_xxx += x3
        obs_abab += ab
        for s in stems:
            head = s.split(".")[0]
            if is_fig(head):
                all_fig += 1
            else:
                all_geo += 1
        for i in range(len(stems) - 1):
            if stems[i] == stems[i + 1]:
                xx_stems[stems[i]] += 1
                head = stems[i].split(".")[0]
                if is_fig(head):
                    xx_fig += 1
                else:
                    xx_geo += 1

    # 1,000x within-tablet permutation null
    null_xx, null_xxx, null_abab = [], [], []
    for _ in range(1000):
        tx2 = tx3 = tab_ab = 0
        for stems in tab_stems.values():
            s = list(stems)
            random.shuffle(s)
            x2, x3, ab = count_patterns(s)
            tx2 += x2
            tx3 += x3
            tab_ab += ab
        null_xx.append(tx2)
        null_xxx.append(tx3)
        null_abab.append(tab_ab)

    def summarize(obs, nulls):
        nm = statistics.mean(nulls)
        ns = statistics.pstdev(nulls) or 1e-9
        return {
            "observed": obs,
            "rate_per_1k": round(1000.0 * obs / total_n, 2),
            "null_mean": round(nm, 2),
            "null_sd": round(ns, 2),
            "z": round((obs - nm) / ns, 2),
            "emp_p": round((sum(1 for x in nulls if x >= obs) + 1) / 1001.0, 4),
        }

    # Spoken Rapa Nui oral comparison
    sources = load_expanded_rapanui_oral_tokens()
    rn_words = []
    for k in ("rapanui_chants", "rochal_recitations", "thomson_1891_chants"):
        rn_words.extend(sources.get(k, []))
    rn_n = len(rn_words)
    rn_xx, rn_xxx, rn_abab = count_patterns(rn_words)
    # Also internal hyphenated or exact-half reduplicated Rapa Nui words (e.g. kai-kai, kaikai, rongo-rongo)
    rn_internal_redup = 0
    for w in rn_words:
        wl = w.lower().replace("-", "")
        if len(wl) >= 4 and len(wl) % 2 == 0 and wl[: len(wl) // 2] == wl[len(wl) // 2 :]:
            rn_internal_redup += 1

    # Suffix-specific X.s - X.s vs X.s - Y.s test
    sfx_stats = {}
    for sfx in sorted(CORE_SUFFIXES):
        same_obs = diff_obs = 0
        # Collect positions of this suffix per tablet
        for tab, pairs in tab_pairs.items():
            for i in range(len(pairs) - 1):
                if pairs[i][1] == sfx and pairs[i + 1][1] == sfx:
                    if pairs[i][0] == pairs[i + 1][0]:
                        same_obs += 1
                    else:
                        diff_obs += 1
        tot_chain = same_obs + diff_obs
        if tot_chain == 0:
            continue
        # Null: shuffle stems among occurrences of this suffix
        null_same = []
        for _ in range(1000):
            ns = 0
            for tab, pairs in tab_pairs.items():
                idxs = [i for i, p in enumerate(pairs) if p[1] == sfx]
                sts = [pairs[i][0] for i in idxs]
                random.shuffle(sts)
                idx_map = dict(zip(idxs, sts))
                for i in idxs:
                    if (i + 1) in idx_map and idx_map[i] == idx_map[i + 1]:
                        ns += 1
            null_same.append(ns)
        nm = statistics.mean(null_same)
        nsd = statistics.pstdev(null_same) or 1e-9
        sfx_stats[sfx] = {
            "total_same_sfx_chains": tot_chain,
            "identical_stem_chains": same_obs,
            "distinct_stem_chains": diff_obs,
            "identical_stem_pct": round(100.0 * same_obs / tot_chain, 1),
            "null_identical_mean": round(nm, 2),
            "z": round((same_obs - nm) / nsd, 2),
            "emp_p": round((sum(1 for x in null_same if x >= same_obs) + 1) / 1001.0, 4),
        }

    out = {
        "total_rongorongo_stems": total_n,
        "rongorongo_vs_null": {
            "X_X": summarize(obs_xx, null_xx),
            "X_X_X": summarize(obs_xxx, null_xxx),
            "AB_AB": summarize(obs_abab, null_abab),
        },
        "graphic_class_of_XX": {
            "xx_fig": xx_fig,
            "xx_geo": xx_geo,
            "xx_fig_pct": round(100.0 * xx_fig / (xx_fig + xx_geo), 2),
            "baseline_fig_pct": round(100.0 * all_fig / (all_fig + all_geo), 2),
        },
        "top_15_reduplicating_stems": xx_stems.most_common(15),
        "spoken_rapanui_oral_benchmark": {
            "n_words": rn_n,
            "adjacent_X_X": rn_xx,
            "adjacent_X_X_per_1k": round(1000.0 * rn_xx / rn_n, 2),
            "adjacent_X_X_X": rn_xxx,
            "adjacent_AB_AB": rn_abab,
            "adjacent_AB_AB_per_1k": round(1000.0 * rn_abab / rn_n, 2),
            "word_internal_full_redup": rn_internal_redup,
            "word_internal_full_redup_per_1k": round(1000.0 * rn_internal_redup / rn_n, 2),
            "combined_redup_per_1k": round(1000.0 * (rn_xx + rn_internal_redup) / rn_n, 2),
        },
        "suffix_specific_identical_stem_chaining": sfx_stats,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 72.1: REDUPLICATION GRAMMAR & POLYNESIAN MATCH AUDIT ===")
    for k, v in out["rongorongo_vs_null"].items():
        print(f"  RR {k:5s}: {v['observed']:4d} ({v['rate_per_1k']:5.2f}/1k) vs null {v['null_mean']:5.2f} (Z={v['z']:+6.2f}, p={v['emp_p']})")
    rn = out["spoken_rapanui_oral_benchmark"]
    print(f"  Rapa Nui oral (N={rn['n_words']}): adj X-X={rn['adjacent_X_X_per_1k']}/1k, word-internal full redup={rn['word_internal_full_redup_per_1k']}/1k, combined={rn['combined_redup_per_1k']}/1k, AB-AB={rn['adjacent_AB_AB_per_1k']}/1k")
    print(f"  RR X-X FIG share: {out['graphic_class_of_XX']['xx_fig_pct']}% vs baseline {out['graphic_class_of_XX']['baseline_fig_pct']}%")
    print("  Top 10 reduplicating stems:", out["top_15_reduplicating_stems"][:10])
    print("  Suffix-specific identical-stem chaining:")
    for sfx, st in sorted(sfx_stats.items(), key=lambda kv: -kv[1]["total_same_sfx_chains"]):
        print(f"    .{sfx:3s}: {st['identical_stem_chains']:2d}/{st['total_same_sfx_chains']:2d} ({st['identical_stem_pct']:5.1f}%) vs null {st['null_identical_mean']:4.2f} (Z={st['z']:+6.2f}, p={st['emp_p']})")


if __name__ == "__main__":
    main()
