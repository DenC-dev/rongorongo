#!/usr/bin/env python3
"""
line_wrap_and_boustrophedon_audit.py
------------------------------------
Wave 65 (Frontier Wave 4) Audit 3:
Transcription-independent boundary probe testing whether Rongorongo scribes
respected linguistic/structural phrase boundaries at line wraps and recto->verso
transitions across DEDUP_TABS:
  1. High-PMI bigrams & exact reduplications (X - X) across line wraps vs.
     within-line adjacent pairs, benchmarked against a 1,000x circular-shift
     line-boundary permutation null (preserving exact line lengths per tablet).
  2. Specific targeted structural pairs across line breaks:
       - Davletshin 63-1 (TOKI-ki) and 11-10
       - ABAB couplets
  3. Line-initial (BOS) vs. line-final (EOS) sign enrichment across DEDUP_TABS
     (z-scored against within-line frequencies) stratified by FIG vs. GEO.

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/line_wrap_and_boustrophedon_audit.py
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

random.seed(42)

OUT_JSON = "results/LINE_WRAP_AND_BOUSTROPHEDON_AUDIT.json"
FIG_MIN = 200


def is_fig(a: str) -> bool:
    return a.isdigit() and int(a) >= FIG_MIN


def load_tablet_lines(tab: str):
    fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
    fp = os.path.join(CEIPP_DIR, fn)
    lines = []
    if not os.path.exists(fp):
        return lines
    for l in parse_ceipp_file_fixed(fp):
        lid = l["line_id"]
        blks = []
        for b in l["blocks"]:
            atoms = [a for a in b.split(".") if a and a != "0"]
            if atoms:
                blks.append(".".join(atoms))
        if blks:
            side = "v" if "v" in lid.lower() else ("r" if "r" in lid.lower() else "a")
            lines.append({"line_id": lid, "side": side, "blocks": blks})
    return lines


def summarize_perm(obs, nulls):
    mu = statistics.mean(nulls)
    sd = statistics.stdev(nulls) if len(nulls) > 1 else 0.0
    z = (obs - mu) / sd if sd > 0 else 0.0
    p_le = (sum(1 for x in nulls if x <= obs) + 1) / (len(nulls) + 1)
    p_ge = (sum(1 for x in nulls if x >= obs) + 1) / (len(nulls) + 1)
    return {
        "observed": obs,
        "null_mean": round(mu, 3),
        "null_sd": round(sd, 3),
        "oe_ratio": round(obs / mu, 4) if mu > 0 else None,
        "z": round(z, 2),
        "emp_p_le": round(p_le, 4),
        "emp_p_ge": round(p_ge, 4),
    }


def main():
    tab_data = {}
    all_bigrams = collections.Counter()
    all_unigrams = collections.Counter()
    total_blocks = 0

    for tab in DEDUP_TABS:
        lines = load_tablet_lines(tab)
        if len(lines) < 2:
            continue
        flat = []
        wrap_indices = set()
        side_flip_indices = set()

        cursor = 0
        for li, l in enumerate(lines):
            blks = l["blocks"]
            flat.extend(blks)
            if li + 1 < len(lines):
                if lines[li + 1]["side"] == l["side"]:
                    wrap_indices.add(cursor + len(blks) - 1)
                else:
                    side_flip_indices.add(cursor + len(blks) - 1)
            cursor += len(blks)

        if len(flat) < 10 or not wrap_indices:
            continue

        tab_data[tab] = {
            "lines": lines,
            "flat": flat,
            "wrap_indices": wrap_indices,
            "side_flip_indices": side_flip_indices,
        }
        total_blocks += len(flat)
        for b in flat:
            all_unigrams[b] += 1
        for i in range(len(flat) - 1):
            all_bigrams[(flat[i], flat[i + 1])] += 1

    scored_bigrams = []
    n_bg = sum(all_bigrams.values())
    for (b1, b2), cnt in all_bigrams.items():
        if cnt >= 5:
            pmi = math.log2((cnt / n_bg) / ((all_unigrams[b1] / total_blocks) * (all_unigrams[b2] / total_blocks)))
            scored_bigrams.append((pmi, cnt, (b1, b2)))
    scored_bigrams.sort(reverse=True)
    top50_pmi_set = {bg for _, _, bg in scored_bigrams[:50]}
    top50_freq_set = {bg for bg, _ in all_bigrams.most_common(50)}

    def count_crossings(shift_map):
        top50_pmi_cross = 0
        top50_freq_cross = 0
        xx_cross = 0
        abab_cross = 0
        pair_63_1_cross = 0
        pair_11_10_cross = 0
        total_wraps = 0

        for tab, td in tab_data.items():
            flat = td["flat"]
            n = len(flat)
            sh = shift_map[tab]
            for w in td["wrap_indices"]:
                i = (w + sh) % (n - 1)
                total_wraps += 1
                b1, b2 = flat[i], flat[i + 1]
                if (b1, b2) in top50_pmi_set:
                    top50_pmi_cross += 1
                if (b1, b2) in top50_freq_set:
                    top50_freq_cross += 1
                if b1 == b2:
                    xx_cross += 1
                if i >= 1 and i + 2 < n and flat[i - 1] == flat[i + 1] and flat[i] == flat[i + 2] and flat[i - 1] != flat[i]:
                    abab_cross += 1
                if b1.split(".")[0] == "63" and b2.split(".")[0] == "1":
                    pair_63_1_cross += 1
                if b1.split(".")[0] == "11" and b2.split(".")[0] == "10":
                    pair_11_10_cross += 1

        return {
            "total_wraps": total_wraps,
            "top50_pmi_cross": top50_pmi_cross,
            "top50_freq_cross": top50_freq_cross,
            "xx_cross": xx_cross,
            "abab_cross": abab_cross,
            "pair_63_1_cross": pair_63_1_cross,
            "pair_11_10_cross": pair_11_10_cross,
        }

    obs = count_crossings({t: 0 for t in tab_data})

    N_PERM = 1000
    nulls = collections.defaultdict(list)
    for _ in range(N_PERM):
        sh_map = {t: random.randint(1, len(td["flat"]) - 2) for t, td in tab_data.items()}
        res = count_crossings(sh_map)
        for k, v in res.items():
            if k != "total_wraps":
                nulls[k].append(v)

    side_flip_stats = {
        "total_side_flips": sum(len(td["side_flip_indices"]) for td in tab_data.values()),
        "top50_pmi_across_side_flip": 0,
        "xx_across_side_flip": 0,
    }
    for td in tab_data.values():
        flat = td["flat"]
        for sf in td["side_flip_indices"]:
            b1, b2 = flat[sf], flat[sf + 1]
            if (b1, b2) in top50_pmi_set:
                side_flip_stats["top50_pmi_across_side_flip"] += 1
            if b1 == b2:
                side_flip_stats["xx_across_side_flip"] += 1

    bos_heads = collections.Counter()
    eos_heads = collections.Counter()
    mid_heads = collections.Counter()
    bos_fig = eos_fig = mid_fig = 0
    bos_n = eos_n = mid_n = 0

    for td in tab_data.values():
        for l in td["lines"]:
            blks = l["blocks"]
            if len(blks) < 3:
                continue
            h_first = blks[0].split(".")[0]
            h_last = blks[-1].split(".")[0]
            bos_heads[h_first] += 1
            eos_heads[h_last] += 1
            bos_n += 1
            eos_n += 1
            if is_fig(h_first):
                bos_fig += 1
            if is_fig(h_last):
                eos_fig += 1
            for b in blks[1:-1]:
                hm = b.split(".")[0]
                mid_heads[hm] += 1
                mid_n += 1
                if is_fig(hm):
                    mid_fig += 1

    bos_enrich = []
    eos_enrich = []
    for h, m_cnt in mid_heads.items():
        tot = m_cnt + bos_heads[h] + eos_heads[h]
        if tot < 30:
            continue
        p_mid = m_cnt / mid_n
        if p_mid == 0:
            continue
        b_exp = bos_n * p_mid
        b_sd = math.sqrt(bos_n * p_mid * (1 - p_mid))
        b_z = (bos_heads[h] - b_exp) / b_sd if b_sd > 0 else 0.0
        bos_enrich.append({
            "head": h,
            "bos_count": bos_heads[h],
            "expected": round(b_exp, 2),
            "ratio": round(bos_heads[h] / b_exp, 2) if b_exp > 0 else 0.0,
            "z": round(b_z, 2),
            "class": "FIG" if is_fig(h) else "GEO",
        })

        e_exp = eos_n * p_mid
        e_sd = math.sqrt(eos_n * p_mid * (1 - p_mid))
        e_z = (eos_heads[h] - e_exp) / e_sd if e_sd > 0 else 0.0
        eos_enrich.append({
            "head": h,
            "eos_count": eos_heads[h],
            "expected": round(e_exp, 2),
            "ratio": round(eos_heads[h] / e_exp, 2) if e_exp > 0 else 0.0,
            "z": round(e_z, 2),
            "class": "FIG" if is_fig(h) else "GEO",
        })

    bos_enrich.sort(key=lambda x: -x["z"])
    eos_enrich.sort(key=lambda x: -x["z"])

    tot_xx = sum(cnt for (b1, b2), cnt in all_bigrams.items() if b1 == b2)
    tot_63_1 = sum(cnt for (b1, b2), cnt in all_bigrams.items() if b1.split(".")[0] == "63" and b2.split(".")[0] == "1")
    tot_11_10 = sum(cnt for (b1, b2), cnt in all_bigrams.items() if b1.split(".")[0] == "11" and b2.split(".")[0] == "10")

    out = {
        "tablets": list(tab_data.keys()),
        "total_blocks": total_blocks,
        "total_same_side_line_wraps": obs["total_wraps"],
        "line_wrap_boundary_tests_1000x_circular_null": {
            "top50_high_pmi_bigrams": summarize_perm(obs["top50_pmi_cross"], nulls["top50_pmi_cross"]),
            "top50_freq_bigrams": summarize_perm(obs["top50_freq_cross"], nulls["top50_freq_cross"]),
            "exact_reduplication_XX": {
                "corpus_total": tot_xx,
                **summarize_perm(obs["xx_cross"], nulls["xx_cross"]),
            },
            "abab_couplets": summarize_perm(obs["abab_cross"], nulls["abab_cross"]),
            "pair_63_1_TOKI_ki": {
                "corpus_total": tot_63_1,
                **summarize_perm(obs["pair_63_1_cross"], nulls["pair_63_1_cross"]),
            },
            "pair_11_10": {
                "corpus_total": tot_11_10,
                **summarize_perm(obs["pair_11_10_cross"], nulls["pair_11_10_cross"]),
            },
        },
        "recto_verso_side_flip_stats": side_flip_stats,
        "line_edge_graphic_rates": {
            "bos_n": bos_n,
            "bos_fig_rate": round(bos_fig / bos_n, 4) if bos_n else 0.0,
            "eos_n": eos_n,
            "eos_fig_rate": round(eos_fig / eos_n, 4) if eos_n else 0.0,
            "mid_n": mid_n,
            "mid_fig_rate": round(mid_fig / mid_n, 4) if mid_n else 0.0,
        },
        "top_10_line_initial_enriched_heads": bos_enrich[:10],
        "top_10_line_final_enriched_heads": eos_enrich[:10],
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== LINE-WRAP & BOUSTROPHEDON PHRASE-BOUNDARY AUDIT ===")
    print(f"DEDUP_TABS: {len(tab_data)} tablets | {total_blocks} blocks | {obs['total_wraps']} same-side line wraps")
    for k, v in out["line_wrap_boundary_tests_1000x_circular_null"].items():
        print(f"  {k:26s}: obs={v['observed']} vs null={v['null_mean']}±{v['null_sd']} (O/E={v['oe_ratio']}, Z={v['z']}, p_le={v['emp_p_le']})")
    print("Line-edge FIG rates:", out["line_edge_graphic_rates"])
    print("Top BOS heads:", [(x["head"], x["bos_count"], x["z"]) for x in bos_enrich[:5]])
    print("Top EOS heads:", [(x["head"], x["eos_count"], x["z"]) for x in eos_enrich[:5]])


if __name__ == "__main__":
    main()
