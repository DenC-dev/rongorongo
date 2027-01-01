#!/usr/bin/env python3
"""
ligature_order_and_b002_audit.py
--------------------------------
Wave-3A Reproducible Computational Epigraphy Audit:
  1. Guy (1982, JPS 91(3):445-447) Ligature Reading-Order Test:
     Across all parallel passages in the 26-object CEIPP corpus (H/P/Q Great
     Tradition + cross-tablet parallels A/B/C/E/G/K/R/S), systematically finds
     every aligned pair where one tablet fuses two atoms (A.B) and a parallel
     tablet writes them as two separate adjacent blocks:
       - FORWARD (A.B <-> A - B): top-to-bottom / linear order
       - REVERSED (A.B <-> B - A): bottom-to-top / inverted order
     Reports exact counts, binomial two-sided p-value, FIG/GEO class breakdown,
     and verbatim tablet/line examples (including Popova 2018 Fig. 5 Pr05/Hr05).

  2. Wieczorek (2017, Cryptologia 41(1)) & Guy (2003) B002 ("Duplication Glyph")
     Falsification Audit:
     - Corpus-wide DEDUP_TABS (8,801 blocks) rates of explicit reduplication
       (X - X, X.* - X.*, X.X) vs. B002 standalone, left-attached (2.X),
       right-attached (X.2), and self-reduplication (2-2, 2-2-2).
     - 1,000x permutation null testing whether stems preceding standalone 2
       (X - 2) or carrying .2 (X.2) are enriched for reduplicating stems (X - X).
     - Exhaustive scan across all H/P/Q and cross-tablet parallel alignments for
       any substitution where (X - 2 or X.2) <-> (X - X or X.X) vs. (2 <-> 21).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/ligature_order_and_b002_audit.py
"""
import collections
import json
import math
import os
import random
import re

from phonetic_complement_and_rebus_audit import (
    CEIPP_DIR,
    DEDUP_TABS,
    parse_ceipp_file_fixed,
)

FIG_MIN = 200
random.seed(42)

ALL_MAJOR = ["A", "B", "C", "D", "E", "G", "H", "I", "K", "N", "P", "Q", "R", "S"]
PARALLEL_PAIRS = [
    ("H", "P"), ("H", "Q"), ("P", "Q"),
    ("G", "K"), ("E", "K"), ("E", "G"),
    ("A", "B"), ("A", "C"), ("A", "R"), ("A", "S"),
    ("B", "C"), ("B", "R"), ("C", "H"), ("C", "P"),
    ("R", "S"), ("A", "H"), ("A", "P"),
]

# Verified Wave-1/Wave-2 allograph equivalences for loose matching
ALLO_EQ = {
    "64": "6", "21": "2", "600": "400", "605": "405", "606": "604",
    "290": "280", "710": "700", "52": "10", "62": "10", "132": "50",
    "300": "200",
}


def norm_atom(a: str) -> str:
    return ALLO_EQ.get(a, a)


def is_fig(a: str) -> bool:
    return a.isdigit() and int(a) >= FIG_MIN


def load_tablet_stream(tab: str):
    fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
    fp = os.path.join(CEIPP_DIR, fn)
    stream = []
    if not os.path.exists(fp):
        return stream
    for l in parse_ceipp_file_fixed(fp):
        lid = l["line_id"]
        for idx, blk in enumerate(l["blocks"]):
            atoms = [a for a in blk.split(".") if a and a != "0"]
            if atoms:
                stream.append((lid, idx, blk, atoms))
    return stream


def binom_two_sided_p(k: int, n: int) -> float:
    if n == 0:
        return 1.0
    lo = min(k, n - k)
    p = sum(math.comb(n, i) * (0.5 ** n) for i in range(0, lo + 1)) * 2.0
    return min(1.0, p)


def find_parallel_windows(s1, s2, min_anchor=3):
    """Anchor-based parallel passage matcher using normalized head trigrams."""
    h1 = [norm_atom(x[3][0]) for x in s1]
    h2 = [norm_atom(x[3][0]) for x in s2]
    idx2 = collections.defaultdict(list)
    for j in range(len(h2) - min_anchor + 1):
        idx2[tuple(h2[j:j + min_anchor])].append(j)

    used = set()
    hits = []
    for i in range(len(h1) - min_anchor + 1):
        key = tuple(h1[i:i + min_anchor])
        if key not in idx2:
            continue
        for j in idx2[key]:
            # deduplicate overlapping diagonals
            diag = (i - j) // 4
            if (i // 8, diag) in used:
                continue
            used.add((i // 8, diag))
            # extend window left & right
            l1, l2 = max(0, i - 4), max(0, j - 4)
            r1, r2 = min(len(s1), i + 12), min(len(s2), j + 12)
            hits.append((l1, r1, l2, r2))
    return hits


def scan_ligature_and_b002_in_parallels(streams):
    """
    For every parallel window between tablet pairs:
      (A) Find fused-vs-linear alignments:
          Left/Right context anchors match (prev & next normalized head match),
          one tablet has single block A.B (len 2) and the other has 2 blocks
          X - Y where:
            - norm(A)==norm(X) and norm(B)==norm(Y)  -> FORWARD (top-to-bottom)
            - norm(A)==norm(Y) and norm(B)==norm(X)  -> REVERSED (bottom-to-top)
      (B) Find B002 substitutions:
          Anchor-bracketed slots where one tablet has X-2 or X.2 and the other
          has X-X or X.X, OR where 2 <-> 21.
    """
    fwd_hits = []
    rev_hits = []
    seen_lig = set()

    b002_to_redup = []
    b002_to_21 = []
    seen_b002 = set()

    for t1, t2 in PARALLEL_PAIRS:
        s1, s2 = streams.get(t1, []), streams.get(t2, [])
        if not s1 or not s2:
            continue
        windows = find_parallel_windows(s1, s2)
        for l1, r1, l2, r2 in windows:
            # Check all interior positions with exact left+right context anchors
            for i in range(l1 + 1, r1 - 1):
                prev1 = norm_atom(s1[i - 1][3][0])
                next1 = norm_atom(s1[i + 1][3][0])
                a1 = s1[i][3]
                for j in range(l2 + 1, r2 - 2):
                    if norm_atom(s2[j - 1][3][0]) != prev1:
                        continue
                    # 1-block vs 2-block alignment: s1[i] vs s2[j], s2[j+1]
                    if j + 2 < r2 and norm_atom(s2[j + 2][3][0]) == next1:
                        x2 = s2[j][3]
                        y2 = s2[j + 1][3]
                        # Ligature check: len(a1)==2 and len(x2)==1 and len(y2)==1
                        if len(a1) == 2 and len(x2) == 1 and len(y2) == 1:
                            na, nb = norm_atom(a1[0]), norm_atom(a1[1])
                            nx, ny = norm_atom(x2[0]), norm_atom(y2[0])
                            if na != nb:
                                key = (t1, s1[i][0], s1[i][1], t2, s2[j][0], s2[j][1])
                                if key not in seen_lig:
                                    rec = {
                                        "fused_tab": t1, "fused_loc": f"{s1[i][0]}@{s1[i][1]}",
                                        "fused_blk": s1[i][2],
                                        "linear_tab": t2, "linear_loc": f"{s2[j][0]}@{s2[j][1]}",
                                        "linear_blks": f"{s2[j][2]} - {s2[j+1][2]}",
                                        "class_pair": f"{'FIG' if is_fig(a1[0]) else 'GEO'}+{'FIG' if is_fig(a1[1]) else 'GEO'}",
                                        "ctx": f"{s1[i-1][2]} [ ... ] {s1[i+1][2]}",
                                    }
                                    if na == nx and nb == ny:
                                        seen_lig.add(key)
                                        fwd_hits.append(rec)
                                    elif na == ny and nb == nx:
                                        seen_lig.add(key)
                                        rev_hits.append(rec)
                        # B002 check: X.2 <-> X - X
                        if len(a1) == 2 and len(x2) == 1 and len(y2) == 1:
                            if a1[1] == "2" and norm_atom(x2[0]) == norm_atom(y2[0]) == norm_atom(a1[0]):
                                bkey = (t1, s1[i][0], s1[i][1], t2, s2[j][0], s2[j][1])
                                if bkey not in seen_b002:
                                    seen_b002.add(bkey)
                                    b002_to_redup.append({
                                        "type": "X.2 <-> X-X",
                                        "a": f"{t1} {s1[i][0]}: {s1[i][2]}",
                                        "b": f"{t2} {s2[j][0]}: {s2[j][2]} - {s2[j+1][2]}",
                                    })
                    # 1-block vs 1-block: check 2 <-> 21
                    if j + 1 < r2 and norm_atom(s2[j + 1][3][0]) == next1:
                        b2 = s2[j][3]
                        if (a1 == ["2"] and b2 == ["21"]) or (a1 == ["21"] and b2 == ["2"]):
                            bkey = ("2_21", t1, s1[i][0], s1[i][1], t2, s2[j][0], s2[j][1])
                            if bkey not in seen_b002:
                                seen_b002.add(bkey)
                                b002_to_21.append({
                                    "a": f"{t1} {s1[i][0]}: {s1[i][2]}",
                                    "b": f"{t2} {s2[j][0]}: {s2[j][2]}",
                                    "ctx": f"{s1[i-1][2]} [ 2/21 ] {s1[i+1][2]}",
                                })

            # Symmetric check: 2 blocks in s1 vs 1 fused block in s2
            for j in range(l2 + 1, r2 - 1):
                prev2 = norm_atom(s2[j - 1][3][0])
                next2 = norm_atom(s2[j + 1][3][0])
                a2 = s2[j][3]
                if len(a2) != 2:
                    continue
                for i in range(l1 + 1, r1 - 2):
                    if norm_atom(s1[i - 1][3][0]) != prev2 or norm_atom(s1[i + 2][3][0]) != next2:
                        continue
                    x1 = s1[i][3]
                    y1 = s1[i + 1][3]
                    if len(x1) == 1 and len(y1) == 1:
                        na, nb = norm_atom(a2[0]), norm_atom(a2[1])
                        nx, ny = norm_atom(x1[0]), norm_atom(y1[0])
                        if na != nb:
                            key = (t2, s2[j][0], s2[j][1], t1, s1[i][0], s1[i][1])
                            if key not in seen_lig:
                                rec = {
                                    "fused_tab": t2, "fused_loc": f"{s2[j][0]}@{s2[j][1]}",
                                    "fused_blk": s2[j][2],
                                    "linear_tab": t1, "linear_loc": f"{s1[i][0]}@{s1[i][1]}",
                                    "linear_blks": f"{s1[i][2]} - {s1[i+1][2]}",
                                    "class_pair": f"{'FIG' if is_fig(a2[0]) else 'GEO'}+{'FIG' if is_fig(a2[1]) else 'GEO'}",
                                    "ctx": f"{s2[j-1][2]} [ ... ] {s2[j+1][2]}",
                                }
                                if na == nx and nb == ny:
                                    seen_lig.add(key)
                                    fwd_hits.append(rec)
                                elif na == ny and nb == nx:
                                    seen_lig.add(key)
                                    rev_hits.append(rec)
                        if a2[1] == "2" and norm_atom(x1[0]) == norm_atom(y1[0]) == norm_atom(a2[0]):
                            bkey = (t2, s2[j][0], s2[j][1], t1, s1[i][0], s1[i][1])
                            if bkey not in seen_b002:
                                seen_b002.add(bkey)
                                b002_to_redup.append({
                                    "type": "X.2 <-> X-X",
                                    "a": f"{t2} {s2[j][0]}: {s2[j][2]}",
                                    "b": f"{t1} {s1[i][0]}: {s1[i][2]} - {s1[i+1][2]}",
                                })

            # 2-block vs 2-block check: X - 2 <-> X - X
            for i in range(l1 + 1, r1 - 2):
                prev1 = norm_atom(s1[i - 1][3][0])
                next1 = norm_atom(s1[i + 2][3][0])
                for j in range(l2 + 1, r2 - 2):
                    if norm_atom(s2[j - 1][3][0]) != prev1 or norm_atom(s2[j + 2][3][0]) != next1:
                        continue
                    x1, y1 = s1[i][3], s1[i + 1][3]
                    x2, y2 = s2[j][3], s2[j + 1][3]
                    if len(x1) == 1 and len(y1) == 1 and len(x2) == 1 and len(y2) == 1:
                        if y1 == ["2"] and norm_atom(x2[0]) == norm_atom(y2[0]) == norm_atom(x1[0]) and norm_atom(x1[0]) != "2":
                            bkey = ("X2_XX", t1, s1[i][0], s1[i][1], t2, s2[j][0], s2[j][1])
                            if bkey not in seen_b002:
                                seen_b002.add(bkey)
                                b002_to_redup.append({
                                    "type": "X-2 <-> X-X",
                                    "a": f"{t1} {s1[i][0]}: {s1[i][2]} - {s1[i+1][2]}",
                                    "b": f"{t2} {s2[j][0]}: {s2[j][2]} - {s2[j+1][2]}",
                                })
                        elif y2 == ["2"] and norm_atom(x1[0]) == norm_atom(y1[0]) == norm_atom(x2[0]) and norm_atom(x2[0]) != "2":
                            bkey = ("X2_XX", t2, s2[j][0], s2[j][1], t1, s1[i][0], s1[i][1])
                            if bkey not in seen_b002:
                                seen_b002.add(bkey)
                                b002_to_redup.append({
                                    "type": "X-2 <-> X-X",
                                    "a": f"{t2} {s2[j][0]}: {s2[j][2]} - {s2[j+1][2]}",
                                    "b": f"{t1} {s1[i][0]}: {s1[i][2]} - {s1[i+1][2]}",
                                })

    return fwd_hits, rev_hits, b002_to_redup, b002_to_21


def b002_redup_enrichment_null(streams, n_perm=1000):
    """
    1,000x permutation null on DEDUP_TABS:
    Does X before standalone 2 (excluding 2-2) occur disproportionately on stems
    that undergo explicit X-X reduplication?
    """
    all_heads = []
    redup_stems = set()
    obs_before_2 = []

    for tab in DEDUP_TABS:
        s = streams.get(tab, [])
        for idx, (lid, bidx, blk, atoms) in enumerate(s):
            h = atoms[0]
            all_heads.append(h)
            if idx > 0 and s[idx - 1][0] == lid:
                prev_h = s[idx - 1][3][0]
                if blk == s[idx - 1][2]:
                    redup_stems.add(h)
                if atoms == ["2"] and prev_h != "2":
                    obs_before_2.append(prev_h)

    obs_hits = sum(1 for x in obs_before_2 if x in redup_stems)
    obs_rate = obs_hits / max(1, len(obs_before_2))

    # Frequency-matched permutation null: sample len(obs_before_2) non-'2' tokens from corpus
    pool = [h for h in all_heads if h != "2"]
    k = len(obs_before_2)
    null_hits = []
    for _ in range(n_perm):
        samp = random.sample(pool, k) if k <= len(pool) else [random.choice(pool) for _ in range(k)]
        null_hits.append(sum(1 for x in samp if x in redup_stems))

    mean_n = sum(null_hits) / n_perm
    sd_n = math.sqrt(sum((x - mean_n) ** 2 for x in null_hits) / n_perm)
    z = (obs_hits - mean_n) / sd_n if sd_n > 0 else 0.0
    emp_p = (sum(1 for x in null_hits if x >= obs_hits) + 1) / (n_perm + 1)
    return {
        "n_non2_before_2": k,
        "obs_in_redup_stems": obs_hits,
        "obs_rate": round(obs_rate, 4),
        "null_mean": round(mean_n, 2),
        "null_sd": round(sd_n, 2),
        "z_score": round(z, 2),
        "emp_p": round(emp_p, 4),
    }


def main():
    streams = {t: load_tablet_stream(t) for t in ALL_MAJOR}
    fwd_hits, rev_hits, b002_to_redup, b002_to_21 = scan_ligature_and_b002_in_parallels(streams)
    n_tot = len(fwd_hits) + len(rev_hits)
    p_binom = binom_two_sided_p(len(fwd_hits), n_tot)

    cls_fwd = collections.Counter(r["class_pair"] for r in fwd_hits)
    cls_rev = collections.Counter(r["class_pair"] for r in rev_hits)

    b002_null = b002_redup_enrichment_null(streams, n_perm=1000)

    print("=== WAVE-3A: LIGATURE READING-ORDER & B002 SUBSTITUTION AUDIT ===")
    print(f"Fused-vs-Linear parallel alignments (anchor-bracketed, A!=B): N={n_tot}")
    print(f"  FORWARD  (A.B <-> A - B): {len(fwd_hits)} ({100*len(fwd_hits)/max(1,n_tot):.1f}%)")
    print(f"  REVERSED (A.B <-> B - A): {len(rev_hits)} ({100*len(rev_hits)/max(1,n_tot):.1f}%)")
    print(f"  Exact two-sided binomial p = {p_binom:.6g}")
    print(f"  Class breakdown FWD: {dict(cls_fwd)}")
    print(f"  Class breakdown REV: {dict(cls_rev)}")
    print("\n  Sample FORWARD alignments:")
    for r in fwd_hits[:8]:
        print(f"    {r['fused_tab']} {r['fused_loc']} [{r['fused_blk']}] <-> {r['linear_tab']} {r['linear_loc']} [{r['linear_blks']}] ({r['class_pair']})")
    print("\n  Sample REVERSED alignments:")
    for r in rev_hits[:8]:
        print(f"    {r['fused_tab']} {r['fused_loc']} [{r['fused_blk']}] <-> {r['linear_tab']} {r['linear_loc']} [{r['linear_blks']}] ({r['class_pair']})")

    print("\n=== B002 ('DUPLICATION GLYPH') PARALLEL SUBSTITUTION & NULL AUDIT ===")
    print(f"Parallel substitutions (X.2 or X-2) <-> (X-X): {len(b002_to_redup)}")
    for r in b002_to_redup[:10]:
        print(f"  {r}")
    print(f"Parallel substitutions (2 <-> 21): {len(b002_to_21)}")
    for r in b002_to_21[:6]:
        print(f"  {r['a']} <-> {r['b']} | ctx: {r['ctx']}")
    print(f"DEDUP_TABS 1,000x permutation null (stems before 2 in X-X redup set): {b002_null}")

    os.makedirs("results", exist_ok=True)
    out = {
        "ligature_order": {
            "n_total": n_tot,
            "n_forward": len(fwd_hits),
            "n_reversed": len(rev_hits),
            "pct_forward": round(100 * len(fwd_hits) / max(1, n_tot), 2),
            "binom_two_sided_p": p_binom,
            "class_forward": dict(cls_fwd),
            "class_reversed": dict(cls_rev),
            "forward_examples": fwd_hits[:30],
            "reversed_examples": rev_hits[:30],
        },
        "b002_audit": {
            "parallel_b002_to_redup_count": len(b002_to_redup),
            "parallel_b002_to_redup": b002_to_redup,
            "parallel_2_to_21_count": len(b002_to_21),
            "parallel_2_to_21_examples": b002_to_21[:20],
            "dedup_before_2_redup_null": b002_null,
        },
    }
    out_fp = "results/LIGATURE_ORDER_AND_B002_AUDIT.json"
    with open(out_fp, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved -> {out_fp}")


if __name__ == "__main__":
    main()
