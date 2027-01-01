#!/usr/bin/env python3
"""
exhaustive_decipherment_battery.py
Runs the complete battery of remaining falsification-first decipherment tests:
  1. Joint (1, 6=64, 4, 2, 3, 7) phonetic-lexicon solver + optimization-matched 1,000x null
  2. Full 20-block alignment of the canonical opening invocation (9-755-50) across C, E, H, P, R, S
  3. Connected-component allograph reduction & true core sign inventory across all 26 CEIPP objects
  4. Block-length (atoms/block) vs. Rapa Nui word-length (syllables/word) structural match test
"""
import os
import re
import json
import random
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/EXHAUSTIVE_DECIPHERMENT_BATTERY.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed, parse_dictionary, syllabify_rapanui

DEDUP_TABS = {"A", "B", "C", "D", "E", "F", "G", "H", "I", "L", "M", "N", "O", "R", "S", "T", "U", "V", "X"}

def main():
    corpus = {}
    for fn in sorted(os.listdir(CEIPP_DIR)):
        if fn.endswith(".html"):
            tab = fn.split("_")[0]
            corpus[tab] = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, fn))

    lex = parse_dictionary()
    ab_dict = collections.defaultdict(list)
    aa_dict = collections.defaultdict(list)
    abab_dict = collections.defaultdict(list)
    dict_word_lens = collections.Counter()
    for hw, defn in lex:
        w = re.split(r'[,;/\s]', hw)[0].strip()
        sy = syllabify_rapanui(w)
        if sy:
            dict_word_lens[len(sy)] += 1
        if len(sy) == 2:
            ab_dict[(sy[0], sy[1])].append((hw, defn[:55]))
            if sy[0] == sy[1]:
                aa_dict[sy[0]].append((hw, defn[:55]))
        elif len(sy) == 4 and sy[0] == sy[2] and sy[1] == sy[3] and sy[0] != sy[1]:
            abab_dict[(sy[0], sy[1])].append((hw, defn[:55]))

    # =========================================================================
    # TEST 1: JOINT (1, 6=64, 4, 2, 3) PHONETIC TEST + 1,000x PERMUTATION NULL
    # =========================================================================
    print("=== TEST 1: JOINT (1, 6=64, 4, 2, 3) PHONETIC TEST + 1,000x NULL ===")
    # Map 64 -> 6, 21 -> 2
    def norm5(s):
        if s == "64": return "6"
        if s == "21": return "2"
        return s

    cluster5 = {"1", "6", "4", "2", "3"}
    # Anchor constraints used to filter valid 5-tuples:
    #   (1) 1-1 in aa_dict (7 = 1-1)
    #   (2) (1, 6) in abab_dict (1-6-1-6)
    #   (3) (6, 1) in abab_dict (6-1-6-1)
    #   (4) (4, 6) in ab_dict (4-64 81x!)
    #   (5) (4, 2) in abab_dict (4-2-4-2)
    #   (6) (4, 3) in abab_dict (4-3-4-3)
    anchor5 = {("1", "1"), ("1", "6"), ("6", "1"), ("4", "6"), ("4", "2"), ("4", "3")}

    bg5 = collections.Counter()
    for tab in DEDUP_TABS:
        for l in corpus.get(tab, []):
            at = [norm5(a) for a in l["atoms"]]
            for i in range(len(at) - 1):
                if at[i] in cluster5 and at[i+1] in cluster5:
                    bg5[(at[i], at[i+1])] += 1

    # Top OOS bigrams among {1, 6, 4, 2, 3} (excluding the 6 anchor pairs)
    oos5 = {bg: c for bg, c in bg5.items() if bg not in anchor5 and c >= 5}
    print(f"OOS bigrams (freq >= 5 in DEDUP) among {{1,6=64,4,2,3}}: {len(oos5)} types, {sum(oos5.values())} tokens")
    print("  ", sorted(oos5.items(), key=lambda x: -x[1]))

    # Enumerate ALL valid 5-tuples (s1, s6, s4, s2, s3) with distinct syllables (no collapsing all signs to 'e'!)
    by_s2_ab = collections.defaultdict(set)
    for a, b in ab_dict:
        by_s2_ab[b].add(a)
    by_s1_abab = collections.defaultdict(set)
    for a, b in abab_dict:
        by_s1_abab[a].add(b)

    valid_5 = []
    for (s1, s6) in sorted(abab_dict):
        if s1 not in aa_dict or (s6, s1) not in abab_dict:
            continue
        for s4 in sorted(by_s2_ab[s6]):
            if s4 in (s1, s6):
                continue
            c23 = [x for x in sorted(by_s1_abab[s4]) if x not in (s1, s6, s4)]
            for s2 in c23:
                for s3 in c23:
                    if s2 == s3:
                        continue
                    m = {"1": s1, "6": s6, "4": s4, "2": s2, "3": s3}
                    types_hit = sum(1 for (x, y) in oos5 if (m[x], m[y]) in ab_dict)
                    toks_hit = sum(c for (x, y), c in oos5.items() if (m[x], m[y]) in ab_dict)
                    valid_5.append((types_hit, toks_hit, m))

    valid_5.sort(key=lambda x: (-x[0], -x[1]))
    print(f"Total distinct-syllable valid 5-tuples satisfying all 6 anchors: {len(valid_5)}")
    for th, tk, m in valid_5[:8]:
        hits = [f"{x}-{y}={ab_dict[(m[x],m[y])][0][0]}({c})" for (x,y), c in sorted(oos5.items(), key=lambda z: -z[1]) if (m[x],m[y]) in ab_dict]
        print(f"  OOS={th}/{len(oos5)} ({tk}/{sum(oos5.values())} toks) | map={m} | top hits: {', '.join(hits[:5])}")

    # Optimization-matched 1,000x permutation null: sample len(oos5) random pairs from all non-anchor pairs of cluster5
    all_non_anchor5 = [(x, y) for x in cluster5 for y in cluster5 if (x, y) not in anchor5]
    rng = random.Random(42)
    sample_maps = valid_5 if len(valid_5) <= 400 else rng.sample(valid_5, 400)
    real_mean5 = sum(sum(1 for (x, y) in oos5 if (m[x], m[y]) in ab_dict) for _, _, m in sample_maps) / max(1, len(sample_maps))
    real_max5 = max((sum(1 for (x, y) in oos5 if (m[x], m[y]) in ab_dict) for _, _, m in sample_maps), default=0)
    null_m5, null_x5 = [], []
    for _ in range(1000):
        fake = rng.sample(all_non_anchor5, len(oos5))
        sc = [sum(1 for (x, y) in fake if (m[x], m[y]) in ab_dict) for _, _, m in sample_maps]
        null_m5.append(sum(sc)/len(sc))
        null_x5.append(max(sc))
    p_m5 = sum(1 for v in null_m5 if v >= real_mean5) / 1000.0
    p_x5 = sum(1 for v in null_x5 if v >= real_max5) / 1000.0
    print(f"Optimization-matched 1,000x null (distinct syllables, {len(sample_maps)} maps):")
    print(f"  Real mean={real_mean5:.3f} vs Null mean={sum(null_m5)/1000:.3f} (emp_p={p_m5:.4f})")
    print(f"  Real max ={real_max5} vs Null max mean={sum(null_x5)/1000:.2f} (emp_p={p_x5:.4f})")

    # =========================================================================
    # TEST 2: FULL OPENING-INVOCATION ALIGNMENT (9-755-50 across C, E, H, P, R, S)
    # =========================================================================
    print("\n=== TEST 2: FULL OPENING-INVOCATION ALIGNMENT (20 BLOCKS FROM 9-755-50) ===")
    opening_alignments = []
    for tab in ("C", "H", "P", "E", "R", "S"):
        for l in corpus[tab]:
            at = l["atoms"]
            for i in range(len(at) - 2):
                if at[i:i+3] == ["9", "755", "50"]:
                    pre = "-".join(at[max(0, i-3):i])
                    seq = "-".join(at[i:min(len(at), i+22)])
                    opening_alignments.append({"tab": tab, "line": l["line_id"], "pre": pre, "seq": seq})
                    print(f"  [{tab} {l['line_id']:4s}] {pre:>10s} | {seq}")

    # =========================================================================
    # TEST 3: ALLOGRAPH CONNECTED COMPONENTS & REDUCED CORE INVENTORY (26 OBJECTS)
    # =========================================================================
    print("\n=== TEST 3: ALLOGRAPH REDUCTION & EFFECTIVE SIGN INVENTORY (26 OBJECTS) ===")
    # Verified multi-frame (>=2) 4-anchor pairs + pan-island formula pairs (6-64, 605-405)
    sub_p = "results/CEIPP_26_SUBSTITUTIONS.json"
    subs = json.load(open(sub_p))
    edges = [("6", "64"), ("605", "405")]
    for item in subs.get("atom_1_1_top", []):
        if item["frames"] >= 2:
            edges.append((item["pair"][0], item["pair"][1]))

    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            # Canonical = smaller numeric ID
            if int(ra) < int(rb): parent[rb] = ra
            else: parent[ra] = rb
    for a, b in edges:
        union(a, b)

    comps = collections.defaultdict(list)
    for k in list(parent):
        comps[find(k)].append(k)
    print(f"Verified multi-frame allograph classes ({len(comps)} classes collapsing {sum(len(v)-1 for v in comps.values())} signs):")
    for rep, members in sorted(comps.items(), key=lambda x: int(x[0])):
        print(f"  Class {rep}: {{{', '.join(sorted(members, key=int))}}}")

    raw_cnt = collections.Counter()
    red_cnt = collections.Counter()
    for tab in corpus:
        for l in corpus[tab]:
            for a in l["atoms"]:
                raw_cnt[a] += 1
                red_cnt[find(a) if a in parent else a] += 1

    def coverage_n(counter, thresh):
        tot = sum(counter.values())
        acc = 0
        for idx, (_, c) in enumerate(counter.most_common(), 1):
            acc += c
            if acc / tot >= thresh:
                return idx
        return len(counter)

    print(f"Raw 26-object inventory:     {len(raw_cnt)} distinct signs | 80% cov={coverage_n(raw_cnt,0.80)} | 90% cov={coverage_n(raw_cnt,0.90)} | 95% cov={coverage_n(raw_cnt,0.95)}")
    print(f"Allograph-reduced inventory: {len(red_cnt)} distinct signs | 80% cov={coverage_n(red_cnt,0.80)} | 90% cov={coverage_n(red_cnt,0.90)} | 95% cov={coverage_n(red_cnt,0.95)}")

    # =========================================================================
    # TEST 4: BLOCK LENGTH (ATOMS/BLOCK) vs. RAPA NUI WORD LENGTH (SYLLABLES/WORD)
    # =========================================================================
    print("\n=== TEST 4: RONGORONGO BLOCK LENGTH vs. RAPA NUI WORD SYLLABLE LENGTH ===")
    block_lens = collections.Counter()
    for tab in DEDUP_TABS:
        for l in corpus.get(tab, []):
            for b in l["blocks"]:
                block_lens[len(b.split("."))] += 1
    tot_bl = sum(block_lens.values())
    mean_bl = sum(k*v for k, v in block_lens.items()) / tot_bl

    chants_p = os.path.join(SOURCES, "lab_unzipped/rongorongo-lab-main/data/rapanui_chants.txt")
    chant_wlens = collections.Counter()
    with open(chants_p, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.strip().startswith("#"): continue
            for w in re.findall(r"[A-Za-zāēīōū'’]+", line.lower()):
                sy = syllabify_rapanui(w)
                if sy:
                    chant_wlens[len(sy)] += 1
    tot_cw = sum(chant_wlens.values())
    mean_cw = sum(k*v for k, v in chant_wlens.items()) / tot_cw
    tot_dw = sum(dict_word_lens.values())
    mean_dw = sum(k*v for k, v in dict_word_lens.items()) / tot_dw

    print(f"Rongorongo DEDUP blocks (n={tot_bl}): mean={mean_bl:.2f} atoms/block | " +
          ", ".join(f"{k}:{100*block_lens[k]/tot_bl:.1f}%" for k in sorted(block_lens)[:5]))
    print(f"Rapa Nui Chants words   (n={tot_cw}): mean={mean_cw:.2f} sylls/word  | " +
          ", ".join(f"{k}:{100*chant_wlens[k]/tot_cw:.1f}%" for k in sorted(chant_wlens)[:5]))
    print(f"Rapa Nui Dict headwords (n={tot_dw}): mean={mean_dw:.2f} sylls/word  | " +
          ", ".join(f"{k}:{100*dict_word_lens[k]/tot_dw:.1f}%" for k in sorted(dict_word_lens)[:5]))

    out = {
        "test1_cluster5": {
            "valid_tuples": len(valid_5),
            "top_best": valid_5[0] if valid_5 else None,
            "real_mean": round(real_mean5, 3), "null_mean": round(sum(null_m5)/1000, 3), "p_mean": p_m5,
            "real_max": real_max5, "null_max_mean": round(sum(null_x5)/1000, 2), "p_max": p_x5,
        },
        "test2_openings": opening_alignments,
        "test3_inventory": {
            "raw_signs": len(raw_cnt), "reduced_signs": len(red_cnt),
            "reduced_80pct": coverage_n(red_cnt, 0.80), "reduced_90pct": coverage_n(red_cnt, 0.90), "reduced_95pct": coverage_n(red_cnt, 0.95),
            "classes": {k: sorted(v, key=int) for k, v in comps.items()},
        },
        "test4_lengths": {
            "rr_mean_atoms_per_block": round(mean_bl, 2),
            "rn_chants_mean_sylls_per_word": round(mean_cw, 2),
            "rn_dict_mean_sylls_per_word": round(mean_dw, 2),
        }
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved {OUT_JSON}")

if __name__ == "__main__":
    main()
