#!/usr/bin/env python3
"""
parallel_substitution_miner.py
------------------------------
Systematically mines verified cross-tablet scribal substitutions from parallel
passages across all 13 rongopy tablets (A, B, C, D, E, G, H, K, N, P, Q, R, S)
plus Santiago Staff (I) using strict 4-anchor bilateral frames:
  (L2, L1) _ (R1, R2)

Extracts four decipherment-critical classes of scribal equations:
  1. 1 <-> 1 Block & Atom Substitutions (X <-> Y in identical 4-anchor frames):
     - Separated into Same-Family Allographs vs. Cross-Family/Cross-Class Rebus
       or Homophone candidates.
  2. 1 <-> 2 Phonetic/Compound Spelling Equations (X <-> A-B in identical
     4-anchor frames, plus single-atom X <-> ligature A.B in block frames).
  3. Optional Insertions / Deletions (EMPTY <-> X in identical 4-anchor frames),
     directly surfacing optional particles, determinatives, or complements.
  4. Dedicated check for Davletshin's proposed 200 <-> 62.73 equation and
     cross-tablet support counts (number of independent anchor frames).

Note: Parallel copies (H/P/Q and Gr/K) are deliberately ALIGNED here to recover
scribal variant spellings; they are never pooled as independent frequency trials.

Usage:
  python3 scripts/parallel_substitution_miner.py \
      --rongopy-zip path/to/rongopy_master.zip \
      --santiago-zip path/to/santiago-staff-master.zip
"""
import argparse
import collections
import json
import re
import zipfile

ALL_13 = ["A", "B", "C", "D", "E", "G", "H", "K", "N", "P", "Q", "R", "S"]


def clean_atom(tok: str) -> str:
    m = re.match(r"^0*(\d+)", tok.replace("!", "").replace("?", "").replace("*", "").strip())
    return m.group(1) if m else ""


def graphic_class(atom: str) -> str:
    if not atom.isdigit():
        return "UNK"
    n = int(atom)
    if n == 0:
        return "GAP"
    return "GEO" if n <= 99 else "FIG"


def block_str(atoms):
    return ".".join(atoms)


def load_all_tablets(rongopy_zip: str, santiago_zip: str):
    """Returns dict[tid] -> list of (line_id, list_of_block_strings, list_of_atoms)."""
    tablets = {}
    with zipfile.ZipFile(rongopy_zip) as zf:
        for tid in ALL_13:
            raw = zf.read(f"rongopy-master/ga_lstm/tablets/raw/{tid}.csv").decode("utf-8", "replace")
            rows = []
            for line in raw.splitlines():
                if "," not in line:
                    continue
                lid, seq = line.split(",", 1)
                blks = []
                flat = []
                for blk in seq.strip().split("-"):
                    blk = blk.replace("(", "").replace(")", "")
                    if not blk or blk.startswith("999"):
                        continue
                    atoms = [clean_atom(a) for a in re.split(r"[.:]+", blk) if clean_atom(a)]
                    atoms = [a for a in atoms if a not in ("0", "999")]
                    if atoms:
                        blks.append(block_str(atoms))
                        flat.extend(atoms)
                if blks:
                    rows.append((lid.strip(), blks, flat))
            tablets[tid] = rows
    with zipfile.ZipFile(santiago_zip) as zf:
        raw_i = zf.read("santiago-staff-master/data/I.csv").decode("utf-8", "replace")
        rows_i = []
        for line in raw_i.splitlines():
            if "," not in line:
                continue
            lid, seq = line.split(",", 1)
            blks, flat = [], []
            for blk in seq.strip().split("-"):
                blk = blk.replace("(", "").replace(")", "")
                if not blk or blk.startswith("999"):
                    continue
                atoms = [clean_atom(a) for a in re.split(r"[.:]+", blk) if clean_atom(a)]
                atoms = [a for a in atoms if a not in ("0", "999")]
                if atoms:
                    blks.append(block_str(atoms))
                    flat.extend(atoms)
            if blks:
                rows_i.append((lid.strip(), blks, flat))
        tablets["I"] = rows_i
    return tablets


def classify_pair(x: str, y: str) -> str:
    xa = x.split(".")
    ya = y.split(".")
    if len(xa) == 1 and len(ya) == 1:
        nx, ny = int(xa[0]), int(ya[0])
        cx, cy = graphic_class(xa[0]), graphic_class(ya[0])
        if cx != cy:
            return "CROSS_CLASS_1v1"
        if abs(nx - ny) <= 10 or (nx // 100 == ny // 100 and nx >= 200):
            return "LIKELY_ALLOGRAPH"
        return "DIFF_FAMILY_1v1"
    if (len(xa) == 1 and len(ya) >= 2) or (len(ya) == 1 and len(xa) >= 2):
        # Check if the single sign is already inside the compound (optional affix)
        single = xa[0] if len(xa) == 1 else ya[0]
        comp = ya if len(xa) == 1 else xa
        if single in comp:
            return "OPTIONAL_AFFIX"
        return "SINGLE_VS_COMPOUND_REBUS"
    # Both compounds
    if set(xa) & set(ya):
        return "PARTIAL_COMPOUND_VAR"
    return "DISJOINT_COMPOUND_SUB"


def mine_substitutions(tablets, unit="block"):
    """
    Mines strict 4-anchor (L2, L1, R1, R2) frames across tablets for:
      - len-1 middle (X)
      - len-2 middle (A, B)
      - len-0 middle (EMPTY)
    """
    # Map anchor (L2, L1, R1, R2) -> list of (tid, lid, mid_tuple)
    frames_1 = collections.defaultdict(list)
    frames_2 = collections.defaultdict(list)
    frames_0 = collections.defaultdict(list)

    for tid, rows in tablets.items():
        # Concatenate lines within a tablet? Better: keep line boundaries clean,
        # OR concatenate per face (since boustrophedon wraps across lines!).
        # Let's concatenate per tablet face (e.g. Hr, Hv, Pr, Pv, Qr, Qv) so line-wrap
        # parallels aren't missed!
        by_face = collections.defaultdict(list)
        for lid, blks, flat in rows:
            m = re.match(r"^([A-Za-z]+)", lid)
            face = m.group(1) if m else tid
            seq = blks if unit == "block" else flat
            for item in seq:
                by_face[face].append((lid, item))

        for face, pairs in by_face.items():
            seq = [p[1] for p in pairs]
            lids = [p[0] for p in pairs]
            n = len(seq)
            for i in range(2, n - 2):
                # len-1 middle: seq[i]
                anc1 = (seq[i - 2], seq[i - 1], seq[i + 1], seq[i + 2])
                frames_1[anc1].append((tid, lids[i], (seq[i],)))
                # len-0 middle: between seq[i-1] and seq[i] -> L2=i-2, L1=i-1, R1=i, R2=i+1
                anc0 = (seq[i - 2], seq[i - 1], seq[i], seq[i + 1])
                frames_0[anc0].append((tid, lids[i], ()))
                # len-2 middle: seq[i], seq[i+1] -> R1=i+2, R2=i+3
                if i + 3 < n:
                    anc2 = (seq[i - 2], seq[i - 1], seq[i + 2], seq[i + 3])
                    frames_2[anc2].append((tid, lids[i], (seq[i], seq[i + 1])))

    # 1. Extract 1 <-> 1 substitutions across DIFFERENT tablets (or same tablet distinct frames)
    sub_1v1 = collections.defaultdict(list)
    for anc, occs in frames_1.items():
        by_mid = collections.defaultdict(set)
        for tid, lid, mid in occs:
            by_mid[mid[0]].add((tid, lid))
        mids = sorted(by_mid.keys())
        if len(mids) < 2:
            continue
        for i in range(len(mids)):
            for j in range(i + 1, len(mids)):
                x, y = mids[i], mids[j]
                tids_x = {t for t, _ in by_mid[x]}
                tids_y = {t for t, _ in by_mid[y]}
                # Require at least one cross-tablet occurrence
                if len(tids_x | tids_y) < 2:
                    continue
                sub_1v1[(x, y)].append({
                    "anchor": f"{anc[0]}-{anc[1]} _ {anc[2]}-{anc[3]}",
                    "x_locs": sorted(f"{t}:{l}" for t, l in by_mid[x])[:4],
                    "y_locs": sorted(f"{t}:{l}" for t, l in by_mid[y])[:4],
                })

    # 2. Extract 1 <-> 2 spelling equations (X <-> A-B)
    sub_1v2 = collections.defaultdict(list)
    common_12 = set(frames_1.keys()) & set(frames_2.keys())
    for anc in common_12:
        by_m1 = collections.defaultdict(set)
        for tid, lid, mid in frames_1[anc]:
            by_m1[mid[0]].add((tid, lid))
        by_m2 = collections.defaultdict(set)
        for tid, lid, mid in frames_2[anc]:
            by_m2["-".join(mid)].add((tid, lid))
        for x, locs1 in by_m1.items():
            for ab, locs2 in by_m2.items():
                tids = {t for t, _ in locs1} | {t for t, _ in locs2}
                if len(tids) < 2:
                    continue
                sub_1v2[(x, ab)].append({
                    "anchor": f"{anc[0]}-{anc[1]} _ {anc[2]}-{anc[3]}",
                    "x_locs": sorted(f"{t}:{l}" for t, l in locs1)[:4],
                    "ab_locs": sorted(f"{t}:{l}" for t, l in locs2)[:4],
                })

    # 3. Extract optional insertions/deletions (EMPTY <-> X)
    opt_ins = collections.defaultdict(list)
    common_01 = set(frames_0.keys()) & set(frames_1.keys())
    for anc in common_01:
        tids_0 = {(t, l) for t, l, _ in frames_0[anc]}
        by_m1 = collections.defaultdict(set)
        for tid, lid, mid in frames_1[anc]:
            by_m1[mid[0]].add((tid, lid))
        for x, locs1 in by_m1.items():
            if len({t for t, _ in tids_0} | {t for t, _ in locs1}) < 2:
                continue
            opt_ins[x].append({
                "anchor": f"{anc[0]}-{anc[1]} _ {anc[2]}-{anc[3]}",
                "empty_locs": sorted(f"{t}:{l}" for t, l in tids_0)[:3],
                "x_locs": sorted(f"{t}:{l}" for t, l in locs1)[:3],
            })

    return sub_1v1, sub_1v2, opt_ins


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rongopy-zip", default="artifacts/file_generation/ttl=63d/intermediate/rongopy_master.zip")
    ap.add_argument("--santiago-zip", default="user_uploaded_files/ttl=63d/user_uploaded/santiago-staff-master.zip")
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()

    tablets = load_all_tablets(args.rongopy_zip, args.santiago_zip)
    b_1v1, b_1v2, b_opt = mine_substitutions(tablets, unit="block")
    a_1v1, a_1v2, a_opt = mine_substitutions(tablets, unit="atom")

    # Summarize block-level 1v1 by category
    b_cats = collections.Counter()
    ranked_b1v1 = []
    for (x, y), evs in sorted(b_1v1.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        cat = classify_pair(x, y)
        b_cats[cat] += 1
        ranked_b1v1.append({"x": x, "y": y, "category": cat, "n_frames": len(evs), "examples": evs[:3]})

    ranked_b1v2 = [
        {"x": x, "ab": ab, "n_frames": len(evs), "examples": evs[:3]}
        for (x, ab), evs in sorted(b_1v2.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    ]
    ranked_bopt = [
        {"x": x, "n_frames": len(evs), "examples": evs[:3]}
        for x, evs in sorted(b_opt.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    ]
    ranked_a1v1 = [
        {"x": x, "y": y, "category": classify_pair(x, y), "n_frames": len(evs), "examples": evs[:3]}
        for (x, y), evs in sorted(a_1v1.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    ]
    ranked_a1v2 = [
        {"x": x, "ab": ab, "n_frames": len(evs), "examples": evs[:3]}
        for (x, ab), evs in sorted(a_1v2.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    ]

    # Check Davletshin's 200 <-> 62.73 explicitly
    dav_hits = [r for r in ranked_b1v1 if {r["x"], r["y"]} == {"200", "62.73"}]
    dav_hits_a = [r for r in ranked_a1v2 if r["x"] == "200" and r["ab"] == "62-73"]

    out = {
        "block_1v1_total_pairs": len(ranked_b1v1),
        "block_1v1_by_category": dict(b_cats),
        "block_1v1_top40": ranked_b1v1[:40],
        "block_1v2_total_pairs": len(ranked_b1v2),
        "block_1v2_top30": ranked_b1v2[:30],
        "block_optional_insertions_top25": ranked_bopt[:25],
        "atom_1v1_total_pairs": len(ranked_a1v1),
        "atom_1v1_top30": ranked_a1v1[:30],
        "atom_1v2_total_pairs": len(ranked_a1v2),
        "atom_1v2_top30": ranked_a1v2[:30],
        "davletshin_200_vs_62_73": {"block_hits": dav_hits, "atom_hits": dav_hits_a},
    }

    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)

    print(f"=== 1. BLOCK-LEVEL 1<->1 SUBSTITUTIONS (total={len(ranked_b1v1)}, cats={dict(b_cats)}) ===")
    for r in ranked_b1v1[:25]:
        ex = r["examples"][0]
        print(f"  {r['x']:>10s} <-> {r['y']:<10s} [{r['category']:23s}] frames={r['n_frames']:2d} | e.g. {ex['anchor']} ({ex['x_locs'][0]} vs {ex['y_locs'][0]})")

    print("\n=== 2. HIGHEST-VALUE DECIPHERMENT LEADS: CROSS-CLASS & SINGLE-VS-COMPOUND REBUS (BLOCK) ===")
    rebus = [r for r in ranked_b1v1 if r["category"] in ("CROSS_CLASS_1v1", "SINGLE_VS_COMPOUND_REBUS", "DIFF_FAMILY_1v1")]
    for r in rebus[:25]:
        ex = r["examples"][0]
        print(f"  {r['x']:>10s} <-> {r['y']:<10s} [{r['category']:23s}] frames={r['n_frames']:2d} | e.g. {ex['anchor']} ({ex['x_locs'][0]} vs {ex['y_locs'][0]})")

    print(f"\n=== 3. 1<->2 SPELLING EQUATIONS (X <-> A-B, block total={len(ranked_b1v2)}, atom total={len(ranked_a1v2)}) ===")
    print("  [Block-level X <-> A-B]:")
    for r in ranked_b1v2[:15]:
        ex = r["examples"][0]
        print(f"    {r['x']:>10s} <-> {r['ab']:<14s} frames={r['n_frames']:2d} | e.g. {ex['anchor']} ({ex['x_locs'][0]} vs {ex['ab_locs'][0]})")
    print("  [Atom-level X <-> A-B]:")
    for r in ranked_a1v2[:15]:
        ex = r["examples"][0]
        print(f"    {r['x']:>10s} <-> {r['ab']:<14s} frames={r['n_frames']:2d} | e.g. {ex['anchor']} ({ex['x_locs'][0]} vs {ex['ab_locs'][0]})")

    print(f"\n=== 4. OPTIONAL INSERTIONS / DELETIONS (EMPTY <-> X, top 15 block-level) ===")
    for r in ranked_bopt[:15]:
        ex = r["examples"][0]
        print(f"  EMPTY <-> {r['x']:<10s} frames={r['n_frames']:2d} | e.g. {ex['anchor']} ({ex['empty_locs'][0]} vs {ex['x_locs'][0]})")

    print(f"\n=== 5. DAVLETSHIN 200 <-> 62.73 CHECK ===")
    print(f"  Block hits: {len(dav_hits)} | Atom hits: {len(dav_hits_a)}")


if __name__ == "__main__":
    main()
