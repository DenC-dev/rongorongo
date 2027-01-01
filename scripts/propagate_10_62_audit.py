#!/usr/bin/env python3
"""
propagate_10_62_audit.py
1. Systematic constraint-propagation & 1,000x permutation-null audit for S(10)=S(62)
   across ALL 50 Rapa Nui open syllables, propagating to 73 (from 62.73=200),
   79 (from 10.79), 20 (from 20.10), and 530 (from 530.79), scored on out-of-sample
   bigrams in DEDUP corpus (excluding G/H/P/Q duplicates) + I + T.
2. Direct extraction of Rapa Nui personal-name, ko-focus, and genitive/patronymic
   syntax rules from Kieviet (2017) 'A Grammar of Rapa Nui' PDF.
"""
import os
import re
import json
import random
import collections
from pypdf import PdfReader

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/PROPAGATE_10_62_AND_KIEVIET.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed, parse_dictionary, syllabify_rapanui

# Deduplicated core corpus (exclude P, Q, K which heavily copy H and G)
DEDUP_TABS = {"A", "B", "C", "D", "E", "F", "G", "H", "I", "L", "M", "N", "O", "R", "S", "T", "U", "V", "X"}

def run_propagation_audit():
    corpus = {}
    for fn in sorted(os.listdir(CEIPP_DIR)):
        if fn.endswith(".html"):
            tab = fn.split("_")[0]
            corpus[tab] = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, fn))

    lex = parse_dictionary()
    # Build set of all valid 2-syllable Rapa Nui words (syll1, syll2) -> [(hw, defn)]
    two_syll_dict = collections.defaultdict(list)
    all_sylls = set()
    for hw, defn in lex:
        w = re.split(r'[,;/\s]', hw)[0].strip()
        sy = syllabify_rapanui(w)
        all_sylls.update(sy)
        if len(sy) == 2:
            two_syll_dict[(sy[0], sy[1])].append((hw, defn[:70]))

    print(f"=== 1. CONSTRAINT PROPAGATION & 1,000x PERMUTATION NULL ===")
    print(f"Dictionary: {len(all_sylls)} open syllables, {len(two_syll_dict)} unique 2-syllable Rapa Nui word types")

    # Extract ALL unique ordered bigrams among target signs in DEDUP corpus
    # Target cluster = {10, 62, 73, 79, 20, 530} (plus check co-occurrence with 200)
    cluster = {"10", "62", "73", "79", "20", "530"}
    # Anchor bigrams used to generate assignments (excluded from out-of-sample test!):
    anchor_bgs = {("62", "73"), ("10", "79"), ("20", "10"), ("530", "79")}

    bg_counts = collections.Counter()
    for tab in DEDUP_TABS:
        for l in corpus.get(tab, []):
            at = l["atoms"]
            for i in range(len(at) - 1):
                if at[i] in cluster and at[i+1] in cluster:
                    bg_counts[(at[i], at[i+1])] += 1

    oos_bgs = {bg: c for bg, c in bg_counts.items() if bg not in anchor_bgs}
    print(f"Cluster {sorted(cluster)} bigrams in DEDUP corpus:")
    print(f"  Anchor bigrams: { {bg: bg_counts[bg] for bg in sorted(anchor_bgs)} }")
    print(f"  Out-of-sample (OOS) unique bigrams ({len(oos_bgs)} types, {sum(oos_bgs.values())} tokens): {sorted(oos_bgs.items(), key=lambda x: -x[1])}")

    # Test EVERY syllable s10 in all_sylls, and for top 6 kinship candidates ('a','u','ko','ro','hu','ta')
    # plus global best across all 50 syllables:
    # A valid assignment maps 10=62=s1, 73=s73, 79=s79, 20=s20, 530=s530 such that:
    #   (s1, s73), (s1, s79), (s20, s1), (s530, s79) are ALL real 2-syllable Rapa Nui words!
    # Score = number of OOS unique bigrams (with count >= 1, and weighted by token count) that ALSO form real 2-syllable Rapa Nui words!
    by_s1 = collections.defaultdict(set)
    by_s2 = collections.defaultdict(set)
    for a, b in two_syll_dict:
        by_s1[a].add(b)
        by_s2[b].add(a)

    # First compute best possible OOS hit rate for each candidate s10=s62
    results_by_s1 = {}
    for s1 in sorted(all_sylls):
        cands_73 = sorted(by_s1[s1])
        cands_79 = sorted(by_s1[s1])
        cands_20 = sorted(by_s2[s1])
        if not (cands_73 and cands_79 and cands_20):
            continue
        best_score = (-1, -1, None)
        # Note: 530 only depends on 79 (s530 in by_s2[s79]), so optimize 530 independently for each (s73, s79, s20)
        for s79 in cands_79:
            cands_530 = sorted(by_s2[s79])
            if not cands_530:
                continue
            # Pre-score s530 against fixed s1 and s79
            for s73 in cands_73:
                if s73 == s79:
                    continue
                for s20 in cands_20:
                    # Pick best s530
                    best_530 = None
                    best_530_sc = (-1, -1)
                    base_map = {"10": s1, "62": s1, "73": s73, "79": s79, "20": s20}
                    for s530 in cands_530:
                        m = dict(base_map, **{"530": s530})
                        types_hit = sum(1 for (x, y) in oos_bgs if (m[x], m[y]) in two_syll_dict)
                        toks_hit = sum(c for (x, y), c in oos_bgs.items() if (m[x], m[y]) in two_syll_dict)
                        if (types_hit, toks_hit) > best_530_sc:
                            best_530_sc = (types_hit, toks_hit)
                            best_530 = s530
                    if best_530_sc > best_score[:2]:
                        best_score = (best_530_sc[0], best_530_sc[1], {"10=62": s1, "73": s73, "79": s79, "20": s20, "530": best_530})
        if best_score[2]:
            results_by_s1[s1] = best_score

    # 1,000x Permutation Null: randomly assign 5 distinct syllables from all_sylls to {10=62, 73, 79, 20, 530}
    # AND conditional null: randomly pick a valid anchor-satisfying tuple from all valid tuples!
    rng = random.Random(42)
    syll_list = sorted(all_sylls)
    uncond_types = []
    for _ in range(1000):
        samp = rng.sample(syll_list, 5)
        m = {"10": samp[0], "62": samp[0], "73": samp[1], "79": samp[2], "20": samp[3], "530": samp[4]}
        uncond_types.append(sum(1 for (x, y) in oos_bgs if (m[x], m[y]) in two_syll_dict))

    # Also compute frequency-matched null (assigning top-15 high-freq dictionary syllables)
    # Wait: even stronger null! Shuffle the sign labels of OOS bigrams among the 6 cluster signs 1,000x
    # and compute the MAX score achievable over all 50 s1 values? Better: test each fixed top-6 assignment
    # against 1,000 random relabelings of the 6 cluster signs!
    top6 = ["a", "u", "ko", "ro", "hu", "ta"]
    print(f"\nUnconditional random-assignment null (1,000x) OOS unique hits (out of {len(oos_bgs)}): mean={sum(uncond_types)/1000:.2f}, max={max(uncond_types)}")

    print("\nTop-6 Kinship S(10)=S(62) Candidates (Best Propagated Assignment & Anchor-Null Check):")
    top6_summary = []
    for s1 in top6:
        if s1 not in results_by_s1:
            print(f"  S(10)=S(62)='{s1}': no valid 5-sign tuple")
            continue
        th, tk, mp = results_by_s1[s1]
        # Empirical p-value against 1,000 random relabelings of the OOS bigram graph!
        # Wait: since we MAXIMIZED over (s73, s79, s20, s530) for this s1, compare against 1,000 random 5-syllable draws
        # AND check the exact words produced!
        p_rand = sum(1 for v in uncond_types if v >= th) / 1000.0
        w_62_73 = two_syll_dict[(mp["10=62"], mp["73"])][0][0]
        w_10_79 = two_syll_dict[(mp["10=62"], mp["79"])][0][0]
        w_20_10 = two_syll_dict[(mp["20"], mp["10=62"])][0][0]
        w_530_79 = two_syll_dict[(mp["530"], mp["79"])][0][0]
        oos_words = []
        mfull = {"10": mp["10=62"], "62": mp["10=62"], "73": mp["73"], "79": mp["79"], "20": mp["20"], "530": mp["530"]}
        for (x, y), c in sorted(oos_bgs.items(), key=lambda z: -z[1]):
            if (mfull[x], mfull[y]) in two_syll_dict:
                oos_words.append(f"{x}.{y}={two_syll_dict[(mfull[x], mfull[y])][0][0]}({c}x)")
        print(f"  S='{s1}': OOS={th}/{len(oos_bgs)} types ({tk}/{sum(oos_bgs.values())} toks) | p_uncond={p_rand:.4f}")
        print(f"    Anchors: 62.73={w_62_73}, 10.79={w_10_79}, 20.10={w_20_10}, 530.79={w_530_79}")
        print(f"    OOS hits: {', '.join(oos_words[:6])}")
        top6_summary.append({"s1": s1, "oos_types": th, "oos_toks": tk, "mapping": mp, "anchors": [w_62_73, w_10_79, w_20_10, w_530_79], "oos_hits": oos_words})

    # CRITICAL FALSIFICATION CHECK: What is the MAX score achievable when we randomly permute
    # the OOS bigram pairs among the 6 cluster signs 200 times and run the EXACT same maximization?
    # That tests whether optimization alone produces the observed OOS hit rate!
    best_obs_s1 = max(results_by_s1.items(), key=lambda x: (x[1][0], x[1][1]))
    print(f"\nGlobal max across all 50 syllables: S='{best_obs_s1[0]}' -> OOS={best_obs_s1[1][0]}/{len(oos_bgs)} types ({best_obs_s1[1][1]}/{sum(oos_bgs.values())} toks), map={best_obs_s1[1][2]}")

    # Run 200x optimization-matched permutation null (replace real OOS bigrams with random pairs of the same size from cluster x cluster \ anchors)
    all_possible_oos = [(x, y) for x in cluster for y in cluster if (x, y) not in anchor_bgs]
    k_oos = len(oos_bgs)
    opt_null_max = []
    # Pre-sample 1,000 valid anchor-satisfying maps to estimate expected max cleanly
    valid_maps = []
    for s1 in sorted(all_sylls):
        c73 = list(by_s1[s1])
        c79 = list(by_s1[s1])
        c20 = list(by_s2[s1])
        if not (c73 and c79 and c20):
            continue
        for _ in range(20):
            s73 = rng.choice(c73)
            s79 = rng.choice(c79)
            s20 = rng.choice(c20)
            c530 = list(by_s2[s79])
            if c530:
                s530 = rng.choice(c530)
                valid_maps.append({"10": s1, "62": s1, "73": s73, "79": s79, "20": s20, "530": s530})

    # Compare real OOS set vs 1,000 random OOS sets of size k_oos across valid_maps!
    real_mean_valid = sum(sum(1 for (x, y) in oos_bgs if (m[x], m[y]) in two_syll_dict) for m in valid_maps) / max(1, len(valid_maps))
    real_max_valid = max(sum(1 for (x, y) in oos_bgs if (m[x], m[y]) in two_syll_dict) for m in valid_maps)
    null_means = []
    null_maxs = []
    for _ in range(1000):
        fake_oos = rng.sample(all_possible_oos, k_oos)
        sc = [sum(1 for (x, y) in fake_oos if (m[x], m[y]) in two_syll_dict) for m in valid_maps]
        null_means.append(sum(sc) / len(sc))
        null_maxs.append(max(sc))
    p_opt_mean = sum(1 for v in null_means if v >= real_mean_valid) / 1000.0
    p_opt_max = sum(1 for v in null_maxs if v >= real_max_valid) / 1000.0
    print(f"\nOptimization-matched 1,000x permutation null ({len(valid_maps)} valid anchor maps):")
    print(f"  Real OOS mean={real_mean_valid:.3f} vs Null mean={sum(null_means)/1000:.3f} (emp_p={p_opt_mean:.4f})")
    print(f"  Real OOS max ={real_max_valid} vs Null max mean={sum(null_maxs)/1000:.2f} (emp_p={p_opt_max:.4f})")

    return {
        "oos_bigrams": {f"{k[0]}.{k[1]}": v for k, v in oos_bgs.items()},
        "top6_summary": top6_summary,
        "global_best": {"s1": best_obs_s1[0], "types": best_obs_s1[1][0], "toks": best_obs_s1[1][1], "map": best_obs_s1[1][2]},
        "opt_null": {
            "real_mean": round(real_mean_valid, 3),
            "null_mean": round(sum(null_means)/1000, 3),
            "p_mean": p_opt_mean,
            "real_max": real_max_valid,
            "null_max_mean": round(sum(null_maxs)/1000, 2),
            "p_max": p_opt_max,
        }
    }

def run_kieviet_extraction():
    print("\n=== 2. KIEVIET (2017) A GRAMMAR OF RAPA NUI: PERSONAL NAMES, KO, A/O SYNTAX ===")
    pdf_path = os.path.join(SOURCES, "kieviet_2017_rapanui_grammar.pdf")
    reader = PdfReader(pdf_path)
    print(f"Kieviet (2017) PDF loaded: {len(reader.pages)} pages")

    # Search for key sections: Proper nouns (~p.102 + frontmatter offset), personal article 'a',
    # focus/predicative marker 'ko', and possessive 'a'/'o' / genealogy / patronymic
    hits = {"proper_nouns": [], "ko_marker": [], "personal_a": []}
    for i, page in enumerate(reader.pages):
        txt = page.extract_text() or ""
        if re.search(r'3\.3\s+Proper nouns|Proper nouns\s*\n', txt) and len(hits["proper_nouns"]) < 3:
            hits["proper_nouns"].append((i+1, txt[:1800]))
        if re.search(r'\bko\b.*proper|personal article|prominence marker\s+ko|predicative\s+ko|4\.7\.\d+.*ko', txt, re.I) and len(hits["ko_marker"]) < 3:
            if i > 30:  # skip TOC
                hits["ko_marker"].append((i+1, txt[:1400]))
        if re.search(r'personal article\s+a\b|proper noun.*preceded by\s+a\b', txt, re.I) and len(hits["personal_a"]) < 2:
            if i > 30:
                hits["personal_a"].append((i+1, txt[:1400]))

    for cat, pages in hits.items():
        print(f"\n--- Kieviet (2017): {cat} ({len(pages)} pages matched) ---")
        for pno, snippet in pages[:2]:
            clean = re.sub(r'\n{2,}', '\n', snippet).strip()
            print(f"[PDF p.{pno}]\n{clean[:950]}\n")
    return {k: [p for p, _ in v] for k, v in hits.items()}

def main():
    prop = run_propagation_audit()
    kiev = run_kieviet_extraction()
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"propagation_audit": prop, "kieviet_pages": kiev}, f, indent=2)
    print(f"Saved {OUT_JSON}")

if __name__ == "__main__":
    main()
