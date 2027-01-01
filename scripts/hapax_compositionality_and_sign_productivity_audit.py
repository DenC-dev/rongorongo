#!/usr/bin/env python3
"""
hapax_compositionality_and_sign_productivity_audit.py
-----------------------------------------------------
Wave 72 (Frontier Wave 11) Audit 2:
Tests whether Rongorongo's 1,383 stripped stems (including hapax legomena) are
compositional logographic compounds vs. arbitrary phonetic/rebus spellings,
and measures Baayen's morphological productivity (P = n1 / N) for every core
suffix and every secondary derivational Slot-2 modifier:
  1. 2-atom stem compositionality: compares observed unique 2-atom stem types
     (V_obs) and hapax share against a 1,000x independent-marginal atom
     recombination null (if V_obs << V_null, compounds are tightly lexicalized/
     idiomatic; if V_obs ~ V_null, atoms combine freely).
  2. Baayen productivity P = n1 / N (proportion of hapax formations) for all
     9 core suffixes vs. 6 secondary Slot-2 modifiers (9, 42, 711, 8, 2, 4).
  3. Heaps' Law growth exponent (V(N) ~ K * N^beta) across stripped stems,
     canonized atoms, spoken Rapa Nui words, and spoken Rapa Nui CV syllables.

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/hapax_compositionality_and_sign_productivity_audit.py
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
from rapanui_oral_corpus_semantic_audit import load_expanded_rapanui_oral_tokens
from stem_paradigm_kober_grid_audit import (
    CORE_SUFFIXES,
    canon_atom,
    split_stem_suffix,
)

random.seed(42)

OUT_JSON = "results/HAPAX_COMPOSITIONALITY_AND_SIGN_PRODUCTIVITY_AUDIT.json"
VOWELS = set("aeiouāēīōū")
SEC_MODIFIERS = ("9", "42", "711", "8", "2", "4")


def split_cv_syllables(word):
    w = "".join(ch for ch in word.lower() if ch.isalpha())
    syls, cur = [], ""
    for ch in w:
        cur += ch
        if ch in VOWELS:
            syls.append(cur)
            cur = ""
    if cur:
        syls.append(cur)
    return syls


def fit_heaps_beta(stream, n_points=20):
    n = len(stream)
    step = max(1, n // n_points)
    xs, ys = [], []
    seen = set()
    for i, tok in enumerate(stream, 1):
        seen.add(tok)
        if i % step == 0 or i == n:
            xs.append(math.log(i))
            ys.append(math.log(len(seen)))
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs) or 1e-9
    beta = num / den
    return round(beta, 4), len(seen), n


def main():
    os.makedirs("results", exist_ok=True)
    all_stems = []
    all_atoms = []
    all_pairs = []  # (stem, sfx)
    two_atom_stems = []

    for tab in sorted(DEDUP_TABS):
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
                all_atoms.extend(ca)
                st, sfx = split_stem_suffix(ca)
                all_stems.append(st)
                all_pairs.append((st, sfx))
                parts = st.split(".")
                if len(parts) == 2:
                    two_atom_stems.append((parts[0], parts[1]))

    # 1. 2-atom stem compositionality vs 1,000x independent-marginal recombination null
    obs_2types = len(set(two_atom_stems))
    c2 = collections.Counter(two_atom_stems)
    obs_2hapax = sum(1 for v in c2.values() if v == 1)
    slot1 = [a for a, _ in two_atom_stems]
    slot2 = [b for _, b in two_atom_stems]
    null_2types, null_2hapax = [], []
    for _ in range(1000):
        s2 = list(slot2)
        random.shuffle(s2)
        rc = collections.Counter(zip(slot1, s2))
        null_2types.append(len(rc))
        null_2hapax.append(sum(1 for v in rc.values() if v == 1))

    t_nm = statistics.mean(null_2types)
    t_ns = statistics.pstdev(null_2types) or 1e-9
    h_nm = statistics.mean(null_2hapax)
    h_ns = statistics.pstdev(null_2hapax) or 1e-9

    # 2. Baayen productivity P = n1 / N for core suffixes & secondary Slot-2 modifiers
    sfx_prod = {}
    for sfx in sorted(CORE_SUFFIXES):
        sts = [st for st, s in all_pairs if s == sfx]
        n_tok = len(sts)
        if n_tok == 0:
            continue
        c = collections.Counter(sts)
        v = len(c)
        n1 = sum(1 for x in c.values() if x == 1)
        sfx_prod[sfx] = {
            "N_tokens": n_tok,
            "V_stems": v,
            "n1_hapax_stems": n1,
            "baayen_P": round(n1 / n_tok, 4),
            "hapax_type_share": round(n1 / v, 4),
        }

    mod_prod = {}
    for m in SEC_MODIFIERS:
        heads = [a for a, b in two_atom_stems if b == m]
        n_tok = len(heads)
        if n_tok == 0:
            continue
        c = collections.Counter(heads)
        v = len(c)
        n1 = sum(1 for x in c.values() if x == 1)
        mod_prod[m] = {
            "N_tokens": n_tok,
            "V_heads": v,
            "n1_hapax_heads": n1,
            "baayen_P": round(n1 / n_tok, 4),
            "hapax_type_share": round(n1 / v, 4),
        }

    # 3. Heaps' Law beta across streams
    sources = load_expanded_rapanui_oral_tokens()
    rn_words = []
    for k in ("rapanui_chants", "rochal_recitations", "thomson_1891_chants"):
        rn_words.extend(sources.get(k, []))
    rn_syls = [s for w in rn_words for s in split_cv_syllables(w)]

    heaps = {}
    for label, stream in [
        ("RR_stripped_stems", all_stems),
        ("RR_canonized_atoms", all_atoms),
        ("RapaNui_oral_words", rn_words),
        ("RapaNui_CV_syllables", rn_syls),
    ]:
        beta, v, n = fit_heaps_beta(stream)
        c = collections.Counter(stream)
        n1 = sum(1 for x in c.values() if x == 1)
        heaps[label] = {
            "N": n,
            "V": v,
            "n1_hapax": n1,
            "good_turing_unseen_mass": round(n1 / n, 4),
            "hapax_type_share": round(n1 / v, 4),
            "heaps_beta": beta,
        }

    out = {
        "two_atom_stem_compositionality": {
            "N_tokens": len(two_atom_stems),
            "V_observed": obs_2types,
            "V_null_indep_mean": round(t_nm, 2),
            "V_null_sd": round(t_ns, 2),
            "V_z": round((obs_2types - t_nm) / t_ns, 2),
            "V_emp_p_more_lexicalized": round((sum(1 for x in null_2types if x <= obs_2types) + 1) / 1001.0, 4),
            "hapax_observed": obs_2hapax,
            "hapax_null_mean": round(h_nm, 2),
            "hapax_z": round((obs_2hapax - h_nm) / h_ns, 2),
        },
        "core_suffix_baayen_productivity": sfx_prod,
        "secondary_slot2_modifier_baayen_productivity": mod_prod,
        "heaps_law_and_good_turing_comparison": heaps,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 72.2: HAPAX COMPOSITIONALITY & SIGN PRODUCTIVITY AUDIT ===")
    tc = out["two_atom_stem_compositionality"]
    print(
        f"2-atom stems (N={tc['N_tokens']}): V={tc['V_observed']} vs indep-null {tc['V_null_indep_mean']} "
        f"(Z={tc['V_z']}, p={tc['V_emp_p_more_lexicalized']}) | hapax={tc['hapax_observed']} vs {tc['hapax_null_mean']} (Z={tc['hapax_z']})"
    )
    print("\nCore Suffix Baayen Productivity (P = n1/N):")
    for k, v in sorted(sfx_prod.items(), key=lambda kv: -kv[1]["baayen_P"]):
        print(f"  .{k:3s}: N={v['N_tokens']:4d}, V={v['V_stems']:3d}, n1={v['n1_hapax_stems']:3d}, P={v['baayen_P']:.4f}")
    print("\nSecondary Slot-2 Modifier Baayen Productivity:")
    for k, v in sorted(mod_prod.items(), key=lambda kv: -kv[1]["baayen_P"]):
        print(f"  .{k:3s}: N={v['N_tokens']:4d}, V={v['V_heads']:3d}, n1={v['n1_hapax_heads']:3d}, P={v['baayen_P']:.4f}")
    print("\nHeaps' Law beta & Good-Turing Unseen Mass (n1/N):")
    for k, v in heaps.items():
        print(f"  {k:22s}: N={v['N']:5d}, V={v['V']:4d}, beta={v['heaps_beta']:.4f}, unseen_mass={v['good_turing_unseen_mass']:.4f}, hapax_type_share={v['hapax_type_share']:.4f}")


if __name__ == "__main__":
    main()
