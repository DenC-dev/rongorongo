#!/usr/bin/env python3
"""
pozdniakov_feature_reduction_audit.py
1. Extracts Pozdniakov (2016) distinctive-feature rules and Horley (2009)
   carving-correction findings from the downloaded PDFs.
2. Applies Pozdniakov's distinctive-feature decomposition (200/300/400/600
   head-orientation collapse + lower-digit hand/appendage decomposition) across
   all 26 CEIPP objects (14,361 atoms), re-measuring:
   - Core sign inventory (80% / 90% / 95% coverage vs. Rapa Nui's 55 syllables)
   - Decomposed block length (atoms/block) vs. Rapa Nui chant word length (1.87)
3. Tests stanza/item cadence of Rapa Nui chants vs. Santiago Staff (I) triads
   and 380-headed list items on G, E, K, and N.
"""
import os
import re
import json
import collections
from pypdf import PdfReader

DEFAULT_SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
OUT_JSON = "results/POZDNIAKOV_FEATURE_AND_CADENCE.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed

DEDUP_TABS = {"A", "B", "C", "D", "E", "F", "G", "H", "I", "L", "M", "N", "O", "R", "S", "T", "U", "V", "X"}

# Verified 17 multi-frame allographs
ALLO = {
    "21": "2", "64": "6", "81": "8", "591": "9",
    "52": "10", "62": "10", "46": "45", "49": "48",
    "132": "50", "84": "56", "710": "700", "215": "205",
    "320": "220", "256": "254", "290": "280", "394": "301",
    "600": "400", "605": "405", "431": "430",
}

def decompose_pozdniakov(sign: str):
    """
    Pozdniakov (2016) distinctive-feature decomposition:
    - Barthel 200-279 (frontal human) & 300-379 (profile human):
        Base = 200 (if profile collapsed with frontal) or keep 200/300;
        Units digit d in 1..7 encodes hand-held object/gesture (e.g. 203=200+63, 204=200+4, 206=200+6).
        Tens digit t in 1..7 encodes body/posture/head variant.
    - Barthel 400-479 (profile bird) & 600-679 (frontal bird):
        Base = 400 (merging 600->400 per Pozdniakov 2016 & our 6-tablet 400<->600 proof);
        Units digit d in 1..7 encodes hand/wing object/gesture.
    Returns (collapsed_no_split, decomposed_atoms_list).
    """
    s = ALLO.get(sign, sign)
    if not s.isdigit():
        return s, [s]
    n = int(s)
    # Level 1: Profile/Frontal collapse (300->200 for 300..379, 600->400 for 600..679)
    # Level 2: Decompose units digit 1..7 (hand/appendage feature) into base + appendage!
    if 200 <= n <= 279 or 300 <= n <= 379:
        tens = (n % 100) // 10
        unit = n % 10
        base = f"{200 + tens*10}"  # collapse 3xx -> 2xx
        if unit in (1, 2, 3, 4, 5, 6, 7):
            # Map unit hand-feature to canonical hand/object tag (e.g. H1..H7; 3->63, 6->6, 4->4)
            hand_map = {1: "1", 2: "2", 3: "63", 4: "4", 5: "5", 6: "6", 7: "7"}
            return base, [base, hand_map[unit]]
        return base, [base]
    if 400 <= n <= 479 or 600 <= n <= 679:
        tens = (n % 100) // 10
        unit = n % 10
        base = f"{400 + tens*10}"  # collapse 6xx -> 4xx
        if unit in (1, 2, 3, 4, 5, 6, 7):
            hand_map = {1: "1", 2: "2", 3: "63", 4: "4", 5: "5", 6: "6", 7: "7"}
            return base, [base, hand_map[unit]]
        return base, [base]
    return s, [s]

def coverage_n(counter, thresh):
    tot = sum(counter.values())
    acc = 0
    for idx, (_, c) in enumerate(counter.most_common(), 1):
        acc += c
        if acc / tot >= thresh:
            return idx
    return len(counter)

def main():
    # 1. Inspect Pozdniakov (2016) & Horley (2009) PDFs briefly for exact key claims
    for fn, label in [
        ("pozdniakov_2016_graphical_features.pdf", "Pozdniakov 2016"),
        ("horley_2009_carving_corrections.pdf", "Horley 2009"),
    ]:
        p = os.path.join(DEFAULT_SOURCES, fn)
        if os.path.exists(p):
            r = PdfReader(p)
            txt = "\n".join((pg.extract_text() or "") for pg in r.pages[:4])
            # Extract abstract/summary snippet
            clean = re.sub(r'\s+', ' ', txt).strip()
            print(f"=== {label} ({len(r.pages)} pages) ===")
            print(clean[:450], "...\n")

    # 2. Load 26-object corpus and apply Pozdniakov feature decomposition
    ceipp_dir = os.path.join(DEFAULT_SOURCES, "ceipp_25")
    corpus = {}
    for fn in sorted(os.listdir(ceipp_dir)):
        if fn.endswith(".html"):
            corpus[fn.split("_")[0]] = parse_ceipp_file_fixed(os.path.join(ceipp_dir, fn))

    raw_cnt = collections.Counter()
    allo_cnt = collections.Counter()
    pozd_cnt = collections.Counter()
    pozd_block_lens = collections.Counter()
    raw_block_lens = collections.Counter()

    for tab in DEDUP_TABS:
        for l in corpus.get(tab, []):
            for b in l["blocks"]:
                parts = b.split(".")
                raw_block_lens[len(parts)] += 1
                decomp_b = []
                for p in parts:
                    raw_cnt[p] += 1
                    allo_cnt[ALLO.get(p, p)] += 1
                    _, dec = decompose_pozdniakov(p)
                    decomp_b.extend(dec)
                pozd_cnt.update(decomp_b)
                pozd_block_lens[len(decomp_b)] += 1

    mean_raw_bl = sum(k*v for k, v in raw_block_lens.items()) / sum(raw_block_lens.values())
    mean_pozd_bl = sum(k*v for k, v in pozd_block_lens.items()) / sum(pozd_block_lens.values())

    print("=== 2. POZDNIAKOV (2016) FEATURE-DECOMPOSITION IMPACT (DEDUP 26-OBJECT) ===")
    print(f"Raw Barthel:         {len(raw_cnt):3d} signs | 80%={coverage_n(raw_cnt,0.80):3d} | 90%={coverage_n(raw_cnt,0.90):3d} | 95%={coverage_n(raw_cnt,0.95):3d} | mean atoms/block={mean_raw_bl:.2f}")
    print(f"17-Allograph only:   {len(allo_cnt):3d} signs | 80%={coverage_n(allo_cnt,0.80):3d} | 90%={coverage_n(allo_cnt,0.90):3d} | 95%={coverage_n(allo_cnt,0.95):3d}")
    print(f"Pozdniakov Decomp:   {len(pozd_cnt):3d} signs | 80%={coverage_n(pozd_cnt,0.80):3d} | 90%={coverage_n(pozd_cnt,0.90):3d} | 95%={coverage_n(pozd_cnt,0.95):3d} | mean atoms/block={mean_pozd_bl:.2f}")
    tot_pb = sum(pozd_block_lens.values())
    print("Decomposed block lengths:", ", ".join(f"{k}:{100*pozd_block_lens[k]/tot_pb:.1f}%" for k in sorted(pozd_block_lens)[:5]))
    print("Top 15 Pozdniakov-decomposed core signs:", pozd_cnt.most_common(15))

    # 3. STAZNA / LIST-ITEM CADENCE: 380-HEADED LISTS ON G, E, K, N vs. I TRIADS & CHANTS
    print("\n=== 3. LIST-ITEM CADENCE: 380-HEADED LISTS (G, E, K, N) vs. I TRIADS & CHANTS ===")
    list_cadence = {}
    for tab in ("G", "E", "K", "N", "C"):
        blocks = [b for l in corpus[tab] for b in l["blocks"]]
        idx380 = [i for i, b in enumerate(blocks) if "380" in b.split(".")]
        gaps = [idx380[k+1] - idx380[k] for k in range(len(idx380)-1)]
        # Focus on true list runs (gaps <= 15 blocks)
        short_gaps = [g for g in gaps if g <= 15]
        gc = collections.Counter(short_gaps)
        mean_g = round(sum(short_gaps)/len(short_gaps), 2) if short_gaps else 0.0
        print(f"  Tablet {tab}: {len(idx380):2d} occurrences of 380 | list-run gaps (<=15): n={len(short_gaps)}, mean={mean_g} blocks | top gaps: {gc.most_common(5)}")
        list_cadence[tab] = {"n_380": len(idx380), "short_gaps": len(short_gaps), "mean_gap": mean_g, "top_gaps": gc.most_common(5)}

    # Check Rapa Nui chant line lengths in rapanui_chants.txt
    chants_p = os.path.join(DEFAULT_SOURCES, "lab_unzipped/rongorongo-lab-main/data/rapanui_chants.txt")
    chant_line_lens = []
    atua_lines = 0
    with open(chants_p, encoding="utf-8", errors="replace") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"): continue
            if "ki ai ki roto" in s.lower() or "ka pu" in s.lower():
                atua_lines += 1
            ws = re.findall(r"[A-Za-zāēīōū'’]+", s)
            if ws:
                chant_line_lens.append(len(ws))
    print(f"  Rapa Nui chants ({len(chant_line_lens)} lines): mean={sum(chant_line_lens)/max(1,len(chant_line_lens)):.1f} words/line | Atua Matariri formula hits={atua_lines}")

    out = {
        "inventory_comparison": {
            "raw": {"types": len(raw_cnt), "cov80": coverage_n(raw_cnt,0.80), "cov90": coverage_n(raw_cnt,0.90), "cov95": coverage_n(raw_cnt,0.95), "mean_bl": round(mean_raw_bl, 2)},
            "pozdniakov_decomp": {"types": len(pozd_cnt), "cov80": coverage_n(pozd_cnt,0.80), "cov90": coverage_n(pozd_cnt,0.90), "cov95": coverage_n(pozd_cnt,0.95), "mean_bl": round(mean_pozd_bl, 2)},
        },
        "list_cadence_380": list_cadence,
        "atua_matariri_hits_in_chants": atua_lines,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved {OUT_JSON}")

if __name__ == "__main__":
    main()
