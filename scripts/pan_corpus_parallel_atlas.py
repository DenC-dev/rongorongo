#!/usr/bin/env python3
"""
pan_corpus_parallel_atlas.py
1. Complete 26-object parallel-passage & shared-formula atlas (after collapsing
   17 verified multi-frame allograph classes), explicitly linking all 12 newly
   added fragments (F, J, L, M, O, T, U, V, W, X, Y, Z) to the core corpus.
2. Iconographic semantic-field PMI & thematic-section mapper across all 26
   objects (Lunar/Calendar 40/41/42, Fish/Marine 700/710/711, Bird 400/600/670,
   Sun/Star 8/81, Adze/Tool 63, Seated-Figure 380, Lineage 76).
"""
import os
import re
import json
import math
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/PAN_CORPUS_PARALLEL_ATLAS.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed

# 17 clean verified allograph merges (excluding transitive 76-700 edge)
ALLO = {
    "21": "2", "64": "6", "81": "8", "591": "9",
    "52": "10", "62": "10", "46": "45", "49": "48",
    "132": "50", "84": "56", "710": "700", "215": "205",
    "320": "220", "256": "254", "290": "280", "394": "301",
    "600": "400", "605": "405", "431": "430",
}
def na(s): return ALLO.get(s, s)

NEW_12 = {"F", "J", "L", "M", "O", "T", "U", "V", "W", "X", "Y", "Z"}
DEDUP_TABS = {"A", "B", "C", "D", "E", "F", "G", "H", "I", "L", "M", "N", "O", "R", "S", "T", "U", "V", "X"}

def main():
    corpus = {}
    for fn in sorted(os.listdir(CEIPP_DIR)):
        if fn.endswith(".html"):
            tab = fn.split("_")[0]
            corpus[tab] = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, fn))

    # =========================================================================
    # 1. LINKING ALL 12 NEW FRAGMENTS (F, J, L, M, O, T, U, V, W, X, Y, Z)
    #    TO THE REST OF THE 26-OBJECT CORPUS (exact >=3-sign normalized n-grams)
    # =========================================================================
    print("=== 1. CROSS-TABLET PARALLEL MATCHES FOR NEW FRAGMENTS (F,J,L,M,O,T,U,V,W,X,Y,Z) ===")
    # Index all 3-grams and 4-grams across all 26 objects
    ng3 = collections.defaultdict(list)
    ng4 = collections.defaultdict(list)
    for tab, lines in corpus.items():
        for l in lines:
            at = [na(a) for a in l["atoms"]]
            for i in range(len(at) - 2):
                ng3[tuple(at[i:i+3])].append((tab, l["line_id"], i))
            for i in range(len(at) - 3):
                ng4[tuple(at[i:i+4])].append((tab, l["line_id"], i))

    frag_links = {}
    for frag in sorted(NEW_12):
        matches4 = []
        matches3 = []
        for g, occs in ng4.items():
            tabs = {t for t, _, _ in occs}
            if frag in tabs and len(tabs) >= 2:
                others = sorted(tabs - {frag})
                matches4.append(("-".join(g), others))
        for g, occs in ng3.items():
            tabs = {t for t, _, _ in occs}
            if frag in tabs and len(tabs) >= 2:
                others = sorted(tabs - {frag})
                matches3.append(("-".join(g), others))
        frag_links[frag] = {"4grams": len(matches4), "3grams": len(matches3), "top4": matches4[:8], "top3": matches3[:8]}
        if matches4 or matches3:
            print(f"  Fragment {frag}: {len(matches4)} shared 4-grams, {len(matches3)} shared 3-grams")
            for seq, oth in matches4[:5]:
                print(f"    [4-gram] {seq:20s} -> shared with {','.join(oth)}")
            if not matches4:
                for seq, oth in matches3[:4]:
                    print(f"    [3-gram] {seq:20s} -> shared with {','.join(oth)}")

    # =========================================================================
    # 2. TOP MAXIMAL SHARED FORMULAS ACROSS >=3 INDEPENDENT DEDUP TABLETS
    # =========================================================================
    print("\n=== 2. TOP SHARED 4-GRAMS ACROSS >=3 INDEPENDENT DEDUP TABLETS (ALLOGRAPHS COLLAPSED) ===")
    dedup_ng4 = collections.defaultdict(set)
    dedup_ng4_cnt = collections.Counter()
    for tab in DEDUP_TABS:
        for l in corpus.get(tab, []):
            at = [na(a) for a in l["atoms"]]
            for i in range(len(at) - 3):
                g = tuple(at[i:i+4])
                dedup_ng4[g].add(tab)
                dedup_ng4_cnt[g] += 1

    multi4 = [(g, sorted(ts), dedup_ng4_cnt[g]) for g, ts in dedup_ng4.items() if len(ts) >= 3]
    multi4.sort(key=lambda x: (-len(x[1]), -x[2], x[0]))
    print(f"Total distinct 4-grams shared across >=3 independent DEDUP tablets: {len(multi4)}")
    for g, ts, c in multi4[:25]:
        print(f"  {'-'.join(g):20s} | {len(ts)} tabs ({','.join(ts):14s}) | {c:2d}x")

    # =========================================================================
    # 3. ICONOGRAPHIC SEMANTIC-FIELD PMI & THEMATIC MAP ACROSS ALL 26 OBJECTS
    # =========================================================================
    print("\n=== 3. ICONOGRAPHIC SEMANTIC FIELDS & THEMATIC MAP ACROSS ALL 26 OBJECTS ===")
    anchors = {
        "LUNAR_40_41_42": {"40", "41", "42"},
        "FISH_700_711":   {"700", "711"},
        "BIRD_400_670":   {"400", "670"},
        "SUN_STAR_8":     {"8"},
        "ADZE_TOKI_63":   {"63"},
        "SEATED_380":     {"380"},
        "LINEAGE_76":     {"76"},
    }

    # Compute per-tablet density of each iconographic anchor
    print(f"{'Tab':>3s} {'Atoms':>5s} | {'Lunar%':>6s} {'Fish%':>6s} {'Bird%':>6s} {'Star%':>6s} {'Adze%':>6s} {'Seat%':>6s} {'Lin76%':>6s} | Dominant Theme")
    tab_themes = {}
    for tab in sorted(corpus):
        at = [na(a) for l in corpus[tab] for a in l["atoms"]]
        n = len(at)
        if n < 20:
            continue
        pcts = {}
        for k, sset in anchors.items():
            pcts[k] = 100.0 * sum(1 for a in at if a in sset) / n
        # Flag standout themes (>2x corpus average or >4%)
        tags = []
        if pcts["LINEAGE_76"] >= 5.0: tags.append("GENEALOGY/NAME-LIST")
        if pcts["LUNAR_40_41_42"] >= 4.0: tags.append("LUNAR/CALENDAR")
        if pcts["FISH_700_711"] >= 4.0: tags.append("MARINE/FISH")
        if pcts["BIRD_400_670"] >= 6.0: tags.append("AVIAN/BIRD")
        if pcts["SEATED_380"] >= 2.5: tags.append("SEATED-380-LIST")
        if not tags: tags.append("GENERAL-CHANT")
        tab_themes[tab] = {"atoms": n, "pcts": {k: round(v, 2) for k, v in pcts.items()}, "themes": tags}
        print(f"{tab:>3s} {n:5d} | {pcts['LUNAR_40_41_42']:5.2f}% {pcts['FISH_700_711']:5.2f}% {pcts['BIRD_400_670']:5.2f}% {pcts['SUN_STAR_8']:5.2f}% {pcts['ADZE_TOKI_63']:5.2f}% {pcts['SEATED_380']:5.2f}% {pcts['LINEAGE_76']:5.2f}% | {', '.join(tags)}")

    # Compute window-2 PMI semantic neighbors on DEDUP corpus for each anchor
    unigram = collections.Counter()
    cooc = collections.defaultdict(collections.Counter)
    total_toks = 0
    for tab in DEDUP_TABS:
        for l in corpus.get(tab, []):
            at = [na(a) for a in l["atoms"]]
            unigram.update(at)
            total_toks += len(at)
            for i, a in enumerate(at):
                for k, sset in anchors.items():
                    if a in sset:
                        for j in range(max(0, i-2), min(len(at), i+3)):
                            if j != i and at[j] not in sset:
                                cooc[k][at[j]] += 1

    print("\nTop PMI Semantic-Field Neighbors (window ±2, co-occ >= 8, DEDUP corpus):")
    pmi_neighbors = {}
    for k, sset in anchors.items():
        anc_cnt = sum(unigram[s] for s in sset)
        scored = []
        for nbr, c in cooc[k].items():
            if c >= 8 and unigram[nbr] >= 10:
                # Expected under independence for window=4
                p_xy = c / (4.0 * total_toks)
                p_x = anc_cnt / total_toks
                p_y = unigram[nbr] / total_toks
                pmi = math.log2(p_xy / (p_x * p_y))
                scored.append((pmi, c, nbr))
        scored.sort(reverse=True)
        pmi_neighbors[k] = [{"sign": s, "pmi": round(p, 2), "cooc": c} for p, c, s in scored[:8]]
        top_str = ", ".join(f"{s}(PMI={p:.2f},n={c})" for p, c, s in scored[:7])
        print(f"  {k:15s}: {top_str}")

    # Check OTHER lunar/crescent runs (>=3 crescents in a 6-sign window) outside Mamari C!
    print("\n=== 4. HIDDEN LUNAR / CRESCENT CLUSTERS OUTSIDE MAMARI (C) ===")
    other_lunar = []
    for tab in sorted(corpus):
        if tab == "C": continue
        for l in corpus[tab]:
            at = [na(a) for a in l["atoms"]]
            for i in range(len(at) - 5):
                win = at[i:i+6]
                if sum(1 for x in win if x in ("40", "41", "42")) >= 3:
                    other_lunar.append((tab, l["line_id"], "-".join(l["atoms"][max(0,i-1):min(len(at),i+8)])))
                    break
    for tab, lid, seg in other_lunar:
        print(f"  [{tab} {lid}] {seg}")

    out = {
        "fragment_links": frag_links,
        "top_multi4": [{"seq": "-".join(g), "tabs": ts, "count": c} for g, ts, c in multi4[:30]],
        "tablet_themes": tab_themes,
        "pmi_neighbors": pmi_neighbors,
        "other_lunar_clusters": other_lunar,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved {OUT_JSON}")

if __name__ == "__main__":
    main()
