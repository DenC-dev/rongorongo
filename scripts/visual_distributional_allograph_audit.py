#!/usr/bin/env python3
"""
visual_distributional_allograph_audit.py
Combines visual glyph similarity from rochal/rongorongo's precomputed bitmap
similarity matrix (out/sign_similarity_matrix.npy + data/signs/rows.json) with
26-object CEIPP distributional cosine similarity (context window +/-2 on
DEDUP_TABS) to discover high-confidence unrecorded allograph merges beyond
Barthel's 1958 numbering.
"""
import os
import json
import math
import struct
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
ROCHAL_DIR = os.path.join(SOURCES, "rochal_unzipped", "rongorongo-main")
OUT_JSON = "results/VISUAL_DISTRIBUTIONAL_ALLOGRAPH_AUDIT.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed

DEDUP_TABS = [
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "J",
    "L", "M", "N", "O", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"
]

KNOWN_ALLOGRAPHS = {
    ("400", "600"), ("2", "21"), ("700", "710"), ("254", "256"),
    ("430", "431"), ("48", "49"), ("8", "81"), ("6", "64"),
    ("280", "290"), ("405", "605"), ("10", "52"), ("10", "62"),
    ("52", "62"), ("50", "132"), ("200", "300")
}

def load_npy_2d_pure_stdlib(path):
    """Pure-stdlib reader for simple C-order float32/float64 .npy 2D arrays."""
    with open(path, "rb") as f:
        magic = f.read(6)
        assert magic == b"\x93NUMPY", f"Bad npy magic: {magic}"
        major, minor = struct.unpack("<BB", f.read(2))
        hlen = struct.unpack("<H" if major == 1 else "<I", f.read(2 if major == 1 else 4))[0]
        hdr = f.read(hlen).decode("latin1")
        import ast
        meta = ast.literal_eval(hdr)
        descr = meta["descr"]
        shape = meta["shape"]
        n = shape[0] * shape[1]
        if descr in ("<f4", "f4"):
            vals = struct.unpack(f"<{n}f", f.read(n * 4))
        elif descr in ("<f8", "f8"):
            vals = struct.unpack(f"<{n}d", f.read(n * 8))
        else:
            raise ValueError(f"Unsupported dtype: {descr}")
        return shape, vals

def load_rochal_visual_matrix():
    """Load rochal's sign_similarity_matrix.npy and sign index ordering."""
    npy_path = os.path.join(ROCHAL_DIR, "out", "sign_similarity_matrix.npy")
    # Also check allograph_candidates.csv / allograph_pairs.csv for exact sign IDs
    csv_path = os.path.join(ROCHAL_DIR, "out", "allograph_pairs.csv")
    signs_txt = os.path.join(ROCHAL_DIR, "out", "sign_similarity_signs.txt")
    sign_ids = [str(int(x.strip())) if x.strip().isdigit() else x.strip().lstrip("0")
                for x in open(signs_txt) if x.strip()]
    shape, vals = load_npy_2d_pure_stdlib(npy_path)
    return shape, vals, sign_ids, csv_path

def build_distributional_vectors():
    """Build +/-2 context vectors across DEDUP_TABS for every raw Barthel atom."""
    atom_counts = collections.Counter()
    ctx = collections.defaultdict(collections.Counter)
    for tab in DEDUP_TABS:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        for l in parse_ceipp_file_fixed(fp):
            atoms = [a for a in l["atoms"] if a and a != "0"]
            for i, a in enumerate(atoms):
                atom_counts[a] += 1
                if i > 0:
                    ctx[a][f"L1:{atoms[i-1]}"] += 1
                if i > 1:
                    ctx[a][f"L2:{atoms[i-2]}"] += 1
                if i + 1 < len(atoms):
                    ctx[a][f"R1:{atoms[i+1]}"] += 1
                if i + 2 < len(atoms):
                    ctx[a][f"R2:{atoms[i+2]}"] += 1
    return atom_counts, ctx

def cosine_sim(c1, c2):
    if not c1 or not c2:
        return 0.0
    if len(c1) > len(c2):
        c1, c2 = c2, c1
    dot = sum(v * c2[k] for k, v in c1.items() if k in c2)
    if dot == 0:
        return 0.0
    n1 = math.sqrt(sum(v * v for v in c1.values()))
    n2 = math.sqrt(sum(v * v for v in c2.values()))
    return dot / (n1 * n2)

def main():
    atom_counts, ctx = build_distributional_vectors()
    shape, vals, sign_ids, csv_path = load_rochal_visual_matrix()
    print(f"Loaded rochal visual matrix: shape={shape}, rows.json signs={len(sign_ids)}")

    # Parse rochal's allograph_pairs.csv if present (it maps exact sign IDs to visual similarity!)
    vis_pairs = {}
    if os.path.exists(csv_path):
        import csv
        with open(csv_path) as f:
            rdr = csv.DictReader(f)
            print("allograph_pairs.csv columns:", rdr.fieldnames)
            for row in rdr:
                cols = rdr.fieldnames
                # Handle standard column names
                s1 = str(int(row[cols[0]])) if row[cols[0]].isdigit() else row[cols[0]].lstrip("0")
                s2 = str(int(row[cols[1]])) if row[cols[1]].isdigit() else row[cols[1]].lstrip("0")
                if s1 == s2:
                    continue
                pair = tuple(sorted([s1, s2], key=lambda x: (int(x) if x.isdigit() else 9999, x)))
                # Find numeric visual score column
                vscore = None
                for c in cols[2:]:
                    if any(k in c.lower() for k in ("vis", "sim", "cos", "iou", "score")):
                        try:
                            vscore = float(row[c])
                            break
                        except ValueError:
                            pass
                if vscore is not None:
                    vis_pairs[pair] = max(vis_pairs.get(pair, 0.0), vscore)

    # Also if matrix shape matches sign_ids, extract all visual pairs >= 0.55
    if shape[0] == len(sign_ids):
        N = shape[0]
        for i in range(N):
            si = sign_ids[i]
            if atom_counts[si] < 8:
                continue
            for j in range(i + 1, N):
                sj = sign_ids[j]
                if atom_counts[sj] < 8:
                    continue
                v = vals[i * N + j]
                if v >= 0.55:
                    pair = tuple(sorted([si, sj], key=lambda x: int(x)))
                    vis_pairs[pair] = max(vis_pairs.get(pair, 0.0), float(v))

    # Score every visual pair by BOTH visual similarity and 26-object distributional cosine
    joint = []
    for (s1, s2), vsim in vis_pairs.items():
        c1, c2 = atom_counts[s1], atom_counts[s2]
        if c1 < 8 or c2 < 8:
            continue
        dsim = cosine_sim(ctx[s1], ctx[s2])
        if dsim >= 0.30 and vsim >= 0.55:
            known = (s1, s2) in KNOWN_ALLOGRAPHS or (s2, s1) in KNOWN_ALLOGRAPHS
            joint.append({
                "sign1": s1, "count1": c1,
                "sign2": s2, "count2": c2,
                "visual_sim": round(vsim, 4),
                "distributional_cos": round(dsim, 4),
                "joint_score": round(math.sqrt(vsim * dsim), 4),
                "already_in_17_verified": known,
            })

    joint.sort(key=lambda x: -x["joint_score"])
    novel = [x for x in joint if not x["already_in_17_verified"]]
    verified_hits = [x for x in joint if x["already_in_17_verified"]]

    print(f"\n=== JOINT VISUAL x 26-OBJECT DISTRIBUTIONAL ALLOGRAPH CANDIDATES ===")
    print(f"Total passing (vis>=0.55 & dist>=0.30, count>=8): {len(joint)} ({len(verified_hits)} already verified, {len(novel)} NOVEL)")
    print("\nTop 20 NOVEL visual+distributional allograph merges:")
    for r in novel[:20]:
        print(f"  {r['sign1']:>3s} (n={r['count1']:3d}) <-> {r['sign2']:>3s} (n={r['count2']:3d}) | "
              f"vis={r['visual_sim']:.3f}, dist={r['distributional_cos']:.3f}, joint={r['joint_score']:.3f}")

    os.makedirs(os.path.dirname(OUT_JSON) or ".", exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump({
            "matrix_shape": list(shape),
            "total_joint_candidates": len(joint),
            "verified_overlap": verified_hits,
            "novel_candidates_top30": novel[:30],
        }, f, indent=2)
    print(f"\nSaved -> {OUT_JSON}")

if __name__ == "__main__":
    main()
