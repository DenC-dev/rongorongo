#!/usr/bin/env python3
"""
fuzzy_parallel_and_igt_topology.py
1. Fuzzy Smith-Waterman Local Alignment across all 26 CEIPP objects:
   Scores exact/allograph matches (+3), same-family Pozdniakov visual matches (+1),
   mismatches (-2), and gaps (-2) to uncover degraded/scribal-variant parallels
   missed by exact 4-gram mining—specifically anchoring fragments
   F, J, L, M, O, T, U, V, W, X, Y, Z onto the major tablets.
2. Directed-Graph Topology of I, Gv, and T (X.76 — Y — Z) vs. Rapa Nui Genres:
   Compares in-degree, out-degree, hub concentration, Slot-1/2/3 overlap,
   self-loop (X.76-Y-X) rates, and chain/cycle rates against Thomson (1891)'s
   actual Atua Matariri creation pairs (X + Y -> Z) and 57-king Ariki genealogy.
"""
import os
import re
import json
import html
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
THOMSON_DIR = os.path.join(SOURCES, "thomson_1891")
OUT_JSON = "results/FUZZY_PARALLEL_AND_IGT_TOPOLOGY.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed

ALLOGRAPH_MAP = {
    "600": "400", "21": "2", "710": "700", "256": "254",
    "431": "430", "49": "48", "81": "8", "64": "6", "290": "280",
    "605": "405", "52": "10", "62": "10", "132": "50"
}

FRAGMENTS = ["F", "J", "L", "M", "O", "T", "U", "V", "W", "X", "Y", "Z"]
MAJORS = ["A", "B", "C", "D", "E", "G", "H", "I", "K", "N", "R", "S"]

def norm_atom(a: str) -> str:
    return ALLOGRAPH_MAP.get(a, a)

def atom_family(a: str) -> str:
    if not a.isdigit():
        return a
    n = int(a)
    if 200 <= n <= 399:
        return f"HUM_{n // 100}"
    if 400 <= n <= 699:
        return "BIRD"
    if 700 <= n <= 799:
        return "FISH"
    return f"G_{n // 10}"

def sim_score(a: str, b: str) -> int:
    if a == b:
        return 3
    if atom_family(a) == atom_family(b):
        return 1
    return -2

def smith_waterman(seq1, seq2, gap=-2):
    m, n = len(seq1), len(seq2)
    if m == 0 or n == 0:
        return 0, 0, 0, 0, 0
    # Space-efficient + traceback for best local alignment
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    best = 0
    bi = bj = 0
    for i in range(1, m + 1):
        a = seq1[i - 1]
        row_prev = dp[i - 1]
        row_cur = dp[i]
        for j in range(1, n + 1):
            sc = row_prev[j - 1] + sim_score(a, seq2[j - 1])
            up = row_prev[j] + gap
            lt = row_cur[j - 1] + gap
            v = sc if sc > up else up
            if lt > v: v = lt
            if v < 0: v = 0
            row_cur[j] = v
            if v > best:
                best = v
                bi, bj = i, j
    # Traceback
    i, j = bi, bj
    exact = 0
    aln_len = 0
    while i > 0 and j > 0 and dp[i][j] > 0:
        cur = dp[i][j]
        if cur == dp[i - 1][j - 1] + sim_score(seq1[i - 1], seq2[j - 1]):
            if seq1[i - 1] == seq2[j - 1]:
                exact += 1
            aln_len += 1
            i -= 1
            j -= 1
        elif cur == dp[i - 1][j] + gap:
            aln_len += 1
            i -= 1
        else:
            aln_len += 1
            j -= 1
    return best, i, bi, j, bj, exact, aln_len

def load_all_26():
    corpus = {}
    for code in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        fn = "C_mamari.html" if code == "C" else f"{code}_{code.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if os.path.exists(fp):
            corpus[code] = parse_ceipp_file_fixed(fp)
    return corpus

def run_fuzzy_fragment_anchors(corpus):
    """Align every fragment line against every major tablet line."""
    # Flatten each tablet into (line_id, atom_seq)
    tab_lines = {}
    for t, lines in corpus.items():
        tab_lines[t] = []
        for l in lines:
            atoms = [norm_atom(a) for blk in l["blocks"] for a in blk.split(".") if a and a != "0"]
            if len(atoms) >= 4:
                tab_lines[t].append((l["line_id"], atoms))

    frag_hits = []
    for f in FRAGMENTS:
        if f not in tab_lines:
            continue
        best_for_f = []
        for flid, fatoms in tab_lines[f]:
            for m in MAJORS:
                if m not in tab_lines:
                    continue
                for mlid, matoms in tab_lines[m]:
                    score, fi1, fi2, mi1, mi2, exact, aln_len = smith_waterman(fatoms, matoms)
                    if score >= 14 and exact >= 5:
                        best_for_f.append({
                            "frag": f, "frag_line": flid,
                            "major": m, "major_line": mlid,
                            "score": score, "exact_matches": exact, "aln_len": aln_len,
                            "frag_seg": "-".join(fatoms[fi1:fi2]),
                            "major_seg": "-".join(matoms[mi1:mi2]),
                        })
        best_for_f.sort(key=lambda x: (-x["score"], -x["exact_matches"]))
        # Deduplicate overlapping major lines
        seen = set()
        kept = []
        for h in best_for_f:
            key = (h["frag_line"], h["major_line"])
            if key not in seen:
                seen.add(key)
                kept.append(h)
            if len(kept) >= 4:
                break
        frag_hits.extend(kept)

    print(f"\n=== FUZZY SMITH-WATERMAN FRAGMENT ANCHORS ({len(frag_hits)} hits across 12 fragments) ===")
    for h in frag_hits:
        print(f"  {h['frag_line']:6s} <-> {h['major_line']:6s} | score={h['score']:2d} exact={h['exact_matches']:2d}/{h['aln_len']:2d}")
        print(f"     F: {h['frag_seg']}")
        print(f"     M: {h['major_seg']}")
    return frag_hits

def extract_76_triads(corpus, tab):
    """Extract segments split at blocks containing .76 on I, Gv, T."""
    blocks = []
    for l in corpus.get(tab, []):
        if tab == "G" and not l["line_id"].startswith("Gv"):
            continue
        for b in l["blocks"]:
            atoms = [a for a in b.split(".") if a and a != "0"]
            if atoms:
                blocks.append((l["line_id"], b, atoms))
    # Segment starting at each block containing 76
    segs = []
    cur = []
    for lid, b, atoms in blocks:
        if "76" in atoms:
            if cur:
                segs.append(cur)
            stem = ".".join(a for a in atoms if a != "76") or "76"
            cur = [stem]
        else:
            if cur:
                cur.append(".".join(atoms))
    if cur:
        segs.append(cur)
    return segs

def analyze_topology(name, segs):
    s1 = [s[0] for s in segs if len(s) >= 1]
    s2 = [s[1] for s in segs if len(s) >= 2]
    s3 = [s[2] for s in segs if len(s) >= 3]
    set1, set2, set3 = set(s1), set(s2), set(s3)

    # Exact 3-slot triads
    triads = [s for s in segs if len(s) == 3]
    # Self-sandwich: Slot1 == Slot3 (X.76 - Y - X)
    sandwich = sum(1 for s in segs if len(s) >= 3 and s[0] == s[2])
    # Chaining: Slot2 or Slot3 == next Slot1
    chain_2_to_1 = sum(1 for i in range(len(segs)-1) if len(segs[i]) >= 2 and segs[i][1] == segs[i+1][0])
    chain_3_to_1 = sum(1 for i in range(len(segs)-1) if len(segs[i]) >= 3 and segs[i][2] == segs[i+1][0])
    # Repeat Slot1 consecutive (same head/parent/clan repeated)
    same_s1_next = sum(1 for i in range(len(segs)-1) if segs[i][0] == segs[i+1][0])
    # Hub concentration: top-5 Slot1 share, top-5 Slot2 share, top-5 Slot3 share
    c1, c2, c3 = collections.Counter(s1), collections.Counter(s2), collections.Counter(s3)
    top5_s1 = sum(c for _, c in c1.most_common(5)) / max(1, len(s1))
    top5_s2 = sum(c for _, c in c2.most_common(5)) / max(1, len(s2))
    top5_s3 = sum(c for _, c in c3.most_common(5)) / max(1, len(s3))
    # Jaccard overlaps across slots (tests bipartite vs homogeneous pool)
    j12 = len(set1 & set2) / max(1, len(set1 | set2))
    j13 = len(set1 & set3) / max(1, len(set1 | set3))
    j23 = len(set2 & set3) / max(1, len(set2 | set3))

    res = {
        "name": name,
        "n_segments": len(segs),
        "exact_3block_pct": round(100 * len(triads) / max(1, len(segs)), 1),
        "unique_slot1": len(set1), "unique_slot2": len(set2), "unique_slot3": len(set3),
        "top5_slot1_share": round(top5_s1, 3),
        "top5_slot2_share": round(top5_s2, 3),
        "top5_slot3_share": round(top5_s3, 3),
        "jaccard_1_2": round(j12, 3),
        "jaccard_1_3": round(j13, 3),
        "jaccard_2_3": round(j23, 3),
        "self_sandwich_X_Y_X": sandwich,
        "chain_2_to_next1": chain_2_to_1,
        "chain_3_to_next1": chain_3_to_1,
        "consecutive_same_slot1": same_s1_next,
        "top5_s1": c1.most_common(5),
        "top5_s2": c2.most_common(5),
        "top5_s3": c3.most_common(5),
    }
    print(f"\n  [{name}] n={len(segs)}, 3-slot={res['exact_3block_pct']}%, "
          f"uniq=({len(set1)},{len(set2)},{len(set3)}), "
          f"top5_share=({top5_s1:.2f},{top5_s2:.2f},{top5_s3:.2f}), "
          f"Jaccard(1-2={j12:.2f}, 1-3={j13:.2f}, 2-3={j23:.2f}), "
          f"X-Y-X={sandwich}, chain(2->1={chain_2_to_1}, 3->1={chain_3_to_1}), consec_s1={same_s1_next}")
    return res

def parse_thomson_atua_and_kings():
    """Extract Atua Matariri creation triads (Father, Mother, Offspring) and King list from Thomson 1891."""
    atua_segs = []
    atua_fp = os.path.join(THOMSON_DIR, "atua_matariri.html")
    if os.path.exists(atua_fp):
        raw = html.unescape(re.sub(r'<[^>]+>', '\n', open(atua_fp, errors="ignore").read()))
        for line in raw.splitlines():
            line = line.strip()
            if len(line) > 250 or "{" in line:
                continue
            m = re.search(r'^([^;,:]+?)[;,]?\s+ki\s*ai\s+ki\s*roto[;,]?\s+(?:ki\s*a\s+)?([^,;.]+?)[;,]?\s+(?:ka\s*pu|kapu)\s+(?:te|to|ta)?\s*([^.;]+)', line, re.I)
            if m:
                atua_segs.append([m.group(1).strip().lower(), m.group(2).strip().lower(), m.group(3).strip().lower()])

    kings = []
    kings_fp = os.path.join(THOMSON_DIR, "kings_genealogy.html")
    if os.path.exists(kings_fp):
        raw = html.unescape(re.sub(r'<[^>]+>', '\n', open(kings_fp, errors="ignore").read()))
        ord_re = re.compile(r'^(?:First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth|Thirteenth|Fourteenth|Fifteenth|Sixteenth|Seventeenth|Eighteenth|Nineteenth|Twentieth|Twenty-[a-z]+|Thirty-[a-z]+|Thirty|Forty-[a-z]+|Forty|Fifty-[a-z]+|Fifty)\.\s+([A-Za-z\-\s\']+?)\.?$')
        for line in raw.splitlines():
            m = ord_re.match(line.strip())
            if m:
                kings.append(m.group(1).strip().lower())
    king_segs = [[kings[i], "a", kings[i-1]] for i in range(1, len(kings))]
    return atua_segs, king_segs

def main():
    corpus = load_all_26()
    frag_hits = run_fuzzy_fragment_anchors(corpus)

    print("\n=== DIRECTED-GRAPH TOPOLOGY: I / Gv / T vs. RAPA NUI GENRES ===")
    topo = {}
    for tab in ["I", "G", "T"]:
        segs = extract_76_triads(corpus, tab)
        topo[f"Tablet_{tab}"] = analyze_topology(f"Tablet_{tab}", segs)

    atua_segs, king_segs = parse_thomson_atua_and_kings()
    if atua_segs:
        topo["Thomson_Atua_Matariri"] = analyze_topology("Thomson_Atua_Matariri", atua_segs)
    if king_segs:
        topo["Thomson_King_List"] = analyze_topology("Thomson_King_List", king_segs)

    os.makedirs(os.path.dirname(OUT_JSON) or ".", exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump({"fuzzy_fragment_anchors": frag_hits, "topology_comparison": topo}, f, indent=2)
    print(f"\nSaved -> {OUT_JSON}")

if __name__ == "__main__":
    main()
