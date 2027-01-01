#!/usr/bin/env python3
"""
stem_paradigm_kober_grid_audit.py
---------------------------------
Wave 66 (Frontier Wave 5) Audit:
Allograph-Collapsed Stem-Stripping, Kober-Style Paradigm Grid & Syntactic
Shift Test across DEDUP_TABS:
  1. Applies the empirically verified Wave-2/Wave-65 allograph collapse
     (21->2, 710->700, 600->400, 290->280, 132->50, 256->254, 64->6,
      300->200, 606->604, 62->10, 52->10) and measures vocabulary compression.
  2. Strips trailing bound/optional suffixes (76, 10, 3, 6, 63, 74, 549, 61, 1)
     from every block in DEDUP_TABS to separate bare stem + suffix chain.
  3. Builds the Stem x Suffix Paradigm Matrix (stratified by FIG vs. GEO stems):
       - Computes exact suffix-pair co-occurrence PMI across stems vs. a 1,000x
         null (testing whether stems split into distinct inflectional/declension
         classes, e.g., Animate/FIG vs. Inanimate/GEO).
       - Extracts complete Kober-style paradigm grids (stems sharing >= 4
         suffix states including bare stem) and compares grid density against
         a 1,000x suffix-assignment permutation null.
  4. Syntactic-Frame Shift Test (Grammatical vs. Lexical/Phonetic Suffixes):
       For each suffix X, computes the cosine similarity between the external
       (left + right block) context distribution of `S.X` vs. bare `S` across
       all stems taking both, AND the consistency of `S.X`'s external context
       across *different* stems S1 != S2 (high cross-stem similarity = uniform
       grammatical/syntactic frame; low = stem-specific lexical/phonetic role).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/stem_paradigm_kober_grid_audit.py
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

OUT_JSON = "results/STEM_PARADIGM_KOBER_GRID_AUDIT.json"
FIG_MIN = 200

# Verified empirical allograph merges (Wave 2 + Wave 65)
CANON_MAP = {
    "21": "2",
    "710": "700",
    "600": "400",
    "290": "280",
    "132": "50",
    "256": "254",
    "64": "6",
    "300": "200",
    "606": "604",
    "62": "10",
    "52": "10",
}

# Core bound/optional suffixes (Wave 2B + Wave 65 92.5% suffix indels) + .1 (head-locked control)
CORE_SUFFIXES = ["76", "10", "3", "6", "63", "74", "549", "61", "1"]
SUFFIX_SET = set(CORE_SUFFIXES)


def is_fig(a: str) -> bool:
    return a.isdigit() and int(a) >= FIG_MIN


def canon_atom(a: str) -> str:
    return CANON_MAP.get(a, a)


def split_stem_suffix(atoms):
    """Peel trailing suffixes from a canonized atom list, leaving >= 1 stem atom."""
    if len(atoms) == 1:
        return atoms[0], "BARE"
    cut = len(atoms)
    while cut > 1 and atoms[cut - 1] in SUFFIX_SET:
        cut -= 1
    stem = ".".join(atoms[:cut])
    suffs = atoms[cut:]
    if not suffs:
        return ".".join(atoms), "BARE"
    return stem, ".".join(suffs)


def cosine_counter(c1: collections.Counter, c2: collections.Counter) -> float:
    if not c1 or not c2:
        return 0.0
    common = set(c1.keys()) & set(c2.keys())
    num = sum(c1[k] * c2[k] for k in common)
    if num == 0:
        return 0.0
    d1 = math.sqrt(sum(v * v for v in c1.values()))
    d2 = math.sqrt(sum(v * v for v in c2.values()))
    return num / (d1 * d2)


def main():
    raw_block_types = set()
    canon_block_types = set()
    raw_atom_types = set()
    canon_atom_types = set()

    # Load streams per tablet
    streams = {}
    total_blocks = 0
    for tab in DEDUP_TABS:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        seq = []
        for l in parse_ceipp_file_fixed(fp):
            for b in l["blocks"]:
                raw_atoms = [a for a in b.split(".") if a and a != "0"]
                if not raw_atoms:
                    continue
                c_atoms = [canon_atom(a) for a in raw_atoms]
                raw_block_types.add(".".join(raw_atoms))
                canon_block_types.add(".".join(c_atoms))
                raw_atom_types.update(raw_atoms)
                canon_atom_types.update(c_atoms)
                stem, suff = split_stem_suffix(c_atoms)
                seq.append({
                    "blk": ".".join(c_atoms),
                    "head": c_atoms[0],
                    "stem": stem,
                    "suff": suff,
                    "last_suff": suff.split(".")[-1] if suff != "BARE" else "BARE",
                })
                total_blocks += 1
        if seq:
            streams[tab] = seq

    # 1. Paradigm matrix: stem -> Counter(last_suff / full_suff)
    stem_totals = collections.Counter()
    stem_suff_counts = collections.defaultdict(collections.Counter)
    stem_full_suff_counts = collections.defaultdict(collections.Counter)
    suff_totals = collections.Counter()

    # Contexts for Syntactic-Frame Shift Test
    # ctx[(stem, last_suff)] -> Counter of ("L:"+prev_head, "R:"+next_head)
    stem_suff_ctx = collections.defaultdict(collections.Counter)

    for tab, seq in streams.items():
        n = len(seq)
        for i, tok in enumerate(seq):
            st = tok["stem"]
            ls = tok["last_suff"]
            fs = tok["suff"]
            stem_totals[st] += 1
            stem_suff_counts[st][ls] += 1
            stem_full_suff_counts[st][fs] += 1
            suff_totals[ls] += 1

            prev_h = seq[i - 1]["head"] if i > 0 else "BOS"
            next_h = seq[i + 1]["head"] if i + 1 < n else "EOS"
            stem_suff_ctx[(st, ls)][f"L:{prev_h}"] += 1
            stem_suff_ctx[(st, ls)][f"R:{next_h}"] += 1

    # Paradigm richness stats
    active_stems = [st for st, cnt in stem_totals.items() if cnt >= 10]
    rich_ge2 = [st for st in active_stems if len(stem_suff_counts[st]) >= 2]
    rich_ge3 = [st for st in active_stems if len(stem_suff_counts[st]) >= 3]
    rich_ge4 = [st for st in active_stems if len(stem_suff_counts[st]) >= 4]
    rich_ge5 = [st for st in active_stems if len(stem_suff_counts[st]) >= 5]

    # Top Kober paradigm stems (sorted by distinct suffix states, then total freq)
    top_paradigms = []
    for st in sorted(active_stems, key=lambda s: (-len(stem_suff_counts[s]), -stem_totals[s]))[:30]:
        head = st.split(".")[0]
        top_paradigms.append({
            "stem": st,
            "class": "FIG" if is_fig(head) else "GEO",
            "total_tokens": stem_totals[st],
            "n_suffix_states": len(stem_suff_counts[st]),
            "suffix_counts": dict(stem_suff_counts[st].most_common()),
        })

    # 2. FIG vs GEO stem declension split across suffixes
    fig_vs_geo = {}
    for s in ["BARE"] + CORE_SUFFIXES:
        fig_tok = sum(stem_suff_counts[st][s] for st in stem_totals if is_fig(st.split(".")[0]))
        geo_tok = sum(stem_suff_counts[st][s] for st in stem_totals if not is_fig(st.split(".")[0]))
        tot = fig_tok + geo_tok
        fig_types = sum(1 for st in stem_totals if stem_suff_counts[st][s] > 0 and is_fig(st.split(".")[0]))
        geo_types = sum(1 for st in stem_totals if stem_suff_counts[st][s] > 0 and not is_fig(st.split(".")[0]))
        fig_vs_geo[s] = {
            "total_tokens": tot,
            "fig_tokens": fig_tok,
            "geo_tokens": geo_tok,
            "fig_token_share": round(fig_tok / tot, 4) if tot else 0.0,
            "fig_stem_types": fig_types,
            "geo_stem_types": geo_types,
        }

    # 3. 1,000x permutation null for Kober paradigm richness & suffix-pair co-selection
    # Preserve exact stem tokens and exact suffix counts across all tokens in DEDUP_TABS
    # (restricted to single-atom + stripped stems with freq >= 10)
    token_stems = []
    token_suffs = []
    active_set = set(active_stems)
    for tab, seq in streams.items():
        for tok in seq:
            if tok["stem"] in active_set:
                token_stems.append(tok["stem"])
                token_suffs.append(tok["last_suff"])

    # Observed: number of active stems with >= 4 distinct suffix states, and suffix-pair Jaccard
    obs_ge4 = len(rich_ge4)
    obs_ge5 = len(rich_ge5)

    test_suffs = ["76", "10", "3", "6", "63", "74", "1"]
    obs_pair_co = {}
    for i in range(len(test_suffs)):
        for j in range(i + 1, len(test_suffs)):
            s1, s2 = test_suffs[i], test_suffs[j]
            st1 = {st for st in active_stems if stem_suff_counts[st][s1] >= 2}
            st2 = {st for st in active_stems if stem_suff_counts[st][s2] >= 2}
            inter = len(st1 & st2)
            union = len(st1 | st2)
            obs_pair_co[(s1, s2)] = (inter, inter / union if union else 0.0)

    N_PERM = 1000
    null_ge4 = []
    null_ge5 = []
    null_pair_inter = collections.defaultdict(list)

    perm_suffs = token_suffs[:]
    for _ in range(N_PERM):
        random.shuffle(perm_suffs)
        p_map = collections.defaultdict(collections.Counter)
        for st, sf in zip(token_stems, perm_suffs):
            p_map[st][sf] += 1
        null_ge4.append(sum(1 for st in active_stems if len(p_map[st]) >= 4))
        null_ge5.append(sum(1 for st in active_stems if len(p_map[st]) >= 5))
        for (s1, s2) in obs_pair_co:
            inter = sum(1 for st in active_stems if p_map[st][s1] >= 2 and p_map[st][s2] >= 2)
            null_pair_inter[(s1, s2)].append(inter)

    def summarize_perm(obs, nulls):
        mu = statistics.mean(nulls)
        sd = statistics.stdev(nulls) if len(nulls) > 1 else 0.0
        z = (obs - mu) / sd if sd > 0 else 0.0
        p_ge = (sum(1 for x in nulls if x >= obs) + 1) / (len(nulls) + 1)
        p_le = (sum(1 for x in nulls if x <= obs) + 1) / (len(nulls) + 1)
        return {
            "observed": obs,
            "null_mean": round(mu, 2),
            "null_sd": round(sd, 2),
            "z": round(z, 2),
            "emp_p_ge": round(p_ge, 4),
            "emp_p_le": round(p_le, 4),
        }

    suffix_pair_co_selection = []
    for (s1, s2), (inter, jacc) in obs_pair_co.items():
        st_stat = summarize_perm(inter, null_pair_inter[(s1, s2)])
        suffix_pair_co_selection.append({
            "pair": f".{s1} & .{s2}",
            "shared_stems_ge2": inter,
            "jaccard": round(jacc, 4),
            **st_stat,
        })
    suffix_pair_co_selection.sort(key=lambda x: -abs(x["z"]))

    # 4. Syntactic-Frame Shift Test per suffix
    # (a) Within-stem shift: mean cosine(ctx(S.X), ctx(S.BARE)) across stems having >= 5 of each
    # (b) Cross-stem uniformity: mean pairwise cosine(ctx(S1.X), ctx(S2.X)) across distinct stems S1 != S2 with >= 5 tokens of S.X
    #     compared against cross-stem uniformity of BARE stems!
    syntactic_frame_test = {}
    for s in ["BARE"] + CORE_SUFFIXES:
        qual_stems = [st for st in active_stems if stem_suff_counts[st][s] >= 5]
        # Cross-stem pairwise cosine
        pair_cos = []
        for i in range(len(qual_stems)):
            for j in range(i + 1, len(qual_stems)):
                pair_cos.append(cosine_counter(stem_suff_ctx[(qual_stems[i], s)], stem_suff_ctx[(qual_stems[j], s)]))
        # Within-stem vs BARE cosine
        vs_bare_cos = []
        if s != "BARE":
            for st in qual_stems:
                if stem_suff_counts[st]["BARE"] >= 5:
                    vs_bare_cos.append(cosine_counter(stem_suff_ctx[(st, s)], stem_suff_ctx[(st, "BARE")]))
        syntactic_frame_test[s] = {
            "n_qualifying_stems_ge5": len(qual_stems),
            "mean_cross_stem_context_cosine": round(statistics.mean(pair_cos), 4) if pair_cos else None,
            "n_stem_pairs": len(pair_cos),
            "mean_within_stem_vs_bare_cosine": round(statistics.mean(vs_bare_cos), 4) if vs_bare_cos else None,
            "n_stems_with_bare_ge5": len(vs_bare_cos),
        }

    # Exact Kober complete grid: find stems that have ALL 4 core grammatical states (BARE, 6, 10, 3) or (BARE, 76, 6, 10)
    kober_grid_bare_6_10_3 = sorted([
        st for st in active_stems
        if all(stem_suff_counts[st][x] >= 1 for x in ("BARE", "6", "10", "3"))
    ], key=lambda s: -stem_totals[s])
    kober_grid_bare_76_6_10 = sorted([
        st for st in active_stems
        if all(stem_suff_counts[st][x] >= 1 for x in ("BARE", "76", "6", "10"))
    ], key=lambda s: -stem_totals[s])
    kober_grid_all5 = sorted([
        st for st in active_stems
        if all(stem_suff_counts[st][x] >= 1 for x in ("BARE", "76", "6", "10", "3"))
    ], key=lambda s: -stem_totals[s])

    out = {
        "corpus_compression": {
            "total_blocks": total_blocks,
            "raw_atom_types": len(raw_atom_types),
            "canon_atom_types": len(canon_atom_types),
            "raw_block_types": len(raw_block_types),
            "canon_block_types": len(canon_block_types),
            "unique_stems_after_stripping": len(stem_totals),
            "block_type_compression_pct": round((1 - len(stem_totals) / len(raw_block_types)) * 100, 2),
            "active_stems_ge10": len(active_stems),
            "active_stems_ge2_states": len(rich_ge2),
            "active_stems_ge3_states": len(rich_ge3),
            "active_stems_ge4_states": len(rich_ge4),
            "active_stems_ge5_states": len(rich_ge5),
        },
        "paradigm_richness_vs_1000x_null": {
            "stems_with_ge4_states": summarize_perm(obs_ge4, null_ge4),
            "stems_with_ge5_states": summarize_perm(obs_ge5, null_ge5),
        },
        "fig_vs_geo_declension_split": fig_vs_geo,
        "suffix_pair_co_selection_vs_1000x_null": suffix_pair_co_selection,
        "syntactic_frame_shift_test": syntactic_frame_test,
        "kober_complete_paradigm_grids": {
            "stems_with_BARE_6_10_3": {"count": len(kober_grid_bare_6_10_3), "stems": kober_grid_bare_6_10_3[:20]},
            "stems_with_BARE_76_6_10": {"count": len(kober_grid_bare_76_6_10), "stems": kober_grid_bare_76_6_10[:20]},
            "stems_with_all5_BARE_76_6_10_3": {"count": len(kober_grid_all5), "stems": kober_grid_all5},
        },
        "top_30_paradigm_stems": top_paradigms,
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 66 ALLOGRAPH-COLLAPSED STEM & KOBER PARADIGM AUDIT ===")
    cc = out["corpus_compression"]
    print(f"Blocks: {cc['total_blocks']} | Raw block types: {cc['raw_block_types']} -> Canon: {cc['canon_block_types']} -> Stripped stems: {cc['unique_stems_after_stripping']} ({cc['block_type_compression_pct']}% reduction)")
    print(f"Active stems (>=10): {cc['active_stems_ge10']} | >=2 states: {cc['active_stems_ge2_states']} | >=4 states: {cc['active_stems_ge4_states']} | >=5 states: {cc['active_stems_ge5_states']}")
    print("Paradigm richness >=4 vs null:", out["paradigm_richness_vs_1000x_null"]["stems_with_ge4_states"])
    print("Paradigm richness >=5 vs null:", out["paradigm_richness_vs_1000x_null"]["stems_with_ge5_states"])
    print("\nFIG vs GEO token share by suffix:")
    for s in ["BARE", "76", "6", "10", "3", "63", "74", "1"]:
        d = fig_vs_geo[s]
        print(f"  .{s:4s}: n={d['total_tokens']:4d} | FIG={d['fig_token_share']*100:5.1f}% (FIG types={d['fig_stem_types']}, GEO types={d['geo_stem_types']})")
    print("\nTop suffix co-selection / repulsion pairs (|Z| sorted):")
    for p in suffix_pair_co_selection[:8]:
        print(f"  {p['pair']:10s}: shared={p['shared_stems_ge2']:2d} (null={p['null_mean']:5.2f}±{p['null_sd']:4.2f}, Z={p['z']:+5.2f}, p_ge={p['emp_p_ge']}, p_le={p['emp_p_le']})")
    print("\nSyntactic-Frame Shift Test (cross-stem uniformity vs within-stem bare similarity):")
    for s in ["BARE", "76", "6", "10", "3", "63", "74", "1"]:
        d = syntactic_frame_test[s]
        print(f"  .{s:4s}: stems(>=5)={d['n_qualifying_stems_ge5']:2d} | cross_stem_cos={d['mean_cross_stem_context_cosine']} | vs_BARE_cos={d['mean_within_stem_vs_bare_cosine']}")
    print(f"\nComplete Kober Grids: BARE+6+10+3={len(kober_grid_bare_6_10_3)} | BARE+76+6+10={len(kober_grid_bare_76_6_10)} | ALL-5={len(kober_grid_all5)} ({kober_grid_all5})")


if __name__ == "__main__":
    main()
