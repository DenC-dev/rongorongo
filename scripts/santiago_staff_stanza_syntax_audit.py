#!/usr/bin/env python3
"""
santiago_staff_stanza_syntax_audit.py
-------------------------------------
Wave 65 (Frontier Wave 4) Audit 1:
Internal micro-syntax and cross-tablet alignment of the 98 vertical-bar (999)
stanzas on the Santiago Staff (I):
  1. Stanza length distribution (blocks and .76 entries per stanza).
  2. Stanza-opener and stanza-closer locks (1,000x within-stanza permutation null
     testing whether specific atoms/blocks or .76 entries preferentially open
     or close 999-delimited stanzas).
  3. Intra-stanza vs. inter-stanza .76 Slot-1 hub clustering (1,000x stanza-
     membership permutation null preserving stanza .76 counts: tests whether
     999 stanzas group entries sharing a Slot-1 hub or distribute hubs
     independently).
  4. Cross-tablet alignment of I's 98 stanzas against Small Santiago Verso (Gv)
     and Honolulu (T) via normalized 3-block shingles and Slot-1 hub bigrams.

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/santiago_staff_stanza_syntax_audit.py
"""
import collections
import json
import math
import os
import random
import statistics

from santiago_staff_hierarchy_audit import (
    CEIPP_DIR,
    extract_76_segments_with_lines,
    extract_vertical_bar_stanzas_I,
    gini,
)
from phonetic_complement_and_rebus_audit import parse_ceipp_file_fixed

random.seed(42)

OUT_JSON = "results/SANTIAGO_STAFF_STANZA_SYNTAX_AUDIT.json"
ALLO_EQ = {
    "64": "6", "21": "2", "600": "400", "605": "405", "606": "604",
    "290": "280", "710": "700", "52": "10", "62": "10", "132": "50",
    "300": "200",
}


def norm_block(blk: str) -> str:
    return ".".join(ALLO_EQ.get(a, a) for a in blk.split(".") if a and a != "0")


def load_tablet_blocks(tab: str, side_prefix: str = None):
    fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
    fp = os.path.join(CEIPP_DIR, fn)
    blocks = []
    if not os.path.exists(fp):
        return blocks
    for l in parse_ceipp_file_fixed(fp):
        if side_prefix and not l["line_id"].startswith(side_prefix):
            continue
        for b in l["blocks"]:
            atoms = [a for a in b.split(".") if a and a != "0"]
            if atoms:
                blocks.append((l["line_id"], ".".join(atoms)))
    return blocks


def same_stanza_hub_pairs(hub_lists):
    """Total unordered pairs of identical Slot-1 hubs within the same stanza."""
    total = 0
    for hl in hub_lists:
        c = collections.Counter(hl)
        for cnt in c.values():
            if cnt >= 2:
                total += cnt * (cnt - 1) // 2
    return total


def mean_stanza_hub_purity(hub_lists):
    """Mean (max_hub_count / n_hubs) across stanzas with >= 2 .76 entries."""
    purities = []
    for hl in hub_lists:
        if len(hl) >= 2:
            c = collections.Counter(hl)
            purities.append(c.most_common(1)[0][1] / len(hl))
    return statistics.mean(purities) if purities else 0.0


def main():
    stanzas = extract_vertical_bar_stanzas_I()
    n_stanzas = len(stanzas)

    blk_lens = [len(s["blocks"]) for s in stanzas]
    hub_lens = [len(s["slot1_hubs"]) for s in stanzas]

    # 1. Stanza opener & closer locks
    open_has_76 = sum(1 for s in stanzas if "76" in s["blocks"][0].split("."))
    close_has_76 = sum(1 for s in stanzas if "76" in s["blocks"][-1].split("."))
    open_heads = collections.Counter(s["blocks"][0].split(".")[0] for s in stanzas)
    close_heads = collections.Counter(s["blocks"][-1].split(".")[0] for s in stanzas)
    open_blocks = collections.Counter(s["blocks"][0] for s in stanzas)
    close_blocks = collections.Counter(s["blocks"][-1] for s in stanzas)

    # 1,000x within-stanza block-order permutation null
    N_PERM = 1000
    null_open_76 = []
    null_close_76 = []
    null_open_head_counts = collections.defaultdict(list)
    null_close_head_counts = collections.defaultdict(list)
    top_open_keys = [k for k, _ in open_heads.most_common(10)]
    top_close_keys = [k for k, _ in close_heads.most_common(10)]

    for _ in range(N_PERM):
        o76 = 0
        c76 = 0
        oh = collections.Counter()
        ch = collections.Counter()
        for s in stanzas:
            blks = s["blocks"]
            if len(blks) == 1:
                first_b = last_b = blks[0]
            else:
                i1, i2 = random.sample(range(len(blks)), 2)
                first_b, last_b = blks[i1], blks[i2]
            if "76" in first_b.split("."):
                o76 += 1
            if "76" in last_b.split("."):
                c76 += 1
            oh[first_b.split(".")[0]] += 1
            ch[last_b.split(".")[0]] += 1
        null_open_76.append(o76)
        null_close_76.append(c76)
        for k in top_open_keys:
            null_open_head_counts[k].append(oh[k])
        for k in top_close_keys:
            null_close_head_counts[k].append(ch[k])

    def summarize_perm(obs, nulls):
        mu = statistics.mean(nulls)
        sd = statistics.stdev(nulls) if len(nulls) > 1 else 0.0
        z = (obs - mu) / sd if sd > 0 else 0.0
        p_ge = (sum(1 for x in nulls if x >= obs) + 1) / (len(nulls) + 1)
        p_le = (sum(1 for x in nulls if x <= obs) + 1) / (len(nulls) + 1)
        return {
            "observed": obs,
            "null_mean": round(mu, 3),
            "null_sd": round(sd, 3),
            "z": round(z, 2),
            "emp_p_ge": round(p_ge, 4),
            "emp_p_le": round(p_le, 4),
        }

    open_head_stats = {
        k: summarize_perm(open_heads[k], null_open_head_counts[k])
        for k in top_open_keys
    }
    close_head_stats = {
        k: summarize_perm(close_heads[k], null_close_head_counts[k])
        for k in top_close_keys
    }

    # 2. Intra-stanza vs. inter-stanza .76 hub clustering
    hub_lists = [s["slot1_hubs"] for s in stanzas]
    flat_hubs = [h for hl in hub_lists for h in hl]
    stanza_hub_sizes = [len(hl) for hl in hub_lists]

    obs_same_pairs = same_stanza_hub_pairs(hub_lists)
    obs_purity = mean_stanza_hub_purity(hub_lists)

    # Also test excluding the dominant self-hub "76" to see if non-76 hubs cluster
    hub_lists_no76 = [[h for h in hl if h != "76"] for hl in hub_lists]
    flat_no76 = [h for hl in hub_lists_no76 for h in hl]
    sizes_no76 = [len(hl) for hl in hub_lists_no76]
    obs_same_no76 = same_stanza_hub_pairs(hub_lists_no76)
    obs_purity_no76 = mean_stanza_hub_purity(hub_lists_no76)

    null_same_pairs = []
    null_purity = []
    null_same_no76 = []
    null_purity_no76 = []

    for _ in range(N_PERM):
        perm = flat_hubs[:]
        random.shuffle(perm)
        rebuilt = []
        idx = 0
        for sz in stanza_hub_sizes:
            rebuilt.append(perm[idx : idx + sz])
            idx += sz
        null_same_pairs.append(same_stanza_hub_pairs(rebuilt))
        null_purity.append(mean_stanza_hub_purity(rebuilt))

        perm2 = flat_no76[:]
        random.shuffle(perm2)
        rebuilt2 = []
        idx = 0
        for sz in sizes_no76:
            rebuilt2.append(perm2[idx : idx + sz])
            idx += sz
        null_same_no76.append(same_stanza_hub_pairs(rebuilt2))
        null_purity_no76.append(mean_stanza_hub_purity(rebuilt2))

    # Identify top-purity multi-entry stanzas (>= 4 .76 entries)
    notable_stanzas = []
    for s in stanzas:
        hl = s["slot1_hubs"]
        if len(hl) >= 4:
            c = collections.Counter(hl)
            top_h, top_c = c.most_common(1)[0]
            notable_stanzas.append({
                "stanza_id": s["id"],
                "start_line": s["start_line"],
                "n_blocks": len(s["blocks"]),
                "n_76_entries": len(hl),
                "top_hub": top_h,
                "top_hub_count": top_c,
                "purity": round(top_c / len(hl), 3),
                "hub_sequence": hl[:12],
            })
    notable_stanzas.sort(key=lambda x: (-x["purity"], -x["n_76_entries"]))

    # 3. Cross-tablet alignment of I's 98 stanzas against Gv and T
    gv_blocks = load_tablet_blocks("G", side_prefix="Gv")
    t_blocks = load_tablet_blocks("T")
    gv_segs = extract_76_segments_with_lines("G")
    t_segs = extract_76_segments_with_lines("T")

    def build_shingle_index(blocks, k=3):
        idx = collections.defaultdict(list)
        norms = [norm_block(b) for _, b in blocks]
        for i in range(len(norms) - k + 1):
            sh = tuple(norms[i : i + k])
            idx[sh].append((blocks[i][0], i))
        return idx

    gv_sh3 = build_shingle_index(gv_blocks, 3)
    t_sh3 = build_shingle_index(t_blocks, 3)

    gv_hub_bigrams = collections.Counter(
        (gv_segs[i]["slot1"], gv_segs[i + 1]["slot1"])
        for i in range(len(gv_segs) - 1)
    )
    t_hub_bigrams = collections.Counter(
        (t_segs[i]["slot1"], t_segs[i + 1]["slot1"])
        for i in range(len(t_segs) - 1)
    )

    stanza_gv_hits = []
    stanza_t_hits = []
    for s in stanzas:
        norms = [norm_block(b) for b in s["blocks"]]
        gv_matches = []
        t_matches = []
        for i in range(len(norms) - 2):
            sh = tuple(norms[i : i + 3])
            if sh in gv_sh3:
                gv_matches.append({"shingle": list(sh), "gv_locs": gv_sh3[sh][:3]})
            if sh in t_sh3:
                t_matches.append({"shingle": list(sh), "t_locs": t_sh3[sh][:3]})
        if gv_matches:
            stanza_gv_hits.append({
                "stanza_id": s["id"],
                "start_line": s["start_line"],
                "n_matches": len(gv_matches),
                "sample_matches": gv_matches[:3],
            })
        if t_matches:
            stanza_t_hits.append({
                "stanza_id": s["id"],
                "start_line": s["start_line"],
                "n_matches": len(t_matches),
                "sample_matches": t_matches[:3],
            })

    i_hub_bigrams = collections.Counter()
    for hl in hub_lists:
        for i in range(len(hl) - 1):
            i_hub_bigrams[(hl[i], hl[i + 1])] += 1

    shared_i_gv_hub_bigrams = sorted(
        [(list(bg), i_hub_bigrams[bg], gv_hub_bigrams[bg]) for bg in i_hub_bigrams if bg in gv_hub_bigrams],
        key=lambda x: -(x[1] + x[2]),
    )
    shared_i_t_hub_bigrams = sorted(
        [(list(bg), i_hub_bigrams[bg], t_hub_bigrams[bg]) for bg in i_hub_bigrams if bg in t_hub_bigrams],
        key=lambda x: -(x[1] + x[2]),
    )

    out = {
        "n_stanzas": n_stanzas,
        "total_blocks_in_stanzas": sum(blk_lens),
        "total_76_entries_in_stanzas": len(flat_hubs),
        "stanza_length_blocks": {
            "min": min(blk_lens),
            "median": statistics.median(blk_lens),
            "mean": round(statistics.mean(blk_lens), 2),
            "max": max(blk_lens),
        },
        "stanza_length_76_entries": {
            "min": min(hub_lens),
            "median": statistics.median(hub_lens),
            "mean": round(statistics.mean(hub_lens), 2),
            "max": max(hub_lens),
            "zero_76_stanzas": sum(1 for x in hub_lens if x == 0),
        },
        "opener_closer_76_locks": {
            "stanza_opens_with_76": summarize_perm(open_has_76, null_open_76),
            "stanza_closes_with_76": summarize_perm(close_has_76, null_close_76),
            "top_open_blocks": open_blocks.most_common(10),
            "top_close_blocks": close_blocks.most_common(10),
            "top_open_heads_vs_null": open_head_stats,
            "top_close_heads_vs_null": close_head_stats,
        },
        "intra_stanza_hub_clustering": {
            "all_hubs_same_stanza_pairs": summarize_perm(obs_same_pairs, null_same_pairs),
            "all_hubs_mean_purity": summarize_perm(round(obs_purity, 4), null_purity),
            "excl_self76_same_stanza_pairs": summarize_perm(obs_same_no76, null_same_no76),
            "excl_self76_mean_purity": summarize_perm(round(obs_purity_no76, 4), null_purity_no76),
            "top_pure_stanzas_ge4_entries": notable_stanzas[:12],
        },
        "cross_tablet_stanza_alignment": {
            "gv_total_blocks": len(gv_blocks),
            "t_total_blocks": len(t_blocks),
            "stanzas_matching_gv_3shingles": len(stanza_gv_hits),
            "stanzas_matching_t_3shingles": len(stanza_t_hits),
            "gv_hits_detail": stanza_gv_hits[:10],
            "t_hits_detail": stanza_t_hits[:10],
            "shared_i_gv_hub_bigrams_count": len(shared_i_gv_hub_bigrams),
            "shared_i_t_hub_bigrams_count": len(shared_i_t_hub_bigrams),
            "top_shared_i_gv_hub_bigrams": shared_i_gv_hub_bigrams[:15],
            "top_shared_i_t_hub_bigrams": shared_i_t_hub_bigrams[:15],
        },
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== SANTIAGO STAFF 98-STANZA SYNTAX AUDIT ===")
    print(f"Stanzas: {n_stanzas} | Blocks: {sum(blk_lens)} (median {out['stanza_length_blocks']['median']}, mean {out['stanza_length_blocks']['mean']}, max {out['stanza_length_blocks']['max']})")
    print(f".76 entries: {len(flat_hubs)} (median {out['stanza_length_76_entries']['median']}, mean {out['stanza_length_76_entries']['mean']}, zero-76: {out['stanza_length_76_entries']['zero_76_stanzas']})")
    print("Opens with .76:", out["opener_closer_76_locks"]["stanza_opens_with_76"])
    print("Closes with .76:", out["opener_closer_76_locks"]["stanza_closes_with_76"])
    print("Intra-stanza hub pairs (all):", out["intra_stanza_hub_clustering"]["all_hubs_same_stanza_pairs"])
    print("Intra-stanza hub pairs (excl 76):", out["intra_stanza_hub_clustering"]["excl_self76_same_stanza_pairs"])
    print("Intra-stanza purity (all):", out["intra_stanza_hub_clustering"]["all_hubs_mean_purity"])
    print("Intra-stanza purity (excl 76):", out["intra_stanza_hub_clustering"]["excl_self76_mean_purity"])
    print(f"3-shingle stanza hits: Gv={len(stanza_gv_hits)}, T={len(stanza_t_hits)} | Shared hub bigrams: Gv={len(shared_i_gv_hub_bigrams)}, T={len(shared_i_t_hub_bigrams)}")


if __name__ == "__main__":
    main()
