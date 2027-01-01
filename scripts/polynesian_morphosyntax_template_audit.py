#!/usr/bin/env python3
"""
polynesian_morphosyntax_template_audit.py
-----------------------------------------
Wave 67 (Frontier Wave 6) Audit 4:
Tests whether Rongorongo's inter-block syntax is pre-modifying (like spoken
East Polynesian / Rapa Nui preposed TAM & determiner particles: te, he, ka,
i, ki, o, a) even though intra-block ligatures are 92.5% suffixing:
  1. For every top-25 core sign in DEDUP_TABS, measures directional asymmetry
     in TWO separate domains:
       (a) Intra-block (`X.Y` vs. `Y.X`, i.e., prefix vs. suffix inside ligatures),
       (b) Inter-block (`X - Y` vs. `Y - X` where X is a standalone functional/
           GEO sign and Y is a FIG/content block).
  2. Benchmarks inter-block `GEO -> FIG` vs. `FIG -> GEO` polarity against
     a 1,000x within-tablet permutation null and compares directly to spoken
     Rapa Nui oral-corpus preposed vs. postposed function-word polarity.

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/polynesian_morphosyntax_template_audit.py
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
from stem_paradigm_kober_grid_audit import canon_atom, is_fig
from allograph_collapsed_zipf_and_entropy_audit import load_rapanui_words

random.seed(42)

OUT_JSON = "results/POLYNESIAN_MORPHOSYNTAX_TEMPLATE_AUDIT.json"

# Rapa Nui core grammatical particles (Kieviet 2017)
RN_PREPOSED = {"te", "he", "ka", "ko", "ki", "mo", "ma", "pe", "me", "e", "i", "o", "a", "ku", "ina"}
RN_POSTPOSED = {"nei", "na", "era", "ro", "atu", "mai", "ai", "hoa"}


def main():
    tab_blocks = {}
    intra_first = collections.Counter()
    intra_last = collections.Counter()
    atom_freq = collections.Counter()

    for tab in DEDUP_TABS:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        seq = []
        for l in parse_ceipp_file_fixed(fp):
            for b in l["blocks"]:
                ra = [a for a in b.split(".") if a and a != "0"]
                if not ra:
                    continue
                ca = [canon_atom(a) for a in ra]
                for a in ca:
                    atom_freq[a] += 1
                if len(ca) >= 2:
                    intra_first[ca[0]] += 1
                    intra_last[ca[-1]] += 1
                seq.append(ca)
        if seq:
            tab_blocks[tab] = seq

    # Inter-block standalone GEO preceding FIG (`GEO - FIG`) vs following FIG (`FIG - GEO`)
    top_geo = [a for a, _ in atom_freq.most_common(40) if not is_fig(a)][:18]
    inter_pre_fig = collections.Counter()   # standalone X immediately before a FIG-headed block
    inter_post_fig = collections.Counter()  # standalone X immediately after a FIG-headed block

    obs_geo_to_fig = 0
    obs_fig_to_geo = 0

    for tab, seq in tab_blocks.items():
        for i in range(len(seq) - 1):
            b1, b2 = seq[i], seq[i + 1]
            f1, f2 = is_fig(b1[0]), is_fig(b2[0])
            if (not f1) and f2:
                obs_geo_to_fig += 1
                if len(b1) == 1:
                    inter_pre_fig[b1[0]] += 1
            elif f1 and (not f2):
                obs_fig_to_geo += 1
                if len(b2) == 1:
                    inter_post_fig[b2[0]] += 1

    # 1,000x within-tablet block-order permutation null for inter-block GEO->FIG vs FIG->GEO
    N_PERM = 1000
    null_diff = []
    null_sign_pre_rate = collections.defaultdict(list)
    for _ in range(N_PERM):
        g2f = 0
        f2g = 0
        p_pre = collections.Counter()
        p_post = collections.Counter()
        for tab, seq in tab_blocks.items():
            perm = seq[:]
            random.shuffle(perm)
            for i in range(len(perm) - 1):
                b1, b2 = perm[i], perm[i + 1]
                f1, f2 = is_fig(b1[0]), is_fig(b2[0])
                if (not f1) and f2:
                    g2f += 1
                    if len(b1) == 1:
                        p_pre[b1[0]] += 1
                elif f1 and (not f2):
                    f2g += 1
                    if len(b2) == 1:
                        p_post[b2[0]] += 1
        null_diff.append(g2f - f2g)
        for s in top_geo:
            tot = p_pre[s] + p_post[s]
            if tot > 0:
                null_sign_pre_rate[s].append(p_pre[s] / tot)

    # Per-sign comparison: intra-block suffix rate vs inter-block pre-FIG rate
    sign_polarity = []
    for s in top_geo:
        i_tot = intra_first[s] + intra_last[s]
        intra_suff_rate = intra_last[s] / i_tot if i_tot else None
        b_pre = inter_pre_fig[s]
        b_post = inter_post_fig[s]
        b_tot = b_pre + b_post
        inter_pre_rate = b_pre / b_tot if b_tot else None

        z_pre = None
        p_two = None
        if b_tot >= 10 and null_sign_pre_rate[s]:
            mu = statistics.mean(null_sign_pre_rate[s])
            sd = statistics.stdev(null_sign_pre_rate[s])
            z_pre = round((inter_pre_rate - mu) / sd, 2) if sd > 0 else 0.0
            # exact two-sided binomial around 0.5
            lo = min(b_pre, b_post)
            p_two = round(min(1.0, sum(math.comb(b_tot, k) * (0.5 ** b_tot) for k in range(lo + 1)) * 2.0), 4)

        sign_polarity.append({
            "sign": s,
            "intra_first": intra_first[s],
            "intra_last": intra_last[s],
            "intra_suffix_rate": round(intra_suff_rate, 3) if intra_suff_rate is not None else None,
            "inter_standalone_pre_FIG": b_pre,
            "inter_standalone_post_FIG": b_post,
            "inter_pre_FIG_rate": round(inter_pre_rate, 3) if inter_pre_rate is not None else None,
            "inter_z_vs_null": z_pre,
            "inter_binom_p": p_two,
        })

    # Benchmark against spoken Rapa Nui oral corpus
    rn_words = load_rapanui_words()
    rn_pre_content = 0
    rn_post_content = 0
    rn_all_func = RN_PREPOSED | RN_POSTPOSED
    for i in range(len(rn_words) - 1):
        w1, w2 = rn_words[i], rn_words[i + 1]
        if w1 in RN_PREPOSED and w2 not in rn_all_func:
            rn_pre_content += 1
        if w1 not in rn_all_func and w2 in RN_POSTPOSED:
            rn_post_content += 1

    out = {
        "inter_block_global_geo_fig": {
            "geo_to_fig": obs_geo_to_fig,
            "fig_to_geo": obs_fig_to_geo,
            "diff_geo2fig_minus_fig2geo": obs_geo_to_fig - obs_fig_to_geo,
            "null_mean_diff": round(statistics.mean(null_diff), 2),
            "null_sd_diff": round(statistics.stdev(null_diff), 2),
        },
        "rapanui_oral_benchmark": {
            "total_words": len(rn_words),
            "preposed_particle_before_content": rn_pre_content,
            "postposed_particle_after_content": rn_post_content,
            "preposed_share": round(rn_pre_content / (rn_pre_content + rn_post_content), 4) if (rn_pre_content + rn_post_content) else None,
        },
        "top_18_geo_signs_intra_vs_inter_polarity": sign_polarity,
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 67.4: POLYNESIAN MORPHOSYNTAX TEMPLATE AUDIT ===")
    rn = out["rapanui_oral_benchmark"]
    print(f"Rapa Nui oral ({rn['total_words']} words): preposed={rn['preposed_particle_before_content']} vs postposed={rn['postposed_particle_after_content']} ({rn['preposed_share']*100:.1f}% preposed)")
    print(f"Rongorongo inter-block: GEO->FIG={obs_geo_to_fig} vs FIG->GEO={obs_fig_to_geo}")
    print("\nTop GEO signs (intra-block suffix rate vs inter-block pre-FIG rate):")
    for sp in sign_polarity:
        if sp["inter_binom_p"] is not None and sp["inter_binom_p"] <= 0.05:
            flag = " <-- SIG!"
        else:
            flag = ""
        print(f"  sign {sp['sign']:3s}: intra_suff={str(sp['intra_suffix_rate']):5s} | inter pre/post FIG = {sp['inter_standalone_pre_FIG']:3d}/{sp['inter_standalone_post_FIG']:3d} ({str(sp['inter_pre_FIG_rate']):5s}, Z={str(sp['inter_z_vs_null']):5s}, p={sp['inter_binom_p']}){flag}")


if __name__ == "__main__":
    main()
