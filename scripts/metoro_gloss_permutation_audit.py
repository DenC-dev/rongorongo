#!/usr/bin/env python3
"""
metoro_gloss_permutation_audit.py
---------------------------------
Controlled, reproducible pure-stdlib permutation test of Metoro Tau'a Ure's
1869 chant descriptions (Jaussen 1893; Barthel 1958, 1963; Table 10.2 in
Valerio 2024, OUP, pp. 197-198) against DEDUP_10 + Rapa Nui kaikai chants.

Controls enforced:
  1. DEDUP_10 only (excludes duplicate tablets K, P, Q) + UNIQUE_TYPES reporting.
  2. Graphic-class-stratified 1,000x permutation null (FIG glosses permute only
     within FIG signs; GEO glosses permute only within GEO signs) alongside
     unrestricted 1,000x permutation null.
  3. Three matched granularity tests:
     (a) Word-level bigram log-likelihood (Fwd vs. Bwd) on strict Valerio
         Table 10.2 Metoro set (20 signs) and extended Jaussen/Metoro set (25 signs).
     (b) Acrophonic / first-syllable rebus test (Fwd vs. Bwd) against kaikai
         syllable bigrams.
     (c) Spearman rank correlation between DEDUP_10 sign frequencies and kaikai
         word frequencies of Metoro's glosses.

Usage:
  python3 scripts/metoro_gloss_permutation_audit.py \
      --rongopy-zip path/to/rongopy_master.zip
"""
import argparse
import collections
import json
import math
import random
import re
import zipfile

DEDUP_10 = ["A", "B", "C", "D", "E", "G", "H", "N", "R", "S"]
VOWELS = set("aeiou")

# Strict Valerio (2024, Table 10.2, pp. 197-198) Metoro descriptions (primary lexical headword)
METORO_TABLE10_2 = {
    "3": "maro",
    "8": "raa",
    "9": "rangi",
    "10": "huki",
    "30": "kihikihi",
    "38": "hakapekanga",
    "40": "marama",
    "41": "marama",
    "44": "kava",
    "59": "hau",
    "74": "hua",
    "77": "viri",
    "78": "viri",
    "79": "viri",
    "81": "ahi",
    "280": "honu",
    "290": "ariki",
    "315": "tangata",
    "378": "tangata",
    "381": "tangata",
    "390": "ariki",
    "600": "manu",
    "711": "ika",
}

# Extended Jaussen (1893) / Barthel (1958) core iconic Metoro glosses (+5 core signs)
METORO_EXTENDED = dict(METORO_TABLE10_2)
METORO_EXTENDED.update({
    "1": "henua",
    "6": "rima",
    "70": "vai",
    "200": "tangata",
    "700": "ika",
})


def norm_word(w: str) -> str:
    w = re.sub(r"[^a-z]", "", w.lower())
    # Normalize older Rapanui 'g' (= velar nasal /ng/) to 'ng' for consistent matching
    w = re.sub(r"(?<!n)g", "ng", w)
    return w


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


def first_syllable(word: str) -> str:
    w = norm_word(word)
    if not w:
        return ""
    if w[0] in VOWELS:
        return w[0]
    if w.startswith("ng"):
        return "ng" + (w[2] if len(w) > 2 and w[2] in VOWELS else "")
    return w[0] + (w[1] if len(w) > 1 and w[1] in VOWELS else "")


def syllabify_rapanui(word: str):
    w = norm_word(word)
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


def load_dedup10(zip_path: str):
    """Returns list of lines, each line = list of blocks (list of atoms)."""
    lines = []
    with zipfile.ZipFile(zip_path) as zf:
        for tid in DEDUP_10:
            raw = zf.read(f"rongopy-master/ga_lstm/tablets/raw/{tid}.csv").decode("utf-8", "replace")
            for row in raw.splitlines():
                if "," not in row:
                    continue
                _, seq = row.split(",", 1)
                blks = []
                for blk in seq.strip().split("-"):
                    atoms = [clean_atom(a) for a in re.split(r"[.:]+", blk) if clean_atom(a)]
                    atoms = [a for a in atoms if a not in ("0", "999")]
                    if atoms:
                        blks.append(atoms)
                if blks:
                    lines.append(blks)
    return lines


def load_kaikai_models(zip_path: str):
    w_uni = collections.Counter()
    w_bi = collections.Counter()
    s_uni = collections.Counter()
    s_bi = collections.Counter()
    with zipfile.ZipFile(zip_path) as zf:
        for fn in ("barthel.txt", "blixen.txt", "fischer.txt"):
            txt = zf.read(f"rongopy-master/rapa_nui_texts/{fn}").decode("utf-8", "replace")
            for line in txt.splitlines():
                words = [norm_word(w) for w in re.findall(r"[a-zA-Z']+", line) if norm_word(w)]
                for w in words:
                    w_uni[w] += 1
                for i in range(len(words) - 1):
                    w_bi[(words[i], words[i + 1])] += 1
                syls = [sy for w in words for sy in syllabify_rapanui(w)]
                for sy in syls:
                    s_uni[sy] += 1
                for i in range(len(syls) - 1):
                    s_bi[(syls[i], syls[i + 1])] += 1
    return w_uni, w_bi, s_uni, s_bi


def extract_pairs(lines, mapping, mode="all_adjacent"):
    """
    Extracts adjacent mapped sign pairs:
      - 'all_adjacent': flattened atom stream per line
      - 'within_block': only within compound blocks
    Returns (token_pairs, unique_pairs).
    """
    tok_pairs = []
    for blks in lines:
        if mode == "within_block":
            for blk in blks:
                for i in range(len(blk) - 1):
                    if blk[i] in mapping and blk[i + 1] in mapping:
                        tok_pairs.append((blk[i], blk[i + 1]))
        else:
            flat = [a for blk in blks for a in blk]
            for i in range(len(flat) - 1):
                if flat[i] in mapping and flat[i + 1] in mapping:
                    tok_pairs.append((flat[i], flat[i + 1]))
    return tok_pairs, sorted(set(tok_pairs))


def score_pairs_ll(pairs, mapping, uni, bi, alpha=0.01):
    """Mean add-alpha smoothed bigram log-likelihood for Fwd vs. Bwd."""
    if not pairs:
        return {"n": 0, "fwd_ll": None, "bwd_ll": None, "diff": None, "fwd_hits": 0, "bwd_hits": 0}
    V = max(len(uni), 1)
    fwd_ll = bwd_ll = 0.0
    fwd_hits = bwd_hits = 0
    for a, b in pairs:
        wa, wb = mapping[a], mapping[b]
        ca = uni[wa]
        cb = uni[wb]
        c_ab = bi[(wa, wb)]
        c_ba = bi[(wb, wa)]
        if c_ab > 0:
            fwd_hits += 1
        if c_ba > 0:
            bwd_hits += 1
        fwd_ll += math.log((c_ab + alpha) / (ca + alpha * V))
        bwd_ll += math.log((c_ba + alpha) / (cb + alpha * V))
    n = len(pairs)
    return {
        "n": n,
        "fwd_ll": round(fwd_ll / n, 4),
        "bwd_ll": round(bwd_ll / n, 4),
        "diff": round((fwd_ll - bwd_ll) / n, 4),
        "fwd_hits": fwd_hits,
        "bwd_hits": bwd_hits,
    }


def perm_test(pairs, mapping, uni, bi, n_perm=1000, seed=42, stratify_class=True):
    obs = score_pairs_ll(pairs, mapping, uni, bi)
    if obs["n"] == 0:
        return {**obs, "emp_p_diff": None, "emp_p_fwd": None}

    rng = random.Random(seed)
    keys = sorted(mapping.keys())
    fig_keys = [k for k in keys if graphic_class(k) == "FIG"]
    geo_keys = [k for k in keys if graphic_class(k) == "GEO"]
    fig_vals = [mapping[k] for k in fig_keys]
    geo_vals = [mapping[k] for k in geo_keys]
    all_vals = [mapping[k] for k in keys]

    ge_diff = ge_fwd = 0
    for _ in range(n_perm):
        pmap = {}
        if stratify_class:
            fv = list(fig_vals)
            gv = list(geo_vals)
            rng.shuffle(fv)
            rng.shuffle(gv)
            for k, v in zip(fig_keys, fv):
                pmap[k] = v
            for k, v in zip(geo_keys, gv):
                pmap[k] = v
        else:
            av = list(all_vals)
            rng.shuffle(av)
            for k, v in zip(keys, av):
                pmap[k] = v
        sc = score_pairs_ll(pairs, pmap, uni, bi)
        if sc["diff"] >= obs["diff"]:
            ge_diff += 1
        if sc["fwd_ll"] >= obs["fwd_ll"]:
            ge_fwd += 1

    return {
        **obs,
        "stratified": stratify_class,
        "emp_p_diff": round((ge_diff + 1) / (n_perm + 1), 4),
        "emp_p_fwd": round((ge_fwd + 1) / (n_perm + 1), 4),
    }


def spearman_rho(xs, ys):
    def rank_list(vals):
        indexed = sorted(enumerate(vals), key=lambda t: t[1])
        ranks = [0.0] * len(vals)
        i = 0
        while i < len(indexed):
            j = i
            while j + 1 < len(indexed) and indexed[j + 1][1] == indexed[i][1]:
                j += 1
            avg_r = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1):
                ranks[indexed[k][0]] = avg_r
            i = j + 1
        return ranks

    rx, ry = rank_list(xs), rank_list(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return round(num / den, 4) if den > 0 else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rongopy-zip", default="artifacts/file_generation/ttl=63d/intermediate/rongopy_master.zip")
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()

    lines = load_dedup10(args.rongopy_zip)
    w_uni, w_bi, s_uni, s_bi = load_kaikai_models(args.rongopy_zip)
    sign_counts = collections.Counter(a for blks in lines for blk in blks for a in blk)

    out = {"kaikai_word_tokens": sum(w_uni.values()), "kaikai_syl_tokens": sum(s_uni.values()), "tests": {}}

    for name, raw_map in (("valerio_table10_2_23signs", METORO_TABLE10_2), ("extended_jaussen_28signs", METORO_EXTENDED)):
        w_map = {k: norm_word(v) for k, v in raw_map.items()}
        syl_map = {k: first_syllable(v) for k, v in raw_map.items()}

        tok_all, uniq_all = extract_pairs(lines, w_map, "all_adjacent")
        tok_in, uniq_in = extract_pairs(lines, w_map, "within_block")

        # Frequency rank correlation (DEDUP_10 sign freq vs kaikai gloss freq)
        keys = sorted(w_map.keys())
        s_freqs = [sign_counts[k] for k in keys]
        w_freqs = [w_uni[w_map[k]] for k in keys]
        rho = spearman_rho(s_freqs, w_freqs)

        out["tests"][name] = {
            "n_signs": len(w_map),
            "word_all_tokens_strat": perm_test(tok_all, w_map, w_uni, w_bi, stratify_class=True),
            "word_all_unique_strat": perm_test(uniq_all, w_map, w_uni, w_bi, stratify_class=True),
            "word_all_tokens_unstrat": perm_test(tok_all, w_map, w_uni, w_bi, stratify_class=False),
            "word_within_block_tokens_strat": perm_test(tok_in, w_map, w_uni, w_bi, stratify_class=True),
            "acrophonic_syl_all_tokens_strat": perm_test(tok_all, syl_map, s_uni, s_bi, stratify_class=True),
            "acrophonic_syl_all_unique_strat": perm_test(uniq_all, syl_map, s_uni, s_bi, stratify_class=True),
            "freq_spearman_rho": rho,
        }

    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)

    print(f"=== METORO GLOSS PERMUTATION AUDIT (DEDUP_10 vs KAIKAI, N_w={out['kaikai_word_tokens']}, N_s={out['kaikai_syl_tokens']}) ===")
    for name, res in out["tests"].items():
        print(f"\n[{name}] (signs={res['n_signs']}, freq Spearman rho={res['freq_spearman_rho']})")
        for subk in (
            "word_all_tokens_strat",
            "word_all_unique_strat",
            "word_all_tokens_unstrat",
            "word_within_block_tokens_strat",
            "acrophonic_syl_all_tokens_strat",
            "acrophonic_syl_all_unique_strat",
        ):
            r = res[subk]
            print(
                f"  {subk:32s}: n={r['n']:4d}, Fwd={r['fwd_ll']:+.4f} ({r['fwd_hits']} hits) vs "
                f"Bwd={r['bwd_ll']:+.4f} ({r['bwd_hits']} hits), diff={r['diff']:+.4f}, "
                f"p_diff={r['emp_p_diff']:.4f}, p_fwd={r['emp_p_fwd']:.4f}"
            )


if __name__ == "__main__":
    main()
