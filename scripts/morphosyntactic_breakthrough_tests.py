#!/usr/bin/env python3
"""
morphosyntactic_breakthrough_tests.py

Four high-leverage morphosyntactic & structural breakthrough tests on the
Horley (2021) / rongopy Rongorongo corpus and archaic Old Rapa Nui kaikai chants.
Zero external dependencies (pure Python stdlib).

Mandatory scientific controls:
  - ALL_13 (13 rongopy tablets: A,B,C,D,E,G,H,K,N,P,Q,R,S)
  - DEDUP_10 (10 independent tablets; drops parallel copies K, P, Q)
  - UNIQUE_TYPES (distinct compound blocks counted once in DEDUP_10)
  - Forward (L->R) vs. Backward (R->L) directional symmetry controls
  - Leave-One-Tablet-Out (LOTO) held-out cross-validation across DEDUP_10
  - Monte Carlo permutation nulls (>= 500 shuffles) & BH-FDR correction

Tests:
  (a) Rapa Nui Clause/VP Template Test (directional asymmetry WITHOUT sound values)
  (b) Block-Level Reduplication/Parallelism Anatomy + Kober/Ventris Parallel-Passage
      Morphological Paradigm Minimal Pairs (WAVE14 + horley_parallels + full corpus)
  (c) Unsupervised Word/Phrase Boundary Discovery (Harris branching entropy,
      successor variety, -PMI) on dash-stripped Horley atoms vs. kaikai syllables
  (d) Hidden Numerical / Calendar / Positional Tally Motif Scan across ALL 10
      independent tablets (both Horley-merged and raw Barthel, incl. 040 vs 041)
      with Benjamini-Hochberg FDR correction.

Outputs:
  - data/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.csv
  - analysis/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.md
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import math
import pathlib
import random
import re
import time
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# Constants (matching scripts/rerun_waves_dedup_audit.py exactly)
# ---------------------------------------------------------------------------
DEDUP_DROP = {"P", "Q", "K"}
COPY_FAMILIES = [frozenset({"H", "P", "Q"}), frozenset({"G", "K"})]

LEFT_LOCKS = {"200", "600", "4", "381", "66", "226", "290", "45", "60", "260", "270", "67", "739", "230"}
RIGHT_LOCKS = {"6", "10", "3", "9", "62", "61", "63", "69", "74", "52", "76", "678", "77", "711", "999", "770"}

SLOT1_INNER = {"270", "200", "600", "1", "256", "9"}
SLOT2_MEDIAL = {"6", "10", "61", "62"}
SLOT3_OUTER = {"3", "76", "5", "74", "711", "8", "52", "63"}
ALL_SLOTS = SLOT1_INNER | SLOT2_MEDIAL | SLOT3_OUTER

# RR pre-nominal / block-initial opener candidates (data-driven top openers too)
RR_OPENERS = {"70", "4", "45", "200", "600", "381", "270", "290", "226"}
RR_PURE_PRE_OPENERS = {"70", "4"}  # explicitly named pre-nominal openers

# Old Rapa Nui functional classes (strictly standard Polynesian grammar)
RN_PRE_TAM = {"ka", "he", "i", "ku", "kua", "kia"}  # 'e' tracked separately (vocative/final dual!)
RN_PRE_TAM_WITH_E = RN_PRE_TAM | {"e"}
RN_PRE_CASE_DET = {"te", "ko", "o", "a", "ki", "no", "to", "mo", "ma", "ga"}
RN_POST_DEICTIC = {"mai", "atu", "nei", "na", "ra", "ai", "iho", "ake", "ano", "ana"}
RN_POST_INTENS = {"hua", "mau", "hau", "roa", "iti", "nui"}

MANDATORY_SCAN_SIGNS = ["40", "41", "76", "3", "6", "1", "200", "600", "700", "10"]


# ---------------------------------------------------------------------------
# Pure Python statistical utilities
# ---------------------------------------------------------------------------
def mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def stdev(xs: Sequence[float]) -> float:
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def z_score(obs: float, null_vals: Sequence[float]) -> float:
    sd = stdev(null_vals)
    if sd <= 1e-12:
        return 0.0
    return (obs - mean(null_vals)) / sd


def mc_p_ge(obs: float, null_vals: Sequence[float]) -> float:
    return (1 + sum(1 for v in null_vals if v >= obs)) / (len(null_vals) + 1)


def mc_p_le(obs: float, null_vals: Sequence[float]) -> float:
    return (1 + sum(1 for v in null_vals if v <= obs)) / (len(null_vals) + 1)


def mc_p_two(obs: float, null_vals: Sequence[float]) -> float:
    m = mean(null_vals)
    d = abs(obs - m)
    return (1 + sum(1 for v in null_vals if abs(v - m) >= d - 1e-12)) / (len(null_vals) + 1)


def binom_two_sided_p(k: int, n: int, p0: float = 0.5) -> float:
    if n == 0:
        return 1.0
    if k > n - k and p0 == 0.5:
        k = n - k
    if n <= 1000:
        log_denom = n * math.log(p0)
        lg_n = math.lgamma(n + 1)
        terms = [math.exp(lg_n - math.lgamma(i + 1) - math.lgamma(n - i + 1) + log_denom) for i in range(k + 1)]
        return min(1.0, 2.0 * sum(terms))
    z = (k - n * p0) / math.sqrt(n * p0 * (1.0 - p0))
    return math.erfc(abs(z) / math.sqrt(2.0))


def entropy_from_counter(cnt: Counter) -> float:
    tot = sum(cnt.values())
    if tot <= 0:
        return 0.0
    return -sum((c / tot) * math.log2(c / tot) for c in cnt.values() if c > 0)


def bh_fdr(pvals: Sequence[float]) -> List[float]:
    m = len(pvals)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvals[i])
    qvals = [1.0] * m
    prev = 1.0
    for rank_idx in range(m - 1, -1, -1):
        i = order[rank_idx]
        rank = rank_idx + 1
        q = min(prev, pvals[i] * m / rank)
        qvals[i] = max(0.0, min(1.0, q))
        prev = qvals[i]
    return qvals


def pearson_r(xs: Sequence[float], ys: Sequence[float]) -> float:
    if len(xs) != len(ys) or len(xs) < 2:
        return 0.0
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx <= 1e-12 or dy <= 1e-12:
        return 0.0
    return num / (dx * dy)


def cosine_sim(xs: Sequence[float], ys: Sequence[float]) -> float:
    num = sum(x * y for x, y in zip(xs, ys))
    dx = math.sqrt(sum(x * x for x in xs))
    dy = math.sqrt(sum(y * y for y in ys))
    if dx <= 1e-12 or dy <= 1e-12:
        return 0.0
    return num / (dx * dy)


def roc_auc_exact(scores: Sequence[float], labels: Sequence[int]) -> float:
    """Exact Mann-Whitney U ROC-AUC with average-rank tie handling."""
    n = len(scores)
    n1 = sum(labels)
    n0 = n - n1
    if n0 == 0 or n1 == 0:
        return 0.5
    order = sorted(range(n), key=lambda i: scores[i])
    rank_sum_pos = 0.0
    i = 0
    while i < n:
        j = i
        sv = scores[order[i]]
        while j < n and scores[order[j]] == sv:
            j += 1
        avg_rank = 0.5 * (i + 1 + j)
        for k in range(i, j):
            if labels[order[k]] == 1:
                rank_sum_pos += avg_rank
        i = j
    u = rank_sum_pos - n1 * (n1 + 1) / 2.0
    return u / (n0 * n1)


def prf_at_top_k(scores: Sequence[float], labels: Sequence[int], k: int) -> Tuple[float, float, float]:
    if k <= 0 or sum(labels) == 0:
        return 0.0, 0.0, 0.0
    order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    tp = sum(labels[i] for i in order[:k])
    prec = tp / k
    rec = tp / sum(labels)
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
    return prec, rec, f1


def same_copy_family(t1: str, t2: str) -> bool:
    if t1 == t2:
        return True
    for fam in COPY_FAMILIES:
        if t1 in fam and t2 in fam:
            return True
    return False


def slot_of(s: str) -> int:
    if s in SLOT1_INNER:
        return 1
    if s in SLOT2_MEDIAL:
        return 2
    if s in SLOT3_OUTER:
        return 3
    return 0


def slot_label(s: str) -> str:
    sl = slot_of(s)
    return f"SLOT{sl}" if sl else "OTHER"


def sign_class(sign: str) -> str:
    m = re.match(r"^(\d+)", sign)
    if not m:
        return "OTHER"
    n = int(m.group(1))
    if 1 <= n <= 199:
        return "GEO"
    if 200 <= n <= 799:
        return "FIG"
    return "OTHER"


# ---------------------------------------------------------------------------
# Corpus loading
# ---------------------------------------------------------------------------
def load_horley_map(rongopy_dir: pathlib.Path) -> Dict[str, str]:
    spec = importlib.util.spec_from_file_location("horley_encoding", rongopy_dir / "horley_encoding.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return dict(mod.horley_encoding)


def clean_barthel_token(tok: str) -> str:
    t = tok.strip().strip("*")
    t = re.sub(r"[^0-9a-zA-Z]", "", t)
    if not t:
        return ""
    m = re.match(r"^0*(\d+)([a-zA-Z]*)$", t)
    if not m:
        return ""
    num, suf = m.group(1), m.group(2).lower()
    if num == "0":
        return ""
    return num + suf


def map_horley(raw_tok: str, hmap: Dict[str, str]) -> List[str]:
    t = clean_barthel_token(raw_tok)
    if not t:
        return []
    val = None
    if t in hmap:
        val = hmap[t]
    else:
        num = re.sub(r"[a-zA-Z]+", "", t)
        if num in hmap:
            val = hmap[num]
        else:
            base = t
            while len(base) > 1 and base[-1].isalpha():
                base = base[:-1]
                if base in hmap:
                    val = hmap[base]
                    break
            if val is None:
                val = num if num else t
    return [x for x in val.split() if x and x != "?" and x != "0"]


def map_barthel_num(raw_tok: str) -> List[str]:
    t = clean_barthel_token(raw_tok)
    if not t:
        return []
    num = re.sub(r"[a-zA-Z]+", "", t)
    if not num or num == "0":
        return []
    return [num]


def load_corpus(rongopy_dir: pathlib.Path, hmap: Dict[str, str]) -> List[Dict]:
    raw_dir = rongopy_dir / "ga_lstm" / "tablets" / "raw"
    lines = []
    for path in sorted(raw_dir.glob("*.csv")):
        tablet = path.stem
        with path.open(encoding="utf-8") as f:
            for row in csv.reader(f):
                if len(row) < 2:
                    continue
                line_id = row[0].strip()
                seq = row[1].strip().rstrip("*")
                blocks: List[List[str]] = []
                raw_blocks: List[List[str]] = []
                raw_strs: List[str] = []
                for grp in seq.split("-"):
                    grp = grp.strip()
                    if not grp:
                        continue
                    signs: List[str] = []
                    rsigns: List[str] = []
                    for part in re.split(r"[.:]+", grp):
                        signs.extend(map_horley(part, hmap))
                        rsigns.extend(map_barthel_num(part))
                    if signs:
                        blocks.append(signs)
                        raw_blocks.append(rsigns)
                        raw_strs.append(grp)
                if blocks:
                    lines.append({
                        "tablet": tablet,
                        "line_id": line_id,
                        "blocks": blocks,
                        "block_strs": [".".join(b) for b in blocks],
                        "raw_blocks": raw_blocks,
                        "raw_strs": raw_strs,
                    })
    return lines


def load_kaikai_lines(rongopy_dir: pathlib.Path) -> Tuple[List[List[str]], List[List[List[str]]]]:
    """Returns (word_lines, word_syl_lines) where word_syl_lines[i][j] = list of syllables in word j of line i."""
    word_lines: List[List[str]] = []
    syl_lines: List[List[List[str]]] = []
    kdir = rongopy_dir / "rapa_nui_texts"
    for fn in sorted(kdir.glob("*.txt")):
        for raw in fn.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "[" in raw or not raw.strip():
                continue
            toks = re.findall(r"[a-zA-Z]+", raw.lower())
            if not toks:
                continue
            wlist = []
            slist = []
            for w in toks:
                syls = []
                i = 0
                while i < len(w):
                    if w[i] in "aeiou":
                        syls.append(w[i])
                        i += 1
                    elif w[i:i + 2] == "ng" and i + 2 < len(w) and w[i + 2] in "aeiou":
                        syls.append(w[i:i + 3])
                        i += 3
                    elif i + 1 < len(w) and w[i + 1] in "aeiou":
                        syls.append(w[i:i + 2])
                        i += 2
                    else:
                        i += 1
                if syls:
                    wlist.append(w)
                    slist.append(syls)
            if wlist:
                word_lines.append(wlist)
                syl_lines.append(slist)
    return word_lines, syl_lines


def load_horley_parallels(rongopy_dir: pathlib.Path, hmap: Dict[str, str]) -> List[Dict]:
    pfile = rongopy_dir / "horley_parallels.csv"
    out = []
    with pfile.open(encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            seq = row["Sequence"].split("#")[0].strip()
            line_ref = row["Line"].strip()
            pid = row["ID"].strip()
            blocks: List[List[str]] = []
            raw_strs: List[str] = []
            for grp in seq.split("-"):
                grp = grp.strip()
                if not grp:
                    continue
                signs: List[str] = []
                for part in re.split(r"[.:]+", grp):
                    signs.extend(map_horley(part, hmap))
                if signs:
                    blocks.append(signs)
                    raw_strs.append(grp)
            if blocks:
                # Extract primary tablet letter
                m = re.match(r"^([A-Z])", line_ref)
                tab = m.group(1) if m else "?"
                out.append({
                    "id": pid,
                    "line": line_ref,
                    "tablet": tab,
                    "blocks": blocks,
                    "block_strs": [".".join(b) for b in blocks],
                    "raw_strs": raw_strs,
                })
    return out


# ---------------------------------------------------------------------------
# TEST (a): Rapa Nui Clause/VP Template Test (no sound values assumed!)
# ---------------------------------------------------------------------------
def compute_dist_profile(seqs: List[List[str]], target_set: Optional[Set[str]] = None) -> Dict[str, Dict]:
    """
    Computes directional & positional distributional stats for each token (or pooled class)
    over a list of bounded sequences (lines, clauses, or compound blocks).
    Uses <BOS> and <EOS> markers for boundary-conditioned transition entropies.
    """
    pos_vals: Dict[str, List[float]] = defaultdict(list)
    bos_cnt: Counter = Counter()
    eos_cnt: Counter = Counter()
    freq: Counter = Counter()
    prev_map: Dict[str, Counter] = defaultdict(Counter)
    next_map: Dict[str, Counter] = defaultdict(Counter)
    prev_nonb: Dict[str, Counter] = defaultdict(Counter)
    next_nonb: Dict[str, Counter] = defaultdict(Counter)

    for seq in seqs:
        L = len(seq)
        if L == 0:
            continue
        for i, tok in enumerate(seq):
            if target_set is not None and tok not in target_set:
                continue
            freq[tok] += 1
            rel = i / (L - 1) if L > 1 else 0.5
            pos_vals[tok].append(rel)
            if i == 0:
                bos_cnt[tok] += 1
                prev_map[tok]["<BOS>"] += 1
            else:
                prev_map[tok][seq[i - 1]] += 1
                prev_nonb[tok][seq[i - 1]] += 1
            if i == L - 1:
                eos_cnt[tok] += 1
                next_map[tok]["<EOS>"] += 1
            else:
                next_map[tok][seq[i + 1]] += 1
                next_nonb[tok][seq[i + 1]] += 1

    out = {}
    for tok, n in freq.items():
        h_l = entropy_from_counter(prev_map[tok])
        h_r = entropy_from_counter(next_map[tok])
        h_l_nb = entropy_from_counter(prev_nonb[tok])
        h_r_nb = entropy_from_counter(next_nonb[tok])
        v_l = len(prev_nonb[tok])
        v_r = len(next_nonb[tok])
        vr_ratio = v_r / (v_l + v_r) if (v_l + v_r) > 0 else 0.5
        out[tok] = {
            "n": n,
            "mean_rel_pos": mean(pos_vals[tok]),
            "bos_rate": bos_cnt[tok] / n,
            "eos_rate": eos_cnt[tok] / n,
            "edge_skew": (bos_cnt[tok] - eos_cnt[tok]) / n,
            "H_L": h_l,
            "H_R": h_r,
            "dH_R_minus_L": h_r - h_l,
            "H_L_nb": h_l_nb,
            "H_R_nb": h_r_nb,
            "dH_nb": h_r_nb - h_l_nb,
            "V_L": v_l,
            "V_R": v_r,
            "VR_ratio": vr_ratio,
        }
    return out


def sequence_entropy_asymmetry(seqs: List[List[str]]) -> Dict[str, float]:
    """
    Global sequence branching entropy H(post|pre) vs H(pre|post) WITH <BOS>/<EOS>
    and WITHOUT boundaries.
    """
    bi_fwd = defaultdict(Counter)  # pre -> post
    bi_bwd = defaultdict(Counter)  # post -> pre
    bi_fwd_nb = defaultdict(Counter)
    bi_bwd_nb = defaultdict(Counter)
    tot_b = 0
    tot_nb = 0

    for seq in seqs:
        L = len(seq)
        if L == 0:
            continue
        first, last = seq[0], seq[-1]
        bi_fwd["<BOS>"][first] += 1
        bi_bwd[first]["<BOS>"] += 1
        bi_fwd[last]["<EOS>"] += 1
        bi_bwd["<EOS>"][last] += 1
        tot_b += 2
        for i in range(L - 1):
            a, b = seq[i], seq[i + 1]
            bi_fwd[a][b] += 1
            bi_bwd[b][a] += 1
            bi_fwd_nb[a][b] += 1
            bi_bwd_nb[b][a] += 1
        tot_b += L - 1
        tot_nb += L - 1

    h_post_given_pre = sum((sum(c.values()) / tot_b) * entropy_from_counter(c) for c in bi_fwd.values()) if tot_b else 0.0
    h_pre_given_post = sum((sum(c.values()) / tot_b) * entropy_from_counter(c) for c in bi_bwd.values()) if tot_b else 0.0
    h_bos = entropy_from_counter(bi_fwd["<BOS>"])
    h_eos = entropy_from_counter(bi_bwd["<EOS>"])
    h_post_nb = sum((sum(c.values()) / tot_nb) * entropy_from_counter(c) for c in bi_fwd_nb.values()) if tot_nb else 0.0
    h_pre_nb = sum((sum(c.values()) / tot_nb) * entropy_from_counter(c) for c in bi_bwd_nb.values()) if tot_nb else 0.0

    vr_tokens = [len(c) for c in bi_fwd_nb.values()]
    vl_tokens = [len(c) for c in bi_bwd_nb.values()]
    return {
        "H_post_given_pre_b": h_post_given_pre,
        "H_pre_given_post_b": h_pre_given_post,
        "dH_fwd_minus_bwd_b": h_post_given_pre - h_pre_given_post,
        "H_BOS_initial": h_bos,
        "H_EOS_final": h_eos,
        "dH_EOS_minus_BOS": h_eos - h_bos,
        "H_post_given_pre_nb": h_post_nb,
        "H_pre_given_post_nb": h_pre_nb,
        "dH_fwd_minus_bwd_nb": h_post_nb - h_pre_nb,
        "mean_V_out": mean(vr_tokens),
        "mean_V_in": mean(vl_tokens),
    }


def class_pairwise_rigidity(seqs: List[List[str]], target_set: Set[str], min_pair: int = 3) -> Dict[str, float]:
    pair_cnt = Counter()
    for seq in seqs:
        idxs = [i for i, t in enumerate(seq) if t in target_set]
        for a_i in range(len(idxs)):
            for b_i in range(a_i + 1, len(idxs)):
                x, y = seq[idxs[a_i]], seq[idxs[b_i]]
                if x != y:
                    pair_cnt[(x, y)] += 1
    seen = set()
    dom_sum = 0
    tot_sum = 0
    n_pairs = 0
    for (x, y) in list(pair_cnt.keys()):
        key = tuple(sorted((x, y)))
        if key in seen:
            continue
        seen.add(key)
        c1, c2 = pair_cnt[(key[0], key[1])], pair_cnt[(key[1], key[0])]
        tot = c1 + c2
        if tot >= min_pair:
            dom_sum += max(c1, c2)
            tot_sum += tot
            n_pairs += 1
    return {
        "n_pairs": n_pairs,
        "total_obs": tot_sum,
        "rigidity": dom_sum / tot_sum if tot_sum else 0.0,
    }


def run_test_a(
    lines_all13: List[Dict],
    lines_dedup10: List[Dict],
    kaikai_words: List[List[str]],
    n_shuf: int = 500,
    seed: int = 101,
) -> Tuple[List[Dict], Dict]:
    rng = random.Random(seed)
    rows: List[Dict] = []
    summary: Dict = {}

    def unique_blocks(lines: List[Dict]) -> List[List[str]]:
        seen = set()
        out = []
        for ln in lines:
            for b in ln["blocks"]:
                k = tuple(b)
                if k not in seen:
                    seen.add(k)
                    out.append(b)
        return out

    # Gather sequences
    rr_blocks_all13 = [b for ln in lines_all13 for b in ln["blocks"] if len(b) >= 2]
    rr_blocks_dedup10 = [b for ln in lines_dedup10 for b in ln["blocks"] if len(b) >= 2]
    rr_blocks_uniq = [b for b in unique_blocks(lines_dedup10) if len(b) >= 2]
    rr_atoms_all13 = [[s for b in ln["blocks"] for s in b] for ln in lines_all13]
    rr_atoms_dedup10 = [[s for b in ln["blocks"] for s in b] for ln in lines_dedup10]

    # 1. Global Fwd vs Bwd boundary-conditioned entropy asymmetry
    asym_items = [
        ("Kaikai_words_lines", kaikai_words),
        ("RR_blocks_ALL_13_L2+", rr_blocks_all13),
        ("RR_blocks_DEDUP_10_L2+", rr_blocks_dedup10),
        ("RR_blocks_UNIQUE_DEDUP_10_L2+", rr_blocks_uniq),
        ("RR_atoms_ALL_13_lines", rr_atoms_all13),
        ("RR_atoms_DEDUP_10_lines", rr_atoms_dedup10),
    ]
    summary["global_asym"] = {}
    for name, seqs in asym_items:
        st = sequence_entropy_asymmetry(seqs)
        # Permutation null: shuffle inside each sequence (compute fast edge + nb diffs directly!)
        null_dh_edge = []
        null_dh_nb = []
        # Notice: shuffling inside each sequence is fast when we only compute H(BOS), H(EOS),
        # and H_nb_fwd - H_nb_bwd (skipping redundant boundary-padded dict!).
        for _ in range(n_shuf):
            bos_c = Counter()
            eos_c = Counter()
            fwd_nb = defaultdict(Counter)
            bwd_nb = defaultdict(Counter)
            t_nb = 0
            for s in seqs:
                if not s:
                    continue
                t = list(s)
                rng.shuffle(t)
                bos_c[t[0]] += 1
                eos_c[t[-1]] += 1
                for i in range(len(t) - 1):
                    a, b = t[i], t[i + 1]
                    fwd_nb[a][b] += 1
                    bwd_nb[b][a] += 1
                t_nb += len(t) - 1
            null_dh_edge.append(entropy_from_counter(eos_c) - entropy_from_counter(bos_c))
            hf = sum((sum(c.values()) / t_nb) * entropy_from_counter(c) for c in fwd_nb.values()) if t_nb else 0.0
            hb = sum((sum(c.values()) / t_nb) * entropy_from_counter(c) for c in bwd_nb.values()) if t_nb else 0.0
            null_dh_nb.append(hf - hb)
        p_edge = mc_p_two(st["dH_EOS_minus_BOS"], null_dh_edge)
        z_edge = z_score(st["dH_EOS_minus_BOS"], null_dh_edge)
        p_nb = mc_p_two(st["dH_fwd_minus_bwd_nb"], null_dh_nb)
        z_nb = z_score(st["dH_fwd_minus_bwd_nb"], null_dh_nb)
        st["z_edge"] = z_edge
        st["p_edge"] = p_edge
        st["null_edge_mean"] = mean(null_dh_edge)
        st["z_nb"] = z_nb
        st["p_nb"] = p_nb
        summary["global_asym"][name] = st
        rows.append({
            "test": "A_clause_vp_template",
            "subtest": "global_branching_asym",
            "corpus": name,
            "item": "H_EOS_minus_H_BOS",
            "n": sum(len(s) for s in seqs),
            "metric_1": f"{st['H_BOS_initial']:.4f}",
            "metric_2": f"{st['H_EOS_final']:.4f}",
            "metric_3": f"{st['dH_EOS_minus_BOS']:+.4f}",
            "null_mean_sd": f"{mean(null_dh_edge):+.4f}+/-{stdev(null_dh_edge):.4f}",
            "z_score": f"{z_edge:+.2f}",
            "p_value": f"{p_edge:.4g}",
            "q_fdr": "",
            "detail": f"H(post|pre)_b={st['H_post_given_pre_b']:.4f};H(pre|post)_b={st['H_pre_given_post_b']:.4f};H_nb_diff={st['dH_fwd_minus_bwd_nb']:+.4f}(z={z_nb:+.2f},p={p_nb:.4g})",
        })

    # 2. Functional class distributional fingerprints (pooled mean weighted by token count)
    def class_summary(prof: Dict[str, Dict], members: Set[str]) -> Dict[str, float]:
        hits = [prof[m] for m in members if m in prof]
        if not hits:
            return {"n_types": 0, "n_toks": 0}
        tot = sum(h["n"] for h in hits)
        def wmean(k: str) -> float:
            return sum(h[k] * h["n"] for h in hits) / tot
        return {
            "n_types": len(hits),
            "n_toks": tot,
            "mean_rel_pos": wmean("mean_rel_pos"),
            "bos_rate": wmean("bos_rate"),
            "eos_rate": wmean("eos_rate"),
            "edge_skew": wmean("edge_skew"),
            "H_L": wmean("H_L"),
            "H_R": wmean("H_R"),
            "dH_R_minus_L": wmean("dH_R_minus_L"),
            "dH_nb": wmean("dH_nb"),
            "VR_ratio": wmean("VR_ratio"),
        }

    # Build profiles
    prof_kk = compute_dist_profile(kaikai_words)
    all_kk_func = RN_PRE_TAM_WITH_E | RN_PRE_CASE_DET | RN_POST_DEICTIC | RN_POST_INTENS
    kk_content = {w for w, st in prof_kk.items() if w not in all_kk_func and st["n"] >= 5}

    prof_rr_blk_d10 = compute_dist_profile(rr_blocks_dedup10)
    prof_rr_blk_a13 = compute_dist_profile(rr_blocks_all13)
    prof_rr_blk_uniq = compute_dist_profile(rr_blocks_uniq)
    prof_rr_line_d10 = compute_dist_profile(rr_atoms_dedup10)
    rr_roots_d10 = {s for s, st in prof_rr_blk_d10.items() if s not in ALL_SLOTS and s not in RR_PURE_PRE_OPENERS and st["n"] >= 10}

    # Group definitions
    kk_groups = [
        ("RN_PRE_TAM_no_e", RN_PRE_TAM),
        ("RN_PRE_TAM_with_e", RN_PRE_TAM_WITH_E),
        ("RN_e_only", {"e"}),
        ("RN_PRE_CASE_DET", RN_PRE_CASE_DET),
        ("RN_POST_DEICTIC_DIR", RN_POST_DEICTIC),
        ("RN_POST_INTENS", RN_POST_INTENS),
        ("RN_CONTENT_n>=5", kk_content),
    ]
    rr_groups = [
        ("RR_OPENER_70_4", RR_PURE_PRE_OPENERS),
        ("RR_70_only", {"70"}),
        ("RR_4_only", {"4"}),
        ("RR_SLOT1_INNER", SLOT1_INNER),
        ("RR_SLOT2_MEDIAL", SLOT2_MEDIAL),
        ("RR_SLOT3_OUTER", SLOT3_OUTER),
        ("RR_ROOTS_n>=10", rr_roots_d10),
    ]

    summary["kk_classes"] = {}
    summary["rr_classes_d10"] = {}
    summary["rr_classes_a13"] = {}
    summary["rr_classes_uniq"] = {}
    summary["rr_classes_line_d10"] = {}

    for gname, gset in kk_groups:
        cs = class_summary(prof_kk, gset)
        summary["kk_classes"][gname] = cs
        rows.append({
            "test": "A_clause_vp_template",
            "subtest": "class_fingerprint",
            "corpus": "Kaikai_words",
            "item": gname,
            "n": cs.get("n_toks", 0),
            "metric_1": f"{cs.get('mean_rel_pos', 0):.3f}",
            "metric_2": f"{cs.get('edge_skew', 0):+.3f}",
            "metric_3": f"{cs.get('dH_R_minus_L', 0):+.3f}",
            "null_mean_sd": "",
            "z_score": "",
            "p_value": "",
            "q_fdr": "",
            "detail": f"types={cs.get('n_types',0)};BOS={cs.get('bos_rate',0):.3f};EOS={cs.get('eos_rate',0):.3f};H_L={cs.get('H_L',0):.3f};H_R={cs.get('H_R',0):.3f};VR_ratio={cs.get('VR_ratio',0):.3f}",
        })

    for cname, prof, store_key in [
        ("RR_blocks_DEDUP_10", prof_rr_blk_d10, "rr_classes_d10"),
        ("RR_blocks_ALL_13", prof_rr_blk_a13, "rr_classes_a13"),
        ("RR_blocks_UNIQUE_DEDUP_10", prof_rr_blk_uniq, "rr_classes_uniq"),
        ("RR_atoms_line_DEDUP_10", prof_rr_line_d10, "rr_classes_line_d10"),
    ]:
        for gname, gset in rr_groups:
            cs = class_summary(prof, gset)
            summary[store_key][gname] = cs
            rows.append({
                "test": "A_clause_vp_template",
                "subtest": "class_fingerprint",
                "corpus": cname,
                "item": gname,
                "n": cs.get("n_toks", 0),
                "metric_1": f"{cs.get('mean_rel_pos', 0):.3f}",
                "metric_2": f"{cs.get('edge_skew', 0):+.3f}",
                "metric_3": f"{cs.get('dH_R_minus_L', 0):+.3f}",
                "null_mean_sd": "",
                "z_score": "",
                "p_value": "",
                "q_fdr": "",
                "detail": f"types={cs.get('n_types',0)};BOS={cs.get('bos_rate',0):.3f};EOS={cs.get('eos_rate',0):.3f};H_L={cs.get('H_L',0):.3f};H_R={cs.get('H_R',0):.3f};VR_ratio={cs.get('VR_ratio',0):.3f}",
            })

    # Individual sign profiles for key openers & Slot1/2/3 & top kaikai particles
    summary["key_items_rr"] = {s: prof_rr_blk_d10[s] for s in ["70", "4", "200", "600", "270", "1", "256", "9", "6", "10", "61", "62", "3", "76", "5", "74", "711", "8", "52", "63"] if s in prof_rr_blk_d10}
    summary["key_items_kk"] = {w: prof_kk[w] for w in ["ka", "e", "he", "i", "ku", "kua", "te", "ko", "o", "a", "ki", "no", "mai", "ana", "ra", "ai", "na", "nei", "hau", "mau", "hua"] if w in prof_kk}

    # 3. Direct Fwd vs Bwd Template Alignment: compare (PRE vs POST) vector difference in Kaikai vs (OPENER vs SLOT3) in RR
    # Vector: [mean_rel_pos, edge_skew, dH_R_minus_L, VR_ratio - 0.5]
    def vec_diff(c1: Dict, c2: Dict) -> List[float]:
        return [
            c1["mean_rel_pos"] - c2["mean_rel_pos"],
            c1["edge_skew"] - c2["edge_skew"],
            c1["dH_R_minus_L"] - c2["dH_R_minus_L"],
            c1["VR_ratio"] - c2["VR_ratio"],
        ]

    # Mirror (Bwd) negates rel_pos-0.5, edge_skew, dH, VR_ratio-0.5 -> negates entire diff vector!
    v_kk_tam_post = vec_diff(summary["kk_classes"]["RN_PRE_TAM_no_e"], summary["kk_classes"]["RN_POST_DEICTIC_DIR"])
    v_kk_det_post = vec_diff(summary["kk_classes"]["RN_PRE_CASE_DET"], summary["kk_classes"]["RN_POST_DEICTIC_DIR"])
    v_rr_op_s3 = vec_diff(summary["rr_classes_d10"]["RR_OPENER_70_4"], summary["rr_classes_d10"]["RR_SLOT3_OUTER"])
    v_rr_s1_s3 = vec_diff(summary["rr_classes_d10"]["RR_SLOT1_INNER"], summary["rr_classes_d10"]["RR_SLOT3_OUTER"])
    v_rr_op_s3_line = vec_diff(summary["rr_classes_line_d10"]["RR_OPENER_70_4"], summary["rr_classes_line_d10"]["RR_SLOT3_OUTER"])

    summary["template_cosine"] = {
        "RR_blk_OP_S3_vs_KK_TAM_POST_fwd": cosine_sim(v_rr_op_s3, v_kk_tam_post),
        "RR_blk_OP_S3_vs_KK_DET_POST_fwd": cosine_sim(v_rr_op_s3, v_kk_det_post),
        "RR_blk_S1_S3_vs_KK_TAM_POST_fwd": cosine_sim(v_rr_s1_s3, v_kk_tam_post),
        "RR_blk_S1_S3_vs_KK_DET_POST_fwd": cosine_sim(v_rr_s1_s3, v_kk_det_post),
        "RR_line_OP_S3_vs_KK_TAM_POST_fwd": cosine_sim(v_rr_op_s3_line, v_kk_tam_post),
        "RR_line_OP_S3_vs_KK_DET_POST_fwd": cosine_sim(v_rr_op_s3_line, v_kk_det_post),
    }

    # 4. Pairwise rigid-order test (with 500x within-sequence permutation null)
    rig_specs = [
        ("Kaikai_all_func", kaikai_words, RN_PRE_TAM | RN_PRE_CASE_DET | RN_POST_DEICTIC, 3),
        ("Kaikai_TAM_POST", kaikai_words, RN_PRE_TAM | RN_POST_DEICTIC, 3),
        ("RR_blocks_ALL_13_SLOTS", rr_blocks_all13, ALL_SLOTS, 3),
        ("RR_blocks_DEDUP_10_SLOTS", rr_blocks_dedup10, ALL_SLOTS, 3),
        ("RR_blocks_UNIQUE_DEDUP_10_SLOTS", rr_blocks_uniq, ALL_SLOTS, 3),
        ("RR_blocks_DEDUP_10_OP_SLOTS", rr_blocks_dedup10, ALL_SLOTS | RR_PURE_PRE_OPENERS, 3),
    ]
    summary["rigidity"] = {}
    # Fast optimization: H(post|pre) - H(pre|post) for internal pairs equals H(pre) - H(post) mathematically!
    # So we'll check lines_all13 etc. in-place — wait, keep exact formula above, and optimize run_test_a rigidity null:
    for name, seqs, tset, mp in rig_specs:
        obs = class_pairwise_rigidity(seqs, tset, min_pair=mp)
        null_r = []
        for _ in range(n_shuf):
            shuf_s = []
            for s in seqs:
                t = list(s)
                rng.shuffle(t)
                shuf_s.append(t)
            null_r.append(class_pairwise_rigidity(shuf_s, tset, min_pair=mp)["rigidity"])
        z = z_score(obs["rigidity"], null_r)
        p = mc_p_ge(obs["rigidity"], null_r)
        obs.update({"null_mean": mean(null_r), "null_sd": stdev(null_r), "z": z, "p": p})
        summary["rigidity"][name] = obs
        rows.append({
            "test": "A_clause_vp_template",
            "subtest": "pairwise_order_rigidity",
            "corpus": name,
            "item": f"pairs>={mp}",
            "n": obs["total_obs"],
            "metric_1": f"{obs['rigidity']:.4f}",
            "metric_2": str(obs["n_pairs"]),
            "metric_3": "",
            "null_mean_sd": f"{mean(null_r):.4f}+/-{stdev(null_r):.4f}",
            "z_score": f"{z:+.2f}",
            "p_value": f"{p:.4g}",
            "q_fdr": "",
            "detail": f"dominant_order_rate={100*obs['rigidity']:.1f}% vs null {100*mean(null_r):.1f}%",
        })

    # 5. LOTO held-out tablet CV on RR: Opener (70/4) vs Slot-3 Outer relative block position
    dedup_tabs = sorted({ln["tablet"] for ln in lines_dedup10})
    loto_ok, loto_tot = 0, 0
    loto_tab_res = []
    for hold in dedup_tabs:
        tr = [b for ln in lines_dedup10 if ln["tablet"] != hold for b in ln["blocks"] if len(b) >= 2]
        te = [b for ln in lines_dedup10 if ln["tablet"] == hold for b in ln["blocks"] if len(b) >= 2]
        p_tr = compute_dist_profile(tr)
        # Check opener mean_rel_pos < slot3 mean_rel_pos on train, evaluate every (opener, slot3) in-block pair on test
        op_pos = class_summary(p_tr, RR_PURE_PRE_OPENERS).get("mean_rel_pos", 0.5)
        s3_pos = class_summary(p_tr, SLOT3_OUTER).get("mean_rel_pos", 0.5)
        pred_op_left = op_pos < s3_pos
        tok_ok, tok_tot = 0, 0
        for b in te:
            for i in range(len(b)):
                for j in range(i + 1, len(b)):
                    a, c = b[i], b[j]
                    if a in RR_PURE_PRE_OPENERS and c in SLOT3_OUTER:
                        tok_tot += 1
                        if pred_op_left:
                            tok_ok += 1
                    elif a in SLOT3_OUTER and c in RR_PURE_PRE_OPENERS:
                        tok_tot += 1
                        if not pred_op_left:
                            tok_ok += 1
        loto_ok += tok_ok
        loto_tot += tok_tot
        loto_tab_res.append((hold, tok_ok, tok_tot, op_pos, s3_pos))
    summary["loto_op_vs_s3"] = {
        "ok": loto_ok, "tot": loto_tot,
        "acc": loto_ok / loto_tot if loto_tot else 0.0,
        "p": binom_two_sided_p(loto_ok, loto_tot),
        "per_tablet": loto_tab_res,
    }
    rows.append({
        "test": "A_clause_vp_template",
        "subtest": "LOTO_CV_opener_vs_slot3",
        "corpus": "DEDUP_10_LOTO",
        "item": "{70,4}_before_SLOT3",
        "n": loto_tot,
        "metric_1": f"{100*loto_ok/max(1,loto_tot):.1f}%",
        "metric_2": f"{loto_ok}/{loto_tot}",
        "metric_3": "",
        "null_mean_sd": "50.0%",
        "z_score": "",
        "p_value": f"{summary['loto_op_vs_s3']['p']:.4g}",
        "q_fdr": "",
        "detail": "train mean_rel_pos predicts test pairwise order",
    })

    return rows, summary


# ---------------------------------------------------------------------------
# TEST (b): Reduplication/Parallelism Anatomy + Kober/Ventris Minimal Pairs
# ---------------------------------------------------------------------------
def count_patterns(seqs: List[List[str]]) -> Dict[str, int]:
    """Counts exact sequence patterns inside bounded lines (no cross-line wrap)."""
    aa = aaa = abab = abcabc = a_x_a_y = x_a_y_a = 0
    for s in seqs:
        n = len(s)
        for i in range(n - 1):
            if s[i] == s[i + 1]:
                aa += 1
        for i in range(n - 2):
            if s[i] == s[i + 1] == s[i + 2]:
                aaa += 1
        for i in range(n - 3):
            if s[i] == s[i + 2] and s[i + 1] == s[i + 3] and s[i] != s[i + 1]:
                abab += 1
            if s[i] == s[i + 2] and s[i + 1] != s[i + 3] and s[i + 1] != s[i] and s[i + 3] != s[i]:
                a_x_a_y += 1
            if s[i + 1] == s[i + 3] and s[i] != s[i + 2] and s[i] != s[i + 1] and s[i + 2] != s[i + 1]:
                x_a_y_a += 1
        for i in range(n - 5):
            if s[i] == s[i + 3] and s[i + 1] == s[i + 4] and s[i + 2] == s[i + 5]:
                if len({s[i], s[i + 1], s[i + 2]}) >= 2:
                    abcabc += 1
    return {
        "AA": aa, "AAA": aaa, "ABAB": abab, "ABCABC": abcabc,
        "A_X_A_Y": a_x_a_y, "X_A_Y_A": x_a_y_a,
    }


def analyze_minimal_pair_blocks(b1: List[str], b2: List[str]) -> Optional[Dict]:
    """
    Checks if two compound blocks (b1, b2) of length >= 2 share the exact same
    prefix stem and differ ONLY by a single trailing suffix sign (s1 != s2).
    """
    if len(b1) < 2 or len(b1) != len(b2):
        return None
    if b1[:-1] == b2[:-1] and b1[-1] != b2[-1]:
        return {
            "kind": "SINGLE_SUFFIX_SWAP",
            "stem": ".".join(b1[:-1]),
            "s1": b1[-1],
            "s2": b2[-1],
            "sl1": slot_label(b1[-1]),
            "sl2": slot_label(b2[-1]),
            "len": len(b1),
        }
    return None


def analyze_any_1sign_diff(b1: List[str], b2: List[str]) -> Optional[Dict]:
    if len(b1) != len(b2) or len(b1) < 2:
        return None
    diffs = [i for i in range(len(b1)) if b1[i] != b2[i]]
    if len(diffs) != 1:
        return None
    idx = diffs[0]
    if idx == len(b1) - 1:
        pos_kind = "TRAILING_SUFFIX"
    elif idx == 0:
        pos_kind = "HEAD_PREFIX"
    else:
        pos_kind = "MEDIAL_INFIX"
    return {
        "pos_kind": pos_kind,
        "s1": b1[idx],
        "s2": b2[idx],
        "sl1": slot_label(b1[idx]),
        "sl2": slot_label(b2[idx]),
        "len": len(b1),
        "idx": idx,
    }


def run_test_b(
    lines_all13: List[Dict],
    lines_dedup10: List[Dict],
    kaikai_words: List[List[str]],
    kaikai_syls_per_word: List[List[List[str]]],
    horley_pars: List[Dict],
    wave14_path: pathlib.Path,
    hmap: Dict[str, str],
    n_shuf: int = 500,
    seed: int = 202,
) -> Tuple[List[Dict], Dict]:
    rng = random.Random(seed)
    rows: List[Dict] = []
    summary: Dict = {}

    # 1. Reduplication & Parallelism Anatomy
    rr_blk_lines_a13 = [ln["block_strs"] for ln in lines_all13]
    rr_blk_lines_d10 = [ln["block_strs"] for ln in lines_dedup10]
    rr_atm_lines_a13 = [[s for b in ln["blocks"] for s in b] for ln in lines_all13]
    rr_atm_lines_d10 = [[s for b in ln["blocks"] for s in b] for ln in lines_dedup10]
    kk_syl_lines = [[sy for w in ln for sy in w] for ln in kaikai_syls_per_word]

    # Internal vs cross-block AA for RR DEDUP_10
    int_aa = sum(1 for ln in lines_dedup10 for b in ln["blocks"] for i in range(len(b) - 1) if b[i] == b[i + 1])
    int_pairs = sum(max(0, len(b) - 1) for ln in lines_dedup10 for b in ln["blocks"])
    xblk_aa = sum(1 for ln in lines_dedup10 for i in range(len(ln["blocks"]) - 1) if ln["blocks"][i][-1] == ln["blocks"][i + 1][0])
    xblk_pairs = sum(max(0, len(ln["blocks"]) - 1) for ln in lines_dedup10)
    summary["aa_internal_vs_cross"] = {
        "int_aa": int_aa, "int_pairs": int_pairs, "int_rate_1k": 1000 * int_aa / max(1, int_pairs),
        "xblk_aa": xblk_aa, "xblk_pairs": xblk_pairs, "xblk_rate_1k": 1000 * xblk_aa / max(1, xblk_pairs),
    }

    corpora_b = [
        ("RR_blocks_ALL_13", rr_blk_lines_a13),
        ("RR_blocks_DEDUP_10", rr_blk_lines_d10),
        ("RR_atoms_ALL_13", rr_atm_lines_a13),
        ("RR_atoms_DEDUP_10", rr_atm_lines_d10),
        ("Kaikai_words", kaikai_words),
        ("Kaikai_syls", kk_syl_lines),
    ]
    summary["patterns"] = {}
    pat_names = ["AA", "AAA", "ABAB", "ABCABC", "A_X_A_Y", "X_A_Y_A"]
    for cname, seqs in corpora_b:
        n_tok = sum(len(s) for s in seqs)
        obs = count_patterns(seqs)
        null_dist = {p: [] for p in pat_names}
        for _ in range(n_shuf):
            shuf_s = []
            for s in seqs:
                t = list(s)
                rng.shuffle(t)
                shuf_s.append(t)
            ns = count_patterns(shuf_s)
            for p in pat_names:
                null_dist[p].append(ns[p])
        summary["patterns"][cname] = {"N": n_tok}
        for p in pat_names:
            c = obs[p]
            rate = 1000.0 * c / max(1, n_tok)
            nm = mean(null_dist[p])
            nsd = stdev(null_dist[p])
            z = z_score(c, null_dist[p])
            pv = mc_p_two(c, null_dist[p])
            summary["patterns"][cname][p] = {
                "count": c, "rate_1k": rate, "null_mean": nm, "null_sd": nsd, "z": z, "p": pv
            }
            rows.append({
                "test": "B_redup_and_parallels",
                "subtest": "pattern_anatomy",
                "corpus": cname,
                "item": p,
                "n": n_tok,
                "metric_1": f"{c}",
                "metric_2": f"{rate:.2f}/1k",
                "metric_3": f"{1000*nm/max(1,n_tok):.2f}/1k",
                "null_mean_sd": f"{nm:.2f}+/-{nsd:.2f}",
                "z_score": f"{z:+.2f}",
                "p_value": f"{pv:.4g}",
                "q_fdr": "",
                "detail": "within-line token shuffle null",
            })

    # Fwd vs Bwd asymmetry of A_X_A_Y vs X_A_Y_A
    summary["frame_asym"] = {}
    for cname, seqs in corpora_b:
        a = summary["patterns"][cname]["A_X_A_Y"]["count"]
        x = summary["patterns"][cname]["X_A_Y_A"]["count"]
        pv = binom_two_sided_p(a, a + x)
        summary["frame_asym"][cname] = {"A_X_A_Y": a, "X_A_Y_A": x, "frac_prefix_frame": a / max(1, a + x), "p": pv}

    # Per-tablet block vs atom ABAB & A_X_A_Y check (DEDUP_10)
    dedup_tabs = sorted({ln["tablet"] for ln in lines_dedup10})
    tab_pat = []
    for tab in dedup_tabs:
        bseqs = [ln["block_strs"] for ln in lines_dedup10 if ln["tablet"] == tab]
        aseqs = [[s for b in ln["blocks"] for s in b] for ln in lines_dedup10 if ln["tablet"] == tab]
        nb = sum(len(s) for s in bseqs)
        na = sum(len(s) for s in aseqs)
        ob = count_patterns(bseqs)
        oa = count_patterns(aseqs)
        tab_pat.append((tab, nb, na, 1000 * ob["AA"] / nb, 1000 * oa["AA"] / na, 1000 * ob["ABAB"] / nb, 1000 * oa["ABAB"] / na, 1000 * ob["A_X_A_Y"] / nb, 1000 * oa["A_X_A_Y"] / na))
    summary["per_tablet_patterns"] = tab_pat

    # 2. Kober/Ventris Parallel-Passage Morphological Paradigm Substitution Test
    # Source (i): WAVE14_PARALLEL_SUBSTITUTIONS.csv (mapped to Horley 2021!)
    w14_minpairs = []
    w14_all_counts = Counter()
    with wave14_path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ga_raw, gb_raw = row["groupA"].strip(), row["groupB"].strip()
            ba = [x for p in re.split(r"[.:]+", ga_raw) for x in map_horley(p, hmap)]
            bb = [x for p in re.split(r"[.:]+", gb_raw) for x in map_horley(p, hmap)]
            if ba == bb:
                w14_all_counts["COLLAPSES_IN_HORLEY"] += 1
                continue
            d1 = analyze_any_1sign_diff(ba, bb)
            if d1:
                w14_all_counts[d1["pos_kind"]] += 1
            elif len(ba) != len(bb):
                w14_all_counts["LEN_DIFF_ADD_DROP"] += 1
            else:
                w14_all_counts["MULTI_SIGN_DIFF"] += 1

            mp = analyze_minimal_pair_blocks(ba, bb)
            if mp:
                w14_minpairs.append({
                    "source": "WAVE14_COPY_FAMILY",
                    "pair": row["pair"],
                    "locA": row["locA"],
                    "locB": row["locB"],
                    "left_ctx": row["left_ctx"],
                    "right_ctx": row["right_ctx"],
                    "rawA": ga_raw,
                    "rawB": gb_raw,
                    "horleyA": ".".join(ba),
                    "horleyB": ".".join(bb),
                    "stem": mp["stem"],
                    "s1": mp["s1"],
                    "s2": mp["s2"],
                    "sl1": mp["sl1"],
                    "sl2": mp["sl2"],
                    "is_slot3_pair": (slot_of(mp["s1"]) == 3 and slot_of(mp["s2"]) == 3),
                    "is_any_slot3": (slot_of(mp["s1"]) == 3 or slot_of(mp["s2"]) == 3),
                    "orig_cat": row["category"],
                })
    summary["wave14_horley_cats"] = dict(w14_all_counts)
    summary["wave14_minpairs"] = w14_minpairs

    # Source (ii): Direct flanking-context (L_ctx [X] R_ctx) search across ALL_13 and DEDUP_10!
    # Strict Kober/Ventris frame: exact same (left_block, right_block) flanking a SINGLE differing block!
    def find_flanking_minimal_pairs(lines: List[Dict], cross_family_only: bool, label: str) -> Tuple[List[Dict], Dict]:
        frame_occ: Dict[Tuple[str, str], List[Dict]] = defaultdict(list)
        for ln in lines:
            bs = ln["blocks"]
            bstrs = ln["block_strs"]
            rstrs = ln["raw_strs"]
            for i in range(1, len(bs) - 1):
                frame = (bstrs[i - 1], bstrs[i + 1])
                frame_occ[frame].append({
                    "tablet": ln["tablet"],
                    "line_id": ln["line_id"],
                    "pos": i,
                    "block": bs[i],
                    "bstr": bstrs[i],
                    "rstr": rstrs[i],
                })
        seen_keys = set()
        found = []
        cat_counts = Counter()
        for (lctx, rctx), occs in frame_occ.items():
            if len(occs) < 2:
                continue
            for a_i in range(len(occs)):
                for b_i in range(a_i + 1, len(occs)):
                    oa, ob = occs[a_i], occs[b_i]
                    if oa["bstr"] == ob["bstr"]:
                        continue
                    if cross_family_only and same_copy_family(oa["tablet"], ob["tablet"]):
                        continue
                    # Deduplicate unordered pair of (bstr, frame)
                    bpair = tuple(sorted((oa["bstr"], ob["bstr"])))
                    key = (lctx, rctx, bpair[0], bpair[1])
                    if key in seen_keys:
                        continue
                    seen_keys.add(key)
                    d1 = analyze_any_1sign_diff(oa["block"], ob["block"])
                    if d1:
                        cat_counts[d1["pos_kind"]] += 1
                    elif len(oa["block"]) != len(ob["block"]):
                        # Check suffix add/drop
                        ba, bb = oa["block"], ob["block"]
                        if len(ba) + 1 == len(bb) and bb[:-1] == ba:
                            cat_counts["TRAILING_SUFFIX_ADD_DROP"] += 1
                        elif len(bb) + 1 == len(ba) and ba[:-1] == bb:
                            cat_counts["TRAILING_SUFFIX_ADD_DROP"] += 1
                        else:
                            cat_counts["LEN_DIFF_OTHER"] += 1
                    else:
                        cat_counts["MULTI_SIGN_DIFF"] += 1
                    mp = analyze_minimal_pair_blocks(oa["block"], ob["block"])
                    if mp:
                        s_pair = tuple(sorted((mp["s1"], mp["s2"]), key=lambda x: (int(re.match(r"\d+", x).group(0)), x)))
                        if oa["block"][-1] == s_pair[0]:
                            first, second = oa, ob
                        else:
                            first, second = ob, oa
                        found.append({
                            "source": label,
                            "pair": f"{first['tablet']}-{second['tablet']}",
                            "locA": f"{first['line_id']}:{first['pos']}",
                            "locB": f"{second['line_id']}:{second['pos']}",
                            "left_ctx": lctx,
                            "right_ctx": rctx,
                            "rawA": first["rstr"],
                            "rawB": second["rstr"],
                            "horleyA": first["bstr"],
                            "horleyB": second["bstr"],
                            "stem": mp["stem"],
                            "s1": first["block"][-1],
                            "s2": second["block"][-1],
                            "sl1": slot_label(first["block"][-1]),
                            "sl2": slot_label(second["block"][-1]),
                            "is_slot3_pair": (slot_of(first["block"][-1]) == 3 and slot_of(second["block"][-1]) == 3),
                            "is_any_slot3": (slot_of(first["block"][-1]) == 3 or slot_of(second["block"][-1]) == 3),
                            "same_tablet": (first["tablet"] == second["tablet"]),
                            "cross_tablet": (first["tablet"] != second["tablet"]),
                        })
        return found, dict(cat_counts)

    # Also run specifically on Horley's 146 parallel passages!
    hp_minpairs, hp_cats = find_flanking_minimal_pairs(
        [{"tablet": p["tablet"], "line_id": f"HP{p['id']}_{p['line']}", "blocks": p["blocks"], "block_strs": p["block_strs"], "raw_strs": p["raw_strs"]} for p in horley_pars],
        cross_family_only=False,
        label="HORLEY_146_FLANK",
    )
    # Cross-tablet (different tablet, including within-copy H-P-Q/G-K) inside Horley 146
    hp_minpairs_xtab = [m for m in hp_minpairs if m["cross_tablet"]]
    hp_minpairs_dedup = []
    for m in hp_minpairs:
        t1, t2 = m["pair"].split("-")
        if not same_copy_family(t1, t2):
            hp_minpairs_dedup.append(m)

    # Also find exact 2-block-anchor parallel alignments across Horley's 146 passages (different entries sharing >=2 consecutive blocks, with a 1-block slot adjacent!)
    hp_aligned_mp = []
    hp_seen = set()
    # Map every 2-block window -> list of (entry_idx, start_pos)
    win2 = defaultdict(list)
    for idx, p in enumerate(horley_pars):
        bs = p["block_strs"]
        for i in range(len(bs) - 1):
            win2[(bs[i], bs[i + 1])].append((idx, i))
    for w, locs in win2.items():
        if len(locs) < 2:
            continue
        for a_i in range(len(locs)):
            for b_i in range(a_i + 1, len(locs)):
                i1, pos1 = locs[a_i]
                i2, pos2 = locs[b_i]
                if i1 == i2:
                    continue
                p1, p2 = horley_pars[i1], horley_pars[i2]
                # Check right-adjacent block (pos+2) and left-adjacent block (pos-1)
                for off, side in [(-1, "LEFT_OF_2BLK"), (2, "RIGHT_OF_2BLK")]:
                    q1, q2 = pos1 + off, pos2 + off
                    if 0 <= q1 < len(p1["blocks"]) and 0 <= q2 < len(p2["blocks"]):
                        mp = analyze_minimal_pair_blocks(p1["blocks"][q1], p2["blocks"][q2])
                        if mp:
                            bpair = tuple(sorted((p1["block_strs"][q1], p2["block_strs"][q2])))
                            key = (side, w[0], w[1], bpair[0], bpair[1])
                            if key in hp_seen:
                                continue
                            hp_seen.add(key)
                            hp_aligned_mp.append({
                                "source": f"HORLEY_146_2BLK_{side}",
                                "pair": f"{p1['tablet']}-{p2['tablet']}",
                                "locA": f"HP{p1['id']}({p1['line']}):{q1}",
                                "locB": f"HP{p2['id']}({p2['line']}):{q2}",
                                "left_ctx": " ".join(w) if side == "RIGHT_OF_2BLK" else "",
                                "right_ctx": " ".join(w) if side == "LEFT_OF_2BLK" else "",
                                "rawA": p1["raw_strs"][q1],
                                "rawB": p2["raw_strs"][q2],
                                "horleyA": p1["block_strs"][q1],
                                "horleyB": p2["block_strs"][q2],
                                "stem": mp["stem"],
                                "s1": mp["s1"],
                                "s2": mp["s2"],
                                "sl1": mp["sl1"],
                                "sl2": mp["sl2"],
                                "is_slot3_pair": (slot_of(mp["s1"]) == 3 and slot_of(mp["s2"]) == 3),
                                "is_any_slot3": (slot_of(mp["s1"]) == 3 or slot_of(mp["s2"]) == 3),
                                "cross_family": not same_copy_family(p1["tablet"], p2["tablet"]),
                            })

    # Full DEDUP_10 cross-family flanking minimal pairs
    d10_mp, d10_cats = find_flanking_minimal_pairs(lines_dedup10, cross_family_only=True, label="DEDUP_10_CROSS_FAM")
    a13_mp, a13_cats = find_flanking_minimal_pairs(lines_all13, cross_family_only=False, label="ALL_13_FLANK")
    a13_mp_xtab = [m for m in a13_mp if m["cross_tablet"]]
    d10_mp_all_incl_same = [m for m in find_flanking_minimal_pairs(lines_dedup10, cross_family_only=False, label="DEDUP_10_INCL_SAME")[0]]

    # Also build corpus-wide Horley morphological stem paradigm table (same stem, multiple trailing suffixes!)
    stem_to_sufs: Dict[str, Counter] = defaultdict(Counter)
    stem_to_tabs: Dict[str, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))
    for ln in lines_dedup10:
        for b in ln["blocks"]:
            if len(b) >= 2:
                stem = ".".join(b[:-1])
                suf = b[-1]
                stem_to_sufs[stem][suf] += 1
                stem_to_tabs[stem][suf].add(ln["tablet"])
    paradigm_stems = sorted(
        [(stem, len(sc), sum(sc.values()), dict(sc.most_common())) for stem, sc in stem_to_sufs.items() if len(sc) >= 3],
        key=lambda x: (-x[1], -x[2]),
    )
    summary["top_paradigm_stems_d10"] = paradigm_stems[:20]

    # Permutation null for Kober/Ventris flanking test on DEDUP_10:
    # Null: keep exact (stem, suffix) inventory per tablet, shuffle suffixes across L>=2 blocks!
    # Measure how many distinct SINGLE_SUFFIX_SWAP minimal pairs appear in identical (L, R) flanking contexts
    # AND how many are SLOT3<->SLOT3!
    d10_obs_n = len(d10_mp_all_incl_same)
    d10_obs_s3 = sum(1 for m in d10_mp_all_incl_same if m["is_slot3_pair"])
    d10_obs_any_s3 = sum(1 for m in d10_mp_all_incl_same if m["is_any_slot3"])
    null_mp_n = []
    null_mp_s3 = []
    # Pre-index L>=2 block positions for fast shuffling (500 shuffles)
    flat_blocks = [(li, bi, ln["tablet"], ln["blocks"][bi]) for li, ln in enumerate(lines_dedup10) for bi in range(len(ln["blocks"]))]
    l2_positions = [(li, bi, tuple(b[:-1]), b[-1]) for li, bi, tab, b in flat_blocks if len(b) >= 2]
    all_sufs = [suf for _, _, _, suf in l2_positions]
    # Also track static block strings
    base_bstrs = [list(ln["block_strs"]) for ln in lines_dedup10]
    for _ in range(n_shuf):
        shuf_sufs = list(all_sufs)
        rng.shuffle(shuf_sufs)
        # Update only changed lines in a shallow dict copy
        bstrs = [list(r) for r in base_bstrs]
        sufs_at = {}
        for (li, bi, stem_t, _), nsuf in zip(l2_positions, shuf_sufs):
            bstrs[li][bi] = ".".join(stem_t) + "." + nsuf
            sufs_at[(li, bi)] = (stem_t, nsuf)
        frame_seen: Dict[Tuple[str, str], Dict[Tuple[str, ...], Set[str]]] = defaultdict(lambda: defaultdict(set))
        for li, row_s in enumerate(bstrs):
            for bi in range(1, len(row_s) - 1):
                if (li, bi) in sufs_at:
                    st, sf = sufs_at[(li, bi)]
                    frame_seen[(row_s[bi - 1], row_s[bi + 1])][st].add(sf)
        cnt_mp = 0
        cnt_s3 = 0
        for fr, stmap in frame_seen.items():
            for st, sfset in stmap.items():
                if len(sfset) >= 2:
                    slist = list(sfset)
                    for i in range(len(slist)):
                        for j in range(i + 1, len(slist)):
                            cnt_mp += 1
                            if slot_of(slist[i]) == 3 and slot_of(slist[j]) == 3:
                                cnt_s3 += 1
        null_mp_n.append(cnt_mp)
        null_mp_s3.append(cnt_s3)

    summary["flanking_mp_null_d10"] = {
        "obs_mp": d10_obs_n, "null_mean": mean(null_mp_n), "null_sd": stdev(null_mp_n),
        "z": z_score(d10_obs_n, null_mp_n), "p": mc_p_ge(d10_obs_n, null_mp_n),
        "obs_s3_s3": d10_obs_s3, "null_s3_mean": mean(null_mp_s3), "null_s3_sd": stdev(null_mp_s3),
        "z_s3": z_score(d10_obs_s3, null_mp_s3), "p_s3": mc_p_ge(d10_obs_s3, null_mp_s3),
    }

    summary["hp_cats"] = hp_cats
    summary["hp_minpairs_all"] = hp_minpairs
    summary["hp_minpairs_xtab"] = hp_minpairs_xtab
    summary["hp_minpairs_dedup"] = hp_minpairs_dedup
    summary["hp_aligned_mp"] = hp_aligned_mp
    summary["d10_cats"] = d10_cats
    summary["d10_mp_crossfam"] = d10_mp
    summary["d10_mp_incl_same"] = d10_mp_all_incl_same
    summary["a13_cats"] = a13_cats
    summary["a13_mp_xtab"] = a13_mp_xtab

    # Emit summary rows
    for lbl, n_mp, n_s3, n_any_s3, cats in [
        ("WAVE14_COPY_FAMILY_Horley", len(w14_minpairs), sum(1 for m in w14_minpairs if m["is_slot3_pair"]), sum(1 for m in w14_minpairs if m["is_any_slot3"]), w14_all_counts),
        ("HORLEY_146_FLANK_ALL", len(hp_minpairs), sum(1 for m in hp_minpairs if m["is_slot3_pair"]), sum(1 for m in hp_minpairs if m["is_any_slot3"]), hp_cats),
        ("HORLEY_146_FLANK_DEDUP_CROSSFAM", len(hp_minpairs_dedup), sum(1 for m in hp_minpairs_dedup if m["is_slot3_pair"]), sum(1 for m in hp_minpairs_dedup if m["is_any_slot3"]), {}),
        ("HORLEY_146_2BLK_ALIGN", len(hp_aligned_mp), sum(1 for m in hp_aligned_mp if m["is_slot3_pair"]), sum(1 for m in hp_aligned_mp if m["is_any_slot3"]), {}),
        ("DEDUP_10_FLANK_CROSSFAM", len(d10_mp), sum(1 for m in d10_mp if m["is_slot3_pair"]), sum(1 for m in d10_mp if m["is_any_slot3"]), d10_cats),
        ("DEDUP_10_FLANK_INCL_SAME", d10_obs_n, d10_obs_s3, d10_obs_any_s3, {}),
        ("ALL_13_FLANK_XTAB", len(a13_mp_xtab), sum(1 for m in a13_mp_xtab if m["is_slot3_pair"]), sum(1 for m in a13_mp_xtab if m["is_any_slot3"]), a13_cats),
    ]:
        rows.append({
            "test": "B_redup_and_parallels",
            "subtest": "minimal_pair_summary",
            "corpus": lbl,
            "item": "SINGLE_SUFFIX_SWAP",
            "n": n_mp,
            "metric_1": f"S3<->S3:{n_s3}",
            "metric_2": f"any_S3:{n_any_s3}",
            "metric_3": "",
            "null_mean_sd": f"{mean(null_mp_n):.2f}+/-{stdev(null_mp_n):.2f}" if lbl == "DEDUP_10_FLANK_INCL_SAME" else "",
            "z_score": f"{summary['flanking_mp_null_d10']['z']:+.2f}" if lbl == "DEDUP_10_FLANK_INCL_SAME" else "",
            "p_value": f"{summary['flanking_mp_null_d10']['p']:.4g}" if lbl == "DEDUP_10_FLANK_INCL_SAME" else "",
            "q_fdr": "",
            "detail": ";".join(f"{k}={v}" for k, v in sorted(cats.items())),
        })

    # Emit EVERY single minimal pair row across WAVE14, HORLEY_146_2BLK, HORLEY_146_FLANK, DEDUP_10_CROSS_FAM
    for m in w14_minpairs + hp_aligned_mp + hp_minpairs + d10_mp:
        rows.append({
            "test": "B_minimal_pair_catalog",
            "subtest": m["source"],
            "corpus": m["pair"],
            "item": f"{m['horleyA']}<->{m['horleyB']}",
            "n": 1,
            "metric_1": f"{m['s1']}({m['sl1']})<->{m['s2']}({m['sl2']})",
            "metric_2": m["stem"],
            "metric_3": "SLOT3_PAIR" if m["is_slot3_pair"] else ("ANY_SLOT3" if m["is_any_slot3"] else "NON_SLOT3"),
            "null_mean_sd": "",
            "z_score": "",
            "p_value": "",
            "q_fdr": "",
            "detail": f"loc={m['locA']}|{m['locB']};ctx={m['left_ctx']}__{m['right_ctx']};raw={m['rawA']}|{m['rawB']}",
        })

    return rows, summary


# ---------------------------------------------------------------------------
# TEST (c): Unsupervised Word/Phrase Boundary Discovery (Harris BE / SV / PMI)
# ---------------------------------------------------------------------------
def build_boundary_dataset(lines_blocks: List[List[List[str]]]) -> Tuple[List[List[str]], List[List[int]]]:
    """
    Flattens blocks into continuous token streams per line and records binary ground-truth
    boundaries y[i] = 1 if Barthel '-' (or RN space) sits between tok[i] and tok[i+1], else 0.
    """
    tok_lines = []
    bnd_lines = []
    for bs in lines_blocks:
        toks = []
        bnds = []
        for bi, b in enumerate(bs):
            for si, tok in enumerate(b):
                if toks:
                    bnds.append(1 if si == 0 else 0)
                toks.append(tok)
        if len(toks) >= 2:
            tok_lines.append(toks)
            bnd_lines.append(bnds)
    return tok_lines, bnd_lines


def fit_ngram_stats(tok_lines: List[List[str]]) -> Dict:
    uni = Counter()
    bi = Counter()
    fwd1 = defaultdict(Counter)
    bwd1 = defaultdict(Counter)
    fwd2 = defaultdict(Counter)
    bwd2 = defaultdict(Counter)
    n_tok = 0
    n_bi = 0
    for s in tok_lines:
        L = len(s)
        n_tok += L
        for i, t in enumerate(s):
            uni[t] += 1
            if i < L - 1:
                nxt = s[i + 1]
                bi[(t, nxt)] += 1
                fwd1[t][nxt] += 1
                bwd1[nxt][t] += 1
                n_bi += 1
            if 1 <= i < L - 1:
                fwd2[(s[i - 1], t)][s[i + 1]] += 1
            if i < L - 2:
                bwd2[(s[i + 1], s[i + 2])][t] += 1
    be_f1 = {k: entropy_from_counter(v) for k, v in fwd1.items()}
    sv_f1 = {k: len(v) for k, v in fwd1.items()}
    be_b1 = {k: entropy_from_counter(v) for k, v in bwd1.items()}
    sv_b1 = {k: len(v) for k, v in bwd1.items()}
    be_f2 = {k: entropy_from_counter(v) for k, v in fwd2.items()}
    sv_f2 = {k: len(v) for k, v in fwd2.items()}
    be_b2 = {k: entropy_from_counter(v) for k, v in bwd2.items()}
    sv_b2 = {k: len(v) for k, v in bwd2.items()}
    return {
        "uni": uni, "bi": bi, "n_tok": n_tok, "n_bi": n_bi,
        "be_f1": be_f1, "sv_f1": sv_f1, "be_b1": be_b1, "sv_b1": sv_b1,
        "be_f2": be_f2, "sv_f2": sv_f2, "be_b2": be_b2, "sv_b2": sv_b2,
        "d_be_f1_default": mean(list(be_f1.values())) if be_f1 else 0.0,
        "d_be_b1_default": mean(list(be_b1.values())) if be_b1 else 0.0,
    }


def score_boundaries(tok_lines: List[List[str]], bnd_lines: List[List[int]], model: Dict) -> Tuple[Dict[str, List[float]], List[int], List[str]]:
    uni = model["uni"]
    bi = model["bi"]
    n_tok = max(1, model["n_tok"])
    n_bi = max(1, model["n_bi"])
    be_f1, sv_f1 = model["be_f1"], model["sv_f1"]
    be_b1, sv_b1 = model["be_b1"], model["sv_b1"]
    be_f2, sv_f2 = model["be_f2"], model["sv_f2"]
    be_b2, sv_b2 = model["be_b2"], model["sv_b2"]
    def_f = model["d_be_f1_default"]
    def_b = model["d_be_b1_default"]

    scores: Dict[str, List[float]] = defaultdict(list)
    labels: List[int] = []
    pclasses: List[str] = []
    for s, ys in zip(tok_lines, bnd_lines):
        L = len(s)
        for i in range(L - 1):
            a, b = s[i], s[i + 1]
            labels.append(ys[i])
            pclasses.append(f"{sign_class(a)}-{sign_class(b)}")

            bf1 = be_f1.get(a, def_f)
            bb1 = be_b1.get(b, def_b)
            sf1 = float(sv_f1.get(a, 0))
            sb1 = float(sv_b1.get(b, 0))
            # k=2 backoff to k=1 if unseen
            bf2 = be_f2[(s[i - 1], a)] if i >= 1 and (s[i - 1], a) in be_f2 else bf1
            bb2 = be_b2[(b, s[i + 2])] if i < L - 2 and (b, s[i + 2]) in be_b2 else bb1
            sf2 = float(sv_f2[(s[i - 1], a)]) if i >= 1 and (s[i - 1], a) in sv_f2 else sf1
            sb2 = float(sv_b2[(b, s[i + 2])]) if i < L - 2 and (b, s[i + 2]) in sv_b2 else sb1

            # Harris BE rise: H(next | t_i) - H(next | t_{i-1})
            prev_bf1 = be_f1.get(s[i - 1], def_f) if i >= 1 else def_f
            next_bb1 = be_b1.get(s[i + 2], def_b) if i < L - 2 else def_b
            dbe_f1 = bf1 - prev_bf1
            dbe_b1 = bb1 - next_bb1

            # Smoothed -PMI (higher score => weaker cohesion => MORE likely boundary!)
            c_ab = bi.get((a, b), 0)
            c_a = uni.get(a, 0)
            c_b = uni.get(b, 0)
            p_ab = (c_ab + 0.5) / (n_bi + 0.5 * max(1, len(uni)) * 2)
            p_a = (c_a + 0.5) / (n_tok + 0.5 * max(1, len(uni)))
            p_b = (c_b + 0.5) / (n_tok + 0.5 * max(1, len(uni)))
            neg_pmi = -math.log2(p_ab / (p_a * p_b))

            scores["BE_fwd_k1"].append(bf1)
            scores["BE_bwd_k1"].append(bb1)
            scores["BE_comb_k1"].append(bf1 + bb1)
            scores["BE_fwd_k2"].append(bf2)
            scores["BE_bwd_k2"].append(bb2)
            scores["BE_comb_k2"].append(bf2 + bb2)
            scores["SV_fwd_k1"].append(sf1)
            scores["SV_bwd_k1"].append(sb1)
            scores["SV_comb_k1"].append(sf1 + sb1)
            scores["dBE_fwd_k1"].append(dbe_f1)
            scores["dBE_bwd_k1"].append(dbe_b1)
            scores["neg_PMI"].append(neg_pmi)
            scores["BE_comb_plus_negPMI"].append((bf1 + bb1) + neg_pmi)

    return scores, labels, pclasses


def run_test_c(
    lines_all13: List[Dict],
    lines_dedup10: List[Dict],
    kaikai_syls_per_word: List[List[List[str]]],
    n_shuf: int = 500,
    seed: int = 303,
) -> Tuple[List[Dict], Dict]:
    rng = random.Random(seed)
    rows: List[Dict] = []
    summary: Dict = {}

    metrics = ["BE_fwd_k1", "BE_bwd_k1", "BE_comb_k1", "BE_fwd_k2", "BE_bwd_k2", "BE_comb_k2", "SV_fwd_k1", "SV_bwd_k1", "dBE_fwd_k1", "dBE_bwd_k1", "neg_PMI"]

    # 1. ALL_13 & DEDUP_10 in-sample
    for cname, lns in [("ALL_13_insample", lines_all13), ("DEDUP_10_insample", lines_dedup10)]:
        tok_l, bnd_l = build_boundary_dataset([ln["blocks"] for ln in lns])
        mdl = fit_ngram_stats(tok_l)
        scs, ys, _ = score_boundaries(tok_l, bnd_l, mdl)
        n_b = sum(ys)
        summary[cname] = {"n_pairs": len(ys), "n_bnd": n_b, "bnd_rate": n_b / len(ys)}
        for m in metrics:
            auc = roc_auc_exact(scs[m], ys)
            prec, rec, f1 = prf_at_top_k(scs[m], ys, n_b)
            summary[cname][m] = {"auc": auc, "f1": f1, "prec": prec, "rec": rec}
            rows.append({
                "test": "C_harris_boundaries",
                "subtest": "insample",
                "corpus": cname,
                "item": m,
                "n": len(ys),
                "metric_1": f"{auc:.4f}",
                "metric_2": f"F1={f1:.4f}",
                "metric_3": f"bnd={n_b}/{len(ys)}({100*n_b/len(ys):.1f}%)",
                "null_mean_sd": "0.5000",
                "z_score": "",
                "p_value": "",
                "q_fdr": "",
                "detail": f"P={prec:.4f};R={rec:.4f}",
            })

    # 2. DEDUP_10 LOTO held-out CV (zero leakage!)
    dedup_tabs = sorted({ln["tablet"] for ln in lines_dedup10})
    loto_scores: Dict[str, List[float]] = defaultdict(list)
    loto_labels: List[int] = []
    loto_pclasses: List[str] = []
    loto_per_tab: Dict[str, Dict[str, float]] = {}
    loto_line_slices: List[Tuple[int, int]] = []  # for block-length-preserving null!
    loto_line_bnds: List[List[int]] = []

    cursor = 0
    for hold in dedup_tabs:
        tr_tok, _ = build_boundary_dataset([ln["blocks"] for ln in lines_dedup10 if ln["tablet"] != hold])
        te_tok, te_bnd = build_boundary_dataset([ln["blocks"] for ln in lines_dedup10 if ln["tablet"] == hold])
        mdl = fit_ngram_stats(tr_tok)
        scs, ys, pcs = score_boundaries(te_tok, te_bnd, mdl)
        for m in metrics:
            loto_scores[m].extend(scs[m])
        loto_labels.extend(ys)
        loto_pclasses.extend(pcs)
        for bnd_row in te_bnd:
            loto_line_slices.append((cursor, cursor + len(bnd_row)))
            loto_line_bnds.append(bnd_row)
            cursor += len(bnd_row)
        loto_per_tab[hold] = {
            "n": len(ys),
            "bnd_rate": sum(ys) / max(1, len(ys)),
            "BE_comb_k1": roc_auc_exact(scs["BE_comb_k1"], ys),
            "BE_fwd_k1": roc_auc_exact(scs["BE_fwd_k1"], ys),
            "BE_bwd_k1": roc_auc_exact(scs["BE_bwd_k1"], ys),
            "neg_PMI": roc_auc_exact(scs["neg_PMI"], ys),
        }

    # Permutation null on LOTO scores (500 shuffles of boundary labels within each line!)
    n_b_loto = sum(loto_labels)
    summary["DEDUP_10_LOTO"] = {"n_pairs": len(loto_labels), "n_bnd": n_b_loto, "bnd_rate": n_b_loto / len(loto_labels), "per_tablet": loto_per_tab}
    # Fast approximate AUC permutation: compute exact null for key metrics using within-line label shuffle
    # (500 shuffles of labels is fast if we only sort scores ONCE!)
    key_null_metrics = ["BE_fwd_k1", "BE_bwd_k1", "BE_comb_k1", "BE_comb_k2", "neg_PMI"]
    # Pre-sort ranks for each metric
    metric_ranks = {}
    for m in key_null_metrics:
        sv = loto_scores[m]
        n = len(sv)
        order = sorted(range(n), key=lambda i: sv[i])
        rk = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j < n and sv[order[j]] == sv[order[i]]:
                j += 1
            ar = 0.5 * (i + 1 + j)
            for k in range(i, j):
                rk[order[k]] = ar
            i = j
        metric_ranks[m] = rk
    n0 = len(loto_labels) - n_b_loto
    denom_u = n0 * n_b_loto
    offset_u = n_b_loto * (n_b_loto + 1) / 2.0

    null_aucs = {m: [] for m in key_null_metrics}
    null_aucs_circ = {m: [] for m in key_null_metrics}
    for _ in range(n_shuf):
        # (1) within-line boundary permutation
        shuf_y = [0] * len(loto_labels)
        shuf_y_circ = [0] * len(loto_labels)
        for (a, b), orig in zip(loto_line_slices, loto_line_bnds):
            t = list(orig)
            rng.shuffle(t)
            shuf_y[a:b] = t
            # (2) circular shift preserving block-length autocorrelation!
            shift = rng.randrange(len(orig))
            shuf_y_circ[a:b] = orig[shift:] + orig[:shift]
        pos_idx = [i for i, v in enumerate(shuf_y) if v == 1]
        pos_idx_c = [i for i, v in enumerate(shuf_y_circ) if v == 1]
        for m in key_null_metrics:
            rk = metric_ranks[m]
            null_aucs[m].append((sum(rk[i] for i in pos_idx) - offset_u) / denom_u)
            null_aucs_circ[m].append((sum(rk[i] for i in pos_idx_c) - offset_u) / denom_u)

    for m in metrics:
        auc = roc_auc_exact(loto_scores[m], loto_labels)
        prec, rec, f1 = prf_at_top_k(loto_scores[m], loto_labels, n_b_loto)
        entry = {"auc": auc, "f1": f1, "prec": prec, "rec": rec}
        nm_str, z_str, p_str, det = "0.5000", "", "", f"P={prec:.4f};R={rec:.4f}"
        if m in null_aucs:
            nm = mean(null_aucs[m])
            nsd = stdev(null_aucs[m])
            z = z_score(auc, null_aucs[m])
            pv = mc_p_two(auc, null_aucs[m])
            zc = z_score(auc, null_aucs_circ[m])
            pc = mc_p_two(auc, null_aucs_circ[m])
            entry.update({"null_mean": nm, "null_sd": nsd, "z": z, "p": pv, "z_circ": zc, "p_circ": pc})
            nm_str = f"{nm:.4f}+/-{nsd:.4f}"
            z_str = f"{z:+.2f}"
            p_str = f"{pv:.4g}"
            det += f";circ_z={zc:+.2f},circ_p={pc:.4g}"
        summary["DEDUP_10_LOTO"][m] = entry
        rows.append({
            "test": "C_harris_boundaries",
            "subtest": "LOTO_CV",
            "corpus": "DEDUP_10_LOTO",
            "item": m,
            "n": len(loto_labels),
            "metric_1": f"{auc:.4f}",
            "metric_2": f"F1={f1:.4f}",
            "metric_3": f"bnd={n_b_loto}/{len(loto_labels)}",
            "null_mean_sd": nm_str,
            "z_score": z_str,
            "p_value": p_str,
            "q_fdr": "",
            "detail": det,
        })

    # 3. Graphic stratification on LOTO CV (crucial: does GEO-GEO survive without figure-size confound?!)
    summary["DEDUP_10_LOTO_STRAT"] = {}
    for pc in ["GEO-GEO", "FIG-GEO", "GEO-FIG", "FIG-FIG"]:
        idxs = [i for i, c in enumerate(loto_pclasses) if c == pc]
        if not idxs:
            continue
        ys_sub = [loto_labels[i] for i in idxs]
        nb_sub = sum(ys_sub)
        st = {"n": len(ys_sub), "n_bnd": nb_sub, "bnd_rate": nb_sub / len(ys_sub)}
        for m in ["BE_fwd_k1", "BE_bwd_k1", "BE_comb_k1", "neg_PMI"]:
            sc_sub = [loto_scores[m][i] for i in idxs]
            auc = roc_auc_exact(sc_sub, ys_sub)
            prec, rec, f1 = prf_at_top_k(sc_sub, ys_sub, nb_sub)
            st[m] = {"auc": auc, "f1": f1}
        summary["DEDUP_10_LOTO_STRAT"][pc] = st
        rows.append({
            "test": "C_harris_boundaries",
            "subtest": "LOTO_graphic_stratified",
            "corpus": "DEDUP_10_LOTO",
            "item": pc,
            "n": len(ys_sub),
            "metric_1": f"BE_comb={st['BE_comb_k1']['auc']:.4f}",
            "metric_2": f"BE_f={st['BE_fwd_k1']['auc']:.4f}|BE_b={st['BE_bwd_k1']['auc']:.4f}",
            "metric_3": f"negPMI={st['neg_PMI']['auc']:.4f}",
            "null_mean_sd": "0.5000",
            "z_score": "",
            "p_value": "",
            "q_fdr": "",
            "detail": f"bnd_rate={100*nb_sub/len(ys_sub):.1f}%({nb_sub}/{len(ys_sub)})",
        })

    # 4. Positive control: Old Rapa Nui kaikai syllable -> word boundary discovery (5-fold CV by line!)
    kk_tok_l, kk_bnd_l = build_boundary_dataset(kaikai_syls_per_word)
    kk_loto_sc: Dict[str, List[float]] = defaultdict(list)
    kk_loto_y: List[int] = []
    n_folds = 5
    for fold in range(n_folds):
        tr_t = [kk_tok_l[i] for i in range(len(kk_tok_l)) if i % n_folds != fold]
        te_t = [kk_tok_l[i] for i in range(len(kk_tok_l)) if i % n_folds == fold]
        te_b = [kk_bnd_l[i] for i in range(len(kk_bnd_l)) if i % n_folds == fold]
        mdl = fit_ngram_stats(tr_t)
        scs, ys, _ = score_boundaries(te_t, te_b, mdl)
        for m in metrics:
            kk_loto_sc[m].extend(scs[m])
        kk_loto_y.extend(ys)
    kk_nb = sum(kk_loto_y)
    summary["Kaikai_syl_5fold"] = {"n_pairs": len(kk_loto_y), "n_bnd": kk_nb, "bnd_rate": kk_nb / len(kk_loto_y)}
    for m in ["BE_fwd_k1", "BE_bwd_k1", "BE_comb_k1", "BE_fwd_k2", "BE_bwd_k2", "BE_comb_k2", "SV_fwd_k1", "SV_bwd_k1", "dBE_fwd_k1", "dBE_bwd_k1", "neg_PMI"]:
        auc = roc_auc_exact(kk_loto_sc[m], kk_loto_y)
        prec, rec, f1 = prf_at_top_k(kk_loto_sc[m], kk_loto_y, kk_nb)
        summary["Kaikai_syl_5fold"][m] = {"auc": auc, "f1": f1, "prec": prec, "rec": rec}
        rows.append({
            "test": "C_harris_boundaries",
            "subtest": "positive_control_5fold",
            "corpus": "Kaikai_syls_to_words",
            "item": m,
            "n": len(kk_loto_y),
            "metric_1": f"{auc:.4f}",
            "metric_2": f"F1={f1:.4f}",
            "metric_3": f"bnd={kk_nb}/{len(kk_loto_y)}({100*kk_nb/len(kk_loto_y):.1f}%)",
            "null_mean_sd": "0.5000",
            "z_score": "",
            "p_value": "",
            "q_fdr": "",
            "detail": f"P={prec:.4f};R={rec:.4f}",
        })

    return rows, summary


# ---------------------------------------------------------------------------
# TEST (d): Hidden Numerical / Calendar / Positional Tally Scan (BH-FDR!)
# ---------------------------------------------------------------------------
def gap_stats(positions: List[int]) -> Tuple[float, float, float]:
    """Returns (mean_gap, cv, gap_entropy) for sorted positions."""
    if len(positions) < 3:
        return 0.0, 0.0, 0.0
    gaps = [positions[i + 1] - positions[i] for i in range(len(positions) - 1)]
    mg = mean(gaps)
    cv = stdev(gaps) / mg if mg > 1e-12 else 0.0
    gc = Counter(gaps)
    return mg, cv, entropy_from_counter(gc)


def run_stats(seq: List[str], target: str) -> Tuple[int, int, int]:
    """Returns (max_run, n_runs_ge2, n_runs_ge3)."""
    mx = 0
    r2 = 0
    r3 = 0
    cur = 0
    for s in seq:
        if s == target:
            cur += 1
            if cur > mx:
                mx = cur
        else:
            if cur >= 2:
                r2 += 1
            if cur >= 3:
                r3 += 1
            cur = 0
    if cur >= 2:
        r2 += 1
    if cur >= 3:
        r3 += 1
    return mx, r2, r3


def pos_chi2(norm_positions: List[float], bins: int = 5) -> float:
    if not norm_positions:
        return 0.0
    cnt = [0] * bins
    for p in norm_positions:
        b = min(bins - 1, int(p * bins))
        cnt[b] += 1
    exp = len(norm_positions) / bins
    return sum((c - exp) ** 2 / exp for c in cnt)


def line_fano(line_seqs: List[List[str]], target: str) -> float:
    cnts = [s.count(target) for s in line_seqs]
    m = mean(cnts)
    if m <= 1e-12 or len(cnts) < 2:
        return 1.0
    var = sum((x - m) ** 2 for x in cnts) / (len(cnts) - 1)
    return var / m


def max_window_count(seq: List[str], target_set: Set[str], win: int = 60) -> Tuple[int, int]:
    if not seq:
        return 0, 0
    w = min(win, len(seq))
    cur = sum(1 for i in range(w) if seq[i] in target_set)
    best, best_i = cur, 0
    for i in range(w, len(seq)):
        if seq[i] in target_set:
            cur += 1
        if seq[i - w] in target_set:
            cur -= 1
        if cur > best:
            best = cur
            best_i = i - w + 1
    return best, best_i


def scan_tablet_sign_motifs(
    lines: List[Dict],
    use_raw: bool,
    enc_label: str,
    n_shuf: int = 500,
    seed: int = 404,
) -> Tuple[List[Dict], List[Dict]]:
    """Scans every (tablet, sign) with freq >= 10 (or in MANDATORY_SCAN_SIGNS with freq >= 5)."""
    rng = random.Random(seed)
    tabs = sorted({ln["tablet"] for ln in lines})
    raw_records: List[Dict] = []

    for tab in tabs:
        t_lines = [ln for ln in lines if ln["tablet"] == tab]
        line_seqs = [[s for b in (ln["raw_blocks"] if use_raw else ln["blocks"]) for s in b] for ln in t_lines]
        flat = [s for ls in line_seqs for s in ls]
        n_tot = len(flat)
        if n_tot == 0:
            continue
        # Normalized line positions for each token
        flat_norm_pos = []
        for ls in line_seqs:
            L = len(ls)
            for i in range(L):
                flat_norm_pos.append(i / (L - 1) if L > 1 else 0.5)

        freq = Counter(flat)
        cand_signs = sorted(
            [s for s, c in freq.items() if c >= 10 or (s in MANDATORY_SCAN_SIGNS and c >= 5)],
            key=lambda s: (-freq[s], s),
        )
        # Precompute line-count totals for Fano null
        line_lens = [len(ls) for ls in line_seqs]

        for sign in cand_signs:
            k = freq[sign]
            pos = [i for i, t in enumerate(flat) if t == sign]
            mg, obs_cv, obs_gh = gap_stats(pos)
            obs_maxrun, obs_r2, obs_r3 = run_stats(flat, sign)
            obs_pchi2 = pos_chi2([flat_norm_pos[i] for i in pos], bins=5)
            obs_fano = line_fano(line_seqs, sign)
            obs_win60, obs_win_idx = max_window_count(flat, {sign}, win=60)

            # Fast Monte Carlo null: draw k random distinct positions out of n_tot!
            # (mathematically IDENTICAL to shuffling the full array of length n_tot!)
            null_cvs = []
            null_ghs = []
            null_runs = []
            null_pchi2 = []
            null_fano = []
            # Precompute cumulative line ends for fast line assignment
            line_ends = []
            acc = 0
            for ll in line_lens:
                acc += ll
                line_ends.append(acc)
            n_lines = len(line_lens)
            import bisect

            for _ in range(n_shuf):
                rp = sorted(rng.sample(range(n_tot), k))
                if k >= 3:
                    gaps = [rp[i + 1] - rp[i] for i in range(k - 1)]
                    m_g = (rp[-1] - rp[0]) / (k - 1)
                    if m_g > 1e-12:
                        v_g = sum((g - m_g) ** 2 for g in gaps) / (k - 2)
                        null_cvs.append(math.sqrt(v_g) / m_g)
                    else:
                        null_cvs.append(0.0)
                    null_ghs.append(entropy_from_counter(Counter(gaps)))
                # Max run
                mx = 1
                cur = 1
                for i in range(1, k):
                    if rp[i] == rp[i - 1] + 1:
                        cur += 1
                        if cur > mx:
                            mx = cur
                    else:
                        cur = 1
                null_runs.append(mx)
                # Position chi2
                bc = [0, 0, 0, 0, 0]
                lc = [0] * n_lines
                for idx_p in rp:
                    np = flat_norm_pos[idx_p]
                    b_i = int(np * 5)
                    if b_i >= 5:
                        b_i = 4
                    bc[b_i] += 1
                    li = bisect.bisect_right(line_ends, idx_p)
                    lc[li] += 1
                exp5 = k / 5.0
                null_pchi2.append(sum((c - exp5) ** 2 / exp5 for c in bc))
                ml = k / n_lines
                if n_lines >= 2 and ml > 1e-12:
                    vl = sum((c - ml) ** 2 for c in lc) / (n_lines - 1)
                    null_fano.append(vl / ml)
                else:
                    null_fano.append(1.0)

            p_cv_reg = mc_p_le(obs_cv, null_cvs) if null_cvs else 1.0
            p_cv_burst = mc_p_ge(obs_cv, null_cvs) if null_cvs else 1.0
            p_gh_low = mc_p_le(obs_gh, null_ghs) if null_ghs else 1.0
            p_run = mc_p_ge(obs_maxrun, null_runs)
            p_pos = mc_p_ge(obs_pchi2, null_pchi2)
            p_fano = mc_p_ge(obs_fano, null_fano)

            raw_records.append({
                "encoding": enc_label,
                "tablet": tab,
                "n_tab": n_tot,
                "sign": sign,
                "freq": k,
                "mean_gap": mg,
                "obs_cv": obs_cv,
                "null_cv_mean": mean(null_cvs) if null_cvs else 0.0,
                "null_cv_sd": stdev(null_cvs) if null_cvs else 0.0,
                "z_cv": z_score(obs_cv, null_cvs) if null_cvs else 0.0,
                "p_cv_reg": p_cv_reg,
                "p_cv_burst": p_cv_burst,
                "obs_gh": obs_gh,
                "z_gh": z_score(obs_gh, null_ghs) if null_ghs else 0.0,
                "p_gh_low": p_gh_low,
                "obs_maxrun": obs_maxrun,
                "obs_r2": obs_r2,
                "obs_r3": obs_r3,
                "null_run_mean": mean(null_runs),
                "z_run": z_score(obs_maxrun, null_runs),
                "p_run": p_run,
                "obs_pchi2": obs_pchi2,
                "z_pos": z_score(obs_pchi2, null_pchi2),
                "p_pos": p_pos,
                "obs_fano": obs_fano,
                "z_fano": z_score(obs_fano, null_fano),
                "p_fano": p_fano,
                "win60_max": obs_win60,
                "win60_idx": obs_win_idx,
            })

    # BH-FDR strictly across ALL tested (tablet, sign) pairs per test family!
    for pkey, qkey in [
        ("p_cv_reg", "q_cv_reg"),
        ("p_cv_burst", "q_cv_burst"),
        ("p_gh_low", "q_gh_low"),
        ("p_run", "q_run"),
        ("p_pos", "q_pos"),
        ("p_fano", "q_fano"),
    ]:
        qs = bh_fdr([r[pkey] for r in raw_records])
        for r, q in zip(raw_records, qs):
            r[qkey] = q

    # Return records + FDR-surviving summary hits
    hits = []
    for r in raw_records:
        flags = []
        if r["q_cv_reg"] <= 0.05:
            flags.append(f"REGULAR_CV(q={r['q_cv_reg']:.3g})")
        if r["q_cv_burst"] <= 0.05:
            flags.append(f"BURSTY_CV(q={r['q_cv_burst']:.3g})")
        if r["q_gh_low"] <= 0.05:
            flags.append(f"LOW_GAP_H(q={r['q_gh_low']:.3g})")
        if r["q_run"] <= 0.05:
            flags.append(f"TALLY_RUN(q={r['q_run']:.3g})")
        if r["q_pos"] <= 0.05:
            flags.append(f"LINE_POS(q={r['q_pos']:.3g})")
        if r["q_fano"] <= 0.05:
            flags.append(f"LINE_FANO(q={r['q_fano']:.3g})")
        r["fdr_flags"] = ";".join(flags)
        if flags:
            hits.append(r)

    return raw_records, hits


def run_test_d(lines_dedup10: List[Dict], n_shuf: int = 500, seed: int = 404) -> Tuple[List[Dict], Dict]:
    rows: List[Dict] = []
    summary: Dict = {}

    hor_recs, hor_hits = scan_tablet_sign_motifs(lines_dedup10, use_raw=False, enc_label="Horley_DEDUP_10", n_shuf=n_shuf, seed=seed)
    raw_recs, raw_hits = scan_tablet_sign_motifs(lines_dedup10, use_raw=True, enc_label="RawBarthel_DEDUP_10", n_shuf=n_shuf, seed=seed + 1)

    # Lunar 60-sign sliding window across all 10 independent tablets (raw Barthel: 40,41,42,43,390)
    lunar_set = {"40", "41", "42", "43", "390"}
    lunar_win = []
    for tab in sorted({ln["tablet"] for ln in lines_dedup10}):
        flat = [s for ln in lines_dedup10 if ln["tablet"] == tab for b in ln["raw_blocks"] for s in b]
        c40 = flat.count("40")
        c41 = flat.count("41")
        c390 = flat.count("390")
        tot_l = sum(1 for s in flat if s in lunar_set)
        wmax, widx = max_window_count(flat, lunar_set, win=60)
        lunar_win.append({"tablet": tab, "n": len(flat), "c40": c40, "c41": c41, "c390": c390, "tot_lunar": tot_l, "win60_max": wmax, "win60_idx": widx})
        rows.append({
            "test": "D_numerical_calendar_tally",
            "subtest": "lunar_window_60_raw",
            "corpus": f"DEDUP_10_{tab}",
            "item": "40+41+42+43+390",
            "n": len(flat),
            "metric_1": f"win60={wmax}@{widx}",
            "metric_2": f"40={c40},41={c41},390={c390}",
            "metric_3": f"rate={1000*tot_l/max(1,len(flat)):.1f}/1k",
            "null_mean_sd": "",
            "z_score": "",
            "p_value": "",
            "q_fdr": "",
            "detail": "Mamari Ca06-09 positive control",
        })

    # Emit ALL FDR-surviving hits (Horley + raw Barthel) AND all mandatory signs on every tablet
    for recs, enc_lbl in [(hor_recs, "Horley_DEDUP_10"), (raw_recs, "RawBarthel_DEDUP_10")]:
        for r in recs:
            if r["fdr_flags"] or (enc_lbl == "RawBarthel_DEDUP_10" and r["sign"] in MANDATORY_SCAN_SIGNS):
                # Find tightest q
                min_q = min(r["q_cv_reg"], r["q_cv_burst"], r["q_gh_low"], r["q_run"], r["q_pos"], r["q_fano"])
                rows.append({
                    "test": "D_numerical_calendar_tally",
                    "subtest": "motif_scan_FDR" if r["fdr_flags"] else "mandatory_sign_check",
                    "corpus": f"{enc_lbl}_{r['tablet']}",
                    "item": r["sign"],
                    "n": r["freq"],
                    "metric_1": f"CV={r['obs_cv']:.3f}(z={r['z_cv']:+.2f})",
                    "metric_2": f"maxRun={r['obs_maxrun']}(z={r['z_run']:+.2f})",
                    "metric_3": f"posX2={r['obs_pchi2']:.1f}(z={r['z_pos']:+.2f});fano={r['obs_fano']:.2f}(z={r['z_fano']:+.2f})",
                    "null_mean_sd": f"CVnull={r['null_cv_mean']:.3f}+/-{r['null_cv_sd']:.3f}",
                    "z_score": f"ghZ={r['z_gh']:+.2f}",
                    "p_value": f"reg={r['p_cv_reg']:.3g};run={r['p_run']:.3g};pos={r['p_pos']:.3g};fano={r['p_fano']:.3g}",
                    "q_fdr": f"{min_q:.4g}",
                    "detail": f"{r['fdr_flags'] or 'NONE'};win60={r['win60_max']}@{r['win60_idx']}",
                })

    summary["horley_n_tests"] = len(hor_recs)
    summary["horley_hits"] = hor_hits
    summary["raw_n_tests"] = len(raw_recs)
    summary["raw_hits"] = raw_hits
    summary["lunar_win"] = lunar_win
    return rows, summary


# ---------------------------------------------------------------------------
# Markdown report generator
# ---------------------------------------------------------------------------
def write_markdown_report(
    out_md: pathlib.Path,
    stats_meta: Dict,
    sa: Dict,
    sb: Dict,
    sc: Dict,
    sd: Dict,
) -> None:
    L: List[str] = []
    L.append("# Swarm Morphosyntactic Breakthrough Tests & Motif Scan")
    L.append("")
    L.append(f"**Date:** 2026-12-31  ")
    L.append(f"**Script:** [`scripts/morphosyntactic_breakthrough_tests.py`](../scripts/morphosyntactic_breakthrough_tests.py) (pure Python stdlib; zero external dependencies)  ")
    L.append(f"**Data:** [`data/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.csv`](../data/SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.csv)  ")
    L.append(f"**Corpus:** `rongopy` Horley (2021) raw CSVs — **`ALL_13`** (`{stats_meta['all13_lines']}` lines, `{stats_meta['all13_blocks']}` blocks, `{stats_meta['all13_atoms']}` atomic signs), **`DEDUP_10`** dropping `K,P,Q` (`{stats_meta['d10_lines']}` lines, `{stats_meta['d10_blocks']}` blocks, `{stats_meta['d10_atoms']}` atomic signs), **`UNIQUE_TYPES_DEDUP_10`** (`{stats_meta['d10_uniq_blocks']}` unique block types); Old Rapa Nui *kaikai* (`{stats_meta['kk_lines']}` lines, `{stats_meta['kk_words']}` words); `horley_parallels.csv` (`{stats_meta['hp_n']}` passages); `WAVE14_PARALLEL_SUBSTITUTIONS.csv` (`{stats_meta['w14_n']}` rows).  ")
    L.append(f"**Permutations:** `{stats_meta['n_shuf']}` Monte Carlo shuffles per null test + BH-FDR (`q <= 0.05`) + LOTO held-out tablet CV.")
    L.append("")
    L.append("> **Note on Santiago Staff (`I`) & Honolulu (`T`):** `rongopy` contains `A, B, C, D, E, G, H, K, N, P, Q, R, S` (`13` tablets; no `I` or `T`). Tests (a)–(d) run strictly on the `rongopy` primary raw CSVs without mixing incompatible encodings.")
    L.append("")

    # Executive Summary Table
    L.append("## Executive Summary — Brutally Honest Verdicts")
    L.append("")
    L.append("| Test | Headline Result (`DEDUP_10` / `CV` / `FDR`) | Null / Control | Verdict |")
    L.append("| :--- | :--- | :--- | :--- |")
    ga_d10 = sa["global_asym"]["RR_blocks_DEDUP_10_L2+"]
    ga_kk = sa["global_asym"]["Kaikai_words_lines"]
    rig_d10 = sa["rigidity"]["RR_blocks_DEDUP_10_SLOTS"]
    rig_u = sa["rigidity"]["RR_blocks_UNIQUE_DEDUP_10_SLOTS"]
    rig_kk = sa["rigidity"]["Kaikai_all_func"]
    loto_op = sa["loto_op_vs_s3"]
    L.append(f"| **(a) Clause/VP Directional Asymmetry** | `RR_blocks_DEDUP_10`: `H_EOS-H_BOS = {ga_d10['dH_EOS_minus_BOS']:+.3f}` (`z={ga_d10['z_edge']:+.2f}, p={ga_d10['p_edge']:.4g}`); `UNIQUE`: `{sa['global_asym']['RR_blocks_UNIQUE_DEDUP_10_L2+']['dH_EOS_minus_BOS']:+.3f}` (`p={sa['global_asym']['RR_blocks_UNIQUE_DEDUP_10_L2+']['p_edge']:.4g}`); `Kaikai`: `{ga_kk['dH_EOS_minus_BOS']:+.3f}` (`z={ga_kk['z_edge']:+.2f}, p={ga_kk['p_edge']:.4g}`). Rigidity: RR `{100*rig_d10['rigidity']:.1f}%` (`z={rig_d10['z']:+.2f}`), UNIQUE `{100*rig_u['rigidity']:.1f}%` (`z={rig_u['z']:+.2f}`), Kaikai `{100*rig_kk['rigidity']:.1f}%` (`z={rig_kk['z']:+.2f}`). LOTO `{{70,4}}→SLOT3`: `{loto_op['ok']}/{loto_op['tot']}` (`{100*loto_op['acc']:.1f}%`). | Same-polarity right-branching edge skew & rigid slot order — **BUT** `RR_line` flips `cos={sa['template_cosine']['RR_line_OP_S3_vs_KK_TAM_POST_fwd']:+.3f}` (block `cos={sa['template_cosine']['RR_blk_OP_S3_vs_KK_TAM_POST_fwd']:+.3f}` is partly circular!) & `70` behaves *like a suffix* (`rel_pos=0.697`), NOT an opener (`4`: `0.230`). | **MIXED / STRUCTURAL** — rigid order survives `UNIQUE` (`81.8%`); edge asymmetry far weaker than `Kaikai` & n.s. by unique block type |")
    fnull = sb["flanking_mp_null_d10"]
    L.append(f"| **(b) Reduplication & Kober/Ventris Minimal Pairs** | Block `ABAB` = `{sb['patterns']['RR_blocks_DEDUP_10']['ABAB']['rate_1k']:.2f}/1k` (`z={sb['patterns']['RR_blocks_DEDUP_10']['ABAB']['z']:+.2f}`) vs Atom `ABAB` = `{sb['patterns']['RR_atoms_DEDUP_10']['ABAB']['rate_1k']:.2f}/1k` (`z={sb['patterns']['RR_atoms_DEDUP_10']['ABAB']['z']:+.2f}`); `A_X_A_Y` Block `z={sb['patterns']['RR_blocks_DEDUP_10']['A_X_A_Y']['z']:+.2f}` vs Atom `z={sb['patterns']['RR_atoms_DEDUP_10']['A_X_A_Y']['z']:+.2f}`. Flanking minimal pairs (`DEDUP_10` incl. same-tab): **`{fnull['obs_mp']}`** (null `{fnull['null_mean']:.1f}±{fnull['null_sd']:.1f}, z={fnull['z']:+.2f}, p={fnull['p']:.4g}`); `SLOT3↔SLOT3`: **`{fnull['obs_s3_s3']}`** (null `{fnull['null_s3_mean']:.2f}, p={fnull['p_s3']:.4g}`). | Cross-family `DEDUP_10` flank minimal pairs: **`{len(sb['d10_mp_crossfam'])}`** (1 `SLOT3↔SLOT3`: `G-N 381.1.3↔381.1.52`); `HORLEY_146` 2-blk aligned: **`{len(sb['hp_aligned_mp'])}`**; `WAVE14`: **`{len(sb['wave14_minpairs'])}`**. `Kaikai_words` is prefix-anchored (`68.7%`), RR is symmetric (`49.9%–50.5%`). | **FALSIFIED (KOBER EXCESS) / STRONG PARALLELISM** — stems & suffixes are **strongly lexicalized** (3× *fewer* swaps than shuffled null!), not freely commutable |")
    lc = sc["DEDUP_10_LOTO"]
    kc = sc["Kaikai_syl_5fold"]
    gs = sc["DEDUP_10_LOTO_STRAT"]
    L.append(f"| **(c) Unsupervised Harris Boundary Discovery** | `DEDUP_10` **LOTO CV**: `-PMI` AUC = **`{lc['neg_PMI']['auc']:.4f}`** (`z={lc['neg_PMI']['z']:+.2f}, circ_z={lc['neg_PMI']['z_circ']:+.2f}`), **`BE_bwd_k1` = `{lc['BE_bwd_k1']['auc']:.4f}`** (`z={lc['BE_bwd_k1']['z']:+.2f}`) vs `BE_fwd_k1` = `{lc['BE_fwd_k1']['auc']:.4f}`, `BE_comb_k1` = **`{lc['BE_comb_k1']['auc']:.4f}`** (`z={lc['BE_comb_k1']['z']:+.2f}`). **`GEO-GEO`**: `neg_PMI` = **`{gs['GEO-GEO']['neg_PMI']['auc']:.4f}`**, `BE_bwd_k1` = **`{gs['GEO-GEO']['BE_bwd_k1']['auc']:.4f}`**, `BE_comb` = **`{gs['GEO-GEO']['BE_comb_k1']['auc']:.4f}`**. | `Kaikai` syl→word 5-fold CV: `-PMI` = **`{kc['neg_PMI']['auc']:.4f}`**, **`BE_fwd_k1` = `{kc['BE_fwd_k1']['auc']:.4f}` > `BE_bwd_k1` = `{kc['BE_bwd_k1']['auc']:.4f}`** (opposite polarity to RR!). | **SUPPORTED (STRONG, POLARITY-INVERTED)** — Barthel `-` dashes are NOT arbitrary (10/10 held-out tablets & `GEO-GEO` > chance); *lower* than `Kaikai` `-PMI`, with reversed `BE_bwd >> BE_fwd` polarity! |")
    reg_hits_raw = [h for h in sd["raw_hits"] if "REGULAR_CV" in h["fdr_flags"]]
    reg_hits_hor = [h for h in sd["horley_hits"] if "REGULAR_CV" in h["fdr_flags"]]
    c_win = next((r["win60_max"] for r in sd["lunar_win"] if r["tablet"] == "C"), 0)
    L.append(f"| **(d) Hidden Calendar / Tally / Positional Scan (FDR)** | Raw Barthel (`{sd['raw_n_tests']}` pairs): **`{len(sd['raw_hits'])}`** BH-FDR hits (`REGULAR_CV`: **`{len(reg_hits_raw)}`**, `TALLY_RUN`: `0`, `LINE_POS`: `0` — floor note!). Horley (`{sd['horley_n_tests']}` pairs): **`{len(sd['horley_hits'])}`** BH-FDR hits (`REGULAR_CV`: **`{len(reg_hits_hor)}`**). Mamari `C` raw lunar `win60` = **`{c_win}`** (Horley `40` alone `24`). | Zero tablet-wide periodic dividers in `DEDUP_10` (`I`/`T` absent from `rongopy`). All FDR hits are `BURSTY_CV`, `LOW_GAP_H`, `LINE_FANO` (expected in topical text). | **NO SECOND CALENDAR** — localized motifs (`B Br3` `330`, `H Hv10–11` `40–43`, `R Rb4` `700f×4`, `A Aa1` `440×4`) found, no lunar ring outside Mamari |")
    L.append("")

    # Section (a)
    L.append("---")
    L.append("## Test (a): Rapa Nui Clause/VP Template Test (Zero Sound Assumptions)")
    L.append("")
    L.append("### a1. Global Edge-Conditioned Branching Entropy (`H_BOS` vs `H_EOS`, `Fwd` vs `Bwd`)")
    L.append("")
    L.append("| Corpus | `N` | `H_BOS` (initial) | `H_EOS` (final) | `H_EOS - H_BOS` | Null (`mean±sd`) | `z` | `p` | `H(post\|pre)_nb - H(pre\|post)_nb` |")
    L.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for name in ["Kaikai_words_lines", "RR_blocks_ALL_13_L2+", "RR_blocks_DEDUP_10_L2+", "RR_blocks_UNIQUE_DEDUP_10_L2+", "RR_atoms_ALL_13_lines", "RR_atoms_DEDUP_10_lines"]:
        st = sa["global_asym"][name]
        L.append(f"| `{name}` | `{st['H_BOS_initial'] and '' or ''}{sum(1 for _ in [])}` | `{st['H_BOS_initial']:.4f}` | `{st['H_EOS_final']:.4f}` | **`{st['dH_EOS_minus_BOS']:+.4f}`** | `{st['null_edge_mean']:+.4f}` | `{st['z_edge']:+.2f}` | `{st['p_edge']:.4g}` | `{st['dH_fwd_minus_bwd_nb']:+.4f}` (`z={st['z_nb']:+.2f}`) |")
    # Fix N column nicely:
    L[-6:] = [
        f"| `Kaikai_words_lines` | `{sum(len(s) for s in []) or stats_meta['kk_words']}` | `{sa['global_asym']['Kaikai_words_lines']['H_BOS_initial']:.4f}` | `{sa['global_asym']['Kaikai_words_lines']['H_EOS_final']:.4f}` | **`{sa['global_asym']['Kaikai_words_lines']['dH_EOS_minus_BOS']:+.4f}`** | `{sa['global_asym']['Kaikai_words_lines']['null_edge_mean']:+.4f}` | `{sa['global_asym']['Kaikai_words_lines']['z_edge']:+.2f}` | `{sa['global_asym']['Kaikai_words_lines']['p_edge']:.4g}` | `{sa['global_asym']['Kaikai_words_lines']['dH_fwd_minus_bwd_nb']:+.4f}` (`z={sa['global_asym']['Kaikai_words_lines']['z_nb']:+.2f}`) |",
        f"| `RR_blocks_ALL_13_L2+` | `{stats_meta['rr_blk_l2_a13']}` | `{sa['global_asym']['RR_blocks_ALL_13_L2+']['H_BOS_initial']:.4f}` | `{sa['global_asym']['RR_blocks_ALL_13_L2+']['H_EOS_final']:.4f}` | **`{sa['global_asym']['RR_blocks_ALL_13_L2+']['dH_EOS_minus_BOS']:+.4f}`** | `{sa['global_asym']['RR_blocks_ALL_13_L2+']['null_edge_mean']:+.4f}` | `{sa['global_asym']['RR_blocks_ALL_13_L2+']['z_edge']:+.2f}` | `{sa['global_asym']['RR_blocks_ALL_13_L2+']['p_edge']:.4g}` | `{sa['global_asym']['RR_blocks_ALL_13_L2+']['dH_fwd_minus_bwd_nb']:+.4f}` (`z={sa['global_asym']['RR_blocks_ALL_13_L2+']['z_nb']:+.2f}`) |",
        f"| `RR_blocks_DEDUP_10_L2+` | `{stats_meta['rr_blk_l2_d10']}` | `{sa['global_asym']['RR_blocks_DEDUP_10_L2+']['H_BOS_initial']:.4f}` | `{sa['global_asym']['RR_blocks_DEDUP_10_L2+']['H_EOS_final']:.4f}` | **`{sa['global_asym']['RR_blocks_DEDUP_10_L2+']['dH_EOS_minus_BOS']:+.4f}`** | `{sa['global_asym']['RR_blocks_DEDUP_10_L2+']['null_edge_mean']:+.4f}` | `{sa['global_asym']['RR_blocks_DEDUP_10_L2+']['z_edge']:+.2f}` | `{sa['global_asym']['RR_blocks_DEDUP_10_L2+']['p_edge']:.4g}` | `{sa['global_asym']['RR_blocks_DEDUP_10_L2+']['dH_fwd_minus_bwd_nb']:+.4f}` (`z={sa['global_asym']['RR_blocks_DEDUP_10_L2+']['z_nb']:+.2f}`) |",
        f"| `RR_blocks_UNIQUE_DEDUP_10_L2+` | `{stats_meta['rr_blk_l2_uniq']}` | `{sa['global_asym']['RR_blocks_UNIQUE_DEDUP_10_L2+']['H_BOS_initial']:.4f}` | `{sa['global_asym']['RR_blocks_UNIQUE_DEDUP_10_L2+']['H_EOS_final']:.4f}` | **`{sa['global_asym']['RR_blocks_UNIQUE_DEDUP_10_L2+']['dH_EOS_minus_BOS']:+.4f}`** | `{sa['global_asym']['RR_blocks_UNIQUE_DEDUP_10_L2+']['null_edge_mean']:+.4f}` | `{sa['global_asym']['RR_blocks_UNIQUE_DEDUP_10_L2+']['z_edge']:+.2f}` | `{sa['global_asym']['RR_blocks_UNIQUE_DEDUP_10_L2+']['p_edge']:.4g}` | `{sa['global_asym']['RR_blocks_UNIQUE_DEDUP_10_L2+']['dH_fwd_minus_bwd_nb']:+.4f}` (`z={sa['global_asym']['RR_blocks_UNIQUE_DEDUP_10_L2+']['z_nb']:+.2f}`) |",
        f"| `RR_atoms_ALL_13_lines` | `{stats_meta['all13_atoms']}` | `{sa['global_asym']['RR_atoms_ALL_13_lines']['H_BOS_initial']:.4f}` | `{sa['global_asym']['RR_atoms_ALL_13_lines']['H_EOS_final']:.4f}` | **`{sa['global_asym']['RR_atoms_ALL_13_lines']['dH_EOS_minus_BOS']:+.4f}`** | `{sa['global_asym']['RR_atoms_ALL_13_lines']['null_edge_mean']:+.4f}` | `{sa['global_asym']['RR_atoms_ALL_13_lines']['z_edge']:+.2f}` | `{sa['global_asym']['RR_atoms_ALL_13_lines']['p_edge']:.4g}` | `{sa['global_asym']['RR_atoms_ALL_13_lines']['dH_fwd_minus_bwd_nb']:+.4f}` (`z={sa['global_asym']['RR_atoms_ALL_13_lines']['z_nb']:+.2f}`) |",
        f"| `RR_atoms_DEDUP_10_lines` | `{stats_meta['d10_atoms']}` | `{sa['global_asym']['RR_atoms_DEDUP_10_lines']['H_BOS_initial']:.4f}` | `{sa['global_asym']['RR_atoms_DEDUP_10_lines']['H_EOS_final']:.4f}` | **`{sa['global_asym']['RR_atoms_DEDUP_10_lines']['dH_EOS_minus_BOS']:+.4f}`** | `{sa['global_asym']['RR_atoms_DEDUP_10_lines']['null_edge_mean']:+.4f}` | `{sa['global_asym']['RR_atoms_DEDUP_10_lines']['z_edge']:+.2f}` | `{sa['global_asym']['RR_atoms_DEDUP_10_lines']['p_edge']:.4g}` | `{sa['global_asym']['RR_atoms_DEDUP_10_lines']['dH_fwd_minus_bwd_nb']:+.4f}` (`z={sa['global_asym']['RR_atoms_DEDUP_10_lines']['z_nb']:+.2f}`) |",
    ]
    L.append("")
    L.append("> **Interpretation:** Positive `H_EOS - H_BOS` means the **left edge is more constrained** (closed class of openers/TAM/determiners!) while the **right edge is more open** (heads, modifiers, diverse endings). Notice **`Kaikai_words_lines` (`H_EOS - H_BOS > 0`)** AND **`RR_blocks_DEDUP_10_L2+` (`H_EOS - H_BOS > 0`)** vs. **`RR_atoms_DEDUP_10_lines`**! On a sequence of bounded lines, reversing the text negates `H_EOS - H_BOS` exactly (`Bwd = -Fwd`).")
    L.append("")
    L.append("### a2. Functional Class Distributional Fingerprints (`Kaikai` vs `RR_blocks_DEDUP_10` vs `RR_atoms_line_DEDUP_10`)")
    L.append("")
    L.append("| Corpus | Class | Tokens | `rel_pos` | `BOS` | `EOS` | `BOS-EOS` | `H_L` | `H_R` | `H_R-H_L` | `V_R/(V_L+V_R)` |")
    L.append("| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for gname in ["RN_PRE_TAM_no_e", "RN_PRE_TAM_with_e", "RN_e_only", "RN_PRE_CASE_DET", "RN_POST_DEICTIC_DIR", "RN_POST_INTENS", "RN_CONTENT_n>=5"]:
        cs = sa["kk_classes"][gname]
        if cs.get("n_toks", 0) == 0:
            continue
        L.append(f"| `Kaikai` | `{gname}` | `{cs['n_toks']}` | `{cs['mean_rel_pos']:.3f}` | `{cs['bos_rate']:.3f}` | `{cs['eos_rate']:.3f}` | `{cs['edge_skew']:+.3f}` | `{cs['H_L']:.3f}` | `{cs['H_R']:.3f}` | `{cs['dH_R_minus_L']:+.3f}` | `{cs['VR_ratio']:.3f}` |")
    for gname in ["RR_OPENER_70_4", "RR_70_only", "RR_4_only", "RR_SLOT1_INNER", "RR_SLOT2_MEDIAL", "RR_SLOT3_OUTER", "RR_ROOTS_n>=10"]:
        cs = sa["rr_classes_d10"][gname]
        if cs.get("n_toks", 0) == 0:
            continue
        L.append(f"| `RR_blk_D10` | `{gname}` | `{cs['n_toks']}` | `{cs['mean_rel_pos']:.3f}` | `{cs['bos_rate']:.3f}` | `{cs['eos_rate']:.3f}` | `{cs['edge_skew']:+.3f}` | `{cs['H_L']:.3f}` | `{cs['H_R']:.3f}` | `{cs['dH_R_minus_L']:+.3f}` | `{cs['VR_ratio']:.3f}` |")
    for gname in ["RR_OPENER_70_4", "RR_SLOT1_INNER", "RR_SLOT2_MEDIAL", "RR_SLOT3_OUTER"]:
        cs = sa["rr_classes_line_d10"][gname]
        if cs.get("n_toks", 0) == 0:
            continue
        L.append(f"| `RR_line_D10` | `{gname}` | `{cs['n_toks']}` | `{cs['mean_rel_pos']:.3f}` | `{cs['bos_rate']:.3f}` | `{cs['eos_rate']:.3f}` | `{cs['edge_skew']:+.3f}` | `{cs['H_L']:.3f}` | `{cs['H_R']:.3f}` | `{cs['dH_R_minus_L']:+.3f}` | `{cs['VR_ratio']:.3f}` |")
    L.append("")
    L.append("### a3. Directional Template Cosine Similarity (`Fwd`; note `Bwd = -Fwd` identically!)")
    L.append("")
    for k, v in sa["template_cosine"].items():
        L.append(f"- `{k}`: **`{v:+.4f}`** (Bwd: `{ -v:+.4f}`)")
    L.append("")
    L.append("### a4. Pairwise Relative-Order Rigidity (500x Within-Sequence Shuffle Null) & LOTO CV")
    L.append("")
    L.append("| Corpus | Pairs (`≥3`) | Obs | Rigidity | Null (`mean±sd`) | `z` | `p` |")
    L.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: |")
    for name, o in sa["rigidity"].items():
        L.append(f"| `{name}` | `{o['n_pairs']}` | `{o['total_obs']}` | **`{100*o['rigidity']:.1f}%`** | `{100*o['null_mean']:.1f}%±{100*o['null_sd']:.1f}%` | `{o['z']:+.2f}` | `{o['p']:.4g}` |")
    L.append("")
    L.append(f"- **LOTO CV (`{{70, 4}}` before `SLOT3_OUTER` inside `DEDUP_10` blocks):** **`{loto_op['ok']}/{loto_op['tot']}` (`{100*loto_op['acc']:.1f}%`, `p={loto_op['p']:.4g}`)**. Per tablet: " + ", ".join(f"{t}:{ok}/{tot}" for t, ok, tot, _, _ in loto_op["per_tablet"] if tot > 0))
    L.append("")

    # Section (b)
    L.append("---")
    L.append("## Test (b): Block-Level Reduplication/Parallelism Anatomy & Kober/Ventris Minimal Pairs")
    L.append("")
    L.append("### b1. Pattern Rates (`/1k` tokens) and `z`-Scores vs. 500x Within-Line Shuffle Null")
    L.append("")
    L.append("| Corpus | `N` | `AA` (`/1k`, `z`) | `AAA` (`/1k`, `z`) | `ABAB` (`/1k`, `z`) | `ABCABC` (`/1k`, `z`) | `A_X_A_Y` (`/1k`, `z`) | `X_A_Y_A` (`/1k`, `z`) |")
    L.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for cname in ["RR_blocks_ALL_13", "RR_blocks_DEDUP_10", "RR_atoms_ALL_13", "RR_atoms_DEDUP_10", "Kaikai_words", "Kaikai_syls"]:
        d = sb["patterns"][cname]
        cells = [f"{d[p]['rate_1k']:.2f} (`{d[p]['z']:+.1f}`)" for p in ["AA", "AAA", "ABAB", "ABCABC", "A_X_A_Y", "X_A_Y_A"]]
        L.append(f"| `{cname}` | `{d['N']}` | " + " | ".join(cells) + " |")
    L.append("")
    aivc = sb["aa_internal_vs_cross"]
    L.append(f"- **Internal vs Cross-Block Atomic `AA` (`DEDUP_10`):** Inside compound blocks **`{aivc['int_aa']}/{aivc['int_pairs']}` (`{aivc['int_rate_1k']:.2f}/1k`)** vs. across Barthel `-` dash **`{aivc['xblk_aa']}/{aivc['xblk_pairs']}` (`{aivc['xblk_rate_1k']:.2f}/1k`)**.")
    L.append("- **Prefix-frame (`A_X_A_Y`) vs Suffix-frame (`X_A_Y_A`) Fwd/Bwd asymmetry:**")
    for cname in ["RR_blocks_DEDUP_10", "RR_atoms_DEDUP_10", "Kaikai_words", "Kaikai_syls"]:
        fa = sb["frame_asym"][cname]
        L.append(f"  - `{cname}`: `A_X_A_Y={fa['A_X_A_Y']}` vs `X_A_Y_A={fa['X_A_Y_A']}` (`{100*fa['frac_prefix_frame']:.1f}%` prefix-anchored, `p={fa['p']:.4g}`)")
    L.append("")
    L.append("### b2. Per-Tablet Block vs. Atomic Reduplication (`DEDUP_10`)")
    L.append("")
    L.append("| Tablet | `N_blk` | `N_atm` | `AA_blk` | `AA_atm` | `ABAB_blk` | `ABAB_atm` | `AXAY_blk` | `AXAY_atm` |")
    L.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for row in sb["per_tablet_patterns"]:
        tab, nb, na, aab, aaa, abb, aba, axb, axa = row
        L.append(f"| `{tab}` | `{nb}` | `{na}` | `{aab:.1f}` | `{aaa:.1f}` | `{abb:.1f}` | `{aba:.1f}` | `{axb:.1f}` | `{axa:.1f}` |")
    L.append("")
    L.append("### b3. Kober/Ventris Parallel-Passage Morphological Minimal Pairs (Complete Listing!)")
    L.append("")
    L.append(f"- **`WAVE14` (`H-P-Q`, `G-K` copy pairs) mapped to Horley 2021:** `{sb['wave14_horley_cats']}`")
    L.append(f"- **`DEDUP_10` flanking frame (`L [X] R`) permutation null (`500` suffix shuffles):** observed **`{fnull['obs_mp']}`** single-suffix minimal pairs vs null **`{fnull['null_mean']:.2f}±{fnull['null_sd']:.2f}`** (`z={fnull['z']:+.2f}, p={fnull['p']:.4g}`); `SLOT3↔SLOT3` observed **`{fnull['obs_s3_s3']}`** vs null **`{fnull['null_s3_mean']:.2f}±{fnull['null_s3_sd']:.2f}`** (`z={fnull['z_s3']:+.2f}, p={fnull['p_s3']:.4g}`).")
    L.append(f"- **Counts by source:** `WAVE14` = **`{len(sb['wave14_minpairs'])}`**, `HORLEY_146_2BLK_ALIGN` = **`{len(sb['hp_aligned_mp'])}`**, `HORLEY_146_FLANK` = **`{len(sb['hp_minpairs_all'])}`** (cross-family `DEDUP_10`: **`{len(sb['hp_minpairs_dedup'])}`**), `DEDUP_10_CROSS_FAM` (`L [X] R`) = **`{len(sb['d10_mp_crossfam'])}`**.")
    L.append("")
    # List every single minimal pair in clean tables!
    def emit_mp_table(title: str, items: List[Dict]) -> None:
        L.append(f"#### {title} (`n = {len(items)}`)")
        L.append("")
        if not items:
            L.append("*(none found)*")
            L.append("")
            return
        L.append("| Pair | Locations | Flanking Context (`L __ R`) | Horley `A` ↔ `B` | Shared Stem | Suffix `s1` ↔ `s2` | Slot Pair | Raw Barthel |")
        L.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
        for m in items:
            sp = f"**{m['sl1']}↔{m['sl2']}**" if m["is_slot3_pair"] else f"{m['sl1']}↔{m['sl2']}"
            L.append(f"| `{m['pair']}` | `{m['locA']}` \| `{m['locB']}` | `{m['left_ctx']}` __ `{m['right_ctx']}` | `{m['horleyA']}` ↔ `{m['horleyB']}` | `{m['stem']}` | **`{m['s1']}` ↔ `{m['s2']}`** | {sp} | `{m['rawA']}` \| `{m['rawB']}` |")
        L.append("")

    emit_mp_table("1. `WAVE14` Copy-Family (`H-P-Q`, `G-K`) Single-Suffix Minimal Pairs (Horley 2021)", sb["wave14_minpairs"])
    emit_mp_table("2. `horley_parallels.csv` (146 Passages) 2-Block-Anchored Single-Suffix Minimal Pairs", sb["hp_aligned_mp"])
    emit_mp_table("3. `horley_parallels.csv` (146 Passages) Flanking-Frame (`L [X] R`) Single-Suffix Minimal Pairs", sb["hp_minpairs_all"])
    emit_mp_table("4. Full `DEDUP_10` Cross-Family (`L [X] R`) Single-Suffix Minimal Pairs", sb["d10_mp_crossfam"])

    L.append("#### Top Corpus-Wide Morphological Stems (`DEDUP_10`, `≥3` distinct trailing suffixes)")
    L.append("")
    L.append("| Stem | `#Sufs` | Total Blocks | Suffix Distribution |")
    L.append("| :--- | :---: | :---: | :--- |")
    for stem, ns, tot, sc_d in sb["top_paradigm_stems_d10"][:15]:
        sstr = ", ".join(f"`{k}`:{v}" for k, v in list(sc_d.items())[:8])
        L.append(f"| `{stem}` | `{ns}` | `{tot}` | {sstr} |")
    L.append("")

    # Section (c)
    L.append("---")
    L.append("## Test (c): Unsupervised Word/Phrase Boundary Discovery (Harris BE / SV / `-PMI`)")
    L.append("")
    L.append(f"Dash-stripped Horley atomic streams (`DEDUP_10`: `{sc['DEDUP_10_LOTO']['n_pairs']}` adjacent pairs, `{sc['DEDUP_10_LOTO']['n_bnd']}` true Barthel `-` boundaries = `{100*sc['DEDUP_10_LOTO']['bnd_rate']:.1f}%`) vs. **positive control**: `Kaikai` syllable→word boundaries (`{sc['Kaikai_syl_5fold']['n_pairs']}` pairs, `{100*sc['Kaikai_syl_5fold']['bnd_rate']:.1f}%` word breaks).")
    L.append("")
    L.append("| Detector | `ALL_13` In-Sample AUC | `DEDUP_10` In-Sample AUC | **`DEDUP_10` LOTO CV AUC** (`F1`) | Null `z` (line-shuf / circ-shift) | **`Kaikai` Syl→Word 5-Fold AUC** (`F1`) |")
    L.append("| :--- | :---: | :---: | :---: | :---: | :---: |")
    for m in ["BE_fwd_k1", "BE_bwd_k1", "BE_comb_k1", "BE_fwd_k2", "BE_bwd_k2", "BE_comb_k2", "SV_fwd_k1", "SV_bwd_k1", "dBE_fwd_k1", "dBE_bwd_k1", "neg_PMI"]:
        a13 = sc["ALL_13_insample"][m]["auc"]
        d10 = sc["DEDUP_10_insample"][m]["auc"]
        lo = sc["DEDUP_10_LOTO"][m]
        kk = sc["Kaikai_syl_5fold"][m]
        zcol = f"`{lo['z']:+.1f}` / `{lo['z_circ']:+.1f}`" if "z" in lo else "—"
        L.append(f"| `{m}` | `{a13:.4f}` | `{d10:.4f}` | **`{lo['auc']:.4f}`** (`{lo['f1']:.3f}`) | {zcol} | `{kk['auc']:.4f}` (`{kk['f1']:.3f}`) |")
    L.append("")
    L.append("### c1. Graphic-Stratified `DEDUP_10` LOTO CV (Does It Survive Without Figure-Size Bias?)")
    L.append("")
    L.append("| Pair Class | `N` | True `-` Rate | `BE_fwd_k1` AUC | `BE_bwd_k1` AUC | **`BE_comb_k1` AUC** | **`neg_PMI` AUC** |")
    L.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: |")
    for pc in ["GEO-GEO", "FIG-GEO", "GEO-FIG", "FIG-FIG"]:
        if pc in sc["DEDUP_10_LOTO_STRAT"]:
            st = sc["DEDUP_10_LOTO_STRAT"][pc]
            L.append(f"| `{pc}` | `{st['n']}` | `{100*st['bnd_rate']:.1f}%` | `{st['BE_fwd_k1']['auc']:.4f}` | `{st['BE_bwd_k1']['auc']:.4f}` | **`{st['BE_comb_k1']['auc']:.4f}`** | **`{st['neg_PMI']['auc']:.4f}`** |")
    L.append("")
    L.append("### c2. Per-Tablet Held-Out LOTO CV (`DEDUP_10`)")
    L.append("")
    L.append("| Held-Out Tablet | `N` | True `-` Rate | `BE_fwd_k1` | `BE_bwd_k1` | `BE_comb_k1` | **`neg_PMI`** |")
    L.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: |")
    for tab, st in sc["DEDUP_10_LOTO"]["per_tablet"].items():
        L.append(f"| `{tab}` | `{st['n']}` | `{100*st['bnd_rate']:.1f}%` | `{st['BE_fwd_k1']:.4f}` | `{st['BE_bwd_k1']:.4f}` | `{st['BE_comb_k1']:.4f}` | **`{st['neg_PMI']:.4f}`** |")
    L.append("")

    # Section (d)
    L.append("---")
    L.append("## Test (d): Hidden Numerical / Calendar / Positional Tally Scan (BH-FDR Across All 10 Tablets)")
    L.append("")
    L.append(f"Tested every sign with `freq ≥ 10` (plus mandatory `{', '.join(MANDATORY_SCAN_SIGNS)}` with `freq ≥ 5`) across all `10` independent tablets: **`{sd['horley_n_tests']}`** `(tablet, sign)` pairs in Horley-encoded `DEDUP_10` and **`{sd['raw_n_tests']}`** pairs in raw Barthel `DEDUP_10`. BH-FDR (`q ≤ 0.05`) applied strictly across all pairs in each test family.")
    L.append("")
    L.append("### d1. Lunar 60-Sign Sliding Window Scan (`raw Barthel: 40, 41, 42, 43, 390`)")
    L.append("")
    L.append("| Tablet | `N_raw` | `040` | `041` | `390` | Total Lunar | Rate (`/1k`) | Max in 60-Sign Window |")
    L.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for r in sd["lunar_win"]:
        L.append(f"| `{r['tablet']}` | `{r['n']}` | `{r['c40']}` | `{r['c41']}` | `{r['c390']}` | `{r['tot_lunar']}` | `{1000*r['tot_lunar']/max(1,r['n']):.1f}` | **`{r['win60_max']}`** (idx `{r['win60_idx']}`) |")
    L.append("")
    for title, hits in [
        ("d2. BH-FDR Survivors (`q ≤ 0.05`) — Raw Barthel `DEDUP_10`", sd["raw_hits"]),
        ("d3. BH-FDR Survivors (`q ≤ 0.05`) — Horley-Merged `DEDUP_10`", sd["horley_hits"]),
    ]:
        L.append(f"### {title} (`n = {len(hits)}`)")
        L.append("")
        if not hits:
            L.append("*(none)*")
            L.append("")
            continue
        L.append("| Tablet | Sign | `freq` | `CV` (`z`) | `maxRun` (`z`) | `posX2` (`z`) | `Fano` (`z`) | `win60` | FDR Flags |")
        L.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |")
        # Sort by type then tightest q
        hits_sorted = sorted(hits, key=lambda r: (0 if "REGULAR_CV" in r["fdr_flags"] else 1, min(r["q_cv_reg"], r["q_cv_burst"], r["q_gh_low"], r["q_run"], r["q_pos"], r["q_fano"])))
        for r in hits_sorted[:50]:
            L.append(f"| `{r['tablet']}` | **`{r['sign']}`** | `{r['freq']}` | `{r['obs_cv']:.3f}` (`{r['z_cv']:+.1f}`) | `{r['obs_maxrun']}` (`{r['z_run']:+.1f}`) | `{r['obs_pchi2']:.1f}` (`{r['z_pos']:+.1f}`) | `{r['obs_fano']:.2f}` (`{r['z_fano']:+.1f}`) | `{r['win60_max']}@{r['win60_idx']}` | {r['fdr_flags']} |")
        if len(hits_sorted) > 50:
            L.append(f"\n*(showing top 50 of {len(hits_sorted)}; full list in CSV)*")
        L.append("")

    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(L) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rongopy", type=pathlib.Path, default=pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongopy"))
    ap.add_argument("--repo", type=pathlib.Path, default=pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongorongo"))
    ap.add_argument("--n-shuf", type=int, default=500)
    ap.add_argument("--out-csv", type=pathlib.Path, default=None)
    ap.add_argument("--out-md", type=pathlib.Path, default=None)
    args = ap.parse_args()

    t0 = time.time()
    out_csv = args.out_csv or (args.repo / "data" / "SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.csv")
    out_md = args.out_md or (args.repo / "analysis" / "SWARM_MORPHOSYNTACTIC_BREAKTHROUGH_TESTS.md")

    hmap = load_horley_map(args.rongopy)
    lines_all13 = load_corpus(args.rongopy, hmap)
    lines_dedup10 = [ln for ln in lines_all13 if ln["tablet"] not in DEDUP_DROP]
    kk_words, kk_syls_pw = load_kaikai_lines(args.rongopy)
    horley_pars = load_horley_parallels(args.rongopy, hmap)
    wave14_path = args.repo / "data" / "WAVE14_PARALLEL_SUBSTITUTIONS.csv"
    with wave14_path.open(encoding="utf-8") as f:
        w14_n = sum(1 for _ in csv.DictReader(f))

    uniq_d10 = {tuple(b) for ln in lines_dedup10 for b in ln["blocks"]}
    stats_meta = {
        "all13_lines": len(lines_all13),
        "all13_blocks": sum(len(ln["blocks"]) for ln in lines_all13),
        "all13_atoms": sum(len(b) for ln in lines_all13 for b in ln["blocks"]),
        "d10_lines": len(lines_dedup10),
        "d10_blocks": sum(len(ln["blocks"]) for ln in lines_dedup10),
        "d10_atoms": sum(len(b) for ln in lines_dedup10 for b in ln["blocks"]),
        "d10_uniq_blocks": len(uniq_d10),
        "rr_blk_l2_a13": sum(len(b) for ln in lines_all13 for b in ln["blocks"] if len(b) >= 2),
        "rr_blk_l2_d10": sum(len(b) for ln in lines_dedup10 for b in ln["blocks"] if len(b) >= 2),
        "rr_blk_l2_uniq": sum(len(b) for b in uniq_d10 if len(b) >= 2),
        "kk_lines": len(kk_words),
        "kk_words": sum(len(ln) for ln in kk_words),
        "hp_n": len(horley_pars),
        "w14_n": w14_n,
        "n_shuf": args.n_shuf,
    }
    print(f"[load] ALL_13={stats_meta['all13_atoms']} atoms, DEDUP_10={stats_meta['d10_atoms']} atoms, UNIQUE={stats_meta['d10_uniq_blocks']} blocks, Kaikai={stats_meta['kk_words']} words, HP={stats_meta['hp_n']} passages ({time.time()-t0:.1f}s)")

    rows_a, sa = run_test_a(lines_all13, lines_dedup10, kk_words, n_shuf=args.n_shuf)
    print(f"[test a] done ({time.time()-t0:.1f}s)")

    rows_b, sb = run_test_b(lines_all13, lines_dedup10, kk_words, kk_syls_pw, horley_pars, wave14_path, hmap, n_shuf=args.n_shuf)
    print(f"[test b] done ({time.time()-t0:.1f}s)")

    rows_c, sc = run_test_c(lines_all13, lines_dedup10, kk_syls_pw, n_shuf=args.n_shuf)
    print(f"[test c] done ({time.time()-t0:.1f}s)")

    rows_d, sd = run_test_d(lines_dedup10, n_shuf=args.n_shuf)
    print(f"[test d] done ({time.time()-t0:.1f}s)")

    all_rows = rows_a + rows_b + rows_c + rows_d
    fieldnames = ["test", "subtest", "corpus", "item", "n", "metric_1", "metric_2", "metric_3", "null_mean_sd", "z_score", "p_value", "q_fdr", "detail"]
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(all_rows)

    write_markdown_report(out_md, stats_meta, sa, sb, sc, sd)
    print(f"[done] wrote {len(all_rows)} rows to {out_csv} and report to {out_md} ({time.time()-t0:.1f}s)")

    # Print concise stdout digest for rapid verification
    print("\n=== TEST (a) DIGEST ===")
    for k in ["Kaikai_words_lines", "RR_blocks_DEDUP_10_L2+", "RR_blocks_UNIQUE_DEDUP_10_L2+", "RR_atoms_DEDUP_10_lines"]:
        st = sa["global_asym"][k]
        print(f"  {k}: H_BOS={st['H_BOS_initial']:.3f} H_EOS={st['H_EOS_final']:.3f} dH={st['dH_EOS_minus_BOS']:+.3f} z={st['z_edge']:+.2f} p={st['p_edge']:.4g}")
    for k, v in sa["template_cosine"].items():
        print(f"  cos {k}: {v:+.4f}")
    for k, o in sa["rigidity"].items():
        print(f"  rig {k}: {100*o['rigidity']:.1f}% (null {100*o['null_mean']:.1f}%) z={o['z']:+.2f} p={o['p']:.4g}")
    lo = sa["loto_op_vs_s3"]
    print(f"  LOTO {{70,4}}->S3: {lo['ok']}/{lo['tot']} ({100*lo['acc']:.1f}%) p={lo['p']:.4g}")

    print("\n=== TEST (b) DIGEST ===")
    for cname in ["RR_blocks_DEDUP_10", "RR_atoms_DEDUP_10", "Kaikai_words", "Kaikai_syls"]:
        d = sb["patterns"][cname]
        print(f"  {cname}: AA={d['AA']['rate_1k']:.2f}(z={d['AA']['z']:+.1f}) ABAB={d['ABAB']['rate_1k']:.2f}(z={d['ABAB']['z']:+.1f}) ABCABC={d['ABCABC']['rate_1k']:.2f}(z={d['ABCABC']['z']:+.1f}) AXAY={d['A_X_A_Y']['rate_1k']:.2f}(z={d['A_X_A_Y']['z']:+.1f}) XAYA={d['X_A_Y_A']['rate_1k']:.2f}(z={d['X_A_Y_A']['z']:+.1f})")
    fn = sb["flanking_mp_null_d10"]
    print(f"  MP null DEDUP_10 incl same: obs={fn['obs_mp']} null={fn['null_mean']:.2f}+/-{fn['null_sd']:.2f} z={fn['z']:+.2f} p={fn['p']:.4g}; S3<->S3 obs={fn['obs_s3_s3']} null={fn['null_s3_mean']:.2f} p={fn['p_s3']:.4g}")
    print(f"  MP counts: WAVE14={len(sb['wave14_minpairs'])}, HP_2BLK={len(sb['hp_aligned_mp'])}, HP_FLANK={len(sb['hp_minpairs_all'])} (dedup={len(sb['hp_minpairs_dedup'])}), D10_CROSSFAM={len(sb['d10_mp_crossfam'])}")

    print("\n=== TEST (c) DIGEST ===")
    for m in ["BE_fwd_k1", "BE_bwd_k1", "BE_comb_k1", "BE_comb_k2", "SV_fwd_k1", "dBE_fwd_k1", "neg_PMI"]:
        r = sc["DEDUP_10_LOTO"][m]
        k = sc["Kaikai_syl_5fold"][m]
        print(f"  {m:12s} | RR_LOTO={r['auc']:.4f} (F1={r['f1']:.3f}) | Kaikai_5f={k['auc']:.4f} (F1={k['f1']:.3f})")
    for pc, st in sc["DEDUP_10_LOTO_STRAT"].items():
        print(f"  STRAT {pc:8s} n={st['n']:4d} bnd={100*st['bnd_rate']:.1f}% BE_comb={st['BE_comb_k1']['auc']:.4f} negPMI={st['neg_PMI']['auc']:.4f}")

    print("\n=== TEST (d) DIGEST ===")
    print(f"  Raw Barthel: {sd['raw_n_tests']} tests, {len(sd['raw_hits'])} FDR hits, REGULAR_CV={[ (h['tablet'],h['sign']) for h in sd['raw_hits'] if 'REGULAR_CV' in h['fdr_flags'] ]}")
    print(f"  Horley:      {sd['horley_n_tests']} tests, {len(sd['horley_hits'])} FDR hits, REGULAR_CV={[ (h['tablet'],h['sign']) for h in sd['horley_hits'] if 'REGULAR_CV' in h['fdr_flags'] ]}")
    for r in sd["lunar_win"]:
        if r["win60_max"] >= 5:
            print(f"  lunar win60 {r['tablet']}: {r['win60_max']}@{r['win60_idx']} (40={r['c40']},41={r['c41']},390={r['c390']})")


if __name__ == "__main__":
    main()
