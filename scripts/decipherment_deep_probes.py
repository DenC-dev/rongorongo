#!/usr/bin/env python3
"""
decipherment_deep_probes.py
Three decisive decipherment probes on the complete 26-object CEIPP corpus:
1. TB076 stanza/entry-boundary test on Santiago Staff (I), T, and Gv (Initial vs. Final)
2. Full 26-object (incl. fixed Tahua A) re-check of sign 15 / [15-22] & reduplication shorthands
3. Structural-functional profile of top 15 signs vs. Rapa Nui grammatical particles & rochal affix KL
"""
import os
import re
import json
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/DECIPHERMENT_DEEP_PROBES.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed

def probe_1_tb076_stanzas():
    """Check raw CEIPP I (with 999 vertical bars preserved!) and Gv5-Gv6 for 76 initial vs final."""
    print("=== PROBE 1: TB076 STANZA-BOUNDARY TEST (I, Gv5-Gv6, T) ===")
    with open(os.path.join(CEIPP_DIR, "I_i.html"), encoding="utf-8", errors="replace") as f:
        html = f.read()
    txt = re.sub(r'<br\s*/?>', '\n', html, flags=re.I)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    # Extract all tokens including 999 (vertical bar separator on Santiago Staff!)
    raw_lines = []
    for line in txt.splitlines():
        m = re.match(r'^\s*(I[a-z]?\d{1,2})\s+(.*)$', line.strip())
        if m:
            raw_lines.append((m.group(1), m.group(2)))
    all_blocks = []
    for lid, content in raw_lines:
        c = re.sub(r'\([^)]*\)[!?*]*', ' ', content)
        for rb in re.split(r'[\s\-]+', c):
            b = re.sub(r'[!?*()<>\[\]]', '', rb.strip())
            if not b:
                continue
            parts = [re.match(r'^0*(\d+)', p).group(1) for p in re.split(r'[.:/]', b) if re.match(r'^0*(\d+)', p)]
            if parts:
                all_blocks.append(".".join(parts))

    # Split into stanzas by '999' (vertical bar on I)
    stanzas = []
    cur = []
    for b in all_blocks:
        if "999" in b.split("."):
            if cur:
                stanzas.append(cur)
                cur = []
        else:
            cur.append(b)
    if cur:
        stanzas.append(cur)

    # Check if stanza's FIRST block vs LAST block contains 76
    first_has_76 = sum(1 for st in stanzas if "76" in st[0].split("."))
    last_has_76 = sum(1 for st in stanzas if "76" in st[-1].split("."))
    first_atom_76 = sum(1 for st in stanzas if st[0].split(".")[0] == "76")
    last_atom_76 = sum(1 for st in stanzas if st[-1].split(".")[-1] == "76")
    second_block_has_76 = sum(1 for st in stanzas if len(st) > 1 and "76" in st[1].split("."))
    penult_block_has_76 = sum(1 for st in stanzas if len(st) > 1 and "76" in st[-2].split("."))

    print(f"Santiago Staff I vertical-bar (999) stanzas: {len(stanzas)}")
    print(f"  Stanza FIRST block contains 76: {first_has_76}/{len(stanzas)} ({100*first_has_76/max(1,len(stanzas)):.1f}%) | exact first atom=76: {first_atom_76}")
    print(f"  Stanza LAST  block contains 76: {last_has_76}/{len(stanzas)} ({100*last_has_76/max(1,len(stanzas)):.1f}%) | exact last  atom=76: {last_atom_76}")
    print(f"  Stanza 2nd block contains 76:   {second_block_has_76}/{len(stanzas)} ({100*second_block_has_76/max(1,len(stanzas)):.1f}%)")
    print(f"  Stanza penult block has 76:     {penult_block_has_76}/{len(stanzas)} ({100*penult_block_has_76/max(1,len(stanzas)):.1f}%)")
    print("  First 6 stanzas (blocks):")
    for idx, st in enumerate(stanzas[:6]):
        print(f"    Stanza {idx+1} (n={len(st)}): {' - '.join(st[:10])}{' ...' if len(st)>10 else ''}")

    # Also check Gv5-Gv6 (the Small Santiago genealogy)
    g_lines = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, "G_g.html"))
    print("\nSmall Santiago Gv5-Gv6 (putative genealogy):")
    for l in g_lines:
        if l["line_id"] in ("Gv05", "Gv06", "Gv5", "Gv6"):
            print(f"  {l['line_id']}: {' - '.join(l['blocks'][:25])}")
    return {
        "n_stanzas": len(stanzas),
        "first_block_has_76": first_has_76,
        "last_block_has_76": last_has_76,
        "first_atom_76": first_atom_76,
        "last_atom_76": last_atom_76,
        "second_block_has_76": second_block_has_76,
    }

def probe_2_top_signs_and_15(corpus):
    """Profile top 15 signs + sign 15 across all 26 objects (including fixed Tahua A)."""
    print("\n=== PROBE 2: TOP 15 SIGNS + SIGN 15 FUNCTIONAL PROFILE (ALL 26 OBJECTS) ===")
    atom_freq = collections.Counter()
    pos_stats = collections.defaultdict(lambda: {"alone": 0, "pref": 0, "mid": 0, "suff": 0})
    right_nbr = collections.defaultdict(collections.Counter)
    left_nbr = collections.defaultdict(collections.Counter)
    redup_adj = collections.Counter()

    for tab, lines in corpus.items():
        for l in lines:
            atoms = l["atoms"]
            atom_freq.update(atoms)
            for i in range(len(atoms)):
                if i + 1 < len(atoms):
                    right_nbr[atoms[i]][atoms[i+1]] += 1
                    left_nbr[atoms[i+1]][atoms[i]] += 1
                    if atoms[i] == atoms[i+1]:
                        redup_adj[atoms[i]] += 1
            for b in l["blocks"]:
                parts = b.split(".")
                if len(parts) == 1:
                    pos_stats[parts[0]]["alone"] += 1
                else:
                    pos_stats[parts[0]]["pref"] += 1
                    pos_stats[parts[-1]]["suff"] += 1
                    for m in parts[1:-1]:
                        pos_stats[m]["mid"] += 1

    tot = sum(atom_freq.values())
    top15 = [s for s, _ in atom_freq.most_common(15)]
    if "15" not in top15:
        top15.append("15")
    if "22" not in top15:
        top15.append("22")

    print(f"{'Sign':>4s} | {'Freq':>5s} ({'%':>5s}) | {'Alone%':>6s} {'Pref%':>6s} {'Mid%':>5s} {'Suff%':>6s} | {'Self-XX':>7s} | Top-3 Right Neighbors")
    profiles = {}
    for s in top15:
        c = atom_freq[s]
        ps = pos_stats[s]
        ptot = max(1, sum(ps.values()))
        al = 100*ps["alone"]/ptot
        pr = 100*ps["pref"]/ptot
        md = 100*ps["mid"]/ptot
        su = 100*ps["suff"]/ptot
        r3 = ", ".join(f"{k}({v})" for k, v in right_nbr[s].most_common(3))
        print(f"{s:>4s} | {c:5d} ({100*c/tot:4.2f}%) | {al:5.1f}% {pr:5.1f}% {md:4.1f}% {su:5.1f}% | {redup_adj[s]:7d} | {r3}")
        profiles[s] = {
            "count": c, "pct": round(100*c/tot, 2),
            "alone_pct": round(al, 1), "pref_pct": round(pr, 1), "mid_pct": round(md, 1), "suff_pct": round(su, 1),
            "self_adj": redup_adj[s],
            "top_right": right_nbr[s].most_common(5),
            "top_left": left_nbr[s].most_common(5),
        }

    # Check [15-22] specifically across all 26 objects
    c15_22 = sum(1 for tab in corpus for l in corpus[tab] for i in range(len(l["atoms"])-1) if l["atoms"][i]=="15" and l["atoms"][i+1]=="22")
    c15_tot = atom_freq["15"]
    print(f"\nSign 15 total across 26 objects: {c15_tot} | followed immediately by 22: {c15_22} ({100*c15_22/max(1,c15_tot):.1f}%)")
    print(f"Sign 15 top left neighbors: {left_nbr['15'].most_common(6)}")
    print(f"Sign 15 top right neighbors: {right_nbr['15'].most_common(6)}")
    return profiles

def probe_3_rochal_affix():
    print("\n=== PROBE 3: ROCHAL AFFIX KL TABLE ===")
    p = os.path.join(SOURCES, "rochal_unzipped/rongorongo-main/out/affix_test.md")
    if os.path.exists(p):
        txt = open(p, encoding="utf-8", errors="replace").read()
        print(txt[:2200])

def main():
    corpus = {}
    for fn in sorted(os.listdir(CEIPP_DIR)):
        if fn.endswith(".html"):
            tab = fn.split("_")[0]
            corpus[tab] = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, fn))
    p1 = probe_1_tb076_stanzas()
    p2 = probe_2_top_signs_and_15(corpus)
    probe_3_rochal_affix()
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"probe_1_tb076_stanzas": p1, "probe_2_top_signs": p2}, f, indent=2)
    print(f"\nSaved {OUT_JSON}")

if __name__ == "__main__":
    main()
