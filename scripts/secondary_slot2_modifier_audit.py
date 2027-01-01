#!/usr/bin/env python3
"""
secondary_slot2_modifier_audit.py
---------------------------------
Wave 69 (Frontier Wave 8) Audit 2:
Dissects the secondary Slot-2 modifiers exposed by Wave 68.3 (`9, 8, 2, 4,
42, 711`) vs. primary grammatical/complement suffixes (`76, 3, 10, 6, 1`)
across DEDUP_TABS:
  1. Positional lock inside 2-atom blocks (`Slot2 / (Slot1 + Slot2)`),
  2. Stem graphic-class selectivity (`FIG` vs. `GEO` heads preceding `.X`),
  3. Consecutive chaining (`S1.X - S2.X` vs. 1,000x permutation null),
  4. Parallel-copy indel rate (from Wave 65 `PARALLEL_VARIANT_EQUIVALENCE_AUDIT.json`)
     to separate optional grammatical suffixes from obligatory lexical/derivational
     modifiers.

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/secondary_slot2_modifier_audit.py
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
from stem_paradigm_kober_grid_audit import canon_atom, is_fig

random.seed(42)

OUT_JSON = "results/SECONDARY_SLOT2_MODIFIER_AUDIT.json"
PAR_JSON = "results/PARALLEL_VARIANT_EQUIVALENCE_AUDIT.json"

SECONDARY = ["9", "8", "2", "4", "42", "711"]
PRIMARY_CTRL = ["76", "3", "10", "6", "1"]
ALL_CHECK = SECONDARY + PRIMARY_CTRL


def main():
    # Load parallel affix indel counts from Wave 65
    par_indels = {}
    if os.path.exists(PAR_JSON):
        pdata = json.load(open(PAR_JSON, encoding="utf-8"))
        for sign, cnt in pdata["ligature_internal_affix_indels"]["top_15_signs_overall"]:
            par_indels[sign] = cnt

    # Scan DEDUP_TABS canonized blocks
    slot1_cnt = collections.Counter()
    slot2_cnt = collections.Counter()
    standalone_cnt = collections.Counter()
    fig_head_before = collections.Counter()
    geo_head_before = collections.Counter()
    partners_before = collections.defaultdict(set)
    tail_seq = []

    for tab in DEDUP_TABS:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        for l in parse_ceipp_file_fixed(fp):
            for b in l["blocks"]:
                ra = [a for a in b.split(".") if a and a != "0"]
                if not ra:
                    continue
                ca = [canon_atom(a) for a in ra]
                if len(ca) == 1:
                    standalone_cnt[ca[0]] += 1
                    tail_seq.append("BARE")
                else:
                    slot1_cnt[ca[0]] += 1
                    last = ca[-1]
                    slot2_cnt[last] += 1
                    partners_before[last].add(ca[0])
                    if is_fig(ca[0]):
                        fig_head_before[last] += 1
                    else:
                        geo_head_before[last] += 1
                    tail_seq.append(last if last in ALL_CHECK else "OTHER")

    # 1,000x permutation null for consecutive tail chaining S1.X - S2.X
    obs_chain = {s: sum(1 for i in range(len(tail_seq) - 1) if tail_seq[i] == s and tail_seq[i + 1] == s) for s in ALL_CHECK}
    null_chain = {s: [] for s in ALL_CHECK}
    perm = tail_seq[:]
    for _ in range(1000):
        random.shuffle(perm)
        for s in ALL_CHECK:
            null_chain[s].append(sum(1 for i in range(len(perm) - 1) if perm[i] == s and perm[i + 1] == s))

    report = {}
    for s in ALL_CHECK:
        s1, s2, st = slot1_cnt[s], slot2_cnt[s], standalone_cnt[s]
        tot_lig = s1 + s2
        s2_rate = s2 / tot_lig if tot_lig else 0.0
        fh, gh = fig_head_before[s], geo_head_before[s]
        fig_share = fh / (fh + gh) if (fh + gh) else 0.0

        mu = statistics.mean(null_chain[s])
        sd = statistics.stdev(null_chain[s]) if len(null_chain[s]) > 1 else 0.0
        z = (obs_chain[s] - mu) / sd if sd > 0 else 0.0
        p_ge = (sum(1 for x in null_chain[s] if x >= obs_chain[s]) + 1) / 1001.0

        report[s] = {
            "tier": "SECONDARY_SLOT2" if s in SECONDARY else "PRIMARY_CONTROL",
            "standalone": st,
            "lig_slot1": s1,
            "lig_slot2_final": s2,
            "slot2_final_rate": round(s2_rate, 3),
            "unique_left_heads": len(partners_before[s]),
            "fig_head_share": round(fig_share, 3),
            "parallel_indel_count": par_indels.get(s, 0),
            "consecutive_chain_obs": obs_chain[s],
            "consecutive_chain_null": round(mu, 2),
            "consecutive_chain_z": round(z, 2),
            "consecutive_chain_p_ge": round(p_ge, 4),
        }

    out = {"modifier_comparison": report}
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 69.2: SECONDARY SLOT-2 MODIFIER DIAGNOSTIC ===")
    print(f"{'Sign':5s} {'Tier':15s} | {'S2_rate':7s} {'Heads':5s} {'FIG%':5s} | {'ParIndel':8s} | {'Chain obs/null (Z, p)':26s}")
    for s in ALL_CHECK:
        r = report[s]
        print(f" {s:4s} {r['tier']:15s} | {r['slot2_final_rate']:7.3f} {r['unique_left_heads']:5d} {r['fig_head_share']*100:4.1f}% | {r['parallel_indel_count']:8d} | {r['consecutive_chain_obs']:3d}/{r['consecutive_chain_null']:5.2f} (Z={r['consecutive_chain_z']:+6.2f}, p={r['consecutive_chain_p_ge']})")


if __name__ == "__main__":
    main()
