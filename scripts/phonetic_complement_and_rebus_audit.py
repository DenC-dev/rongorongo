#!/usr/bin/env python3
"""
phonetic_complement_and_rebus_audit.py
1. Phonetic-Complement vs. Grammatical-Affix Separation (Maya/Egyptian method):
   Computes conditional head entropy H(Head | Suffix) and top-head concentration
   for every frequent Slot-2 GEO attachment across DEDUP_TABS, benchmarked against
   1,000x frequency-matched permutation nulls (shuffling suffix labels across
   blocks while preserving exact head & suffix marginals).
   - High-entropy promiscuous suffixes (Z >= -1) = grammatical affixes / determinatives.
   - Strongly low-entropy head-locked suffixes (Z << -2, emp_p < 0.01) = phonetic
     complement or lexicalized-compound candidates.
2. Iconic Logogram -> Rebus Consistency Test:
   Tests high-confidence iconic heads (700 ika, 400/600 manu, 280/290 moko,
   40/41 mahina/marama, 50/52 rima, 8 raa/hetuu, 200 tangata, 380 ariki,
   71 honu/kahi, 670 toke/kahi, 70/730) to check whether iconic signs sharing a
   Rapa Nui final/initial syllable share significantly more Slot-2 attachments
   than non-rhyming iconic pairs (1,000x permutation null).
"""
import os
import re
import json
import math
import random
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/PHONETIC_COMPLEMENT_AND_REBUS_AUDIT.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed

DEDUP_TABS = [
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "J",
    "L", "M", "N", "O", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"
]

ALLOGRAPH_MAP = {
    "600": "400", "21": "2", "710": "700", "256": "254",
    "431": "430", "49": "48", "81": "8", "64": "6", "290": "280",
    "605": "405", "52": "10", "62": "10"
}

def norm(a: str) -> str:
    return ALLOGRAPH_MAP.get(a, a)

def is_fig(a: str) -> bool:
    return a.isdigit() and int(a) >= 200

def entropy(counter):
    tot = sum(counter.values())
    if tot == 0:
        return 0.0
    return -sum((c / tot) * math.log2(c / tot) for c in counter.values() if c > 0)

def load_dedup_pairs():
    """Extract all (head, suffix) pairs from multi-atom blocks on DEDUP_TABS."""
    pairs_all = []
    pairs_fig = []
    for tab in DEDUP_TABS:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        lines = parse_ceipp_file_fixed(fp)
        for l in lines:
            for blk in l["blocks"]:
                atoms = [norm(a) for a in blk.split(".") if a and a != "0"]
                if len(atoms) >= 2:
                    h = atoms[0]
                    for s in atoms[1:]:
                        pairs_all.append((h, s))
                        if is_fig(h) and not is_fig(s):
                            pairs_fig.append((h, s))
    return pairs_all, pairs_fig

def run_complement_vs_affix(pairs, label, n_perm=1000, min_count=15):
    rng = random.Random(42)
    suf_counts = collections.Counter(s for _, s in pairs)
    targets = [s for s, c in suf_counts.most_common() if c >= min_count and not is_fig(s)]

    obs_H = {}
    obs_top = {}
    obs_heads = {}
    for s in targets:
        hc = collections.Counter(h for h, sf in pairs if sf == s)
        obs_H[s] = entropy(hc)
        top_h, top_c = hc.most_common(1)[0]
        obs_top[s] = (top_h, top_c, len(hc), suf_counts[s])
        obs_heads[s] = hc.most_common(5)

    # Frequency-matched permutation null: shuffle suffix column across all pairs
    heads_col = [h for h, _ in pairs]
    sufs_col = [s for _, s in pairs]
    null_H = {s: [] for s in targets}
    target_set = set(targets)

    for _ in range(n_perm):
        rng.shuffle(sufs_col)
        by_s = {s: collections.Counter() for s in targets}
        for h, s in zip(heads_col, sufs_col):
            if s in target_set:
                by_s[s][h] += 1
        for s in targets:
            null_H[s].append(entropy(by_s[s]))

    results = []
    for s in targets:
        nh = null_H[s]
        mu = sum(nh) / len(nh)
        sd = math.sqrt(sum((x - mu) ** 2 for x in nh) / len(nh)) or 1e-9
        z = (obs_H[s] - mu) / sd
        # one-sided p for LOWER entropy (more head-locked / complement-like)
        p_low = (sum(1 for x in nh if x <= obs_H[s]) + 1) / (n_perm + 1)
        p_high = (sum(1 for x in nh if x >= obs_H[s]) + 1) / (n_perm + 1)
        top_h, top_c, n_uniq, tot = obs_top[s]
        if z <= -2.5 and p_low < 0.01:
            cls = "LOCKED_COMPLEMENT_OR_COMPOUND"
        elif z >= 1.5 and p_high < 0.05:
            cls = "PROMISCUOUS_GRAMMATICAL_AFFIX"
        else:
            cls = "INTERMEDIATE_OR_GENERAL"
        results.append({
            "suffix": s,
            "count": tot,
            "unique_heads": n_uniq,
            "obs_H": round(obs_H[s], 4),
            "null_H_mean": round(mu, 4),
            "null_H_sd": round(sd, 4),
            "z_score": round(z, 2),
            "emp_p_low": round(p_low, 4),
            "emp_p_high": round(p_high, 4),
            "top_head": top_h,
            "top_head_share": round(top_c / tot, 3),
            "top5_heads": obs_heads[s],
            "classification": cls,
        })
    results.sort(key=lambda x: x["z_score"])
    print(f"\n=== PHONETIC-COMPLEMENT VS AFFIX ({label}, N={len(pairs)}, {len(targets)} GEO suffixes) ===")
    for r in results:
        print(f"  .{r['suffix']:>3s} (n={r['count']:>4d}, uniqH={r['unique_heads']:>3d}): "
              f"H={r['obs_H']:.3f} vs null={r['null_H_mean']:.3f} (Z={r['z_score']:+6.2f}, p_low={r['emp_p_low']:.4f}) "
              f"top={r['top_head']}({r['top_head_share']*100:.1f}%) [{r['classification']}]")
    return results

def run_iconic_rebus_test(pairs_all, n_perm=1000):
    """
    Test whether iconic signs with hypothesized Rapa Nui readings sharing a final
    syllable (e.g., 700 ika / 200 tangata -> -a? or final CV) share more Slot-2
    attachments than non-sharing iconic signs.
    """
    # Standard literature iconic readings (Barthel 1958, Guy, Horley, Davletshin, Wieczorek)
    ICONIC = {
        "700": ("ika", "i", "ka"),       # fish
        "400": ("manu", "ma", "nu"),     # bird (400=600)
        "280": ("moko", "mo", "ko"),     # lizard (280=290)
        "40":  ("mahina", "ma", "na"),   # moon crescent
        "41":  ("marama", "ma", "ma"),   # moon crescent variant
        "50":  ("rima", "ri", "ma"),     # hand
        "8":   ("raa", "ra", "a"),       # sun / star
        "200": ("tangata", "ta", "ta"),  # person / man
        "380": ("ariki", "a", "ki"),     # seated figure w/ staff
        "71":  ("honu", "ho", "nu"),     # turtle / sea creature
        "670": ("kahi", "ka", "hi"),     # tuna / fish variant
    }
    # Build suffix probability vector for each iconic head
    head_sufs = {}
    all_sufs = set()
    for h in ICONIC:
        c = collections.Counter(s for hd, s in pairs_all if hd == h)
        head_sufs[h] = c
        all_sufs.update(c.keys())

    def cosine(c1, c2):
        if not c1 or not c2:
            return 0.0
        dot = sum(c1[k] * c2[k] for k in c1 if k in c2)
        n1 = math.sqrt(sum(v * v for v in c1.values()))
        n2 = math.sqrt(sum(v * v for v in c2.values()))
        return dot / (n1 * n2) if n1 and n2 else 0.0

    active = [h for h in ICONIC if sum(head_sufs[h].values()) >= 5]
    # Pairs sharing final CV syllable or initial CV syllable
    final_match_sims, final_diff_sims = [], []
    init_match_sims, init_diff_sims = [], []
    pair_details = []
    for i in range(len(active)):
        for j in range(i + 1, len(active)):
            h1, h2 = active[i], active[j]
            sim = cosine(head_sufs[h1], head_sufs[h2])
            w1, i1, f1 = ICONIC[h1]
            w2, i2, f2 = ICONIC[h2]
            if f1 == f2:
                final_match_sims.append(sim)
            else:
                final_diff_sims.append(sim)
            if i1 == i2:
                init_match_sims.append(sim)
            else:
                init_diff_sims.append(sim)
            pair_details.append({
                "pair": f"{h1}({w1})-{h2}({w2})",
                "cosine": round(sim, 4),
                "same_init": i1 == i2,
                "same_final": f1 == f2,
                "top_shared": sorted(
                    [(k, head_sufs[h1][k], head_sufs[h2][k]) for k in head_sufs[h1] if k in head_sufs[h2]],
                    key=lambda x: -(x[1] + x[2])
                )[:3]
            })

    obs_final_diff = (sum(final_match_sims)/len(final_match_sims) if final_match_sims else 0) - (sum(final_diff_sims)/len(final_diff_sims) if final_diff_sims else 0)
    obs_init_diff = (sum(init_match_sims)/len(init_match_sims) if init_match_sims else 0) - (sum(init_diff_sims)/len(init_diff_sims) if init_diff_sims else 0)

    # Permutation null: permute iconic word labels across active heads
    rng = random.Random(123)
    labels = [ICONIC[h] for h in active]
    null_final, null_init = [], []
    for _ in range(n_perm):
        perm = labels[:]
        rng.shuffle(perm)
        fm, fd, im, idf = [], [], [], []
        for i in range(len(active)):
            for j in range(i + 1, len(active)):
                sim = cosine(head_sufs[active[i]], head_sufs[active[j]])
                if perm[i][2] == perm[j][2]: fm.append(sim)
                else: fd.append(sim)
                if perm[i][1] == perm[j][1]: im.append(sim)
                else: idf.append(sim)
        null_final.append((sum(fm)/len(fm) if fm else 0) - (sum(fd)/len(fd) if fd else 0))
        null_init.append((sum(im)/len(im) if im else 0) - (sum(idf)/len(idf) if idf else 0))

    p_final = (sum(1 for x in null_final if x >= obs_final_diff) + 1) / (n_perm + 1)
    p_init = (sum(1 for x in null_init if x >= obs_init_diff) + 1) / (n_perm + 1)

    print(f"\n=== ICONIC LOGOGRAM -> REBUS SLOT-2 CONSISTENCY ({len(active)} active iconic heads) ===")
    print(f"  Same final-CV pairs (n={len(final_match_sims)}): mean_cos={sum(final_match_sims)/max(1,len(final_match_sims)):.4f} vs diff={sum(final_diff_sims)/max(1,len(final_diff_sims)):.4f} (Δ={obs_final_diff:+.4f}, emp_p={p_final:.4f})")
    print(f"  Same init-CV pairs  (n={len(init_match_sims)}): mean_cos={sum(init_match_sims)/max(1,len(init_match_sims)):.4f} vs diff={sum(init_diff_sims)/max(1,len(init_diff_sims)):.4f} (Δ={obs_init_diff:+.4f}, emp_p={p_init:.4f})")
    pair_details.sort(key=lambda x: -x["cosine"])
    print("  Top 8 most suffix-similar iconic pairs:")
    for pd in pair_details[:8]:
        print(f"    {pd['pair']:28s}: cos={pd['cosine']:.3f} init={pd['same_init']} final={pd['same_final']} shared={pd['top_shared']}")

    return {
        "active_iconic_heads": {h: {"word": ICONIC[h][0], "n_suffixed": sum(head_sufs[h].values()), "top5_sufs": head_sufs[h].most_common(5)} for h in active},
        "final_cv_test": {"n_match": len(final_match_sims), "delta_cos": round(obs_final_diff, 4), "emp_p": round(p_final, 4)},
        "init_cv_test": {"n_match": len(init_match_sims), "delta_cos": round(obs_init_diff, 4), "emp_p": round(p_init, 4)},
        "top_pairs": pair_details[:15],
    }

def main():
    pairs_all, pairs_fig = load_dedup_pairs()
    res_all = run_complement_vs_affix(pairs_all, "ALL_HEADS_DEDUP", n_perm=1000, min_count=20)
    res_fig = run_complement_vs_affix(pairs_fig, "FIG_HEADS_ONLY_DEDUP", n_perm=1000, min_count=15)
    res_rebus = run_iconic_rebus_test(pairs_all, n_perm=1000)

    os.makedirs(os.path.dirname(OUT_JSON) or ".", exist_ok=True)
    out = {
        "all_heads_complement_vs_affix": res_all,
        "fig_heads_complement_vs_affix": res_fig,
        "iconic_rebus_consistency": res_rebus,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved -> {OUT_JSON}")

if __name__ == "__main__":
    main()
