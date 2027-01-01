#!/usr/bin/env python3
"""
metoro_particle_rebus_null.py — Decisive Rebus & Particle Permutation Null Test

Pure Python stdlib (zero external dependencies). Tests three structural predictions
of the phonetic-rebus / grammatical-particle hypothesis for Metoro-glossed Rongorongo
signs across ALL_13, DEDUP_10 (dropping parallel copies K, P, Q), UNIQUE_TYPES_DEDUP_10,
and Forward (Fwd) vs. Backward (Bwd) reading directions:

  (a) Phonetic & Functional-Slot Alignment Nulls (ALL 23 CMH-verified Metoro signs
      vs. full Old Rapa Nui grammatical particle inventory; 2,000 Monte Carlo shuffles):
        (a1) Phonetic similarity (exact, h-drop, normalized Levenshtein, subsequence,
             Polynesian-aware feature sim) vs. within-23 role-shuffle null AND
             lexicon-wide length-matched / unfiltered random Roussel word nulls.
        (a2) Functional-slot behavioral alignment (line position, standalone/boundary
             rate, suffix/post-content rate, d=1 & d=2 concord, Slot1/2/3 & block-end
             depth) against Old Rapa Nui kaikai chants (Fwd vs. Bwd; full 603 lines
             and deduplicated 491 unique lines).
        (a3) Joint phonetic x functional alignment null: shuffle Metoro glosses across
             the 23 signs and test whether a sign's gloss-matched particle also matches
             its behavioral profile better than chance.
        Also reports Horley sign 6 ("rima", hand/five) separately as a supplementary
        row (it is NOT part of the 23 Wave-26/57 CMH-verified Metoro set).

  (b) Roussel (1908) Homophony / Rebus Collision Rate:
        Compare the 9 DUAL_REBUS_OR_GRAMMATICALIZED signs vs. 8 PURE_LOGOGRAM_ROOT
        signs (plus 6 MODERATE_AFFIX 3-tier trend and continuous Spearman rho across
        all 23 signs) on exact headword count, vowel-collapsed headword count,
        orthography-normalized sensitivity (+ maitaki->meitaki, hoea->hoe),
        edit-distance-1 near-homophones, h-drop/vowel-collapsed collisions,
        phonological length / CV(V) syllables, and spoken kaikai frequency.

  (c) Head-Class Semantic Entropy & Frequency-Matched Controls:
        Test whether the 9 dual-function signs attach across MORE unrelated semantic
        domains than expected from raw outer-suffix frequency alone, using exact
        rarefaction / without-replacement sampling nulls (2,000 draws) AND nearest
        frequency-matched non-dual outer-suffix controls across ALL_13, DEDUP_10,
        and UNIQUE_TYPES_DEDUP_10.

Usage:
  python3 scripts/metoro_particle_rebus_null.py
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import pathlib
import random
import re
import time
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Set, Tuple

# Default paths
REPO_DIR = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongorongo")
RONGOPY_DIR = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongopy")
ROUSSEL_CSV = REPO_DIR / "data" / "ROUSSEL_1908_LEXICON_EXTRACTED.csv"
WAVE57_CSV = REPO_DIR / "data" / "WAVE57_GLOTTOGRAPHIC_AND_REBUS_AUDIT.csv"
OUT_CSV = REPO_DIR / "data" / "SWARM_REBUS_PARTICLE_NULL_TEST.csv"
OUT_JSON = REPO_DIR / "data" / "SWARM_REBUS_PARTICLE_NULL_TEST_SUMMARY.json"

SEED = 20261231
N_SHUFFLES = 2000

DEDUP_DROP = {"K", "P", "Q"}

# Wave 54 slot assignments (for descriptive Slot1/2/3 depth reporting)
SLOT1_INNER = {"270", "200", "600", "1", "256", "9"}
SLOT2_MEDIAL = {"6", "10", "61", "62"}
SLOT3_OUTER = {"3", "76", "5", "74", "711", "8", "52", "63"}

# Full Old Rapa Nui grammatical particle inventory (pre-specified, no cherry-picking)
PARTICLE_CATEGORIES: Dict[str, List[str]] = {
    "PRE_TAM": ["e", "ka", "he", "i", "kua", "ku", "ana"],
    "POST_VERBAL": ["ai", "nei", "na", "ra", "era", "mai", "atu", "hua", "mau", "hau"],
    "CASE_DET": ["te", "ko", "o", "a", "ki", "no", "na", "me", "ma", "ia", "ta"],
    "PLURAL_NUM": ["ga", "tahi", "rua", "toru", "ha", "rima", "ono", "hitu", "vau", "iva", "ahuru"],
}
ALL_PARTICLES: List[str] = []
PARTICLE_CAT_MAP: Dict[str, List[str]] = defaultdict(list)
for cat, plist in PARTICLE_CATEGORIES.items():
    for p in plist:
        PARTICLE_CAT_MAP[p].append(cat)
        if p not in ALL_PARTICLES:
            ALL_PARTICLES.append(p)

# Orthography sensitivity map for Roussel (1908) (strict vs. variant-normalized)
ROUSSEL_NORM_EXTRA: Dict[str, List[str]] = {
    "maitaki": ["maitaki", "meitaki"],
    "hoea": ["hoea", "hoe"],
}

# Supplementary sign mentioned in brief (NOT in Wave 26/57 23 CMH-verified set)
SUPP_SIGN = ("6", "rima", "SUPPLEMENTARY_NOT_IN_CMH23", False)


# ---------------------------------------------------------------------------
# Data Loading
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
                        "blocks": blocks,
                    })
    return lines


def load_wave57_metoro23(path: pathlib.Path) -> List[Dict]:
    out = []
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            glosses = [g.strip().lower() for g in row["metoro_word"].split("/") if g.strip()]
            out.append({
                "sign": row["horley_sign"].strip(),
                "metoro_word": row["metoro_word"].strip(),
                "glosses": glosses,
                "is_slot3": row["is_wave54_slot3_outer"].strip().lower() == "true",
                "classification": row["classification"].strip(),
            })
    assert len(out) == 23, f"Expected 23 Metoro signs, got {len(out)}"
    return out


def load_kaikai_lines(rongopy_dir: pathlib.Path, dedup_lines: bool = False) -> List[List[str]]:
    kdir = rongopy_dir / "rapa_nui_texts"
    lines: List[List[str]] = []
    seen: Set[Tuple[str, ...]] = set()
    for fn in sorted(kdir.glob("*.txt")):
        for raw in fn.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "[" in raw or not raw.strip():
                continue
            toks = [w.lower() for w in re.findall(r"[a-zA-Z]+", raw) if w]
            if not toks:
                continue
            if dedup_lines:
                key = tuple(toks)
                if key in seen:
                    continue
                seen.add(key)
            lines.append(toks)
    return lines


def load_roussel(path: pathlib.Path) -> Dict:
    tok_entries: Dict[str, Set[int]] = defaultdict(set)
    tok_headwords: Dict[str, Set[str]] = defaultdict(set)
    vcoll_to_toks: Dict[str, Set[str]] = defaultdict(set)
    hdrop_vcoll_to_toks: Dict[str, Set[str]] = defaultdict(set)
    tok_freq_rows = Counter()
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            eid = int(row["entry_id"])
            hw = row["french_headword"].strip().lower()
            seen_in_row = set()
            for t in row["rapanui_tokens_filtered"].split():
                tl = t.lower().strip()
                if not tl or not re.match(r"^[a-z]+$", tl):
                    continue
                tok_entries[tl].add(eid)
                tok_headwords[tl].add(hw)
                vc = collapse_vowels(tl)
                vcoll_to_toks[vc].add(tl)
                hc = collapse_vowels(strip_h(tl))
                hdrop_vcoll_to_toks[hc].add(tl)
                if tl not in seen_in_row:
                    tok_freq_rows[tl] += 1
                    seen_in_row.add(tl)
    vocab = sorted(tok_entries.keys())
    return {
        "vocab": vocab,
        "tok_entries": tok_entries,
        "tok_headwords": tok_headwords,
        "vcoll_to_toks": vcoll_to_toks,
        "hdrop_vcoll_to_toks": hdrop_vcoll_to_toks,
        "tok_freq_rows": tok_freq_rows,
    }


# ---------------------------------------------------------------------------
# String / Phonological / Statistical Utilities
# ---------------------------------------------------------------------------

def collapse_vowels(w: str) -> str:
    return re.sub(r"([aeiou])\1+", r"\1", w.lower())


def strip_h(w: str) -> str:
    return w.lower().replace("h", "")


def count_syllables(w: str) -> int:
    """Count Polynesian (C)V syllables (treating 'ng' as one consonant, each vowel as nucleus)."""
    wl = w.lower()
    # Count vowel tokens; double vowels in Rapa Nui (e.g. heenua, haati) count as 2 morae
    # Also provide vowel-collapsed syllable count separately
    return sum(1 for ch in wl if ch in "aeiou")


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]


def norm_lev_sim(a: str, b: str) -> float:
    m = max(len(a), len(b))
    if m == 0:
        return 1.0
    return 1.0 - levenshtein(a, b) / m


def is_subseq(sub: str, full: str) -> bool:
    it = iter(full)
    return all(ch in it for ch in sub)


# Polynesian phonetic substitution cost matrix (approximate articulatory distance)
VOWEL_POS = {"i": (0, 0), "e": (1, 0), "a": (2, 1), "o": (1, 2), "u": (0, 2)}
CONS_CLASS = {
    "p": ("labial", "stop"),
    "m": ("labial", "nasal"),
    "v": ("labial", "fric"),
    "t": ("coronal", "stop"),
    "n": ("coronal", "nasal"),
    "r": ("coronal", "liq"),
    "k": ("velar", "stop"),
    "g": ("velar", "nasal"),
    "h": ("glottal", "fric"),
}


def poly_char_cost(c1: str, c2: str) -> float:
    if c1 == c2:
        return 0.0
    if c1 in VOWEL_POS and c2 in VOWEL_POS:
        r1, b1 = VOWEL_POS[c1]
        r2, b2 = VOWEL_POS[c2]
        return min(1.0, 0.25 * (abs(r1 - r2) + abs(b1 - b2)))
    if c1 in CONS_CLASS and c2 in CONS_CLASS:
        p1, m1 = CONS_CLASS[c1]
        p2, m2 = CONS_CLASS[c2]
        if p1 == p2 or m1 == m2:
            return 0.55
        return 0.85
    return 1.0


def poly_phonetic_sim(a: str, b: str) -> float:
    """Weighted alignment similarity where dropping 'h' costs 0.25 and vowel-length 0.25."""
    la, lb = len(a), len(b)
    if la == 0 and lb == 0:
        return 1.0
    prev = [0.0] * (lb + 1)
    for j in range(1, lb + 1):
        cb = b[j - 1]
        ins = 0.25 if cb == "h" or (j >= 2 and b[j - 2] == cb and cb in "aeiou") else 0.85
        prev[j] = prev[j - 1] + ins
    dc_b_list = [
        0.25 if b[j - 1] == "h" or (j >= 2 and b[j - 2] == b[j - 1] and b[j - 1] in "aeiou") else 0.85
        for j in range(1, lb + 1)
    ]
    for i in range(1, la + 1):
        ca = a[i - 1]
        dc_a = 0.25 if ca == "h" or (i >= 2 and a[i - 2] == ca and ca in "aeiou") else 0.85
        curr = [0.0] * (lb + 1)
        curr[0] = prev[0] + dc_a
        for j in range(1, lb + 1):
            cb = b[j - 1]
            c_sub = prev[j - 1] + poly_char_cost(ca, cb)
            c_del = prev[j] + dc_a
            c_ins = curr[j - 1] + dc_b_list[j - 1]
            curr[j] = c_sub if (c_sub <= c_del and c_sub <= c_ins) else (c_del if c_del <= c_ins else c_ins)
        prev = curr
    return max(0.0, 1.0 - prev[lb] / max(la, lb))


def rank_values(xs: Sequence[float]) -> List[float]:
    n = len(xs)
    idx = sorted(range(n), key=lambda i: xs[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[idx[j + 1]] == xs[idx[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[idx[k]] = avg_r
        i = j + 1
    return ranks


def pearson(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx * dy)


def spearman(xs: Sequence[float], ys: Sequence[float]) -> float:
    return pearson(rank_values(xs), rank_values(ys))


def cosine(v1: Sequence[float], v2: Sequence[float]) -> float:
    n1 = math.sqrt(sum(x * x for x in v1))
    n2 = math.sqrt(sum(y * y for y in v2))
    if n1 == 0 or n2 == 0:
        return 0.0
    return sum(x * y for x, y in zip(v1, v2)) / (n1 * n2)


def zscore_matrix(rows: Dict[str, List[float]]) -> Dict[str, List[float]]:
    keys = list(rows.keys())
    if not keys:
        return {}
    dim = len(rows[keys[0]])
    out = {k: [0.0] * dim for k in keys}
    for d in range(dim):
        vals = [rows[k][d] for k in keys]
        m = sum(vals) / len(vals)
        sd = math.sqrt(sum((x - m) ** 2 for x in vals) / len(vals)) or 1.0
        for k in keys:
            out[k][d] = (rows[k][d] - m) / sd
    return out


def shannon_entropy(counts: Sequence[int]) -> float:
    tot = sum(counts)
    if tot == 0:
        return 0.0
    return -sum((c / tot) * math.log2(c / tot) for c in counts if c > 0)


def mann_whitney_perm_p(g1: Sequence[float], g2: Sequence[float], n_perm: int = 5000, seed: int = SEED) -> Dict:
    n1, n2 = len(g1), len(g2)
    pooled = list(g1) + list(g2)
    ranks = rank_values(pooled)
    r1 = sum(ranks[:n1])
    u1 = r1 - n1 * (n1 + 1) / 2.0
    u_exp = n1 * n2 / 2.0
    # Difference in means (observed)
    m1 = sum(g1) / n1
    m2 = sum(g2) / n2
    obs_diff = m1 - m2
    rng = random.Random(seed)
    idx = list(range(n1 + n2))
    ge_u = 0
    ge_m = 0
    ge_m_one = 0
    for _ in range(n_perm):
        rng.shuffle(idx)
        s1_r = sum(ranks[i] for i in idx[:n1])
        su1 = s1_r - n1 * (n1 + 1) / 2.0
        if abs(su1 - u_exp) >= abs(u1 - u_exp) - 1e-12:
            ge_u += 1
        sm1 = sum(pooled[i] for i in idx[:n1]) / n1
        sm2 = sum(pooled[i] for i in idx[n1:]) / n2
        sd = sm1 - sm2
        if abs(sd) >= abs(obs_diff) - 1e-12:
            ge_m += 1
        if sd >= obs_diff - 1e-12:
            ge_m_one += 1
    return {
        "n1": n1,
        "n2": n2,
        "mean1": round(m1, 3),
        "mean2": round(m2, 3),
        "median1": round(sorted(g1)[n1 // 2] if n1 % 2 else 0.5 * (sorted(g1)[n1 // 2 - 1] + sorted(g1)[n1 // 2]), 3),
        "median2": round(sorted(g2)[n2 // 2] if n2 % 2 else 0.5 * (sorted(g2)[n2 // 2 - 1] + sorted(g2)[n2 // 2]), 3),
        "diff_means": round(obs_diff, 3),
        "U": round(u1, 2),
        "U_exp": round(u_exp, 2),
        "p_mw_two_sided": round((ge_u + 1) / (n_perm + 1), 5),
        "p_diff_two_sided": round((ge_m + 1) / (n_perm + 1), 5),
        "p_diff_greater": round((ge_m_one + 1) / (n_perm + 1), 5),
    }


def head_class_3(sign: str) -> str:
    m = re.match(r"^(\d+)", sign)
    if not m:
        return "OTHER"
    n = int(m.group(1))
    if 1 <= n <= 199:
        return "GEO"
    if 200 <= n <= 599:
        return "ANTHRO"
    if 600 <= n <= 799:
        return "FAUNA"
    return "OTHER"


def head_class_4(sign: str) -> str:
    m = re.match(r"^(\d+)", sign)
    if not m:
        return "OTHER"
    n = int(m.group(1))
    if 1 <= n <= 199:
        return "GEO"
    if 200 <= n <= 599:
        return "ANTHRO"
    if 600 <= n <= 699:
        return "BIRD"
    if 700 <= n <= 799:
        return "FAUNA_OTHER"
    return "OTHER"


def head_class_century(sign: str) -> str:
    m = re.match(r"^(\d+)", sign)
    if not m:
        return "OTHER"
    return f"C{(int(m.group(1)) // 100) * 100}"


# ---------------------------------------------------------------------------
# Test 1(a-i): Phonetic Similarity Nulls
# ---------------------------------------------------------------------------

def best_particle_match(word: str, particles: Sequence[str]) -> Dict:
    wl = word.lower()
    wh = strip_h(wl)
    wv = collapse_vowels(wl)
    best_lev = (-1.0, "")
    best_poly = (-1.0, "")
    exact_hits = []
    hdrop_hits = []
    subseq_ge2 = []
    affix_ge2 = []
    for p in particles:
        pl = p.lower()
        if wl == pl or wv == collapse_vowels(pl):
            exact_hits.append(p)
        if wh == strip_h(pl) or collapse_vowels(wh) == collapse_vowels(strip_h(pl)):
            hdrop_hits.append(p)
        if len(pl) >= 2 and is_subseq(pl, wl):
            subseq_ge2.append(p)
        if len(pl) >= 2 and (wl.startswith(pl) or wl.endswith(pl)):
            affix_ge2.append(p)
        lv = norm_lev_sim(wl, pl)
        if lv > best_lev[0]:
            best_lev = (lv, p)
        ps = poly_phonetic_sim(wl, pl)
        if ps > best_poly[0]:
            best_poly = (ps, p)
    return {
        "word": wl,
        "exact_hits": exact_hits,
        "hdrop_hits": hdrop_hits,
        "subseq_ge2": subseq_ge2,
        "affix_ge2": affix_ge2,
        "best_lev_sim": round(best_lev[0], 4),
        "best_lev_particle": best_lev[1],
        "best_poly_sim": round(best_poly[0], 4),
        "best_poly_particle": best_poly[1],
    }


def score_sign_glosses(glosses: Sequence[str], particles: Sequence[str], mode: str = "best") -> Dict:
    matches = [best_particle_match(g, particles) for g in glosses]
    if mode == "primary":
        m = matches[0]
        return {
            "exact": 1 if m["exact_hits"] else 0,
            "hdrop": 1 if m["hdrop_hits"] else 0,
            "subseq_ge2": 1 if m["subseq_ge2"] else 0,
            "affix_ge2": 1 if m["affix_ge2"] else 0,
            "lev": m["best_lev_sim"],
            "poly": m["best_poly_sim"],
            "best_lev_particle": m["best_lev_particle"],
            "best_poly_particle": m["best_poly_particle"],
            "best_gloss": m["word"],
            "hdrop_particles": m["hdrop_hits"],
            "exact_particles": m["exact_hits"],
        }
    # mode == "best" (matches multi-gloss signs carefully; flagged separately)
    bm_lev = max(matches, key=lambda x: x["best_lev_sim"])
    bm_poly = max(matches, key=lambda x: x["best_poly_sim"])
    return {
        "exact": 1 if any(m["exact_hits"] for m in matches) else 0,
        "hdrop": 1 if any(m["hdrop_hits"] for m in matches) else 0,
        "subseq_ge2": 1 if any(m["subseq_ge2"] for m in matches) else 0,
        "affix_ge2": 1 if any(m["affix_ge2"] for m in matches) else 0,
        "lev": bm_lev["best_lev_sim"],
        "poly": bm_poly["best_poly_sim"],
        "best_lev_particle": bm_lev["best_lev_particle"],
        "best_poly_particle": bm_poly["best_poly_particle"],
        "best_gloss": bm_poly["word"],
        "hdrop_particles": sorted({p for m in matches for p in m["hdrop_hits"]}),
        "exact_particles": sorted({p for m in matches for p in m["exact_hits"]}),
    }


def run_phonetic_nulls(metoro23: List[Dict], roussel: Dict, n_shuffles: int = N_SHUFFLES) -> Dict:
    rng = random.Random(SEED + 1)
    particles = ALL_PARTICLES

    per_sign_primary = {}
    per_sign_best = {}
    for row in metoro23:
        s = row["sign"]
        per_sign_primary[s] = score_sign_glosses(row["glosses"], particles, mode="primary")
        per_sign_best[s] = score_sign_glosses(row["glosses"], particles, mode="best")

    # Supplementary sign 6 ("rima")
    supp6_score = score_sign_glosses(["rima"], particles, mode="primary")

    def agg(scores: Dict[str, Dict], signs: Sequence[str]) -> Dict[str, float]:
        n = len(signs)
        return {
            "exact": sum(scores[s]["exact"] for s in signs),
            "hdrop": sum(scores[s]["hdrop"] for s in signs),
            "subseq_ge2": sum(scores[s]["subseq_ge2"] for s in signs),
            "affix_ge2": sum(scores[s]["affix_ge2"] for s in signs),
            "mean_lev": sum(scores[s]["lev"] for s in signs) / n,
            "mean_poly": sum(scores[s]["poly"] for s in signs) / n,
        }

    all_s = [r["sign"] for r in metoro23]
    dual_s = [r["sign"] for r in metoro23 if r["classification"] == "DUAL_REBUS_OR_GRAMMATICALIZED"]
    slot3_s = [r["sign"] for r in metoro23 if r["is_slot3"]]
    pure_s = [r["sign"] for r in metoro23 if r["classification"] == "PURE_LOGOGRAM_ROOT"]

    metrics = ["exact", "hdrop", "subseq_ge2", "affix_ge2", "mean_lev", "mean_poly"]

    # Null A: Within-23 role-shuffle null (is DUAL_9 or SLOT3_6 closer to particles than random 9 or 6 of the 23?)
    def within23_null(target_signs: List[str], scores: Dict[str, Dict], k_label: str) -> Dict:
        obs = agg(scores, target_signs)
        k = len(target_signs)
        null_vals = {m: [] for m in metrics}
        for _ in range(n_shuffles):
            samp = rng.sample(all_s, k)
            a = agg(scores, samp)
            for m in metrics:
                null_vals[m].append(a[m])
        out = {}
        for m in metrics:
            nv = null_vals[m]
            mu = sum(nv) / n_shuffles
            sd = math.sqrt(sum((x - mu) ** 2 for x in nv) / n_shuffles) or 1e-9
            p_ge = (sum(1 for x in nv if x >= obs[m] - 1e-12) + 1) / (n_shuffles + 1)
            out[m] = {
                "group": k_label,
                "obs": round(obs[m], 4),
                "null_mean": round(mu, 4),
                "null_sd": round(sd, 4),
                "z": round((obs[m] - mu) / sd, 2),
                "p_ge": round(p_ge, 5),
            }
        return out

    # Null B: Lexicon-wide random Roussel words (unfiltered AND length-matched to the 23 primary Metoro glosses)
    # Pre-score every unique Roussel word once for speed
    vocab = [w for w in roussel["vocab"] if len(w) >= 2 and w not in set(particles)]
    vocab_full = [w for w in roussel["vocab"] if len(w) >= 2]
    by_len: Dict[int, List[str]] = defaultdict(list)
    for w in vocab_full:
        by_len[len(w)].append(w)

    word_scores_cache: Dict[str, Dict] = {}
    for w in vocab_full:
        word_scores_cache[w] = score_sign_glosses([w], particles, mode="primary")

    def lexicon_null(obs_stats: Dict[str, float], ref_glosses: List[str], matched_len: bool, label: str) -> Dict:
        k = len(ref_glosses)
        ref_lens = [len(g) for g in ref_glosses]
        null_vals = {m: [] for m in metrics}
        for _ in range(n_shuffles):
            if matched_len:
                samp = []
                for L in ref_lens:
                    pool = by_len.get(L) or by_len.get(L - 1) or by_len.get(L + 1) or vocab_full
                    samp.append(rng.choice(pool))
            else:
                samp = rng.sample(vocab_full, k)
            ex = sum(word_scores_cache[w]["exact"] for w in samp)
            hd = sum(word_scores_cache[w]["hdrop"] for w in samp)
            sq = sum(word_scores_cache[w]["subseq_ge2"] for w in samp)
            af = sum(word_scores_cache[w]["affix_ge2"] for w in samp)
            ml = sum(word_scores_cache[w]["lev"] for w in samp) / k
            mp = sum(word_scores_cache[w]["poly"] for w in samp) / k
            null_vals["exact"].append(ex)
            null_vals["hdrop"].append(hd)
            null_vals["subseq_ge2"].append(sq)
            null_vals["affix_ge2"].append(af)
            null_vals["mean_lev"].append(ml)
            null_vals["mean_poly"].append(mp)
        out = {}
        for m in metrics:
            nv = null_vals[m]
            mu = sum(nv) / n_shuffles
            sd = math.sqrt(sum((x - mu) ** 2 for x in nv) / n_shuffles) or 1e-9
            p_ge = (sum(1 for x in nv if x >= obs_stats[m] - 1e-12) + 1) / (n_shuffles + 1)
            out[m] = {
                "group": label,
                "obs": round(obs_stats[m], 4),
                "null_mean": round(mu, 4),
                "null_sd": round(sd, 4),
                "z": round((obs_stats[m] - mu) / sd, 2),
                "p_ge": round(p_ge, 5),
            }
        return out

    obs_all_prim = agg(per_sign_primary, all_s)
    obs_all_best = agg(per_sign_best, all_s)
    obs_dual_prim = agg(per_sign_primary, dual_s)
    obs_dual_best = agg(per_sign_best, dual_s)
    obs_slot3_prim = agg(per_sign_primary, slot3_s)
    obs_slot3_best = agg(per_sign_best, slot3_s)

    ref_all_prim = [r["glosses"][0] for r in metoro23]
    ref_dual_prim = [r["glosses"][0] for r in metoro23 if r["classification"] == "DUAL_REBUS_OR_GRAMMATICALIZED"]
    ref_slot3_prim = [r["glosses"][0] for r in metoro23 if r["is_slot3"]]

    # Also test excluding exact grammatical particles themselves (strict content-word pool)
    non_ptcl_cache = {w: word_scores_cache[w] for w in vocab}
    by_len_np: Dict[int, List[str]] = defaultdict(list)
    for w in vocab:
        by_len_np[len(w)].append(w)

    def lexicon_null_nonptcl(obs_stats: Dict[str, float], ref_glosses: List[str], label: str) -> Dict:
        k = len(ref_glosses)
        ref_lens = [len(g) for g in ref_glosses]
        null_vals = {m: [] for m in metrics}
        for _ in range(n_shuffles):
            samp = [rng.choice(by_len_np.get(L) or vocab) for L in ref_lens]
            null_vals["hdrop"].append(sum(non_ptcl_cache[w]["hdrop"] for w in samp))
            null_vals["subseq_ge2"].append(sum(non_ptcl_cache[w]["subseq_ge2"] for w in samp))
            null_vals["affix_ge2"].append(sum(non_ptcl_cache[w]["affix_ge2"] for w in samp))
            null_vals["mean_lev"].append(sum(non_ptcl_cache[w]["lev"] for w in samp) / k)
            null_vals["mean_poly"].append(sum(non_ptcl_cache[w]["poly"] for w in samp) / k)
            null_vals["exact"].append(0)
        out = {}
        for m in metrics:
            if m == "exact":
                out[m] = {
                    "group": label,
                    "obs": round(obs_stats[m], 4),
                    "null_mean": 0.0,
                    "null_sd": 0.0,
                    "z": None,
                    "p_ge": None,
                    "note": "excluded_by_construction_nonptcl_pool",
                }
                continue
            nv = null_vals[m]
            mu = sum(nv) / n_shuffles
            sd = math.sqrt(sum((x - mu) ** 2 for x in nv) / n_shuffles) or 1e-9
            p_ge = (sum(1 for x in nv if x >= obs_stats[m] - 1e-12) + 1) / (n_shuffles + 1)
            out[m] = {
                "group": label,
                "obs": round(obs_stats[m], 4),
                "null_mean": round(mu, 4),
                "null_sd": round(sd, 4),
                "z": round((obs_stats[m] - mu) / sd, 2),
                "p_ge": round(p_ge, 5),
            }
        return out

    # Leave-2-out sensitivity (dropping 8=ahi and 5=tea/hau) within remaining 21 Metoro signs
    rem21 = [s for s in all_s if s not in {"8", "5"}]
    dual7 = [s for s in dual_s if s not in {"8", "5"}]
    slot3_4 = [s for s in slot3_s if s not in {"8", "5"}]

    def leave2out_null(target_signs: List[str], scores: Dict[str, Dict], k_label: str) -> Dict:
        obs = agg(scores, target_signs)
        k = len(target_signs)
        null_vals = {m: [] for m in metrics}
        for _ in range(n_shuffles):
            samp = rng.sample(rem21, k)
            a = agg(scores, samp)
            for m in metrics:
                null_vals[m].append(a[m])
        out = {}
        for m in metrics:
            nv = null_vals[m]
            mu = sum(nv) / n_shuffles
            sd = math.sqrt(sum((x - mu) ** 2 for x in nv) / n_shuffles)
            if sd == 0.0:
                out[m] = {"group": k_label, "obs": round(obs[m], 4), "null_mean": round(mu, 4), "null_sd": 0.0, "z": 0.0, "p_ge": 1.0}
            else:
                p_ge = (sum(1 for x in nv if x >= obs[m] - 1e-12) + 1) / (n_shuffles + 1)
                out[m] = {
                    "group": k_label,
                    "obs": round(obs[m], 4),
                    "null_mean": round(mu, 4),
                    "null_sd": round(sd, 4),
                    "z": round((obs[m] - mu) / sd, 2),
                    "p_ge": round(p_ge, 5),
                }
        return out

    return {
        "per_sign_primary": per_sign_primary,
        "per_sign_best": per_sign_best,
        "supp6_rima": supp6_score,
        "within23_dual9_primary": within23_null(dual_s, per_sign_primary, "WITHIN23_DUAL9_PRIMARY"),
        "within23_dual9_best": within23_null(dual_s, per_sign_best, "WITHIN23_DUAL9_BEST"),
        "within23_slot3_primary": within23_null(slot3_s, per_sign_primary, "WITHIN23_SLOT3_PRIMARY"),
        "within23_slot3_best": within23_null(slot3_s, per_sign_best, "WITHIN23_SLOT3_BEST"),
        "leave2out_dual7_primary": leave2out_null(dual7, per_sign_primary, "LEAVE2OUT_DUAL7_PRIMARY"),
        "leave2out_dual7_best": leave2out_null(dual7, per_sign_best, "LEAVE2OUT_DUAL7_BEST"),
        "leave2out_slot3_4_best": leave2out_null(slot3_4, per_sign_best, "LEAVE2OUT_SLOT3_4_BEST"),
        "lex_all23_unfilt_primary": lexicon_null(obs_all_prim, ref_all_prim, False, "LEX_ALL23_UNFILT_PRIMARY"),
        "lex_all23_lenmatch_primary": lexicon_null(obs_all_prim, ref_all_prim, True, "LEX_ALL23_LENMATCH_PRIMARY"),
        "lex_dual9_lenmatch_best": lexicon_null(obs_dual_best, ref_dual_prim, True, "LEX_DUAL9_LENMATCH_BEST"),
        "lex_slot3_lenmatch_best": lexicon_null(obs_slot3_best, ref_slot3_prim, True, "LEX_SLOT3_LENMATCH_BEST"),
        "lex_slot3_nonptcl_lenmatch_best": lexicon_null_nonptcl(obs_slot3_best, ref_slot3_prim, "LEX_SLOT3_NONPTCL_LENMATCH_BEST"),
        "obs_pure8_primary": {k: round(v, 4) for k, v in agg(per_sign_primary, pure_s).items()},
        "obs_dual9_primary": {k: round(v, 4) for k, v in obs_dual_prim.items()},
        "obs_dual9_best": {k: round(v, 4) for k, v in obs_dual_best.items()},
        "obs_slot3_best": {k: round(v, 4) for k, v in obs_slot3_best.items()},
        "n_roussel_vocab_scored": len(vocab_full),
    }


# ---------------------------------------------------------------------------
# Test 1(a-ii) & 1(a-iii): Functional-Slot Behavioral Vectors & Alignment Null
# ---------------------------------------------------------------------------

def rr_sign_profiles(lines: List[Dict], signs: Sequence[str], reverse: bool = False) -> Dict[str, Dict]:
    target = set(signs)
    pos_sum = defaultdict(float)
    pos_n = Counter()
    tot = Counter()
    standalone = Counter()
    suffix = Counter()
    block_end = Counter()
    l3_depth_sum = defaultdict(float)
    l3_depth_n = Counter()
    slot_counts = {s: Counter() for s in target}
    d1_hit = Counter()
    d1_tot = Counter()
    d2_hit = Counter()
    d2_tot = Counter()
    # Also outer-suffix concord (exact Wave 58 definition)
    outer_d1_hit = Counter()
    outer_d1_tot = Counter()
    outer_d2_hit = Counter()
    outer_d2_tot = Counter()

    for ln in lines:
        bs = [list(reversed(b)) if reverse else list(b) for b in (reversed(ln["blocks"]) if reverse else ln["blocks"])]
        flat = [s for b in bs for s in b]
        nf = len(flat)
        for i, s in enumerate(flat):
            if s in target:
                pos_sum[s] += (i / max(1, nf - 1)) if nf > 1 else 0.5
                pos_n[s] += 1
                if i + 1 < nf:
                    d1_tot[s] += 1
                    if flat[i + 1] == s:
                        d1_hit[s] += 1
                if i + 2 < nf:
                    d2_tot[s] += 1
                    if flat[i + 2] == s:
                        d2_hit[s] += 1
        nb = len(bs)
        outers = [b[-1] if len(b) >= 2 else None for b in bs]
        for bi, b in enumerate(bs):
            L = len(b)
            for j, s in enumerate(b):
                if s not in target:
                    continue
                tot[s] += 1
                if L == 1:
                    standalone[s] += 1
                else:
                    if j > 0:
                        suffix[s] += 1
                    if j == L - 1:
                        block_end[s] += 1
                if L >= 3:
                    l3_depth_sum[s] += j / (L - 1)
                    l3_depth_n[s] += 1
                    if j == 0:
                        slot_counts[s]["POS0_HEAD"] += 1
                    elif j == L - 1:
                        slot_counts[s]["POS_FINAL"] += 1
                    else:
                        slot_counts[s]["POS_MEDIAL"] += 1
            o = outers[bi]
            if o in target:
                if bi + 1 < nb:
                    outer_d1_tot[o] += 1
                    if outers[bi + 1] == o:
                        outer_d1_hit[o] += 1
                if bi + 2 < nb:
                    outer_d2_tot[o] += 1
                    if outers[bi + 2] == o:
                        outer_d2_hit[o] += 1

    out = {}
    for s in signs:
        n = tot[s]
        if n == 0:
            out[s] = {"n": 0, "vec": [0.0] * 6}
            continue
        mean_pos = pos_sum[s] / max(1, pos_n[s])
        standalone_r = standalone[s] / n
        suffix_r = suffix[s] / n
        block_end_r = block_end[s] / n
        d1_r = d1_hit[s] / max(1, d1_tot[s])
        d2_r = d2_hit[s] / max(1, d2_tot[s])
        od1_r = outer_d1_hit[s] / max(1, outer_d1_tot[s])
        od2_r = outer_d2_hit[s] / max(1, outer_d2_tot[s])
        depth = l3_depth_sum[s] / max(1, l3_depth_n[s]) if l3_depth_n[s] else 0.5
        out[s] = {
            "n": n,
            "mean_line_pos": round(mean_pos, 4),
            "standalone_rate": round(standalone_r, 4),
            "suffix_rate": round(suffix_r, 4),
            "block_end_rate": round(block_end_r, 4),
            "d1_concord_rate": round(d1_r, 4),
            "d2_concord_rate": round(d2_r, 4),
            "outer_d1_rate": round(od1_r, 4),
            "outer_d2_rate": round(od2_r, 4),
            "l3_rel_depth": round(depth, 4),
            "slot_cat_dist": dict(slot_counts[s]),
            # 6-D comparable structural vector aligned with kaikai particle features:
            # [mean_line_pos, boundary/standalone_rate, post_head/suffix_rate, d1_repeat_rate, d2_repeat_rate, rel_phrase_depth]
            "vec": [mean_pos, standalone_r, suffix_r, d1_r, d2_r, depth],
        }
    return out


def kaikai_particle_profiles(klines: List[List[str]], particles: Sequence[str], reverse: bool = False) -> Dict[str, Dict]:
    """Compute positional/repeat behavioral vectors for Old Rapa Nui particles in kaikai chants.
    Analog mapping to RR 6-D vector:
      0: mean_line_pos in [0, 1]
      1: line_boundary_rate (initial or final token in line; structural analog of standalone/free)
      2: post_content_rate (fraction of adj content-word [len>=4] neighbors that precede the particle -> suffix/post-verbal analog)
      3: d1_repeat_rate (P(tok[i+1] == p))
      4: d2_repeat_rate (P(tok[i+2] == p))
      5: phrase_rel_pos (relative position within local [prev_content .. next_content] or line span; 0=before content, 1=after content)
    """
    pset = set(particles)
    pos_sum = defaultdict(float)
    tot = Counter()
    bnd = Counter()
    pre_c = Counter()
    post_c = Counter()
    d1_hit = Counter()
    d1_tot = Counter()
    d2_hit = Counter()
    d2_tot = Counter()
    line_init = Counter()
    line_fin = Counter()
    depth_sum = defaultdict(float)

    for raw_ln in klines:
        ln = list(reversed(raw_ln)) if reverse else raw_ln
        L = len(ln)
        for i, w in enumerate(ln):
            if w not in pset:
                continue
            tot[w] += 1
            rel = (i / (L - 1)) if L > 1 else 0.5
            pos_sum[w] += rel
            if i == 0:
                line_init[w] += 1
            if i == L - 1:
                line_fin[w] += 1
            if i == 0 or i == L - 1:
                bnd[w] += 1
            # Pre vs post content word (len >= 4 and not itself a core short particle)
            left_c = (i > 0 and len(ln[i - 1]) >= 4 and ln[i - 1] not in pset)
            right_c = (i + 1 < L and len(ln[i + 1]) >= 4 and ln[i + 1] not in pset)
            if left_c:
                post_c[w] += 1
            if right_c:
                pre_c[w] += 1
            # Local content-word relative depth
            if left_c and not right_c:
                depth_sum[w] += 1.0
            elif right_c and not left_c:
                depth_sum[w] += 0.0
            else:
                depth_sum[w] += rel
            if i + 1 < L:
                d1_tot[w] += 1
                if ln[i + 1] == w:
                    d1_hit[w] += 1
            if i + 2 < L:
                d2_tot[w] += 1
                if ln[i + 2] == w:
                    d2_hit[w] += 1

    out = {}
    for p in particles:
        n = tot[p]
        if n == 0:
            out[p] = {"n": 0, "vec": [0.0] * 6}
            continue
        mean_pos = pos_sum[p] / n
        bnd_r = bnd[p] / n
        pc_tot = post_c[p] + pre_c[p]
        post_r = post_c[p] / pc_tot if pc_tot else 0.5
        d1_r = d1_hit[p] / max(1, d1_tot[p])
        d2_r = d2_hit[p] / max(1, d2_tot[p])
        depth = depth_sum[p] / n
        out[p] = {
            "n": n,
            "mean_line_pos": round(mean_pos, 4),
            "line_init_rate": round(line_init[p] / n, 4),
            "line_fin_rate": round(line_fin[p] / n, 4),
            "boundary_rate": round(bnd_r, 4),
            "post_content_rate": round(post_r, 4),
            "pre_content_rate": round(1.0 - post_r, 4),
            "d1_repeat_rate": round(d1_r, 4),
            "d2_repeat_rate": round(d2_r, 4),
            "phrase_rel_depth": round(depth, 4),
            "vec": [mean_pos, bnd_r, post_r, d1_r, d2_r, depth],
        }
    return out


def run_functional_alignment(
    lines_dict: Dict[str, List[Dict]],
    klines_full: List[List[str]],
    klines_dedup: List[List[str]],
    metoro23: List[Dict],
    phon_res: Dict,
    n_shuffles: int = N_SHUFFLES,
) -> Dict:
    rng = random.Random(SEED + 2)
    signs23 = [r["sign"] for r in metoro23]
    signs_plus = signs23 + [SUPP_SIGN[0]]
    dual9 = [r["sign"] for r in metoro23 if r["classification"] == "DUAL_REBUS_OR_GRAMMATICALIZED"]
    slot3_6 = [r["sign"] for r in metoro23 if r["is_slot3"]]

    # Raw particle profiles (Fwd & Bwd) for particles with freq >= 3 in full kaikai
    kp_full_fwd = kaikai_particle_profiles(klines_full, ALL_PARTICLES, reverse=False)
    kp_full_bwd = kaikai_particle_profiles(klines_full, ALL_PARTICLES, reverse=True)
    kp_ded_fwd = kaikai_particle_profiles(klines_dedup, ALL_PARTICLES, reverse=False)
    kp_ded_bwd = kaikai_particle_profiles(klines_dedup, ALL_PARTICLES, reverse=True)

    obs_particles = [p for p in ALL_PARTICLES if kp_full_fwd[p]["n"] >= 3]

    # Sign profiles across corpora & directions
    rr_profs: Dict[str, Dict] = {}
    for cname, clines in lines_dict.items():
        for direc, rev in [("FWD", False), ("BWD", True)]:
            rr_profs[f"{cname}_{direc}"] = rr_sign_profiles(clines, signs_plus, reverse=rev)

    # Joint phonetic x functional alignment test (Null C):
    # Shuffle Metoro glosses across the 23 signs; test whether the sign assigned a gloss
    # matching particle p (best_poly_particle among obs_particles) has higher cosine
    # similarity to p's standardized behavioral vector than shuffled gloss assignments.
    def joint_test(rr_key: str, kp_map: Dict[str, Dict], subset_signs: List[str], label: str) -> Dict:
        rr_p = rr_profs[rr_key]
        # Z-score within the 23 RR signs and within observable particles
        rr_raw_vecs = {s: rr_p[s]["vec"] for s in signs23}
        kp_raw_vecs = {p: kp_map[p]["vec"] for p in obs_particles}
        rr_z = zscore_matrix(rr_raw_vecs)
        kp_z = zscore_matrix(kp_raw_vecs)

        # For each sign index, precompute its best observable particle (via its primary gloss AND best gloss)
        sign_best_p_prim = {}
        sign_best_p_best = {}
        for row in metoro23:
            s = row["sign"]
            mp = best_particle_match(row["glosses"][0], obs_particles)
            sign_best_p_prim[s] = mp["best_poly_particle"]
            mb = max((best_particle_match(g, obs_particles) for g in row["glosses"]), key=lambda x: x["best_poly_sim"])
            sign_best_p_best[s] = mb["best_poly_particle"]

        def mean_cos(sign_to_p: Dict[str, str], target_s: List[str]) -> float:
            vals = [cosine(rr_z[s], kp_z[sign_to_p[s]]) for s in target_s]
            return sum(vals) / len(vals)

        obs_prim = mean_cos(sign_best_p_prim, subset_signs)
        obs_best = mean_cos(sign_best_p_best, subset_signs)

        # Also global best-match (ignoring phonetics entirely!) to compare Fwd vs Bwd structural fit
        obs_unconstrained = sum(max(cosine(rr_z[s], kp_z[p]) for p in obs_particles) for s in subset_signs) / len(subset_signs)

        # Permutation null: shuffle the 23 gloss->particle assignments across the 23 signs
        all_p_prim = [sign_best_p_prim[s] for s in signs23]
        all_p_best = [sign_best_p_best[s] for s in signs23]
        null_prim, null_best = [], []
        for _ in range(n_shuffles):
            sh1 = list(all_p_prim)
            sh2 = list(all_p_best)
            rng.shuffle(sh1)
            rng.shuffle(sh2)
            m1 = {signs23[i]: sh1[i] for i in range(len(signs23))}
            m2 = {signs23[i]: sh2[i] for i in range(len(signs23))}
            null_prim.append(mean_cos(m1, subset_signs))
            null_best.append(mean_cos(m2, subset_signs))

        mu1 = sum(null_prim) / n_shuffles
        sd1 = math.sqrt(sum((x - mu1) ** 2 for x in null_prim) / n_shuffles) or 1e-9
        p1 = (sum(1 for x in null_prim if x >= obs_prim - 1e-12) + 1) / (n_shuffles + 1)
        mu2 = sum(null_best) / n_shuffles
        sd2 = math.sqrt(sum((x - mu2) ** 2 for x in null_best) / n_shuffles) or 1e-9
        p2 = (sum(1 for x in null_best if x >= obs_best - 1e-12) + 1) / (n_shuffles + 1)

        return {
            "label": label,
            "obs_prim_cos": round(obs_prim, 4),
            "null_prim_mean": round(mu1, 4),
            "null_prim_sd": round(sd1, 4),
            "z_prim": round((obs_prim - mu1) / sd1, 2),
            "p_prim_ge": round(p1, 5),
            "obs_best_cos": round(obs_best, 4),
            "null_best_mean": round(mu2, 4),
            "null_best_sd": round(sd2, 4),
            "z_best": round((obs_best - mu2) / sd2, 2),
            "p_best_ge": round(p2, 5),
            "obs_unconstrained_max_cos": round(obs_unconstrained, 4),
        }

    # Global Fwd vs Bwd null: shuffle tokens within each kaikai line 2,000 times and compare
    # unconstrained mean max cosine for DUAL_9 and ALL_23 in DEDUP_10 FWD vs BWD
    def kaikai_line_shuffle_test(rr_key: str, klines: List[List[str]], target_s: List[str], reverse: bool) -> Dict:
        rr_p = rr_profs[rr_key]
        rr_z = zscore_matrix({s: rr_p[s]["vec"] for s in signs23})
        kp_obs = kaikai_particle_profiles(klines, obs_particles, reverse=reverse)
        kp_z = zscore_matrix({p: kp_obs[p]["vec"] for p in obs_particles})
        obs_val = sum(max(cosine(rr_z[s], kp_z[p]) for p in obs_particles) for s in target_s) / len(target_s)
        # Fewer shuffles for inner loop speed if needed (use 500 for line-rescan; still >=500)
        n_k = 500
        null_vals = []
        for _ in range(n_k):
            sh_lines = []
            for ln in klines:
                cp = list(ln)
                rng.shuffle(cp)
                sh_lines.append(cp)
            kp_s = kaikai_particle_profiles(sh_lines, obs_particles, reverse=reverse)
            kp_sz = zscore_matrix({p: kp_s[p]["vec"] for p in obs_particles})
            null_vals.append(sum(max(cosine(rr_z[s], kp_sz[p]) for p in obs_particles) for s in target_s) / len(target_s))
        mu = sum(null_vals) / n_k
        sd = math.sqrt(sum((x - mu) ** 2 for x in null_vals) / n_k) or 1e-9
        p_ge = (sum(1 for x in null_vals if x >= obs_val - 1e-12) + 1) / (n_k + 1)
        return {
            "obs_mean_max_cos": round(obs_val, 4),
            "null_mean": round(mu, 4),
            "null_sd": round(sd, 4),
            "z": round((obs_val - mu) / sd, 2),
            "p_ge": round(p_ge, 5),
            "n_shuffles": n_k,
        }

    # Explicit spotlight comparisons for 8(ahi->ai), 5(hau->hau), 6(rima->rima)
    spotlights = []
    for sign, gloss, ptcl in [("8", "ahi", "ai"), ("5", "hau", "hau"), ("6", "rima", "rima"), ("3", "maro", "mau"), ("76", "raua", "rua"), ("1", "henua", "hua"), ("9", "ragi", "ra"), ("40", "marama", "ma"), ("52", "matagi", "ma"), ("63", "toki", "ki")]:
        sp = {
            "sign": sign, "gloss": gloss, "candidate_particle": ptcl,
            "rr_dedup10_fwd": {k: rr_profs["DEDUP_10_FWD"][sign][k] for k in ["n", "mean_line_pos", "standalone_rate", "suffix_rate", "d1_concord_rate", "d2_concord_rate", "l3_rel_depth", "block_end_rate"]},
            "rr_dedup10_bwd": {k: rr_profs["DEDUP_10_BWD"][sign][k] for k in ["n", "mean_line_pos", "standalone_rate", "suffix_rate", "d1_concord_rate", "d2_concord_rate", "l3_rel_depth", "block_end_rate"]},
            "rr_all13_fwd": {k: rr_profs["ALL_13_FWD"][sign][k] for k in ["n", "mean_line_pos", "standalone_rate", "suffix_rate", "d1_concord_rate", "d2_concord_rate", "l3_rel_depth", "block_end_rate"]},
            "kaikai_fwd": {k: kp_full_fwd[ptcl][k] for k in ["n", "mean_line_pos", "line_init_rate", "line_fin_rate", "boundary_rate", "post_content_rate", "d1_repeat_rate", "d2_repeat_rate", "phrase_rel_depth"]} if kp_full_fwd[ptcl]["n"] > 0 else {"n": 0},
            "kaikai_bwd": {k: kp_full_bwd[ptcl][k] for k in ["n", "mean_line_pos", "line_init_rate", "line_fin_rate", "boundary_rate", "post_content_rate", "d1_repeat_rate", "d2_repeat_rate", "phrase_rel_depth"]} if kp_full_bwd[ptcl]["n"] > 0 else {"n": 0},
        }
        # Cosine similarity on standardized 6-D vectors (within observable sets)
        rr_z_fwd = zscore_matrix({s: rr_profs["DEDUP_10_FWD"][s]["vec"] for s in signs_plus})
        rr_z_bwd = zscore_matrix({s: rr_profs["DEDUP_10_BWD"][s]["vec"] for s in signs_plus})
        kp_z_fwd = zscore_matrix({p: kp_full_fwd[p]["vec"] for p in obs_particles})
        kp_z_bwd = zscore_matrix({p: kp_full_bwd[p]["vec"] for p in obs_particles})
        if ptcl in kp_z_fwd:
            sp["cos_fwd_fwd"] = round(cosine(rr_z_fwd[sign], kp_z_fwd[ptcl]), 4)
            sp["cos_bwd_fwd"] = round(cosine(rr_z_bwd[sign], kp_z_fwd[ptcl]), 4)
            sp["cos_fwd_bwd"] = round(cosine(rr_z_fwd[sign], kp_z_bwd[ptcl]), 4)
        spotlights.append(sp)

    # Joint tests across ALL_13, DEDUP_10, Fwd vs Bwd, and dedup kaikai
    joint_results = [
        joint_test("ALL_13_FWD", kp_full_fwd, signs23, "ALL13_FWD_vs_KAIKAI_FWD_ALL23"),
        joint_test("ALL_13_BWD", kp_full_fwd, signs23, "ALL13_BWD_vs_KAIKAI_FWD_ALL23"),
        joint_test("DEDUP_10_FWD", kp_full_fwd, signs23, "DEDUP10_FWD_vs_KAIKAI_FWD_ALL23"),
        joint_test("DEDUP_10_BWD", kp_full_fwd, signs23, "DEDUP10_BWD_vs_KAIKAI_FWD_ALL23"),
        joint_test("DEDUP_10_FWD", kp_ded_fwd, signs23, "DEDUP10_FWD_vs_KAIKAI_DEDUP_FWD_ALL23"),
        joint_test("DEDUP_10_BWD", kp_ded_fwd, signs23, "DEDUP10_BWD_vs_KAIKAI_DEDUP_FWD_ALL23"),
        joint_test("DEDUP_10_FWD", kp_full_fwd, dual9, "DEDUP10_FWD_vs_KAIKAI_FWD_DUAL9"),
        joint_test("DEDUP_10_BWD", kp_full_fwd, dual9, "DEDUP10_BWD_vs_KAIKAI_FWD_DUAL9"),
        joint_test("DEDUP_10_FWD", kp_full_fwd, slot3_6, "DEDUP10_FWD_vs_KAIKAI_FWD_SLOT3_6"),
        joint_test("DEDUP_10_BWD", kp_full_fwd, slot3_6, "DEDUP10_BWD_vs_KAIKAI_FWD_SLOT3_6"),
        joint_test("UNIQUE_DEDUP_10_FWD", kp_full_fwd, signs23, "UNIQUE_DEDUP10_FWD_vs_KAIKAI_FWD_ALL23"),
        joint_test("UNIQUE_DEDUP_10_BWD", kp_full_fwd, signs23, "UNIQUE_DEDUP10_BWD_vs_KAIKAI_FWD_ALL23"),
    ]

    # Exact Fwd vs Bwd directional asymmetry check on global best-match
    kaikai_shuf = {
        "DEDUP10_FWD_DUAL9": kaikai_line_shuffle_test("DEDUP_10_FWD", klines_full, dual9, reverse=False),
        "DEDUP10_BWD_DUAL9": kaikai_line_shuffle_test("DEDUP_10_BWD", klines_full, dual9, reverse=False),
        "DEDUP10_FWD_ALL23": kaikai_line_shuffle_test("DEDUP_10_FWD", klines_full, signs23, reverse=False),
        "DEDUP10_BWD_ALL23": kaikai_line_shuffle_test("DEDUP_10_BWD", klines_full, signs23, reverse=False),
    }

    return {
        "n_obs_particles": len(obs_particles),
        "obs_particles": obs_particles,
        "rr_profiles_dedup10_fwd": rr_profs["DEDUP_10_FWD"],
        "rr_profiles_dedup10_bwd": rr_profs["DEDUP_10_BWD"],
        "rr_profiles_all13_fwd": rr_profs["ALL_13_FWD"],
        "kaikai_profiles_fwd": {p: kp_full_fwd[p] for p in obs_particles},
        "kaikai_profiles_bwd": {p: kp_full_bwd[p] for p in obs_particles},
        "joint_tests": joint_results,
        "kaikai_line_shuffle_tests": kaikai_shuf,
        "spotlights": spotlights,
    }


# ---------------------------------------------------------------------------
# Test 1(b): Roussel (1908) Homophony / Rebus Collision Rate
# ---------------------------------------------------------------------------

def run_roussel_homophony_test(metoro23: List[Dict], roussel: Dict, klines_full: List[List[str]], rr_dedup_outer_heads: Dict[str, int]) -> Dict:
    vocab = roussel["vocab"]
    tok_entries = roussel["tok_entries"]
    vcoll_to_toks = roussel["vcoll_to_toks"]
    hdrop_vcoll_to_toks = roussel["hdrop_vcoll_to_toks"]
    kaikai_cnt = Counter(w for ln in klines_full for w in ln)

    # Precompute vowel-collapsed & h-dropped unique strings for near-homophone counting
    vcoll_keys = sorted(vcoll_to_toks.keys())
    hdrop_keys = sorted(hdrop_vcoll_to_toks.keys())

    def word_roussel_metrics(w: str) -> Dict:
        wl = w.lower()
        vc = collapse_vowels(wl)
        hc = collapse_vowels(strip_h(wl))
        exact_n = len(tok_entries.get(wl, set()))
        vcoll_eids = set()
        for t in vcoll_to_toks.get(vc, set()):
            vcoll_eids.update(tok_entries[t])
        vcoll_n = len(vcoll_eids)
        # Sensitivity: add maitaki->meitaki, hoea->hoe
        norm_eids = set(vcoll_eids)
        for alt in ROUSSEL_NORM_EXTRA.get(wl, []):
            for t in vcoll_to_toks.get(collapse_vowels(alt), set()):
                norm_eids.update(tok_entries[t])
        norm_n = len(norm_eids)
        # h-dropped exact collisions (other distinct vcoll words sharing strip_h)
        hdrop_forms = hdrop_vcoll_to_toks.get(hc, set())
        hdrop_eids = set()
        for t in hdrop_forms:
            hdrop_eids.update(tok_entries[t])
        # Near-homophones in Roussel vocab (edit_dist == 1 against vcoll_keys)
        near_d1_exact = sum(1 for v in vocab if v != wl and levenshtein(wl, v) == 1)
        near_d1_vcoll = sum(1 for v in vcoll_keys if v != vc and levenshtein(vc, v) == 1)
        near_d1_hdrop = sum(1 for v in hdrop_keys if v != hc and levenshtein(hc, v) <= 1) - (1 if hc in hdrop_vcoll_to_toks else 0)
        near_d1_hdrop = max(0, near_d1_hdrop)
        return {
            "word": wl,
            "char_len": len(wl),
            "vcoll_len": len(vc),
            "syl_morae": count_syllables(wl),
            "syl_vcoll": count_syllables(vc),
            "is_short_2syl": 1 if count_syllables(vc) <= 2 else 0,
            "exact_entries": exact_n,
            "vcoll_entries": vcoll_n,
            "norm_entries": norm_n,
            "hdrop_entries": len(hdrop_eids),
            "near_d1_exact": near_d1_exact,
            "near_d1_vcoll": near_d1_vcoll,
            "near_d1_hdrop": near_d1_hdrop,
            "kaikai_freq": kaikai_cnt[wl] + (kaikai_cnt["hati"] if wl == "haati" else 0),
            "kaikai_freq_strict": kaikai_cnt[wl],
        }

    metric_names = [
        "exact_entries", "vcoll_entries", "norm_entries", "hdrop_entries",
        "near_d1_exact", "near_d1_vcoll", "near_d1_hdrop",
        "char_len", "vcoll_len", "syl_vcoll", "is_short_2syl", "kaikai_freq_strict",
    ]

    per_sign = []
    for row in metoro23:
        wm_list = [word_roussel_metrics(g) for g in row["glosses"]]
        prim = wm_list[0]
        mean_m = {m: sum(x[m] for x in wm_list) / len(wm_list) for m in metric_names}
        max_m = {m: max(x[m] for x in wm_list) for m in metric_names}
        per_sign.append({
            "sign": row["sign"],
            "metoro_word": row["metoro_word"],
            "glosses": row["glosses"],
            "classification": row["classification"],
            "is_slot3": row["is_slot3"],
            "dedup10_distinct_heads": rr_dedup_outer_heads.get(row["sign"], 0),
            "primary": prim,
            "mean": mean_m,
            "max": max_m,
            "all_gloss_metrics": wm_list,
        })

    supp6 = word_roussel_metrics("rima")

    dual_rows = [r for r in per_sign if r["classification"] == "DUAL_REBUS_OR_GRAMMATICALIZED"]
    mod_rows = [r for r in per_sign if r["classification"] == "MODERATE_AFFIX"]
    pure_rows = [r for r in per_sign if r["classification"] == "PURE_LOGOGRAM_ROOT"]
    slot3_rows = [r for r in per_sign if r["is_slot3"]]

    comparisons = {}
    for agg_mode in ["primary", "mean", "max"]:
        comparisons[f"DUAL9_vs_PURE8_{agg_mode}"] = {}
        comparisons[f"SLOT3_6_vs_PURE8_{agg_mode}"] = {}
        comparisons[f"SPEARMAN_ALL23_vs_HEADS_{agg_mode}"] = {}
        heads_vec = [float(r["dedup10_distinct_heads"]) for r in per_sign]
        for m in metric_names:
            g_dual = [float(r[agg_mode][m]) for r in dual_rows]
            g_pure = [float(r[agg_mode][m]) for r in pure_rows]
            g_s3 = [float(r[agg_mode][m]) for r in slot3_rows]
            comparisons[f"DUAL9_vs_PURE8_{agg_mode}"][m] = mann_whitney_perm_p(g_dual, g_pure, n_perm=5000, seed=SEED + 10)
            comparisons[f"SLOT3_6_vs_PURE8_{agg_mode}"][m] = mann_whitney_perm_p(g_s3, g_pure, n_perm=5000, seed=SEED + 11)
            xs = [float(r[agg_mode][m]) for r in per_sign]
            rho = spearman(xs, heads_vec)
            # Permutation p for Spearman rho (2,000 shuffles)
            rng = random.Random(SEED + 12)
            ge = 0
            for _ in range(N_SHUFFLES):
                sh = list(heads_vec)
                rng.shuffle(sh)
                if abs(spearman(xs, sh)) >= abs(rho) - 1e-12:
                    ge += 1
            comparisons[f"SPEARMAN_ALL23_vs_HEADS_{agg_mode}"][m] = {
                "rho": round(rho, 4),
                "p_two_sided": round((ge + 1) / (N_SHUFFLES + 1), 5),
                "mod6_mean": round(sum(float(r[agg_mode][m]) for r in mod_rows) / len(mod_rows), 3),
            }

    return {
        "per_sign": per_sign,
        "supp6_rima": supp6,
        "comparisons": comparisons,
    }


# ---------------------------------------------------------------------------
# Test 1(c): Head-Class Semantic Entropy & Frequency-Matched Controls
# ---------------------------------------------------------------------------

def run_head_entropy_test(lines_dict: Dict[str, List[Dict]], metoro23: List[Dict], n_draws: int = N_SHUFFLES) -> Dict:
    dual9 = [r["sign"] for r in metoro23 if r["classification"] == "DUAL_REBUS_OR_GRAMMATICALIZED"]
    dual_set = set(dual9)
    metoro_map = {r["sign"]: r["metoro_word"] for r in metoro23}
    metoro_map["6"] = "rima"
    metoro_map["10"] = "bound-10"

    results = {}
    for cname, clines in lines_dict.items():
        rng = random.Random(SEED + 20)
        # Collect all (head, outer) suffixed compound tokens
        pairs: List[Tuple[str, str]] = []
        by_outer: Dict[str, List[str]] = defaultdict(list)
        for ln in clines:
            for b in ln["blocks"]:
                if len(b) >= 2:
                    h, o = b[0], b[-1]
                    pairs.append((h, o))
                    by_outer[o].append(h)

        all_heads_pool = [h for h, _ in pairs]
        N_tot = len(all_heads_pool)
        h_c3_map = {h: head_class_3(h) for h in set(all_heads_pool)}
        h_c4_map = {h: head_class_4(h) for h in set(all_heads_pool)}
        h_cc_map = {h: head_class_century(h) for h in set(all_heads_pool)}
        # Pre-encode pool as tuples (h, c3, c4, cc) to avoid repeated regex/hash lookups
        pool_enc = [(h, h_c3_map[h], h_c4_map[h], h_cc_map[h]) for h in all_heads_pool]

        # Baseline population entropies
        base_c3 = Counter(head_class_3(h) for h in all_heads_pool)
        base_c4 = Counter(head_class_4(h) for h in all_heads_pool)
        base_cc = Counter(head_class_century(h) for h in all_heads_pool)
        base_h = Counter(all_heads_pool)

        # Pre-compute rarefaction null distribution for each distinct k among targets + controls
        focus_signs = list(dual9) + ["6", "10"]
        # Frequency-matched non-dual outer suffix controls (exclude dual9)
        outer_freqs = {o: len(hs) for o, hs in by_outer.items()}
        non_dual_candidates = [o for o in outer_freqs if o not in dual_set and outer_freqs[o] >= 25]

        # Match each dual9 sign to its nearest non-dual control (without reusing if possible)
        used_ctrl = set()
        matched_ctrl_map: Dict[str, str] = {}
        for s in dual9:
            k = outer_freqs.get(s, 0)
            avail = [c for c in non_dual_candidates if c not in used_ctrl]
            if not avail:
                avail = non_dual_candidates
            best_c = min(avail, key=lambda c: (abs(outer_freqs[c] - k), -outer_freqs[c]))
            matched_ctrl_map[s] = best_c
            used_ctrl.add(best_c)

        eval_signs = sorted(set(focus_signs) | set(matched_ctrl_map.values()))
        # Precompute exact null expectations via without-replacement sampling from all_heads_pool
        ks = sorted({outer_freqs.get(s, 0) for s in eval_signs if outer_freqs.get(s, 0) > 0})
        null_by_k: Dict[int, Dict[str, List[float]]] = {}
        for k in ks:
            acc = {"n_heads": [], "H_c3": [], "H_c4": [], "H_cent": [], "H_head": [], "rare25": []}
            kk = min(k, N_tot)
            for _ in range(n_draws):
                samp = rng.sample(pool_enc, kk)
                c_h = Counter()
                c_3 = Counter()
                c_4 = Counter()
                c_c = Counter()
                for h, x3, x4, xc in samp:
                    c_h[h] += 1
                    c_3[x3] += 1
                    c_4[x4] += 1
                    c_c[xc] += 1
                acc["n_heads"].append(len(c_h))
                acc["H_c3"].append(shannon_entropy(list(c_3.values())))
                acc["H_c4"].append(shannon_entropy(list(c_4.values())))
                acc["H_cent"].append(shannon_entropy(list(c_c.values())))
                acc["H_head"].append(shannon_entropy(list(c_h.values())))
                if kk >= 25:
                    acc["rare25"].append(len({x[0] for x in samp[:25]}))
            null_by_k[k] = acc

        def sign_stats(s: str) -> Dict:
            hs = by_outer.get(s, [])
            k = len(hs)
            if k == 0:
                return {"sign": s, "n": 0}
            c3 = Counter(head_class_3(h) for h in hs)
            c4 = Counter(head_class_4(h) for h in hs)
            cc = Counter(head_class_century(h) for h in hs)
            ch = Counter(hs)
            obs = {
                "n_heads": len(ch),
                "H_c3": shannon_entropy(list(c3.values())),
                "H_c4": shannon_entropy(list(c4.values())),
                "H_cent": shannon_entropy(list(cc.values())),
                "H_head": shannon_entropy(list(ch.values())),
            }
            # Deterministic rarefied distinct heads @25 (500 subsamples)
            if k >= 25:
                r25_vals = [len(set(rng.sample(hs, 25))) for _ in range(500)]
                r25 = sum(r25_vals) / len(r25_vals)
            else:
                r25 = float(len(ch))
            if k >= 50:
                r50_vals = [len(set(rng.sample(hs, 50))) for _ in range(500)]
                r50 = sum(r50_vals) / len(r50_vals)
            else:
                r50 = None

            acc = null_by_k[k]
            stats_out = {
                "sign": s,
                "label": metoro_map.get(s, f"non_metoro_{s}"),
                "is_dual9": s in dual_set,
                "n": k,
                "distinct_heads": obs["n_heads"],
                "rarefied_heads_25": round(r25, 2),
                "rarefied_heads_50": round(r50, 2) if r50 is not None else None,
                "geo_pct": round(100.0 * c3["GEO"] / k, 1),
                "anthro_pct": round(100.0 * c3["ANTHRO"] / k, 1),
                "fauna_pct": round(100.0 * c3["FAUNA"] / k, 1),
            }
            for met in ["n_heads", "H_c3", "H_c4", "H_cent", "H_head"]:
                nv = acc[met]
                mu = sum(nv) / n_draws
                sd = math.sqrt(sum((x - mu) ** 2 for x in nv) / n_draws) or 1e-9
                z = (obs[met] - mu) / sd
                p_ge = (sum(1 for x in nv if x >= obs[met] - 1e-12) + 1) / (n_draws + 1)
                p_le = (sum(1 for x in nv if x <= obs[met] + 1e-12) + 1) / (n_draws + 1)
                p_two = min(1.0, 2.0 * min(p_ge, p_le))
                stats_out[met] = round(obs[met], 4)
                stats_out[f"{met}_exp"] = round(mu, 4)
                stats_out[f"{met}_z"] = round(z, 2)
                stats_out[f"{met}_p_two"] = round(p_two, 5)
            return stats_out

        sign_table = {s: sign_stats(s) for s in eval_signs}

        # Paired comparison: DUAL_9 vs nearest frequency-matched non-dual controls
        dual_h3_z = [sign_table[s]["H_c3_z"] for s in dual9 if s in sign_table and sign_table[s]["n"] > 0]
        ctrl_h3_z = [sign_table[matched_ctrl_map[s]]["H_c3_z"] for s in dual9 if sign_table[matched_ctrl_map[s]]["n"] > 0]
        dual_hh_z = [sign_table[s]["H_head_z"] for s in dual9 if s in sign_table and sign_table[s]["n"] > 0]
        ctrl_hh_z = [sign_table[matched_ctrl_map[s]]["H_head_z"] for s in dual9 if sign_table[matched_ctrl_map[s]]["n"] > 0]
        dual_r25 = [sign_table[s]["rarefied_heads_25"] for s in dual9 if s in sign_table and sign_table[s]["n"] >= 25]
        ctrl_r25 = [sign_table[matched_ctrl_map[s]]["rarefied_heads_25"] for s in dual9 if sign_table[matched_ctrl_map[s]]["n"] >= 25]
        dual_hcent_z = [sign_table[s]["H_cent_z"] for s in dual9 if s in sign_table and sign_table[s]["n"] > 0]
        ctrl_hcent_z = [sign_table[matched_ctrl_map[s]]["H_cent_z"] for s in dual9 if sign_table[matched_ctrl_map[s]]["n"] > 0]

        results[cname] = {
            "N_suffixed_tokens": N_tot,
            "baseline_GEO_ANTHRO_FAUNA_pct": [
                round(100.0 * base_c3["GEO"] / N_tot, 1),
                round(100.0 * base_c3["ANTHRO"] / N_tot, 1),
                round(100.0 * base_c3["FAUNA"] / N_tot, 1),
            ],
            "baseline_H_c3": round(shannon_entropy(list(base_c3.values())), 4),
            "baseline_H_c4": round(shannon_entropy(list(base_c4.values())), 4),
            "baseline_H_cent": round(shannon_entropy(list(base_cc.values())), 4),
            "baseline_H_head": round(shannon_entropy(list(base_h.values())), 4),
            "matched_ctrl_map": matched_ctrl_map,
            "sign_stats": sign_table,
            "dual9_vs_freq_ctrl": {
                "H_c3_z": mann_whitney_perm_p(dual_h3_z, ctrl_h3_z, n_perm=5000, seed=SEED + 30),
                "H_cent_z": mann_whitney_perm_p(dual_hcent_z, ctrl_hcent_z, n_perm=5000, seed=SEED + 31),
                "H_head_z": mann_whitney_perm_p(dual_hh_z, ctrl_hh_z, n_perm=5000, seed=SEED + 32),
                "rarefied_heads_25": mann_whitney_perm_p(dual_r25, ctrl_r25, n_perm=5000, seed=SEED + 33),
            },
        }
    return results


# ---------------------------------------------------------------------------
# Build Unique-Types Corpus Representation
# ---------------------------------------------------------------------------

def make_unique_block_lines(lines: List[Dict]) -> List[Dict]:
    """Keep each distinct compound block string once across the corpus (preserving line order)."""
    seen: Set[Tuple[str, ...]] = set()
    out = []
    for ln in lines:
        uniq_b = []
        for b in ln["blocks"]:
            k = tuple(b)
            if k not in seen:
                seen.add(k)
                uniq_b.append(b)
        if uniq_b:
            out.append({"tablet": ln["tablet"], "line_id": ln["line_id"], "blocks": uniq_b})
    return out


# ---------------------------------------------------------------------------
# Main Runner & CSV Writer
# ---------------------------------------------------------------------------

def main() -> None:
    hmap = load_horley_map(RONGOPY_DIR)
    all13 = load_corpus(RONGOPY_DIR, hmap)
    dedup10 = [ln for ln in all13 if ln["tablet"] not in DEDUP_DROP]
    uniq_dedup10 = make_unique_block_lines(dedup10)
    lines_dict = {
        "ALL_13": all13,
        "DEDUP_10": dedup10,
        "UNIQUE_DEDUP_10": uniq_dedup10,
    }

    metoro23 = load_wave57_metoro23(WAVE57_CSV)
    klines_full = load_kaikai_lines(RONGOPY_DIR, dedup_lines=False)
    klines_dedup = load_kaikai_lines(RONGOPY_DIR, dedup_lines=True)
    roussel = load_roussel(ROUSSEL_CSV)

    # Distinct heads per outer suffix in DEDUP_10 for continuous Spearman
    dedup_outer_heads_s: Dict[str, Set[str]] = defaultdict(set)
    for ln in dedup10:
        for b in ln["blocks"]:
            if len(b) >= 2:
                dedup_outer_heads_s[b[-1]].add(b[0])
    dedup_outer_heads = {s: len(hs) for s, hs in dedup_outer_heads_s.items()}

    print(f"Loaded ALL_13={len(all13)} lines, DEDUP_10={len(dedup10)} lines, UNIQUE_DEDUP_10={len(uniq_dedup10)} lines", flush=True)
    print(f"Loaded kaikai full={len(klines_full)} lines ({sum(len(l) for l in klines_full)} toks), dedup={len(klines_dedup)} lines", flush=True)
    print(f"Loaded Roussel 1908: {len(roussel['vocab'])} unique tokens; {len(ALL_PARTICLES)} unique particles", flush=True)

    t0 = time.perf_counter()
    phon_res = run_phonetic_nulls(metoro23, roussel, n_shuffles=N_SHUFFLES)
    print(f"[1a-i] phonetic nulls done in {time.perf_counter() - t0:.2f}s", flush=True)
    t0 = time.perf_counter()
    func_res = run_functional_alignment(lines_dict, klines_full, klines_dedup, metoro23, phon_res, n_shuffles=N_SHUFFLES)
    print(f"[1a-ii] functional alignment done in {time.perf_counter() - t0:.2f}s", flush=True)
    t0 = time.perf_counter()
    hom_res = run_roussel_homophony_test(metoro23, roussel, klines_full, dedup_outer_heads)
    print(f"[1b] Roussel homophony done in {time.perf_counter() - t0:.2f}s", flush=True)
    t0 = time.perf_counter()
    ent_res = run_head_entropy_test(lines_dict, metoro23, n_draws=N_SHUFFLES)
    print(f"[1c] head entropy done in {time.perf_counter() - t0:.2f}s", flush=True)

    # Write flat machine-readable CSV covering all 4 tests
    csv_rows: List[Dict] = []

    # Section 1A: Phonetic similarity nulls
    for null_name in [
        "within23_dual9_primary", "within23_dual9_best",
        "within23_slot3_primary", "within23_slot3_best",
        "leave2out_dual7_primary", "leave2out_dual7_best", "leave2out_slot3_4_best",
        "lex_all23_unfilt_primary", "lex_all23_lenmatch_primary",
        "lex_dual9_lenmatch_best", "lex_slot3_lenmatch_best",
        "lex_slot3_nonptcl_lenmatch_best",
    ]:
        for metric, d in phon_res[null_name].items():
            if d["p_ge"] is None:
                verdict = "N/A_EXCLUDED_BY_CONSTRUCTION"
                z_out, p_out = "", ""
            else:
                verdict = "SUPPORTED" if d["p_ge"] < 0.05 and d["z"] > 1.96 else "NULL"
                z_out, p_out = d["z"], d["p_ge"]
            csv_rows.append({
                "test_section": "1A_PHONETIC_NULL",
                "corpus_or_scope": d["group"],
                "direction": "N/A",
                "item_or_metric": metric,
                "observed": d["obs"],
                "null_mean": d["null_mean"],
                "null_sd": d["null_sd"],
                "z_score": z_out,
                "p_value": p_out,
                "verdict": verdict,
                "notes": d.get("note", f"n_shuffles={N_SHUFFLES}"),
            })

    # Section 1A-ii: Joint phonetic x functional alignment null
    for j in func_res["joint_tests"]:
        direc = "BWD" if "_BWD_" in j["label"] else "FWD"
        verdict = "SUPPORTED" if (j["p_prim_ge"] < 0.05 and j["z_prim"] > 1.96) else "NULL"
        csv_rows.append({
            "test_section": "1A_JOINT_PHON_FUNC_NULL",
            "corpus_or_scope": j["label"],
            "direction": direc,
            "item_or_metric": "mean_cos_primary_gloss",
            "observed": j["obs_prim_cos"],
            "null_mean": j["null_prim_mean"],
            "null_sd": j["null_prim_sd"],
            "z_score": j["z_prim"],
            "p_value": j["p_prim_ge"],
            "verdict": verdict,
            "notes": f"best_gloss_obs={j['obs_best_cos']},best_z={j['z_best']},best_p={j['p_best_ge']},unconstr_max={j['obs_unconstrained_max_cos']}",
        })

    # Section 1A-iii: Kaikai line-shuffle global structural alignment
    for kname, kd in func_res["kaikai_line_shuffle_tests"].items():
        direc = "BWD" if "_BWD_" in kname else "FWD"
        csv_rows.append({
            "test_section": "1A_GLOBAL_SLOT_ALIGN_NULL",
            "corpus_or_scope": kname,
            "direction": direc,
            "item_or_metric": "unconstrained_mean_max_cos",
            "observed": kd["obs_mean_max_cos"],
            "null_mean": kd["null_mean"],
            "null_sd": kd["null_sd"],
            "z_score": kd["z"],
            "p_value": kd["p_ge"],
            "verdict": "SUPPORTED" if kd["p_ge"] < 0.05 and kd["z"] > 1.96 else "NULL",
            "notes": f"n_shuffles={kd['n_shuffles']}",
        })

    # Section 1A-iv: Per-sign phonetic best-match summary (23 signs + supp 6)
    for r in metoro23:
        s = r["sign"]
        sc = phon_res["per_sign_best"][s]
        csv_rows.append({
            "test_section": "1A_SIGN_PHONETIC_DETAIL",
            "corpus_or_scope": r["classification"],
            "direction": "N/A",
            "item_or_metric": f"sign_{s}_{r['metoro_word']}",
            "observed": sc["poly"],
            "null_mean": "",
            "null_sd": "",
            "z_score": "",
            "p_value": "",
            "verdict": "EXACT" if sc["exact"] else ("HDROP" if sc["hdrop"] else ("SUBSEQ" if sc["subseq_ge2"] else "NO_EXACT")),
            "notes": f"best_poly_ptcl={sc['best_poly_particle']},lev={sc['lev']},best_lev_ptcl={sc['best_lev_particle']},hdrop={sc['hdrop_particles']}",
        })
    s6 = phon_res["supp6_rima"]
    csv_rows.append({
        "test_section": "1A_SIGN_PHONETIC_DETAIL",
        "corpus_or_scope": "SUPPLEMENTARY_NOT_IN_CMH23",
        "direction": "N/A",
        "item_or_metric": "sign_6_rima",
        "observed": s6["poly"],
        "null_mean": "",
        "null_sd": "",
        "z_score": "",
        "p_value": "",
        "verdict": "EXACT" if s6["exact"] else "NO_EXACT",
        "notes": f"best_poly_ptcl={s6['best_poly_particle']},lev={s6['lev']},exact={s6['exact_particles']}",
    })

    # Section 1B: Roussel homophony / collision comparison
    for scope in ["DUAL9_vs_PURE8_primary", "DUAL9_vs_PURE8_mean", "DUAL9_vs_PURE8_max", "SLOT3_6_vs_PURE8_primary"]:
        for m, d in hom_res["comparisons"][scope].items():
            verdict = "SUPPORTED" if d["p_mw_two_sided"] < 0.05 else "NULL"
            csv_rows.append({
                "test_section": "1B_ROUSSEL_HOMOPHONY",
                "corpus_or_scope": scope,
                "direction": "N/A",
                "item_or_metric": m,
                "observed": d["mean1"],
                "null_mean": d["mean2"],
                "null_sd": "",
                "z_score": round(d["diff_means"], 3),
                "p_value": d["p_mw_two_sided"],
                "verdict": verdict,
                "notes": f"med1={d['median1']},med2={d['median2']},U={d['U']},p_diff_two={d['p_diff_two_sided']}",
            })

    # Section 1C: Head-class semantic entropy & rarefaction null
    for cname in ["ALL_13", "DEDUP_10", "UNIQUE_DEDUP_10"]:
        ec = ent_res[cname]
        for s in [r["sign"] for r in metoro23 if r["classification"] == "DUAL_REBUS_OR_GRAMMATICALIZED"] + ["6", "10"]:
            st = ec["sign_stats"].get(s, {})
            if st.get("n", 0) == 0:
                continue
            for met in ["H_c3", "H_cent", "H_head", "n_heads"]:
                z = st[f"{met}_z"]
                p = st[f"{met}_p_two"]
                v = "HIGHER_THAN_NULL" if (p < 0.05 and z > 0) else ("LOWER_CONSTRAINED" if (p < 0.05 and z < 0) else "NULL")
                csv_rows.append({
                    "test_section": "1C_HEAD_SEMANTIC_ENTROPY",
                    "corpus_or_scope": cname,
                    "direction": "N/A",
                    "item_or_metric": f"sign_{s}_{st['label']}_{met}",
                    "observed": st[met],
                    "null_mean": st[f"{met}_exp"],
                    "null_sd": "",
                    "z_score": z,
                    "p_value": p,
                    "verdict": v,
                    "notes": f"n={st['n']},r25={st['rarefied_heads_25']},r50={st['rarefied_heads_50']},G/A/F={st['geo_pct']}/{st['anthro_pct']}/{st['fauna_pct']}",
                })
        ctrl_note = f"ctrls={','.join(f'{k}:{v}' for k,v in ec['matched_ctrl_map'].items())}"
        n_uniq_ctrls = len(set(ec["matched_ctrl_map"].values()))
        for met, d in ec["dual9_vs_freq_ctrl"].items():
            csv_rows.append({
                "test_section": "1C_DUAL9_VS_FREQ_MATCHED_CTRL",
                "corpus_or_scope": cname,
                "direction": "N/A",
                "item_or_metric": met,
                "observed": d["mean1"],
                "null_mean": d["mean2"],
                "null_sd": "",
                "z_score": round(d["diff_means"], 3),
                "p_value": d["p_mw_two_sided"],
                "verdict": "HIGHER_THAN_CTRL" if (d["p_mw_two_sided"] < 0.05 and d["diff_means"] > 0) else ("LOWER_THAN_CTRL" if (d["p_mw_two_sided"] < 0.05 and d["diff_means"] < 0) else "NULL"),
                "notes": f"med1={d['median1']},med2={d['median2']},p_diff_two={d['p_diff_two_sided']},n_unique_ctrls={n_uniq_ctrls},{ctrl_note}",
            })

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "test_section", "corpus_or_scope", "direction", "item_or_metric",
        "observed", "null_mean", "null_sd", "z_score", "p_value", "verdict", "notes",
    ]
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(csv_rows)

    summary = {
        "seed": SEED,
        "n_shuffles": N_SHUFFLES,
        "corpus_sizes": {
            "ALL_13_lines": len(all13),
            "DEDUP_10_lines": len(dedup10),
            "UNIQUE_DEDUP_10_lines": len(uniq_dedup10),
            "kaikai_full_lines": len(klines_full),
            "kaikai_full_tokens": sum(len(l) for l in klines_full),
            "kaikai_dedup_lines": len(klines_dedup),
            "kaikai_dedup_tokens": sum(len(l) for l in klines_dedup),
            "roussel_unique_tokens": len(roussel["vocab"]),
            "particles_total": len(ALL_PARTICLES),
            "particles_obs_ge3": func_res["n_obs_particles"],
        },
        "phonetic_nulls": phon_res,
        "functional_alignment": func_res,
        "roussel_homophony": hom_res,
        "head_entropy": ent_res,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote {len(csv_rows)} rows to {OUT_CSV}")
    print(f"Wrote summary JSON to {OUT_JSON}")


if __name__ == "__main__":
    main()
