#!/usr/bin/env python3
"""
parallel_variant_equivalence_audit.py
-------------------------------------
Wave 65 (Frontier Wave 4) Audit 2:
Full 17-pair parallel substitution, optional-affix indel, and block-indel
equivalence matrix across the CEIPP corpus:
  1. Strict anchor-bracketed parallel window alignment (matching normalized
     left and right flanking blocks) across all 17 parallel tablet pairs,
     stratified by scribal tradition:
       - Great Tradition copies: (H,P), (H,Q), (P,Q)
       - Small Santiago / Keiti / Tahua-Aruku family: (G,K), (E,K), (E,G)
       - Cross-tablet parallels: (A,B), (A,C), (A,R), (A,S), (B,C), (B,R),
         (C,H), (C,P), (R,S), (A,H), (A,P)
  2. Mines three cleanly separated variant classes:
       (a) 1-to-1 single-atom substitutions (A <-> B inside identical context),
           with FIG/GEO class preservation rate and cross-family replication.
       (b) Ligature-internal 1-atom insertion/deletion (A <-> A.X or A <-> X.A),
           identifying optional grammatical suffixes/prefixes vs. scribal drops.
       (c) Standalone block insertion/deletion (L - X - R <-> L - R).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/parallel_variant_equivalence_audit.py
"""
import collections
import json
import os

from ligature_order_and_b002_audit import (
    PARALLEL_PAIRS,
    find_parallel_windows,
    is_fig,
    load_tablet_stream,
    norm_atom,
)

OUT_JSON = "results/PARALLEL_VARIANT_EQUIVALENCE_AUDIT.json"


def pair_family(t1: str, t2: str) -> str:
    s = {t1, t2}
    if s.issubset({"H", "P", "Q"}):
        return "GREAT_TRADITION_HPQ"
    if s.issubset({"E", "G", "K"}):
        return "KEITI_SANTIAGO_EGK"
    return "CROSS_FAMILY"


def block_norm(atoms):
    return tuple(norm_atom(a) for a in atoms)


def main():
    streams = {}
    for t1, t2 in PARALLEL_PAIRS:
        if t1 not in streams:
            streams[t1] = load_tablet_stream(t1)
        if t2 not in streams:
            streams[t2] = load_tablet_stream(t2)

    sub_pairs = collections.Counter()
    sub_by_family = collections.defaultdict(collections.Counter)
    sub_examples = collections.defaultdict(list)

    affix_indels = collections.Counter()  # (sign, pos_type: PREFIX/SUFFIX/INTERNAL)
    affix_by_family = collections.defaultdict(collections.Counter)
    affix_examples = collections.defaultdict(list)

    block_indels = collections.Counter()
    block_by_family = collections.defaultdict(collections.Counter)
    block_examples = collections.defaultdict(list)

    seen_sub_locs = set()
    seen_aff_locs = set()
    seen_blk_locs = set()

    total_windows = 0
    for t1, t2 in PARALLEL_PAIRS:
        s1, s2 = streams[t1], streams[t2]
        fam = pair_family(t1, t2)
        wins = find_parallel_windows(s1, s2, min_anchor=3)
        total_windows += len(wins)

        for l1, r1, l2, r2 in wins:
            wlen = min(r1 - l1, r2 - l2)
            # 1) 1-to-1 aligned positions inside window (anchored on both sides)
            for k in range(1, wlen - 1):
                p1, p2 = l1 + k, l2 + k
                if p1 >= len(s1) - 1 or p2 >= len(s2) - 1:
                    continue
                if norm_atom(s1[p1 - 1][3][0]) != norm_atom(s2[p2 - 1][3][0]):
                    continue
                if norm_atom(s1[p1 + 1][3][0]) != norm_atom(s2[p2 + 1][3][0]):
                    continue

                lid1, idx1, blk1, a1 = s1[p1]
                lid2, idx2, blk2, a2 = s2[p2]
                if a1 == a2:
                    continue

                # (a) Same length, differ at exactly 1 atom position -> 1-to-1 atom sub
                if len(a1) == len(a2):
                    diffs = [(x, y, pos) for pos, (x, y) in enumerate(zip(a1, a2)) if x != y]
                    if len(diffs) == 1:
                        x, y, pos = diffs[0]
                        loc_key = (t1, lid1, idx1, t2, lid2, idx2, x, y)
                        if loc_key not in seen_sub_locs:
                            seen_sub_locs.add(loc_key)
                            canon = tuple(sorted([x, y], key=lambda v: (int(v) if v.isdigit() else 9999, v)))
                            sub_pairs[canon] += 1
                            sub_by_family[fam][canon] += 1
                            if len(sub_examples[canon]) < 3:
                                sub_examples[canon].append(
                                    f"{lid1}@{idx1}[{blk1}] <-> {lid2}@{idx2}[{blk2}]"
                                )

                # (b) Length differs by 1 -> ligature-internal 1-atom indel
                elif abs(len(a1) - len(a2)) == 1:
                    shorter, longer = (a1, a2) if len(a1) < len(a2) else (a2, a1)
                    matched_pos = None
                    for drop_i in range(len(longer)):
                        cand = longer[:drop_i] + longer[drop_i + 1 :]
                        if cand == shorter:
                            matched_pos = drop_i
                            break
                    if matched_pos is not None:
                        extra = longer[matched_pos]
                        if matched_pos == 0:
                            ptype = "PREFIX"
                        elif matched_pos == len(longer) - 1:
                            ptype = "SUFFIX"
                        else:
                            ptype = "INTERNAL"
                        loc_key = (t1, lid1, idx1, t2, lid2, idx2, extra, ptype)
                        if loc_key not in seen_aff_locs:
                            seen_aff_locs.add(loc_key)
                            affix_indels[(extra, ptype)] += 1
                            affix_by_family[fam][(extra, ptype)] += 1
                            if len(affix_examples[(extra, ptype)]) < 3:
                                affix_examples[(extra, ptype)].append(
                                    f"{lid1}@{idx1}[{blk1}] <-> {lid2}@{idx2}[{blk2}]"
                                )

            # (c) Block-level 1-block indel inside window
            for offset_check in range(wlen - 1):
                p1, p2 = l1 + offset_check, l2 + offset_check
                if p1 + 2 >= len(s1) or p2 + 2 >= len(s2):
                    continue
                if block_norm(s1[p1][3]) != block_norm(s2[p2][3]):
                    continue
                if block_norm(s1[p1 + 2][3]) == block_norm(s2[p2 + 1][3]) and block_norm(s1[p1 + 1][3]) != block_norm(s2[p2 + 1][3]):
                    lid1, idx1, blk1, _ = s1[p1 + 1]
                    lid2, idx2, _, _ = s2[p2]
                    lk = (t1, lid1, idx1, t2, lid2, idx2, "DEL_IN_2")
                    if lk not in seen_blk_locs:
                        seen_blk_locs.add(lk)
                        block_indels[blk1] += 1
                        block_by_family[fam][blk1] += 1
                        if len(block_examples[blk1]) < 3:
                            block_examples[blk1].append(f"{t1}:{lid1}@{idx1}[+{blk1}] vs {t2}:{lid2}@{idx2}")
                elif block_norm(s2[p2 + 2][3]) == block_norm(s1[p1 + 1][3]) and block_norm(s2[p2 + 1][3]) != block_norm(s1[p1 + 1][3]):
                    lid2, idx2, blk2, _ = s2[p2 + 1]
                    lid1, idx1, _, _ = s1[p1]
                    lk = (t1, lid1, idx1, t2, lid2, idx2, "DEL_IN_1")
                    if lk not in seen_blk_locs:
                        seen_blk_locs.add(lk)
                        block_indels[blk2] += 1
                        block_by_family[fam][blk2] += 1
                        if len(block_examples[blk2]) < 3:
                            block_examples[blk2].append(f"{t2}:{lid2}@{idx2}[+{blk2}] vs {t1}:{lid1}@{idx1}")

    total_sub_tokens = sum(sub_pairs.values())
    same_class_tokens = sum(
        cnt for (x, y), cnt in sub_pairs.items() if is_fig(x) == is_fig(y)
    )
    fig_fig_tokens = sum(
        cnt for (x, y), cnt in sub_pairs.items() if is_fig(x) and is_fig(y)
    )
    geo_geo_tokens = sum(
        cnt for (x, y), cnt in sub_pairs.items() if (not is_fig(x)) and (not is_fig(y))
    )
    cross_class_tokens = total_sub_tokens - same_class_tokens

    top_subs = []
    for pair, cnt in sub_pairs.most_common(35):
        x, y = pair
        fams = {
            fam: sub_by_family[fam][pair]
            for fam in ("GREAT_TRADITION_HPQ", "KEITI_SANTIAGO_EGK", "CROSS_FAMILY")
            if sub_by_family[fam][pair] > 0
        }
        top_subs.append({
            "pair": f"{x} <-> {y}",
            "count": cnt,
            "class": "FIG<->FIG" if (is_fig(x) and is_fig(y)) else ("GEO<->GEO" if (not is_fig(x) and not is_fig(y)) else "CROSS_CLASS"),
            "families": fams,
            "n_families": len(fams),
            "examples": sub_examples[pair],
        })

    affix_by_sign = collections.Counter()
    affix_pos_totals = collections.Counter()
    for (sign, ptype), cnt in affix_indels.items():
        affix_by_sign[sign] += cnt
        affix_pos_totals[ptype] += cnt

    top_affix_indels = []
    for (sign, ptype), cnt in affix_indels.most_common(25):
        fams = {
            fam: affix_by_family[fam][(sign, ptype)]
            for fam in ("GREAT_TRADITION_HPQ", "KEITI_SANTIAGO_EGK", "CROSS_FAMILY")
            if affix_by_family[fam][(sign, ptype)] > 0
        }
        top_affix_indels.append({
            "sign": sign,
            "position": ptype,
            "count": cnt,
            "families": fams,
            "examples": affix_examples[(sign, ptype)],
        })

    top_block_indels = [
        {
            "block": blk,
            "count": cnt,
            "families": {
                fam: block_by_family[fam][blk]
                for fam in ("GREAT_TRADITION_HPQ", "KEITI_SANTIAGO_EGK", "CROSS_FAMILY")
                if block_by_family[fam][blk] > 0
            },
            "examples": block_examples[blk],
        }
        for blk, cnt in block_indels.most_common(20)
    ]

    out = {
        "n_parallel_pairs": len(PARALLEL_PAIRS),
        "total_aligned_windows": total_windows,
        "single_atom_substitutions": {
            "total_tokens": total_sub_tokens,
            "unique_pairs": len(sub_pairs),
            "same_graphic_class_tokens": same_class_tokens,
            "same_graphic_class_rate": round(same_class_tokens / total_sub_tokens, 4) if total_sub_tokens else 0.0,
            "fig_fig_tokens": fig_fig_tokens,
            "geo_geo_tokens": geo_geo_tokens,
            "cross_class_tokens": cross_class_tokens,
            "top_35_equivalences": top_subs,
        },
        "ligature_internal_affix_indels": {
            "total_tokens": sum(affix_indels.values()),
            "by_position": dict(affix_pos_totals),
            "top_15_signs_overall": affix_by_sign.most_common(15),
            "top_25_sign_position_indels": top_affix_indels,
        },
        "standalone_block_indels": {
            "total_tokens": sum(block_indels.values()),
            "unique_blocks": len(block_indels),
            "top_20_blocks": top_block_indels,
        },
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== PARALLEL VARIANT & ALLOGRAPH EQUIVALENCE AUDIT ===")
    print(f"Windows: {total_windows} | 1-to-1 atom subs: {total_sub_tokens} tokens ({len(sub_pairs)} unique pairs)")
    print(f"Same graphic class (FIG<->FIG / GEO<->GEO): {same_class_tokens}/{total_sub_tokens} ({out['single_atom_substitutions']['same_graphic_class_rate']*100:.1f}%) | FIG:{fig_fig_tokens} GEO:{geo_geo_tokens} CROSS:{cross_class_tokens}")
    print("Top 12 atom substitutions:")
    for s in top_subs[:12]:
        print(f"  {s['pair']:12s} n={s['count']:3d} [{s['class']:11s}] fams={s['families']}")
    print(f"\nLigature-internal 1-atom indels: {sum(affix_indels.values())} | positions={dict(affix_pos_totals)}")
    print("Top 10 affix indels:", [(x["sign"], x["position"], x["count"]) for x in top_affix_indels[:10]])
    print(f"\nStandalone block indels: {sum(block_indels.values())} | Top 8:", [(x["block"], x["count"]) for x in top_block_indels[:8]])


if __name__ == "__main__":
    main()
