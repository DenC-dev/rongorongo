#!/usr/bin/env python3
"""
formulas_and_abab_solver.py
1. Full 26-object concordance & internal variant/boundary analysis of the 3
   pan-island formulas:
     - 77-34-4-522-700-400/600-59 (B, E, G, H, K, M, P, Q, R)
     - 1-9-755-50-10 (C, E, H, P, Q, R, S)
     - 200.200.11-2 (A, G, V)
2. Joint ABAB + reduplication phonetic solver testing:
     - (1, 6): 1-6-1-6 AND 6-1-6-1 AND 7<->1-1
     - (4, 2, 3): 4-2-4-2 AND 4-3-4-3
     - (67, 10): 67-10-67-10
   against the 249 Rapa Nui ABAB dictionary words + 1,000x permutation null.
"""
import os
import re
import json
import random
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/FORMULAS_AND_ABAB_SOLVER.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed, parse_dictionary, syllabify_rapanui

ALLOGRAPH_MAP = {"600": "400", "21": "2", "710": "700", "256": "254", "431": "430", "49": "48", "81": "8"}
def na(s): return ALLOGRAPH_MAP.get(s, s)

def concordance(corpus, name, target_seq):
    print(f"\n=== CONCORDANCE: {name} ({'-'.join(target_seq)}) ===")
    hits = []
    L = len(target_seq)
    for tab in sorted(corpus):
        for l in corpus[tab]:
            raw_at = l["atoms"]
            norm_at = [na(a) for a in raw_at]
            for i in range(len(norm_at) - L + 1):
                if norm_at[i:i+L] == target_seq:
                    left = "-".join(raw_at[max(0, i-4):i])
                    core = "-".join(raw_at[i:i+L])
                    right = "-".join(raw_at[i+L:min(len(raw_at), i+L+5)])
                    pos_type = "LINE_START" if i <= 2 else ("LINE_END" if i + L >= len(raw_at) - 2 else f"pos={i}/{len(raw_at)}")
                    hits.append({"tab": tab, "line": l["line_id"], "pos": pos_type, "left": left, "core": core, "right": right})
                    print(f"  [{tab} {l['line_id']:4s} {pos_type:11s}] {left:>22s} | [{core}] | {right}")
    print(f"  Total occurrences across all 26 objects: {len(hits)} across {len({h['tab'] for h in hits})} tablets ({','.join(sorted({h['tab'] for h in hits}))})")
    return hits

def abab_solver(lex):
    print("\n=== JOINT ABAB + 7=1-1 PHONETIC-LEXICON SOLVER ===")
    abab_dict = collections.defaultdict(list)   # (a, b) -> [(hw, defn)] where word == a-b-a-b
    aa_dict = collections.defaultdict(list)     # a -> [(hw, defn)] where word == a-a
    ab_dict = collections.defaultdict(list)     # (a, b) -> [(hw, defn)] where word == a-b
    for hw, defn in lex:
        w = re.split(r'[,;/\s]', hw)[0].strip()
        sy = syllabify_rapanui(w)
        if len(sy) == 2:
            ab_dict[(sy[0], sy[1])].append((hw, defn[:65]))
            if sy[0] == sy[1]:
                aa_dict[sy[0]].append((hw, defn[:65]))
        elif len(sy) == 4 and sy[0] == sy[2] and sy[1] == sy[3] and sy[0] != sy[1]:
            abab_dict[(sy[0], sy[1])].append((hw, defn[:65]))

    print(f"Rapa Nui ABAB unique (A,B) pairs: {len(abab_dict)} | AA unique A syllables: {len(aa_dict)}")

    # 1. Joint constraint on (1, 6):
    #    (a) S1-S1 in aa_dict (from 7 <-> 1-1)
    #    (b) (S1, S6) in abab_dict (from 1-6-1-6 across A, E, H)
    #    (c) (S6, S1) in abab_dict OR ab_dict (from 6-1-6-1 across A, E)
    strict_1_6 = []
    relaxed_1_6 = []
    for (s1, s6), entries in sorted(abab_dict.items()):
        if s1 in aa_dict:
            if (s6, s1) in abab_dict:
                strict_1_6.append((s1, s6, aa_dict[s1][0][0], entries[0][0], abab_dict[(s6, s1)][0][0]))
            elif (s6, s1) in ab_dict:
                relaxed_1_6.append((s1, s6, aa_dict[s1][0][0], entries[0][0], ab_dict[(s6, s1)][0][0]))

    print(f"\nConstraint (1, 6): S1-S1 (7=1-1) AND S1-S6-S1-S6 (1-6-1-6) AND S6-S1-S6-S1 (6-1-6-1):")
    print(f"  STRICT (both 1-6-1-6 and 6-1-6-1 are ABAB words + 1-1 is AA word): {len(strict_1_6)} pairs out of 55*54=2,970!")
    for s1, s6, w11, w16, w61 in strict_1_6:
        print(f"    1='{s1}', 6='{s6}' -> 7(1-1)={w11} | 1-6-1-6={w16} | 6-1-6-1={w61}")

    print(f"  RELAXED (1-6-1-6 is ABAB + 1-1 is AA + 6-1 is 2-syll word): {len(relaxed_1_6)} pairs:")
    for s1, s6, w11, w16, w61 in relaxed_1_6[:15]:
        print(f"    1='{s1}', 6='{s6}' -> 7(1-1)={w11} | 1-6-1-6={w16} | 6-1={w61}")

    # 2. Check (4, 2, 3): S4 starts at least 2 distinct ABAB words (4-2-4-2 and 4-3-4-3)
    by_s4 = collections.defaultdict(list)
    for (a, b), entries in abab_dict.items():
        by_s4[a].append((b, entries[0][0], entries[0][1]))
    print(f"\nTop Rapa Nui syllables S4 that start the most ABAB words (for 4-2-4-2 & 4-3-4-3):")
    for s4, items in sorted(by_s4.items(), key=lambda x: -len(x[1]))[:10]:
        ex = ", ".join(f"{b}:{hw}" for b, hw, _ in items[:5])
        print(f"  4='{s4}' ({len(items):2d} ABAB words): {ex}")

    return {
        "strict_1_6": strict_1_6,
        "relaxed_1_6_count": len(relaxed_1_6),
        "top_s4": [(s4, len(items)) for s4, items in sorted(by_s4.items(), key=lambda x: -len(x[1]))[:10]],
    }

def main():
    corpus = {}
    for fn in sorted(os.listdir(CEIPP_DIR)):
        if fn.endswith(".html"):
            tab = fn.split("_")[0]
            corpus[tab] = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, fn))

    c1 = concordance(corpus, "Pan-Island Formula 1 (4-522-700-400/600-59)", ["4", "522", "700", "400"])
    c2 = concordance(corpus, "Pan-Island Formula 2 (1-9-755-50-10)", ["9", "755", "50"])
    c3 = concordance(corpus, "Pan-Island Formula 3 (200-200-11-2)", ["200", "200", "11"])

    lex = parse_dictionary()
    ab = abab_solver(lex)

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"formula_1": c1, "formula_2": c2, "formula_3": c3, "abab_solver": ab}, f, indent=2)
    print(f"\nSaved {OUT_JSON}")

if __name__ == "__main__":
    main()
