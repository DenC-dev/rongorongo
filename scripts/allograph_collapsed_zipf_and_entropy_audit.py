#!/usr/bin/env python3
"""
allograph_collapsed_zipf_and_entropy_audit.py
---------------------------------------------
Wave 67 (Frontier Wave 6) Audit 2:
Information-theoretic script typology after verified allograph collapse and
optional-suffix stripping across DEDUP_TABS, directly benchmarked against
pure Rapa Nui oral texts (7,190 words & syllables):
  1. Effective vocabulary coverage (V_80, V_90, V_95, V_99),
  2. Unigram entropy H1, conditional bigram entropy H2 = H(X_t | X_{t-1}),
     and Markov redundancy R = 1 - H2/H1,
  3. Zipf power-law exponent alpha (OLS on log-rank vs log-freq for ranks 5..80),
  4. Length-independent Moving-Average Type-Token Ratio (MATTR-500).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/allograph_collapsed_zipf_and_entropy_audit.py
"""
import collections
import json
import math
import os
import re
import statistics

from phonetic_complement_and_rebus_audit import (
    CEIPP_DIR,
    DEDUP_TABS,
    parse_ceipp_file_fixed,
)
from stem_paradigm_kober_grid_audit import (
    canon_atom,
    split_stem_suffix,
)
from rapanui_oral_corpus_semantic_audit import load_expanded_rapanui_oral_tokens

OUT_JSON = "results/ALLOGRAPH_COLLAPSED_ZIPF_AND_ENTROPY_AUDIT.json"


def syllabify_rapanui(word: str):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return []
    return re.findall(r"(?:ng|[ptkmnrvhf])?[aeiou]", w)


def load_rapanui_words():
    sources = load_expanded_rapanui_oral_tokens()
    words = []
    for k in ("rapanui_chants", "rochal_recitations", "thomson_1891_chants"):
        words.extend(sources.get(k, []))
    return words


def compute_metrics(stream):
    n = len(stream)
    if n < 50:
        return None
    uni = collections.Counter(stream)
    bi = collections.Counter((stream[i], stream[i + 1]) for i in range(n - 1))

    h1 = -sum((c / n) * math.log2(c / n) for c in uni.values())
    n_bi = n - 1
    h_joint = -sum((c / n_bi) * math.log2(c / n_bi) for c in bi.values())
    h2 = h_joint - h1
    redundancy = 1.0 - (h2 / h1) if h1 > 0 else 0.0

    ranked = [c for _, c in uni.most_common()]
    cum = 0
    v80 = v90 = v95 = v99 = len(ranked)
    for idx, c in enumerate(ranked, 1):
        cum += c
        frac = cum / n
        if v80 == len(ranked) and frac >= 0.80:
            v80 = idx
        if v90 == len(ranked) and frac >= 0.90:
            v90 = idx
        if v95 == len(ranked) and frac >= 0.95:
            v95 = idx
        if v99 == len(ranked) and frac >= 0.99:
            v99 = idx

    hi = min(80, len(ranked))
    xs = [math.log(r) for r in range(5, hi + 1)]
    ys = [math.log(ranked[r - 1]) for r in range(5, hi + 1)]
    if len(xs) >= 10:
        mx, my = statistics.mean(xs), statistics.mean(ys)
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = sum((x - mx) ** 2 for x in xs)
        alpha = -num / den if den > 0 else 0.0
    else:
        alpha = None

    win = min(500, n)
    ttrs = []
    for start in range(0, n - win + 1, 50):
        ttrs.append(len(set(stream[start : start + win])) / win)
    mattr = statistics.mean(ttrs) if ttrs else len(uni) / n

    return {
        "n_tokens": n,
        "vocab_types": len(uni),
        "V_80": v80,
        "V_90": v90,
        "V_95": v95,
        "V_99": v99,
        "H1_unigram_bits": round(h1, 3),
        "H2_cond_bigram_bits": round(h2, 3),
        "redundancy_1_minus_H2_H1": round(redundancy, 4),
        "zipf_alpha_r5_80": round(alpha, 3) if alpha is not None else None,
        "MATTR_500": round(mattr, 4),
    }


def main():
    raw_atoms = []
    canon_atoms = []
    raw_blocks = []
    canon_blocks = []
    stripped_stems = []

    for tab in DEDUP_TABS:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        for l in parse_ceipp_file_fixed(fp):
            for b in l["blocks"]:
                ra = [a for a in b.split(".") if a and a != "0"]
                if not ra:
                    continue
                ca = [canon_atom(a) for a in ra]
                st, _ = split_stem_suffix(ca)
                raw_atoms.extend(ra)
                canon_atoms.extend(ca)
                raw_blocks.append(".".join(ra))
                canon_blocks.append(".".join(ca))
                stripped_stems.append(st)

    rn_words = load_rapanui_words()
    rn_sylls = [sy for w in rn_words for sy in syllabify_rapanui(w)]

    out = {
        "rongorongo_raw_atoms": compute_metrics(raw_atoms),
        "rongorongo_canon_atoms": compute_metrics(canon_atoms),
        "rongorongo_raw_blocks": compute_metrics(raw_blocks),
        "rongorongo_canon_blocks": compute_metrics(canon_blocks),
        "rongorongo_stripped_stems": compute_metrics(stripped_stems),
        "rapanui_oral_words": compute_metrics(rn_words),
        "rapanui_oral_syllables": compute_metrics(rn_sylls),
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== WAVE 67.2: ALLOGRAPH-COLLAPSED ZIPF & ENTROPY TYPOLOGY ===")
    for name, m in out.items():
        if m:
            print(f"  {name:28s}: N={m['n_tokens']:5d} V={m['vocab_types']:4d} V90={m['V_90']:3d} | H1={m['H1_unigram_bits']:5.2f} H2={m['H2_cond_bigram_bits']:5.2f} R={m['redundancy_1_minus_H2_H1']:.3f} | alpha={m['zipf_alpha_r5_80']} | MATTR500={m['MATTR_500']:.4f}")


if __name__ == "__main__":
    main()
