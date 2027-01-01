#!/usr/bin/env python3
"""
tablet_register_clustering.py
-----------------------------
Reproducible, zero-dependency pure-stdlib structural register & genre clustering
across DEDUP_10 (A, B, C, D, E, G, H, N, R, S) plus Santiago Staff (I), both
at whole-tablet level (11 texts) and split-section level (17 sections using
Davletshin 2013/14 and recto/verso boundaries).

Computes per tablet/section:
  - Atom/block counts, unique block types, compound-block %, FIG %, .76 density
  - HEAD->SUFF order compliance (excl. .76, tokens + unique types)
  - Stratified branching-entropy polarity (GEO->GEO and FIG->GEO, excl. .76)
  - Pairwise Jensen-Shannon Divergence (JSD) matrix & UPGMA hierarchical clusters

Usage:
  python3 scripts/tablet_register_clustering.py \
      --rongopy-zip path/to/rongopy_master.zip \
      --santiago-zip path/to/santiago-staff-master.zip
"""
import argparse
import collections
import json
import math
import re
import zipfile

DEDUP_10 = ["A", "B", "C", "D", "E", "G", "H", "N", "R", "S"]
SLOT_MAP = {
    "6": 2, "10": 2, "61": 2, "62": 2,
    "3": 3, "76": 3, "5": 3, "74": 3, "711": 3, "8": 3, "52": 3, "63": 3, "37": 3, "77": 3,
}
SUFFIX_SET = set(SLOT_MAP.keys())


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


def parse_blocks_raw(seq: str):
    blocks = []
    for blk in seq.strip().split("-"):
        blk = blk.replace("(", "").replace(")", "")
        if not blk or blk.startswith("999"):
            continue
        atoms = [clean_atom(a) for a in re.split(r"[.:]+", blk) if clean_atom(a)]
        atoms = [a for a in atoms if a not in ("0", "999")]
        if atoms:
            blocks.append(atoms)
    return blocks


def load_rows(rongopy_zip: str, santiago_zip: str):
    """Returns dict[tablet_id] -> list of (line_id, list_of_blocks)."""
    data = {}
    with zipfile.ZipFile(rongopy_zip) as zf:
        for tid in DEDUP_10:
            raw = zf.read(f"rongopy-master/ga_lstm/tablets/raw/{tid}.csv").decode("utf-8", "replace")
            rows = []
            for line in raw.splitlines():
                if "," not in line:
                    continue
                lid, seq = line.split(",", 1)
                blks = parse_blocks_raw(seq)
                if blks:
                    rows.append((lid.strip(), blks))
            data[tid] = rows
    with zipfile.ZipFile(santiago_zip) as zf:
        raw_i = zf.read("santiago-staff-master/data/I.csv").decode("utf-8", "replace")
        rows_i = []
        for line in raw_i.splitlines():
            if "," not in line:
                continue
            lid, seq = line.split(",", 1)
            blks = parse_blocks_raw(seq)
            if blks:
                rows_i.append((lid.strip(), blks))
        data["I"] = rows_i
    return data


def build_sections(data):
    """Splits known multi-text tablets into documented sub-sections."""
    sections = {}
    for tid in ("A", "B", "D", "H", "I"):
        sections[tid] = [b for _, blks in data[tid] for b in blks]

    def split_by(tid, pred_a, name_a, name_b):
        a_blks, b_blks = [], []
        for lid, blks in data[tid]:
            if pred_a(lid):
                a_blks.extend(blks)
            else:
                b_blks.extend(blks)
        if a_blks:
            sections[name_a] = a_blks
        if b_blks:
            sections[name_b] = b_blks

    def lnum(lid):
        m = re.search(r"(\d+)$", lid)
        return int(m.group(1)) if m else 0

    split_by("C", lambda l: l.startswith("Ca"), "Ca", "Cb")
    split_by("E", lambda l: l.startswith("Er"), "Er", "Ev")
    split_by("G", lambda l: l.startswith("Gr"), "Gr", "Gv")
    split_by("N", lambda l: l.startswith("Na"), "Na", "Nb")
    split_by("R", lambda l: l.startswith("Ra") and lnum(l) <= 5, "R_1(Ra1-5)", "R_2(Ra6-Rb9)")
    split_by("S", lambda l: l.startswith("Sa") and lnum(l) <= 7, "S_1(Sa1-7)", "S_2(Sa8-Sb9)")
    return sections


def head_suff_stats(blocks, exclude_76=True):
    def run_on(blks):
        ok = tot = 0
        for blk in blks:
            atoms = [a for a in blk if not (exclude_76 and a == "76")]
            if len(atoms) < 2:
                continue
            for i in range(len(atoms) - 1):
                a, b = atoms[i], atoms[i + 1]
                a_s, b_s = a in SUFFIX_SET, b in SUFFIX_SET
                if a_s != b_s:
                    tot += 1
                    if not a_s and b_s:
                        ok += 1
        return ok, tot, round(100.0 * ok / tot, 1) if tot else None

    tok = run_on(blocks)
    uniq = run_on(sorted(set(tuple(b) for b in blocks)))
    return {
        "tok_ok": tok[0], "tok_tot": tok[1], "tok_pct": tok[2],
        "uniq_ok": uniq[0], "uniq_tot": uniq[1], "uniq_pct": uniq[2],
    }


def polarity(blocks, class_filter=None, exclude_76=True):
    fwd = collections.defaultdict(collections.Counter)
    bwd = collections.defaultdict(collections.Counter)
    n_pairs = 0
    for blk in blocks:
        atoms = [a for a in blk if not (exclude_76 and a == "76")]
        for i in range(len(atoms) - 1):
            a, b = atoms[i], atoms[i + 1]
            if class_filter and f"{graphic_class(a)}->{graphic_class(b)}" != class_filter:
                continue
            fwd[a][b] += 1
            bwd[b][a] += 1
            n_pairs += 1
    if n_pairs == 0:
        return {"n_pairs": 0, "BE_fwd": None, "BE_bwd": None, "delta": None}

    def w_ent(mapping):
        num = den = 0.0
        for ctr in mapping.values():
            tot = sum(ctr.values())
            if tot < 2:
                continue
            h = -sum((c / tot) * math.log2(c / tot) for c in ctr.values())
            num += tot * (h / math.log2(tot))
            den += tot
        return num / den if den else 0.0

    bf, bb = w_ent(fwd), w_ent(bwd)
    return {"n_pairs": n_pairs, "BE_fwd": round(bf, 4), "BE_bwd": round(bb, 4), "delta": round(bb - bf, 4)}


def profile_unit(blocks):
    atoms = [a for blk in blocks for a in blk]
    n_atoms = len(atoms)
    n_blocks = len(blocks)
    uniq_blocks = len(set(tuple(b) for b in blocks))
    n_comp = sum(1 for b in blocks if len(b) >= 2)
    n_fig = sum(1 for a in atoms if graphic_class(a) == "FIG")
    n_76 = sum(1 for a in atoms if a == "76")
    return {
        "n_atoms": n_atoms,
        "n_blocks": n_blocks,
        "unique_blocks": uniq_blocks,
        "compound_pct": round(100.0 * n_comp / n_blocks, 1) if n_blocks else 0.0,
        "fig_pct": round(100.0 * n_fig / n_atoms, 1) if n_atoms else 0.0,
        "dot76_pct": round(100.0 * n_76 / n_atoms, 2) if n_atoms else 0.0,
        "head_suff_no76": head_suff_stats(blocks, exclude_76=True),
        "geo_geo_pol": polarity(blocks, "GEO->GEO", exclude_76=True),
        "fig_geo_pol": polarity(blocks, "FIG->GEO", exclude_76=True),
        "all_pol_no76": polarity(blocks, None, exclude_76=True),
    }


def jsd_counters(c1, c2):
    t1, t2 = sum(c1.values()), sum(c2.values())
    if t1 == 0 or t2 == 0:
        return 1.0
    vocab = set(c1.keys()) | set(c2.keys())
    js = 0.0
    for k in vocab:
        p = c1[k] / t1
        q = c2[k] / t2
        m = 0.5 * (p + q)
        if p > 0:
            js += 0.5 * p * math.log2(p / m)
        if q > 0:
            js += 0.5 * q * math.log2(q / m)
    return js


def upgma_cluster(names, dist_matrix):
    """Simple pure-stdlib UPGMA agglomerative clustering returning merge log."""
    clusters = {i: [names[i]] for i in range(len(names))}
    dists = {}
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            dists[(i, j)] = dist_matrix[names[i]][names[j]]
    next_id = len(names)
    merges = []
    while len(clusters) > 1:
        best_pair = min(dists, key=dists.get)
        best_d = dists[best_pair]
        i, j = best_pair
        ci, cj = clusters.pop(i), clusters.pop(j)
        new_c = ci + cj
        merges.append({"a": ci, "b": cj, "jsd": round(best_d, 4)})
        # Remove old distances
        to_del = [k for k in dists if i in k or j in k]
        old_d = {k: dists.pop(k) for k in to_del}
        for other_id, other_members in clusters.items():
            di = old_d.get((min(i, other_id), max(i, other_id)), 0.0)
            dj = old_d.get((min(j, other_id), max(j, other_id)), 0.0)
            avg_d = (di * len(ci) + dj * len(cj)) / (len(ci) + len(cj))
            dists[(min(other_id, next_id), max(other_id, next_id))] = avg_d
        clusters[next_id] = new_c
        next_id += 1
    return merges


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rongopy-zip", default="artifacts/file_generation/ttl=63d/intermediate/rongopy_master.zip")
    ap.add_argument("--santiago-zip", default="user_uploaded_files/ttl=63d/user_uploaded/santiago-staff-master.zip")
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()

    raw_data = load_rows(args.rongopy_zip, args.santiago_zip)
    whole_tablets = {tid: [b for _, blks in rows for b in blks] for tid, rows in raw_data.items()}
    sections = build_sections(raw_data)

    def analyze_group(group_dict):
        profiles = {}
        counters = {}
        for name, blks in sorted(group_dict.items()):
            profiles[name] = profile_unit(blks)
            counters[name] = collections.Counter(a for blk in blks for a in blk)
        names = sorted(group_dict.keys())
        jsd_mat = {n1: {} for n1 in names}
        nn = {}
        for n1 in names:
            for n2 in names:
                jsd_mat[n1][n2] = round(jsd_counters(counters[n1], counters[n2]), 4)
            others = [(jsd_mat[n1][n2], n2) for n2 in names if n2 != n1]
            others.sort()
            nn[n1] = {"nearest": others[0][1], "jsd": others[0][0], "second": others[1][1], "jsd2": others[1][0]}
        merges = upgma_cluster(names, jsd_mat)
        return {"profiles": profiles, "nearest_neighbors": nn, "upgma_merges": merges}

    out = {
        "whole_tablets_11": analyze_group(whole_tablets),
        "split_sections_17": analyze_group(sections),
    }
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)

    print("=== WHOLE-TABLET STRUCTURAL PROFILES (DEDUP_10 + SANTIAGO STAFF I) ===")
    print(f"{'Tab':>4s} {'Atoms':>5s} {'Comp%':>5s} {'FIG%':>5s} {'.76%':>5s} {'H->S(T/U)':>13s} {'GEO->GEO Δ(n)':>15s} {'FIG->GEO Δ(n)':>15s} {'Nearest(JSD)':>14s}")
    wt = out["whole_tablets_11"]
    for name in sorted(wt["profiles"]):
        p = wt["profiles"][name]
        hs = p["head_suff_no76"]
        gg = p["geo_geo_pol"]
        fg = p["fig_geo_pol"]
        nn = wt["nearest_neighbors"][name]
        gg_s = f"{gg['delta']:+.4f}({gg['n_pairs']})" if gg["delta"] is not None else "n/a"
        fg_s = f"{fg['delta']:+.4f}({fg['n_pairs']})" if fg["delta"] is not None else "n/a"
        hs_s = f"{hs['tok_pct']}/{hs['uniq_pct']}"
        print(f"{name:>4s} {p['n_atoms']:5d} {p['compound_pct']:5.1f} {p['fig_pct']:5.1f} {p['dot76_pct']:5.2f} {hs_s:>13s} {gg_s:>15s} {fg_s:>15s} {nn['nearest']:>4s}({nn['jsd']:.3f})")

    print("\n=== SPLIT-SECTION PROFILES (17 SECTIONS) ===")
    ss = out["split_sections_17"]
    print(f"{'Section':>12s} {'Atoms':>5s} {'FIG%':>5s} {'.76%':>5s} {'H->S(T/U)':>13s} {'GEO->GEO Δ(n)':>15s} {'Nearest(JSD)':>18s}")
    for name in sorted(ss["profiles"]):
        p = ss["profiles"][name]
        hs = p["head_suff_no76"]
        gg = p["geo_geo_pol"]
        nn = ss["nearest_neighbors"][name]
        gg_s = f"{gg['delta']:+.4f}({gg['n_pairs']})" if gg["delta"] is not None else "n/a"
        hs_s = f"{hs['tok_pct']}/{hs['uniq_pct']}"
        print(f"{name:>12s} {p['n_atoms']:5d} {p['fig_pct']:5.1f} {p['dot76_pct']:5.2f} {hs_s:>13s} {gg_s:>15s} {nn['nearest']:>12s}({nn['jsd']:.3f})")

    print("\n=== TOP UPGMA MERGES (17 SECTIONS, LOWEST JSD FIRST) ===")
    for m in ss["upgma_merges"][:10]:
        print(f"  JSD={m['jsd']:.4f}: {m['a']}  +  {m['b']}")


if __name__ == "__main__":
    main()
