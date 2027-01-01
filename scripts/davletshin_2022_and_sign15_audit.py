#!/usr/bin/env python3
"""
davletshin_2022_and_sign15_audit.py
-----------------------------------
Reproducible pure-stdlib decipherment audit testing:
  1. Albert Davletshin (2022, JPS 131(2):185-220) cross-reading sign values
     verified directly from Hv9 x Pv10 (1=ki, 380/381=ka, 730/790=pa, 600=ma?,
     68=ra?, 76=ko?, 300=hi?, 63=TOKI, 11=MEA, 280=HONU):
     - Syllable-bigram Fwd vs. Bwd test on DEDUP_10 vs. kaikai (tokens + unique
       types, 1,000x graphic-class-stratified permutation null).
     - Distributional check of 63+1 (TOKI-ki) bilateral (L, R) frame sharing
       with bare 63 vs. bare 1.
     - Corpus-wide distribution of 790/730 (pa), 11.10 (MEA-a), and 381-68-381-600.
  2. Deep-dive on Sign 15 (top optional insertion EMPTY <-> 15 from
     parallel_substitution_miner.py) across DEDUP_10 and H/P/Q/K:
     - Frequency, standalone rate, top left/right neighbors (15 -> 22 lock).
     - Full extraction of the repeating 22-[...] 15-22 chant paradigm across A, H, P, Q.

Usage:
  python3 scripts/davletshin_2022_and_sign15_audit.py \
      --rongopy-zip path/to/rongopy_master.zip
"""
import argparse
import collections
import json
import math
import random
import re
import zipfile

DEDUP_10 = ["A", "B", "C", "D", "E", "G", "H", "N", "R", "S"]
ALL_13 = ["A", "B", "C", "D", "E", "G", "H", "K", "N", "P", "Q", "R", "S"]
VOWELS = set("aeiou")

# Verified from Davletshin (2022, pp. 210-214) & Hv9 x Pv10
DAV2022_SYLLABIC_CORE = {
    "1": "ki",
    "380": "ka",
    "381": "ka",
    "730": "pa",
    "790": "pa",
}
DAV2022_SYLLABIC_EXT = {
    **DAV2022_SYLLABIC_CORE,
    "600": "ma",
    "68": "ra",
    "76": "ko",
    "300": "hi",
}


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


def syllabify_rapanui(word: str):
    w = re.sub(r"[^a-z]", "", word.lower())
    w = re.sub(r"(?<!n)g", "ng", w)
    if not w:
        return []
    syls = []
    i = 0
    while i < len(w):
        if w[i] in VOWELS:
            syls.append(w[i])
            i += 1
        else:
            if i + 1 < len(w) and w[i] == "n" and w[i + 1] == "g":
                onset = "ng"
                i += 2
            else:
                onset = w[i]
                i += 1
            if i < len(w) and w[i] in VOWELS:
                syls.append(onset + w[i])
                i += 1
            else:
                syls.append(onset)
    return syls


def load_tablets(zip_path: str, tids):
    data = {}
    with zipfile.ZipFile(zip_path) as zf:
        for tid in tids:
            raw = zf.read(f"rongopy-master/ga_lstm/tablets/raw/{tid}.csv").decode("utf-8", "replace")
            rows = []
            for line in raw.splitlines():
                if "," not in line:
                    continue
                lid, seq = line.split(",", 1)
                blks = []
                for blk in seq.strip().split("-"):
                    blk = blk.replace("(", "").replace(")", "")
                    if not blk or blk.startswith("999"):
                        continue
                    atoms = [clean_atom(a) for a in re.split(r"[.:]+", blk) if clean_atom(a)]
                    atoms = [a for a in atoms if a not in ("0", "999")]
                    if atoms:
                        blks.append(atoms)
                if blks:
                    rows.append((lid.strip(), blks))
            data[tid] = rows
    return data


def load_kaikai_syls(zip_path: str):
    uni = collections.Counter()
    bi = collections.Counter()
    with zipfile.ZipFile(zip_path) as zf:
        for fn in ("barthel.txt", "blixen.txt", "fischer.txt"):
            txt = zf.read(f"rongopy-master/rapa_nui_texts/{fn}").decode("utf-8", "replace")
            for line in txt.splitlines():
                syls = [sy for w in re.findall(r"[a-zA-Z']+", line) for sy in syllabify_rapanui(w)]
                for sy in syls:
                    uni[sy] += 1
                for i in range(len(syls) - 1):
                    bi[(syls[i], syls[i + 1])] += 1
    return uni, bi


def score_syl_pairs(pairs, mapping, uni, bi, alpha=0.01):
    if not pairs:
        return {"n": 0, "fwd_ll": None, "bwd_ll": None, "diff": None, "fwd_hits": 0, "bwd_hits": 0}
    V = max(len(uni), 1)
    f_ll = b_ll = 0.0
    f_h = b_h = 0
    for a, b in pairs:
        sa, sb = mapping[a], mapping[b]
        cab, cba = bi[(sa, sb)], bi[(sb, sa)]
        if cab > 0:
            f_h += 1
        if cba > 0:
            b_h += 1
        f_ll += math.log((cab + alpha) / (uni[sa] + alpha * V))
        b_ll += math.log((cba + alpha) / (uni[sb] + alpha * V))
    n = len(pairs)
    return {
        "n": n, "fwd_ll": round(f_ll / n, 4), "bwd_ll": round(b_ll / n, 4),
        "diff": round((f_ll - b_ll) / n, 4), "fwd_hits": f_h, "bwd_hits": b_h,
    }


def perm_test_syl(pairs, mapping, uni, bi, n_perm=1000, seed=42):
    obs = score_syl_pairs(pairs, mapping, uni, bi)
    if obs["n"] == 0:
        return {**obs, "emp_p_diff": None, "emp_p_fwd": None}
    rng = random.Random(seed)
    keys = sorted(mapping.keys())
    fig_k = [k for k in keys if graphic_class(k) == "FIG"]
    geo_k = [k for k in keys if graphic_class(k) == "GEO"]
    fig_v = [mapping[k] for k in fig_k]
    geo_v = [mapping[k] for k in geo_k]
    ge_d = ge_f = 0
    for _ in range(n_perm):
        fv, gv = list(fig_v), list(geo_v)
        rng.shuffle(fv)
        rng.shuffle(gv)
        pmap = {**dict(zip(fig_k, fv)), **dict(zip(geo_k, gv))}
        sc = score_syl_pairs(pairs, pmap, uni, bi)
        if sc["diff"] >= obs["diff"]:
            ge_d += 1
        if sc["fwd_ll"] >= obs["fwd_ll"]:
            ge_f += 1
    return {
        **obs,
        "emp_p_diff": round((ge_d + 1) / (n_perm + 1), 4),
        "emp_p_fwd": round((ge_f + 1) / (n_perm + 1), 4),
    }


def audit_63_1_complement(dedup_data):
    """Tests Davletshin's TOKI-ki (63+1) complement hypothesis via bilateral (L, R) frames."""
    frames_63_1 = set()
    frames_bare_63 = set()
    frames_bare_1 = set()
    n_63_1_within = n_63_1_across = 0
    n_63_total = 0

    for tid, rows in dedup_data.items():
        for lid, blks in rows:
            flat = [a for b in blks for a in b]
            # Count within-block 63.1
            for b in blks:
                for i in range(len(b) - 1):
                    if b[i] == "63" and b[i + 1] == "1":
                        n_63_1_within += 1
            for i, a in enumerate(flat):
                if a == "63":
                    n_63_total += 1
                    L = flat[i - 1] if i > 0 else "^"
                    if i + 1 < len(flat) and flat[i + 1] == "1":
                        R = flat[i + 2] if i + 2 < len(flat) else "$"
                        frames_63_1.add((L, R))
                    else:
                        R = flat[i + 1] if i + 1 < len(flat) else "$"
                        frames_bare_63.add((L, R))
                elif a == "1":
                    if not (i > 0 and flat[i - 1] == "63"):
                        L = flat[i - 1] if i > 0 else "^"
                        R = flat[i + 1] if i + 1 < len(flat) else "$"
                        frames_bare_1.add((L, R))

    # Count total 63->1 across-block
    total_63_1 = 0
    for tid, rows in dedup_data.items():
        for lid, blks in rows:
            flat = [a for b in blks for a in b]
            for i in range(len(flat) - 1):
                if flat[i] == "63" and flat[i + 1] == "1":
                    total_63_1 += 1
    n_63_1_across = total_63_1 - n_63_1_within

    return {
        "n_63_total": n_63_total,
        "n_63_1_total": total_63_1,
        "n_63_1_within_block": n_63_1_within,
        "n_63_1_across_block": n_63_1_across,
        "unique_frames_63_1": len(frames_63_1),
        "shared_LR_with_bare_63": sorted(frames_63_1 & frames_bare_63),
        "shared_LR_with_bare_1": sorted(frames_63_1 & frames_bare_1),
    }


def audit_sign15(all_data):
    """Profiles Sign 15 across DEDUP_10 and extracts the 22-[...] 15-22 chant across A, H, P, Q."""
    by_tab = collections.Counter()
    left_blk = collections.Counter()
    right_blk = collections.Counter()
    standalone = compound = 0
    total_dedup = 0

    for tid in DEDUP_10:
        for lid, blks in all_data[tid]:
            for i, b in enumerate(blks):
                if "15" in b:
                    total_dedup += 1
                    by_tab[tid] += 1
                    if len(b) == 1:
                        standalone += 1
                    else:
                        compound += 1
                    if i > 0:
                        left_blk[".".join(blks[i - 1])] += 1
                    if i + 1 < len(blks):
                        right_blk[".".join(blks[i + 1])] += 1

    # Extract 15-22 windows on A, H, P, Q
    refrain_hits = []
    for tid in ("A", "H", "P", "Q"):
        for lid, blks in all_data[tid]:
            bstrs = [".".join(b) for b in blks]
            for i in range(len(bstrs) - 1):
                if bstrs[i] == "15" and bstrs[i + 1] == "22":
                    ctx_l = "-".join(bstrs[max(0, i - 3):i])
                    ctx_r = "-".join(bstrs[i + 2:min(len(bstrs), i + 5)])
                    refrain_hits.append(f"{tid}:{lid} | {ctx_l} [15-22] {ctx_r}")

    return {
        "dedup10_total": total_dedup,
        "standalone": standalone,
        "compound": compound,
        "by_tablet": dict(by_tab.most_common()),
        "top8_left_blocks": left_blk.most_common(8),
        "top8_right_blocks": right_blk.most_common(8),
        "refrain_15_22_count_AHPQ": len(refrain_hits),
        "refrain_15_22_samples": refrain_hits[:18],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rongopy-zip", default="artifacts/file_generation/ttl=63d/intermediate/rongopy_master.zip")
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()

    all_data = load_tablets(args.rongopy_zip, ALL_13)
    dedup_data = {t: all_data[t] for t in DEDUP_10}
    s_uni, s_bi = load_kaikai_syls(args.rongopy_zip)

    # 1. Davletshin (2022) syllabic permutation test
    dav_res = {}
    for name, smap in (("dav2022_core_5signs", DAV2022_SYLLABIC_CORE), ("dav2022_ext_9signs", DAV2022_SYLLABIC_EXT)):
        tok_pairs = []
        for tid, rows in dedup_data.items():
            for _, blks in rows:
                flat = [a for b in blks for a in b]
                for i in range(len(flat) - 1):
                    if flat[i] in smap and flat[i + 1] in smap:
                        tok_pairs.append((flat[i], flat[i + 1]))
        uniq_pairs = sorted(set(tok_pairs))
        dav_res[name] = {
            "tokens_strat": perm_test_syl(tok_pairs, smap, s_uni, s_bi),
            "unique_strat": perm_test_syl(uniq_pairs, smap, s_uni, s_bi),
        }

    # Check 11.10 and 790/730 corpus occurrences in DEDUP_10
    occ_11_10 = []
    occ_790_730_1 = []
    for tid, rows in dedup_data.items():
        for lid, blks in rows:
            bstrs = [".".join(b) for b in blks]
            for i, bs in enumerate(bstrs):
                if bs == "11.10":
                    occ_11_10.append(f"{tid}:{lid}")
            flat = [a for b in blks for a in b]
            for i in range(len(flat) - 1):
                if flat[i] in ("790", "730") and flat[i + 1] == "1":
                    occ_790_730_1.append(f"{tid}:{lid}:{flat[i]}-1")

    comp_63_1 = audit_63_1_complement(dedup_data)
    s15 = audit_sign15(all_data)

    out = {
        "davletshin_2022_syllabic_tests": dav_res,
        "davletshin_2022_63_1_TOKI_ki": comp_63_1,
        "davletshin_2022_11_10_count": len(occ_11_10),
        "davletshin_2022_11_10_by_tab": dict(collections.Counter(x.split(":")[0] for x in occ_11_10)),
        "davletshin_2022_790_730_plus_1": occ_790_730_1,
        "sign15_audit": s15,
    }
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)

    print("=== 1. DAVLETSHIN (2022) SYLLABIC CROSS-READINGS ON DEDUP_10 ===")
    for name, res in dav_res.items():
        print(f"  [{name}]")
        for k, r in res.items():
            print(
                f"    {k:14s}: n={r['n']:4d}, Fwd={r['fwd_ll']:+.4f} ({r['fwd_hits']} hits) vs "
                f"Bwd={r['bwd_ll']:+.4f} ({r['bwd_hits']} hits), diff={r['diff']:+.4f}, "
                f"p_diff={r['emp_p_diff']:.4f}, p_fwd={r['emp_p_fwd']:.4f}"
            )

    print("\n=== 2. DAVLETSHIN (2022) TOKI-ki (63+1), MEA-a (11.10), pa-ki (790/730+1) ===")
    print(f"  63+1 (TOKI-ki): {comp_63_1}")
    print(f"  11.10 (MEA-a) in DEDUP_10: n={len(occ_11_10)}, by_tab={out['davletshin_2022_11_10_by_tab']}")
    print(f"  790/730 + 1 (pa-ki) in DEDUP_10: n={len(occ_790_730_1)} -> {occ_790_730_1}")

    print("\n=== 3. SIGN 15 (TOP OPTIONAL INSERTION EMPTY <-> 15) AUDIT ===")
    print(f"  DEDUP_10 total={s15['dedup10_total']} (standalone={s15['standalone']}, compound={s15['compound']})")
    print(f"  By tablet: {s15['by_tablet']}")
    print(f"  Top left blocks : {s15['top8_left_blocks']}")
    print(f"  Top right blocks: {s15['top8_right_blocks']}")
    print(f"  [15-22] hits across A/H/P/Q: {s15['refrain_15_22_count_AHPQ']}")
    for line in s15["refrain_15_22_samples"][:12]:
        print("   ", line)


if __name__ == "__main__":
    main()
