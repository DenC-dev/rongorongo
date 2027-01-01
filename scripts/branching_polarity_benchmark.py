#!/usr/bin/env python3
"""
branching_polarity_benchmark.py
-------------------------------
Reproducible, zero-dependency pure-stdlib benchmark comparing Rongorongo's
inverted Harris branching-entropy polarity (BE_bwd >> BE_fwd) on DEDUP_10
against spoken Rapa Nui kaikai chants (natural, particle-stripped, and
particle-postfixed) plus matched typological script controls.

Usage:
  python3 scripts/branching_polarity_benchmark.py \
      --rongopy-zip path/to/rongopy_master.zip \
      --out-csv data/BRANCHING_POLARITY_BENCHMARK.csv
"""
import argparse
import collections
import csv
import math
import os
import random
import re
import zipfile

DEDUP_10 = ["A", "B", "C", "D", "E", "G", "H", "N", "R", "S"]
PARTICLES = {
    "te", "he", "e", "i", "ki", "o", "a", "ko", "ka", "ku",
    "mai", "atu", "ro", "ra", "ana", "hoki", "mo", "no", "na", "ta",
}
VOWELS = set("aeiou")


def clean_atom(tok: str) -> str:
    m = re.match(r"^0*(\d+)", tok.replace("!", "").replace("?", "").replace("*", "").strip())
    return m.group(1) if m else ""


def graphic_class(atom: str) -> str:
    if not atom.isdigit():
        return "UNK"
    n = int(atom)
    if n == 0:
        return "GAP"
    return "GEO" if n <= 99 else "FIG"


def load_dedup10_lines(zip_path: str):
    """Returns dict[tablet_id] -> list of lines, each line = list of blocks (list of atoms)."""
    tablets = {}
    with zipfile.ZipFile(zip_path) as zf:
        for tid in DEDUP_10:
            raw = zf.read(f"rongopy-master/ga_lstm/tablets/raw/{tid}.csv").decode("utf-8", "replace")
            lines = []
            for row in raw.splitlines():
                if "," not in row:
                    continue
                _, seq = row.split(",", 1)
                blocks = []
                for blk in seq.strip().split("-"):
                    atoms = [clean_atom(a) for a in re.split(r"[.:]+", blk) if clean_atom(a)]
                    atoms = [a for a in atoms if a != "0"]
                    if atoms:
                        blocks.append(atoms)
                if blocks:
                    lines.append(blocks)
            tablets[tid] = lines
    return tablets


def syllabify_rapanui(word: str):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return []
    syls = []
    i = 0
    while i < len(w):
        if w[i] in VOWELS:
            syls.append(w[i])
            i += 1
        else:
            if i + 1 < len(w) and w[i] == "n" and w[i + 1] == "g":
                onset = "ng"
                i += 2
            else:
                onset = w[i]
                i += 1
            if i < len(w) and w[i] in VOWELS:
                syls.append(onset + w[i])
                i += 1
            else:
                syls.append(onset)
    return syls


def load_kaikai_variants(zip_path: str):
    """Returns natural, particle-stripped, and particle-postfixed kaikai syllable blocks."""
    raw_lines = []
    with zipfile.ZipFile(zip_path) as zf:
        for fn in ("barthel.txt", "blixen.txt", "fischer.txt"):
            txt = zf.read(f"rongopy-master/rapa_nui_texts/{fn}").decode("utf-8", "replace")
            for line in txt.splitlines():
                line = line.strip()
                if not line or line.startswith("["):
                    continue
                words = [re.sub(r"[^a-z]", "", w.lower()) for w in line.split()]
                words = [w for w in words if w]
                if len(words) >= 2:
                    raw_lines.append(words)

    def to_syl_blocks(word_lines):
        out = []
        for wl in word_lines:
            blks = [syllabify_rapanui(w) for w in wl]
            blks = [b for b in blks if b]
            if len(blks) >= 2:
                out.append(blks)
        return out

    # 1. Natural kaikai
    nat = to_syl_blocks(raw_lines)

    # 2. Particle-stripped kaikai
    stripped_words = [[w for w in wl if w not in PARTICLES] for wl in raw_lines]
    stripped = to_syl_blocks(stripped_words)

    # 3. Postfixed-particle kaikai (attach preceding particles to the RIGHT of the next content word)
    postfixed = []
    for wl in raw_lines:
        blks = []
        pending = []
        for w in wl:
            if w in PARTICLES:
                pending.append(w)
            else:
                s = syllabify_rapanui(w)
                for p in pending:
                    s.extend(syllabify_rapanui(p))
                pending = []
                if s:
                    blks.append(s)
        if pending:
            s = []
            for p in pending:
                s.extend(syllabify_rapanui(p))
            if s:
                blks.append(s)
        if len(blks) >= 2:
            postfixed.append(blks)

    return nat, stripped, postfixed


def entropy(counter: dict) -> float:
    tot = sum(counter.values())
    if tot <= 0:
        return 0.0
    h = 0.0
    for c in counter.values():
        p = c / tot
        h -= p * math.log2(p)
    return h


def auroc_from_scores(pos_scores, neg_scores) -> float:
    if not pos_scores or not neg_scores:
        return 0.5
    combined = [(s, 1) for s in pos_scores] + [(s, 0) for s in neg_scores]
    combined.sort(key=lambda x: x[0])
    n_pos = len(pos_scores)
    n_neg = len(neg_scores)
    rank_sum = 0.0
    i = 0
    while i < len(combined):
        j = i
        while j < len(combined) and combined[j][0] == combined[i][0]:
            j += 1
        avg_rank = 0.5 * (i + 1 + j)
        for k in range(i, j):
            if combined[k][1] == 1:
                rank_sum += avg_rank
        i = j
    return (rank_sum - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def evaluate_branching_cv(groups_by_fold: dict, strata_filter=None):
    """
    Leave-one-fold-out evaluation of Harris forward branching entropy (BE_fwd),
    backward branching entropy (BE_bwd), and -PMI for recovering block boundaries.
    """
    fold_ids = sorted(groups_by_fold.keys())
    pos_fwd, neg_fwd = [], []
    pos_bwd, neg_bwd = [], []
    pos_pmi, neg_pmi = [], []

    for held in fold_ids:
        # Train n-gram tables on all other folds
        right_ctx = collections.defaultdict(collections.Counter)
        left_ctx = collections.defaultdict(collections.Counter)
        uni = collections.Counter()
        bi = collections.Counter()
        total_uni = 0
        total_bi = 0

        for fid in fold_ids:
            if fid == held:
                continue
            for line in groups_by_fold[fid]:
                flat = [a for blk in line for a in blk]
                for a in flat:
                    uni[a] += 1
                    total_uni += 1
                for i in range(len(flat) - 1):
                    a, b = flat[i], flat[i + 1]
                    right_ctx[a][b] += 1
                    left_ctx[b][a] += 1
                    bi[(a, b)] += 1
                    total_bi += 1

        h_right = {a: entropy(cnt) for a, cnt in right_ctx.items()}
        h_left = {b: entropy(cnt) for b, cnt in left_ctx.items()}

        # Evaluate on held-out fold
        for line in groups_by_fold[held]:
            flat = []
            is_boundary = []
            for b_idx, blk in enumerate(line):
                for a_idx, a in enumerate(blk):
                    flat.append(a)
                    if a_idx == len(blk) - 1 and b_idx < len(line) - 1:
                        is_boundary.append(1)
                    else:
                        is_boundary.append(0)
            for i in range(len(flat) - 1):
                a, b = flat[i], flat[i + 1]
                if strata_filter is not None:
                    if f"{graphic_class(a)}->{graphic_class(b)}" != strata_filter:
                        continue
                bf = h_right.get(a, 0.0)
                bb = h_left.get(b, 0.0)
                # -PMI (higher = weaker cohesion = more likely boundary)
                p_ab = (bi.get((a, b), 0) + 0.5) / (total_bi + 1.0)
                p_a = (uni.get(a, 0) + 0.5) / (total_uni + 1.0)
                p_b = (uni.get(b, 0) + 0.5) / (total_uni + 1.0)
                neg_pmi_val = -math.log2(p_ab / (p_a * p_b))

                if is_boundary[i] == 1:
                    pos_fwd.append(bf)
                    pos_bwd.append(bb)
                    pos_pmi.append(neg_pmi_val)
                else:
                    neg_fwd.append(bf)
                    neg_bwd.append(bb)
                    neg_pmi.append(neg_pmi_val)

    auroc_fwd = auroc_from_scores(pos_fwd, neg_fwd)
    auroc_bwd = auroc_from_scores(pos_bwd, neg_bwd)
    auroc_pmi = auroc_from_scores(pos_pmi, neg_pmi)
    return {
        "n_pos": len(pos_fwd),
        "n_neg": len(neg_fwd),
        "BE_fwd": auroc_fwd,
        "BE_bwd": auroc_bwd,
        "delta_BE": auroc_bwd - auroc_fwd,
        "neg_PMI": auroc_pmi,
    }


def make_synthetic_folds(mode: str, n_folds=10, lines_per_fold=18, blocks_per_line=35, seed=42):
    rng = random.Random(seed)
    roots = [f"R{i}" for i in range(110)]
    affixes = [f"S{i}" for i in range(12)]
    root_weights = [1.0 / ((i + 1) ** 0.85) for i in range(len(roots))]
    affix_weights = [1.0 / ((i + 1) ** 1.0) for i in range(len(affixes))]
    syls = [f"Y{i}" for i in range(50)]
    syl_weights = [1.0 / ((i + 1) ** 0.7) for i in range(len(syls))]
    # Fixed lexicon for syllabary
    lexicon = [rng.choices(syls, weights=syl_weights, k=rng.choice([1, 2, 2, 3])) for _ in range(400)]
    lex_weights = [1.0 / ((i + 1) ** 0.9) for i in range(len(lexicon))]

    folds = {}
    for f in range(n_folds):
        lines = []
        for _ in range(lines_per_fold):
            blks = []
            for _ in range(blocks_per_line):
                if mode == "LOGOGRAM_SUFFIX":
                    r = rng.choices(roots, weights=root_weights, k=1)[0]
                    k_suf = rng.choices([0, 1, 2], weights=[0.42, 0.43, 0.15], k=1)[0]
                    sufs = rng.choices(affixes, weights=affix_weights, k=k_suf)
                    blks.append([r] + sufs)
                elif mode == "PREFIX_STEM":
                    r = rng.choices(roots, weights=root_weights, k=1)[0]
                    k_pre = rng.choices([0, 1, 2], weights=[0.42, 0.43, 0.15], k=1)[0]
                    pres = rng.choices(affixes, weights=affix_weights, k=k_pre)
                    blks.append(pres + [r])
                elif mode == "CV_SYLLABARY":
                    blks.append(list(rng.choices(lexicon, weights=lex_weights, k=1)[0]))
            lines.append(blks)
        folds[f"F{f}"] = lines
    return folds


def split_into_folds(lines, n_folds=10):
    folds = {f"F{i}": [] for i in range(n_folds)}
    for idx, ln in enumerate(lines):
        folds[f"F{idx % n_folds}"].append(ln)
    return folds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rongopy-zip", required=True)
    ap.add_argument("--out-csv", default="")
    args = ap.parse_args()

    rr_tablets = load_dedup10_lines(args.rongopy_zip)
    kaikai_nat, kaikai_strip, kaikai_post = load_kaikai_variants(args.rongopy_zip)

    rows = []
    benchmarks = [
        ("Rongorongo DEDUP_10 (All Strata)", rr_tablets, None),
        ("Rongorongo DEDUP_10 (GEO->GEO only)", rr_tablets, "GEO->GEO"),
        ("Rongorongo DEDUP_10 (FIG->GEO only)", rr_tablets, "FIG->GEO"),
        ("Kaikai Rapa Nui (Natural)", split_into_folds(kaikai_nat), None),
        ("Kaikai Rapa Nui (Particles Stripped)", split_into_folds(kaikai_strip), None),
        ("Kaikai Rapa Nui (Particles Postfixed)", split_into_folds(kaikai_post), None),
        ("Synthetic: Logogram + Suffix (Maya/Sumerian-like)", make_synthetic_folds("LOGOGRAM_SUFFIX"), None),
        ("Synthetic: Prefix + Stem (Pre-verbal-like)", make_synthetic_folds("PREFIX_STEM"), None),
        ("Synthetic: Pure CV Syllabary (Lexicon)", make_synthetic_folds("CV_SYLLABARY"), None),
    ]

    print(f"{'Corpus / Control':50s} | {'BE_fwd':>6s} | {'BE_bwd':>6s} | {'Delta(B-F)':>10s} | {'-PMI':>6s} | {'Polarity'}")
    print("-" * 102)
    for label, folds, strata in benchmarks:
        res = evaluate_branching_cv(folds, strata_filter=strata)
        pol = "BACKWARD (Suffix-like)" if res["delta_BE"] > 0.03 else ("FORWARD (Prefix/Stem)" if res["delta_BE"] < -0.03 else "BALANCED")
        print(f"{label:50s} | {res['BE_fwd']:6.4f} | {res['BE_bwd']:6.4f} | {res['delta_BE']:+10.4f} | {res['neg_PMI']:6.4f} | {pol}")
        rows.append({"corpus": label, **res, "polarity": pol})

    if args.out_csv:
        os.makedirs(os.path.dirname(args.out_csv) or ".", exist_ok=True)
        with open(args.out_csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["corpus", "n_pos", "n_neg", "BE_fwd", "BE_bwd", "delta_BE", "neg_PMI", "polarity"])
            w.writeheader()
            w.writerows(rows)
        print(f"\nSaved CSV: {args.out_csv}")


if __name__ == "__main__":
    main()
