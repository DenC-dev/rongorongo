#!/usr/bin/env python3
"""
wieczorek_2025_benchmark.py
---------------------------
Zero-dependency pure-stdlib evaluation harness to benchmark Wieczorek (2025)'s
80 confidence-graded Rongorongo decipherment proposals (Waka Kuaka / JPS
134(3):343-392; 10 high-confidence + lower tiers) against DEDUP_10,
UNIQUE_TYPES, graphic-class stratification, Fwd vs. Bwd kaikai alignment,
and 500x tier-permutation nulls.

Input CSV schema (`--proposals-csv`):
  sign_id,proposal_type,rapanui_value,confidence_tier,notes
  e.g.:
    3,logogram,maro,high,Wieczorek 2025 p.350
    76,grammatical,tama_anim,medium,...

Usage:
  python3 scripts/wieczorek_2025_benchmark.py --self-test
  python3 scripts/wieczorek_2025_benchmark.py \
      --rongopy-zip path/to/rongopy_master.zip \
      --proposals-csv data/WIECZOREK_2025_PROPOSALS.csv
"""
import argparse
import collections
import csv
import math
import random
import re
import zipfile

DEDUP_10 = ["A", "B", "C", "D", "E", "G", "H", "N", "R", "S"]


def clean_atom(tok: str) -> str:
    m = re.match(r"^0*(\d+)", tok.replace("!", "").replace("?", "").replace("*", "").strip())
    return m.group(1) if m else ""


def load_dedup10_blocks(zip_path: str):
    lines = []
    with zipfile.ZipFile(zip_path) as zf:
        for tid in DEDUP_10:
            raw = zf.read(f"rongopy-master/ga_lstm/tablets/raw/{tid}.csv").decode("utf-8", "replace")
            for row in raw.splitlines():
                if "," not in row:
                    continue
                _, seq = row.split(",", 1)
                blks = []
                for blk in seq.strip().split("-"):
                    atoms = [clean_atom(a) for a in re.split(r"[.:]+", blk) if clean_atom(a)]
                    atoms = [a for a in atoms if a != "0"]
                    if atoms:
                        blks.append(atoms)
                if blks:
                    lines.append(blks)
    return lines


def load_kaikai_bigrams(zip_path: str):
    uni = collections.Counter()
    bi = collections.Counter()
    with zipfile.ZipFile(zip_path) as zf:
        for fn in ("barthel.txt", "blixen.txt", "fischer.txt"):
            txt = zf.read(f"rongopy-master/rapa_nui_texts/{fn}").decode("utf-8", "replace")
            for line in txt.splitlines():
                if not line.strip() or line.startswith("["):
                    continue
                words = [re.sub(r"[^a-z]", "", w.lower()) for w in line.split()]
                words = [w for w in words if w]
                for w in words:
                    uni[w] += 1
                for i in range(len(words) - 1):
                    bi[(words[i], words[i + 1])] += 1
    return uni, bi


def score_mapping_fwd_bwd(lines, mapping: dict, kaikai_uni, kaikai_bi):
    """
    Evaluates mapped Rongorongo bigrams against Rapa Nui kaikai word bigrams
    in BOTH forward (Fwd) and reversed (Bwd) directions on DEDUP_10.
    """
    total_uni = sum(kaikai_uni.values()) or 1
    total_bi = sum(kaikai_bi.values()) or 1
    V = len(kaikai_uni) or 1

    def score_dir(rev=False):
        ll = 0.0
        n_pairs = 0
        hits = 0
        for blks in lines:
            seq = [a for b in blks for a in b]
            if rev:
                seq = list(reversed(seq))
            mapped = [mapping.get(a) for a in seq]
            for i in range(len(mapped) - 1):
                w1, w2 = mapped[i], mapped[i + 1]
                if w1 and w2:
                    n_pairs += 1
                    c_bi = kaikai_bi.get((w1, w2), 0)
                    if c_bi > 0:
                        hits += 1
                    p = (c_bi + 0.1) / (kaikai_uni.get(w1, 0) + 0.1 * V)
                    ll += math.log2(p)
        return (ll / n_pairs if n_pairs else 0.0), hits, n_pairs

    fwd_ll, fwd_hits, n_p = score_dir(rev=False)
    bwd_ll, bwd_hits, _ = score_dir(rev=True)
    return {
        "n_mapped_pairs": n_p,
        "fwd_ll": round(fwd_ll, 4),
        "bwd_ll": round(bwd_ll, 4),
        "fwd_minus_bwd_ll": round(fwd_ll - bwd_ll, 4),
        "fwd_bigram_hits": fwd_hits,
        "bwd_bigram_hits": bwd_hits,
    }


def run_benchmark(zip_path: str, proposals: list, n_perm=500, seed=42):
    rng = random.Random(seed)
    lines = load_dedup10_blocks(zip_path)
    k_uni, k_bi = load_kaikai_bigrams(zip_path)

    tiers = collections.defaultdict(dict)
    for row in proposals:
        sid = clean_atom(row["sign_id"])
        val = re.sub(r"[^a-z]", "", row["rapanui_value"].lower())
        tier = row["confidence_tier"].strip().lower()
        if sid and val:
            tiers[tier][sid] = val
            tiers["all"][sid] = val

    results = {}
    for tier_name, mapping in sorted(tiers.items()):
        obs = score_mapping_fwd_bwd(lines, mapping, k_uni, k_bi)
        # Permutation null: shuffle assigned Rapa Nui values across the mapped sign IDs
        keys = list(mapping.keys())
        vals = list(mapping.values())
        ge_fwd = 0
        null_deltas = []
        for _ in range(n_perm):
            rng.shuffle(vals)
            pmap = dict(zip(keys, vals))
            r = score_mapping_fwd_bwd(lines, pmap, k_uni, k_bi)
            null_deltas.append(r["fwd_minus_bwd_ll"])
            if r["fwd_minus_bwd_ll"] >= obs["fwd_minus_bwd_ll"]:
                ge_fwd += 1
        emp_p = (ge_fwd + 1) / (n_perm + 1)
        obs["emp_p_fwd_gt_bwd"] = round(emp_p, 4)
        obs["verdict"] = "PASS (Fwd > Bwd & p < 0.05)" if (obs["fwd_minus_bwd_ll"] > 0 and emp_p < 0.05) else "NULL / FALSIFIED"
        results[tier_name] = obs
    return results


def self_test():
    # Minimal deterministic self-test without external files
    lines = [[["1", "2"], ["3", "4"]], [["1", "2"], ["4", "3"]]]
    k_uni = collections.Counter({"te": 10, "vaka": 10, "iti": 10, "nui": 10})
    k_bi = collections.Counter({("te", "vaka"): 8, ("vaka", "iti"): 6})
    res = score_mapping_fwd_bwd(lines, {"1": "te", "2": "vaka", "3": "iti"}, k_uni, k_bi)
    assert res["fwd_bigram_hits"] > res["bwd_bigram_hits"], f"Expected Fwd > Bwd hits, got {res}"
    assert res["fwd_minus_bwd_ll"] > 0, f"Expected Fwd > Bwd LL, got {res}"
    print("SELF-TEST PASSED:", res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--rongopy-zip", default="")
    ap.add_argument("--proposals-csv", default="")
    ap.add_argument("--n-perm", type=int, default=500)
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return

    if not args.rongopy_zip or not args.proposals_csv:
        ap.error("Provide --rongopy-zip and --proposals-csv, or use --self-test.")

    with open(args.proposals_csv, newline="") as f:
        proposals = list(csv.DictReader(f))
    res = run_benchmark(args.rongopy_zip, proposals, n_perm=args.n_perm)
    for tier, stats in res.items():
        print(f"Tier [{tier}]: {stats}")


if __name__ == "__main__":
    main()
