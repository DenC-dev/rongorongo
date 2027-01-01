#!/usr/bin/env python3
"""
rerun_waves_dedup_audit.py — Reproducible Deduplicated & Graphic-Stratified Audit
Re-runs Waves 42, 54, 56, 57, 58, 59, and 60 (plus ABAB/AA typology comparison)
directly from the public Horley (2021) / rongopy 13-tablet raw CSV corpus and
archaic Old Rapa Nui kaikai chants.

Usage:
  python3 scripts/rerun_waves_dedup_audit.py --rongopy /path/to/rongopy

Four mandatory controls added beyond the original Wave 42-60 reports:
  1. ALL_13 vs. DEDUP_10 (drops parallel copies P, Q from H-P-Q and K from G-K)
  2. UNIQUE_TYPES (each distinct compound block counted ONCE, eliminating formula inflation)
  3. GRAPHIC_STRATIFIED (separates FIG->GEO from pure GEO->GEO pairs to test big-figure bias)
  4. Exact Monte Carlo / permutation nulls (zero external dependencies; pure Python stdlib)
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
from typing import Dict, List, Sequence, Tuple

# Wave 41 & Wave 54 sets (Horley 2021 IDs)
LEFT_LOCKS = {"200", "600", "4", "381", "66", "226", "290", "45", "60", "260", "270", "67", "739", "230"}
RIGHT_LOCKS = {"6", "10", "3", "9", "62", "61", "63", "69", "74", "52", "76", "678", "77", "711", "999", "770"}

SLOT1_INNER = {"270", "200", "600", "1", "256", "9"}
SLOT2_MEDIAL = {"6", "10", "61", "62"}
SLOT3_OUTER = {"3", "76", "5", "74", "711", "8", "52", "63"}
WAVE57_SLOT3_SIX = {"3", "76", "52", "8", "63", "5"}
WAVE58_CORE_11 = ["3", "10", "6", "40", "9", "1", "63", "76", "8", "52", "5"]

# Known parallel families (drop copies P, Q, K to retain 10 independent tablets)
DEDUP_DROP = {"P", "Q", "K"}
KNOWN_FAMILIES = [frozenset({"H", "P", "Q"}), frozenset({"G", "K"})]

# Wave 57B Metoro 23 picture-words (Horley IDs)
METORO_23 = [
    ("3", "maro"), ("9", "ragi"), ("76", "raua"), ("1", "henua"),
    ("52", "matagi"), ("8", "ahi"), ("63", "toki"), ("40", "marama"),
    ("5", "tea/hau"), ("2a", "mata"), ("678", "vaero"), ("2", "maitaki"),
    ("7", "rei"), ("77", "haati"), ("381", "kiore"), ("60", "vae"),
    ("522", "ariki"), ("280", "honu"), ("25", "pure"), ("67", "niu"),
    ("755", "tara"), ("760", "moko/rau/hei"), ("57", "hoea"),
]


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
            # try stripping trailing variant letters one by one
            base = t
            while len(base) > 1 and base[-1].isalpha():
                base = base[:-1]
                if base in hmap:
                    val = hmap[base]
                    break
            if val is None:
                val = num if num else t
    out = [x for x in val.split() if x and x != "?" and x != "0"]
    return out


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


def side_of_line(line_id: str) -> str:
    # e.g. Aa1 -> Recto, Ab1 -> Verso; Br1 -> Recto, Bv1 -> Verso
    m = re.match(r"^[A-Z]([a-z])", line_id)
    if not m:
        return "UNK"
    ch = m.group(1)
    if ch in ("a", "r"):
        return "Recto"
    if ch in ("b", "v"):
        return "Verso"
    return "UNK"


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
                for grp in seq.split("-"):
                    grp = grp.strip()
                    if not grp:
                        continue
                    signs: List[str] = []
                    for part in re.split(r"[.:]+", grp):
                        signs.extend(map_horley(part, hmap))
                    if signs:
                        blocks.append(signs)
                if blocks:
                    lines.append({
                        "tablet": tablet,
                        "line_id": line_id,
                        "side": side_of_line(line_id),
                        "blocks": blocks,
                        "block_strs": [".".join(b) for b in blocks],
                    })
    return lines


def load_kaikai(rongopy_dir: pathlib.Path) -> Tuple[List[str], List[str]]:
    words: List[str] = []
    syls: List[str] = []
    kdir = rongopy_dir / "rapa_nui_texts"
    for fn in sorted(kdir.glob("*.txt")):
        for raw in fn.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "[" in raw or not raw.strip():
                continue
            toks = re.findall(r"[a-zA-Z]+", raw.lower())
            for w in toks:
                if len(w) >= 1:
                    words.append(w)
                    # Split into Polynesian (C)V syllables (ng digraph handled)
                    i = 0
                    while i < len(w):
                        if w[i] in "aeiou":
                            syls.append(w[i])
                            i += 1
                        elif w[i:i+2] == "ng" and i + 2 < len(w) and w[i+2] in "aeiou":
                            syls.append(w[i:i+3])
                            i += 3
                        elif i + 1 < len(w) and w[i+1] in "aeiou":
                            syls.append(w[i:i+2])
                            i += 2
                        else:
                            i += 1
    return words, syls


def binom_two_sided_p(k: int, n: int, p0: float = 0.5) -> float:
    if n == 0:
        return 1.0
    if k > n - k and p0 == 0.5:
        k = n - k
    # Exact log-space for small/medium n, normal approx for huge n
    if n <= 1000:
        log_denom = n * math.log(p0)
        # sum_{i=0..k} C(n, i) * 2^-n
        lg_n = math.lgamma(n + 1)
        terms = [math.exp(lg_n - math.lgamma(i + 1) - math.lgamma(n - i + 1) + log_denom) for i in range(k + 1)]
        p = 2.0 * sum(terms)
        return min(1.0, p)
    z = (k - n * p0) / math.sqrt(n * p0 * (1.0 - p0))
    return math.erfc(abs(z) / math.sqrt(2.0))


def chi2_p_approx(chi2: float, df: int) -> float:
    """Wilson-Hilferty / exact small-df approximation for chi-square survival function."""
    if df <= 0 or chi2 <= 0:
        return 1.0
    if df == 1:
        return math.erfc(math.sqrt(chi2 / 2.0))
    if df == 2:
        return math.exp(-chi2 / 2.0)
    # Regularized upper incomplete gamma via series / continued fraction (accurate)
    a = df / 2.0
    x = chi2 / 2.0
    if x < a + 1.0:
        # Series for lower gamma
        s = 1.0 / a
        term = s
        for n in range(1, 200):
            term *= x / (a + n)
            s += term
            if abs(term) < abs(s) * 1e-12:
                break
        lower = s * math.exp(-x + a * math.log(x) - math.lgamma(a))
        return max(0.0, min(1.0, 1.0 - lower))
    else:
        # Lentz continued fraction for upper gamma
        b = x + 1.0 - a
        c = 1.0 / 1e-30
        d = 1.0 / b
        h = d
        for i in range(1, 200):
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


def entropy_stats(tokens: Sequence[str], seed: int = 42) -> Dict[str, float]:
    n = len(tokens)
    cnt = Counter(tokens)
    v = len(cnt)
    h1 = -sum((c / n) * math.log2(c / n) for c in cnt.values())
    bigrams = Counter(zip(tokens[:-1], tokens[1:]))
    nb = sum(bigrams.values())
    h2 = -sum((c / nb) * math.log2(c / cnt[a]) for (a, _), c in bigrams.items()) if nb else 0.0
    adj_rep = sum(1 for a, b in zip(tokens[:-1], tokens[1:]) if a == b) / max(1, n - 1)
    aa = sum(1 for i in range(n - 1) if tokens[i] == tokens[i + 1]) * 1000.0 / max(1, n)
    abab = sum(
        1 for i in range(n - 3)
        if tokens[i] == tokens[i + 2] and tokens[i + 1] == tokens[i + 3] and tokens[i] != tokens[i + 1]
    ) * 1000.0 / max(1, n)
    # Heaps beta via log-log OLS over 20 checkpoints
    xs, ys = [], []
    seen = set()
    step = max(1, n // 20)
    for idx, t in enumerate(tokens, 1):
        seen.add(t)
        if idx % step == 0 or idx == n:
            xs.append(math.log(idx))
            ys.append(math.log(len(seen)))
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    beta = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / max(1e-12, sum((x - mx) ** 2 for x in xs))
    # Mean TTR@1000 over 50 random contiguous windows
    rng = random.Random(seed)
    if n >= 1000:
        ttrs = [len(set(tokens[s:s + 1000])) / 1000.0 for s in (rng.randint(0, n - 1000) for _ in range(50))]
        ttr1k = sum(ttrs) / len(ttrs)
    else:
        ttr1k = v / max(1, n)
    return {
        "N": n, "V": v, "heaps_beta": round(beta, 3),
        "H1": round(h1, 3), "H2": round(h2, 3),
        "H2_over_H1": round(h2 / h1, 3) if h1 else 0.0,
        "adj_rep_pct": round(100.0 * adj_rep, 2),
        "AA_per_1k": round(aa, 2), "ABAB_per_1k": round(abab, 2),
        "TTR_1k": round(ttr1k, 3),
    }


def wave42_directionality(lines: List[Dict], unique_blocks_only: bool = False) -> Dict:
    counts = defaultdict(lambda: [0, 0])  # category -> [LR, RL]
    seen_blocks = set()
    for ln in lines:
        bs = ln["blocks"]
        for b in bs:
            if unique_blocks_only:
                key = tuple(b)
                if key in seen_blocks:
                    continue
                seen_blocks.add(key)
            for i in range(len(b) - 1):
                a, c = b[i], b[i + 1]
                cat = f"{sign_class(a)}->{sign_class(c)}"
                if a in LEFT_LOCKS and c in RIGHT_LOCKS:
                    counts["IN_ALL"][0] += 1
                    counts[f"IN_{cat}"][0] += 1
                elif a in RIGHT_LOCKS and c in LEFT_LOCKS:
                    counts["IN_ALL"][1] += 1
                    # classify by canonical pair (head/suff role)
                    cat_rev = f"{sign_class(c)}->{sign_class(a)}"
                    counts[f"IN_{cat_rev}"][1] += 1
        if not unique_blocks_only:
            for i in range(len(bs) - 1):
                a, c = bs[i][-1], bs[i + 1][0]
                if a in LEFT_LOCKS and c in RIGHT_LOCKS:
                    counts["ACROSS_ALL"][0] += 1
                elif a in RIGHT_LOCKS and c in LEFT_LOCKS:
                    counts["ACROSS_ALL"][1] += 1
    out = {}
    for k, (lr, rl) in sorted(counts.items()):
        tot = lr + rl
        out[k] = {
            "lr": lr, "rl": rl, "n": tot,
            "lr_pct": round(100.0 * lr / tot, 1) if tot else None,
            "p": binom_two_sided_p(lr, tot),
        }
    return out


def wave54_template(lines: List[Dict], unique_blocks_only: bool = False) -> Dict:
    slot_pos = defaultdict(lambda: [0, 0])  # sign -> [inner, outer]
    pair_cnt = Counter()
    seen = set()
    n_l3 = 0
    for ln in lines:
        for b in ln["blocks"]:
            if len(b) < 3:
                continue
            if unique_blocks_only:
                key = tuple(b)
                if key in seen:
                    continue
                seen.add(key)
            n_l3 += 1
            tail = b[1:]
            # Count inner (first suffix) vs outer (last suffix) when tail len >= 2
            slot_pos[tail[0]][0] += 1
            slot_pos[tail[-1]][1] += 1
            for i in range(len(tail)):
                for j in range(i + 1, len(tail)):
                    if tail[i] != tail[j]:
                        pair_cnt[(tail[i], tail[j])] += 1

    def slot_of(s: str) -> int:
        if s in SLOT1_INNER:
            return 1
        if s in SLOT2_MEDIAL:
            return 2
        if s in SLOT3_OUTER:
            return 3
        return 0

    s1_s3_ok, s1_s3_viol = 0, 0
    s1_s3_by_class = defaultdict(lambda: [0, 0])
    for (a, b), cnt in pair_cnt.items():
        sa, sb = slot_of(a), slot_of(b)
        if sa and sb and sa != sb:
            cls = f"{sign_class(a)}->{sign_class(b)}"
            if sa < sb:
                s1_s3_ok += cnt
                s1_s3_by_class[cls][0] += cnt
            else:
                s1_s3_viol += cnt
                s1_s3_by_class[cls][1] += cnt

    key_pairs = [("6", "3"), ("1", "3"), ("200", "6"), ("9", "5"), ("6", "74"), ("200", "10"), ("10", "3")]
    pair_results = {}
    for a, b in key_pairs:
        fwd = pair_cnt[(a, b)]
        rev = pair_cnt[(b, a)]
        tot = fwd + rev
        pair_results[f"{a}->{b}"] = {
            "fwd": fwd, "rev": rev,
            "pct": round(100.0 * fwd / tot, 1) if tot else None,
            "p": binom_two_sided_p(fwd, tot),
        }

    return {
        "n_l3": n_l3,
        "sign_3_in_out": tuple(slot_pos["3"]),
        "sign_3_p": binom_two_sided_p(slot_pos["3"][0], sum(slot_pos["3"])),
        "sign_76_in_out": tuple(slot_pos["76"]),
        "sign_76_p": binom_two_sided_p(slot_pos["76"][0], sum(slot_pos["76"])),
        "slot_order_ok": s1_s3_ok,
        "slot_order_viol": s1_s3_viol,
        "slot_order_pct": round(100.0 * s1_s3_ok / max(1, s1_s3_ok + s1_s3_viol), 1),
        "slot_order_p": binom_two_sided_p(s1_s3_ok, s1_s3_ok + s1_s3_viol),
        "slot_order_by_class": {k: (v[0], v[1], round(100.0 * v[0] / max(1, sum(v)), 1)) for k, v in sorted(s1_s3_by_class.items())},
        "key_pairs": pair_results,
    }


def wave56_tablet_d(lines: List[Dict]) -> Dict:
    groups = {
        "D_rongopy": [ln for ln in lines if ln["tablet"] == "D"],
        "A_Tahua": [ln for ln in lines if ln["tablet"] == "A"],
        "C_Mamari": [ln for ln in lines if ln["tablet"] == "C"],
        "G_SmallSantiago": [ln for ln in lines if ln["tablet"] == "G"],
        "Q_SmallStPete": [ln for ln in lines if ln["tablet"] == "Q"],
        "OTHER_8_INDEP": [ln for ln in lines if ln["tablet"] not in {"D", "A", "C", "G", "Q", "P", "K"}],
    }
    res = {}
    for name, sub in groups.items():
        w42 = wave42_directionality(sub)
        w54 = wave54_template(sub)
        in_all = w42.get("IN_ALL", {"lr": 0, "rl": 0, "lr_pct": None, "p": 1.0})
        res[name] = {
            "n_compounds": sum(1 for ln in sub for b in ln["blocks"] if len(b) >= 2),
            "n_l3": w54["n_l3"],
            "lr": in_all["lr"], "rl": in_all["rl"], "lr_pct": in_all["lr_pct"], "lr_p": in_all["p"],
            "slot_ok": w54["slot_order_ok"], "slot_viol": w54["slot_order_viol"], "slot_pct": w54["slot_order_pct"],
        }
    return res


def wave57b_rebus(lines: List[Dict]) -> List[Dict]:
    standalone = Counter()
    outer = Counter()
    heads_by_outer = defaultdict(set)
    for ln in lines:
        for b in ln["blocks"]:
            if len(b) == 1:
                standalone[b[0]] += 1
            else:
                h, o = b[0], b[-1]
                outer[o] += 1
                heads_by_outer[o].add(h)
    rows = []
    for sign, word in METORO_23:
        n_heads = len(heads_by_outer[sign])
        cls = "DUAL_REBUS_OR_GRAMMATICALIZED" if n_heads >= 15 else ("MODERATE_AFFIX" if n_heads >= 8 else "PURE_LOGOGRAM_ROOT")
        rows.append({
            "sign": sign, "word": word,
            "standalone": standalone[sign], "outer": outer[sign],
            "distinct_heads": n_heads, "is_slot3": sign in SLOT3_OUTER,
            "class": cls,
        })
    return rows


def wave58_paradigm(lines: List[Dict], n_shuffles: int = 500) -> Dict:
    # 1. Mutual exclusion across the 6 Wave 57 Slot-3 outer suffixes
    s6 = sorted(WAVE57_SLOT3_SIX)
    cooccur = Counter()
    total_outer_6 = 0
    for ln in lines:
        for b in ln["blocks"]:
            if len(b) < 2:
                continue
            tail = b[1:]
            if tail[-1] in WAVE57_SLOT3_SIX:
                total_outer_6 += 1
            present = sorted(set(t for t in tail if t in WAVE57_SLOT3_SIX))
            for i in range(len(present)):
                for j in range(i + 1, len(present)):
                    cooccur[(present[i], present[j])] += 1
    n_pairs = len(s6) * (len(s6) - 1) // 2
    zero_pairs = n_pairs - len(cooccur)
    cooccur_events = sum(cooccur.values())

    # 2. d=1 and d=2 concord for core 11 suffixes
    line_outers = [[b[-1] if len(b) >= 2 else None for b in ln["blocks"]] for ln in lines]
    obs_d1, obs_d2 = Counter(), Counter()
    for lo in line_outers:
        for i in range(len(lo) - 1):
            if lo[i] and lo[i] == lo[i + 1]:
                obs_d1[lo[i]] += 1
        for i in range(len(lo) - 2):
            if lo[i] and lo[i] == lo[i + 2]:
                obs_d2[lo[i]] += 1
    rng = random.Random(42)
    null_d1 = defaultdict(list)
    null_d2 = defaultdict(list)
    for _ in range(n_shuffles):
        sd1, sd2 = Counter(), Counter()
        for lo in line_outers:
            cp = list(lo)
            rng.shuffle(cp)
            for i in range(len(cp) - 1):
                if cp[i] and cp[i] == cp[i + 1]:
                    sd1[cp[i]] += 1
            for i in range(len(cp) - 2):
                if cp[i] and cp[i] == cp[i + 2]:
                    sd2[cp[i]] += 1
        for s in WAVE58_CORE_11:
            null_d1[s].append(sd1[s])
            null_d2[s].append(sd2[s])

    concord = {}
    for s in WAVE58_CORE_11:
        m1 = sum(null_d1[s]) / n_shuffles
        sd1 = math.sqrt(sum((x - m1) ** 2 for x in null_d1[s]) / n_shuffles) or 1e-9
        m2 = sum(null_d2[s]) / n_shuffles
        sd2 = math.sqrt(sum((x - m2) ** 2 for x in null_d2[s]) / n_shuffles) or 1e-9
        concord[s] = {
            "d1": obs_d1[s], "d1_z": round((obs_d1[s] - m1) / sd1, 2),
            "d2": obs_d2[s], "d2_z": round((obs_d2[s] - m2) / sd2, 2),
        }
    return {
        "n_pairs": n_pairs,
        "zero_pairs": zero_pairs,
        "cooccur_events": cooccur_events,
        "total_outer_6": total_outer_6,
        "excl_pct": round(100.0 * (1.0 - cooccur_events / max(1, total_outer_6)), 2),
        "cooccur_detail": {f"{a}+{b}": c for (a, b), c in sorted(cooccur.items())},
        "concord": concord,
    }


def wave59_genre_shift(lines: List[Dict]) -> Dict:
    genres = ["NARRATIVE_PROSE", "PARALLEL_COUPLET_HYMN", "RITUAL_CHANT_3", "INANIMATE_INVENTORY_10", "ANIMATE_ROSTER_76"]
    counts = {"Recto": Counter(), "Verso": Counter()}
    for ln in lines:
        if ln["side"] not in ("Recto", "Verso"):
            continue
        bs = ln["block_strs"]
        n = len(bs)
        outs = Counter(b[-1] for b in ln["blocks"] if len(b) >= 2)
        rep = (
            sum(1 for i in range(n - 1) if bs[i] == bs[i + 1])
            + sum(1 for i in range(n - 2) if bs[i] == bs[i + 2])
        ) / max(1, n - 1)
        if outs["76"] / n >= 0.08:
            g = "ANIMATE_ROSTER_76"
        elif outs["3"] / n >= 0.08:
            g = "RITUAL_CHANT_3"
        elif outs["10"] / n >= 0.08:
            g = "INANIMATE_INVENTORY_10"
        elif rep >= 0.12:
            g = "PARALLEL_COUPLET_HYMN"
        else:
            g = "NARRATIVE_PROSE"
        counts[ln["side"]][g] += 1
    table = [[counts["Recto"][g] for g in genres], [counts["Verso"][g] for g in genres]]
    chi2, df, p = chi2_independence(table)
    return {
        "genres": genres,
        "Recto": [counts["Recto"][g] for g in genres],
        "Verso": [counts["Verso"][g] for g in genres],
        "chi2": round(chi2, 2), "df": df, "p": round(p, 4),
    }


def same_family(t1: str, t2: str) -> bool:
    if t1 == t2:
        return True
    for fam in KNOWN_FAMILIES:
        if t1 in fam and t2 in fam:
            return True
    return False


def wave60_cross_family_echoes(lines: List[Dict], n_shuffles: int = 200) -> Dict:
    # Build 3-block shingles per tablet
    by_tab = defaultdict(set)
    tab_blocks = defaultdict(list)
    for ln in lines:
        t = ln["tablet"]
        bs = ln["block_strs"]
        tab_blocks[t].extend(bs)
        for i in range(len(bs) - 2):
            by_tab[t].add(tuple(bs[i:i + 3]))

    tabs = sorted(by_tab.keys())
    pair_hits = {}
    total_cross = 0
    for i in range(len(tabs)):
        for j in range(i + 1, len(tabs)):
            t1, t2 = tabs[i], tabs[j]
            if same_family(t1, t2):
                continue
            shared = len(by_tab[t1] & by_tab[t2])
            if shared:
                pair_hits[f"{t1}<->{t2}"] = shared
                total_cross += shared

    # Within-tablet block-order shuffle null (preserves each tablet's exact block frequencies)
    rng = random.Random(42)
    nulls = []
    for _ in range(n_shuffles):
        s_tab = {}
        for t in tabs:
            cp = list(tab_blocks[t])
            rng.shuffle(cp)
            s_tab[t] = set(tuple(cp[k:k + 3]) for k in range(len(cp) - 2))
        tot = 0
        for i in range(len(tabs)):
            for j in range(i + 1, len(tabs)):
                if not same_family(tabs[i], tabs[j]):
                    tot += len(s_tab[tabs[i]] & s_tab[tabs[j]])
        nulls.append(tot)
    mean_n = sum(nulls) / n_shuffles
    sd_n = math.sqrt(sum((x - mean_n) ** 2 for x in nulls) / n_shuffles) or 1e-9
    p = (1 + sum(1 for x in nulls if x >= total_cross)) / (n_shuffles + 1)
    top = sorted(pair_hits.items(), key=lambda kv: -kv[1])[:8]
    return {
        "n_tablets": len(tabs),
        "cross_family_3gram_types": total_cross,
        "null_mean": round(mean_n, 2),
        "null_sd": round(sd_n, 2),
        "z": round((total_cross - mean_n) / sd_n, 2),
        "p": round(p, 4),
        "top_pairs": top,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rongopy", type=pathlib.Path, required=True)
    ap.add_argument("--out-csv", type=pathlib.Path, default=None)
    ap.add_argument("--out-json", type=pathlib.Path, default=None)
    args = ap.parse_args()

    hmap = load_horley_map(args.rongopy)
    all13 = load_corpus(args.rongopy, hmap)
    dedup10 = [ln for ln in all13 if ln["tablet"] not in DEDUP_DROP]
    kaikai_words, kaikai_syls = load_kaikai(args.rongopy)

    all13_blocks = [b for ln in all13 for b in ln["block_strs"]]
    dedup10_blocks = [b for ln in dedup10 for b in ln["block_strs"]]
    all13_atoms = [s for ln in all13 for b in ln["blocks"] for s in b]
    dedup10_atoms = [s for ln in dedup10 for b in ln["blocks"] for s in b]

    summary = {
        "corpus": {
            "ALL_13_lines": len(all13),
            "ALL_13_blocks": len(all13_blocks),
            "ALL_13_atoms": len(all13_atoms),
            "DEDUP_10_lines": len(dedup10),
            "DEDUP_10_blocks": len(dedup10_blocks),
            "DEDUP_10_atoms": len(dedup10_atoms),
            "dropped_copies": sorted(DEDUP_DROP),
        },
        "wave42": {
            "ALL_13": wave42_directionality(all13, unique_blocks_only=False),
            "DEDUP_10": wave42_directionality(dedup10, unique_blocks_only=False),
            "UNIQUE_TYPES_DEDUP_10": wave42_directionality(dedup10, unique_blocks_only=True),
        },
        "wave54": {
            "ALL_13": wave54_template(all13, unique_blocks_only=False),
            "DEDUP_10": wave54_template(dedup10, unique_blocks_only=False),
            "UNIQUE_TYPES_DEDUP_10": wave54_template(dedup10, unique_blocks_only=True),
        },
        "wave56": wave56_tablet_d(all13),
        "wave57a_typology": {
            "RR_blocks_ALL_13": entropy_stats(all13_blocks),
            "RR_blocks_DEDUP_10": entropy_stats(dedup10_blocks),
            "RR_atoms_ALL_13": entropy_stats(all13_atoms),
            "RR_atoms_DEDUP_10": entropy_stats(dedup10_atoms),
            "Kaikai_words": entropy_stats(kaikai_words),
            "Kaikai_syls": entropy_stats(kaikai_syls),
        },
        "wave57b_rebus": {
            "ALL_13": wave57b_rebus(all13),
            "DEDUP_10": wave57b_rebus(dedup10),
        },
        "wave58": {
            "ALL_13": wave58_paradigm(all13, n_shuffles=500),
            "DEDUP_10": wave58_paradigm(dedup10, n_shuffles=500),
        },
        "wave59": {
            "ALL_13": wave59_genre_shift(all13),
            "DEDUP_10": wave59_genre_shift(dedup10),
        },
        "wave60": {
            "ALL_13": wave60_cross_family_echoes(all13, n_shuffles=200),
            "DEDUP_10": wave60_cross_family_echoes(dedup10, n_shuffles=200),
        },
    }

    if args.out_json:
        args.out_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Flatten key rows to CSV for easy audit & README verification
    csv_rows = []
    def add(wave, control, metric, value, detail):
        csv_rows.append({"wave": wave, "control": control, "metric": metric, "value": value, "detail": detail})

    for ctrl, res in summary["wave42"].items():
        for k, v in res.items():
            add("W42", ctrl, k, f"{v['lr_pct']}%", f"LR={v['lr']},RL={v['rl']},p={v['p']:.3e}")
    for ctrl, res in summary["wave54"].items():
        add("W54", ctrl, "slot_order_monotonic", f"{res['slot_order_pct']}%", f"ok={res['slot_order_ok']},viol={res['slot_order_viol']},p={res['slot_order_p']:.3e}")
        add("W54", ctrl, "sign_3_in_out", f"{res['sign_3_in_out']}", f"p={res['sign_3_p']:.3e}")
        for cls, (ok, viol, pct) in res["slot_order_by_class"].items():
            add("W54", ctrl, f"slot_order_{cls}", f"{pct}%", f"ok={ok},viol={viol}")
        for pk, pv in res["key_pairs"].items():
            add("W54", ctrl, f"pair_{pk}", f"{pv['pct']}%", f"fwd={pv['fwd']},rev={pv['rev']},p={pv['p']:.3e}")
    for grp, v in summary["wave56"].items():
        add("W56", grp, "HEAD_to_SUFF", f"{v['lr_pct']}%", f"n={v['n_compounds']},LR={v['lr']},RL={v['rl']},p={v['lr_p']:.3e},slot={v['slot_ok']}/{v['slot_ok']+v['slot_viol']}")
    for name, v in summary["wave57a_typology"].items():
        add("W57A", name, "H2_over_H1", v["H2_over_H1"], f"N={v['N']},V={v['V']},beta={v['heaps_beta']},TTR1k={v['TTR_1k']},AdjRep={v['adj_rep_pct']}%,AA={v['AA_per_1k']},ABAB={v['ABAB_per_1k']}")
    for ctrl in ("ALL_13", "DEDUP_10"):
        dual = [r for r in summary["wave57b_rebus"][ctrl] if r["class"] == "DUAL_REBUS_OR_GRAMMATICALIZED"]
        add("W57B", ctrl, "n_dual_signs_ge15_heads", len(dual), ",".join(f"{r['sign']}({r['distinct_heads']})" for r in dual))
    for ctrl, v in summary["wave58"].items():
        add("W58", ctrl, "slot3_mutual_exclusion", f"{v['excl_pct']}%", f"zero_pairs={v['zero_pairs']}/{v['n_pairs']},cooccur={v['cooccur_events']}/{v['total_outer_6']}")
        for s, cv in v["concord"].items():
            add("W58", ctrl, f"concord_{s}", f"d1_z={cv['d1_z']},d2_z={cv['d2_z']}", f"d1={cv['d1']},d2={cv['d2']}")
    for ctrl, v in summary["wave59"].items():
        add("W59", ctrl, "recto_vs_verso_chi2", f"chi2={v['chi2']},p={v['p']}", f"R={v['Recto']},V={v['Verso']}")
    for ctrl, v in summary["wave60"].items():
        add("W60", ctrl, "cross_family_3block_echoes", v["cross_family_3gram_types"], f"null={v['null_mean']}+/-{v['null_sd']},z={v['z']},p={v['p']},top={v['top_pairs'][:4]}")

    if args.out_csv:
        with args.out_csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["wave", "control", "metric", "value", "detail"])
            w.writeheader()
            w.writerows(csv_rows)

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
