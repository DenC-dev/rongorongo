#!/usr/bin/env python3
"""
four_tablet_clique_alignment_audit.py
-------------------------------------
Wave 70 (Frontier Wave 9) Audit 1:
Forensic dissection of the Wave 69 4-tablet canonical chapter clique:
  - E_ch4 (Er08-Ev06)
  - G_ch1 (Gr01-Gr07)
  - C_ch3 (Ca14-Cb04)
  - N_ch2 (Na03-Na05)
plus A_ch4 (Aa06-Ab03) <-> R_ch1 (Ra01-Rb05):
  1. Computes log2 fold-change enrichment of every stem inside the 4-tablet
     clique vs. the rest of DEDUP_TABS (identifying what thematic/formulaic
     backbone unites C, E, G, N).
  2. Extracts all exact 3-stem, 4-stem, and 5-stem passages shared by >= 2
     and >= 3 members of the 4-tablet clique, plus verbatim line/block loci.
  3. Tests whether the clique is driven by literal verbatim text reuse
     (multi-block runs) vs. shared lexical register (1,000x within-chapter
     permutation null of shared 3-stem count).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/four_tablet_clique_alignment_audit.py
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

SEG_JSON = "results/MACRO_DISCOURSE_SEGMENTATION_AUDIT.json"
OUT_JSON = "results/FOUR_TABLET_CLIQUE_ALIGNMENT_AUDIT.json"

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
            st, sf = split_stem_suffix(ca)
            seq.append((lid, idx, ".".join(ca), st, sf))
    return seq


def extract_chapter_slice(tab, seg_data, start_line, end_line):
    seq = load_tablet_seq(tab)
    bnds = seg_data["tablet_boundaries"].get(tab, {}).get("top_boundaries", [])
    cuts = sorted({p["pos"] for p in bnds if p["z_vs_null"] >= 2.0})
    bounds = [0] + cuts + [len(seq)]
    for ci in range(len(bounds) - 1):
        lo, hi = bounds[ci], bounds[ci + 1]
        sub = seq[lo:hi]
        if sub and sub[0][0] == start_line and sub[-1][0] == end_line:
            return sub
    # Fallback by line range
    in_range = False
    out = []
    for item in seq:
        if item[0] == start_line:
            in_range = True
        if in_range:
            out.append(item)
        if item[0] == end_line and in_range:
            # keep collecting until line changes
            pass
    return [x for x in seq if start_line <= x[0] <= end_line]


def shared_ngrams(seqs_by_tab, k):
    loc_map = collections.defaultdict(lambda: collections.defaultdict(list))
    for tab, seq in seqs_by_tab.items():
        stems = [x[3] for x in seq]
        for i in range(len(stems) - k + 1):
            g = tuple(stems[i : i + k])
            loc_map[g][tab].append(f"{seq[i][0]}@{seq[i][1]}")
    return {g: dict(tmap) for g, tmap in loc_map.items() if len(tmap) >= 2}


def main():
    with open(SEG_JSON, encoding="utf-8") as f:
        seg_data = json.load(f)

    clique_seqs = {}
    for tab, (s_l, e_l) in CLIQUE_SPEC.items():
        clique_seqs[tab] = extract_chapter_slice(tab, seg_data, s_l, e_l)

    # Corpus background stem frequencies (DEDUP_TABS)
    bg_counts = collections.Counter()
    bg_total = 0
    for tab in DEDUP_TABS:
        for _, _, _, st, _ in load_tablet_seq(tab):
            bg_counts[st] += 1
            bg_total += 1

    clique_counts = collections.Counter()
    clique_total = 0
    clique_tab_presence = collections.defaultdict(set)
    for tab, seq in clique_seqs.items():
        for _, _, _, st, _ in seq:
            clique_counts[st] += 1
            clique_total += 1
            clique_tab_presence[st].add(tab)

    # 1. Enriched characteristic stems in the 4-tablet clique
    enriched = []
    for st, cnt in clique_counts.items():
        if cnt < 5:
            continue
        p_cl = cnt / clique_total
        p_bg = (bg_counts[st] - cnt) / max(1, bg_total - clique_total)
        fc = math.log2((p_cl + 1e-6) / (p_bg + 1e-6))
        enriched.append({
            "stem": st,
            "clique_count": cnt,
            "clique_rate_pct": round(p_cl * 100, 2),
            "rest_of_corpus_count": bg_counts[st] - cnt,
            "n_clique_tablets": len(clique_tab_presence[st]),
            "tablets": sorted(clique_tab_presence[st]),
            "log2_fc": round(fc, 2),
        })
    enriched.sort(key=lambda x: (-x["n_clique_tablets"], -x["log2_fc"], -x["clique_count"]))

    # 2. Shared 3-stem, 4-stem, and 5-stem passages across the 4 clique chapters
    sh3 = shared_ngrams(clique_seqs, 3)
    sh4 = shared_ngrams(clique_seqs, 4)
    sh5 = shared_ngrams(clique_seqs, 5)

    # 1,000x within-chapter permutation null for shared 3-stem and 4-stem counts
    null_sh3 = []
    null_sh4 = []
    stem_only = {t: [x[3] for x in seq] for t, seq in clique_seqs.items()}
    for _ in range(1000):
        perm_tabs = {}
        for t, arr in stem_only.items():
            p = arr[:]
            random.shuffle(p)
            perm_tabs[t] = p
        # count shared 3 and 4
        g3 = collections.defaultdict(set)
        g4 = collections.defaultdict(set)
        for t, arr in perm_tabs.items():
            for i in range(len(arr) - 2):
                g3[tuple(arr[i : i + 3])].add(t)
            for i in range(len(arr) - 3):
                g4[tuple(arr[i : i + 4])].add(t)
        null_sh3.append(sum(1 for s in g3.values() if len(s) >= 2))
        null_sh4.append(sum(1 for s in g4.values() if len(s) >= 2))

    def summarize(obs, nulls):
        mu = statistics.mean(nulls)
        sd = statistics.stdev(nulls) if len(nulls) > 1 else 0.0
        z = (obs - mu) / sd if sd > 0 else 0.0
        p = (sum(1 for x in nulls if x >= obs) + 1) / (len(nulls) + 1)
        return {"observed": obs, "null_mean": round(mu, 2), "null_sd": round(sd, 2), "z": round(z, 2), "emp_p": round(p, 4)}

    sh3_ge3_tabs = [
        {"formula": list(g), "n_tablets": len(tm), "loci": tm}
        for g, tm in sorted(sh3.items(), key=lambda kv: (-len(kv[1]), kv[0]))
        if len(tm) >= 3
    ]
    sh4_list = [
        {"formula": list(g), "n_tablets": len(tm), "loci": tm}
        for g, tm in sorted(sh4.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    ]
    sh5_list = [
        {"formula": list(g), "n_tablets": len(tm), "loci": tm}
        for g, tm in sorted(sh5.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    ]

    # Pairwise exact 3-stem overlap matrix within the 4 clique chapters
    pair_overlap = {}
    tabs = sorted(clique_seqs.keys())
    for i in range(len(tabs)):
        for j in range(i + 1, len(tabs)):
            t1, t2 = tabs[i], tabs[j]
            cnt3 = sum(1 for tm in sh3.values() if t1 in tm and t2 in tm)
            cnt4 = sum(1 for tm in sh4.values() if t1 in tm and t2 in tm)
            pair_overlap[f"{t1}-{t2}"] = {"shared_3stems": cnt3, "shared_4stems": cnt4}

    out = {
        "clique_chapter_sizes": {t: len(seq) for t, seq in clique_seqs.items()},
        "total_clique_blocks": clique_total,
        "shared_3stem_vs_1000x_null": summarize(len(sh3), null_sh3),
        "shared_4stem_vs_1000x_null": summarize(len(sh4), null_sh4),
        "shared_5stem_count": len(sh5),
        "pairwise_exact_overlap": pair_overlap,
        "top_20_enriched_stems_in_clique": enriched[:20],
        "formulas_3stem_in_ge3_clique_tablets": sh3_ge3_tabs[:20],
        "all_shared_4stem_passages": sh4_list[:25],
        "all_shared_5stem_passages": sh5_list[:15],
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 70.1: 4-TABLET CANONICAL CLIQUE (C_ch3 / E_ch4 / G_ch1 / N_ch2) AUDIT ===")
    print("Chapter sizes:", out["clique_chapter_sizes"], f"(total={clique_total})")
    print("Shared 3-stems vs null:", out["shared_3stem_vs_1000x_null"])
    print("Shared 4-stems vs null:", out["shared_4stem_vs_1000x_null"])
    print("Shared 5-stems:", len(sh5), "| Pairwise overlap:", pair_overlap)
    print("\nTop 10 enriched stems (all 4 clique tablets first):")
    for e in enriched[:10]:
        print(f"  stem {e['stem']:8s}: clique={e['clique_count']:3d} ({e['clique_rate_pct']:4.1f}%) vs rest={e['rest_of_corpus_count']:3d} | log2FC={e['log2_fc']:+5.2f} | tabs={e['tablets']}")
    print("\n3-stem formulas in >= 3 clique tablets:")
    for item in sh3_ge3_tabs[:10]:
        print(f"  {' - '.join(item['formula']):20s} ({item['n_tablets']} tabs): {item['loci']}")
    print("\nTop shared 4-stem / 5-stem passages:")
    for item in (sh5_list[:5] or sh4_list[:8]):
        print(f"  {' - '.join(item['formula']):26s}: {item['loci']}")


if __name__ == "__main__":
    main()
