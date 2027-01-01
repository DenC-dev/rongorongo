#!/usr/bin/env python3
"""
multisyllable_and_chants_audit.py
1. 3-sign and 4-sign recurring block/sequence miner across the deduplicated
   26-object CEIPP corpus (collapsing verified multi-frame allographs), with
   special focus on structural repetition templates (A-B-A sandwiches like
   61.X.61, A-B-A-B full reduplications, A-B-B partial reduplications, A-A-B)
   and Rapa Nui 3-4 syllable dictionary density audit.
2. Structural comparison of traditional Rapa Nui chants (rapanui_chants.txt +
   recitations_tokens.txt) against Tahua (A), Aruku Kurenga (B), and Mamari (C).
"""
import os
import re
import json
import math
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/MULTISYLLABLE_AND_CHANTS_AUDIT.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed, parse_dictionary, syllabify_rapanui

DEDUP_TABS = {"A", "B", "C", "D", "E", "F", "G", "H", "I", "L", "M", "N", "O", "R", "S", "T", "U", "V", "X"}

# Verified multi-frame allograph collapse map (from 26-object 4-anchor miner)
ALLOGRAPH_MAP = {
    "600": "400",
    "21": "2",
    "710": "700",
    "256": "254",
    "431": "430",
    "49": "48",
    "81": "8",
}

def norm_allo(sign: str) -> str:
    return ALLOGRAPH_MAP.get(sign, sign)

def pattern_code(seq):
    """Map a sequence like ('61','22','61') -> 'ABA', ('1','2','1','2') -> 'ABAB'."""
    seen = {}
    out = []
    for x in seq:
        if x not in seen:
            seen[x] = chr(ord('A') + len(seen))
        out.append(seen[x])
    return "".join(out)

def main():
    corpus = {}
    for fn in sorted(os.listdir(CEIPP_DIR)):
        if fn.endswith(".html"):
            tab = fn.split("_")[0]
            corpus[tab] = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, fn))

    # 1. Rapa Nui 3- and 4-syllable lexical density & pattern distribution
    lex = parse_dictionary()
    rn_3_pats = collections.Counter()
    rn_4_pats = collections.Counter()
    rn_3_by_pat = collections.defaultdict(list)
    rn_4_by_pat = collections.defaultdict(list)
    rn_3_unique = set()
    rn_4_unique = set()
    for hw, defn in lex:
        w = re.split(r'[,;/\s]', hw)[0].strip()
        sy = tuple(syllabify_rapanui(w))
        if len(sy) == 3:
            rn_3_unique.add(sy)
            pc = pattern_code(sy)
            rn_3_pats[pc] += 1
            rn_3_by_pat[pc].append((hw, "-".join(sy), defn[:55]))
        elif len(sy) == 4:
            rn_4_unique.add(sy)
            pc = pattern_code(sy)
            rn_4_pats[pc] += 1
            rn_4_by_pat[pc].append((hw, "-".join(sy), defn[:55]))

    print("=== 1. RAPA NUI 3- & 4-SYLLABLE LEXICAL DENSITY ===")
    print(f"3-syllable unique words: {len(rn_3_unique)} / 55^3 ({55**3:,}) = {100*len(rn_3_unique)/(55**3):.3f}% density")
    print(f"  3-syllable patterns: {dict(rn_3_pats)}")
    print(f"4-syllable unique words: {len(rn_4_unique)} / 55^4 ({55**4:,}) = {100*len(rn_4_unique)/(55**4):.5f}% density")
    print(f"  4-syllable patterns: {dict(rn_4_pats)}")
    print("  Sample Rapa Nui ABA (sandwich) 3-syllable words:", [x[:2] for x in rn_3_by_pat["ABA"][:10]])
    print("  Sample Rapa Nui ABB (partial redup) 3-syllable words:", [x[:2] for x in rn_3_by_pat["ABB"][:10]])
    print("  Sample Rapa Nui ABAB (full redup) 4-syllable words:", [x[:2] for x in rn_4_by_pat["ABAB"][:10]])

    # 2. Mine 3-sign and 4-sign recurring BLOCKS and SEQUENCES across DEDUP 26-object corpus
    block3_cnt = collections.Counter()
    block3_tabs = collections.defaultdict(set)
    block4_cnt = collections.Counter()
    block4_tabs = collections.defaultdict(set)
    aba_blocks = collections.defaultdict(list)  # outer_sign -> [(tab, lid, block)]

    seq3_cnt = collections.Counter()
    seq3_tabs = collections.defaultdict(set)
    seq4_cnt = collections.Counter()
    seq4_tabs = collections.defaultdict(set)
    abab_seqs = collections.Counter()
    abab_tabs = collections.defaultdict(set)

    for tab in sorted(DEDUP_TABS):
        for l in corpus.get(tab, []):
            # Blocks (ligatures)
            for b in l["blocks"]:
                parts = tuple(norm_allo(p) for p in b.split("."))
                if len(parts) == 3:
                    key = ".".join(parts)
                    block3_cnt[key] += 1
                    block3_tabs[key].add(tab)
                    if parts[0] == parts[2] and parts[0] != parts[1]:
                        aba_blocks[parts[0]].append((tab, l["line_id"], b))
                elif len(parts) == 4:
                    key = ".".join(parts)
                    block4_cnt[key] += 1
                    block4_tabs[key].add(tab)
            # Contiguous atom n-grams
            at = [norm_allo(a) for a in l["atoms"]]
            for i in range(len(at) - 2):
                s3 = tuple(at[i:i+3])
                seq3_cnt[s3] += 1
                seq3_tabs[s3].add(tab)
            for i in range(len(at) - 3):
                s4 = tuple(at[i:i+4])
                seq4_cnt[s4] += 1
                seq4_tabs[s4].add(tab)
                if s4[0] == s4[2] and s4[1] == s4[3] and s4[0] != s4[1]:
                    abab_seqs[s4] += 1
                    abab_tabs[s4].add(tab)

    print("\n=== 2. RECURRING 3-SIGN & 4-SIGN BLOCKS (DEDUP 26-OBJECT, ALLOGRAPHS COLLAPSED) ===")
    print("Top 15 recurring 3-sign ligature blocks (preferring multi-tablet):")
    for k, c in sorted(block3_cnt.items(), key=lambda x: (-len(block3_tabs[x[0]]), -x[1]))[:15]:
        pc = pattern_code(k.split("."))
        print(f"  {k:15s} [{pc}] : {c:3d}x across {len(block3_tabs[k])} tabs ({','.join(sorted(block3_tabs[k]))})")

    print("\nTop 10 recurring 4-sign ligature blocks:")
    for k, c in sorted(block4_cnt.items(), key=lambda x: (-len(block4_tabs[x[0]]), -x[1]))[:10]:
        if c >= 2:
            pc = pattern_code(k.split("."))
            print(f"  {k:18s} [{pc}] : {c:3d}x across {len(block4_tabs[k])} tabs ({','.join(sorted(block4_tabs[k]))})")

    print("\n=== 3. SANDWICH / CIRCUMFIX BLOCKS (A.X.A) ACROSS ALL 26 DEDUP OBJECTS ===")
    for outer, occs in sorted(aba_blocks.items(), key=lambda x: -len(x[1]))[:12]:
        mids = collections.Counter(b.split(".")[1] for _, _, b in occs)
        tabs = sorted({t for t, _, _ in occs})
        print(f"  {outer}.X.{outer} : {len(occs):3d}x across {len(tabs)} tabs ({','.join(tabs)}) | distinct X={len(mids)} | top X: {mids.most_common(6)}")

    print("\n=== 4. FULL REDUPLICATION (A-B-A-B) 4-SIGN SEQUENCES (DEDUP 26-OBJECT) ===")
    print(f"Total distinct A-B-A-B sequences: {len(abab_seqs)} ({sum(abab_seqs.values())} tokens)")
    for s4, c in sorted(abab_seqs.items(), key=lambda x: (-len(abab_tabs[x[0]]), -x[1]))[:15]:
        print(f"  {'-'.join(s4):18s} : {c:3d}x across {len(abab_tabs[s4])} tabs ({','.join(sorted(abab_tabs[s4]))})")

    print("\nTop 15 cross-tablet 4-sign contiguous sequences (A-B-C-D, >=3 tablets):")
    for s4, c in sorted(seq4_cnt.items(), key=lambda x: (-len(seq4_tabs[x[0]]), -x[1]))[:15]:
        if len(seq4_tabs[s4]) >= 3:
            pc = pattern_code(s4)
            print(f"  {'-'.join(s4):18s} [{pc}] : {c:3d}x across {len(seq4_tabs[s4])} tabs ({','.join(sorted(seq4_tabs[s4]))})")

    # 3. CHANTS STRUCTURAL COMPARISON: rapanui_chants.txt + recitations_tokens.txt vs A, B, C
    print("\n=== 5. TRADITIONAL RAPA NUI CHANTS vs. TAHUA (A), ARUKU KURENGA (B), MAMARI (C) ===")
    chants_p = os.path.join(SOURCES, "lab_unzipped/rongorongo-lab-main/data/rapanui_chants.txt")
    chant_sections = {}
    cur_sec = "UNKNOWN"
    with open(chants_p, encoding="utf-8", errors="replace") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("#") or s.startswith("==="):
                # Look for section title
                title = re.sub(r'^[#=\s]+', '', s).strip()
                if len(title) > 3:
                    cur_sec = title[:45]
                continue
            chant_sections.setdefault(cur_sec, []).extend(re.findall(r"[A-Za-zāēīōū'’]+", s.lower()))

    print(f"Sections found in rapanui_chants.txt ({len(chant_sections)}):")
    for sec, words in list(chant_sections.items())[:10]:
        if len(words) < 10:
            continue
        # Syllabify words
        sylls = [sy for w in words for sy in syllabify_rapanui(w)]
        # Compute structural metrics: TTR, bigram repeat rate, ABAB rate, ABA rate
        ttr_w = len(set(words)) / len(words)
        ttr_s = len(set(sylls)) / max(1, len(sylls))
        bg_w = list(zip(words, words[1:]))
        bg_rep_w = 1.0 - len(set(bg_w)) / max(1, len(bg_w))
        abab_w = sum(1 for i in range(len(words)-3) if words[i]==words[i+2] and words[i+1]==words[i+3] and words[i]!=words[i+1])
        abab_s = sum(1 for i in range(len(sylls)-3) if sylls[i]==sylls[i+2] and sylls[i+1]==sylls[i+3] and sylls[i]!=sylls[i+1])
        print(f"  Chant '{sec:38s}': {len(words):4d} words (TTR={ttr_w:.3f}, bg_rep={bg_rep_w:.3f}, ABAB_w={abab_w}) | {len(sylls):4d} sylls (TTR={ttr_s:.3f}, ABAB_s={100*abab_s/max(1,len(sylls)):.2f}%)")

    # Same structural metrics on Tahua (A), Aruku Kurenga (B), Mamari (C), Santiago Staff (I)
    print("\nRongorongo tablets (A, B, C, I) on identical repetition metrics (atom-level, allographs collapsed):")
    tab_metrics = {}
    for tab in ("A", "B", "C", "I"):
        at = [norm_allo(a) for l in corpus[tab] for a in l["atoms"]]
        ttr = len(set(at)) / max(1, len(at))
        bg = list(zip(at, at[1:]))
        bg_rep = 1.0 - len(set(bg)) / max(1, len(bg))
        abab = sum(1 for i in range(len(at)-3) if at[i]==at[i+2] and at[i+1]==at[i+3] and at[i]!=at[i+1])
        aba = sum(1 for i in range(len(at)-2) if at[i]==at[i+2] and at[i]!=at[i+1])
        aa = sum(1 for i in range(len(at)-1) if at[i]==at[i+1])
        print(f"  Tablet {tab}: {len(at):4d} atoms | TTR={ttr:.3f} | bg_rep={bg_rep:.3f} | AA={100*aa/len(at):.2f}% | ABA={100*aba/len(at):.2f}% | ABAB={100*abab/len(at):.2f}%")
        tab_metrics[tab] = {"atoms": len(at), "ttr": round(ttr, 3), "bg_rep": round(bg_rep, 3), "aa_pct": round(100*aa/len(at), 2), "aba_pct": round(100*aba/len(at), 2), "abab_pct": round(100*abab/len(at), 2)}

    out = {
        "rapanui_density": {
            "3syll_unique": len(rn_3_unique),
            "3syll_density_pct": round(100*len(rn_3_unique)/(55**3), 4),
            "4syll_unique": len(rn_4_unique),
            "4syll_density_pct": round(100*len(rn_4_unique)/(55**4), 5),
        },
        "top_aba_sandwiches": {k: len(v) for k, v in sorted(aba_blocks.items(), key=lambda x: -len(x[1]))[:12]},
        "top_abab_seqs": [{"seq": "-".join(k), "count": c, "tabs": sorted(abab_tabs[k])} for k, c in sorted(abab_seqs.items(), key=lambda x: (-len(abab_tabs[x[0]]), -x[1]))[:15]],
        "tablet_metrics": tab_metrics,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved {OUT_JSON}")

if __name__ == "__main__":
    main()
