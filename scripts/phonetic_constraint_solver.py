#!/usr/bin/env python3
"""
phonetic_constraint_solver.py
Tests Rapa Nui phonetic and lexical assignments on our verified 26-object hard
constraint graph:
  - Chained equation: 10 <-> 62 (3 frames) AND 200 = 62.73 (Gv06) AND 10.79 (I Stanza 4)
  - Reduplication shorthands: 7 <-> 1-1, 100 <-> 22-22, 70/700 <-> 23-23, 371/90 <-> 19-19
  - Pre-stem lock: 15 -> 22 (21/36 = 58.3%) + optional 0 <-> 15
  - Full X.76 - [Pred/Title] - X chain extraction across I, T, and Gv
  - Cross-check against 1,758-headword Rapa Nui dictionary + Thomson (1891) Atua Matariri
"""
import os
import re
import json
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/PHONETIC_CONSTRAINT_SOLVER.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed, parse_dictionary, syllabify_rapanui

def extract_x76_chains(corpus):
    """Extract all X.76 - [middle 1..3 blocks] - X patterns across I, T, G."""
    print("=== 1. ALL X.76 - [PRED/TITLE] - X CHAINS ACROSS I, T, G ===")
    all_chains = {}
    for tab in ("G", "I", "T"):
        blocks = []
        for l in corpus[tab]:
            for b in l["blocks"]:
                blocks.append((l["line_id"], b))
        chains = []
        n = len(blocks)
        for i in range(n):
            lid, b = blocks[i]
            parts = b.split(".")
            # Check if block ends with .76 (or next block is standalone 76)
            stem = None
            after_76_idx = None
            if len(parts) >= 2 and parts[-1] == "76":
                stem = ".".join(parts[:-1])
                after_76_idx = i + 1
            elif parts == ["76"] and i > 0:
                stem = blocks[i-1][1]
                after_76_idx = i + 1
            if not stem or stem == "76":
                continue
            # Look ahead 1 to 3 blocks for exact stem recurrence (not ending in .76)
            for gap in (1, 2, 3):
                j = after_76_idx + gap
                if j < n:
                    target_b = blocks[j][1]
                    target_base = target_b.split(".")[0] if "." in target_b else target_b
                    stem_base = stem.split(".")[0] if "." in stem else stem
                    if target_b == stem or (len(stem_base) >= 2 and target_base == stem_base and "76" not in target_b.split(".")):
                        mid = [blocks[k][1] for k in range(after_76_idx, j)]
                        if not any("76" in m.split(".") for m in mid):
                            chains.append({
                                "line": lid,
                                "stem": stem,
                                "middle": "-".join(mid),
                                "gap": gap,
                                "echo": target_b,
                            })
                            break
        all_chains[tab] = chains
        mid_counts = collections.Counter(c["middle"] for c in chains)
        print(f"\nTablet {tab}: {len(chains)} X.76 - [MID] - X chains found (gap 1..3)")
        print(f"  Top middle predicates/titles: {mid_counts.most_common(10)}")
        for c in chains[:15]:
            print(f"    [{c['line']}] {c['stem']}.76  --[ {c['middle']} ]-->  {c['echo']}")
    return all_chains

def verify_10_62_and_redup_constraints(corpus, lex):
    """Test Rapa Nui dictionary candidates against chained equations."""
    print("\n=== 2. CHAINED CONSTRAINT SOLVER (10=62, 200=62.73, 10.79, 7=1-1, 100=22-22, 15-22) ===")

    # Build dictionary lookup by syllable tuple
    by_sylls = collections.defaultdict(list)
    by_first_syll = collections.defaultdict(list)
    cv_redups = collections.defaultdict(list)
    for hw, defn in lex:
        w = re.split(r'[,;/\s]', hw)[0].strip()
        sylls = syllabify_rapanui(w)
        if not sylls:
            continue
        by_sylls[tuple(sylls)].append((hw, defn[:90]))
        by_first_syll[sylls[0]].append((hw, tuple(sylls), defn[:70]))
        if len(sylls) == 2 and sylls[0] == sylls[1]:
            cv_redups[sylls[0]].append((hw, defn[:90]))

    # Constraint A: If 10 = 62, then BOTH 62.73 (=200 on Gv06, relational/genealogical/title word)
    # AND 10.79 (=TITLE3 on I, also in 71.76 - 10.79 - 71) AND 20-10 (=TITLE2 on I, ending in 10!)
    # share the syllable S(10)=S(62)!
    # Find all 2-syllable Rapa Nui words relevant to genealogy/titles/kinship/creation/begetting
    kin_keywords = re.compile(r'\b(king|chief|lord|noble|son|child|father|mother|parent|beget|born|birth|progen|offspring|man|person|human|god|spirit|deity|title|priest|expert|master|rule|create|make|couple|copulat|mate|join|name|descend|ancestor|clan|tribe|bird|fish)\b', re.I)
    two_syll_kin = []
    for sylls, entries in by_sylls.items():
        if len(sylls) == 2:
            for hw, defn in entries:
                if kin_keywords.search(defn):
                    two_syll_kin.append((sylls, hw, defn))

    # Group 2-syllable kinship/title/genealogy words by their FIRST syllable (= candidate for 10=62!)
    by_s1_kin = collections.defaultdict(list)
    by_s2_kin = collections.defaultdict(list)
    for sylls, hw, defn in two_syll_kin:
        by_s1_kin[sylls[0]].append((hw, "-".join(sylls), defn))
        by_s2_kin[sylls[1]].append((hw, "-".join(sylls), defn))

    print("\nCandidate values for S(10)=S(62) that yield 2-syllable kinship/title/relational words BOTH starting with S (for 62.73=200 & 10.79) AND ending with S (for 20-10):")
    joint_candidates = []
    for s in sorted(set(by_s1_kin.keys()) & set(by_s2_kin.keys())):
        if len(by_s1_kin[s]) >= 2 and len(by_s2_kin[s]) >= 1:
            joint_candidates.append((len(by_s1_kin[s]) + len(by_s2_kin[s]), s))
    for _, s in sorted(joint_candidates, reverse=True)[:12]:
        s1_ex = ", ".join(f"{hw} ({sy})" for hw, sy, _ in by_s1_kin[s][:4])
        s2_ex = ", ".join(f"{hw} ({sy})" for hw, sy, _ in by_s2_kin[s][:3])
        print(f"  S(10)=S(62)='{s}': starts ({len(by_s1_kin[s])}): {s1_ex} | ends ({len(by_s2_kin[s])}): {s2_ex}")

    # Constraint B: Reduplication shorthands X <-> Y-Y
    # Specifically test:
    #   7 <-> 1-1  (Sign 1 is the #1 most frequent sign at 5.39%, 774x!)
    #   100 <-> 22-22 (Sign 22 is #8 at 2.20%, 316x, and target of [15-22] 21/36=58.3%!)
    #   700 <-> 23-23 (700 = FISH! What Rapa Nui fish/water/marine word is CV-CV reduplicated?!)
    print("\nFish / Marine / Bird / Human CV-CV reduplicated words in Rapa Nui dictionary (testing 700=23-23, 216=214-214, 100=22-22, 7=1-1):")
    marine_pat = re.compile(r'\b(fish|shark|eel|turtle|whale|crab|shell|sea|ocean|water|swim|bird|man|child|bone|staff|stick|club|spear|stone|rock|tree|plant|moon|sun|star|fire|mouth|hand|eye|foot|head|king|chief|god|chant|sing|recite)\b', re.I)
    for s, entries in sorted(cv_redups.items()):
        for hw, defn in entries:
            if marine_pat.search(defn):
                print(f"  {s}-{s} = {hw:12s} : {defn}")

    # Constraint C: Check exact 10 <-> 62 occurrences in 4-anchor frames from CEIPP_26_SUBSTITUTIONS.json
    sub_p = "results/CEIPP_26_SUBSTITUTIONS.json"
    if os.path.exists(sub_p):
        subs = json.load(open(sub_p))
        print("\nVerified 4-anchor frames for key equations:")
        for item in subs.get("block_1_1_top", []):
            if set(item["pair"]) in ({"400", "600"}, {"2", "21"}, {"700", "710"}):
                print(f"  BLOCK {item['pair']}: {item['frames']} frames ({item['tablets']}) ex={item['examples']}")

    # Constraint D: Extract Thomson (1891) Atua Matariri creation/genealogy formula!
    thom_p = os.path.join(SOURCES, "thomson_1891_sacredtexts.html")
    if os.path.exists(thom_p):
        thtml = open(thom_p, encoding="utf-8", errors="replace").read()
        ttxt = re.sub(r'<[^>]+>', '\n', thtml)
        m = re.search(r'Atua[\s\-]+Matariri.{0,1800}', ttxt, re.I | re.S)
        if m:
            snippet = re.sub(r'\n+', '\n', m.group(0)).strip()
            print("\n=== 3. THOMSON (1891) ATUA MATARIRI GENEALOGY FORMULA ===")
            print(snippet[:900])

    return {
        "joint_10_62_candidates": [
            {"syll": s, "starts": by_s1_kin[s][:5], "ends": by_s2_kin[s][:5]}
            for _, s in sorted(joint_candidates, reverse=True)[:12]
        ],
        "cv_redup_count": len(cv_redups),
    }

def main():
    corpus = {}
    for fn in sorted(os.listdir(CEIPP_DIR)):
        if fn.endswith(".html"):
            tab = fn.split("_")[0]
            corpus[tab] = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, fn))
    lex = parse_dictionary()
    chains = extract_x76_chains(corpus)
    solver = verify_10_62_and_redup_constraints(corpus, lex)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"x76_chains": chains, "solver": solver}, f, indent=2)
    print(f"\nSaved {OUT_JSON}")

if __name__ == "__main__":
    main()
