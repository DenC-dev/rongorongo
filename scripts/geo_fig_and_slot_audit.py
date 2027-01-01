#!/usr/bin/env python3
"""
geo_fig_and_slot_audit.py — Cross-Validated Slot Discovery & GEO->FIG Reversal Audit

Pure Python stdlib (no numpy/scipy). Reproduces and extends the audited baseline
in scripts/rerun_waves_dedup_audit.py directly from raw rongopy CSVs +
horley_encoding.py.

Four core analyses:
  (a) Forensic breakdown of EVERY GEO->FIG pair (both Wave-54 tail slot pairs and
      all adjacent compound transitions) in DEDUP_10 and ALL_13, separating:
        - miscategorized Slot-3 outer sign 711 (range >= 200)
        - Horley SAME_RAW bilateral-arm/circumfix expansions (e.g. 214 -> 6 200 6)
        - genuine DIFF_RAW multi-glyph Barthel sequences
        - dual-class behavior of 200/600/256/270 & tablet-level concentration
  (b) Unsupervised 5-fold cross-tablet (+ 10-fold LOTO) slot-rank discovery on
      L>=3 compound tails with NO hardcoded SLOT1/2/3 lists:
        - Mean relative tail depth, Pairwise win-rate, Bradley-Terry MLE, FAS topo
        - Evaluated strictly out-of-sample on held-out tablets (tokens, unique types,
          strictly unseen types, DIFF_RAW only) stratified by ALL, FIG->GEO,
          GEO->GEO, FIG->FIG, GEO->FIG (+ 500x tail-shuffle permutation null)
  (c) Physical / size-confound & position-controlled mutual exclusion checks:
        - Compound length & tail-depth distributions for pure GEO->GEO and FIG->FIG
          DIFF_RAW pairs, block-length invariance, raw Barthel ID vs depth
        - Mutual exclusion for both hardcoded WAVE57_SLOT3_SIX and CV-discovered
          top-K outer signs, vs. position-preserving cross-block shuffle null
  (d) Out-of-sample Tablet D grammatical uniformity test trained strictly on the
      other 9 independent tablets, ranked against LOTO across all 10 tablets.

Usage:
  python3 scripts/geo_fig_and_slot_audit.py \
      --rongopy /Users/denniscrowley/.gemini/antigravity/scratch/rongopy \
      --out-csv data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.csv \
      --out-json data/SWARM_CROSSVAL_SLOT_AND_GEOFIG_AUDIT.json
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import pathlib
import random
import re
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Set, Tuple

# Reference hardcoded sets from Wave 42 / 54 / 57 (used ONLY for baseline comparison,
# NEVER inside unsupervised CV rank discovery!).
LEFT_LOCKS = {
    "200", "600", "4", "381", "66", "226", "290", "45", "60",
    "260", "270", "67", "739", "230",
}
RIGHT_LOCKS = {
    "6", "10", "3", "9", "62", "61", "63", "69", "74", "52",
    "76", "678", "77", "711", "999", "770",
}
SLOT1_INNER = {"270", "200", "600", "1", "256", "9"}
SLOT2_MEDIAL = {"6", "10", "61", "62"}
SLOT3_OUTER = {"3", "76", "5", "74", "711", "8", "52", "63"}
WAVE57_SLOT3_SIX = {"3", "76", "52", "8", "63", "5"}

DEDUP_DROP = {"P", "Q", "K"}

# Deterministic balanced 5-fold split of the 10 independent tablets (by L>=3 count)
FIXED_5FOLDS: List[Tuple[str, ...]] = [
    ("A", "N"),
    ("B", "R"),
    ("H", "D"),
    ("C", "G"),
    ("E", "S"),
]

SEED = 42


# ---------------------------------------------------------------------------
# Corpus loading (identical normalization to rerun_waves_dedup_audit.py,
# plus raw Barthel provenance per decoded atomic sign)
# ---------------------------------------------------------------------------

def load_horley_map(rongopy_dir: pathlib.Path) -> Dict[str, str]:
    spec = importlib.util.spec_from_file_location(
        "horley_encoding", rongopy_dir / "horley_encoding.py"
    )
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


def sign_num(sign: str) -> Optional[int]:
    m = re.match(r"^(\d+)", sign)
    return int(m.group(1)) if m else None


def sign_class(sign: str) -> str:
    n = sign_num(sign)
    if n is None:
        return "OTHER"
    if 1 <= n <= 199:
        return "GEO"
    if 200 <= n <= 799:
        return "FIG"
    return "OTHER"


def slot_of_hardcoded(s: str) -> int:
    if s in SLOT1_INNER:
        return 1
    if s in SLOT2_MEDIAL:
        return 2
    if s in SLOT3_OUTER:
        return 3
    return 0


def load_corpus_rich(rongopy_dir: pathlib.Path, hmap: Dict[str, str]) -> List[Dict]:
    raw_dir = rongopy_dir / "ga_lstm" / "tablets" / "raw"
    lines: List[Dict] = []
    for path in sorted(raw_dir.glob("*.csv")):
        tablet = path.stem
        with path.open(encoding="utf-8") as f:
            for row in csv.reader(f):
                if len(row) < 2:
                    continue
                line_id = row[0].strip()
                seq = row[1].strip().rstrip("*")
                blocks: List[Dict] = []
                for grp in seq.split("-"):
                    grp = grp.strip()
                    if not grp:
                        continue
                    parts = [p for p in re.split(r"[.:]+", grp) if p]
                    signs: List[str] = []
                    # Track exact part index and raw token string for each Horley sign
                    src_idx: List[int] = []
                    src_raw: List[str] = []
                    src_clean: List[str] = []
                    for pidx, part in enumerate(parts):
                        cleaned = clean_barthel_token(part)
                        hs = map_horley(part, hmap)
                        for h in hs:
                            signs.append(h)
                            src_idx.append(pidx)
                            src_raw.append(part)
                            src_clean.append(cleaned)
                    if signs:
                        # Map circumfix-free check per raw part
                        part_counts = Counter(src_idx)
                        blocks.append({
                            "tablet": tablet,
                            "line_id": line_id,
                            "raw_grp": grp,
                            "raw_parts": parts,
                            "signs": signs,
                            "key": tuple(signs),
                            "src_idx": src_idx,
                            "src_raw": src_raw,
                            "src_clean": src_clean,
                            "part_len": part_counts,
                        })
                if blocks:
                    lines.append({
                        "tablet": tablet,
                        "line_id": line_id,
                        "blocks": blocks,
                    })
    return lines


def all_blocks(lines: List[Dict]) -> List[Dict]:
    return [b for ln in lines for b in ln["blocks"]]


# ---------------------------------------------------------------------------
# Pure-stdlib statistics helpers
# ---------------------------------------------------------------------------

def binom_two_sided_p(k: int, n: int, p0: float = 0.5) -> float:
    if n <= 0:
        return 1.0
    if k > n - k and p0 == 0.5:
        k = n - k
    if n <= 1000:
        log_denom = n * math.log(p0)
        lg_n = math.lgamma(n + 1)
        terms = [
            math.exp(lg_n - math.lgamma(i + 1) - math.lgamma(n - i + 1) + log_denom)
            for i in range(k + 1)
        ]
        return min(1.0, 2.0 * sum(terms))
    z = (k - n * p0) / math.sqrt(n * p0 * (1.0 - p0))
    return math.erfc(abs(z) / math.sqrt(2.0))


def log_hypergeom(k: int, a: int, b: int, n: int) -> float:
    # P(X=k) for 2x2 table [[k, a-k], [n-k, b-(n-k)]]
    return (
        math.lgamma(a + 1) + math.lgamma(b + 1)
        + math.lgamma(n + 1) + math.lgamma(a + b - n + 1)
        - math.lgamma(k + 1) - math.lgamma(a - k + 1)
        - math.lgamma(n - k + 1) - math.lgamma(b - n + k + 1)
        - math.lgamma(a + b + 1)
    )


def fisher_exact_two_sided(k1: int, n1: int, k2: int, n2: int) -> float:
    a, b = n1, n2
    n = k1 + k2
    lo = max(0, n - b)
    hi = min(a, n)
    if lo >= hi:
        return 1.0
    p_obs = math.exp(log_hypergeom(k1, a, b, n))
    p = 0.0
    for k in range(lo, hi + 1):
        pk = math.exp(log_hypergeom(k, a, b, n))
        if pk <= p_obs * (1.0 + 1e-12):
            p += pk
    return min(1.0, p)


def chi2_p_approx(chi2: float, df: int) -> float:
    if df <= 0 or chi2 <= 0:
        return 1.0
    if df == 1:
        return math.erfc(math.sqrt(chi2 / 2.0))
    if df == 2:
        return math.exp(-chi2 / 2.0)
    a = df / 2.0
    x = chi2 / 2.0
    if x < a + 1.0:
        s = 1.0 / a
        term = s
        for n in range(1, 300):
            term *= x / (a + n)
            s += term
            if abs(term) < abs(s) * 1e-12:
                break
        lower = s * math.exp(-x + a * math.log(x) - math.lgamma(a))
        return max(0.0, min(1.0, 1.0 - lower))
    b = x + 1.0 - a
    c = 1.0 / 1e-30
    d = 1.0 / b
    h = d
    for i in range(1, 300):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < 1e-30:
            d = 1e-30
        c = b + an / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-12:
            break
    return max(0.0, min(1.0, h * math.exp(-x + a * math.log(x) - math.lgamma(a))))


def chi2_independence(table: List[List[int]]) -> Tuple[float, int, float]:
    r = len(table)
    c = len(table[0]) if r else 0
    row_sums = [sum(row) for row in table]
    col_sums = [sum(table[i][j] for i in range(r)) for j in range(c)]
    total = sum(row_sums)
    if total == 0:
        return 0.0, 0, 1.0
    stat = 0.0
    active_r = sum(1 for x in row_sums if x > 0)
    active_c = sum(1 for x in col_sums if x > 0)
    for i in range(r):
        if row_sums[i] == 0:
            continue
        for j in range(c):
            if col_sums[j] == 0:
                continue
            exp = row_sums[i] * col_sums[j] / total
            stat += (table[i][j] - exp) ** 2 / exp
    df = max(1, (active_r - 1) * (active_c - 1))
    return stat, df, chi2_p_approx(stat, df)


def rankdata(vals: Sequence[float]) -> List[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def pearson_r(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    if n < 3:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx * dy)


def spearman_rho(xs: Sequence[float], ys: Sequence[float]) -> float:
    if len(xs) < 3:
        return 0.0
    return pearson_r(rankdata(xs), rankdata(ys))


def spearman_p_approx(rho: float, n: int) -> float:
    if n <= 3 or abs(rho) >= 1.0:
        return 0.0 if abs(rho) >= 1.0 and n > 3 else 1.0
    t = rho * math.sqrt((n - 2) / max(1e-12, 1.0 - rho * rho))
    # Normal approx adequate for n >= 15; for small n conservative Student-t
    # Use Student-t survival via regularized beta / simple numerical Simpson when small
    df = n - 2
    if df >= 30:
        return math.erfc(abs(t) / math.sqrt(2.0))
    # Exact two-sided Student-t p-value via Simpson integration of PDF on [0, |t|]
    steps = 400
    a, b = 0.0, abs(t)
    h = (b - a) / steps
    log_c = math.lgamma((df + 1) / 2.0) - math.lgamma(df / 2.0) - 0.5 * math.log(df * math.pi)
    def pdf(u: float) -> float:
        return math.exp(log_c - ((df + 1) / 2.0) * math.log(1.0 + u * u / df))
    s = pdf(a) + pdf(b)
    for i in range(1, steps):
        s += (4.0 if i % 2 else 2.0) * pdf(a + i * h)
    cdf_half = s * h / 3.0
    return max(0.0, min(1.0, 1.0 - 2.0 * cdf_half))


def jsd(p_cnt: Counter, q_cnt: Counter) -> float:
    vocab = set(p_cnt) | set(q_cnt)
    tp = sum(p_cnt.values())
    tq = sum(q_cnt.values())
    if tp == 0 or tq == 0:
        return 0.0
    out = 0.0
    for w in vocab:
        p = p_cnt[w] / tp
        q = q_cnt[w] / tq
        m = 0.5 * (p + q)
        if p > 0:
            out += 0.5 * p * math.log2(p / m)
        if q > 0:
            out += 0.5 * q * math.log2(q / m)
    return out


# ---------------------------------------------------------------------------
# Analysis (a): Complete Forensic Breakdown of GEO->FIG
# ---------------------------------------------------------------------------

def is_circumfix_same_raw(block: Dict, tail_i: int, tail_j: int) -> bool:
    """True when signs[tail_i+1] and signs[tail_j+1] originate from the same
    raw Barthel glyph code AND that glyph is a bilateral X FIG X expansion
    (or same-part expansion containing FIG flanked by identical GEO signs)."""
    ai, bj = tail_i + 1, tail_j + 1
    if block["src_idx"][ai] != block["src_idx"][bj]:
        return False
    pidx = block["src_idx"][ai]
    p_signs = [s for s, pi in zip(block["signs"], block["src_idx"]) if pi == pidx]
    if len(p_signs) >= 3 and p_signs[0] == p_signs[-1] and sign_class(p_signs[0]) == "GEO":
        return True
    return False


def analyze_geo_fig_forensics(all13_blocks: List[Dict], hmap: Dict[str, str]) -> Dict:
    dedup_blocks = [b for b in all13_blocks if b["tablet"] not in DEDUP_DROP]

    # 1. Exact Wave-54 tail GEO->FIG records (ALL_13 and DEDUP_10)
    w54_events: List[Dict] = []
    for b in all13_blocks:
        s = b["signs"]
        if len(s) < 3:
            continue
        tail = s[1:]
        for i in range(len(tail)):
            for j in range(i + 1, len(tail)):
                a, c = tail[i], tail[j]
                if a == c:
                    continue
                sa, sc = slot_of_hardcoded(a), slot_of_hardcoded(c)
                if sa and sc and sa != sc and sign_class(a) == "GEO" and sign_class(c) == "FIG":
                    same_raw = b["src_idx"][i + 1] == b["src_idx"][j + 1]
                    circ = is_circumfix_same_raw(b, i, j)
                    verdict = "OK" if sa < sc else "VIOL"
                    if c == "711":
                        cause = "OUTER_SIGN_711_MISCATEGORIZED_AS_FIG"
                    elif same_raw and circ:
                        cause = "HORLEY_SAME_RAW_BILATERAL_CIRCUMFIX"
                    elif same_raw:
                        cause = "HORLEY_SAME_RAW_OTHER"
                    else:
                        cause = "DIFF_RAW_MULTI_GLYPH_SEQUENCE"
                    w54_events.append({
                        "tablet": b["tablet"],
                        "in_dedup10": b["tablet"] not in DEDUP_DROP,
                        "line_id": b["line_id"],
                        "raw_grp": b["raw_grp"],
                        "horley_block": ".".join(s),
                        "a": a, "b": c,
                        "slot_a": sa, "slot_b": sc,
                        "verdict": verdict,
                        "src_a": b["src_raw"][i + 1],
                        "src_b": b["src_raw"][j + 1],
                        "same_raw": same_raw,
                        "is_circumfix": circ,
                        "cause": cause,
                    })

    def summarize_w54_gf(events: List[Dict], unique_blocks: bool = False) -> Dict:
        if unique_blocks:
            seen = set()
            filt = []
            for e in events:
                k = (e["horley_block"], e["a"], e["b"])
                if k not in seen:
                    seen.add(k)
                    filt.append(e)
            events = filt
        tot = len(events)
        ok = sum(1 for e in events if e["verdict"] == "OK")
        viol = tot - ok
        by_cause = Counter((e["cause"], e["verdict"]) for e in events)
        by_fig = Counter((e["b"], e["verdict"]) for e in events)
        by_tab = defaultdict(lambda: [0, 0])
        for e in events:
            by_tab[e["tablet"]][0 if e["verdict"] == "OK" else 1] += 1
        # Filter to SLOT1 figures only (excluding 711)
        s1_ev = [e for e in events if e["b"] != "711"]
        s1_ok = sum(1 for e in s1_ev if e["verdict"] == "OK")
        s1_diff = [e for e in s1_ev if not e["same_raw"]]
        s1_diff_ok = sum(1 for e in s1_diff if e["verdict"] == "OK")
        return {
            "total": tot, "ok": ok, "viol": viol,
            "ok_pct": round(100.0 * ok / tot, 1) if tot else None,
            "slot1_fig_only_ok": s1_ok,
            "slot1_fig_only_total": len(s1_ev),
            "slot1_fig_diff_raw_only_ok": s1_diff_ok,
            "slot1_fig_diff_raw_only_total": len(s1_diff),
            "by_cause": {f"{c}|{v}": n for (c, v), n in sorted(by_cause.items())},
            "by_fig": {f"{f}|{v}": n for (f, v), n in sorted(by_fig.items())},
            "by_tablet": {t: {"ok": v[0], "viol": v[1]} for t, v in sorted(by_tab.items())},
        }

    # Check tablet heterogeneity on DIFF_RAW GEO->SLOT1_FIG in DEDUP_10 & ALL_13
    # Compare tablet share of GEO->SLOT1_FIG violations vs tablet share of all L>=3 blocks
    def tablet_concentration(blocks: List[Dict], events: List[Dict], label: str) -> Dict:
        tab_l3 = Counter(b["tablet"] for b in blocks if len(b["signs"]) >= 3)
        tab_viol = Counter(e["tablet"] for e in events if e["verdict"] == "VIOL")
        tab_diff_viol = Counter(e["tablet"] for e in events if e["verdict"] == "VIOL" and not e["same_raw"])
        tabs = sorted(tab_l3.keys())
        table_all = [[tab_viol[t] for t in tabs], [tab_l3[t] - tab_viol[t] for t in tabs]]
        chi2_a, df_a, p_a = chi2_independence(table_all)
        table_diff = [[tab_diff_viol[t] for t in tabs], [tab_l3[t] - tab_diff_viol[t] for t in tabs]]
        chi2_d, df_d, p_d = chi2_independence(table_diff)
        # Fisher test comparing P (copy) vs H/other
        return {
            "label": label,
            "per_tablet": {
                t: {
                    "n_l3": tab_l3[t],
                    "viol_all": tab_viol[t],
                    "viol_diff_raw": tab_diff_viol[t],
                    "rate_per_100_l3": round(100.0 * tab_viol[t] / max(1, tab_l3[t]), 2),
                }
                for t in tabs
            },
            "chi2_all_viol_vs_l3": round(chi2_a, 2), "df_all": df_a, "p_all": round(p_a, 4),
            "chi2_diff_raw_viol_vs_l3": round(chi2_d, 2), "df_diff": df_d, "p_diff": round(p_d, 4),
        }

    # 2. ALL adjacent GEO->FIG pairs across DEDUP_10 & ALL_13 blocks (not just Wave 54)
    def collect_adj_gf(blocks: List[Dict]) -> Dict:
        pair_stats = defaultdict(lambda: {
            "total": 0, "same_raw": 0, "diff_raw": 0, "circumfix": 0,
            "pos0_head_to_tail": 0, "inside_tail": 0,
            "tablets": Counter(), "blocks": Counter(), "raw_examples": Counter(),
            "followed_by_geo": 0, "followed_by_fig": 0, "is_block_end": 0,
            "is_redup_block": 0,
        })
        for b in blocks:
            s = b["signs"]
            L = len(s)
            if L < 2:
                continue
            # Detect exact or near-reduplicated blocks (e.g. X.Y.X.Y)
            is_redup = any(
                s[k:k + 2] == s[k + 2:k + 4] for k in range(max(0, L - 3))
            ) or (L >= 4 and len(set(s[:2]) & set(s[2:])) == 2)
            for i in range(L - 1):
                a, c = s[i], s[i + 1]
                if sign_class(a) != "GEO" or sign_class(c) != "FIG":
                    continue
                d = pair_stats[(a, c)]
                d["total"] += 1
                same = b["src_idx"][i] == b["src_idx"][i + 1]
                if same:
                    d["same_raw"] += 1
                    pidx = b["src_idx"][i]
                    p_signs = [x for x, pi in zip(s, b["src_idx"]) if pi == pidx]
                    if len(p_signs) >= 3 and p_signs[0] == p_signs[-1]:
                        d["circumfix"] += 1
                else:
                    d["diff_raw"] += 1
                if i == 0:
                    d["pos0_head_to_tail"] += 1
                else:
                    d["inside_tail"] += 1
                if i + 1 == L - 1:
                    d["is_block_end"] += 1
                elif sign_class(s[i + 2]) == "GEO":
                    d["followed_by_geo"] += 1
                else:
                    d["followed_by_fig"] += 1
                if is_redup:
                    d["is_redup_block"] += 1
                d["tablets"][b["tablet"]] += 1
                d["blocks"][".".join(s)] += 1
                raw_pair = b["src_raw"][i] if same else f"{b['src_raw'][i]}.{b['src_raw'][i+1]}"
                d["raw_examples"][raw_pair] += 1
        return pair_stats

    adj_dedup = collect_adj_gf(dedup_blocks)
    adj_all13 = collect_adj_gf(all13_blocks)

    # 3. Dual-class profile of major FIG signs (200, 600, 256, 270, 381, 430, 711, 700, 678, etc.)
    target_figs = ["200", "600", "256", "270", "381", "430", "532", "660", "670", "678", "700", "711", "730", "739"]
    fig_profiles = []
    for fig in target_figs:
        stats = {
            "sign": fig,
            "total_dedup10": 0, "standalone": 0,
            "head_Lge2": 0, "tail_inner": 0, "tail_medial": 0, "tail_outer": 0,
            "after_geo_same_raw": 0, "after_geo_diff_raw": 0,
            "after_geo_diff_followed_by_geo": 0,
            "after_geo_diff_terminal": 0,
            "after_geo_diff_followed_by_fig": 0,
            "after_fig_diff_raw": 0,
            "after_fig_same_raw": 0,
            "head_followed_by_geo_diff_raw": 0,
            "head_followed_by_geo_same_raw": 0,
        }
        prec_geo_diff = Counter()
        foll_after_head = Counter()
        foll_after_diff_geo = Counter()
        tab_after_diff_geo = Counter()
        for b in dedup_blocks:
            s = b["signs"]
            L = len(s)
            for i, tok in enumerate(s):
                if tok != fig:
                    continue
                stats["total_dedup10"] += 1
                if L == 1:
                    stats["standalone"] += 1
                elif i == 0:
                    stats["head_Lge2"] += 1
                    nxt = s[1]
                    if sign_class(nxt) == "GEO":
                        if b["src_idx"][0] == b["src_idx"][1]:
                            stats["head_followed_by_geo_same_raw"] += 1
                        else:
                            stats["head_followed_by_geo_diff_raw"] += 1
                    foll_after_head[nxt] += 1
                else:
                    if i == 1 and L >= 3:
                        stats["tail_inner"] += 1
                    elif i == L - 1:
                        stats["tail_outer"] += 1
                    else:
                        stats["tail_medial"] += 1
                    prev = s[i - 1]
                    same = b["src_idx"][i - 1] == b["src_idx"][i]
                    if sign_class(prev) == "GEO":
                        if same:
                            stats["after_geo_same_raw"] += 1
                        else:
                            stats["after_geo_diff_raw"] += 1
                            prec_geo_diff[prev] += 1
                            tab_after_diff_geo[b["tablet"]] += 1
                            if i == L - 1:
                                stats["after_geo_diff_terminal"] += 1
                            elif sign_class(s[i + 1]) == "GEO":
                                stats["after_geo_diff_followed_by_geo"] += 1
                                foll_after_diff_geo[s[i + 1]] += 1
                            else:
                                stats["after_geo_diff_followed_by_fig"] += 1
                    elif sign_class(prev) == "FIG":
                        if same:
                            stats["after_fig_same_raw"] += 1
                        else:
                            stats["after_fig_diff_raw"] += 1
        stats["distinct_prec_geo_diff"] = len(prec_geo_diff)
        stats["top_prec_geo_diff"] = prec_geo_diff.most_common(6)
        stats["top_foll_after_head"] = foll_after_head.most_common(6)
        stats["top_foll_after_diff_geo"] = foll_after_diff_geo.most_common(6)
        stats["tabs_after_diff_geo"] = dict(sorted(tab_after_diff_geo.items()))
        # Non-head ratio excluding SAME_RAW circumfixes
        non_circ_tot = stats["total_dedup10"] - stats["after_geo_same_raw"]
        stats["non_head_pct_all"] = round(
            100.0 * (stats["tail_inner"] + stats["tail_medial"] + stats["tail_outer"])
            / max(1, stats["total_dedup10"]), 1
        )
        stats["after_geo_diff_subcompound_pct"] = round(
            100.0 * stats["after_geo_diff_followed_by_geo"]
            / max(1, stats["after_geo_diff_raw"]), 1
        ) if stats["after_geo_diff_raw"] else None
        fig_profiles.append(stats)

    # Also test specifically whether Horley encodes circumfixes (X FIG X)
    circumfix_codes = sorted(
        (k, v)
        for k, v in hmap.items()
        if len(v.split()) >= 3
        and sign_class(v.split()[0]) == "GEO"
        and sign_class(v.split()[1]) == "FIG"
    )

    return {
        "w54_geo_fig_events_all13": w54_events,
        "w54_summary_ALL_13": summarize_w54_gf(w54_events),
        "w54_summary_DEDUP_10": summarize_w54_gf([e for e in w54_events if e["in_dedup10"]]),
        "w54_summary_UNIQUE_TYPES_DEDUP_10": summarize_w54_gf(
            [e for e in w54_events if e["in_dedup10"]], unique_blocks=True
        ),
        "tablet_concentration_ALL_13": tablet_concentration(all13_blocks, w54_events, "ALL_13"),
        "tablet_concentration_DEDUP_10": tablet_concentration(
            dedup_blocks, [e for e in w54_events if e["in_dedup10"]], "DEDUP_10"
        ),
        "adj_geo_fig_dedup10_total_events": sum(d["total"] for d in adj_dedup.values()),
        "adj_geo_fig_dedup10_unique_pairs": len(adj_dedup),
        "adj_geo_fig_all13_total_events": sum(d["total"] for d in adj_all13.values()),
        "adj_geo_fig_dedup10_pairs": [
            {
                "a": a, "b": c,
                "total_dedup10": d["total"],
                "total_all13": adj_all13[(a, c)]["total"],
                "same_raw": d["same_raw"],
                "diff_raw": d["diff_raw"],
                "circumfix": d["circumfix"],
                "pos0_head_to_tail": d["pos0_head_to_tail"],
                "inside_tail": d["inside_tail"],
                "followed_by_geo": d["followed_by_geo"],
                "followed_by_fig": d["followed_by_fig"],
                "is_block_end": d["is_block_end"],
                "is_redup_block": d["is_redup_block"],
                "tablets": dict(sorted(d["tablets"].items())),
                "top_raw": d["raw_examples"].most_common(3),
                "top_blocks": d["blocks"].most_common(3),
            }
            for (a, c), d in sorted(adj_dedup.items(), key=lambda kv: (-kv[1]["total"], kv[0]))
        ],
        "fig_profiles_dedup10": fig_profiles,
        "horley_geo_fig_circumfix_codes": circumfix_codes,
    }


# ---------------------------------------------------------------------------
# Analysis (b): Unsupervised Cross-Validated Slot-Rank Discovery
# ---------------------------------------------------------------------------

def extract_tail_stats(
    blocks: List[Dict],
    unique_blocks: bool = False,
    diff_raw_only: bool = False,
) -> Tuple[Counter, defaultdict, defaultdict]:
    """Collect tail sign counts, relative depth sums, and pairwise precedence
    W[a][b] = count of times a precedes b in tail b[1:] of L>=3 blocks."""
    seen: Set[Tuple[str, ...]] = set()
    freq = Counter()
    depth_sum = defaultdict(float)
    wins: Dict[str, Counter] = defaultdict(Counter)
    for b in blocks:
        s = b["signs"]
        if len(s) < 3:
            continue
        if unique_blocks:
            if b["key"] in seen:
                continue
            seen.add(b["key"])
        tail = s[1:]
        m = len(tail)
        for idx, tok in enumerate(tail):
            freq[tok] += 1
            depth_sum[tok] += idx / (m - 1)
        for i in range(m):
            for j in range(i + 1, m):
                a, c = tail[i], tail[j]
                if a == c:
                    continue
                if diff_raw_only and b["src_idx"][i + 1] == b["src_idx"][j + 1]:
                    continue
                wins[a][c] += 1
    return freq, depth_sum, wins


def fit_mean_depth(
    blocks: List[Dict],
    min_freq: int = 5,
    unique_blocks: bool = False,
    diff_raw_only: bool = False,
) -> Dict[str, float]:
    freq, depth_sum, _ = extract_tail_stats(blocks, unique_blocks, diff_raw_only)
    # Empirical Bayes smoothing toward 0.5 with strength 1.0
    return {
        s: (depth_sum[s] + 0.5) / (freq[s] + 1.0)
        for s, c in freq.items()
        if c >= min_freq
    }


def fit_pairwise_winrate(
    blocks: List[Dict],
    min_freq: int = 5,
    unique_blocks: bool = False,
    diff_raw_only: bool = False,
) -> Dict[str, float]:
    freq, _, wins = extract_tail_stats(blocks, unique_blocks, diff_raw_only)
    vocab = [s for s, c in freq.items() if c >= min_freq]
    vocab_set = set(vocab)
    # Higher score = more often FOLLOWS others = deeper/outer slot
    scores: Dict[str, float] = {}
    for s in vocab:
        w_after = sum(wins[o][s] for o in vocab_set if o != s)
        w_before = sum(wins[s][o] for o in vocab_set if o != s)
        tot = w_after + w_before
        if tot == 0:
            continue
        scores[s] = (w_after + 0.5) / (tot + 1.0)
    return scores


def fit_bradley_terry(
    blocks: List[Dict],
    min_freq: int = 5,
    unique_blocks: bool = False,
    diff_raw_only: bool = False,
    prior_strength: float = 0.25,
    max_iter: int = 200,
    tol: float = 1e-8,
) -> Dict[str, float]:
    """Hunter (2004) MM algorithm for Bradley-Terry MLE.
    A 'win' for sign s means s FOLLOWS opponent o (s is OUTER/deeper than o).
    A tiny symmetric pseudo-match of `prior_strength` against a unit-strength
    anchor guarantees strict concavity and convergence even on sparse/disconnected
    subgraphs. Returns log(strength), centered at 0."""
    freq, _, wins = extract_tail_stats(blocks, unique_blocks, diff_raw_only)
    vocab = sorted(s for s, c in freq.items() if c >= min_freq)
    if not vocab:
        return {}
    vset = set(vocab)
    # Build undirected match totals n_ij and win counts w_i (times i follows j)
    n_pair: Dict[str, Dict[str, int]] = defaultdict(dict)
    w_tot: Dict[str, float] = {}
    for s in vocab:
        ws = 0.0
        for o in vocab:
            if o == s:
                continue
            ab = wins[s][o]  # s before o (o beats s for outer)
            ba = wins[o][s]  # o before s (s beats o for outer)
            tot = ab + ba
            if tot > 0:
                n_pair[s][o] = tot
                ws += ba
        w_tot[s] = ws + prior_strength  # win half vs anchor(1.0)

    pi = {s: 1.0 for s in vocab}
    for _ in range(max_iter):
        new_pi = {}
        max_delta = 0.0
        for s in vocab:
            denom = (2.0 * prior_strength) / (pi[s] + 1.0)
            for o, nij in n_pair[s].items():
                denom += nij / (pi[s] + pi[o])
            val = w_tot[s] / max(denom, 1e-12)
            new_pi[s] = val
            max_delta = max(max_delta, abs(math.log(val) - math.log(pi[s])))
        # Geometric mean normalize
        gmean = math.exp(sum(math.log(v) for v in new_pi.values()) / len(new_pi))
        pi = {s: v / gmean for s, v in new_pi.items()}
        if max_delta < tol:
            break
    return {s: math.log(v) for s, v in pi.items()}


def fit_fas_topo(
    blocks: List[Dict],
    min_freq: int = 5,
    unique_blocks: bool = False,
    diff_raw_only: bool = False,
) -> Dict[str, float]:
    """Greedy Eades-Lin-Smyth feedback-arc-set tournament ordering.
    Places signs with highest net (out - in) precedence edges earliest (inner),
    and highest (in - out) latest (outer)."""
    freq, _, wins = extract_tail_stats(blocks, unique_blocks, diff_raw_only)
    remaining = set(s for s, c in freq.items() if c >= min_freq)
    left: List[str] = []
    right: List[str] = []
    while remaining:
        # Pick pure sources/sinks first
        sources = [s for s in remaining if sum(wins[o][s] for o in remaining if o != s) == 0]
        if sources:
            sources.sort(key=lambda s: (-sum(wins[s][o] for o in remaining if o != s), s))
            pick = sources[0]
            left.append(pick)
            remaining.remove(pick)
            continue
        sinks = [s for s in remaining if sum(wins[s][o] for o in remaining if o != s) == 0]
        if sinks:
            sinks.sort(key=lambda s: (-sum(wins[o][s] for o in remaining if o != s), s))
            pick = sinks[0]
            right.append(pick)
            remaining.remove(pick)
            continue
        # Otherwise pick max (out - in) to push left
        best = max(
            remaining,
            key=lambda s: (
                sum(wins[s][o] - wins[o][s] for o in remaining if o != s),
                freq[s],
                s,
            ),
        )
        left.append(best)
        remaining.remove(best)
    order = left + list(reversed(right))
    n = max(1, len(order) - 1)
    return {s: idx / n for idx, s in enumerate(order)}


def evaluate_rank_on_blocks(
    scores: Dict[str, float],
    test_blocks: List[Dict],
    unique_blocks: bool = False,
    unseen_only_keys: Optional[Set[Tuple[str, ...]]] = None,
    diff_raw_only: bool = False,
) -> Dict:
    seen: Set[Tuple[str, ...]] = set()
    by_cat = defaultdict(lambda: [0, 0])  # cat -> [ok, viol]
    total_pairs_all = 0
    covered_pairs = 0
    ties = 0
    for b in test_blocks:
        s = b["signs"]
        if len(s) < 3:
            continue
        if unseen_only_keys is not None and b["key"] in unseen_only_keys:
            continue
        if unique_blocks:
            if b["key"] in seen:
                continue
            seen.add(b["key"])
        tail = s[1:]
        m = len(tail)
        for i in range(m):
            for j in range(i + 1, m):
                a, c = tail[i], tail[j]
                if a == c:
                    continue
                same_raw = b["src_idx"][i + 1] == b["src_idx"][j + 1]
                if diff_raw_only and same_raw:
                    continue
                total_pairs_all += 1
                if a not in scores or c not in scores:
                    continue
                if scores[a] == scores[c]:
                    ties += 1
                    continue
                covered_pairs += 1
                ok = scores[a] < scores[c]
                idx = 0 if ok else 1
                by_cat["ALL"][idx] += 1
                cls = f"{sign_class(a)}->{sign_class(c)}"
                by_cat[cls][idx] += 1
                if not same_raw:
                    by_cat["ALL_DIFF_RAW"][idx] += 1
                    by_cat[f"DIFF_{cls}"][idx] += 1
                if cls == "GEO->FIG":
                    sub = "GEO->711" if c == "711" else ("GEO->FIG_SAME_RAW" if same_raw else "GEO->FIG_DIFF_RAW_NOT711")
                    by_cat[sub][idx] += 1
    out = {
        "total_pairs_raw": total_pairs_all,
        "covered_pairs": covered_pairs,
        "ties": ties,
        "coverage_pct": round(100.0 * covered_pairs / max(1, total_pairs_all), 1),
        "cats": {},
    }
    for k, (ok, viol) in sorted(by_cat.items()):
        tot = ok + viol
        out["cats"][k] = {
            "ok": ok, "viol": viol, "n": tot,
            "pct": round(100.0 * ok / tot, 1) if tot else None,
            "p": binom_two_sided_p(ok, tot),
        }
    return out


def permutation_null_tail_order(
    fold_models: List[Tuple[Dict[str, float], List[Dict]]],
    n_shuffles: int = 500,
    seed: int = SEED,
    diff_raw_only: bool = False,
) -> Dict:
    """Within-block tail-order shuffle null across CV held-out folds."""
    rng = random.Random(seed)
    # Precompute observed
    obs_ok = 0
    obs_tot = 0
    prepped = []
    for scores, tblocks in fold_models:
        pairs_list = []
        for b in tblocks:
            s = b["signs"]
            if len(s) < 3:
                continue
            tail = list(s[1:])
            srcs = list(b["src_idx"][1:])
            pairs_list.append((tail, srcs))
            for i in range(len(tail)):
                for j in range(i + 1, len(tail)):
                    a, c = tail[i], tail[j]
                    if a == c:
                        continue
                    if diff_raw_only and srcs[i] == srcs[j]:
                        continue
                    if a in scores and c in scores and scores[a] != scores[c]:
                        obs_tot += 1
                        if scores[a] < scores[c]:
                            obs_ok += 1
        prepped.append((scores, pairs_list))

    null_pcts = []
    for _ in range(n_shuffles):
        sok = 0
        stot = 0
        for scores, pairs_list in prepped:
            for tail, srcs in pairs_list:
                perm = list(range(len(tail)))
                rng.shuffle(perm)
                for i in range(len(perm)):
                    pi = perm[i]
                    a = tail[pi]
                    if a not in scores:
                        continue
                    sa = scores[a]
                    for j in range(i + 1, len(perm)):
                        pj = perm[j]
                        c = tail[pj]
                        if a == c or c not in scores:
                            continue
                        if diff_raw_only and srcs[pi] == srcs[pj]:
                            continue
                        sc = scores[c]
                        if sa != sc:
                            stot += 1
                            if sa < sc:
                                sok += 1
        null_pcts.append(100.0 * sok / max(1, stot))
    obs_pct = 100.0 * obs_ok / max(1, obs_tot)
    mean_n = sum(null_pcts) / n_shuffles
    sd_n = math.sqrt(sum((x - mean_n) ** 2 for x in null_pcts) / n_shuffles) or 1e-9
    p_emp = (1 + sum(1 for x in null_pcts if x >= obs_pct)) / (n_shuffles + 1)
    return {
        "obs_ok": obs_ok, "obs_n": obs_tot, "obs_pct": round(obs_pct, 1),
        "null_mean_pct": round(mean_n, 2), "null_sd_pct": round(sd_n, 2),
        "z": round((obs_pct - mean_n) / sd_n, 2),
        "emp_p": round(p_emp, 5),
        "n_shuffles": n_shuffles,
    }


def run_cv_slot_discovery(dedup_blocks: List[Dict], n_shuffles: int = 500) -> Dict:
    methods = {
        "MEAN_DEPTH": fit_mean_depth,
        "PAIR_WINRATE": fit_pairwise_winrate,
        "BRADLEY_TERRY": fit_bradley_terry,
        "FAS_TOPO": fit_fas_topo,
    }

    def eval_method_5fold(name: str, fn, train_unique: bool = False, diff_raw_train: bool = False) -> Dict:
        agg_tok = defaultdict(lambda: [0, 0])
        agg_uniq = defaultdict(lambda: [0, 0])
        agg_unseen = defaultdict(lambda: [0, 0])
        tot_raw_tok, cov_tok = 0, 0
        tot_raw_uniq, cov_uniq = 0, 0
        tot_raw_unseen, cov_unseen = 0, 0
        fold_models = []
        fold_scores = []
        fold_accs = []
        for fi, test_tabs in enumerate(FIXED_5FOLDS):
            tset = set(test_tabs)
            train_b = [b for b in dedup_blocks if b["tablet"] not in tset]
            test_b = [b for b in dedup_blocks if b["tablet"] in tset]
            train_keys = set(b["key"] for b in train_b if len(b["signs"]) >= 3)
            scores = fn(train_b, min_freq=5, unique_blocks=train_unique, diff_raw_only=diff_raw_train)
            fold_models.append((scores, test_b))
            fold_scores.append(scores)
            r_tok = evaluate_rank_on_blocks(scores, test_b, unique_blocks=False)
            r_uniq = evaluate_rank_on_blocks(scores, test_b, unique_blocks=True)
            r_unseen = evaluate_rank_on_blocks(scores, test_b, unique_blocks=True, unseen_only_keys=train_keys)
            tot_raw_tok += r_tok["total_pairs_raw"]; cov_tok += r_tok["covered_pairs"]
            tot_raw_uniq += r_uniq["total_pairs_raw"]; cov_uniq += r_uniq["covered_pairs"]
            tot_raw_unseen += r_unseen["total_pairs_raw"]; cov_unseen += r_unseen["covered_pairs"]
            for k, v in r_tok["cats"].items():
                agg_tok[k][0] += v["ok"]; agg_tok[k][1] += v["viol"]
            for k, v in r_uniq["cats"].items():
                agg_uniq[k][0] += v["ok"]; agg_uniq[k][1] += v["viol"]
            for k, v in r_unseen["cats"].items():
                agg_unseen[k][0] += v["ok"]; agg_unseen[k][1] += v["viol"]
            all_f = r_tok["cats"].get("ALL", {"ok": 0, "n": 0, "pct": None})
            fold_accs.append({
                "fold": fi + 1, "test_tablets": list(test_tabs),
                "n_vocab": len(scores),
                "ok": all_f["ok"], "n": all_f["n"], "pct": all_f["pct"],
            })

        def fmt(d):
            return {
                k: {
                    "ok": v[0], "viol": v[1], "n": v[0] + v[1],
                    "pct": round(100.0 * v[0] / max(1, v[0] + v[1]), 1),
                    "p": binom_two_sided_p(v[0], v[0] + v[1]),
                }
                for k, v in sorted(d.items())
            }

        perm = permutation_null_tail_order(fold_models, n_shuffles=n_shuffles, seed=SEED)
        perm_dr = permutation_null_tail_order(fold_models, n_shuffles=n_shuffles, seed=SEED + 1, diff_raw_only=True)
        return {
            "method": name,
            "train_unique": train_unique,
            "diff_raw_train": diff_raw_train,
            "fold_accs": fold_accs,
            "tok_coverage_pct": round(100.0 * cov_tok / max(1, tot_raw_tok), 1),
            "uniq_coverage_pct": round(100.0 * cov_uniq / max(1, tot_raw_uniq), 1),
            "unseen_coverage_pct": round(100.0 * cov_unseen / max(1, tot_raw_unseen), 1),
            "held_out_tokens": fmt(agg_tok),
            "held_out_unique_types": fmt(agg_uniq),
            "held_out_unseen_types": fmt(agg_unseen),
            "perm_null_all": perm,
            "perm_null_diff_raw": perm_dr,
            "_fold_scores": fold_scores,
        }

    results = {}
    fold_score_maps = {}
    for mname, mfn in methods.items():
        res = eval_method_5fold(mname, mfn, train_unique=False, diff_raw_train=False)
        fold_score_maps[mname] = res.pop("_fold_scores")
        results[mname] = res
        # Also unique-type-trained Bradley-Terry & DIFF_RAW-only Bradley-Terry
    bt_ut = eval_method_5fold("BRADLEY_TERRY_TRAIN_UNIQUE", fit_bradley_terry, train_unique=True, diff_raw_train=False)
    bt_ut.pop("_fold_scores")
    results["BRADLEY_TERRY_TRAIN_UNIQUE"] = bt_ut

    bt_dr = eval_method_5fold("BRADLEY_TERRY_TRAIN_DIFF_RAW", fit_bradley_terry, train_unique=False, diff_raw_train=True)
    bt_dr.pop("_fold_scores")
    results["BRADLEY_TERRY_TRAIN_DIFF_RAW"] = bt_dr

    # Full-DEDUP_10 learned ranks (for inspection & comparison with hardcoded Wave 54)
    full_models = {
        mname: mfn(dedup_blocks, min_freq=5) for mname, mfn in methods.items()
    }
    full_bt_dr = fit_bradley_terry(dedup_blocks, min_freq=5, diff_raw_only=True)
    # Cross-method Spearman rho on shared vocab
    mnames = list(methods.keys())
    cross_rho = {}
    for i in range(len(mnames)):
        for j in range(i + 1, len(mnames)):
            a, b = mnames[i], mnames[j]
            common = sorted(set(full_models[a]) & set(full_models[b]))
            rho = spearman_rho([full_models[a][s] for s in common], [full_models[b][s] for s in common])
            cross_rho[f"{a}_vs_{b}"] = {"n": len(common), "spearman_rho": round(rho, 4)}

    # Agreement with hardcoded Wave 54 SLOT1/2/3 signs
    w54_map = {}
    for s in SLOT1_INNER:
        w54_map[s] = 1
    for s in SLOT2_MEDIAL:
        w54_map[s] = 2
    for s in SLOT3_OUTER:
        w54_map[s] = 3
    w54_common = sorted(set(w54_map) & set(full_models["BRADLEY_TERRY"]))
    w54_rho = spearman_rho(
        [w54_map[s] for s in w54_common],
        [full_models["BRADLEY_TERRY"][s] for s in w54_common],
    )
    w54_rho_dr = spearman_rho(
        [w54_map[s] for s in w54_common if s in full_bt_dr],
        [full_bt_dr[s] for s in w54_common if s in full_bt_dr],
    )

    # Fold-to-fold stability of BRADLEY_TERRY
    bt_folds = fold_score_maps["BRADLEY_TERRY"]
    fold_rhos = []
    for i in range(len(bt_folds)):
        for j in range(i + 1, len(bt_folds)):
            common = sorted(set(bt_folds[i]) & set(bt_folds[j]))
            fold_rhos.append(spearman_rho([bt_folds[i][s] for s in common], [bt_folds[j][s] for s in common]))

    # Baseline: hardcoded Wave 54 evaluated on the SAME 5 folds (for apples-to-apples comparison)
    hc_scores = {s: float(slot_of_hardcoded(s)) for s in (SLOT1_INNER | SLOT2_MEDIAL | SLOT3_OUTER)}
    hc_tok = evaluate_rank_on_blocks(hc_scores, dedup_blocks, unique_blocks=False)
    hc_uniq = evaluate_rank_on_blocks(hc_scores, dedup_blocks, unique_blocks=True)

    # Full ranking table of discovered signs (min_freq=10 in DEDUP_10 for readable table)
    freq_dedup, depth_sum_dedup, _ = extract_tail_stats(dedup_blocks)
    bt_full = full_models["BRADLEY_TERRY"]
    md_full = full_models["MEAN_DEPTH"]
    pw_full = full_models["PAIR_WINRATE"]
    fas_full = full_models["FAS_TOPO"]
    ranked_signs = []
    for s in sorted(bt_full, key=lambda x: bt_full[x]):
        if freq_dedup[s] < 8:
            continue
        ranked_signs.append({
            "sign": s,
            "class": sign_class(s),
            "tail_freq_dedup10": freq_dedup[s],
            "mean_depth": round(md_full[s], 3),
            "pair_winrate": round(pw_full.get(s, 0.5), 3),
            "bt_log_score": round(bt_full[s], 3),
            "bt_diff_raw": round(full_bt_dr[s], 3) if s in full_bt_dr else None,
            "fas_rank": round(fas_full.get(s, 0.5), 3),
            "hardcoded_w54_slot": slot_of_hardcoded(s) or None,
        })

    return {
        "folds": [list(f) for f in FIXED_5FOLDS],
        "cv_results": results,
        "cross_method_spearman": cross_rho,
        "bt_vs_hardcoded_w54_spearman": {
            "n": len(w54_common),
            "rho_all": round(w54_rho, 4),
            "p_all": round(spearman_p_approx(w54_rho, len(w54_common)), 6),
            "rho_diff_raw": round(w54_rho_dr, 4),
        },
        "bt_fold_stability_spearman": {
            "n_pairs": len(fold_rhos),
            "mean_rho": round(sum(fold_rhos) / len(fold_rhos), 4),
            "min_rho": round(min(fold_rhos), 4),
            "max_rho": round(max(fold_rhos), 4),
        },
        "hardcoded_w54_ref_dedup10": {
            "tokens": hc_tok["cats"],
            "unique_types": hc_uniq["cats"],
        },
        "discovered_sign_ranking_dedup10": ranked_signs,
    }


# ---------------------------------------------------------------------------
# Analysis (c): Size-Confound Control & Unbiased Mutual Exclusion
# ---------------------------------------------------------------------------

def analyze_size_confound_and_mutex(dedup_blocks: List[Dict], all13_blocks: List[Dict], n_shuffles: int = 500) -> Dict:
    # 1. Pure same-size pairs (GEO.GEO and FIG.FIG, strictly DIFF_RAW!)
    def block_len_and_pos(blocks: List[Dict]) -> Dict:
        cls_len = defaultdict(Counter)
        pair_pos = defaultdict(lambda: [0, 0, 0])  # class -> [head_to_tail, tail_inner, tail_later]
        w42_same = defaultdict(lambda: [0, 0])  # class -> [LR, RL]
        seen_ut = set()
        w42_same_ut = defaultdict(lambda: [0, 0])
        for b in blocks:
            s = b["signs"]
            L = len(s)
            is_new = b["key"] not in seen_ut
            if is_new:
                seen_ut.add(b["key"])
            if L == 1:
                cls_len[sign_class(s[0])][1] += 1
                continue
            for i in range(L - 1):
                a, c = s[i], s[i + 1]
                same_raw = b["src_idx"][i] == b["src_idx"][i + 1]
                if same_raw:
                    continue
                ca, cc = sign_class(a), sign_class(c)
                pair_cls = f"{ca}->{cc}"
                cls_len[pair_cls][min(L, 5)] += 1
                if i == 0:
                    pair_pos[pair_cls][0] += 1
                elif i == 1:
                    pair_pos[pair_cls][1] += 1
                else:
                    pair_pos[pair_cls][2] += 1
                # W42 hardcoded LEFT/RIGHT locks on strictly DIFF_RAW pairs
                if a in LEFT_LOCKS and c in RIGHT_LOCKS:
                    w42_same[pair_cls][0] += 1
                    if is_new:
                        w42_same_ut[pair_cls][0] += 1
                elif a in RIGHT_LOCKS and c in LEFT_LOCKS:
                    rev_cls = f"{cc}->{ca}"
                    w42_same[rev_cls][1] += 1
                    if is_new:
                        w42_same_ut[rev_cls][1] += 1
        return {
            "diff_raw_len_dist_L5plus": {k: dict(sorted(v.items())) for k, v in sorted(cls_len.items())},
            "diff_raw_w42_lr": {
                k: {
                    "lr": v[0], "rl": v[1], "n": v[0] + v[1],
                    "pct": round(100.0 * v[0] / max(1, v[0] + v[1]), 1),
                    "p": binom_two_sided_p(v[0], v[0] + v[1]),
                }
                for k, v in sorted(w42_same.items())
            },
            "diff_raw_w42_lr_unique_types": {
                k: {
                    "lr": v[0], "rl": v[1], "n": v[0] + v[1],
                    "pct": round(100.0 * v[0] / max(1, v[0] + v[1]), 1),
                    "p": binom_two_sided_p(v[0], v[0] + v[1]),
                }
                for k, v in sorted(w42_same_ut.items())
            },
        }

    # 2. Within-class correlation between Barthel/Horley catalog number & discovered BT depth
    bt_all = fit_bradley_terry(dedup_blocks, min_freq=5)
    bt_dr = fit_bradley_terry(dedup_blocks, min_freq=5, diff_raw_only=True)
    num_corr = {}
    for cls_name in ("GEO", "FIG"):
        pts = [(sign_num(s), bt_all[s]) for s in bt_all if sign_class(s) == cls_name and sign_num(s) is not None]
        pts_dr = [(sign_num(s), bt_dr[s]) for s in bt_dr if sign_class(s) == cls_name and sign_num(s) is not None]
        if len(pts) >= 4:
            r = spearman_rho([p[0] for p in pts], [p[1] for p in pts])
            r_dr = spearman_rho([p[0] for p in pts_dr], [p[1] for p in pts_dr]) if len(pts_dr) >= 4 else 0.0
            num_corr[cls_name] = {
                "n_signs": len(pts),
                "spearman_num_vs_bt": round(r, 4),
                "p": round(spearman_p_approx(r, len(pts)), 4),
                "n_signs_diff_raw": len(pts_dr),
                "spearman_num_vs_bt_diff_raw": round(r_dr, 4),
                "p_diff_raw": round(spearman_p_approx(r_dr, len(pts_dr)), 4),
            }

    # 3. Block-length invariance of tail depth (L=3 vs L=4 vs L>=5)
    # Do outer signs stay outer and inner signs stay inner as block grows?
    len_depth = defaultdict(lambda: defaultdict(list))  # sign -> bucket -> [rel_depths]
    for b in dedup_blocks:
        s = b["signs"]
        L = len(s)
        if L < 3:
            continue
        bucket = "L3" if L == 3 else ("L4" if L == 4 else "L5plus")
        tail = s[1:]
        m = len(tail)
        for idx, tok in enumerate(tail):
            len_depth[tok][bucket].append(idx / (m - 1))
    invariance_signs = []
    for s in sorted(bt_all, key=lambda x: bt_all[x]):
        d3, d4, d5 = len_depth[s]["L3"], len_depth[s]["L4"], len_depth[s]["L5plus"]
        if len(d3) >= 5 and len(d4) >= 5:
            invariance_signs.append({
                "sign": s, "class": sign_class(s),
                "L3_n": len(d3), "L3_depth": round(sum(d3) / len(d3), 3),
                "L4_n": len(d4), "L4_depth": round(sum(d4) / len(d4), 3),
                "L5p_n": len(d5), "L5p_depth": round(sum(d5) / len(d5), 3) if d5 else None,
            })
    rho_l3_l4 = spearman_rho(
        [r["L3_depth"] for r in invariance_signs],
        [r["L4_depth"] for r in invariance_signs],
    )
    invariance_l5 = [r for r in invariance_signs if r["L5p_depth"] is not None and r["L5p_n"] >= 3]
    rho_l3_l5 = spearman_rho(
        [r["L3_depth"] for r in invariance_l5],
        [r["L5p_depth"] for r in invariance_l5],
    ) if len(invariance_l5) >= 4 else 0.0

    # 4. Mean block length of blocks containing top-6 inner vs top-6 outer signs
    freq_d, _, _ = extract_tail_stats(dedup_blocks)
    bt_ge10 = [s for s in sorted(bt_all, key=lambda x: bt_all[x]) if freq_d[s] >= 10]
    inner_top6 = bt_ge10[:6]
    outer_top6 = list(reversed(bt_ge10[-6:]))

    def sign_length_profile(target_set: Sequence[str]) -> Dict:
        out = {}
        for s in target_set:
            lens = Counter()
            roles = Counter()
            for b in dedup_blocks:
                bs = b["signs"]
                if s not in bs:
                    continue
                L = len(bs)
                lens[min(L, 5)] += 1
                if L == 1:
                    roles["standalone"] += 1
                elif bs[0] == s:
                    roles["head"] += 1
                elif bs[-1] == s:
                    roles["outer_last"] += 1
                else:
                    roles["medial"] += 1
            tot_b = sum(lens.values())
            mean_l = sum(k * v for k, v in lens.items()) / max(1, tot_b)
            out[s] = {
                "n_blocks": tot_b,
                "mean_len_cap5": round(mean_l, 2),
                "len_dist": dict(sorted(lens.items())),
                "roles": dict(roles),
            }
        return out

    # 5. Mutual exclusion with EXACT position-preserving cross-block shuffle null!
    def mutex_with_pos_null(blocks: List[Dict], sign_set: Set[str], n_sim: int = n_shuffles, seed: int = SEED) -> Dict:
        sset = set(sign_set)
        s_sorted = sorted(sset)
        n_pairs = len(s_sorted) * (len(s_sorted) - 1) // 2
        cooccur = Counter()
        total_outer = 0
        tails_for_sim: List[List[str]] = []
        # Position buckets: (tail_len_cap4, is_last, pos_from_end_cap3)
        # Simpler & exact: group positions by (is_outer_last: True/False)
        for b in blocks:
            s = b["signs"]
            if len(s) < 2:
                continue
            tail = s[1:]
            tails_for_sim.append(tail)
            if tail[-1] in sset:
                total_outer += 1
            present = sorted(set(t for t in tail if t in sset))
            for i in range(len(present)):
                for j in range(i + 1, len(present)):
                    cooccur[(present[i], present[j])] += 1
        obs_events = sum(cooccur.values())
        zero_pairs = n_pairs - len(cooccur)

        # (i) Position-preserving null: pool ALL non-last tail tokens separately
        # from ALL last-position tail tokens, shuffle each pool, and reassign!
        # This preserves EVERY sign's exact probability of appearing at the end
        # vs non-end of a compound tail!
        non_last_pool = [t for tail in tails_for_sim for t in tail[:-1]]
        last_pool = [tail[-1] for tail in tails_for_sim]
        rng = random.Random(seed)
        sim_events_pos = []
        sim_zero_pos = []
        for _ in range(n_sim):
            rng.shuffle(non_last_pool)
            rng.shuffle(last_pool)
            idx_nl = 0
            idx_l = 0
            sc = Counter()
            for tail in tails_for_sim:
                m = len(tail)
                pres = set()
                if m > 1:
                    for _k in range(m - 1):
                        tok = non_last_pool[idx_nl]
                        idx_nl += 1
                        if tok in sset:
                            pres.add(tok)
                tok_l = last_pool[idx_l]
                idx_l += 1
                if tok_l in sset:
                    pres.add(tok_l)
                if len(pres) >= 2:
                    pl = sorted(pres)
                    for i in range(len(pl)):
                        for j in range(i + 1, len(pl)):
                            sc[(pl[i], pl[j])] += 1
            sim_events_pos.append(sum(sc.values()))
            sim_zero_pos.append(n_pairs - len(sc))

        # (ii) Position-UNCONSTRAINED null: shuffle all tail tokens across all positions
        all_pool = non_last_pool + last_pool
        sim_events_free = []
        for _ in range(n_sim):
            rng.shuffle(all_pool)
            idx_a = 0
            sc_f = 0
            for tail in tails_for_sim:
                m = len(tail)
                pres = set()
                for _k in range(m):
                    tok = all_pool[idx_a]
                    idx_a += 1
                    if tok in sset:
                        pres.add(tok)
                if len(pres) >= 2:
                    k = len(pres)
                    sc_f += k * (k - 1) // 2
            sim_events_free.append(sc_f)

        mean_pos = sum(sim_events_pos) / n_sim
        sd_pos = math.sqrt(sum((x - mean_pos) ** 2 for x in sim_events_pos) / n_sim) or 1e-9
        p_pos = (1 + sum(1 for x in sim_events_pos if x <= obs_events)) / (n_sim + 1)

        mean_free = sum(sim_events_free) / n_sim
        sd_free = math.sqrt(sum((x - mean_free) ** 2 for x in sim_events_free) / n_sim) or 1e-9
        p_free = (1 + sum(1 for x in sim_events_free if x <= obs_events)) / (n_sim + 1)

        return {
            "signs": s_sorted,
            "n_pairs": n_pairs,
            "zero_pairs": zero_pairs,
            "obs_cooccur": obs_events,
            "total_outer_blocks": total_outer,
            "excl_pct": round(100.0 * (1.0 - obs_events / max(1, total_outer)), 2),
            "cooccur_detail": {f"{a}+{b}": c for (a, b), c in sorted(cooccur.items())},
            "free_null_expected": round(mean_free, 2),
            "free_null_sd": round(sd_free, 2),
            "free_O_over_E": round(obs_events / mean_free, 3) if mean_free else None,
            "free_p_le_obs": round(p_free, 5),
            "pos_null_expected": round(mean_pos, 2),
            "pos_null_sd": round(sd_pos, 2),
            "pos_null_zero_pairs_mean": round(sum(sim_zero_pos) / n_sim, 2),
            "pos_O_over_E": round(obs_events / mean_pos, 3) if mean_pos else None,
            "pos_z": round((obs_events - mean_pos) / sd_pos, 2),
            "pos_p_le_obs": round(p_pos, 5),
        }

    # Held-out 5-fold mutual exclusion:
    #   (a) Hardcoded WAVE57_SLOT3_SIX aggregated on held-out folds
    #   (b) UNSUPERVISED discovered top-6 outer signs from each train fold (BT, min_freq>=10)
    disc_fold_sets = []
    disc_obs_cooccur = 0
    disc_obs_outer = 0
    disc_zero_total = 0
    disc_pairs_total = 0
    disc_pos_exp_sum = 0.0
    disc_free_exp_sum = 0.0
    disc_fold_details = []
    for fi, test_tabs in enumerate(FIXED_5FOLDS):
        tset = set(test_tabs)
        train_b = [b for b in dedup_blocks if b["tablet"] not in tset]
        test_b = [b for b in dedup_blocks if b["tablet"] in tset]
        tfreq, _, _ = extract_tail_stats(train_b)
        bt_f = fit_bradley_terry(train_b, min_freq=10)
        top6 = sorted(bt_f, key=lambda x: -bt_f[x])[:6]
        res_f = mutex_with_pos_null(test_b, set(top6), n_sim=200, seed=SEED + fi)
        disc_fold_sets.append(top6)
        disc_obs_cooccur += res_f["obs_cooccur"]
        disc_obs_outer += res_f["total_outer_blocks"]
        disc_zero_total += res_f["zero_pairs"]
        disc_pairs_total += res_f["n_pairs"]
        disc_pos_exp_sum += res_f["pos_null_expected"]
        disc_free_exp_sum += res_f["free_null_expected"]
        disc_fold_details.append({
            "fold": fi + 1, "test_tablets": list(test_tabs),
            "discovered_top6": top6,
            "excl_pct": res_f["excl_pct"],
            "obs_cooccur": res_f["obs_cooccur"],
            "total_outer": res_f["total_outer_blocks"],
            "zero_pairs": res_f["zero_pairs"],
            "pos_null_expected": res_f["pos_null_expected"],
            "free_null_expected": res_f["free_null_expected"],
        })

    # Same for hardcoded WAVE57_SLOT3_SIX on DEDUP_10, ALL_13, UNIQUE_TYPES_DEDUP_10
    dedup_unique_blocks = []
    seen_u = set()
    for b in dedup_blocks:
        if b["key"] not in seen_u:
            seen_u.add(b["key"])
            dedup_unique_blocks.append(b)

    return {
        "same_size_diff_raw_dedup10": block_len_and_pos(dedup_blocks),
        "same_size_diff_raw_all13": block_len_and_pos(all13_blocks),
        "barthel_num_vs_bt_depth": num_corr,
        "block_length_invariance": {
            "n_signs_L3_L4": len(invariance_signs),
            "spearman_L3_vs_L4": round(rho_l3_l4, 4),
            "p_L3_vs_L4": round(spearman_p_approx(rho_l3_l4, len(invariance_signs)), 6),
            "n_signs_L3_L5plus": len(invariance_l5),
            "spearman_L3_vs_L5plus": round(rho_l3_l5, 4),
            "p_L3_vs_L5plus": round(spearman_p_approx(rho_l3_l5, len(invariance_l5)), 6),
            "signs": invariance_signs,
        },
        "top6_inner_len_profile": sign_length_profile(inner_top6),
        "top6_outer_len_profile": sign_length_profile(outer_top6),
        "mutex_hardcoded_w57_ALL_13": mutex_with_pos_null(all13_blocks, WAVE57_SLOT3_SIX),
        "mutex_hardcoded_w57_DEDUP_10": mutex_with_pos_null(dedup_blocks, WAVE57_SLOT3_SIX),
        "mutex_hardcoded_w57_UNIQUE_DEDUP_10": mutex_with_pos_null(dedup_unique_blocks, WAVE57_SLOT3_SIX),
        "mutex_discovered_top6_full_DEDUP_10": mutex_with_pos_null(dedup_blocks, set(outer_top6)),
        "mutex_discovered_top6_5fold_CV": {
            "obs_cooccur": disc_obs_cooccur,
            "total_outer_blocks": disc_obs_outer,
            "excl_pct": round(100.0 * (1.0 - disc_obs_cooccur / max(1, disc_obs_outer)), 2),
            "zero_pairs_sum": disc_zero_total,
            "pairs_sum": disc_pairs_total,
            "free_null_expected_sum": round(disc_free_exp_sum, 2),
            "pos_null_expected_sum": round(disc_pos_exp_sum, 2),
            "pos_O_over_E": round(disc_obs_cooccur / disc_pos_exp_sum, 3) if disc_pos_exp_sum else None,
            "free_O_over_E": round(disc_obs_cooccur / disc_free_exp_sum, 3) if disc_free_exp_sum else None,
            "folds": disc_fold_details,
        },
    }


# ---------------------------------------------------------------------------
# Analysis (d): Out-of-Sample Tablet D Test (LOTO across all 10 tablets)
# ---------------------------------------------------------------------------

def discover_lr_locks(train_blocks: List[Dict], min_inside: int = 8, min_across: int = 8) -> Tuple[Set[str], Set[str]]:
    """Unsupervised discovery of LEFT_LOCK (head) vs RIGHT_LOCK (suffix) signs
    strictly on training tablets: compare inside-compound position ratio
    (pos==0 vs pos>0 inside L>=2 blocks)."""
    pos_counts = defaultdict(lambda: [0, 0])  # [first_in_Lge2, non_first_in_Lge2]
    for b in train_blocks:
        s = b["signs"]
        if len(s) < 2:
            continue
        pos_counts[s[0]][0] += 1
        for tok in s[1:]:
            pos_counts[tok][1] += 1
    lefts, rights = set(), set()
    for tok, (f, nf) in pos_counts.items():
        tot = f + nf
        if tot < min_inside:
            continue
        ratio = f / tot
        if ratio >= 0.70:
            lefts.add(tok)
        elif ratio <= 0.30:
            rights.add(tok)
    return lefts, rights


def eval_lr_direction(blocks: List[Dict], lefts: Set[str], rights: Set[str], unique_blocks: bool = False, diff_raw_only: bool = False) -> Dict:
    lr, rl = 0, 0
    seen = set()
    for b in blocks:
        if unique_blocks:
            if b["key"] in seen:
                continue
            seen.add(b["key"])
        s = b["signs"]
        for i in range(len(s) - 1):
            if diff_raw_only and b["src_idx"][i] == b["src_idx"][i + 1]:
                continue
            a, c = s[i], s[i + 1]
            if a in lefts and c in rights:
                lr += 1
            elif a in rights and c in lefts:
                rl += 1
    tot = lr + rl
    return {
        "lr": lr, "rl": rl, "n": tot,
        "pct": round(100.0 * lr / tot, 1) if tot else None,
        "p": binom_two_sided_p(lr, tot),
    }


def analyze_tablet_d_loto(dedup_blocks: List[Dict], n_shuffles: int = 1000) -> Dict:
    tablets = sorted(set(b["tablet"] for b in dedup_blocks))
    loto_rows = []
    d_detail = {}

    for tab in tablets:
        train_b = [b for b in dedup_blocks if b["tablet"] != tab]
        test_b = [b for b in dedup_blocks if b["tablet"] == tab]
        train_keys = set(b["key"] for b in train_b if len(b["signs"]) >= 3)
        test_l3_keys = [b["key"] for b in test_b if len(b["signs"]) >= 3]
        unseen_l3 = sum(1 for k in test_l3_keys if k not in train_keys)

        # Unsupervised discovery strictly on the OTHER 9 independent tablets
        bt = fit_bradley_terry(train_b, min_freq=5)
        md = fit_mean_depth(train_b, min_freq=5)
        pw = fit_pairwise_winrate(train_b, min_freq=5)
        fas = fit_fas_topo(train_b, min_freq=5)
        disc_L, disc_R = discover_lr_locks(train_b, min_inside=8)

        ev_bt_tok = evaluate_rank_on_blocks(bt, test_b, unique_blocks=False)
        ev_bt_uniq = evaluate_rank_on_blocks(bt, test_b, unique_blocks=True)
        ev_bt_unseen = evaluate_rank_on_blocks(bt, test_b, unique_blocks=True, unseen_only_keys=train_keys)

        # Hardcoded baselines for reference
        hc_scores = {s: float(slot_of_hardcoded(s)) for s in (SLOT1_INNER | SLOT2_MEDIAL | SLOT3_OUTER)}
        ev_hc = evaluate_rank_on_blocks(hc_scores, test_b, unique_blocks=False)
        w42_hc = eval_lr_direction(test_b, LEFT_LOCKS, RIGHT_LOCKS)
        w42_disc = eval_lr_direction(test_b, disc_L, disc_R)
        w42_disc_dr = eval_lr_direction(test_b, disc_L, disc_R, diff_raw_only=True)
        w42_disc_ut = eval_lr_direction(test_b, disc_L, disc_R, unique_blocks=True)

        # Sign-inventory JSD vs other 9
        jsd_val = jsd(
            Counter(tok for b in test_b for tok in b["signs"]),
            Counter(tok for b in train_b for tok in b["signs"]),
        )

        all_bt = ev_bt_tok["cats"].get("ALL", {"ok": 0, "viol": 0, "n": 0, "pct": None, "p": 1.0})
        dr_bt = ev_bt_tok["cats"].get("ALL_DIFF_RAW", {"ok": 0, "viol": 0, "n": 0, "pct": None, "p": 1.0})
        gg_bt = ev_bt_tok["cats"].get("GEO->GEO", {"ok": 0, "viol": 0, "n": 0, "pct": None, "p": 1.0})
        fg_bt = ev_bt_tok["cats"].get("FIG->GEO", {"ok": 0, "viol": 0, "n": 0, "pct": None, "p": 1.0})
        ut_bt = ev_bt_uniq["cats"].get("ALL", {"ok": 0, "viol": 0, "n": 0, "pct": None, "p": 1.0})
        un_bt = ev_bt_unseen["cats"].get("ALL", {"ok": 0, "viol": 0, "n": 0, "pct": None, "p": 1.0})
        hc_all = ev_hc["cats"].get("ALL", {"ok": 0, "viol": 0, "n": 0, "pct": None, "p": 1.0})

        row = {
            "tablet": tab,
            "n_blocks": len(test_b),
            "n_atoms": sum(len(b["signs"]) for b in test_b),
            "n_l3": len(test_l3_keys),
            "unseen_l3_pct": round(100.0 * unseen_l3 / max(1, len(test_l3_keys)), 1),
            "jsd_vs_other9": round(jsd_val, 4),
            "hc_w42_pct": w42_hc["pct"], "hc_w42_n": w42_hc["n"],
            "disc_lr_pct": w42_disc["pct"], "disc_lr_ok": w42_disc["lr"], "disc_lr_n": w42_disc["n"],
            "disc_lr_diff_raw_pct": w42_disc_dr["pct"], "disc_lr_diff_raw_n": w42_disc_dr["n"],
            "disc_lr_uniq_pct": w42_disc_ut["pct"], "disc_lr_uniq_n": w42_disc_ut["n"],
            "hc_w54_pct": hc_all["pct"], "hc_w54_ok": hc_all["ok"], "hc_w54_n": hc_all["n"],
            "bt_cv_ok": all_bt["ok"], "bt_cv_n": all_bt["n"], "bt_cv_pct": all_bt["pct"], "bt_cv_p": all_bt["p"],
            "bt_cv_diff_raw_ok": dr_bt["ok"], "bt_cv_diff_raw_n": dr_bt["n"], "bt_cv_diff_raw_pct": dr_bt["pct"],
            "bt_cv_geo_geo_ok": gg_bt["ok"], "bt_cv_geo_geo_n": gg_bt["n"], "bt_cv_geo_geo_pct": gg_bt["pct"],
            "bt_cv_fig_geo_ok": fg_bt["ok"], "bt_cv_fig_geo_n": fg_bt["n"], "bt_cv_fig_geo_pct": fg_bt["pct"],
            "bt_cv_uniq_ok": ut_bt["ok"], "bt_cv_uniq_n": ut_bt["n"], "bt_cv_uniq_pct": ut_bt["pct"],
            "bt_cv_unseen_ok": un_bt["ok"], "bt_cv_unseen_n": un_bt["n"], "bt_cv_unseen_pct": un_bt["pct"],
            "bt_cv_coverage_pct": ev_bt_tok["coverage_pct"],
        }
        loto_rows.append(row)

        if tab == "D":
            ev_md = evaluate_rank_on_blocks(md, test_b)
            ev_pw = evaluate_rank_on_blocks(pw, test_b)
            ev_fas = evaluate_rank_on_blocks(fas, test_b)
            perm_d = permutation_null_tail_order([(bt, test_b)], n_shuffles=n_shuffles, seed=SEED + 99)
            perm_d_dr = permutation_null_tail_order([(bt, test_b)], n_shuffles=n_shuffles, seed=SEED + 100, diff_raw_only=True)
            d_detail = {
                "n_train_left_locks": len(disc_L),
                "n_train_right_locks": len(disc_R),
                "MEAN_DEPTH_on_D": ev_md["cats"],
                "PAIR_WINRATE_on_D": ev_pw["cats"],
                "BRADLEY_TERRY_on_D": ev_bt_tok["cats"],
                "BRADLEY_TERRY_on_D_unique": ev_bt_uniq["cats"],
                "BRADLEY_TERRY_on_D_unseen": ev_bt_unseen["cats"],
                "FAS_TOPO_on_D": ev_fas["cats"],
                "perm_null_BT_on_D": perm_d,
                "perm_null_BT_diff_raw_on_D": perm_d_dr,
                "disc_LR_on_D": w42_disc,
                "disc_LR_diff_raw_on_D": w42_disc_dr,
                "disc_LR_uniq_on_D": w42_disc_ut,
                "hc_W42_on_D": w42_hc,
                "hc_W54_on_D": ev_hc["cats"],
            }

    # Direct Fisher exact comparisons: D vs pooled OTHER_9 LOTO
    d_row = [r for r in loto_rows if r["tablet"] == "D"][0]
    other9 = [r for r in loto_rows if r["tablet"] != "D"]
    o9_bt_ok = sum(r["bt_cv_ok"] for r in other9)
    o9_bt_n = sum(r["bt_cv_n"] for r in other9)
    o9_dr_ok = sum(r["bt_cv_diff_raw_ok"] for r in other9)
    o9_dr_n = sum(r["bt_cv_diff_raw_n"] for r in other9)
    o9_lr_ok = sum(r["disc_lr_ok"] for r in other9)
    o9_lr_n = sum(r["disc_lr_n"] for r in other9)
    o9_hc54_ok = sum(r["hc_w54_ok"] for r in other9)
    o9_hc54_n = sum(r["hc_w54_n"] for r in other9)

    comparisons = {
        "BT_CV_all": {
            "D": f"{d_row['bt_cv_ok']}/{d_row['bt_cv_n']} ({d_row['bt_cv_pct']}%)",
            "OTHER_9_LOTO": f"{o9_bt_ok}/{o9_bt_n} ({round(100.0 * o9_bt_ok / max(1, o9_bt_n), 1)}%)",
            "fisher_p": round(fisher_exact_two_sided(d_row["bt_cv_ok"], d_row["bt_cv_n"], o9_bt_ok, o9_bt_n), 4),
        },
        "BT_CV_diff_raw": {
            "D": f"{d_row['bt_cv_diff_raw_ok']}/{d_row['bt_cv_diff_raw_n']} ({d_row['bt_cv_diff_raw_pct']}%)",
            "OTHER_9_LOTO": f"{o9_dr_ok}/{o9_dr_n} ({round(100.0 * o9_dr_ok / max(1, o9_dr_n), 1)}%)",
            "fisher_p": round(fisher_exact_two_sided(d_row["bt_cv_diff_raw_ok"], d_row["bt_cv_diff_raw_n"], o9_dr_ok, o9_dr_n), 4),
        },
        "DISCOVERED_LR": {
            "D": f"{d_row['disc_lr_ok']}/{d_row['disc_lr_n']} ({d_row['disc_lr_pct']}%)",
            "OTHER_9_LOTO": f"{o9_lr_ok}/{o9_lr_n} ({round(100.0 * o9_lr_ok / max(1, o9_lr_n), 1)}%)",
            "fisher_p": round(fisher_exact_two_sided(d_row["disc_lr_ok"], d_row["disc_lr_n"], o9_lr_ok, o9_lr_n), 4),
        },
        "HARDCODED_W54": {
            "D": f"{d_row['hc_w54_ok']}/{d_row['hc_w54_n']} ({d_row['hc_w54_pct']}%)",
            "OTHER_9_LOTO": f"{o9_hc54_ok}/{o9_hc54_n} ({round(100.0 * o9_hc54_ok / max(1, o9_hc54_n), 1)}%)",
            "fisher_p": round(fisher_exact_two_sided(d_row["hc_w54_ok"], d_row["hc_w54_n"], o9_hc54_ok, o9_hc54_n), 4),
        },
    }

    # Pooled 10-tablet LOTO accuracy
    pool_bt_ok = sum(r["bt_cv_ok"] for r in loto_rows)
    pool_bt_n = sum(r["bt_cv_n"] for r in loto_rows)
    pool_ut_ok = sum(r["bt_cv_uniq_ok"] for r in loto_rows)
    pool_ut_n = sum(r["bt_cv_uniq_n"] for r in loto_rows)
    pool_un_ok = sum(r["bt_cv_unseen_ok"] for r in loto_rows)
    pool_un_n = sum(r["bt_cv_unseen_n"] for r in loto_rows)

    return {
        "loto_table": loto_rows,
        "pooled_10_loto": {
            "bt_tokens": f"{pool_bt_ok}/{pool_bt_n} ({round(100.0 * pool_bt_ok / max(1, pool_bt_n), 1)}%)",
            "bt_unique_types": f"{pool_ut_ok}/{pool_ut_n} ({round(100.0 * pool_ut_ok / max(1, pool_ut_n), 1)}%)",
            "bt_unseen_types": f"{pool_un_ok}/{pool_un_n} ({round(100.0 * pool_un_ok / max(1, pool_un_n), 1)}%)",
        },
        "tablet_d_detail": d_detail,
        "tablet_d_vs_other9_fisher": comparisons,
    }


# ---------------------------------------------------------------------------
# CSV Flattener
# ---------------------------------------------------------------------------

def write_csv(path: pathlib.Path, gf: Dict, cv: Dict, sz: Dict, td: Dict) -> None:
    rows: List[Dict] = []

    def add(section: str, subset: str, metric: str, value: str, detail: str) -> None:
        rows.append({
            "section": section, "subset": subset, "metric": metric,
            "value": value, "detail": detail,
        })

    # Section A: Wave 54 GEO->FIG summaries & every single event
    for label, key in [
        ("ALL_13", "w54_summary_ALL_13"),
        ("DEDUP_10", "w54_summary_DEDUP_10"),
        ("UNIQUE_TYPES_DEDUP_10", "w54_summary_UNIQUE_TYPES_DEDUP_10"),
    ]:
        s = gf[key]
        add("A_W54_GEO_FIG_SUMMARY", label, "overall_ok_pct", f"{s['ok_pct']}%",
            f"ok={s['ok']},viol={s['viol']},n={s['total']}")
        add("A_W54_GEO_FIG_SUMMARY", label, "slot1_fig_only",
            f"{s['slot1_fig_only_ok']}/{s['slot1_fig_only_total']}",
            f"diff_raw_only={s['slot1_fig_diff_raw_only_ok']}/{s['slot1_fig_diff_raw_only_total']}")
        for ck, cv_n in s["by_cause"].items():
            add("A_W54_GEO_FIG_CAUSE", label, ck, str(cv_n), "")

    for e in gf["w54_geo_fig_events_all13"]:
        add("A_W54_GEO_FIG_EVENT",
            "DEDUP_10" if e["in_dedup10"] else "COPY_KPQ",
            f"{e['tablet']}|{e['line_id']}|{e['a']}->{e['b']}",
            e["verdict"],
            f"raw={e['raw_grp']};horley={e['horley_block']};src={e['src_a']},{e['src_b']};cause={e['cause']}")

    for label, tc_key in [("ALL_13", "tablet_concentration_ALL_13"), ("DEDUP_10", "tablet_concentration_DEDUP_10")]:
        tc = gf[tc_key]
        add("A_TABLET_CONCENTRATION", label, "chi2_all_viol_vs_l3",
            f"chi2={tc['chi2_all_viol_vs_l3']},p={tc['p_all']}", f"df={tc['df_all']}")
        add("A_TABLET_CONCENTRATION", label, "chi2_diff_raw_viol_vs_l3",
            f"chi2={tc['chi2_diff_raw_viol_vs_l3']},p={tc['p_diff']}", f"df={tc['df_diff']}")

    for p in gf["adj_geo_fig_dedup10_pairs"]:
        add("A_ADJ_GEO_FIG_PAIR", "DEDUP_10", f"{p['a']}->{p['b']}",
            str(p["total_dedup10"]),
            f"all13={p['total_all13']},same_raw={p['same_raw']},diff_raw={p['diff_raw']},circ={p['circumfix']},pos0={p['pos0_head_to_tail']},tail={p['inside_tail']},foll_geo={p['followed_by_geo']},end={p['is_block_end']},redup={p['is_redup_block']},tabs={p['tablets']}")

    for fp in gf["fig_profiles_dedup10"]:
        add("A_FIG_DUAL_CLASS", "DEDUP_10", f"sign_{fp['sign']}",
            f"tot={fp['total_dedup10']},head={fp['head_Lge2']},tail={fp['tail_inner']+fp['tail_medial']+fp['tail_outer']}",
            f"standalone={fp['standalone']},after_geo_same={fp['after_geo_same_raw']},after_geo_diff={fp['after_geo_diff_raw']},diff_foll_geo={fp['after_geo_diff_followed_by_geo']},diff_term={fp['after_geo_diff_terminal']},diff_foll_fig={fp['after_geo_diff_followed_by_fig']},distinct_prec_geo={fp['distinct_prec_geo_diff']}")

    # Section B: 5-fold CV unsupervised slot discovery
    for mname, res in cv["cv_results"].items():
        for gran in ("held_out_tokens", "held_out_unique_types", "held_out_unseen_types"):
            for cat in ("ALL", "ALL_DIFF_RAW", "FIG->GEO", "GEO->GEO", "FIG->FIG", "GEO->FIG", "DIFF_GEO->GEO", "DIFF_FIG->FIG", "GEO->711", "GEO->FIG_SAME_RAW", "GEO->FIG_DIFF_RAW_NOT711"):
                if cat in res[gran]:
                    v = res[gran][cat]
                    add("B_CV_5FOLD", f"{mname}|{gran}", cat, f"{v['pct']}%",
                        f"ok={v['ok']},viol={v['viol']},n={v['n']},p={v['p']:.3e}")
        pn = res["perm_null_all"]
        add("B_CV_PERM_NULL", mname, "ALL_TOKENS", f"{pn['obs_pct']}%",
            f"null={pn['null_mean_pct']}+/-{pn['null_sd_pct']},z={pn['z']},emp_p={pn['emp_p']},n={pn['obs_n']}")
        pnd = res["perm_null_diff_raw"]
        add("B_CV_PERM_NULL", mname, "DIFF_RAW_TOKENS", f"{pnd['obs_pct']}%",
            f"null={pnd['null_mean_pct']}+/-{pnd['null_sd_pct']},z={pnd['z']},emp_p={pnd['emp_p']},n={pnd['obs_n']}")

    add("B_CV_STABILITY", "BRADLEY_TERRY", "fold_to_fold_spearman",
        str(cv["bt_fold_stability_spearman"]["mean_rho"]),
        f"min={cv['bt_fold_stability_spearman']['min_rho']},max={cv['bt_fold_stability_spearman']['max_rho']}")
    add("B_CV_STABILITY", "BRADLEY_TERRY_vs_W54", "spearman_rho",
        str(cv["bt_vs_hardcoded_w54_spearman"]["rho_all"]),
        f"n={cv['bt_vs_hardcoded_w54_spearman']['n']},p={cv['bt_vs_hardcoded_w54_spearman']['p_all']},rho_diff_raw={cv['bt_vs_hardcoded_w54_spearman']['rho_diff_raw']}")

    for r in cv["discovered_sign_ranking_dedup10"]:
        add("B_DISCOVERED_RANK", "DEDUP_10", f"sign_{r['sign']}",
            f"bt={r['bt_log_score']}",
            f"cls={r['class']},freq={r['tail_freq_dedup10']},md={r['mean_depth']},pw={r['pair_winrate']},bt_dr={r['bt_diff_raw']},fas={r['fas_rank']},w54={r['hardcoded_w54_slot']}")

    # Section C: Size confound & mutual exclusion
    for label, key in [("DEDUP_10", "same_size_diff_raw_dedup10"), ("ALL_13", "same_size_diff_raw_all13")]:
        for k, v in sz[key]["diff_raw_w42_lr"].items():
            add("C_SIZE_CONFOUND_W42", label, k, f"{v['pct']}%",
                f"LR={v['lr']},RL={v['rl']},n={v['n']},p={v['p']:.3e}")
        for k, v in sz[key]["diff_raw_w42_lr_unique_types"].items():
            add("C_SIZE_CONFOUND_W42_UNIQ", label, k, f"{v['pct']}%",
                f"LR={v['lr']},RL={v['rl']},n={v['n']},p={v['p']:.3e}")

    for cls_name, v in sz["barthel_num_vs_bt_depth"].items():
        add("C_CATALOG_NUM_CORR", "DEDUP_10", cls_name,
            f"rho={v['spearman_num_vs_bt']},p={v['p']}",
            f"n={v['n_signs']},rho_dr={v['spearman_num_vs_bt_diff_raw']},p_dr={v['p_diff_raw']}")

    bli = sz["block_length_invariance"]
    add("C_LENGTH_INVARIANCE", "DEDUP_10", "L3_vs_L4_spearman",
        f"rho={bli['spearman_L3_vs_L4']}", f"n={bli['n_signs_L3_L4']},p={bli['p_L3_vs_L4']}")
    add("C_LENGTH_INVARIANCE", "DEDUP_10", "L3_vs_L5plus_spearman",
        f"rho={bli['spearman_L3_vs_L5plus']}", f"n={bli['n_signs_L3_L5plus']},p={bli['p_L3_vs_L5plus']}")

    for key, label in [
        ("mutex_hardcoded_w57_ALL_13", "HARDCODED_W57_ALL_13"),
        ("mutex_hardcoded_w57_DEDUP_10", "HARDCODED_W57_DEDUP_10"),
        ("mutex_hardcoded_w57_UNIQUE_DEDUP_10", "HARDCODED_W57_UNIQUE_DEDUP_10"),
        ("mutex_discovered_top6_full_DEDUP_10", "DISCOVERED_TOP6_DEDUP_10"),
    ]:
        m = sz[key]
        add("C_MUTEX", label, "excl_pct", f"{m['excl_pct']}%",
            f"zero={m['zero_pairs']}/{m['n_pairs']},cooc={m['obs_cooccur']}/{m['total_outer_blocks']},free_E={m['free_null_expected']},free_OE={m['free_O_over_E']},pos_E={m['pos_null_expected']},pos_OE={m['pos_O_over_E']},pos_z={m['pos_z']},pos_p={m['pos_p_le_obs']},signs={m['signs']}")
    mcv = sz["mutex_discovered_top6_5fold_CV"]
    add("C_MUTEX", "DISCOVERED_TOP6_5FOLD_CV", "excl_pct", f"{mcv['excl_pct']}%",
        f"zero_sum={mcv['zero_pairs_sum']}/{mcv['pairs_sum']},cooc={mcv['obs_cooccur']}/{mcv['total_outer_blocks']},free_E={mcv['free_null_expected_sum']},free_OE={mcv['free_O_over_E']},pos_E={mcv['pos_null_expected_sum']},pos_OE={mcv['pos_O_over_E']}")

    # Section D: LOTO & Tablet D
    for r in td["loto_table"]:
        add("D_LOTO_10", r["tablet"], "BT_CV_all", f"{r['bt_cv_pct']}%",
            f"ok={r['bt_cv_ok']}/{r['bt_cv_n']},p={r['bt_cv_p']:.3e},dr={r['bt_cv_diff_raw_pct']}%(n={r['bt_cv_diff_raw_n']}),gg={r['bt_cv_geo_geo_pct']}%(n={r['bt_cv_geo_geo_n']}),uniq={r['bt_cv_uniq_pct']}%(n={r['bt_cv_uniq_n']}),unseen={r['bt_cv_unseen_pct']}%(n={r['bt_cv_unseen_n']}),disc_lr={r['disc_lr_pct']}%(n={r['disc_lr_n']}),hc_w42={r['hc_w42_pct']}%,hc_w54={r['hc_w54_pct']}%,jsd={r['jsd_vs_other9']},unseen_l3={r['unseen_l3_pct']}%")
    for k, v in td["tablet_d_vs_other9_fisher"].items():
        add("D_TABLET_D_VS_OTHER9", k, "fisher_exact", f"p={v['fisher_p']}",
            f"D={v['D']},OTHER_9_LOTO={v['OTHER_9_LOTO']}")
    pd_ = td["tablet_d_detail"]["perm_null_BT_on_D"]
    add("D_TABLET_D_PERM", "BT_ON_D", "ALL_TOKENS", f"{pd_['obs_pct']}%",
        f"null={pd_['null_mean_pct']}+/-{pd_['null_sd_pct']},z={pd_['z']},emp_p={pd_['emp_p']},n={pd_['obs_n']}")
    pdd = td["tablet_d_detail"]["perm_null_BT_diff_raw_on_D"]
    add("D_TABLET_D_PERM", "BT_ON_D", "DIFF_RAW_TOKENS", f"{pdd['obs_pct']}%",
        f"null={pdd['null_mean_pct']}+/-{pdd['null_sd_pct']},z={pdd['z']},emp_p={pdd['emp_p']},n={pdd['obs_n']}")

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["section", "subset", "metric", "value", "detail"])
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rongopy", type=pathlib.Path, required=True)
    ap.add_argument("--out-csv", type=pathlib.Path, required=True)
    ap.add_argument("--out-json", type=pathlib.Path, default=None)
    ap.add_argument("--shuffles", type=int, default=500)
    args = ap.parse_args()

    hmap = load_horley_map(args.rongopy)
    lines = load_corpus_rich(args.rongopy, hmap)
    all13_blocks = all_blocks(lines)
    dedup_blocks = [b for b in all13_blocks if b["tablet"] not in DEDUP_DROP]

    gf = analyze_geo_fig_forensics(all13_blocks, hmap)
    cv = run_cv_slot_discovery(dedup_blocks, n_shuffles=args.shuffles)
    sz = analyze_size_confound_and_mutex(dedup_blocks, all13_blocks, n_shuffles=args.shuffles)
    td = analyze_tablet_d_loto(dedup_blocks, n_shuffles=max(1000, args.shuffles))

    write_csv(args.out_csv, gf, cv, sz, td)
    summary = {
        "corpus": {
            "ALL_13_blocks": len(all13_blocks),
            "ALL_13_l3_blocks": sum(1 for b in all13_blocks if len(b["signs"]) >= 3),
            "DEDUP_10_blocks": len(dedup_blocks),
            "DEDUP_10_l3_blocks": sum(1 for b in dedup_blocks if len(b["signs"]) >= 3),
            "DEDUP_10_unique_l3_types": len(set(b["key"] for b in dedup_blocks if len(b["signs"]) >= 3)),
            "dropped": sorted(DEDUP_DROP),
            "shuffles": args.shuffles,
        },
        "geo_fig_forensics": gf,
        "cv_slot_discovery": cv,
        "size_confound_and_mutex": sz,
        "tablet_d_loto": td,
    }
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Concise stdout summary for verification
    print("=== CORPUS ===")
    print(json.dumps(summary["corpus"], indent=2))
    print("\n=== (a) GEO->FIG WAVE 54 ===")
    for k in ("w54_summary_ALL_13", "w54_summary_DEDUP_10", "w54_summary_UNIQUE_TYPES_DEDUP_10"):
        print(k, json.dumps(gf[k]))
    print("DEDUP_10 tablet_conc chi2 all/diff:", gf["tablet_concentration_DEDUP_10"]["chi2_all_viol_vs_l3"],
          "p=", gf["tablet_concentration_DEDUP_10"]["p_all"],
          "| diff:", gf["tablet_concentration_DEDUP_10"]["chi2_diff_raw_viol_vs_l3"],
          "p=", gf["tablet_concentration_DEDUP_10"]["p_diff"])
    print("ALL_13 tablet_conc chi2 all/diff:", gf["tablet_concentration_ALL_13"]["chi2_all_viol_vs_l3"],
          "p=", gf["tablet_concentration_ALL_13"]["p_all"],
          "| diff:", gf["tablet_concentration_ALL_13"]["chi2_diff_raw_viol_vs_l3"],
          "p=", gf["tablet_concentration_ALL_13"]["p_diff"])
    print("\n=== (b) 5-FOLD CV UNSUPERVISED SLOT DISCOVERY ===")
    for m, r in cv["cv_results"].items():
        tok = r["held_out_tokens"]
        uni = r["held_out_unique_types"]
        uns = r["held_out_unseen_types"]
        print(f"  {m:28s} | TOK ALL={tok['ALL']['pct']}% ({tok['ALL']['ok']}/{tok['ALL']['n']}) "
              f"DR={tok['ALL_DIFF_RAW']['pct']}% ({tok['ALL_DIFF_RAW']['ok']}/{tok['ALL_DIFF_RAW']['n']}) "
              f"UNIQ={uni['ALL']['pct']}% ({uni['ALL']['ok']}/{uni['ALL']['n']}) "
              f"UNSEEN={uns['ALL']['pct']}% ({uns['ALL']['ok']}/{uns['ALL']['n']}) "
              f"z={r['perm_null_all']['z']} emp_p={r['perm_null_all']['emp_p']}")
    print("  BT fold stability:", cv["bt_fold_stability_spearman"])
    print("  BT vs W54 rho:", cv["bt_vs_hardcoded_w54_spearman"])
    print("\n=== (c) MUTEX (WITH POSITION-PRESERVING NULL) ===")
    for k in ("mutex_hardcoded_w57_ALL_13", "mutex_hardcoded_w57_DEDUP_10",
              "mutex_hardcoded_w57_UNIQUE_DEDUP_10", "mutex_discovered_top6_full_DEDUP_10"):
        m = sz[k]
        print(f"  {k:36s}: excl={m['excl_pct']}% zero={m['zero_pairs']}/{m['n_pairs']} "
              f"cooc={m['obs_cooccur']}/{m['total_outer_blocks']} "
              f"free_E={m['free_null_expected']} pos_E={m['pos_null_expected']} "
              f"pos_O/E={m['pos_O_over_E']} pos_p={m['pos_p_le_obs']} signs={m['signs']}")
    mcv = sz["mutex_discovered_top6_5fold_CV"]
    print(f"  {'mutex_discovered_top6_5fold_CV':36s}: excl={mcv['excl_pct']}% zero={mcv['zero_pairs_sum']}/{mcv['pairs_sum']} "
          f"cooc={mcv['obs_cooccur']}/{mcv['total_outer_blocks']} "
          f"free_E={mcv['free_null_expected_sum']} pos_E={mcv['pos_null_expected_sum']} "
          f"pos_O/E={mcv['pos_O_over_E']}")
    print("\n=== (d) TABLET D & LOTO ===")
    print("  pooled_10_loto:", td["pooled_10_loto"])
    print("  D vs OTHER_9 Fisher:", json.dumps(td["tablet_d_vs_other9_fisher"]))
    print("  D perm null:", td["tablet_d_detail"]["perm_null_BT_on_D"])
    print("  D perm null DR:", td["tablet_d_detail"]["perm_null_BT_diff_raw_on_D"])


if __name__ == "__main__":
    main()
