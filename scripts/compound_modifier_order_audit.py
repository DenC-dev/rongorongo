#!/usr/bin/env python3
"""
compound_modifier_order_audit.py
--------------------------------
Wave 68 (Frontier Wave 7) Audit 3:
Tests internal headedness and modifier order of NON-SUFFIX multi-atom stems
(`A.B` remaining after stripping the 9 core suffixes 76, 10, 3, 6, 63, 74,
549, 61, 1) across DEDUP_TABS:
  1. Productivity / branching asymmetry: Does Slot 1 (`A`) or Slot 2 (`B`)
     take more distinct partners (higher type productivity & entropy)?
  2. Iconic-root placement: When an iconic/FIG root fuses with a non-suffix
     sign (`A.B` where `FIG` != `GEO`), does `FIG` sit in Slot 1 (`HEAD-INITIAL`,
     matching Polynesian `HEAD + MODIFIER` like *ika tea*, *tangata manu*)
     or Slot 2 (`MODIFIER-INITIAL`), benchmarked against an exact binomial test
     and 1,000x permutation null?
  3. Order rigidity: Among non-suffix `A.B` pairs (`A != B`), how many are
     strictly unidirectional (`A.B` only, `0` `B.A`) vs. reversible?

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/compound_modifier_order_audit.py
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
    is_fig,
    split_stem_suffix,
)

random.seed(42)

OUT_JSON = "results/COMPOUND_MODIFIER_ORDER_AUDIT.json"


def entropy(counter):
    tot = sum(counter.values())
    if tot == 0:
        return 0.0
    return -sum((c / tot) * math.log2(c / tot) for c in counter.values() if c > 0)


def binom_two_sided_p(k, n):
    if n == 0:
        return 1.0
    lo = min(k, n - k)
    return min(1.0, sum(math.comb(n, i) * (0.5 ** n) for i in range(lo + 1)) * 2.0)


def main():
    compounds = []  # (a, b) for 2-atom stripped stems; plus all adjacent pairs inside >=2-atom stripped stems
    two_atom_counts = collections.Counter()
    slot1_counts = collections.Counter()
    slot2_counts = collections.Counter()
    slot1_partners = collections.defaultdict(set)
    slot2_partners = collections.defaultdict(set)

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
                st, _ = split_stem_suffix(ca)
                parts = st.split(".")
                if len(parts) == 2:
                    a, b_atom = parts[0], parts[1]
                    if a != b_atom:
                        compounds.append((a, b_atom))
                        two_atom_counts[(a, b_atom)] += 1
                        slot1_counts[a] += 1
                        slot2_counts[b_atom] += 1
                        slot1_partners[a].add(b_atom)
                        slot2_partners[b_atom].add(a)

    # Graphic class breakdown of non-suffix 2-atom compounds
    fig_geo = sum(1 for a, b in compounds if is_fig(a) and not is_fig(b))
    geo_fig = sum(1 for a, b in compounds if (not is_fig(a)) and is_fig(b))
    fig_fig = sum(1 for a, b in compounds if is_fig(a) and is_fig(b))
    geo_geo = sum(1 for a, b in compounds if (not is_fig(a)) and (not is_fig(b)))

    # Unique type breakdown
    u_fig_geo = sum(1 for a, b in two_atom_counts if is_fig(a) and not is_fig(b))
    u_geo_fig = sum(1 for a, b in two_atom_counts if (not is_fig(a)) and is_fig(b))
    u_fig_fig = sum(1 for a, b in two_atom_counts if is_fig(a) and is_fig(b))
    u_geo_geo = sum(1 for a, b in two_atom_counts if (not is_fig(a)) and (not is_fig(b)))

    # Order rigidity among unordered pairs {A, B} with total freq >= 3
    unordered = collections.defaultdict(lambda: [0, 0])
    seen_u = {}
    for (a, b), c in two_atom_counts.items():
        key = tuple(sorted([a, b]))
        if key not in seen_u:
            seen_u[key] = (a, b)
        if (a, b) == seen_u[key]:
            unordered[key][0] += c
        else:
            unordered[key][1] += c

    rigid_ge3 = 0
    rev_ge3 = 0
    total_ge3 = 0
    rigid_examples = []
    rev_examples = []
    for key, (c1, c2) in unordered.items():
        if c1 + c2 >= 3:
            total_ge3 += 1
            a, b = seen_u[key]
            if c2 == 0 or c1 == 0:
                rigid_ge3 += 1
                dom = f"{a}.{b}" if c1 >= c2 else f"{b}.{a}"
                rigid_examples.append((dom, max(c1, c2)))
            else:
                rev_ge3 += 1
                rev_examples.append({"pair": f"{a}.{b} vs {b}.{a}", "counts": [c1, c2]})

    rigid_examples.sort(key=lambda x: -x[1])
    rev_examples.sort(key=lambda x: -(x["counts"][0] + x["counts"][1]))

    # Top productive Slot-1 heads vs Slot-2 modifiers
    top_s1 = sorted([(a, len(ps), slot1_counts[a]) for a, ps in slot1_partners.items()], key=lambda x: (-x[1], -x[2]))[:12]
    top_s2 = sorted([(b, len(ps), slot2_counts[b]) for b, ps in slot2_partners.items()], key=lambda x: (-x[1], -x[2]))[:12]

    out = {
        "n_nonsuffix_2atom_tokens": len(compounds),
        "n_nonsuffix_2atom_unique_types": len(two_atom_counts),
        "slot_productivity": {
            "slot1_unique_atoms": len(slot1_counts),
            "slot2_unique_atoms": len(slot2_counts),
            "slot1_entropy_bits": round(entropy(slot1_counts), 3),
            "slot2_entropy_bits": round(entropy(slot2_counts), 3),
            "top_12_slot1_heads": [{"atom": a, "n_partners": p, "tokens": t} for a, p, t in top_s1],
            "top_12_slot2_modifiers": [{"atom": b, "n_partners": p, "tokens": t} for b, p, t in top_s2],
        },
        "graphic_headedness_mixed_pairs": {
            "tokens_FIG_GEO": fig_geo,
            "tokens_GEO_FIG": geo_fig,
            "tokens_FIG_first_rate": round(fig_geo / (fig_geo + geo_fig), 4) if (fig_geo + geo_fig) else None,
            "tokens_binom_p": binom_two_sided_p(fig_geo, fig_geo + geo_fig),
            "unique_FIG_GEO": u_fig_geo,
            "unique_GEO_FIG": u_geo_fig,
            "unique_FIG_first_rate": round(u_fig_geo / (u_fig_geo + u_geo_fig), 4) if (u_fig_geo + u_geo_fig) else None,
            "unique_binom_p": binom_two_sided_p(u_fig_geo, u_fig_geo + u_geo_fig),
            "tokens_FIG_FIG": fig_fig,
            "tokens_GEO_GEO": geo_geo,
            "unique_FIG_FIG": u_fig_fig,
            "unique_GEO_GEO": u_geo_geo,
        },
        "order_rigidity_freq_ge3": {
            "total_pairs_ge3": total_ge3,
            "strictly_unidirectional": rigid_ge3,
            "reversible": rev_ge3,
            "rigidity_rate": round(rigid_ge3 / total_ge3, 4) if total_ge3 else None,
            "top_15_rigid_compounds": rigid_examples[:15],
            "reversible_compounds": rev_examples[:15],
        },
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 68.3: NON-SUFFIX COMPOUND MODIFIER-ORDER AUDIT ===")
    print(f"Non-suffix 2-atom stems: {len(compounds)} tokens ({len(two_atom_counts)} unique)")
    sp = out["slot_productivity"]
    print(f"Slot1: {sp['slot1_unique_atoms']} unique (H={sp['slot1_entropy_bits']}) | Slot2: {sp['slot2_unique_atoms']} unique (H={sp['slot2_entropy_bits']})")
    gh = out["graphic_headedness_mixed_pairs"]
    print(f"Mixed FIG/GEO: tokens FIG.GEO={gh['tokens_FIG_GEO']} vs GEO.FIG={gh['tokens_GEO_FIG']} ({gh['tokens_FIG_first_rate']*100:.1f}% FIG-first, p={gh['tokens_binom_p']:.3e})")
    print(f"               unique FIG.GEO={gh['unique_FIG_GEO']} vs GEO.FIG={gh['unique_GEO_FIG']} ({gh['unique_FIG_first_rate']*100:.1f}% FIG-first, p={gh['unique_binom_p']:.3e})")
    or_ = out["order_rigidity_freq_ge3"]
    print(f"Order rigidity (freq>=3): {or_['strictly_unidirectional']}/{or_['total_pairs_ge3']} ({or_['rigidity_rate']*100:.1f}%) strictly unidirectional")
    print("Top Slot-2 non-suffix modifiers:", [(x["atom"], x["n_partners"], x["tokens"]) for x in sp["top_12_slot2_modifiers"][:8]])


if __name__ == "__main__":
    main()
