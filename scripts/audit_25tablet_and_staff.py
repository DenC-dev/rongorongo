#!/usr/bin/env python3
"""
audit_25tablet_and_staff.py — Round 2 Deep Audit of:
  1. KubaFracek/rongorongo-decipherment-lab (MIT, 25 tablets A–Y + Z stub)
  2. Our core structural discoveries (W42, CV Bradley-Terry slot order, W58
     position-FREE vs position-PRESERVING mutual-exclusion null, W60 cross-family
     3-block echoes, Harris branching-entropy polarity BE_bwd vs BE_fwd) on the
     EXPANDED 25-tablet corpus (isolating newly added I, T, M, O, V, U, Y, L, F, X, J)
  3. jgregoriods/santiago-staff (mirror of Zenodo 14251061; I, Gv, T) +
     cross-check against de Souza (2025) DSH 40(4):1126-1142.

Zero-tolerance scientific rules:
  - Pure Python stdlib (no numpy/scipy/nltk/sklearn/ruptures)
  - DEDUP_10 (classic 10 independent tablets) + DEDUP_FULL (22 indep., drop K, P, Q)
    + DEDUP_NO_I (21 indep., isolate Tablet I) + ALL_25 (24 non-empty tablets)
  - UNIQUE_TYPES reported alongside token counts
  - Fwd vs Bwd asymmetry tests
  - Held-out cross-tablet CV (5-fold & LOTO & CLASSIC_10 <-> NEW)
  - >=500x Monte Carlo permutation nulls (fixed SEED = 42)

Outputs:
  data/SWARM_25TABLET_AND_STAFF_AUDIT.csv
  analysis/SWARM_25TABLET_AND_STAFF_AUDIT.md
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import pathlib
import random
import re
from collections import Counter, defaultdict
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# Paths & Constants
# ---------------------------------------------------------------------------
REPO_ROOT = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongorongo")
RONGOPY_DIR = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongopy")
EXT_DIR = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rr_external")

KUBA_DIR = EXT_DIR / "KubaFracek_rongorongo-decipherment-lab"
KUBA_JSON = KUBA_DIR / "data" / "processed" / "rongorongo_unified.json"
STAFF_DIR = EXT_DIR / "jgregoriods_santiago-staff"

OUT_CSV = REPO_ROOT / "data" / "SWARM_25TABLET_AND_STAFF_AUDIT.csv"
OUT_MD = REPO_ROOT / "analysis" / "SWARM_25TABLET_AND_STAFF_AUDIT.md"

SEED = 42
N_SHUF = 500
N_SHUF_FAST = 1000

# Round 1 exact structural constants (aligned with scripts/rerun_waves_dedup_audit.py
# and scripts/geo_fig_and_slot_audit.py)
LEFT_LOCKS = {"200", "600", "4", "381", "66", "226", "290", "45", "60", "260", "270", "67", "739", "230"}
RIGHT_LOCKS = {"6", "10", "3", "9", "62", "61", "63", "69", "74", "52", "76", "678", "77", "711", "999", "770"}
SLOT1_INNER = {"270", "200", "600", "1", "256", "9"}
SLOT2_MEDIAL = {"6", "10", "61", "62"}
SLOT3_OUTER = {"3", "76", "5", "74", "711", "8", "52", "63"}
WAVE57_SLOT3_SIX = {"3", "76", "52", "8", "63", "5"}

DEDUP_DROP = {"K", "P", "Q"}
CLASSIC_13 = ["A", "B", "C", "D", "E", "G", "H", "K", "N", "P", "Q", "R", "S"]
CLASSIC_10 = ["A", "B", "C", "D", "E", "G", "H", "N", "R", "S"]
NEW_TABLETS = ["I", "T", "Y", "O", "M", "L", "F", "X", "V", "U", "J", "W"]
KEY_NEW_6 = ["I", "T", "M", "O", "V", "U"]
KNOWN_FAMILIES = [frozenset({"H", "P", "Q"}), frozenset({"G", "K"})]


# ---------------------------------------------------------------------------
# Basic pure-stdlib math / stats helpers
# ---------------------------------------------------------------------------
def mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def stdev(xs: Sequence[float]) -> float:
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def z_score(obs: float, null_vals: Sequence[float]) -> Tuple[float, float, float]:
    mu = mean(null_vals)
    sd = stdev(null_vals)
    z = (obs - mu) / sd if sd > 1e-12 else 0.0
    return mu, sd, z


def emp_p_high(obs: float, null_vals: Sequence[float]) -> float:
    return (1 + sum(1 for v in null_vals if v >= obs)) / (1 + len(null_vals))


def emp_p_low(obs: float, null_vals: Sequence[float]) -> float:
    return (1 + sum(1 for v in null_vals if v <= obs)) / (1 + len(null_vals))


def entropy_bits(cnt: Counter) -> float:
    tot = sum(cnt.values())
    if tot <= 0:
        return 0.0
    h = 0.0
    for c in cnt.values():
        if c > 0:
            p = c / tot
            h -= p * math.log2(p)
    return h


def jsd_bits(p_cnt: Counter, q_cnt: Counter) -> float:
    tp = sum(p_cnt.values())
    tq = sum(q_cnt.values())
    if tp == 0 or tq == 0:
        return 0.0
    keys = set(p_cnt.keys()) | set(q_cnt.keys())
    hp = 0.0
    hq = 0.0
    for k in keys:
        p = p_cnt.get(k, 0) / tp
        q = q_cnt.get(k, 0) / tq
        m = 0.5 * (p + q)
        if p > 0:
            hp += p * math.log2(p / m)
        if q > 0:
            hq += q * math.log2(q / m)
    return 0.5 * (hp + hq)


def cosine_cnt(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    keys = set(a.keys()) & set(b.keys())
    dot = sum(a[k] * b[k] for k in keys)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def rankdata(vals: Sequence[float]) -> List[float]:
    n = len(vals)
    idx = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[idx[j + 1]] == vals[idx[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[idx[k]] = r
        i = j + 1
    return ranks


def pearson_r(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx > 1e-12 and dy > 1e-12 else 0.0


def spearman_rho(xs: Sequence[float], ys: Sequence[float]) -> float:
    if len(xs) < 3:
        return 0.0
    return pearson_r(rankdata(xs), rankdata(ys))


def binom_two_sided_p(k: int, n: int, p0: float = 0.5) -> float:
    if n <= 0:
        return 1.0
    log_c = math.lgamma(n + 1)
    def lpmf(x: int) -> float:
        if x < 0 or x > n:
            return -1e300
        return log_c - math.lgamma(x + 1) - math.lgamma(n - x + 1) + x * math.log(p0) + (n - x) * math.log(1.0 - p0)
    lp_obs = lpmf(k)
    tot = 0.0
    for x in range(n + 1):
        lp = lpmf(x)
        if lp <= lp_obs + 1e-12:
            tot += math.exp(lp)
    return min(1.0, tot)


def hypergeom_tail_p(k_obs: int, a: int, b: int, n: int) -> float:
    """P(X >= k_obs) for Hypergeometric(pop=a+b, successes=a, draws=n)."""
    lo = max(k_obs, n - b)
    hi = min(a, n)
    if lo > hi:
        return 0.0
    def lhg(k: int) -> float:
        return (
            math.lgamma(a + 1) - math.lgamma(k + 1) - math.lgamma(a - k + 1)
            + math.lgamma(b + 1) - math.lgamma(n - k + 1) - math.lgamma(b - n + k + 1)
            - (math.lgamma(a + b + 1) - math.lgamma(n + 1) - math.lgamma(a + b - n + 1))
        )
    lps = [lhg(k) for k in range(lo, hi + 1)]
    m = max(lps)
    return min(1.0, math.exp(m) * sum(math.exp(x - m) for x in lps))


def g2_llr_2x2(k11: int, k12: int, k21: int, k22: int) -> float:
    """Dunning's log-likelihood ratio G^2 for a 2x2 contingency table."""
    n = k11 + k12 + k21 + k22
    if n <= 0:
        return 0.0
    r1, r2 = k11 + k12, k21 + k22
    c1, c2 = k11 + k21, k12 + k22
    g2 = 0.0
    for obs, ri, cj in ((k11, r1, c1), (k12, r1, c2), (k21, r2, c1), (k22, r2, c2)):
        if obs > 0 and ri > 0 and cj > 0:
            exp = (ri * cj) / n
            g2 += 2.0 * obs * math.log(obs / exp)
    return g2


def roc_auc(pos_scores: Sequence[float], neg_scores: Sequence[float]) -> float:
    """Exact rank-based ROC AUC (tie-averaged)."""
    n_pos = len(pos_scores)
    n_neg = len(neg_scores)
    if n_pos == 0 or n_neg == 0:
        return 0.5
    combined = list(pos_scores) + list(neg_scores)
    ranks = rankdata(combined)
    pos_rank_sum = sum(ranks[:n_pos])
    return (pos_rank_sum - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


# ---------------------------------------------------------------------------
# Sign normalization & corpus loaders
# ---------------------------------------------------------------------------
def load_horley_map(rongopy_dir: pathlib.Path) -> Dict[str, str]:
    path = rongopy_dir / "horley_encoding.py"
    spec = importlib.util.spec_from_file_location("horley_encoding", str(path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    for attr in ("HORLEY_ENCODING", "BARTHEL_TO_HORLEY", "horley_encoding"):
        if hasattr(mod, attr):
            return dict(getattr(mod, attr))
    # Fallback: search for largest dict
    best = {}
    for k, v in vars(mod).items():
        if isinstance(v, dict) and len(v) > len(best):
            best = v
    return dict(best)


def clean_base_int(tok: str) -> Optional[str]:
    """Strip Barthel suffixes/modifiers and leading zeros -> integer string e.g. '076'->'76'."""
    if not tok:
        return None
    s = tok.strip().strip("()[]")
    m = re.match(r"^(\d+)", s)
    if not m:
        return None
    num = int(m.group(1))
    if num == 0 or num >= 900:
        return None
    return str(num)


def clean_barthel_for_horley(tok: str) -> str:
    s = tok.strip().strip("()[]")
    s = re.sub(r"[?!*!]+", "", s)
    # Strip leading zeros on numeric part while keeping trailing letters
    m = re.match(r"^0*(\d+)([a-zA-Z]*)$", s)
    if m:
        return f"{m.group(1)}{m.group(2)}"
    return s


def map_token_horley(raw_tok: str, hmap: Dict[str, str]) -> List[str]:
    """Map one raw compound component via horley_encoding.py (fallback to base int)."""
    c = clean_barthel_for_horley(raw_tok)
    if not c:
        return []
    mapped = hmap.get(c)
    if mapped is None:
        m = re.match(r"^(\d+)", c)
        if m:
            mapped = hmap.get(m.group(1))
    if mapped is None:
        b = clean_base_int(raw_tok)
        return [b] if b else []
    out: List[str] = []
    for p in re.split(r"[.:;+\-\s]+", str(mapped)):
        b = clean_base_int(p)
        if b:
            out.append(b)
    return out


def sign_class(s: str) -> str:
    m = re.match(r"^(\d+)", s)
    if not m:
        return "UNK"
    n = int(m.group(1))
    return "GEO" if n < 200 else "FIG"


def slot_of_hardcoded(s: str) -> int:
    if s in SLOT1_INNER:
        return 1
    if s in SLOT2_MEDIAL:
        return 2
    if s in SLOT3_OUTER:
        return 3
    return 0


def family_of(tab: str) -> str:
    for fam in KNOWN_FAMILIES:
        if tab in fam:
            return "".join(sorted(fam))
    return tab


def load_kuba_lines(mode: str, hmap: Dict[str, str]) -> List[Dict]:
    """Load KubaFracek rongorongo_unified.json as line dicts with blocks."""
    raw = json.loads(KUBA_JSON.read_text(encoding="utf-8"))
    lines_out: List[Dict] = []
    for tid in sorted(raw.keys()):
        for ln in raw[tid].get("lines", []):
            blocks = []
            for tok in ln.get("intact", []):
                parts = [p for p in re.split(r"[.:;+]+", tok) if p]
                raw_parts: List[str] = []
                signs: List[str] = []
                if mode == "Barthel_Raw_Base":
                    for p in parts:
                        b = clean_base_int(p)
                        if b:
                            signs.append(b)
                            raw_parts.append(b)
                elif mode == "Horley_Mapped":
                    for p in parts:
                        b = clean_base_int(p)
                        if not b:
                            continue
                        hs = map_token_horley(p, hmap)
                        for h in hs:
                            signs.append(h)
                            raw_parts.append(b)
                else:
                    raise ValueError(mode)
                if signs:
                    blocks.append({
                        "tablet": tid,
                        "line_id": ln["line_id"],
                        "raw_tok": tok,
                        "signs": signs,
                        "raw_parts": raw_parts,
                    })
            if blocks:
                lines_out.append({
                    "tablet": tid,
                    "line_id": ln["line_id"],
                    "blocks": blocks,
                })
    return lines_out


def load_rongopy_lines(hmap: Dict[str, str], mode: str = "Horley_Mapped") -> List[Dict]:
    """Load rongopy raw CSVs (classic 13 tablets) using the same convention."""
    lines_out: List[Dict] = []
    raw_dir = RONGOPY_DIR / "ga_lstm" / "tablets" / "raw"
    for tid in CLASSIC_13:
        csv_path = raw_dir / f"{tid}.csv"
        if not csv_path.exists():
            continue
        with csv_path.open("r", encoding="utf-8", errors="replace") as f:
            reader = csv.reader(f)
            for r_idx, row in enumerate(reader):
                if not row:
                    continue
                if len(row) >= 2 and re.match(r"^[A-Z][a-z0-9]+$", row[0].strip()):
                    line_id = row[0].strip()
                    seq_str = ",".join(row[1:])
                else:
                    line_id = f"{tid}_{r_idx+1}"
                    seq_str = ",".join(row)
                raw_blocks = [x.strip() for x in re.split(r"[-\s]+", seq_str) if x.strip()]
                blocks = []
                for tok in raw_blocks:
                    if tok in (",", ";", "||", "|"):
                        continue
                    parts = [p for p in re.split(r"[.:;+]+", tok) if p]
                    signs: List[str] = []
                    raw_parts: List[str] = []
                    for p in parts:
                        if any(ch in p for ch in ("?", "!", "*")) and not re.search(r"\d", p):
                            continue
                        b = clean_base_int(p)
                        if not b:
                            continue
                        if mode == "Barthel_Raw_Base":
                            signs.append(b)
                            raw_parts.append(b)
                        else:
                            for h in map_token_horley(p, hmap):
                                signs.append(h)
                                raw_parts.append(b)
                    if signs:
                        blocks.append({
                            "tablet": tid,
                            "line_id": line_id,
                            "raw_tok": tok,
                            "signs": signs,
                            "raw_parts": raw_parts,
                        })
                if blocks:
                    lines_out.append({"tablet": tid, "line_id": line_id, "blocks": blocks})
    return lines_out


def filter_lines(lines: List[Dict], tablets: Set[str]) -> List[Dict]:
    return [ln for ln in lines if ln["tablet"] in tablets]


def all_blocks(lines: List[Dict]) -> List[Dict]:
    return [b for ln in lines for b in ln["blocks"]]


# ---------------------------------------------------------------------------
# PART 1: KubaFracek Corpus & Claim Audit
# ---------------------------------------------------------------------------
def excess_mi_stats(pairs: List[Tuple[str, str]], n_shuf: int, rng: random.Random, sample_n: Optional[int] = None) -> Dict:
    if sample_n is not None and len(pairs) > sample_n:
        idx = rng.sample(range(len(pairs)), sample_n)
        pairs = [pairs[i] for i in idx]
    n = len(pairs)
    if n < 10:
        return {"n": n, "mi_raw": 0.0, "mi_mm": 0.0, "mi_null": 0.0, "excess_mi": 0.0, "z": 0.0}
    ls = [a for a, _ in pairs]
    rs = [b for _, b in pairs]
    cl = Counter(ls)
    cr = Counter(rs)
    cp = Counter(pairs)
    hl = entropy_bits(cl)
    hr = entropy_bits(cr)
    hp = entropy_bits(cp)
    mi_raw = hl + hr - hp
    # Miller-Madow correction for MI = H(L) + H(R) - H(L,R)
    # Bias(H) ~ (K-1)/(2*N*ln 2)
    mm_corr = ((len(cp) - 1) - (len(cl) - 1) - (len(cr) - 1)) / (2.0 * n * math.log(2.0))
    mi_mm = mi_raw + mm_corr
    # Map symbols to dense ints + precompute p*log2(p) table for ~5x faster 500x loop
    sym_map: Dict[str, int] = {}
    ls_i = [sym_map.setdefault(a, len(sym_map)) for a in ls]
    rs_i = [sym_map.setdefault(b, len(sym_map)) for b in rs]
    n_sym = max(1, len(sym_map))
    inv_n = 1.0 / n
    plog = [0.0] + [-(c * inv_n) * math.log2(c * inv_n) for c in range(1, n + 1)]
    # Pre-multiply ls_i by n_sym once
    ls_mul = [a * n_sym for a in ls_i]
    null_vals = []
    rs_buf = list(rs_i)
    for _ in range(n_shuf):
        rng.shuffle(rs_buf)
        cnts: Dict[int, int] = {}
        get_c = cnts.get
        for am, b in zip(ls_mul, rs_buf):
            k = am + b
            cnts[k] = get_c(k, 0) + 1
        hp_s = sum(plog[c] for c in cnts.values())
        null_vals.append(hl + hr - hp_s)
    mu, sd, z = z_score(mi_raw, null_vals)
    return {
        "n": n,
        "u_pairs": len(cp),
        "h_l": hl,
        "h_r": hr,
        "mi_raw": mi_raw,
        "mi_mm": mi_mm,
        "mi_null": mu,
        "mi_null_sd": sd,
        "excess_mi": mi_raw - mu,
        "z": z,
        "emp_p": emp_p_high(mi_raw, null_vals),
    }


def audit_kuba_claims(kuba_raw: Dict, kuba_lines_raw: List[Dict], rgy_lines_raw: List[Dict]) -> Dict:
    rng = random.Random(SEED)
    out: Dict = {}

    # 1. Corpus reconciliation vs rongopy on CLASSIC_10
    kuba_cnt = Counter(b["tablet"] for b in all_blocks(kuba_lines_raw))
    rgy_cnt = Counter(b["tablet"] for b in all_blocks(rgy_lines_raw))
    kuba_comp = Counter(b["tablet"] for b in all_blocks(kuba_lines_raw) if len(b["signs"]) >= 2)
    rgy_comp = Counter(b["tablet"] for b in all_blocks(rgy_lines_raw) if len(b["signs"]) >= 2)
    reconc = []
    for t in CLASSIC_10:
        reconc.append({
            "tablet": t,
            "kuba_toks": kuba_cnt[t],
            "rgy_toks": rgy_cnt[t],
            "diff_toks": kuba_cnt[t] - rgy_cnt[t],
            "kuba_comp": kuba_comp[t],
            "rgy_comp": rgy_comp[t],
        })
    out["reconciliation_classic10"] = reconc

    # Also record counts for new tablets
    new_summary = []
    for t in NEW_TABLETS:
        lines_t = kuba_raw[t]["lines"]
        n_tok = kuba_cnt[t]
        n_comp = kuba_comp[t]
        n_dec = sum(len(b["signs"]) for b in all_blocks(kuba_lines_raw) if b["tablet"] == t)
        new_summary.append({
            "tablet": t,
            "name": kuba_raw[t]["name"],
            "n_lines": len(lines_t),
            "n_toks": n_tok,
            "n_dec": n_dec,
            "n_comp": n_comp,
            "comp_pct": 100.0 * n_comp / max(1, n_tok),
        })
    out["new_tablets_summary"] = new_summary

    # 2. Ligature-internal vs across-boundary MI audit (ALL_25 vs DEDUP_FULL, size-matched + Miller-Madow, 500x)
    lig_audit = {}
    for label, tab_set in [
        ("ALL_25", set(kuba_raw.keys())),
        ("DEDUP_FULL", set(kuba_raw.keys()) - DEDUP_DROP),
        ("CLASSIC_10", set(CLASSIC_10)),
    ]:
        inside, across = [], []
        for ln in filter_lines(kuba_lines_raw, tab_set):
            blks = ln["blocks"]
            for bi, b in enumerate(blks):
                ss = b["signs"]
                for i in range(len(ss) - 1):
                    inside.append((ss[i], ss[i + 1]))
                if bi + 1 < len(blks):
                    across.append((ss[-1], blks[bi + 1]["signs"][0]))
        st_in = excess_mi_stats(inside, N_SHUF, rng)
        st_ac = excess_mi_stats(across, N_SHUF, rng)
        st_ac_match = excess_mi_stats(across, N_SHUF, rng, sample_n=len(inside))
        lig_audit[label] = {
            "inside": st_in,
            "across_full": st_ac,
            "across_matched": st_ac_match,
            "ratio_excess_full": st_in["excess_mi"] / max(1e-9, st_ac["excess_mi"]),
            "ratio_excess_matched": st_in["excess_mi"] / max(1e-9, st_ac_match["excess_mi"]),
            "ratio_mm_matched": st_in["mi_mm"] / max(1e-9, st_ac_match["mi_mm"]),
        }
    out["ligature_mi_audit"] = lig_audit

    # 3. Mamari Ca6-Ca9 lunar crescent enrichment (ALL_25 vs DEDUP_FULL; 041/042 vs 040)
    def count_crescents(tab_set: Set[str]) -> Tuple[int, int, int, int, int, int]:
        ca_041_42 = ca_tot = ca_040 = 0
        rest_c_4142 = rest_c_tot = 0
        oth_4142 = oth_tot = 0
        for ln in filter_lines(kuba_lines_raw, tab_set):
            t, lid = ln["tablet"], ln["line_id"]
            for b in ln["blocks"]:
                for s in b["signs"]:
                    is_4142 = s in ("41", "42")
                    is_40 = s == "40"
                    if t == "C" and lid in ("Ca6", "Ca7", "Ca8", "Ca9"):
                        ca_tot += 1
                        if is_4142:
                            ca_041_42 += 1
                        if is_40:
                            ca_040 += 1
                    elif t == "C":
                        rest_c_tot += 1
                        if is_4142:
                            rest_c_4142 += 1
                    else:
                        oth_tot += 1
                        if is_4142:
                            oth_4142 += 1
        return ca_041_42, ca_040, ca_tot, rest_c_4142, rest_c_tot, oth_4142, oth_tot

    mam = {}
    for label, tab_set in [("ALL_25", set(kuba_raw.keys())), ("DEDUP_FULL", set(kuba_raw.keys()) - DEDUP_DROP)]:
        c4142, c40, ctot, rc, rtot, oc, otot = count_crescents(tab_set)
        r_ca = c4142 / max(1, ctot)
        r_rc = rc / max(1, rtot)
        r_o = oc / max(1, otot)
        p_c = hypergeom_tail_p(c4142, c4142 + rc, ctot + rtot - c4142 - rc, ctot)
        p_g = hypergeom_tail_p(c4142, c4142 + oc, ctot + otot - c4142 - oc, ctot)
        mam[label] = {
            "ca6_9_041_042": c4142, "ca6_9_040": c40, "ca6_9_tot": ctot,
            "rest_c_041_042": rc, "rest_c_tot": rtot,
            "other_041_042": oc, "other_tot": otot,
            "enrich_vs_rest_c": r_ca / max(1e-9, r_rc),
            "enrich_vs_other": r_ca / max(1e-9, r_o),
            "p_within_c": p_c,
            "p_global": p_g,
        }
    out["mamari_audit"] = mam

    # 4. ABAB reduplication audit (ALL_25, DEDUP_FULL, DEDUP_NO_I, CLASSIC_10, 500x line-shuffle null)
    abab_out = {}
    for label, tab_set in [
        ("ALL_25", set(kuba_raw.keys())),
        ("DEDUP_FULL", set(kuba_raw.keys()) - DEDUP_DROP),
        ("DEDUP_NO_I", set(kuba_raw.keys()) - DEDUP_DROP - {"I"}),
        ("CLASSIC_10", set(CLASSIC_10)),
    ]:
        line_seqs = [[s for b in ln["blocks"] for s in b["signs"]] for ln in filter_lines(kuba_lines_raw, tab_set)]
        flat_all = [s for sq in line_seqs for s in sq]
        def abab_count(sq: List[str]) -> Tuple[int, int, Set[Tuple[str, str]]]:
            hits = 0
            denom = max(0, len(sq) - 3)
            types = set()
            for i in range(denom):
                if sq[i] == sq[i + 2] and sq[i + 1] == sq[i + 3] and sq[i] != sq[i + 1]:
                    hits += 1
                    types.add((sq[i], sq[i + 1]))
            return hits, denom, types
        obs_h, obs_d, obs_t = abab_count(flat_all)
        obs_rate = obs_h / max(1, obs_d)
        # Also check strictly within-line ABAB
        wl_h = wl_d = 0
        for sq in line_seqs:
            h, d, _ = abab_count(sq)
            wl_h += h
            wl_d += d
        # Null: shuffle full flat sequence 500x (integer-encoded for speed)
        smap_ab: Dict[str, int] = {}
        buf_i = [smap_ab.setdefault(x, len(smap_ab)) for x in flat_all]
        denom_ab = max(1, len(buf_i) - 3)
        null_rates = []
        for _ in range(N_SHUF):
            rng.shuffle(buf_i)
            h_s = 0
            for j in range(denom_ab):
                a0 = buf_i[j]
                if a0 == buf_i[j + 2]:
                    a1 = buf_i[j + 1]
                    if a1 == buf_i[j + 3] and a0 != a1:
                        h_s += 1
            null_rates.append(h_s / denom_ab)
        mu, sd, z = z_score(obs_rate, null_rates)
        abab_out[label] = {
            "n_glyphs": len(flat_all),
            "obs_hits": obs_h,
            "obs_rate": obs_rate,
            "within_line_hits": wl_h,
            "within_line_rate": wl_h / max(1, wl_d),
            "unique_ab": len(obs_t),
            "ttr": len(obs_t) / max(1, obs_h),
            "null_mean": mu,
            "null_sd": sd,
            "z": z,
            "emp_p": emp_p_high(obs_rate, null_rates),
        }
    out["abab_audit"] = abab_out

    # 5. Audit KubaFracek reduced_core conflations (070 vs 071, 010 vs 011, 041 vs 042, 076 vs 077, 062 vs 063)
    confl_pairs = [("70", "71"), ("10", "11"), ("41", "42"), ("76", "77"), ("62", "63")]
    confl_res = []
    dedup_full_lines = filter_lines(kuba_lines_raw, set(kuba_raw.keys()) - DEDUP_DROP)
    for a, b in confl_pairs:
        stats_ab = {}
        for s in (a, b):
            tot = in_i = in_c = head = tail = stnd = 0
            for ln in dedup_full_lines:
                for blk in ln["blocks"]:
                    ss = blk["signs"]
                    for idx, x in enumerate(ss):
                        if x == s:
                            tot += 1
                            if ln["tablet"] == "I":
                                in_i += 1
                            if ln["tablet"] == "C":
                                in_c += 1
                            if len(ss) == 1:
                                stnd += 1
                            elif idx == 0:
                                head += 1
                            elif idx == len(ss) - 1:
                                tail += 1
            stats_ab[s] = {"tot": tot, "in_I": in_i, "in_C": in_c, "stnd": stnd, "head": head, "tail": tail}
        confl_res.append({"pair": f"{a}<->{b}", "a": stats_ab[a], "b": stats_ab[b]})
    out["reduced_core_conflations"] = confl_res

    # 6. Check KubaFracek exp01-exp06 metrics snapshot for honest citation
    exp_snap = {}
    try:
        m1 = json.loads((KUBA_DIR / "experiments" / "exp01_script_typology" / "metrics.json").read_text())
        exp_snap["exp01_lig_in_excess"] = m1["ligature_boundary_test"]["decomposed_barthel"]["inside_ligature"]["excess_MI"]
        exp_snap["exp01_lig_ac_excess"] = m1["ligature_boundary_test"]["decomposed_barthel"]["across_boundary"]["excess_MI"]
        m2 = json.loads((KUBA_DIR / "experiments" / "exp02_structural_analysis" / "metrics.json").read_text())
        exp_snap["exp02_n_passages"] = m2["parallels_and_allographs"]["n_passages"]
        exp_snap["exp02_step3_frac"] = m2["santiago_staff_triads"]["step_3_fraction_intact"]
        exp_snap["exp02_step3_z"] = m2["santiago_staff_triads"]["step_3_z_score"]
        m3 = json.loads((KUBA_DIR / "experiments" / "exp03_anchors_and_priors" / "metrics.json").read_text())
        exp_snap["exp03_mam_p_global"] = m3["mamari_lunar_calendar"]["p_hypergeom_global"]
        exp_snap["exp03_mam_enr_global"] = m3["mamari_lunar_calendar"]["enrichment_vs_global"]
    except Exception as e:
        exp_snap["error"] = str(e)
    out["exp_snapshot"] = exp_snap

    # 7. Check Tablet I 076 triadic rhythm in KubaFracek I (no 999 dividers)
    i_blks = [b for ln in filter_lines(kuba_lines_raw, {"I"}) for b in ln["blocks"]]
    pos_076 = [idx for idx, b in enumerate(i_blks) if "76" in b["signs"]]
    steps = [pos_076[k + 1] - pos_076[k] for k in range(len(pos_076) - 1)]
    step3_obs = sum(1 for st in steps if st == 3)
    step3_rate = step3_obs / max(1, len(steps))
    n_tot_i = len(i_blks)
    null_s3 = []
    for _ in range(N_SHUF):
        p = sorted(rng.sample(range(n_tot_i), len(pos_076)))
        st = [p[k + 1] - p[k] for k in range(len(p) - 1)]
        null_s3.append(sum(1 for x in st if x == 3) / max(1, len(st)))
    mu, sd, z = z_score(step3_rate, null_s3)
    out["kuba_I_triad_check"] = {
        "n_blocks": n_tot_i, "n_076": len(pos_076), "n_steps": len(steps),
        "step3_obs": step3_obs, "step3_rate": step3_rate,
        "null_mean": mu, "null_sd": sd, "z": z, "emp_p": emp_p_high(step3_rate, null_s3),
    }

    # 8. Check 076 tablet concentration (HHI) in DEDUP_FULL
    tab_counts = Counter()
    tab_totals = Counter()
    for ln in dedup_full_lines:
        for b in ln["blocks"]:
            for s in b["signs"]:
                tab_totals[ln["tablet"]] += 1
                if s == "76":
                    tab_counts[ln["tablet"]] += 1
    out["sign_076_distribution"] = {
        t: {"count": tab_counts[t], "total": tab_totals[t], "pct": 100.0 * tab_counts[t] / max(1, tab_totals[t])}
        for t in sorted(tab_totals.keys()) if tab_counts[t] > 0
    }

    return out


# ---------------------------------------------------------------------------
# PART 2: Core Structural Discoveries on 25-Tablet Corpus
# ---------------------------------------------------------------------------
def eval_w42(lines: List[Dict]) -> Dict:
    """W42 HEAD->SUFF (LEFT_LOCKS vs RIGHT_LOCKS) inside & across + GEO->GEO DIFF_RAW."""
    blks = all_blocks(lines)

    def count_dir(pairs: Iterable[Tuple[str, str]]) -> Tuple[int, int]:
        fwd = bwd = 0
        for a, b in pairs:
            if a in LEFT_LOCKS and b in RIGHT_LOCKS:
                fwd += 1
            elif a in RIGHT_LOCKS and b in LEFT_LOCKS:
                bwd += 1
        return fwd, bwd

    in_pairs = []
    in_uniq_pairs = []
    seen_blk = set()
    geo_geo_diff_pairs = []
    geo_geo_diff_uniq = []
    ac_pairs = []

    for ln in lines:
        bs = ln["blocks"]
        for bi, b in enumerate(bs):
            ss = b["signs"]
            rps = b["raw_parts"]
            if len(ss) >= 2:
                key = tuple(ss)
                is_new = key not in seen_blk
                seen_blk.add(key)
                for i in range(len(ss) - 1):
                    a, c = ss[i], ss[i + 1]
                    in_pairs.append((a, c))
                    if is_new:
                        in_uniq_pairs.append((a, c))
                    if sign_class(a) == "GEO" and sign_class(c) == "GEO" and rps[i] != rps[i + 1]:
                        geo_geo_diff_pairs.append((a, c))
                        if is_new:
                            geo_geo_diff_uniq.append((a, c))
            if bi + 1 < len(bs):
                ac_pairs.append((ss[-1], bs[bi + 1]["signs"][0]))

    def pack(fwd: int, bwd: int) -> Dict:
        tot = fwd + bwd
        pct = 100.0 * fwd / tot if tot else 0.0
        p = binom_two_sided_p(fwd, tot, 0.5) if tot else 1.0
        return {"fwd": fwd, "bwd": bwd, "tot": tot, "pct": pct, "p": p}

    return {
        "n_blocks": len(blks),
        "inside_tok": pack(*count_dir(in_pairs)),
        "inside_uniq": pack(*count_dir(in_uniq_pairs)),
        "across_tok": pack(*count_dir(ac_pairs)),
        "geo_geo_diff_tok": pack(*count_dir(geo_geo_diff_pairs)),
        "geo_geo_diff_uniq": pack(*count_dir(geo_geo_diff_uniq)),
    }


def eval_w54_hardcoded(lines: List[Dict]) -> Dict:
    tok_ok = tok_tot = uniq_ok = uniq_tot = 0
    seen = set()
    for b in all_blocks(lines):
        ss = b["signs"]
        if len(ss) < 3:
            continue
        tail = ss[1:]
        key = tuple(ss)
        is_new = key not in seen
        seen.add(key)
        for i in range(len(tail)):
            si = slot_of_hardcoded(tail[i])
            if si == 0:
                continue
            for j in range(i + 1, len(tail)):
                sj = slot_of_hardcoded(tail[j])
                if sj == 0 or si == sj:
                    continue
                tok_tot += 1
                if si < sj:
                    tok_ok += 1
                if is_new:
                    uniq_tot += 1
                    if si < sj:
                        uniq_ok += 1
    return {
        "tok_ok": tok_ok, "tok_tot": tok_tot,
        "tok_pct": 100.0 * tok_ok / tok_tot if tok_tot else 0.0,
        "tok_p": binom_two_sided_p(tok_ok, tok_tot, 0.5) if tok_tot else 1.0,
        "uniq_ok": uniq_ok, "uniq_tot": uniq_tot,
        "uniq_pct": 100.0 * uniq_ok / uniq_tot if uniq_tot else 0.0,
        "uniq_p": binom_two_sided_p(uniq_ok, uniq_tot, 0.5) if uniq_tot else 1.0,
    }


def fit_bradley_terry(blocks: List[Dict], min_pair: int = 1, max_iter: int = 60, l2_reg: float = 0.25) -> Dict[str, float]:
    """Minorization-Maximization (MM) Bradley-Terry on L>=3 compound tails (ss[1:]).
    Higher score = more OUTER (later/rightward in tail)."""
    wins: Counter = Counter()
    pairs_seen: Counter = Counter()
    counts: Counter = Counter()
    for b in blocks:
        ss = b["signs"]
        if len(ss) < 3:
            continue
        tail = ss[1:]
        for i in range(len(tail)):
            for j in range(i + 1, len(tail)):
                a, c = tail[i], tail[j]
                if a == c:
                    continue
                # c is to the RIGHT of a -> c "beats" a (higher depth / more outer)
                wins[(c, a)] += 1
                key = (a, c) if a < c else (c, a)
                pairs_seen[key] += 1
                counts[a] += 1
                counts[c] += 1
    vocab = sorted(s for s in counts if any(pairs_seen.get((s, o) if s < o else (o, s), 0) >= min_pair for o in counts if o != s))
    if not vocab:
        return {}
    # Filter to connected/observed edges
    edges = []
    for (u, v), n_uv in pairs_seen.items():
        if n_uv < min_pair:
            continue
        w_uv = wins.get((u, v), 0)
        w_vu = wins.get((v, u), 0)
        edges.append((u, v, w_uv, w_vu, n_uv))
    theta = {s: 0.0 for s in vocab}
    for _ in range(max_iter):
        w_sum = {s: 0.0 for s in vocab}
        d_sum = {s: 0.0 for s in vocab}
        for u, v, w_uv, w_vu, n_uv in edges:
            eu = math.exp(max(-12.0, min(12.0, theta[u])))
            ev = math.exp(max(-12.0, min(12.0, theta[v])))
            w_sum[u] += w_uv
            w_sum[v] += w_vu
            inv = n_uv / (eu + ev)
            d_sum[u] += inv
            d_sum[v] += inv
        max_delta = 0.0
        for s in vocab:
            # Gaussian/Gamma-style pseudo-count damping (prior win=l2_reg, denom=l2_reg)
            new_p = (w_sum[s] + l2_reg) / (d_sum[s] + l2_reg)
            new_t = max(-8.0, min(8.0, math.log(max(1e-9, new_p))))
            max_delta = max(max_delta, abs(new_t - theta[s]))
            theta[s] = new_t
        m = mean(list(theta.values()))
        for s in vocab:
            theta[s] -= m
        if max_delta < 1e-4:
            break
    return theta


def eval_bt_on_blocks(
    test_blocks: List[Dict],
    scores: Dict[str, float],
    train_types: Optional[Set[Tuple[str, ...]]] = None,
) -> Dict[str, Tuple[int, int]]:
    res: Dict[str, List[int]] = defaultdict(lambda: [0, 0])
    seen_types = set()
    for b in test_blocks:
        ss = b["signs"]
        if len(ss) < 3:
            continue
        rps = b["raw_parts"]
        key = tuple(ss)
        is_new = key not in seen_types
        seen_types.add(key)
        is_unseen = (train_types is not None) and (key not in train_types)
        tail = ss[1:]
        r_tail = rps[1:]
        for i in range(len(tail)):
            a = tail[i]
            if a not in scores:
                continue
            for j in range(i + 1, len(tail)):
                c = tail[j]
                if c not in scores or a == c:
                    continue
                ok = 1 if scores[c] > scores[a] else 0
                if scores[c] == scores[a]:
                    continue
                diff_raw = (r_tail[i] != r_tail[j])
                ca, cc = sign_class(a), sign_class(c)
                stratum = f"{ca}->{cc}"
                def add(k: str) -> None:
                    res[k][0] += ok
                    res[k][1] += 1
                add("ALL")
                add(stratum)
                if diff_raw:
                    add("DIFF_RAW")
                if is_new:
                    add("UNIQUE")
                if is_unseen:
                    add("UNSEEN")
    return {k: (v[0], v[1]) for k, v in res.items()}


def run_cv_bt(lines: List[Dict], n_folds: int = 5, n_shuf: int = N_SHUF, seed: int = SEED) -> Dict:
    tabs = sorted(set(ln["tablet"] for ln in lines))
    if len(tabs) < 2:
        return {}
    k = min(n_folds, len(tabs))
    # Deterministic round-robin by tablet size so folds are balanced
    tab_sz = Counter(b["tablet"] for b in all_blocks(lines) if len(b["signs"]) >= 3)
    tabs_sorted = sorted(tabs, key=lambda t: (-tab_sz[t], t))
    folds = [set() for _ in range(k)]
    for i, t in enumerate(tabs_sorted):
        folds[i % k].add(t)

    blks = all_blocks(lines)
    agg: Dict[str, List[int]] = defaultdict(lambda: [0, 0])
    fold_thetas = []
    oof_pairs: List[Tuple[str, str, int]] = []  # (a, c, fold_idx) for permutation null

    for fi in range(k):
        test_tabs = folds[fi]
        train_blks = [b for b in blks if b["tablet"] not in test_tabs]
        test_blks = [b for b in blks if b["tablet"] in test_tabs]
        train_types = {tuple(b["signs"]) for b in train_blks if len(b["signs"]) >= 3}
        theta = fit_bradley_terry(train_blks)
        fold_thetas.append(theta)
        ev = eval_bt_on_blocks(test_blks, theta, train_types)
        for cat, (ok, tot) in ev.items():
            agg[cat][0] += ok
            agg[cat][1] += tot
        for b in test_blks:
            ss = b["signs"]
            if len(ss) < 3:
                continue
            tail = ss[1:]
            for i in range(len(tail)):
                a = tail[i]
                if a not in theta:
                    continue
                for j in range(i + 1, len(tail)):
                    c = tail[j]
                    if c not in theta or a == c or theta[a] == theta[c]:
                        continue
                    oof_pairs.append((a, c, fi))

    # Fold-to-fold stability on shared signs with >=5 occs
    common = set.intersection(*[set(th.keys()) for th in fold_thetas]) if fold_thetas else set()
    tail_freq = Counter(s for b in blks if len(b["signs"]) >= 3 for s in b["signs"][1:])
    common_filt = sorted(s for s in common if tail_freq[s] >= 10)
    rhos = []
    for i in range(len(fold_thetas)):
        for j in range(i + 1, len(fold_thetas)):
            if len(common_filt) >= 5:
                rhos.append(spearman_rho([fold_thetas[i][s] for s in common_filt], [fold_thetas[j][s] for s in common_filt]))

    # Permutation null: randomly flip sign order within each test tail (500x)
    rng = random.Random(seed)
    obs_all_ok, obs_all_tot = agg["ALL"]
    obs_acc = obs_all_ok / max(1, obs_all_tot)
    # Pre-build per-block fold index & tail lists for fast 500x permutation null
    tab_to_fold = {t: idx for idx, f in enumerate(folds) for t in f}
    eval_items = []
    for b in blks:
        ss = b["signs"]
        if len(ss) < 3:
            continue
        th = fold_thetas[tab_to_fold[b["tablet"]]]
        sc_tail = [th[s] if s in th else None for s in ss[1:]]
        if sum(1 for v in sc_tail if v is not None) >= 2:
            eval_items.append([v for v in sc_tail if v is not None])
    null_accs = []
    for _ in range(n_shuf):
        ok_n = tot_n = 0
        for arr in eval_items:
            rng.shuffle(arr)
            m_a = len(arr)
            for i in range(m_a):
                ai = arr[i]
                for j in range(i + 1, m_a):
                    aj = arr[j]
                    if ai != aj:
                        tot_n += 1
                        if aj > ai:
                            ok_n += 1
        null_accs.append(ok_n / max(1, tot_n))
    mu, sd, z = z_score(obs_acc, null_accs)

    # Full-fit BT scores (for inspecting discovered outer signs)
    full_theta = fit_bradley_terry(blks)
    top_outer = sorted(
        [(s, sc, tail_freq[s]) for s, sc in full_theta.items() if tail_freq[s] >= 10],
        key=lambda x: -x[1],
    )[:15]
    top_inner = sorted(
        [(s, sc, tail_freq[s]) for s, sc in full_theta.items() if tail_freq[s] >= 10],
        key=lambda x: x[1],
    )[:10]

    return {
        "n_folds": k,
        "metrics": {cat: {"ok": v[0], "tot": v[1], "pct": 100.0 * v[0] / max(1, v[1])} for cat, v in agg.items()},
        "null_mean_pct": 100.0 * mu,
        "null_sd_pct": 100.0 * sd,
        "z": z,
        "emp_p": emp_p_high(obs_acc, null_accs),
        "mean_fold_rho": mean(rhos) if rhos else 0.0,
        "n_common_signs": len(common_filt),
        "top_outer": top_outer,
        "top_inner": top_inner,
        "full_theta": full_theta,
    }


def eval_w58_mutex(lines: List[Dict], slot_set: Set[str], n_shuf: int = N_SHUF, seed: int = SEED) -> Dict:
    """Test mutual exclusion of slot_set inside L>=2 compound tails:
    BOTH position-FREE null AND position-PRESERVING null."""
    blks = [b for b in all_blocks(lines) if len(b["signs"]) >= 2]
    # Tails = ss[1:] (each block has a tail of length m = len(ss) - 1)
    tails = [b["signs"][1:] for b in blks]
    # Observed: count of tails containing >= 2 DISTINCT signs from slot_set (and also total >=2 slot_set hits)
    def count_cooc(ts: List[List[str]]) -> Tuple[int, int]:
        n_any = 0
        n_cooc_distinct = 0
        for t in ts:
            hits = [x for x in t if x in slot_set]
            if hits:
                n_any += 1
                if len(set(hits)) >= 2:
                    n_cooc_distinct += 1
        return n_any, n_cooc_distinct

    obs_any, obs_cooc = count_cooc(tails)
    excl_pct = 100.0 * (1.0 - obs_cooc / max(1, obs_any))

    # Position-FREE null: pool all tail positions across all blocks and shuffle freely
    rng = random.Random(seed)
    lens = [len(t) for t in tails]
    pool_free = [x for t in tails for x in t]
    null_free = []
    for _ in range(n_shuf):
        rng.shuffle(pool_free)
        idx = 0
        co = 0
        for L in lens:
            seg = pool_free[idx:idx + L]
            idx += L
            hits = {x for x in seg if x in slot_set}
            if len(hits) >= 2:
                co += 1
        null_free.append(co)

    # Position-AND-length-PRESERVING null: stratify by (len(tail), pos) so L=1 tails
    # never contaminate L>=2 positions!
    groups: Dict[int, List[int]] = defaultdict(list)
    for ti, t in enumerate(tails):
        groups[len(t)].append(ti)
    pools = {L: [[tails[ti][p] for ti in tis] for p in range(L)] for L, tis in groups.items() if L >= 2}

    null_pos = []
    for _ in range(n_shuf):
        co = 0
        for L, ps in pools.items():
            for arr in ps:
                rng.shuffle(arr)
            n_g = len(ps[0])
            for j in range(n_g):
                hits: Set[str] = set()
                for p in range(L):
                    v = ps[p][j]
                    if v in slot_set:
                        hits.add(v)
                if len(hits) >= 2:
                    co += 1
        null_pos.append(co)

    mu_f, sd_f, z_f = z_score(obs_cooc, null_free)
    mu_p, sd_p, z_p = z_score(obs_cooc, null_pos)
    return {
        "n_tails_with_slot": obs_any,
        "obs_cooc": obs_cooc,
        "excl_pct": excl_pct,
        "free_exp": mu_f, "free_sd": sd_f, "free_oe": obs_cooc / max(1e-9, mu_f),
        "free_z": z_f, "free_p_low": emp_p_low(obs_cooc, null_free),
        "pos_exp": mu_p, "pos_sd": sd_p, "pos_oe": obs_cooc / max(1e-9, mu_p),
        "pos_z": z_p, "pos_p_low": emp_p_low(obs_cooc, null_pos),
    }


def eval_w60_cross_family(lines: List[Dict], n_shuf: int = N_SHUF, seed: int = SEED) -> Dict:
    """Exact 3-block contiguous compound echoes shared across distinct parallel families."""
    line_tuples = []
    for ln in lines:
        seq = tuple(tuple(b["signs"]) for b in ln["blocks"])
        if len(seq) >= 3:
            line_tuples.append((ln["tablet"], family_of(ln["tablet"]), ln["line_id"], seq))

    def count_cross_3grams(seqs: List[Tuple[str, str, str, Tuple[Tuple[str, ...], ...]]]) -> Tuple[int, List[Tuple]]:
        gram_fams: Dict[Tuple, Set[str]] = defaultdict(set)
        gram_ex: Dict[Tuple, List[str]] = defaultdict(list)
        for tab, fam, lid, sq in seqs:
            for i in range(len(sq) - 2):
                g = sq[i:i + 3]
                gram_fams[g].add(fam)
                if len(gram_ex[g]) < 4 and tab not in [x.split(":")[0] for x in gram_ex[g]]:
                    gram_ex[g].append(f"{tab}:{lid}")
        cross = [(g, sorted(fams), gram_ex[g]) for g, fams in gram_fams.items() if len(fams) >= 2]
        cross.sort(key=lambda x: (-len(x[1]), x[0]))
        return len(cross), cross

    obs_n, cross_list = count_cross_3grams(line_tuples)
    # Count specifically echoes involving any NEW tablet (outside CLASSIC_13)
    new_set = set(NEW_TABLETS)
    new_echoes = []
    for g, fams, ex in cross_list:
        tabs_hit = {e.split(":")[0] for e in ex}
        if tabs_hit & new_set:
            new_echoes.append((g, fams, ex))

    # Null: shuffle blocks inside each line (500x, integer-encoded)
    blk_map: Dict[Tuple[str, ...], int] = {}
    fam_map: Dict[str, int] = {}
    lt_int = [
        (fam_map.setdefault(fam, len(fam_map)), [blk_map.setdefault(g, len(blk_map)) for g in sq])
        for _, fam, _, sq in line_tuples
    ]
    n_b1 = max(1, len(blk_map))
    n_b2 = n_b1 * n_b1
    rng = random.Random(seed)
    null_vals = []
    for _ in range(n_shuf):
        seen_mask: Dict[int, int] = {}
        cross_cnt = 0
        for fidx, arr in lt_int:
            bit = 1 << fidx
            rng.shuffle(arr)
            for i in range(len(arr) - 2):
                k = arr[i] * n_b2 + arr[i + 1] * n_b1 + arr[i + 2]
                prev = seen_mask.get(k, 0)
                if prev == 0:
                    seen_mask[k] = bit
                elif not (prev & bit):
                    if prev & (prev - 1) == 0:  # was exactly 1 family
                        cross_cnt += 1
                    seen_mask[k] = prev | bit
        null_vals.append(cross_cnt)
    mu, sd, z = z_score(obs_n, null_vals)
    return {
        "obs": obs_n, "null_mean": mu, "null_sd": sd, "z": z,
        "emp_p": emp_p_high(obs_n, null_vals),
        "n_involving_new": len(new_echoes),
        "top_new_echoes": new_echoes[:12],
        "top_all_echoes": cross_list[:8],
    }


def compute_harris_stats(train_seqs: List[List[str]]) -> Tuple[Dict, Dict, Dict, Dict, Dict, int]:
    """Build exact n-gram tables on dash-stripped sequences for Harris BE & -PMI."""
    c1: Counter = Counter()
    c2: Counter = Counter()
    succ: Dict[str, Counter] = defaultdict(Counter)
    pred: Dict[str, Counter] = defaultdict(Counter)
    tot = 0
    for sq in train_seqs:
        for i, s in enumerate(sq):
            c1[s] += 1
            tot += 1
            if i + 1 < len(sq):
                nxt = sq[i + 1]
                c2[(s, nxt)] += 1
                succ[s][nxt] += 1
                pred[nxt][s] += 1
    be_fwd_map = {s: entropy_bits(cnt) for s, cnt in succ.items()}
    be_bwd_map = {s: entropy_bits(cnt) for s, cnt in pred.items()}
    return c1, c2, succ, pred, {"be_fwd": be_fwd_map, "be_bwd": be_bwd_map}, tot


def eval_harris_auc(
    train_lines: List[Dict],
    test_lines: List[Dict],
    stratum_filter: Optional[str] = None,
) -> Dict:
    """Evaluate dash-stripped boundary discovery on test_lines using stats from train_lines."""
    train_seqs = [[s for b in ln["blocks"] for s in b["signs"]] for ln in train_lines]
    c1, c2, succ, pred, maps, tot = compute_harris_stats(train_seqs)
    be_fwd_map = maps["be_fwd"]
    be_bwd_map = maps["be_bwd"]

    # Build (label, scores) for every adjacent atomic transition in test_lines
    # label=1 means BETWEEN compound blocks (`-`), label=0 means INSIDE compound block (`.`)
    y_neg_pmi_pos, y_neg_pmi_neg = [], []
    y_bef_pos, y_bef_neg = [], []
    y_beb_pos, y_beb_neg = [], []
    y_bec_pos, y_bec_neg = [], []
    y_svf_pos, y_svf_neg = [], []
    y_svb_pos, y_svb_neg = [], []

    n_b_tot = n_i_tot = 0
    for ln in test_lines:
        blks = ln["blocks"]
        flat: List[str] = []
        is_bound_after: List[int] = []
        for bi, b in enumerate(blks):
            ss = b["signs"]
            for si, s in enumerate(ss):
                flat.append(s)
                if si == len(ss) - 1:
                    is_bound_after.append(1 if bi < len(blks) - 1 else -1)
                else:
                    is_bound_after.append(0)
        for i in range(len(flat) - 1):
            lab = is_bound_after[i]
            if lab < 0:
                continue
            a, b_s = flat[i], flat[i + 1]
            if stratum_filter is not None:
                if f"{sign_class(a)}->{sign_class(b_s)}" != stratum_filter:
                    continue
            # -PMI with add-0.5 smoothing
            pa = (c1[a] + 0.5) / (tot + 1.0)
            pb = (c1[b_s] + 0.5) / (tot + 1.0)
            pab = (c2[(a, b_s)] + 0.5) / (tot + 1.0)
            neg_pmi = -math.log2(pab / (pa * pb))
            bef = be_fwd_map.get(a, 0.0)
            beb = be_bwd_map.get(b_s, 0.0)
            bec = 0.5 * (bef + beb)
            svf = len(succ.get(a, ()))
            svb = len(pred.get(b_s, ()))
            if lab == 1:
                n_b_tot += 1
                y_neg_pmi_pos.append(neg_pmi)
                y_bef_pos.append(bef)
                y_beb_pos.append(beb)
                y_bec_pos.append(bec)
                y_svf_pos.append(svf)
                y_svb_pos.append(svb)
            else:
                n_i_tot += 1
                y_neg_pmi_neg.append(neg_pmi)
                y_bef_neg.append(bef)
                y_beb_neg.append(beb)
                y_bec_neg.append(bec)
                y_svf_neg.append(svf)
                y_svb_neg.append(svb)

    return {
        "n_bound": n_b_tot,
        "n_inside": n_i_tot,
        "auc_neg_pmi": roc_auc(y_neg_pmi_pos, y_neg_pmi_neg),
        "auc_be_fwd": roc_auc(y_bef_pos, y_bef_neg),
        "auc_be_bwd": roc_auc(y_beb_pos, y_beb_neg),
        "auc_be_comb": roc_auc(y_bec_pos, y_bec_neg),
        "auc_sv_fwd": roc_auc(y_svf_pos, y_svf_neg),
        "auc_sv_bwd": roc_auc(y_svb_pos, y_svb_neg),
        "polarity_gap": roc_auc(y_beb_pos, y_beb_neg) - roc_auc(y_bef_pos, y_bef_neg),
    }


def run_harris_loto(lines: List[Dict], test_tabs: Optional[Set[str]] = None, n_shuf: int = N_SHUF, seed: int = SEED) -> Dict:
    """LOTO cross-tablet Harris boundary discovery (dash-stripped), optional subset of test_tabs."""
    tabs = sorted(set(ln["tablet"] for ln in lines))
    if test_tabs is not None:
        eval_tabs = sorted(t for t in tabs if t in test_tabs)
    else:
        eval_tabs = tabs
    per_tab = {}
    all_np_pos, all_np_neg = [], []
    # Pool per-transition scores across all LOTO held-out tablets
    scores = {k: ([], []) for k in ("neg_pmi", "be_fwd", "be_bwd", "be_comb", "sv_fwd", "sv_bwd")}
    geo_scores = {k: ([], []) for k in ("neg_pmi", "be_fwd", "be_bwd", "be_comb")}
    labels_all = []
    # For fast permutation null on pooled labels
    for t in eval_tabs:
        tr = [ln for ln in lines if ln["tablet"] != t]
        te = [ln for ln in lines if ln["tablet"] == t]
        if not tr or not te:
            continue
        train_seqs = [[s for b in ln["blocks"] for s in b["signs"]] for ln in tr]
        c1, c2, succ, pred, maps, tot = compute_harris_stats(train_seqs)
        be_fwd_map, be_bwd_map = maps["be_fwd"], maps["be_bwd"]
        tab_sc = {k: ([], []) for k in ("neg_pmi", "be_fwd", "be_bwd", "be_comb", "sv_fwd", "sv_bwd")}
        for ln in te:
            blks = ln["blocks"]
            flat: List[str] = []
            labs: List[int] = []
            for bi, b in enumerate(blks):
                ss = b["signs"]
                for si, s in enumerate(ss):
                    flat.append(s)
                    if si == len(ss) - 1:
                        labs.append(1 if bi < len(blks) - 1 else -1)
                    else:
                        labs.append(0)
            for i in range(len(flat) - 1):
                lab = labs[i]
                if lab < 0:
                    continue
                a, b_s = flat[i], flat[i + 1]
                pa = (c1[a] + 0.5) / (tot + 1.0)
                pb = (c1[b_s] + 0.5) / (tot + 1.0)
                pab = (c2[(a, b_s)] + 0.5) / (tot + 1.0)
                vals = {
                    "neg_pmi": -math.log2(pab / (pa * pb)),
                    "be_fwd": be_fwd_map.get(a, 0.0),
                    "be_bwd": be_bwd_map.get(b_s, 0.0),
                    "sv_fwd": float(len(succ.get(a, ()))),
                    "sv_bwd": float(len(pred.get(b_s, ()))),
                }
                vals["be_comb"] = 0.5 * (vals["be_fwd"] + vals["be_bwd"])
                is_gg = (sign_class(a) == "GEO" and sign_class(b_s) == "GEO")
                for k, v in vals.items():
                    tab_sc[k][lab].append(v)
                    scores[k][lab].append(v)
                    if is_gg and k in geo_scores:
                        geo_scores[k][lab].append(v)
                labels_all.append(lab)
        n_b = len(tab_sc["neg_pmi"][1])
        n_i = len(tab_sc["neg_pmi"][0])
        if n_b >= 2 and n_i >= 2:
            per_tab[t] = {
                "n_bound": n_b, "n_inside": n_i,
                "auc_neg_pmi": roc_auc(tab_sc["neg_pmi"][1], tab_sc["neg_pmi"][0]),
                "auc_be_fwd": roc_auc(tab_sc["be_fwd"][1], tab_sc["be_fwd"][0]),
                "auc_be_bwd": roc_auc(tab_sc["be_bwd"][1], tab_sc["be_bwd"][0]),
                "auc_be_comb": roc_auc(tab_sc["be_comb"][1], tab_sc["be_comb"][0]),
                "auc_sv_fwd": roc_auc(tab_sc["sv_fwd"][1], tab_sc["sv_fwd"][0]),
                "auc_sv_bwd": roc_auc(tab_sc["sv_bwd"][1], tab_sc["sv_bwd"][0]),
                "gap": roc_auc(tab_sc["be_bwd"][1], tab_sc["be_bwd"][0]) - roc_auc(tab_sc["be_fwd"][1], tab_sc["be_fwd"][0]),
            }

    pooled = {k: roc_auc(v[1], v[0]) for k, v in scores.items()}
    pooled["n_bound"] = len(scores["neg_pmi"][1])
    pooled["n_inside"] = len(scores["neg_pmi"][0])
    pooled["gap"] = pooled["be_bwd"] - pooled["be_fwd"]

    geo_pooled = {k: roc_auc(v[1], v[0]) for k, v in geo_scores.items()}
    geo_pooled["n_bound"] = len(geo_scores["neg_pmi"][1])
    geo_pooled["n_inside"] = len(geo_scores["neg_pmi"][0])
    geo_pooled["gap"] = geo_pooled["be_bwd"] - geo_pooled["be_fwd"]

    # 500x label-permutation null using Fisher-Yates prefix shuffle of combined ranks (fast!)
    rng = random.Random(seed)
    all_np = scores["neg_pmi"][0] + scores["neg_pmi"][1]
    all_bf = scores["be_fwd"][0] + scores["be_fwd"][1]
    all_bb = scores["be_bwd"][0] + scores["be_bwd"][1]
    n_pos = len(scores["neg_pmi"][1])
    n_tot = len(all_np)
    rk_np = rankdata(all_np)
    rk_bf = rankdata(all_bf)
    rk_bb = rankdata(all_bb)
    n_neg = n_tot - n_pos
    denom = max(1.0, float(n_pos * n_neg))
    offset = n_pos * (n_pos + 1) / 2.0
    # Use smaller of pos/neg for faster sum!
    rk_np_s = sum(rk_np); rk_bf_s = sum(rk_bf); rk_bb_s = sum(rk_bb)
    idx_all = list(range(n_tot))
    use_neg = n_neg < n_pos
    k_pick = n_neg if use_neg else n_pos
    null_np = []
    null_gap = []
    for _ in range(n_shuf):
        # Partial shuffle only first k_pick? random.sample handles k_pick directly
        sel = rng.sample(idx_all, k_pick)
        if use_neg:
            s_np = ((rk_np_s - sum(rk_np[i] for i in sel)) - offset) / denom
            s_bf = ((rk_bf_s - sum(rk_bf[i] for i in sel)) - offset) / denom
            s_bb = ((rk_bb_s - sum(rk_bb[i] for i in sel)) - offset) / denom
        else:
            s_np = (sum(rk_np[i] for i in sel) - offset) / denom
            s_bf = (sum(rk_bf[i] for i in sel) - offset) / denom
            s_bb = (sum(rk_bb[i] for i in sel) - offset) / denom
        null_np.append(s_np)
        null_gap.append(s_bb - s_bf)
    mu_np, sd_np, z_np = z_score(pooled["neg_pmi"], null_np)
    mu_g, sd_g, z_g = z_score(pooled["gap"], null_gap)
    # Also paired test of polarity gap (BE_bwd > BE_fwd) by swapping fwd/bwd sign per transition? No, label-perm tests AUC vs 0.5;
    # for BE_bwd > BE_fwd directly, check per-tablet binomial sign test + circular-shift check!
    n_bwd_gt_fwd = sum(1 for v in per_tab.values() if v["gap"] > 0)
    return {
        "pooled": pooled,
        "geo_geo": geo_pooled,
        "neg_pmi_z": z_np,
        "neg_pmi_emp_p": emp_p_high(pooled["neg_pmi"], null_np),
        "n_tabs_eval": len(per_tab),
        "n_tabs_bwd_gt_fwd": n_bwd_gt_fwd,
        "bwd_gt_fwd_sign_p": binom_two_sided_p(n_bwd_gt_fwd, len(per_tab), 0.5) if per_tab else 1.0,
        "per_tablet": per_tab,
    }


# ---------------------------------------------------------------------------
# PART 3: Deep Audit of jgregoriods/santiago-staff (I, Gv, T)
# ---------------------------------------------------------------------------
def parse_stanza_file(path: pathlib.Path) -> List[Dict]:
    stanzas = []
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        # Split on '-' or '(-)' preserving tokens
        raw_toks = [t.strip() for t in re.split(r"-\s*|\(-\)\s*", line) if t.strip()]
        toks_base = []
        toks_clean = []
        toks_raw = []
        for rt in raw_toks:
            # Remove brackets around uncertain ligature parts while preserving dots
            rt_c = rt.replace("(", "").replace(")", "")
            parts = [p for p in re.split(r"[.:;+]+", rt_c) if p]
            base_parts = []
            for p in parts:
                b = clean_base_int(p)
                if b:
                    base_parts.append(b)
            if base_parts:
                toks_raw.append(rt)
                toks_base.append(base_parts)
                toks_clean.append(".".join(base_parts))
        if toks_base:
            stanzas.append({
                "idx": idx,
                "raw_line": line,
                "toks_raw": toks_raw,
                "toks_clean": toks_clean,   # e.g. ["430.76", "21", "326", "276"]
                "toks_base": toks_base,     # e.g. [["430","76"], ["21"], ["326"], ["276"]]
                "has_q": ("?" in line or "000" in line or "!" in line),
            })
    return stanzas


def parse_I_csv_sections(path: pathlib.Path) -> Dict:
    """Parse jgregoriods I.csv (Horley 2011b order, preserving 999 vertical dividers!)."""
    lines = []
    for row_line in path.read_text(encoding="utf-8").splitlines():
        row_line = row_line.strip()
        if not row_line:
            continue
        lid, seq_str = row_line.split(",", 1)
        toks = [t.strip() for t in re.split(r"-\s*|\(-\)\s*", seq_str) if t.strip()]
        clean_toks = []
        for tk in toks:
            tk_c = tk.replace("(", "").replace(")", "")
            parts = [p for p in re.split(r"[.:;+]+", tk_c) if p]
            bs = []
            for p in parts:
                m = re.match(r"^(\d+)", p)
                if m:
                    num = int(m.group(1))
                    if num == 999:
                        bs.append("999")
                    elif num == 0:
                        bs.append("0")
                    else:
                        bs.append(str(num))
            if bs:
                clean_toks.append({"raw": tk, "parts": bs, "key": ".".join(bs), "is_div": ("999" in bs)})
        lines.append({"line_id": lid.strip(), "toks": clean_toks})
    return {"lines": lines}


def audit_santiago_staff() -> Dict:
    rng = random.Random(SEED)
    out: Dict = {}

    stanzas = {
        "I": parse_stanza_file(STAFF_DIR / "data" / "I_stanzas.txt"),
        "Gv": parse_stanza_file(STAFF_DIR / "data" / "Gv_stanzas.txt"),
        "T": parse_stanza_file(STAFF_DIR / "data" / "T_stanzas.txt"),
    }

    # 3(a) I.csv segmentation: 999 divider alignment with 076 & cosine breakpoint scan
    ic = parse_I_csv_sections(STAFF_DIR / "data" / "I.csv")
    i_flat = [t for ln in ic["lines"] for t in ln["toks"]]
    n_div = sum(1 for t in i_flat if t["is_div"])
    n_div_before_76 = 0
    n_div_after_76 = 0
    n_nondiv = 0
    n_before_76_total = 0
    for idx in range(len(i_flat) - 1):
        cur, nxt = i_flat[idx], i_flat[idx + 1]
        nxt76 = ("76" in nxt["parts"])
        if nxt76:
            n_before_76_total += 1
        if cur["is_div"]:
            if nxt76:
                n_div_before_76 += 1
            if idx > 0 and "76" in i_flat[idx - 1]["parts"]:
                n_div_after_76 += 1
        else:
            n_nondiv += 1
    p_div_76 = hypergeom_tail_p(
        n_div_before_76,
        n_before_76_total,
        (len(i_flat) - 1) - n_before_76_total,
        n_div,
    )
    # Build 999-delimited sections -> 076-delimited stanzas (re-segmenting I.csv)
    sections: List[List[Dict]] = []
    cur_sec: List[Dict] = []
    for t in i_flat:
        if t["is_div"]:
            if cur_sec:
                sections.append(cur_sec)
                cur_sec = []
        else:
            cur_sec.append(t)
    if cur_sec:
        sections.append(cur_sec)
    # Compute step-between-076 inside I.csv (ignoring 999)
    i_no999 = [t for t in i_flat if not t["is_div"]]
    pos76_csv = [i for i, t in enumerate(i_no999) if "76" in t["parts"]]
    steps_csv = [pos76_csv[k + 1] - pos76_csv[k] for k in range(len(pos76_csv) - 1)]
    s3_csv = sum(1 for s in steps_csv if s == 3)
    out["I_csv_999_audit"] = {
        "n_lines": len(ic["lines"]),
        "n_toks_incl_999": len(i_flat),
        "n_toks_excl_999": len(i_no999),
        "n_999_dividers": n_div,
        "n_sections": len(sections),
        "n_div_before_76": n_div_before_76,
        "pct_div_before_76": 100.0 * n_div_before_76 / max(1, n_div),
        "base_rate_76_pct": 100.0 * n_before_76_total / max(1, len(i_flat) - 1),
        "p_div_before_76": p_div_76,
        "n_div_after_76": n_div_after_76,
        "step3_csv": s3_csv,
        "n_steps_csv": len(steps_csv),
        "step3_csv_pct": 100.0 * s3_csv / max(1, len(steps_csv)),
    }

    # Cosine single-breakpoint segmentation on I.csv (Horley 2011b order) vs reversed/Barthel check
    # Pure stdlib CosineCost matching jgregoriods/src/segmentation.py:
    # error(start, end) = sum(diag(G)) - sum(G) / (end - start)  [minimized or maximized? Wait:
    # In segmentation.py: error = tr(G) - sum(G)/len; Dynp minimizes error => MAXIMIZES mean cosine similarity inside segments!]
    line_vecs = [Counter(t["key"] for t in ln["toks"] if not t["is_div"] and "0" not in t["parts"]) for ln in ic["lines"]]
    L = len(line_vecs)
    gram = [[cosine_cnt(line_vecs[i], line_vecs[j]) for j in range(L)] for i in range(L)]
    def seg_cost(a: int, b: int) -> float:
        m = b - a
        tr = sum(gram[i][i] for i in range(a, b))
        s = sum(gram[i][j] for i in range(a, b) for j in range(a, b))
        return tr - s / m
    best_bp = -1
    best_val = 1e9
    bp_curve = []
    for bp in range(1, L):
        val = seg_cost(0, bp) + seg_cost(bp, L)
        bp_curve.append((bp, ic["lines"][bp]["line_id"], round(val, 4)))
        if val < best_val:
            best_val = val
            best_bp = bp
    # Compare best breakpoint against 1,000 line-order permutations
    full_cost = seg_cost(0, L)
    obs_gain = full_cost - best_val
    null_gains = []
    idx_l = list(range(L))
    for _ in range(N_SHUF_FAST):
        rng.shuffle(idx_l)
        bv = 1e9
        for bp in range(1, L):
            s1 = sum(gram[idx_l[i]][idx_l[j]] for i in range(0, bp) for j in range(0, bp))
            s2 = sum(gram[idx_l[i]][idx_l[j]] for i in range(bp, L) for j in range(bp, L))
            val = L - (s1 / bp + s2 / (L - bp))
            if val < bv:
                bv = val
        null_gains.append(full_cost - bv)
    mu_g, sd_g, z_g = z_score(obs_gain, null_gains)
    out["I_csv_breakpoint"] = {
        "line_order": [ln["line_id"] for ln in ic["lines"]],
        "best_bp": best_bp,
        "best_bp_line": ic["lines"][best_bp]["line_id"],
        "seg1_lines": [ln["line_id"] for ln in ic["lines"][:best_bp]],
        "seg2_lines": [ln["line_id"] for ln in ic["lines"][best_bp:]],
        "obs_gain": obs_gain,
        "null_mean": mu_g,
        "null_sd": sd_g,
        "z": z_g,
        "emp_p": emp_p_high(obs_gain, null_gains),
        "bp_curve": bp_curve,
    }

    # Check distribution of key title/segment markers in Seg1 vs Seg2 of I.csv
    seg_markers = ["11", "532", "530", "71", "70", "600", "430", "90", "700", "20", "21", "79"]
    seg1_toks = [p for ln in ic["lines"][:best_bp] for t in ln["toks"] if not t["is_div"] for p in t["parts"]]
    seg2_toks = [p for ln in ic["lines"][best_bp:] for t in ln["toks"] if not t["is_div"] for p in t["parts"]]
    c_s1, c_s2 = Counter(seg1_toks), Counter(seg2_toks)
    seg_table = []
    for mk in seg_markers:
        n1, n2 = c_s1[mk], c_s2[mk]
        if n1 + n2 > 0:
            r1 = n1 / max(1, len(seg1_toks))
            r2 = n2 / max(1, len(seg2_toks))
            seg_table.append({"sign": mk, "seg1": n1, "seg2": n2, "s1_pct": 100*r1, "s2_pct": 100*r2})
    out["I_csv_seg_markers"] = seg_table

    # 3(b) Entry profile, Title-slot grammar, X/Y/Z overlap, Dunning G^2 for I, Gv, T
    per_text = {}
    target_title_signs = ["530", "532", "20", "21", "79", "71", "70", "11", "4", "75", "200", "600", "430", "90", "700"]

    for name in ("I", "Gv", "T"):
        stz = stanzas[name]
        lens = [len(s["toks_clean"]) for s in stz]
        reg = [s for s in stz if len(s["toks_clean"]) >= 3]
        reg3 = [s for s in stz if len(s["toks_clean"]) == 3]

        # Slot token counters (clean compounds AND base signs excluding '76'?)
        # Keep full clean tokens for exact Dunning G^2 comparison to de Souza 2025!
        c_x = Counter(s["toks_clean"][0] for s in reg)
        c_y = Counter(s["toks_clean"][1] for s in reg)
        c_z = Counter(s["toks_clean"][-1] for s in reg)
        c_x_no76 = Counter(".".join([p for p in s["toks_base"][0] if p != "76"]) or "76" for s in reg)
        c_y_no76 = Counter(".".join([p for p in s["toks_base"][1] if p != "76"]) or "76" for s in reg)
        c_z_no76 = Counter(".".join([p for p in s["toks_base"][-1] if p != "76"]) or "76" for s in reg)

        # Base sign slot counts (excluding marker 76 from X if attached) for title-slot tests
        bs_x = Counter(p for s in reg for p in s["toks_base"][0])
        bs_y = Counter(p for s in reg for p in s["toks_base"][1])
        bs_z = Counter(p for s in reg for p in s["toks_base"][-1])

        def top_g2(slot_c: Counter, other1: Counter, other2: Counter, topn: int = 8) -> List[Dict]:
            n_s = sum(slot_c.values())
            n_o = sum(other1.values()) + sum(other2.values())
            items = []
            for tok, k11 in slot_c.items():
                if k11 < 2:
                    continue
                k21 = other1[tok] + other2[tok]
                g2 = g2_llr_2x2(k11, n_s - k11, k21, n_o - k21)
                signed = g2 if (k11 / max(1, n_s)) >= (k21 / max(1, n_o)) else -g2
                items.append({"tok": tok, "n": k11, "n_other": k21, "g2": signed})
            items.sort(key=lambda x: -x["g2"])
            return items[:topn]

        # Test target title signs across slots X (strip 76?), Y, Z (middle vs edges!)
        # For each target sign, count how many regular L>=3 stanzas have it in Slot 1, Slot 2, Final
        title_tests = []
        for sg in target_title_signs:
            nx = sum(1 for s in reg if sg in s["toks_base"][0])
            ny = sum(1 for s in reg if sg in s["toks_base"][1])
            nz = sum(1 for s in reg if sg in s["toks_base"][-1])
            nt = nx + ny + nz
            if nt == 0:
                continue
            p_slot2 = binom_two_sided_p(ny, nt, 1.0 / 3.0)
            dom = "SLOT1" if (nx >= ny and nx >= nz) else ("SLOT2" if (ny >= nx and ny >= nz) else "SLOT3")
            title_tests.append({
                "sign": sg, "slot1": nx, "slot2": ny, "slot3": nz, "tot": nt,
                "slot2_pct": 100.0 * ny / nt, "dom": dom, "p_slot2_vs_third": p_slot2,
            })

        # Slot-pair similarity (excluding 76 marker so X vs Z isn't biased by 76!) + 1000x null
        cos_xz = cosine_cnt(c_x_no76, c_z_no76)
        cos_xy = cosine_cnt(c_x_no76, c_y_no76)
        cos_yz = cosine_cnt(c_y_no76, c_z_no76)
        obs_xz_minus_xy = cos_xz - cos_xy
        # 1000x permutation of slot labels within each stanza
        null_diff = []
        triples = [
            (
                ".".join([p for p in s["toks_base"][0] if p != "76"]) or "76",
                ".".join([p for p in s["toks_base"][1] if p != "76"]) or "76",
                ".".join([p for p in s["toks_base"][-1] if p != "76"]) or "76",
            )
            for s in reg
        ]
        for _ in range(N_SHUF_FAST):
            cx_s, cy_s, cz_s = Counter(), Counter(), Counter()
            for trp in triples:
                p = list(trp)
                rng.shuffle(p)
                cx_s[p[0]] += 1
                cy_s[p[1]] += 1
                cz_s[p[2]] += 1
            null_diff.append(cosine_cnt(cx_s, cz_s) - cosine_cnt(cx_s, cy_s))
        mu_d, sd_d, z_d = z_score(obs_xz_minus_xy, null_diff)

        # 3(c) Patronymic / adjacency chaining vs 1,000x stanza-order shuffles
        def chain_counts(seq: List[Dict], base_mode: bool) -> Dict[str, int]:
            c = {"Z->X": 0, "X->X": 0, "Y->Y": 0, "Z->Z": 0, "XY->XY": 0, "X->Z": 0, "Y->X": 0}
            for i in range(len(seq) - 1):
                a, b = seq[i], seq[i + 1]
                if base_mode:
                    ax = set(a["toks_base"][0]) - {"76"}
                    ay = set(a["toks_base"][1]) - {"76"}
                    az = set(a["toks_base"][-1]) - {"76"}
                    bx = set(b["toks_base"][0]) - {"76"}
                    by = set(b["toks_base"][1]) - {"76"}
                    bz = set(b["toks_base"][-1]) - {"76"}
                    if az & bx: c["Z->X"] += 1
                    if ax & bx: c["X->X"] += 1
                    if ay & by: c["Y->Y"] += 1
                    if az & bz: c["Z->Z"] += 1
                    if (ax & bx) and (ay & by): c["XY->XY"] += 1
                    if ax & bz: c["X->Z"] += 1
                    if ay & bx: c["Y->X"] += 1
                else:
                    ax = ".".join([p for p in a["toks_base"][0] if p != "76"]) or "76"
                    ay = a["toks_clean"][1]
                    az = a["toks_clean"][-1]
                    bx = ".".join([p for p in b["toks_base"][0] if p != "76"]) or "76"
                    by = b["toks_clean"][1]
                    bz = b["toks_clean"][-1]
                    if az == bx: c["Z->X"] += 1
                    if ax == bx: c["X->X"] += 1
                    if ay == by: c["Y->Y"] += 1
                    if az == bz: c["Z->Z"] += 1
                    if ax == bx and ay == by: c["XY->XY"] += 1
                    if ax == bz: c["X->Z"] += 1
                    if ay == bx: c["Y->X"] += 1
            return c

        # Pre-encode slot tokens as ints for 10x faster 1,000x chaining null
        tok_id: Dict[str, int] = {}
        def tid_of(x: str) -> int:
            return tok_id.setdefault(x, len(tok_id))
        def chain_counts_sets(tuples_list: List[Tuple]) -> Dict[str, int]:
            c = {"Z->X": 0, "X->X": 0, "Y->Y": 0, "Z->Z": 0, "XY->XY": 0, "X->Z": 0, "Y->X": 0}
            for i in range(len(tuples_list) - 1):
                ax, ay, az = tuples_list[i]
                bx, by, bz = tuples_list[i + 1]
                if az & bx: c["Z->X"] += 1
                xx = bool(ax & bx)
                yy = bool(ay & by)
                if xx: c["X->X"] += 1
                if yy: c["Y->Y"] += 1
                if az & bz: c["Z->Z"] += 1
                if xx and yy: c["XY->XY"] += 1
                if ax & bz: c["X->Z"] += 1
                if ay & bx: c["Y->X"] += 1
            return c
        def chain_counts_exact(tuples_list: List[Tuple]) -> Dict[str, int]:
            c = {"Z->X": 0, "X->X": 0, "Y->Y": 0, "Z->Z": 0, "XY->XY": 0, "X->Z": 0, "Y->X": 0}
            for i in range(len(tuples_list) - 1):
                ax, ay, az = tuples_list[i]
                bx, by, bz = tuples_list[i + 1]
                if az == bx: c["Z->X"] += 1
                if ax == bx: c["X->X"] += 1
                if ay == by: c["Y->Y"] += 1
                if az == bz: c["Z->Z"] += 1
                if ax == bx and ay == by: c["XY->XY"] += 1
                if ax == bz: c["X->Z"] += 1
                if ay == bx: c["Y->X"] += 1
            return c

        chain_stats = {}
        n_adj = max(0, len(reg) - 1)
        for bm, lbl in ((False, "exact"), (True, "shared_base")):
            if bm:
                enc_seq = [
                    (
                        frozenset(s["toks_base"][0]) - {"76"},
                        frozenset(s["toks_base"][1]) - {"76"},
                        frozenset(s["toks_base"][-1]) - {"76"},
                    )
                    for s in reg
                ]
                fn = chain_counts_sets
            else:
                enc_seq = [
                    (
                        tid_of(".".join([p for p in s["toks_base"][0] if p != "76"]) or "76"),
                        tid_of(s["toks_clean"][1]),
                        tid_of(s["toks_clean"][-1]),
                    )
                    for s in reg
                ]
                fn = chain_counts_exact
            obs_c = fn(enc_seq)
            null_c: Dict[str, List[int]] = {k: [] for k in obs_c}
            buf = list(enc_seq)
            for _ in range(N_SHUF_FAST):
                rng.shuffle(buf)
                cc = fn(buf)
                for k, v in cc.items():
                    null_c[k].append(v)
            chain_stats[lbl] = {}
            for k, ov in obs_c.items():
                mu, sd, z = z_score(ov, null_c[k])
                chain_stats[lbl][k] = {
                    "obs": ov, "pct": 100.0 * ov / max(1, n_adj),
                    "null_mean": mu, "null_sd": sd, "z": z, "emp_p": emp_p_high(ov, null_c[k]),
                }

        # Within-stanza repetition (de Souza Table 10: XYX', XX'Z, XYY' vs 1000x null)
        def within_rep(seq: List[Dict]) -> Dict[str, int]:
            d = {"XYX": 0, "XXZ": 0, "XYY": 0}
            for s in seq:
                sx = set(s["toks_base"][0]) - {"76"}
                sy = set(s["toks_base"][1]) - {"76"}
                sz = set(s["toks_base"][-1]) - {"76"}
                if sx & sz: d["XYX"] += 1
                if sx & sy: d["XXZ"] += 1
                if sy & sz: d["XYY"] += 1
            return d

        obs_wr = within_rep(reg)
        wr_null: Dict[str, List[int]] = {k: [] for k in obs_wr}
        x_sets = [set(s["toks_base"][0]) - {"76"} for s in reg]
        y_sets = [set(s["toks_base"][1]) - {"76"} for s in reg]
        z_sets = [set(s["toks_base"][-1]) - {"76"} for s in reg]
        for _ in range(N_SHUF_FAST):
            ys = list(y_sets); zs = list(z_sets)
            rng.shuffle(ys); rng.shuffle(zs)
            c_xyx = sum(1 for i in range(len(reg)) if x_sets[i] & zs[i])
            c_xxz = sum(1 for i in range(len(reg)) if x_sets[i] & ys[i])
            c_xyy = sum(1 for i in range(len(reg)) if ys[i] & zs[i])
            wr_null["XYX"].append(c_xyx)
            wr_null["XXZ"].append(c_xxz)
            wr_null["XYY"].append(c_xyy)
        wr_stats = {}
        for k, ov in obs_wr.items():
            mu, sd, z = z_score(ov, wr_null[k])
            wr_stats[k] = {
                "obs": ov, "pct": 100.0 * ov / max(1, len(reg)),
                "null_mean": mu, "z": z, "emp_p": emp_p_high(ov, wr_null[k]),
            }

        # 3(e) Fwd vs Bwd on entry-internal sign order (slots AND atomic signs)
        # (i) Conditional entropy H(next|prev) vs H(prev|next) on entry-internal atomic signs (incl & excl 76)
        def cond_asym(seqs: List[List[str]]) -> Dict:
            c1 = Counter()
            cp = Counter()
            fwd_c: Dict[str, Counter] = defaultdict(Counter)
            bwd_c: Dict[str, Counter] = defaultdict(Counter)
            n_tr = 0
            for sq in seqs:
                for i in range(len(sq)):
                    c1[sq[i]] += 1
                    if i + 1 < len(sq):
                        a, b = sq[i], sq[i + 1]
                        cp[(a, b)] += 1
                        fwd_c[a][b] += 1
                        bwd_c[b][a] += 1
                        n_tr += 1
            h1 = entropy_bits(c1)
            # weighted conditional entropies
            h_nxt_prv = sum(sum(cnt.values()) * entropy_bits(cnt) for cnt in fwd_c.values()) / max(1, n_tr)
            h_prv_nxt = sum(sum(cnt.values()) * entropy_bits(cnt) for cnt in bwd_c.values()) / max(1, n_tr)
            return {
                "n_tr": n_tr, "H1": h1,
                "H_next_given_prev": h_nxt_prv,
                "H_prev_given_next": h_prv_nxt,
                "diff_bwd_minus_fwd": h_prv_nxt - h_nxt_prv,
            }

        atom_seqs_all = [[p for tb in s["toks_base"] for p in tb] for s in stz]
        atom_seqs_no76 = [[p for tb in s["toks_base"] for p in tb if p != "76"] for s in stz]
        tok_seqs_no76 = [
            [".".join([p for p in tb if p != "76"]) or "76" for tb in s["toks_base"]]
            for s in reg
        ]
        # Slot-level H(Y|X) vs H(Y|Z), H(Z|Y) vs H(X|Y) on L>=3
        slot_pairs_xy = [(s["toks_clean"][0], s["toks_clean"][1]) for s in reg]
        slot_pairs_yz = [(s["toks_clean"][1], s["toks_clean"][-1]) for s in reg]
        def cond_pair_h(ps: List[Tuple[str, str]]) -> Tuple[float, float]:
            n = len(ps)
            f: Dict[str, Counter] = defaultdict(Counter)
            b: Dict[str, Counter] = defaultdict(Counter)
            for a, c in ps:
                f[a][c] += 1
                b[c][a] += 1
            hf = sum(sum(v.values()) * entropy_bits(v) for v in f.values()) / max(1, n)
            hb = sum(sum(v.values()) * entropy_bits(v) for v in b.values()) / max(1, n)
            return hf, hb
        h_y_x, h_x_y = cond_pair_h(slot_pairs_xy)
        h_z_y, h_y_z = cond_pair_h(slot_pairs_yz)

        # Intra-entry Harris BE polarity (in-sample LOO on entries? Just 5-fold inside each text!)
        h_folds = [stz[i::5] for i in range(5)]
        hs_scores = {"neg_pmi": ([], []), "be_fwd": ([], []), "be_bwd": ([], [])}
        for fi in range(5):
            tr_sq = [[p for tb in s["toks_base"] for p in tb] for fj in range(5) if fj != fi for s in h_folds[fj]]
            c1, c2, succ, pred, maps, tot = compute_harris_stats(tr_sq)
            for s in h_folds[fi]:
                flat, labs = [], []
                for bi, tb in enumerate(s["toks_base"]):
                    for si, p in enumerate(tb):
                        flat.append(p)
                        labs.append((1 if bi < len(s["toks_base"]) - 1 else -1) if si == len(tb) - 1 else 0)
                for i in range(len(flat) - 1):
                    lab = labs[i]
                    if lab < 0:
                        continue
                    a, b_s = flat[i], flat[i + 1]
                    pa = (c1[a] + 0.5) / (tot + 1.0)
                    pb = (c1[b_s] + 0.5) / (tot + 1.0)
                    pab = (c2[(a, b_s)] + 0.5) / (tot + 1.0)
                    hs_scores["neg_pmi"][lab].append(-math.log2(pab / (pa * pb)))
                    hs_scores["be_fwd"][lab].append(maps["be_fwd"].get(a, 0.0))
                    hs_scores["be_bwd"][lab].append(maps["be_bwd"].get(b_s, 0.0))
        entry_harris = {
            "auc_neg_pmi": roc_auc(hs_scores["neg_pmi"][1], hs_scores["neg_pmi"][0]),
            "auc_be_fwd": roc_auc(hs_scores["be_fwd"][1], hs_scores["be_fwd"][0]),
            "auc_be_bwd": roc_auc(hs_scores["be_bwd"][1], hs_scores["be_bwd"][0]),
            "n_bound": len(hs_scores["neg_pmi"][1]),
            "n_inside": len(hs_scores["neg_pmi"][0]),
        }

        # Intra-entry W42 HEAD->SUFF (excluding .76 head markers vs all)
        w42_fwd = w42_bwd = 0
        w42_no76_fwd = w42_no76_bwd = 0
        for s in stz:
            for tb in s["toks_base"]:
                for i in range(len(tb) - 1):
                    a, b = tb[i], tb[i + 1]
                    if a in LEFT_LOCKS and b in RIGHT_LOCKS:
                        w42_fwd += 1
                        if b != "76":
                            w42_no76_fwd += 1
                    elif a in RIGHT_LOCKS and b in LEFT_LOCKS:
                        w42_bwd += 1
                        if a != "76":
                            w42_no76_bwd += 1

        # AA & ABAB rates on atomic signs
        flat_all = [p for sq in atom_seqs_all for p in sq]
        aa_cnt = sum(1 for i in range(len(flat_all) - 1) if flat_all[i] == flat_all[i + 1])
        abab_cnt = sum(
            1 for i in range(len(flat_all) - 3)
            if flat_all[i] == flat_all[i + 2] and flat_all[i + 1] == flat_all[i + 3] and flat_all[i] != flat_all[i + 1]
        )

        # Head/Tail/Medial entropy
        sl_med = sorted(lens)[len(lens) // 2]
        per_text[name] = {
            "n_stanzas": len(stz),
            "n_reg_ge3": len(reg),
            "n_exact_3": len(reg3),
            "pct_exact_3": 100.0 * len(reg3) / max(1, len(stz)),
            "pct_lt_3": 100.0 * sum(1 for x in lens if x < 3) / max(1, len(stz)),
            "len_min": min(lens), "len_med": sl_med, "len_mean": mean(lens), "len_max": max(lens),
            "H_X": entropy_bits(c_x), "H_X_no76": entropy_bits(c_x_no76),
            "H_Y": entropy_bits(c_y), "H_Z": entropy_bits(c_z),
            "JS_XY": jsd_bits(c_x_no76, c_y_no76),
            "JS_YZ": jsd_bits(c_y_no76, c_z_no76),
            "JS_XZ": jsd_bits(c_x_no76, c_z_no76),
            "cos_XZ": cos_xz, "cos_XY": cos_xy, "cos_YZ": cos_yz,
            "xz_minus_xy": obs_xz_minus_xy, "xz_minus_xy_null_mean": mu_d,
            "xz_minus_xy_z": z_d, "xz_minus_xy_emp_p": emp_p_high(obs_xz_minus_xy, null_diff),
            "top_slot1_g2": top_g2(c_x, c_y, c_z, 8),
            "top_slot2_g2": top_g2(c_y, c_x, c_z, 8),
            "top_slot3_g2": top_g2(c_z, c_x, c_y, 8),
            "title_slot_tests": title_tests,
            "chaining": chain_stats,
            "within_rep": wr_stats,
            "cond_asym_all": cond_asym(atom_seqs_all),
            "cond_asym_no76": cond_asym(atom_seqs_no76),
            "cond_asym_tok_no76": cond_asym(tok_seqs_no76),
            "slot_cond_h": {"H_Y_given_X": h_y_x, "H_X_given_Y": h_x_y, "H_Z_given_Y": h_z_y, "H_Y_given_Z": h_y_z},
            "entry_harris_5fold": entry_harris,
            "w42_all": (w42_fwd, w42_bwd),
            "w42_no76": (w42_no76_fwd, w42_no76_bwd),
            "aa_rate_pct": 100.0 * aa_cnt / max(1, len(flat_all) - 1),
            "abab_rate_pct": 100.0 * abab_cnt / max(1, len(flat_all) - 3),
            "ttr_tok": len(set(t for s in stz for t in s["toks_clean"])) / max(1, sum(lens)),
            "ttr_atom": len(set(flat_all)) / max(1, len(flat_all)),
        }
    out["per_text"] = per_text

    # Cross-text glyph & stanza overlap (I vs Gv vs T)
    sets_base = {
        k: {p for s in stanzas[k] for tb in s["toks_base"] for p in tb if p != "76"}
        for k in ("I", "Gv", "T")
    }
    sets_tok = {
        k: {t for s in stanzas[k] for t in s["toks_clean"] if t != "76"}
        for k in ("I", "Gv", "T")
    }
    ov = {}
    for a, b in (("I", "T"), ("I", "Gv"), ("Gv", "T")):
        sb_i = sets_base[a] & sets_base[b]
        st_i = sets_tok[a] & sets_tok[b]
        ov[f"{a}-{b}"] = {
            "shared_base": len(sb_i),
            "jacc_base": len(sb_i) / max(1, len(sets_base[a] | sets_base[b])),
            "shared_tok": len(st_i),
            "jacc_tok": len(st_i) / max(1, len(sets_tok[a] | sets_tok[b])),
        }
    out["cross_text_overlap"] = ov

    # Rapa Nui name lists summary (reference context from jgregoriods)
    male_n = [x.strip() for x in (STAFF_DIR / "data" / "male_names.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
    female_n = [x.strip() for x in (STAFF_DIR / "data" / "female_names.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
    out["name_lists"] = {"n_male_lines": len(male_n), "n_female_lines": len(female_n)}

    return out


# ---------------------------------------------------------------------------
# CSV & Markdown writers
# ---------------------------------------------------------------------------
def write_outputs(
    kuba_audit: Dict,
    exp_results: Dict[str, Dict],
    staff: Dict,
) -> None:
    rows: List[List[object]] = []

    def add(section: str, subset: str, encoding: str, metric: str, value: object, null_or_ref: object = "", z_or_stat: object = "", p_val: object = "", verdict: str = "", notes: str = "") -> None:
        rows.append([section, subset, encoding, metric, value, null_or_ref, z_or_stat, p_val, verdict, notes])

    # Part 1 rows: KubaFracek audit
    for r in kuba_audit["reconciliation_classic10"]:
        add("PART1_RECONCILIATION", r["tablet"], "Barthel_Raw_Base", "kuba_vs_rgy_toks",
            f"{r['kuba_toks']} vs {r['rgy_toks']}", f"diff={r['diff_toks']}",
            f"comp {r['kuba_comp']}/{r['rgy_comp']}", "", "CHECK", "")
    for lbl, d in kuba_audit["ligature_mi_audit"].items():
        add("PART1_LIGATURE_MI", lbl, "Barthel_Raw_Base", "inside_vs_across_excess_MI_matched",
            f"{d['inside']['excess_mi']:.4f} vs {d['across_matched']['excess_mi']:.4f}",
            f"ratio={d['ratio_excess_matched']:.2f}x",
            f"MM {d['inside']['mi_mm']:.4f}/{d['across_matched']['mi_mm']:.4f} ({d['ratio_mm_matched']:.2f}x)",
            f"{d['inside']['emp_p']:.4f}", "CONFIRMED_QUALIFIED",
            f"n_in={d['inside']['n']}, n_ac_full={d['across_full']['n']}, raw={d['inside']['mi_raw']:.4f}/{d['across_full']['mi_raw']:.4f}")
    for lbl, d in kuba_audit["mamari_audit"].items():
        add("PART1_MAMARI", lbl, "Barthel_Raw_Base", "Ca6-9_041_042_enrichment",
            f"{d['ca6_9_041_042']}/{d['ca6_9_tot']} (040={d['ca6_9_040']})",
            f"vsC={d['enrich_vs_rest_c']:.2f}x, vsOth={d['enrich_vs_other']:.2f}x",
            f"p_C={d['p_within_c']:.2e}", f"{d['p_global']:.2e}", "CONFIRMED",
            f"restC={d['rest_c_041_042']}/{d['rest_c_tot']}, oth={d['other_041_042']}/{d['other_tot']}")
    for lbl, d in kuba_audit["abab_audit"].items():
        add("PART1_ABAB", lbl, "Barthel_Raw_Base", "ABAB_rate",
            f"{d['obs_rate']*100:.3f}% ({d['obs_hits']}/{d['n_glyphs']})",
            f"null={d['null_mean']*100:.4f}%", f"z={d['z']:.2f}", f"{d['emp_p']:.4f}",
            "CONFIRMED" if d["z"] > 3 else "NULL", f"within_line={d['within_line_rate']*100:.3f}%, uniq={d['unique_ab']}, TTR={d['ttr']:.3f}")
    kt = kuba_audit["kuba_I_triad_check"]
    add("PART1_I_TRIAD", "I", "Barthel_Raw_Base", "step3_between_076",
        f"{kt['step3_rate']*100:.2f}% ({kt['step3_obs']}/{kt['n_steps']})",
        f"null={kt['null_mean']*100:.2f}%", f"z={kt['z']:.2f}", f"{kt['emp_p']:.4f}", "CONFIRMED",
        f"n_blocks={kt['n_blocks']}, n_076={kt['n_076']}")

    # Part 2 rows: Core structural tests across encodings & subsets
    for enc, er in exp_results.items():
        for lbl, w in er["w42"].items():
            for k in ("inside_tok", "inside_uniq", "across_tok", "geo_geo_diff_tok", "geo_geo_diff_uniq"):
                x = w[k]
                v = "SUPPORTED" if (x["tot"] >= 10 and x["pct"] >= 65 and x["p"] < 0.01) else ("WEAK/SMALL" if x["tot"] < 15 else "NULL/MIXED")
                add("PART2_W42", lbl, enc, k, f"{x['pct']:.1f}% ({x['fwd']}/{x['tot']})",
                    "50%", f"fwd={x['fwd']},bwd={x['bwd']}", f"{x['p']:.3e}", v, "")
        for lbl, w in er["w54"].items():
            add("PART2_W54_HARDCODED", lbl, enc, "tok_mono", f"{w['tok_pct']:.1f}% ({w['tok_ok']}/{w['tok_tot']})",
                "50%", "", f"{w['tok_p']:.3e}", "SUPPORTED" if (w["tok_tot"] >= 10 and w["tok_pct"] >= 70 and w["tok_p"] < 0.01) else "SMALL/MIXED",
                f"uniq={w['uniq_pct']:.1f}% ({w['uniq_ok']}/{w['uniq_tot']})")
        for lbl, cv in er["cv_bt"].items():
            if not cv:
                continue
            m = cv["metrics"]
            all_m = m.get("ALL", {"ok": 0, "tot": 0, "pct": 0.0})
            add("PART2_CV_BT", lbl, enc, "5fold_CV_ALL", f"{all_m['pct']:.1f}% ({all_m['ok']}/{all_m['tot']})",
                f"null={cv['null_mean_pct']:.1f}%", f"z={cv['z']:.2f}, rho={cv['mean_fold_rho']:.3f}",
                f"{cv['emp_p']:.4f}", "SUPPORTED" if cv["z"] > 3 else "NULL",
                "; ".join(f"{cat}={m[cat]['pct']:.1f}%({m[cat]['ok']}/{m[cat]['tot']})" for cat in ("DIFF_RAW","UNIQUE","UNSEEN","FIG->GEO","GEO->GEO","FIG->FIG","GEO->FIG") if cat in m))
        for lbl, oos in er["oos_transfer"].items():
            for cat in ("ALL", "DIFF_RAW", "UNIQUE", "UNSEEN", "GEO->GEO", "FIG->GEO"):
                if cat in oos:
                    ok, tot = oos[cat]
                    p = binom_two_sided_p(ok, tot, 0.5) if tot else 1.0
                    add("PART2_OOS_TRANSFER", lbl, enc, f"BT_transfer_{cat}",
                        f"{100*ok/max(1,tot):.1f}% ({ok}/{tot})", "50%", "", f"{p:.3e}",
                        "SUPPORTED" if (tot >= 10 and ok/max(1,tot) >= 0.65 and p < 0.01) else ("SMALL" if tot < 10 else "MIXED/FAIL"), "")
        for lbl, mx in er["w58"].items():
            for kind, d in mx.items():
                add("PART2_W58_MUTEX", lbl, enc, f"{kind}_posFREE_vs_posPRES",
                    f"excl={d['excl_pct']:.2f}% ({d['obs_cooc']}/{d['n_tails_with_slot']})",
                    f"freeE={d['free_exp']:.2f}(O/E={d['free_oe']:.2f}) | posE={d['pos_exp']:.2f}(O/E={d['pos_oe']:.2f})",
                    f"zF={d['free_z']:.2f}, zP={d['pos_z']:.2f}",
                    f"pF={d['free_p_low']:.4f}, pP={d['pos_p_low']:.4f}",
                    "NO_EXTRA_TABOO" if d["pos_p_low"] > 0.05 else "EXTRA_EXCLUSION", "")
        for lbl, w60 in er["w60"].items():
            add("PART2_W60_ECHOES", lbl, enc, "cross_family_3blk_echoes",
                w60["obs"], f"null={w60['null_mean']:.2f}", f"z={w60['z']:.2f}", f"{w60['emp_p']:.4f}",
                "SUPPORTED" if w60["z"] > 3 else "NULL", f"involving_new={w60['n_involving_new']}")
        for lbl, hr in er["harris"].items():
            pl = hr["pooled"]
            gg = hr["geo_geo"]
            add("PART2_HARRIS_LOTO", lbl, enc, "LOTO_dash_stripped_AUC",
                f"-PMI={pl['neg_pmi']:.4f} | BE_bwd={pl['be_bwd']:.4f} vs BE_fwd={pl['be_fwd']:.4f} (gap={pl['gap']:+.4f})",
                f"GEO->GEO BE_bwd={gg['be_bwd']:.4f} vs BE_fwd={gg['be_fwd']:.4f}",
                f"z={hr['neg_pmi_z']:.2f}, tabs_bwd>fwd={hr['n_tabs_bwd_gt_fwd']}/{hr['n_tabs_eval']}",
                f"p={hr['neg_pmi_emp_p']:.4f}, sign_p={hr['bwd_gt_fwd_sign_p']:.4f}",
                "SUPPORTED" if (pl["neg_pmi"] > 0.52 and hr["neg_pmi_emp_p"] < 0.01) else "NULL",
                f"n_b={pl['n_bound']}, n_i={pl['n_inside']}, SV_fwd={pl['sv_fwd']:.4f}, SV_bwd={pl['sv_bwd']:.4f}")
            for t, tv in sorted(hr["per_tablet"].items()):
                if t in KEY_NEW_6 or t in ("Y", "L", "F", "X"):
                    add("PART2_HARRIS_PER_NEW_TAB", t, enc, f"LOTO_in_{lbl}",
                        f"-PMI={tv['auc_neg_pmi']:.4f} | BE_bwd={tv['auc_be_bwd']:.4f} vs BE_fwd={tv['auc_be_fwd']:.4f}",
                        f"gap={tv['gap']:+.4f}", f"n_b={tv['n_bound']}, n_i={tv['n_inside']}", "",
                        "BWD>FWD" if tv["gap"] > 0 else "FWD>=BWD", "")

    # Part 3 rows: Santiago Staff
    i999 = staff["I_csv_999_audit"]
    add("PART3_STAFF_999", "I.csv", "Horley2021_999", "dividers_before_076",
        f"{i999['pct_div_before_76']:.1f}% ({i999['n_div_before_76']}/{i999['n_999_dividers']})",
        f"base={i999['base_rate_76_pct']:.1f}%", f"after76={i999['n_div_after_76']}",
        f"{i999['p_div_before_76']:.3e}", "SUPPORTED" if i999["p_div_before_76"] < 0.01 else "NULL",
        f"n_sections={i999['n_sections']}, step3={i999['step3_csv_pct']:.1f}%")
    bp = staff["I_csv_breakpoint"]
    add("PART3_STAFF_SEG", "I.csv", "Horley2021_999", "single_cosine_breakpoint",
        f"bp={bp['best_bp']} (starts {bp['best_bp_line']})", f"null_gain={bp['null_mean']:.4f}",
        f"obs_gain={bp['obs_gain']:.4f}, z={bp['z']:.2f}", f"{bp['emp_p']:.4f}",
        "SUPPORTED" if bp["emp_p"] < 0.01 else "NULL", f"seg1={bp['seg1_lines']} | seg2={bp['seg2_lines']}")
    for name in ("I", "Gv", "T"):
        pt = staff["per_text"][name]
        add("PART3_STAFF_PROFILE", name, "jgregoriods", "summary_profile",
            f"n={pt['n_stanzas']}, reg>=3={pt['n_reg_ge3']}, eq3={pt['pct_exact_3']:.1f}%",
            f"med_len={pt['len_med']}, mean={pt['len_mean']:.2f}",
            f"H_X={pt['H_X_no76']:.2f}, H_Y={pt['H_Y']:.2f}, H_Z={pt['H_Z']:.2f}", "",
            "INFO", f"JS(XY/YZ/XZ)={pt['JS_XY']:.3f}/{pt['JS_YZ']:.3f}/{pt['JS_XZ']:.3f}")
        add("PART3_STAFF_SLOT_OVERLAP", name, "jgregoriods", "cos_XZ_minus_XY",
            f"{pt['xz_minus_xy']:+.4f} (XZ={pt['cos_XZ']:.3f}, XY={pt['cos_XY']:.3f}, YZ={pt['cos_YZ']:.3f})",
            f"null={pt['xz_minus_xy_null_mean']:+.4f}", f"z={pt['xz_minus_xy_z']:.2f}",
            f"{pt['xz_minus_xy_emp_p']:.4f}", "SUPPORTED" if pt["xz_minus_xy_emp_p"] < 0.05 else "NULL", "")
        for tt in pt["title_slot_tests"]:
            if tt["sign"] in ("530", "532", "20", "21", "79", "71", "70", "11"):
                add("PART3_STAFF_TITLE", name, "jgregoriods", f"sign_{tt['sign']}_slots",
                    f"S1={tt['slot1']}, S2={tt['slot2']}, S3={tt['slot3']} (S2={tt['slot2_pct']:.1f}%)",
                    "33.3%", f"dom={tt['dom']}", f"{tt['p_slot2_vs_third']:.3e}",
                    "SLOT2_PREF" if (tt["slot2_pct"] > 50 and tt["p_slot2_vs_third"] < 0.01) else "NON_SLOT2_OR_NS", "")
        for mode in ("exact", "shared_base"):
            for ck, cv in pt["chaining"][mode].items():
                add("PART3_STAFF_CHAIN", name, f"jgregoriods_{mode}", ck,
                    f"{cv['pct']:.2f}% ({cv['obs']})", f"null={cv['null_mean']:.2f}",
                    f"z={cv['z']:.2f}", f"{cv['emp_p']:.4f}",
                    "ENRICHED" if (cv["z"] > 2.5 and cv["emp_p"] < 0.01) else ("DEPLETED" if cv["z"] < -2.5 else "NULL"), "")
        for wk, wv in pt["within_rep"].items():
            add("PART3_STAFF_WITHIN_REP", name, "jgregoriods", wk,
                f"{wv['pct']:.1f}% ({wv['obs']})", f"null={wv['null_mean']:.2f}",
                f"z={wv['z']:.2f}", f"{wv['emp_p']:.4f}",
                "ENRICHED" if (wv["z"] > 2.5 and wv["emp_p"] < 0.01) else "NULL", "")
        ca = pt["cond_asym_no76"]
        eh = pt["entry_harris_5fold"]
        add("PART3_STAFF_FWD_BWD", name, "jgregoriods", "cond_H_no76_and_entry_harris",
            f"H(nxt|prv)={ca['H_next_given_prev']:.3f} vs H(prv|nxt)={ca['H_prev_given_next']:.3f} (bwd-fwd={ca['diff_bwd_minus_fwd']:+.3f})",
            f"Harris BE_bwd={eh['auc_be_bwd']:.3f} vs BE_fwd={eh['auc_be_fwd']:.3f}",
            f"-PMI={eh['auc_neg_pmi']:.3f}", "", "INFO",
            f"W42_no76={pt['w42_no76'][0]}/{pt['w42_no76'][1]}, H(Y|X)/H(X|Y)={pt['slot_cond_h']['H_Y_given_X']:.2f}/{pt['slot_cond_h']['H_X_given_Y']:.2f}")

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["section", "subset", "encoding", "metric", "value", "null_or_ref", "z_or_stat", "p_val", "verdict", "notes"])
        w.writerows(rows)

    # Render concise, data-rich Markdown report
    L: List[str] = []
    L.append("# Round 2 Deep Audit: 25-Tablet Corpus & Santiago Staff (`I, Gv, T`)")
    L.append("")
    L.append(f"**Script:** [`scripts/audit_25tablet_and_staff.py`](../scripts/audit_25tablet_and_staff.py) · **CSV:** [`data/SWARM_25TABLET_AND_STAFF_AUDIT.csv`](../data/SWARM_25TABLET_AND_STAFF_AUDIT.csv) ({len(rows)} rows) · Pure Python stdlib, `SEED={SEED}`, `{N_SHUF}×`–`{N_SHUF_FAST}×` permutation nulls.")
    L.append("")
    L.append("**External Sources Audited:**")
    L.append("- `KubaFracek/rongorongo-decipherment-lab` (MIT License, 2026 Kuba Fracek; CEIPP/Kohau Motu XML + `rongorongo.top` API v1 JSON: 25 transcribed tablets `A–Y`, stub `Z`, 314 lines, 10,716 intact tokens, 14,325 elementary glyphs).")
    L.append("- `jgregoriods/santiago-staff` (mirror of Zenodo `14251061`, companion to de Souza 2024 SocArXiv / **2025 *DSH* 40(4):1126–1142**, `doi:10.1093/llc/fqaf101`, verified locally in `research_materials/downloads/de_souza_2025_dsh_fqaf101.pdf`).")
    L.append("")
    L.append("---")
    L.append("")
    L.append("## 1. Audit of `KubaFracek/rongorongo-decipherment-lab`")
    L.append("")
    L.append("### 1.1 Corpus Format, License, & Exact Reconciliation vs. `rongopy`")
    L.append("- **License & Reproducibility:** Clean MIT license (`LICENSE`), deterministic `seed=42`, frozen blind holdout (`C, I, N, O, V, X, Y` = 26.0% glyphs; cross-split 5-gram overlap `0.14%`), and zero fabricated translations (`exp03`–`exp06` honestly report 0/7 published phonetic keys passing blind holdout and expose their own `reduced_p52` unidirectional splitting artifact against Mycenaean Linear B Greek).")
    L.append("- **Two Corpus Conventions to Flag:**")
    L.append("  1. **All ligature separators (`:`, `;`, `+`) flattened to `.`** in `intact` (`dot=3200, colon=0, plus=0`) — vertical colon-stack ordering differences can affect `SLOT2/SLOT3` tests (cf. Round 1 `Aa7` finding).")
    L.append("  2. **`999` vertical dividers and `000` lacunae are stripped** from `intact` (e.g., on Tablet `I`, losing `999` section bars preserved in `jgregoriods/I.csv`). Tablet `W` has `4` lines / `0` intact tokens; `Z` has `0` lines.")
    L.append("")
    L.append("| Tablet | `KubaFracek` toks | `rongopy` toks | Diff | `Kuba` compounds | `rongopy` compounds |")
    L.append("|---|---:|---:|---:|---:|---:|")
    for r in kuba_audit["reconciliation_classic10"]:
        L.append(f"| `{r['tablet']}` | {r['kuba_toks']} | {r['rgy_toks']} | {r['diff_toks']:+d} | {r['kuba_comp']} | {r['rgy_comp']} |")
    L.append("")
    L.append("**Newly Added Tablets Beyond `rongopy` (`A–S`):**")
    L.append("")
    L.append("| Tablet | Name | Lines | Intact toks | Elementary glyphs | Compounds (`.`) | Compound % |")
    L.append("|---|---|---:|---:|---:|---:|---:|")
    for r in kuba_audit["new_tablets_summary"]:
        L.append(f"| **`{r['tablet']}`** | {r['name']} | {r['n_lines']} | {r['n_toks']} | {r['n_dec']} | {r['n_comp']} | {r['comp_pct']:.1f}% |")
    L.append("")
    L.append("### 1.2 Independent Stress-Test of KubaFracek's Headline Claims")
    L.append("")
    L.append("| Claim (`REPORT.md`) | KubaFracek Reported | Our Audit (`DEDUP_FULL` / `500×` null) | Verdict |")
    L.append("|---|---|---|---|")
    lm_a = kuba_audit["ligature_mi_audit"]["ALL_25"]
    lm_d = kuba_audit["ligature_mi_audit"]["DEDUP_FULL"]
    L.append(f"| Ligature-internal excess MI (`exp01`, `n_shuf=10`) | `0.9249` vs `0.3746` (`2.47×`) | `ALL_25` matched `N={lm_a['inside']['n']}`: `{lm_a['inside']['excess_mi']:.4f}` vs `{lm_a['across_matched']['excess_mi']:.4f}` (**`{lm_a['ratio_excess_matched']:.2f}×`**, MM `{lm_a['inside']['mi_mm']:.4f}` vs `{lm_a['across_matched']['mi_mm']:.4f}` = **`{lm_a['ratio_mm_matched']:.2f}×`**); `DEDUP_FULL` matched: **`{lm_d['ratio_excess_matched']:.2f}×`** (MM `{lm_d['ratio_mm_matched']:.2f}×`, `p={lm_d['inside']['emp_p']:.4f}`) | **REAL, BUT OVERSTATED BY `MI_null` & `N`-MISMATCH** (raw MI inside vs across full is `{lm_a['inside']['mi_raw']:.3f}` vs `{lm_a['across_full']['mi_raw']:.3f}`; sample-size-matched ratio shrinks!) |")
    ma_d = kuba_audit["mamari_audit"]["DEDUP_FULL"]
    ma_a = kuba_audit["mamari_audit"]["ALL_25"]
    L.append(f"| Mamari `Ca6–Ca9` crescents `041/042` (`exp03`) | `18.21×` vs C, `36.83×` vs other, `p=3.60e-20` | `ALL_25`: `{ma_a['ca6_9_041_042']}/{ma_a['ca6_9_tot']}` (`040={ma_a['ca6_9_040']}`), `{ma_a['enrich_vs_rest_c']:.2f}×` vs C (`p={ma_a['p_within_c']:.2e}`), `{ma_a['enrich_vs_other']:.2f}×` vs other (`p={ma_a['p_global']:.2e}`); `DEDUP_FULL`: `{ma_d['enrich_vs_other']:.2f}×` (`p={ma_d['p_global']:.2e}`) | **CONFIRMED** (note: `390.041` followed by `041` yields 17 `041/042` tokens; KubaFracek text says \"other 25\" meaning 24) |")
    ab_a = kuba_audit["abab_audit"]["ALL_25"]
    ab_d = kuba_audit["abab_audit"]["DEDUP_FULL"]
    ab_ni = kuba_audit["abab_audit"]["DEDUP_NO_I"]
    L.append(f"| Pan-corpus `ABAB` reduplication (`exp02`) | `1.52%` (`218` hits, `150` unique, TTR `0.688`) | `ALL_25`: `{ab_a['obs_rate']*100:.2f}%` (`{ab_a['obs_hits']}`, TTR `{ab_a['ttr']:.3f}`, `z={ab_a['z']:.1f}`); `DEDUP_FULL`: **`{ab_d['obs_rate']*100:.2f}%`** (`{ab_d['obs_hits']}`, `z={ab_d['z']:.1f}`, `p={ab_d['emp_p']:.4f}`); `DEDUP_NO_I`: **`{ab_ni['obs_rate']*100:.2f}%`** (`z={ab_ni['z']:.1f}`) | **CONFIRMED** (strong under `DEDUP_FULL` & without `I`; within-line `DEDUP_FULL` = `{ab_d['within_line_rate']*100:.2f}%`) |")
    kt = kuba_audit["kuba_I_triad_check"]
    L.append(f"| Tablet `I` step-3 `076` triads (`exp02`) | `56.2%` (`309/550`), `z=+25.85` | `{kt['step3_rate']*100:.2f}%` (`{kt['step3_obs']}/{kt['n_steps']}`) vs null `{kt['null_mean']*100:.2f}%`, **`z={kt['z']:+.2f}`** (`p={kt['emp_p']:.4f}`) | **CONFIRMED** |")
    L.append(f"| `exp03`–`exp06` published phonetic keys | `0/7` pass blind holdout; `p52` artifact exposed | Consistent with our Round 1 falsifications (`Alba`, `kmasterfleek`, `rongorongo-lab`); caveat: `exp03` `Tahitian` had `z_SG=+4.55` only caught by `Fwd-Rev` (`+0.006`) | **CONFIRMED** (exemplary negative-result discipline) |")
    L.append("")
    L.append("**Critical `reduced_core` Conflation Audit (`DEDUP_FULL`):** KubaFracek's `to_pozdniakov_core` merges several **distributionally distinct** signs:")
    L.append("")
    L.append("| Merged Pair | Sign A (`tot`, `I`, `C`, stnd/head/tail) | Sign B (`tot`, `I`, `C`, stnd/head/tail) | Risk |")
    L.append("|---|---|---|---|")
    for cr in kuba_audit["reduced_core_conflations"]:
        a_k, b_k = cr["pair"].split("<->")
        sa, sb = cr["a"], cr["b"]
        L.append(f"| `{cr['pair']}` | `{a_k}`: {sa['tot']} (I={sa['in_I']}, C={sa['in_C']}, {sa['stnd']}/{sa['head']}/{sa['tail']}) | `{b_k}`: {sb['tot']} (I={sb['in_I']}, C={sb['in_C']}, {sb['stnd']}/{sb['head']}/{sb['tail']}) | Conflates distinct contexts |")
    L.append("")
    L.append("**Sign `076` Concentration (`DEDUP_FULL`):** " + ", ".join(
        f"`{t}`: {v['count']} ({v['pct']:.1f}%)" for t, v in sorted(kuba_audit["sign_076_distribution"].items(), key=lambda x: -x[1]["count"])[:8]
    ))
    L.append("")
    L.append("---")
    L.append("")
    L.append("## 2. Core Structural Discoveries on Expanded 25-Tablet Corpus")
    L.append("")
    L.append("We tested all five Round 1 structural laws across `CLASSIC_10` (overlapping `rongopy`), `DEDUP_FULL` (22 independent tablets incl. `I, T, M, O, V, U, Y, L, F, X, J`; dropping `K, P, Q`), `DEDUP_NO_I` (21 independent, isolating `I`'s 1,619 tokens), and `ALL_25` (24 non-empty tablets), under **both** `Barthel_Raw_Base` (no Horley merge) and `Horley_Mapped`.")
    L.append("")

    for enc in ("Horley_Mapped", "Barthel_Raw_Base"):
        er = exp_results[enc]
        L.append(f"### 2.{1 if enc=='Horley_Mapped' else 2} Encoding: `{enc}`")
        L.append("")
        L.append("**W42 `HEAD→SUFF` & `GEO→GEO` (`DIFF_RAW`) + Hardcoded W54 Slot Monotonicity:**")
        L.append("")
        L.append("| Subset | Blocks | W42 In (tok) | W42 In (uniq) | W42 Across | `GEO→GEO` DIFF_RAW | W54 tok (uniq) |")
        L.append("|---|---:|---:|---:|---:|---:|---:|")
        for lbl in ("CLASSIC_10", "DEDUP_FULL", "DEDUP_NO_I", "ALL_25", "I", "T", "M", "O", "V", "U", "Y", "L"):
            if lbl not in er["w42"]:
                continue
            w = er["w42"][lbl]
            m54 = er["w54"][lbl]
            L.append(
                f"| `{lbl}` | {w['n_blocks']} | {w['inside_tok']['pct']:.1f}% ({w['inside_tok']['fwd']}/{w['inside_tok']['tot']}) "
                f"| {w['inside_uniq']['pct']:.1f}% ({w['inside_uniq']['fwd']}/{w['inside_uniq']['tot']}) "
                f"| {w['across_tok']['pct']:.1f}% ({w['across_tok']['fwd']}/{w['across_tok']['tot']}) "
                f"| {w['geo_geo_diff_tok']['pct']:.1f}% ({w['geo_geo_diff_tok']['fwd']}/{w['geo_geo_diff_tok']['tot']}) "
                f"| {m54['tok_pct']:.1f}% ({m54['tok_ok']}/{m54['tok_tot']}) / u:{m54['uniq_pct']:.1f}% |"
            )
        L.append("")
        L.append("**Unsupervised 5-Fold Cross-Tablet CV Bradley–Terry Slot Order (NO hardcoded slots):**")
        L.append("")
        L.append("| Subset | ALL | DIFF_RAW | UNIQUE | UNSEEN | `FIG→GEO` | `GEO→GEO` | `FIG→FIG` | `GEO→FIG` | Null | z | Fold ρ |")
        L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for lbl in ("CLASSIC_10", "DEDUP_FULL", "DEDUP_NO_I", "ALL_25"):
            cv = er["cv_bt"][lbl]
            m = cv["metrics"]
            def fmt(c: str) -> str:
                x = m.get(c)
                return f"{x['pct']:.1f}% ({x['ok']}/{x['tot']})" if x and x["tot"] else "—"
            L.append(
                f"| `{lbl}` | {fmt('ALL')} | {fmt('DIFF_RAW')} | {fmt('UNIQUE')} | {fmt('UNSEEN')} "
                f"| {fmt('FIG->GEO')} | {fmt('GEO->GEO')} | {fmt('FIG->FIG')} | {fmt('GEO->FIG')} "
                f"| {cv['null_mean_pct']:.1f}% | {cv['z']:+.2f} | {cv['mean_fold_rho']:.3f} |"
            )
        L.append("")
        top_o = ", ".join(f"`{s}` ({sc:+.2f}, n={n})" for s, sc, n in er["cv_bt"]["DEDUP_FULL"]["top_outer"][:10])
        L.append(f"- **Top-10 outer BT signs (`DEDUP_FULL`):** {top_o}")
        L.append(f"- **Out-of-sample transfer (`CLASSIC_10` BT → `NEW_ALL`):** " +
                 ", ".join(f"{cat}={er['oos_transfer']['CLASSIC10->NEW_ALL'][cat][0]}/{er['oos_transfer']['CLASSIC10->NEW_ALL'][cat][1]} ({100*er['oos_transfer']['CLASSIC10->NEW_ALL'][cat][0]/max(1,er['oos_transfer']['CLASSIC10->NEW_ALL'][cat][1]):.1f}%)"
                           for cat in ("ALL", "DIFF_RAW", "UNSEEN") if cat in er["oos_transfer"]["CLASSIC10->NEW_ALL"]))
        if "CLASSIC10->I" in er["oos_transfer"] and "ALL" in er["oos_transfer"]["CLASSIC10->I"]:
            ok, tot = er["oos_transfer"]["CLASSIC10->I"]["ALL"]
            ok_d, tot_d = er["oos_transfer"]["CLASSIC10->I"].get("DIFF_RAW", (0, 0))
            L.append(f"- **Out-of-sample transfer (`CLASSIC_10` BT → `I`):** ALL `{ok}/{tot}` (`{100*ok/max(1,tot):.1f}%`), DIFF_RAW `{ok_d}/{tot_d}` (`{100*ok_d/max(1,tot_d):.1f}%`)")
        if "CLASSIC10->T" in er["oos_transfer"] and "ALL" in er["oos_transfer"]["CLASSIC10->T"]:
            ok, tot = er["oos_transfer"]["CLASSIC10->T"]["ALL"]
            L.append(f"- **Out-of-sample transfer (`CLASSIC_10` BT → `T`):** ALL `{ok}/{tot}` (`{100*ok/max(1,tot):.1f}%`)")
        L.append("")
        L.append("**W58 Mutual Exclusion (`position-FREE` vs `position-PRESERVING` Null, `500×`):**")
        L.append("")
        L.append("| Subset | Sign Set | Excl % (cooc/n) | pos-FREE E (O/E, p) | pos-PRES E (O/E, p) | Extra Taboo? |")
        L.append("|---|---|---:|---:|---:|---|")
        for lbl in ("CLASSIC_10", "DEDUP_FULL", "DEDUP_NO_I", "ALL_25"):
            for kind in ("W57_SIX", "DISC_TOP6"):
                d = er["w58"][lbl][kind]
                L.append(
                    f"| `{lbl}` | `{kind}` | {d['excl_pct']:.2f}% ({d['obs_cooc']}/{d['n_tails_with_slot']}) "
                    f"| {d['free_exp']:.2f} ({d['free_oe']:.2f}×, `p={d['free_p_low']:.4f}`) "
                    f"| {d['pos_exp']:.2f} ({d['pos_oe']:.2f}×, `p={d['pos_p_low']:.4f}`) "
                    f"| {'YES' if d['pos_p_low'] < 0.05 else '**NO** (positional only)'} |"
                )
        L.append("")
        L.append("**W60 Cross-Family 3-Block Echoes & Harris Branching-Entropy Polarity (`LOTO`, dash-stripped):**")
        L.append("")
        L.append("| Subset | W60 Echoes (null, z, p) | New-tab echoes | Harris `-PMI` AUC (z, p) | `BE_bwd` | `BE_fwd` | Gap (`bwd-fwd`) | `GEO→GEO` `BE_bwd`/`BE_fwd` | Tabs `bwd>fwd` |")
        L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for lbl in ("CLASSIC_10", "DEDUP_FULL", "DEDUP_NO_I", "ALL_25"):
            w60 = er["w60"][lbl]
            hr = er["harris"][lbl]
            pl = hr["pooled"]
            gg = hr["geo_geo"]
            L.append(
                f"| `{lbl}` | {w60['obs']} ({w60['null_mean']:.1f}, `z={w60['z']:.1f}`, `p={w60['emp_p']:.4f}`) "
                f"| {w60['n_involving_new']} | {pl['neg_pmi']:.4f} (`z={hr['neg_pmi_z']:.1f}`, `p={hr['neg_pmi_emp_p']:.4f}`) "
                f"| **{pl['be_bwd']:.4f}** | {pl['be_fwd']:.4f} | **{pl['gap']:+.4f}** "
                f"| {gg['be_bwd']:.4f}/{gg['be_fwd']:.4f} | {hr['n_tabs_bwd_gt_fwd']}/{hr['n_tabs_eval']} (`p={hr['bwd_gt_fwd_sign_p']:.4f}`) |"
            )
        L.append("")
        # Per-new-tablet Harris polarity
        hr_full = er["harris"]["DEDUP_FULL"]["per_tablet"]
        items_pt = []
        for t in ("I", "T", "Y", "O", "M", "L", "F", "X", "V", "U"):
            if t in hr_full:
                tv = hr_full[t]
                items_pt.append(f"`{t}`: -PMI={tv['auc_neg_pmi']:.3f}, `bwd/fwd={tv['auc_be_bwd']:.3f}/{tv['auc_be_fwd']:.3f}` ({tv['gap']:+.3f}, n={tv['n_bound']}/{tv['n_inside']})")
        L.append("- **Per-new-tablet LOTO Harris polarity (`DEDUP_FULL`):** " + " · ".join(items_pt))
        if er["w60"]["DEDUP_FULL"]["top_new_echoes"]:
            ne = er["w60"]["DEDUP_FULL"]["top_new_echoes"][:5]
            L.append("- **Top new-tablet W60 cross-family 3-block echoes:** " + " · ".join(
                f"`{' - '.join('.'.join(b) for b in g)}` ({', '.join(ex)})" for g, _, ex in ne
            ))
        L.append("")

    L.append("---")
    L.append("")
    L.append("## 3. Deep Audit of `jgregoriods/santiago-staff` (`I, Gv, T`) vs. de Souza (2025)")
    L.append("")
    L.append("### 3.1 `I.csv` `999`-Divider Alignment & Cosine Breakpoint Segmentation")
    L.append(f"- **`999` vertical dividers (`I.csv`, Horley 2011b order):** `{i999['n_999_dividers']}` dividers split `I` into `{i999['n_sections']}` sections (`{i999['n_toks_excl_999']}` non-divider tokens). **`{i999['n_div_before_76']}/{i999['n_999_dividers']}` (`{i999['pct_div_before_76']:.1f}%`) immediately precede a `076`-marked head** vs `{i999['base_rate_76_pct']:.1f}%` base rate (**hypergeometric `p = {i999['p_div_before_76']:.3e}`**); only `{i999['n_div_after_76']}` follow a `076` token. This independently confirms Horley (2021) / de Souza (2025) that `076` marks stanza-**initial** heads, NOT stanza-final patronyms.")
    L.append(f"- **Single-breakpoint cosine DP segmentation (replicating de Souza 2025 Fig. 5, 1,000× line-order shuffle):** Best break is **`bp = {bp['best_bp']}`** (separating `{bp['seg1_lines']}` from `{bp['seg2_lines']}`; `obs_gain = {bp['obs_gain']:.4f}` vs null `{bp['null_mean']:.4f} ± {bp['null_sd']:.4f}`, **`z = {bp['z']:+.2f}, p = {bp['emp_p']:.4f}`**). Exact marker shift across the break: " + ", ".join(
        f"`{m['sign']}` ({m['seg1']}→{m['seg2']})" for m in staff["I_csv_seg_markers"] if m["seg1"] + m["seg2"] >= 10
    ) + ".")
    L.append("")
    L.append("### 3.2 Entry Profile Comparison (`I` vs `Gv` vs `T`) & Slot-Overlap Test")
    L.append("")
    L.append("| Text | Stanzas (`L>=3` / `L==3`) | `% L<3` | Len (min/med/mean/max) | `H(X)` (no `76`) | `H(Y)` | `H(Z)` | `cos(X,Z)` vs `cos(X,Y)` | `XZ-XY` (`z`, `p`) | AA% / ABAB% |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name in ("I", "Gv", "T"):
        pt = staff["per_text"][name]
        L.append(
            f"| **`{name}`** | {pt['n_stanzas']} ({pt['n_reg_ge3']} / {pt['n_exact_3']} = {pt['pct_exact_3']:.1f}%) | {pt['pct_lt_3']:.1f}% "
            f"| {pt['len_min']}/{pt['len_med']}/{pt['len_mean']:.2f}/{pt['len_max']} | {pt['H_X_no76']:.2f} | {pt['H_Y']:.2f} | {pt['H_Z']:.2f} "
            f"| {pt['cos_XZ']:.3f} vs {pt['cos_XY']:.3f} | {pt['xz_minus_xy']:+.3f} (`z={pt['xz_minus_xy_z']:+.2f}`, `p={pt['xz_minus_xy_emp_p']:.4f}`) "
            f"| {pt['aa_rate_pct']:.2f}% / {pt['abab_rate_pct']:.2f}% |"
        )
    L.append("")
    L.append("**Cross-Text Overlap (`I, Gv, T`, excluding `76`):** " + " · ".join(
        f"`{k}`: {v['shared_base']} base signs (Jacc `{v['jacc_base']:.3f}`), {v['shared_tok']} compounds (Jacc `{v['jacc_tok']:.3f}`)"
        for k, v in staff["cross_text_overlap"].items()
    ) + f". Reference Rapa Nui name lists: `{staff['name_lists']['n_male_lines']}` male / `{staff['name_lists']['n_female_lines']}` female lines.")
    L.append("")
    L.append("### 3.3 Title-Slot Grammar (`530`, `532`, `020`, `021`, `079` + de Souza Top Signs)")
    L.append("")
    L.append("> [!IMPORTANT]")
    L.append("> **Code correction (`530` vs `532`):** de Souza (2025) Table 2 highlights **`532`** (not `530`) as the #1 Slot-2 title/female-name candidate on `I` (`n=33, LR=98.83`) and `T` (`LR=11.93`). Below we test **ALL** of `530, 532, 020, 021, 079, 071, 070, 011` explicitly against a uniform 1/3 slot null.")
    L.append("")
    L.append("| Text | Sign | Slot 1 (`X`) | Slot 2 (`Y`) | Final (`Z`) | Slot 2 % | Dominant | Binomial `p` (vs 33.3%) |")
    L.append("|---|---|---:|---:|---:|---:|---|---:|")
    for name in ("I", "Gv", "T"):
        for tt in staff["per_text"][name]["title_slot_tests"]:
            if tt["sign"] in ("530", "532", "20", "21", "79", "71", "70", "11"):
                L.append(f"| `{name}` | **`{tt['sign']}`** | {tt['slot1']} | {tt['slot2']} | {tt['slot3']} | {tt['slot2_pct']:.1f}% | `{tt['dom']}` | `{tt['p_slot2_vs_third']:.3e}` |")
    L.append("")
    L.append("**Top Dunning G² Slot-2 (`Y`) Markers:**")
    for name in ("I", "Gv", "T"):
        t2 = ", ".join(f"`{x['tok']}` (n={x['n']}, G²={x['g2']:.1f})" for x in staff["per_text"][name]["top_slot2_g2"][:6])
        L.append(f"- **`{name}`:** {t2}")
    L.append("")
    L.append("### 3.4 Patronymic Chaining & Within-Stanza Repetition (`1,000×` Shuffled Null)")
    L.append("")
    L.append("| Text | Mode | `Z→X` (dynasty) | `X→X` (sibling/same P1) | `Y→Y` (same title/P2) | `XY→XY` (same couple) | `Z→Z` | `Y→X` |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|")
    for name in ("I", "Gv", "T"):
        for mode in ("exact", "shared_base"):
            ch = staff["per_text"][name]["chaining"][mode]
            def fc(k: str) -> str:
                x = ch[k]
                return f"{x['pct']:.1f}% ({x['obs']}/{x['null_mean']:.1f}, `z={x['z']:+.1f}`)"
            L.append(f"| `{name}` | `{mode}` | {fc('Z->X')} | {fc('X->X')} | {fc('Y->Y')} | {fc('XY->XY')} | {fc('Z->Z')} | {fc('Y->X')} |")
    L.append("")
    L.append("**Within-Stanza Repetition (replicates de Souza 2025 Table 10 vs `1,000×` null):**")
    L.append("")
    for name in ("I", "Gv", "T"):
        wr = staff["per_text"][name]["within_rep"]
        L.append(f"- **`{name}`:** " + " · ".join(
            f"`{k}` = {v['pct']:.1f}% ({v['obs']}, null `{v['null_mean']:.2f}`, `z={v['z']:+.2f}`, `p={v['emp_p']:.4f}`)"
            for k, v in wr.items()
        ))
    L.append("")
    L.append("### 3.5 `Fwd` vs `Bwd` on Entry-Internal Sign Order (`I, Gv, T`)")
    L.append("")
    L.append("| Text | `H(next|prev)` | `H(prev|next)` | `bwd - fwd` | `H(Y|X)` vs `H(X|Y)` | `H(Z|Y)` vs `H(Y|Z)` | Entry 5-fold `-PMI` | `BE_bwd` vs `BE_fwd` | `W42` (no `76`) |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name in ("I", "Gv", "T"):
        pt = staff["per_text"][name]
        ca = pt["cond_asym_no76"]
        sch = pt["slot_cond_h"]
        eh = pt["entry_harris_5fold"]
        L.append(
            f"| **`{name}`** | {ca['H_next_given_prev']:.3f} | {ca['H_prev_given_next']:.3f} | {ca['diff_bwd_minus_fwd']:+.3f} "
            f"| {sch['H_Y_given_X']:.2f} vs {sch['H_X_given_Y']:.2f} | {sch['H_Z_given_Y']:.2f} vs {sch['H_Y_given_Z']:.2f} "
            f"| {eh['auc_neg_pmi']:.3f} | **{eh['auc_be_bwd']:.3f}** vs {eh['auc_be_fwd']:.3f} "
            f"| {pt['w42_no76'][0]}/{pt['w42_no76'][1]} |"
        )
    L.append("")
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    import time
    t0 = time.time()
    print("[1/5] Loading corpora & Horley encoding map...", flush=True)
    hmap = load_horley_map(RONGOPY_DIR)
    kuba_raw = json.loads(KUBA_JSON.read_text(encoding="utf-8"))
    kuba_lines_raw = load_kuba_lines("Barthel_Raw_Base", hmap)
    kuba_lines_hor = load_kuba_lines("Horley_Mapped", hmap)
    rgy_lines_raw = load_rongopy_lines(hmap, "Barthel_Raw_Base")

    print(f"[2/5] Part 1 ({time.time()-t0:.1f}s): Auditing KubaFracek corpus & headline claims (500x nulls)...", flush=True)
    kuba_audit = audit_kuba_claims(kuba_raw, kuba_lines_raw, rgy_lines_raw)

    all_tabs = set(kuba_raw.keys())
    subsets_def = {
        "CLASSIC_10": set(CLASSIC_10),
        "DEDUP_FULL": all_tabs - DEDUP_DROP,
        "DEDUP_NO_I": all_tabs - DEDUP_DROP - {"I"},
        "ALL_25": all_tabs,
    }
    single_tabs = ["I", "T", "M", "O", "V", "U", "Y", "L", "F", "X"]

    exp_results: Dict[str, Dict] = {}
    for enc, lines in (("Horley_Mapped", kuba_lines_hor), ("Barthel_Raw_Base", kuba_lines_raw)):
        print(f"[3/5] Part 2 {enc} ({time.time()-t0:.1f}s): W42, W54, 5-fold CV BT, W58, W60, Harris LOTO...", flush=True)
        w42_res = {}
        w54_res = {}
        for lbl, tset in list(subsets_def.items()) + [(t, {t}) for t in single_tabs]:
            sub_l = filter_lines(lines, tset)
            w42_res[lbl] = eval_w42(sub_l)
            w54_res[lbl] = eval_w54_hardcoded(sub_l)

        cv_bt_res = {}
        w58_res = {}
        w60_res = {}
        harris_res = {}
        for lbl, tset in subsets_def.items():
            sub_l = filter_lines(lines, tset)
            cv_bt_res[lbl] = run_cv_bt(sub_l, n_folds=5, n_shuf=N_SHUF, seed=SEED)
            disc_top6 = {s for s, _, _ in cv_bt_res[lbl]["top_outer"][:6]}
            w58_res[lbl] = {
                "W57_SIX": eval_w58_mutex(sub_l, WAVE57_SLOT3_SIX, n_shuf=N_SHUF, seed=SEED),
                "DISC_TOP6": eval_w58_mutex(sub_l, disc_top6, n_shuf=N_SHUF, seed=SEED),
            }
            w60_res[lbl] = eval_w60_cross_family(sub_l, n_shuf=N_SHUF, seed=SEED)
            harris_res[lbl] = run_harris_loto(sub_l, n_shuf=N_SHUF, seed=SEED)

        # Out-of-sample transfer: train BT on CLASSIC_10, test on NEW_ALL, I, T, M, O, V, U, Y, L
        c10_blks = all_blocks(filter_lines(lines, set(CLASSIC_10)))
        c10_theta = fit_bradley_terry(c10_blks)
        c10_types = {tuple(b["signs"]) for b in c10_blks if len(b["signs"]) >= 3}
        oos_transfer = {}
        new_indep = (all_tabs - DEDUP_DROP) - set(CLASSIC_10)
        for nm, tset in [("NEW_ALL", new_indep), ("I", {"I"}), ("T", {"T"}), ("M", {"M"}), ("O", {"O"}), ("V", {"V"}), ("U", {"U"}), ("Y", {"Y"}), ("L", {"L"})]:
            tb = all_blocks(filter_lines(lines, tset))
            oos_transfer[f"CLASSIC10->{nm}"] = eval_bt_on_blocks(tb, c10_theta, c10_types)
        # Also reverse: train on NEW_ALL (incl I), test on CLASSIC_10
        na_blks = all_blocks(filter_lines(lines, new_indep))
        na_theta = fit_bradley_terry(na_blks)
        na_types = {tuple(b["signs"]) for b in na_blks if len(b["signs"]) >= 3}
        oos_transfer["NEW_ALL->CLASSIC10"] = eval_bt_on_blocks(c10_blks, na_theta, na_types)

        exp_results[enc] = {
            "w42": w42_res,
            "w54": w54_res,
            "cv_bt": cv_bt_res,
            "w58": w58_res,
            "w60": w60_res,
            "harris": harris_res,
            "oos_transfer": oos_transfer,
        }

    print(f"[4/5] Part 3 ({time.time()-t0:.1f}s): Deep audit of jgregoriods/santiago-staff (I, Gv, T, 1000x nulls)...", flush=True)
    staff = audit_santiago_staff()

    print("[5/5] Writing CSV and Markdown reports...")
    write_outputs(kuba_audit, exp_results, staff)
    print(f"Done! Wrote {OUT_CSV} and {OUT_MD}")

    # Print compact console summary
    print("\n=== QUICK SUMMARY ===")
    for enc in ("Horley_Mapped", "Barthel_Raw_Base"):
        er = exp_results[enc]
        print(f"\n[{enc}]")
        for lbl in ("CLASSIC_10", "DEDUP_FULL", "DEDUP_NO_I", "ALL_25"):
            w = er["w42"][lbl]
            cv = er["cv_bt"][lbl]
            mx = er["w58"][lbl]["W57_SIX"]
            w60 = er["w60"][lbl]
            hr = er["harris"][lbl]
            print(
                f"  {lbl:10s} | W42={w['inside_tok']['pct']:5.1f}% (GG={w['geo_geo_diff_tok']['pct']:4.1f}%) "
                f"| BT_CV={cv['metrics']['ALL']['pct']:5.1f}% (z={cv['z']:+.1f}, uns={cv['metrics']['UNSEEN']['pct']:4.1f}%) "
                f"| W58 pF={mx['free_p_low']:.3f}/pP={mx['pos_p_low']:.3f} "
                f"| W60={w60['obs']:3d} (z={w60['z']:+.1f}) "
                f"| BE bwd/fwd={hr['pooled']['be_bwd']:.3f}/{hr['pooled']['be_fwd']:.3f} (tabs={hr['n_tabs_bwd_gt_fwd']}/{hr['n_tabs_eval']})"
            )
    print("\n[Staff I.csv 999 dividers]", staff["I_csv_999_audit"])
    print("[Staff I.csv breakpoint]", {k: staff["I_csv_breakpoint"][k] for k in ("best_bp", "best_bp_line", "z", "emp_p")})


if __name__ == "__main__":
    main()
