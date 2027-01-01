#!/usr/bin/env python3
"""
rongorongo_lab.py — Open-Source Computational Rongorongo Parser & Falsification Suite
=====================================================================================
Packages the core verified findings from Waves 1–61 of DenC-dev/rongorongo:
  1. Horley-2021 4-Slot Morphological Template Parser (Wave 54)
     [HEAD] -> Slot 1 Inner (270, 200, 600, 1, 256, 9)
            -> Slot 2 Medial (6, 10, 61, 62)
            -> Slot 3 Outer Final (3, 76, 5, 74, 711, 8, 52, 63)
  2. Verified Metoro (1874) Iconic Root + Rebus/Grammaticalized Suffix Lexicon (Waves 26, 57, 58)
  3. 5-Class Discourse Genre Classifier (Wave 59)
  4. Mandatory Falsification Control Engine: Fwd-vs-Bwd Directionality + Permutation Nulls

Usage:
  python3 rongorongo_lab.py --parse "200.6.3-600.1.3-700.76-40.3"
  python3 rongorongo_lab.py --self-test
"""

import argparse
import json
import math
import random
import re
from collections import Counter
from typing import Dict, List, Tuple

# Verified Wave 41 & Wave 54 Morphological Sets (Horley 2021 sign IDs)
LEFT_LOCKS = {"200", "600", "4", "381", "66", "226", "290", "45", "60", "260", "270", "67", "739", "230"}
RIGHT_LOCKS = {"6", "10", "3", "9", "62", "61", "63", "69", "74", "52", "76", "678", "77", "711", "999", "770"}

SLOT1_INNER = {"270", "200", "600", "1", "256", "9"}
SLOT2_MEDIAL = {"6", "10", "61", "62"}
SLOT3_OUTER = {"3", "76", "5", "74", "711", "8", "52", "63"}

# Verified Wave 26 CMH Metoro Pictorial Labels + Wave 57/58 Structural Roles
# Note: italicized Metoro words are iconic/pictorial labels, NOT proven phonetic readings.
METORO_GLOSS = {
    "1": "henua (Metoro; falsified as te)",
    "2": "maitaki (good/clean)",
    "2a": "mata (eye/face)",
    "3": "maro (banner -> RITUAL_SUFFIX)",
    "4": "opener_root",
    "5": "tea/hau (Metoro -> EARLY_OUTER)",
    "6": "rima (hand/five -> MEDIAL_CONCORD)",
    "7": "rei (pectoral)",
    "8": "ahi/ra'a (Metoro -> SLOT3_GEO_MARKER)",
    "9": "ragi (sky/call -> INNER_CONCORD)",
    "10": "BOUND_INANIMATE",
    "25": "pure (shell/prayer)",
    "40": "marama (moon/light)",
    "52": "matagi (wind -> OUTER_MARKER)",
    "57": "hoea (paddle)",
    "60": "vae (leg/foot)",
    "63": "toki (adze -> ANTHRO_OUTER)",
    "67": "niu (coconut)",
    "70": "PRE_NOMINAL_OPENER",
    "76": "raua (leaf -> ANIMATE_DELIMITER)",
    "77": "haati (break)",
    "200": "tangata (person/figure)",
    "280": "honu (turtle)",
    "381": "kiore (rat/figure)",
    "522": "ariki (chief)",
    "600": "manu (bird)",
    "678": "vaero (tail)",
    "700": "ika (fish)",
    "755": "tara (spine/tern)",
    "760": "moko/rau/hei (lizard/leaf)",
}

# Concord z-scores updated to DEDUP_10 (dropping parallel copies K, P, Q).
SUFFIX_PARADIGM = {
    "3":  "Slot3_Outer · Chant-Concord (Universal, DEDUP_10 d1 z=+9.57, d2 z=+6.23)",
    "10": "Slot2_Medial · Chant-Concord (Inanimate, DEDUP_10 d1 z=+6.87, d2 z=+5.26)",
    "6":  "Slot2_Medial · Couplet-Concord (Geo-lean, DEDUP_10 d1 z=+1.11, d2 z=+4.72)",
    "40": "Outer · Adjacent-Concord (Universal, DEDUP_10 d1 z=+3.33)",
    "9":  "Slot1_Inner · Adjacent-Concord (Universal, DEDUP_10 d1 z=+2.71; 9->5 is 4:0 uniq n.s.)",
    "1":  "Slot1_Inner · Class-Locked Anthro (Non-Chaining, DEDUP_10 d1 z=-1.92; 1->3 is 4:1 uniq n.s.)",
    "63": "Slot3_Outer · Class-Locked Anthro (Terminal, DEDUP_10 d1 z=+2.51, d2 z=+2.24)",
    "76": "Slot3_Outer · Animate Delimiter (DEDUP_10 d1 z=-1.39, d2 z=-1.64)",
    "8":  "Slot3_Outer · Class-Locked Geo (Metoro: ahi/ra'a; phonetic ai unverified)",
    "52": "Slot3_Outer · Universal Isolated Marker (DEDUP_10 d1 z=-0.84)",
    "5":  "Slot3_Outer · Line-Early Geo Marker (Metoro: tea/hau; phonetic hau unverified)",
}


def normalize_sign(tok: str) -> str:
    clean = re.sub(r"[!?*()]", "", tok.strip())
    m = re.match(r"^0*(\d+)([a-zA-Z]*)$", clean)
    if not m or m.group(1) == "0":
        return ""
    return m.group(1) + m.group(2).lower()


def head_class(sign: str) -> str:
    m = re.match(r"^(\d+)", sign)
    if not m:
        return "OTHER"
    n = int(m.group(1))
    if 1 <= n <= 99:
        return "GEOMETRIC"
    if 200 <= n <= 599:
        return "ANTHRO"
    if 600 <= n <= 799:
        return "FAUNA"
    return "OTHER"


def slot_label(sign: str) -> str:
    if sign in SLOT1_INNER:
        return "SLOT1_INNER"
    if sign in SLOT2_MEDIAL:
        return "SLOT2_MEDIAL"
    if sign in SLOT3_OUTER:
        return "SLOT3_OUTER"
    return "UNASSIGNED_MOD"


def parse_block(block_str: str) -> Dict:
    raw_parts = [normalize_sign(x) for x in re.split(r"[.:]+", block_str.strip()) if x]
    parts = [p for p in raw_parts if p]
    if not parts:
        return {"raw": block_str, "valid": False}
    head = parts[0]
    tail = parts[1:]
    slots = [slot_label(s) for s in tail]
    # Check Wave 54 monotonic slot order (Slot1 <= Slot2 <= Slot3)
    rank = {"SLOT1_INNER": 1, "SLOT2_MEDIAL": 2, "SLOT3_OUTER": 3}
    ranked = [rank[sl] for sl in slots if sl in rank]
    template_ok = all(ranked[i] <= ranked[i + 1] for i in range(len(ranked) - 1))
    # Check Wave 42 HEAD->SUFF directionality
    lr_ok = not (head in RIGHT_LOCKS and any(t in LEFT_LOCKS for t in tail))
    outer = tail[-1] if tail else None
    return {
        "block": ".".join(parts),
        "head": head,
        "head_class": head_class(head),
        "head_gloss": METORO_GLOSS.get(head, f"SIGN_{head}"),
        "suffixes": [
            {
                "sign": s,
                "slot": slot_label(s),
                "gloss": METORO_GLOSS.get(s, f"SIGN_{s}"),
                "paradigm": SUFFIX_PARADIGM.get(s, "Unclassified"),
            }
            for s in tail
        ],
        "outer_suffix": outer,
        "template_valid": template_ok and lr_ok,
    }


def classify_sequence(seq_str: str) -> Dict:
    blocks = [parse_block(g) for g in seq_str.strip().split("-") if g.strip()]
    blocks = [b for b in blocks if b.get("block")]
    n = len(blocks)
    if n == 0:
        return {"n_blocks": 0, "genre": "EMPTY", "blocks": []}
    outs = Counter(b["outer_suffix"] for b in blocks if b["outer_suffix"])
    bstrs = [b["block"] for b in blocks]
    rep = (
        sum(1 for i in range(n - 1) if bstrs[i] == bstrs[i + 1])
        + sum(1 for i in range(n - 2) if bstrs[i] == bstrs[i + 2])
    ) / max(1, n - 1)
    if outs["76"] / n >= 0.08:
        genre = "ANIMATE_ROSTER_76"
    elif outs["3"] / n >= 0.08:
        genre = "RITUAL_CHANT_3"
    elif outs["10"] / n >= 0.08:
        genre = "INANIMATE_INVENTORY_10"
    elif rep >= 0.12:
        genre = "PARALLEL_COUPLET_HYMN"
    else:
        genre = "NARRATIVE_PROSE"
    valid_rate = sum(1 for b in blocks if b["template_valid"]) / n
    return {
        "n_blocks": n,
        "genre": genre,
        "template_validity_pct": round(100.0 * valid_rate, 1),
        "couplet_repeat_rate": round(rep, 4),
        "blocks": blocks,
    }


def falsification_fwd_vs_bwd_test(
    token_lines: List[List[str]],
    mapping: Dict[str, str],
    ref_bigram_logp: Dict[Tuple[str, str], float],
    default_logp: float = -10.0,
    n_shuffles: int = 200,
) -> Dict:
    """
    Mandatory Directionality + Permutation Falsification Control:
    A phonetic mapping PASSES only if:
      1) Forward score > Backward score (Fwd - Bwd > 0), AND
      2) Forward score beats randomized mapping permutations (p < 0.05).
    """
    def score_lines(lines, mp):
        tot, cnt = 0.0, 0
        for ln in lines:
            mapped = [mp[t] for t in ln if t in mp]
            for i in range(len(mapped) - 1):
                tot += ref_bigram_logp.get((mapped[i], mapped[i + 1]), default_logp)
                cnt += 1
        return tot / max(1, cnt)

    fwd = score_lines(token_lines, mapping)
    bwd = score_lines([list(reversed(ln)) for ln in token_lines], mapping)
    keys = list(mapping.keys())
    vals = list(mapping.values())
    rng = random.Random(42)
    nulls = []
    for _ in range(n_shuffles):
        cp = list(vals)
        rng.shuffle(cp)
        nulls.append(score_lines(token_lines, dict(zip(keys, cp))))
    p_val = (1 + sum(1 for x in nulls if x >= fwd)) / (n_shuffles + 1)
    verdict = "PASS" if (fwd > bwd and p_val < 0.05) else "FALSIFIED_OR_NULL"
    return {
        "fwd_logp": round(fwd, 4),
        "bwd_logp": round(bwd, 4),
        "fwd_minus_bwd": round(fwd - bwd, 4),
        "perm_p": round(p_val, 4),
        "verdict": verdict,
    }


def run_self_test() -> None:
    sample = "200.6.3-600.1.3-280.63-70-200.6.3-600.1.3"
    res = classify_sequence(sample)
    assert res["n_blocks"] == 6, f"Expected 6 blocks, got {res['n_blocks']}"
    assert res["genre"] == "RITUAL_CHANT_3", f"Expected RITUAL_CHANT_3, got {res['genre']}"
    assert res["template_validity_pct"] == 100.0, f"Expected 100% valid, got {res['template_validity_pct']}"
    # Verify violated template detection (Slot 3 before Slot 1)
    bad = parse_block("200.3.1")
    assert bad["template_valid"] is False, "Expected Slot3->Slot1 order to be flagged invalid"
    # Verify Fwd vs Bwd falsification engine catches asymmetric vs symmetric sequences
    toy_lines = [["a", "b", "c", "d", "e", "f"] * 3]
    toy_map = {"a": "ko", "b": "te", "c": "ariki", "d": "nui", "e": "o", "f": "rapa"}
    toy_lm = {("ko", "te"): -0.4, ("te", "ariki"): -0.4, ("ariki", "nui"): -0.4, ("nui", "o"): -0.4, ("o", "rapa"): -0.4, ("rapa", "ko"): -0.4}
    audit = falsification_fwd_vs_bwd_test(toy_lines, toy_map, toy_lm, n_shuffles=100)
    assert audit["verdict"] == "PASS", f"Expected PASS on directional toy test, got {audit}"
    print("rongorongo_lab.py self-test PASSED (parser, 4-slot validator, genre classifier, Fwd/Bwd control).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Rongorongo Computational Lab CLI (Waves 1-61)")
    ap.add_argument("--parse", type=str, help="Dash-separated Rongorongo glyph sequence (e.g. '200.6.3-600.1.3')")
    ap.add_argument("--self-test", action="store_true", help="Run built-in unit tests")
    args = ap.parse_args()
    if args.self_test:
        run_self_test()
    elif args.parse:
        print(json.dumps(classify_sequence(args.parse), indent=2))
    else:
        run_self_test()
