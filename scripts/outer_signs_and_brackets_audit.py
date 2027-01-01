#!/usr/bin/env python3
"""
outer_signs_and_brackets_audit.py
---------------------------------
Zero-dependency pure-stdlib audit on DEDUP_10 + UNIQUE_TYPES:
  1. Profiles newly discovered outer signs `37` and `77` (from 5-fold CV
     Bradley-Terry slot discovery): frequency, tablet spread, positional
     profile (BOS/MID/EOS), preceding head graphic class (FIG vs GEO), and
     Slot-3 competition under a position-preserving null.
  2. Tests `004` (BOS opener) and `070` (reclassified EOS suffix) as
     clause/stanza brackets against 1,000x within-line permutation nulls
     (comparing Fwd 004...070 vs Bwd 070...004).
  3. Mines cross-tablet multi-block suffix substitution frames (Rongorongo
     Kober triplets) across unrelated DEDUP_10 tablets.

Usage:
  python3 scripts/outer_signs_and_brackets_audit.py \
      --rongopy-zip path/to/rongopy_master.zip \
      --out-json data/OUTER_SIGNS_AND_BRACKETS_AUDIT.json
"""
import argparse
import collections
import json
import os
import random
import re
import zipfile

DEDUP_10 = ["A", "B", "C", "D", "E", "G", "H", "N", "R", "S"]
SLOT3_KNOWN = {"3", "76", "5", "74", "711", "8", "52", "63"}
SLOT2_KNOWN = {"6", "10", "61", "62"}


def clean_atom(tok: str) -> str:
    m = re.match(r"^0*(\d+)", tok.replace("!", "").replace("?", "").replace("*", "").strip())
    return m.group(1) if m else ""


def gclass(atom: str) -> str:
    n = int(atom)
    return "GEO" if n <= 99 else "FIG"


def load_dedup10(zip_path: str):
    tablets = {}
    with zipfile.ZipFile(zip_path) as zf:
        for tid in DEDUP_10:
            raw = zf.read(f"rongopy-master/ga_lstm/tablets/raw/{tid}.csv").decode("utf-8", "replace")
            lines = []
            for row in raw.splitlines():
                if "," not in row:
                    continue
                lid, seq = row.split(",", 1)
                blocks = []
                for blk in seq.strip().split("-"):
                    atoms = [clean_atom(a) for a in re.split(r"[.:]+", blk) if clean_atom(a)]
                    atoms = [a for a in atoms if a != "0"]
                    if atoms:
                        blocks.append(atoms)
                if blocks:
                    lines.append((lid.strip(), blocks))
            tablets[tid] = lines
    return tablets


def profile_sign(tablets, target: str):
    tok_count = 0
    standalone = 0
    bos = mid = eos = 0
    rel_positions = []
    unique_blocks = set()
    tablets_seen = collections.Counter()
    prev_classes = collections.Counter()
    prev_signs = collections.Counter()
    co_slot3 = 0
    multi_with_target = 0

    for tid, lines in tablets.items():
        for _, blocks in lines:
            for blk in blocks:
                if target in blk:
                    bkey = ".".join(blk)
                    unique_blocks.add(bkey)
                    tablets_seen[tid] += blk.count(target)
                    if len(blk) == 1:
                        standalone += 1
                    else:
                        multi_with_target += 1
                        if any(s in SLOT3_KNOWN for s in blk if s != target):
                            co_slot3 += 1
                    for i, a in enumerate(blk):
                        if a == target:
                            tok_count += 1
                            if len(blk) > 1:
                                rel_positions.append(i / (len(blk) - 1))
                                if i == 0:
                                    bos += 1
                                elif i == len(blk) - 1:
                                    eos += 1
                                else:
                                    mid += 1
                                if i > 0:
                                    prev_classes[gclass(blk[i - 1])] += 1
                                    prev_signs[blk[i - 1]] += 1

    n_multi_occ = bos + mid + eos
    return {
        "sign": target,
        "token_count": tok_count,
        "unique_blocks": len(unique_blocks),
        "standalone": standalone,
        "multi_occ": n_multi_occ,
        "BOS": bos,
        "MID": mid,
        "EOS": eos,
        "EOS_rate": round(eos / n_multi_occ, 4) if n_multi_occ else 0.0,
        "mean_rel_pos": round(sum(rel_positions) / len(rel_positions), 4) if rel_positions else 0.0,
        "tablets_count": len(tablets_seen),
        "top_tablets": tablets_seen.most_common(5),
        "prev_graphic_class": dict(prev_classes),
        "top_prev_signs": prev_signs.most_common(6),
        "cooccurs_with_known_slot3": f"{co_slot3}/{multi_with_target}",
    }


def test_004_070_bracketing(tablets, n_perm=1000, seed=42):
    rng = random.Random(seed)
    lines_blocks = [blocks for lines in tablets.values() for _, blocks in lines]

    def has_sign(blk, s):
        return s in blk

    def measure(blist_all):
        fwd_pairs = 0
        bwd_pairs = 0
        fwd_dists = []
        bwd_dists = []
        co_lines = 0
        for blks in blist_all:
            p4 = [i for i, b in enumerate(blks) if has_sign(b, "4")]
            p70 = [i for i, b in enumerate(blks) if has_sign(b, "70")]
            if p4 and p70:
                co_lines += 1
                # Nearest forward 004 -> 070 within same line
                for i in p4:
                    after = [j - i for j in p70 if j > i]
                    if after:
                        fwd_pairs += 1
                        fwd_dists.append(min(after))
                # Nearest backward 070 -> 004 within same line
                for j in p70:
                    after = [i - j for i in p4 if i > j]
                    if after:
                        bwd_pairs += 1
                        bwd_dists.append(min(after))
        return co_lines, fwd_pairs, bwd_pairs, (sum(fwd_dists) / len(fwd_dists) if fwd_dists else 0.0), (sum(bwd_dists) / len(bwd_dists) if bwd_dists else 0.0)

    co_obs, fwd_obs, bwd_obs, fdist_obs, bdist_obs = measure(lines_blocks)
    diff_obs = fwd_obs - bwd_obs

    null_diffs = []
    ge_count = 0
    for _ in range(n_perm):
        shuf = []
        for blks in lines_blocks:
            bcopy = list(blks)
            rng.shuffle(bcopy)
            shuf.append(bcopy)
        _, f, b, _, _ = measure(shuf)
        d = f - b
        null_diffs.append(d)
        if d >= diff_obs:
            ge_count += 1

    mean_null = sum(null_diffs) / len(null_diffs)
    std_null = (sum((x - mean_null) ** 2 for x in null_diffs) / len(null_diffs)) ** 0.5
    z = (diff_obs - mean_null) / std_null if std_null > 0 else 0.0
    emp_p = (ge_count + 1) / (n_perm + 1)
    return {
        "lines_with_both_004_and_070": co_obs,
        "fwd_004_to_070": fwd_obs,
        "bwd_070_to_004": bwd_obs,
        "fwd_minus_bwd": diff_obs,
        "mean_fwd_dist_blocks": round(fdist_obs, 2),
        "mean_bwd_dist_blocks": round(bdist_obs, 2),
        "null_mean_diff": round(mean_null, 2),
        "z_score": round(z, 2),
        "emp_p": round(emp_p, 4),
    }


def mine_suffix_substitution_frames(tablets):
    """
    Finds 3-block frames (L, [STEM.SUF], R) shared across >= 2 independent
    DEDUP_10 tablets where L, STEM, and R are identical and only SUF varies.
    """
    frame_map = collections.defaultdict(list)
    for tid, lines in tablets.items():
        for lid, blocks in lines:
            for i in range(1, len(blocks) - 1):
                mid = blocks[i]
                if len(mid) < 2:
                    continue
                L = ".".join(blocks[i - 1])
                R = ".".join(blocks[i + 1])
                stem = ".".join(mid[:-1])
                suf = mid[-1]
                frame_map[(L, stem, R)].append((tid, lid, suf, ".".join(mid)))

    substitutions = []
    for (L, stem, R), occs in frame_map.items():
        sufs = sorted({o[2] for o in occs})
        tids = sorted({o[0] for o in occs})
        if len(sufs) >= 2 and len(tids) >= 2:
            substitutions.append({
                "frame": f"{L} - [{stem}.X] - {R}",
                "suffixes": sufs,
                "tablets": tids,
                "occurrences": [f"{t}({l}):{m}" for t, l, _, m in occs],
            })
    substitutions.sort(key=lambda x: (-len(x["tablets"]), -len(x["suffixes"])))
    return substitutions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rongopy-zip", required=True)
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()

    tablets = load_dedup10(args.rongopy_zip)
    p37 = profile_sign(tablets, "37")
    p77 = profile_sign(tablets, "77")
    p4 = profile_sign(tablets, "4")
    p70 = profile_sign(tablets, "70")
    brack = test_004_070_bracketing(tablets)
    subs = mine_suffix_substitution_frames(tablets)

    print("=== 1. OUTER SIGNS 37 & 77 + BRACKETS 004 & 070 (DEDUP_10) ===")
    for p in (p37, p77, p4, p70):
        print(
            f"Sign {p['sign']:>3s}: tok={p['token_count']:3d} | uniq_blk={p['unique_blocks']:3d} | "
            f"standalone={p['standalone']:3d} | BOS/MID/EOS={p['BOS']}/{p['MID']}/{p['EOS']} "
            f"(EOS={p['EOS_rate']:.3f}, rel={p['mean_rel_pos']:.3f}) | "
            f"tablets={p['tablets_count']}/10 | prev_cls={p['prev_graphic_class']} | co_Slot3={p['cooccurs_with_known_slot3']}"
        )

    print("\n=== 2. 004 ... 070 CLAUSE BRACKETING TEST (1,000x within-line null) ===")
    print(json.dumps(brack, indent=2))

    print(f"\n=== 3. CROSS-TABLET 3-BLOCK SUFFIX SUBSTITUTION FRAMES (DEDUP_10): {len(subs)} found ===")
    for s in subs[:10]:
        print(f"  {s['frame']}  | X in {s['suffixes']} | tablets={s['tablets']}")

    if args.out_json:
        os.makedirs(os.path.dirname(args.out_json) or ".", exist_ok=True)
        with open(args.out_json, "w") as f:
            json.dump({"profiles": [p37, p77, p4, p70], "bracketing_004_070": brack, "suffix_frames": subs}, f, indent=2)
        print(f"\nSaved JSON: {args.out_json}")


if __name__ == "__main__":
    main()
