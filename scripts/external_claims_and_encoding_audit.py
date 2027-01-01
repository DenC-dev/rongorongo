#!/usr/bin/env python3
"""
external_claims_and_encoding_audit.py — Independent External Claims Stress-Testing
& Cross-Encoding Sensitivity Audit (pure Python stdlib; zero external dependencies).

Covers three independent audit pillars:
  1. Explicit phonetic/syllabic key stress-tests (Alba-Research 48-sign grid,
     kmasterfleek 48-sign "Best Combined" key, rongorongo-lab 49-sign annealing key)
     against ROUSSEL_1908_LEXICON_EXTRACTED.csv, archaic Old Rapa Nui kaikai chants,
     and Alba's own strict dictionary (with vs. without leaked corpus_derived_vocab.txt
     and injected single-letter vowels). Enforces:
       - Fwd vs. Bwd reading-direction control
       - ALL_13, DEDUP_10 (drop K, P, Q), and UNIQUE_TYPES
       - len >= 4 anti-short-CV filter
       - >= 500x permutation nulls (exact multiplicity-preserving AND class-preserving)
       - Alba's Pozdniakov V<->CS alternation rate vs. 500 random 20-V/27-CS partitions
  2. Independent verification of Frostbyrne/rongorongo-tested (48-calendar panel)
     and rochal/rongorongo (Mamari calendar Ca6-Ca9, anchored vs. best-offset vs.
     Kokore-framing, plus cross-testing Kokore-framing on ALL 48 East Polynesian
     calendars to resolve the apparent p=0.007 vs. p=0.674 conflict!).
  3. Cross-encoding sensitivity test of core structural laws (W42 HEAD->SUFF,
     W54 4-slot monotonicity, W58 Slot-3 mutual exclusion & concord, W60 cross-family
     3-block echoes) across FOUR independent encodings:
       - Horley_2021 (rongopy raw CSVs + horley_encoding.py)
       - Barthel_Raw_Base (rongopy raw CSVs, NO Horley merge, base Barthel integers)
       - rongopy_simple (tablets_simple.json — destroys `.` ligature boundaries)
       - phspaelti_RR_corpus (independent CEIPP/Spaelti XMLs A..F preserving `<link>`)

Outputs:
  data/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.csv
  analysis/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import pathlib
import random
import re
import sqlite3
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

REPO_ROOT = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongorongo")
RONGOPY_DIR = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongopy")
EXT_DIR = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rr_external")

OUT_CSV = REPO_ROOT / "data" / "SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.csv"
OUT_MD = REPO_ROOT / "analysis" / "SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.md"

ALBA_DIR = EXT_DIR / "Alba-Research_rongorongo-decipherment"
FROST_DIR = EXT_DIR / "Frostbyrne_rongorongo-tested"
ROCHAL_DIR = EXT_DIR / "rochal_rongorongo"
PHSP_DIR = EXT_DIR / "phspaelti_RR-corpus"
KMF_DIR = EXT_DIR / "kmasterfleek_rongorongo"
RRLAB_DIR = EXT_DIR / "john-agentic-ai-tools_rongorongo-lab"

# Structural constants matching scripts/rerun_waves_dedup_audit.py
LEFT_LOCKS = {"200", "600", "4", "381", "66", "226", "290", "45", "60", "260", "270", "67", "739", "230"}
RIGHT_LOCKS = {"6", "10", "3", "9", "62", "61", "63", "69", "74", "52", "76", "678", "77", "711", "999", "770"}
SLOT1_INNER = {"270", "200", "600", "1", "256", "9"}
SLOT2_MEDIAL = {"6", "10", "61", "62"}
SLOT3_OUTER = {"3", "76", "5", "74", "711", "8", "52", "63"}
WAVE57_SLOT3_SIX = {"3", "76", "52", "8", "63", "5"}
WAVE58_CORE_11 = ["3", "10", "6", "40", "9", "1", "63", "76", "8", "52", "5"]

DEDUP_DROP = {"P", "Q", "K"}
KNOWN_FAMILIES = [frozenset({"H", "P", "Q"}), frozenset({"G", "K"})]
CLASSIC_13 = ["A", "B", "C", "D", "E", "G", "H", "K", "N", "P", "Q", "R", "S"]


# ---------------------------------------------------------------------------
# Basic math helpers (pure stdlib)
# ---------------------------------------------------------------------------

def binom_two_sided_p(k: int, n: int, p0: float = 0.5) -> float:
    if n == 0:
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


def mean_sd(xs: Sequence[float]) -> Tuple[float, float]:
    n = len(xs)
    if n == 0:
        return 0.0, 0.0
    m = sum(xs) / n
    var = sum((x - m) ** 2 for x in xs) / n
    return m, math.sqrt(var)


def strip_diacritics(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def norm_code3(code: str) -> str:
    t = re.sub(r"[^0-9]", "", code)
    if not t:
        return ""
    return t.zfill(3)


def norm_int_str(code: str) -> str:
    t = re.sub(r"[^0-9]", "", code)
    if not t:
        return ""
    n = int(t)
    return "" if n == 0 else str(n)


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


def same_family(t1: str, t2: str) -> bool:
    if t1 == t2:
        return True
    for fam in KNOWN_FAMILIES:
        if t1 in fam and t2 in fam:
            return True
    return False


# ---------------------------------------------------------------------------
# Lexicon & chant loaders
# ---------------------------------------------------------------------------

def load_roussel() -> Set[str]:
    path = REPO_ROOT / "data" / "ROUSSEL_1908_LEXICON_EXTRACTED.csv"
    words: Set[str] = set()
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            for w in row["rapanui_tokens_filtered"].split():
                w = re.sub(r"[^a-z]", "", strip_diacritics(w).lower())
                if w:
                    words.add(w)
    return words


def load_kaikai() -> Tuple[List[str], Set[str], Set[Tuple[str, str]]]:
    words: List[str] = []
    bigrams: Set[Tuple[str, str]] = set()
    kdir = RONGOPY_DIR / "rapa_nui_texts"
    for fn in sorted(kdir.glob("*.txt")):
        for raw in fn.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "[" in raw or not raw.strip():
                continue
            toks = re.findall(r"[a-zA-Z]+", raw.lower())
            words.extend(toks)
            for a, b in zip(toks[:-1], toks[1:]):
                bigrams.add((a, b))
    return words, set(words), bigrams


def load_alba_strict(include_leaked: bool, include_single_vowels: bool) -> Set[str]:
    """Reproduces Alba's load_strict() from scripts/alba_rongorongo_family_out.py."""
    words: Set[str] = set()
    with (ALBA_DIR / "data" / "englert_dictionary.txt").open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            for part in line.split(","):
                for word in part.strip().split():
                    w = re.sub(r"[^a-z]", "", strip_diacritics(word).lower())
                    if w and (include_single_vowels or len(w) >= 2):
                        words.add(w)
    if include_leaked:
        with (ALBA_DIR / "data" / "corpus_derived_vocab.txt").open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                w = re.sub(r"[^a-z]", "", line.split("\t")[0].strip().lower())
                if w:
                    words.add(w)
    if include_single_vowels:
        for p in ("a", "e", "i", "o", "u"):
            words.add(p)
    bases = list(words)
    for base in bases:
        if len(base) >= 3:
            words.add(base + base)
            words.add(base[:2] + base)
            words.add("haka" + base)
            words.add(base + "ga")
            words.add(base + "haga")
    if not include_single_vowels:
        words = {w for w in words if len(w) >= 2}
    return words


def load_alba_leaked_only() -> Set[str]:
    out: Set[str] = set()
    with (ALBA_DIR / "data" / "corpus_derived_vocab.txt").open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            w = re.sub(r"[^a-z]", "", line.split("\t")[0].strip().lower())
            if w:
                out.add(w)
    return out


# ---------------------------------------------------------------------------
# External phonetic keys
# ---------------------------------------------------------------------------

def load_alba_grid() -> Tuple[Dict[str, str], Dict[str, str]]:
    """Returns (code->phoneme, code->type) for the 48 active phonetic signs."""
    grid: Dict[str, str] = {}
    types: Dict[str, str] = {}
    with (ALBA_DIR / "results" / "grid_48_signs.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            code = row["barthel_code"].strip().zfill(3)
            typ = row["type"].strip()
            if typ in ("vowel", "consonant", "syllabogram"):
                grid[code] = row["phoneme"].strip()
                types[code] = typ
            elif code == "280":
                grid[code] = ""
                types[code] = "special"
    return grid, types


def load_kmasterfleek_key() -> Tuple[Dict[str, str], Set[str]]:
    """Exact 48 phonetic signs + 5 determinatives from kmasterfleek/src/rongorongo/null-test.ts."""
    txt = (KMF_DIR / "src" / "rongorongo" / "null-test.ts").read_text(encoding="utf-8")
    m_ph = re.search(r"const PHONETIC[^=]*=\s*\[(.*?)\];", txt, re.S)
    assert m_ph, "Could not parse PHONETIC from null-test.ts"
    grid = {k.zfill(3): v for k, v in re.findall(r"\['(\d+)',\s*'([^']*)'\]", m_ph.group(1))}
    m_det = re.search(r"const DETERMINATIVES[^=]*=\s*\[(.*?)\];", txt, re.S)
    dets = set()
    if m_det:
        dets = {k.zfill(3) for k in re.findall(r"\['(\d+)',\s*'[^']*'\]", m_det.group(1))}
    return grid, dets


def load_rrlab_key() -> Dict[str, str]:
    data = json.loads((RRLAB_DIR / "results" / "best_mapping.json").read_text(encoding="utf-8"))
    return {k.zfill(3): v for k, v in data["mapping"].items()}


# ---------------------------------------------------------------------------
# Corpus loaders for phonetic key tests (flat token streams per line)
# ---------------------------------------------------------------------------

def load_alba_db_lines(tablets: Sequence[str]) -> List[Tuple[str, str, List[str]]]:
    conn = sqlite3.connect(str(ALBA_DIR / "data" / "rongorongo.db"))
    cur = conn.cursor()
    cur.execute("SELECT line_id, position, barthel_code FROM glyphs ORDER BY line_id, position")
    by_line: Dict[Tuple[str, str], List[str]] = defaultdict(list)
    allowed = set(tablets)
    for lid, _pos, code in cur.fetchall():
        tid = lid[0]
        if tid in allowed:
            by_line[(tid, lid)].append(str(code).zfill(3))
    conn.close()
    return [(tid, lid, seq) for (tid, lid), seq in sorted(by_line.items())]


def load_rongopy_simple_lines(tablets: Sequence[str]) -> List[Tuple[str, str, List[str]]]:
    data = json.loads((RONGOPY_DIR / "ga_lstm" / "tablets" / "tablets_simple.json").read_text(encoding="utf-8"))
    allowed = set(tablets)
    out = []
    for tid in sorted(data.keys()):
        if tid not in allowed:
            continue
        for lid, seq in sorted(data[tid].items()):
            toks = [norm_code3(x) for x in seq.split("-") if norm_code3(x)]
            if toks:
                out.append((tid, lid, toks))
    return out


# ---------------------------------------------------------------------------
# Part 1: Phonetic key stress-testing engine
# ---------------------------------------------------------------------------

def segment_line(tokens: Sequence[str], seps: Set[str]) -> List[List[str]]:
    segs, cur = [], []
    for g in tokens:
        if g in seps:
            if cur:
                segs.append(cur)
                cur = []
        else:
            cur.append(g)
    if cur:
        segs.append(cur)
    return segs


def eval_phonetic_key(
    name: str,
    corpus_name: str,
    lines: List[Tuple[str, str, List[str]]],
    grid: Dict[str, str],
    seps: Set[str],
    lexicon: Set[str],
    lex_name: str,
    kaikai_bigrams: Optional[Set[Tuple[str, str]]] = None,
    type_map: Optional[Dict[str, str]] = None,
    n_perms: int = 500,
    seed: int = 42,
    unique_types: bool = False,
    min_len: int = 1,
    run_class_null: bool = False,
    run_freq_vowel_null: bool = False,
) -> Dict:
    """Tests a phonetic key with Fwd vs Bwd + exact multiplicity-preserving permutation null."""
    # Pre-extract decodable segments (all glyphs present in grid)
    key_list = sorted(grid.keys())
    key_to_idx = {k: i for i, k in enumerate(key_list)}
    vals = [grid[k] for k in key_list]

    def extract_segs(reverse: bool) -> List[Tuple[int, ...]]:
        segs: List[Tuple[int, ...]] = []
        seen: Set[Tuple[int, ...]] = set()
        for _tid, _lid, seq in lines:
            toks = list(reversed(seq)) if reverse else seq
            for s in segment_line(toks, seps):
                if all(g in key_to_idx for g in s):
                    t = tuple(key_to_idx[g] for g in s)
                    if unique_types:
                        if t in seen:
                            continue
                        seen.add(t)
                    segs.append(t)
        return segs

    segs_fwd = extract_segs(False)
    segs_bwd = extract_segs(True)

    # Pre-aggregate segment multiplicities for fast exact scoring
    cnt_fwd = Counter(segs_fwd)
    cnt_bwd = Counter(segs_bwd)

    def score_mapping(v_arr: Sequence[str], seg_counts: Dict[Tuple[int, ...], int]) -> Tuple[int, int]:
        hits = 0
        total = 0
        for seg, mult in seg_counts.items():
            w = "".join(v_arr[i] for i in seg)
            if len(w) < min_len:
                continue
            total += mult
            if w in lexicon:
                hits += mult
        return hits, total

    fwd_hits, fwd_tot = score_mapping(vals, cnt_fwd)
    bwd_hits, bwd_tot = score_mapping(vals, cnt_bwd)
    fwd_rate = fwd_hits / max(1, fwd_tot)
    bwd_rate = bwd_hits / max(1, bwd_tot)

    # Exact multiplicity-preserving permutation null (Null A: shuffle all values across all keys)
    rng = random.Random(seed)
    null_hits_a = []
    null_rates_a = []
    for _ in range(n_perms):
        perm = list(vals)
        rng.shuffle(perm)
        h, t = score_mapping(perm, cnt_fwd)
        null_hits_a.append(h)
        null_rates_a.append(h / max(1, t))
    m_a, sd_a = mean_sd(null_rates_a)
    z_a = (fwd_rate - m_a) / (sd_a or 1e-12)
    p_a = (1 + sum(1 for r in null_rates_a if r >= fwd_rate)) / (n_perms + 1)

    res = {
        "key": name,
        "corpus": corpus_name,
        "lexicon": lex_name,
        "unique_types": unique_types,
        "min_len": min_len,
        "n_segs_fwd": fwd_tot,
        "fwd_hits": fwd_hits,
        "fwd_rate": round(100.0 * fwd_rate, 3),
        "n_segs_bwd": bwd_tot,
        "bwd_hits": bwd_hits,
        "bwd_rate": round(100.0 * bwd_rate, 3),
        "fwd_minus_bwd_pp": round(100.0 * (fwd_rate - bwd_rate), 3),
        "nullA_mean_pct": round(100.0 * m_a, 3),
        "nullA_sd_pct": round(100.0 * sd_a, 3),
        "nullA_z": round(z_a, 2),
        "nullA_p": round(p_a, 4),
    }

    # Optional Null B: class-preserving shuffle (shuffle vowels within vowel slots,
    # consonants within consonant slots, syllabograms within syllabogram slots)
    if run_class_null and type_map is not None:
        groups: Dict[str, List[int]] = defaultdict(list)
        for i, k in enumerate(key_list):
            groups[type_map[k]].append(i)
        rng_b = random.Random(seed + 1000)
        null_rates_b = []
        for _ in range(n_perms):
            perm = list(vals)
            for _cls, idxs in groups.items():
                if len(idxs) > 1:
                    sub = [vals[i] for i in idxs]
                    rng_b.shuffle(sub)
                    for i, v in zip(idxs, sub):
                        perm[i] = v
            h, t = score_mapping(perm, cnt_fwd)
            null_rates_b.append(h / max(1, t))
        m_b, sd_b = mean_sd(null_rates_b)
        res["nullB_class_mean_pct"] = round(100.0 * m_b, 3)
        res["nullB_class_sd_pct"] = round(100.0 * sd_b, 3)
        res["nullB_class_z"] = round((fwd_rate - m_b) / (sd_b or 1e-12), 2)
        res["nullB_class_p"] = round((1 + sum(1 for r in null_rates_b if r >= fwd_rate)) / (n_perms + 1), 4)

    # Optional Null C: pure vowel-on-top control (assign vowels randomly to the 20 most
    # frequent glyphs of the key, consonants/syllabograms randomly to the rest)
    if run_freq_vowel_null and type_map is not None:
        gfreq = Counter(g for _tid, _lid, seq in lines for g in seq if g in key_to_idx)
        ranked = [key_to_idx[k] for k in sorted(key_list, key=lambda x: (-gfreq[x], x))]
        v_vals = [vals[i] for i, k in enumerate(key_list) if type_map[k] == "vowel"]
        rest_vals = [vals[i] for i, k in enumerate(key_list) if type_map[k] != "vowel"]
        top_idxs = ranked[:len(v_vals)]
        rest_idxs = ranked[len(v_vals):]
        rng_c = random.Random(seed + 2000)
        null_rates_c = []
        for _ in range(n_perms):
            pv = list(v_vals)
            pr = list(rest_vals)
            rng_c.shuffle(pv)
            rng_c.shuffle(pr)
            perm = [""] * len(key_list)
            for i, v in zip(top_idxs, pv):
                perm[i] = v
            for i, v in zip(rest_idxs, pr):
                perm[i] = v
            h, t = score_mapping(perm, cnt_fwd)
            null_rates_c.append(h / max(1, t))
        m_c, sd_c = mean_sd(null_rates_c)
        res["nullC_freqV_mean_pct"] = round(100.0 * m_c, 3)
        res["nullC_freqV_sd_pct"] = round(100.0 * sd_c, 3)
        res["nullC_freqV_z"] = round((fwd_rate - m_c) / (sd_c or 1e-12), 2)
        res["nullC_freqV_p"] = round((1 + sum(1 for r in null_rates_c if r >= fwd_rate)) / (n_perms + 1), 4)

    # Optional kaikai adjacent bigram match (line-level word sequences, Fwd vs Bwd)
    if kaikai_bigrams is not None:
        def count_bg(reverse: bool) -> Tuple[int, int]:
            hits = 0
            tot = 0
            for _tid, _lid, seq in lines:
                toks = list(reversed(seq)) if reverse else seq
                words = []
                for s in segment_line(toks, seps):
                    if all(g in key_to_idx for g in s):
                        w = "".join(vals[key_to_idx[g]] for g in s)
                        if w:
                            words.append(w)
                    else:
                        words.append(None)
                for a, b in zip(words[:-1], words[1:]):
                    if a is not None and b is not None:
                        tot += 1
                        if (a, b) in kaikai_bigrams:
                            hits += 1
            return hits, tot
        bg_f, bg_ft = count_bg(False)
        bg_b, bg_bt = count_bg(True)
        res["kaikai_bg_fwd"] = f"{bg_f}/{bg_ft}"
        res["kaikai_bg_bwd"] = f"{bg_b}/{bg_bt}"

    return res


def audit_alba_pozdniakov_cv(lines: List[Tuple[str, str, List[str]]], grid: Dict[str, str], n_perms: int = 500) -> Dict:
    """Tests Alba's claimed V<->CS alternation rate vs. 500 random 20-V/27-CS partitions."""
    taxo = {"200", "400", "700", "901", "660", "000", "280"}
    active = sorted(k for k in grid if k not in taxo and grid[k] != "")
    v_set_real = {k for k in active if grid[k] in ("a", "e", "i", "o", "u")}
    n_v = len(v_set_real)

    # Extract adjacent active pairs once
    pair_cnt = Counter()
    for _tid, _lid, seq in lines:
        for a, b in zip(seq[:-1], seq[1:]):
            if a in grid and b in grid and a not in taxo and b not in taxo:
                pair_cnt[(a, b)] += 1

    def alt_rate(v_set: Set[str]) -> float:
        alt = 0
        tot = 0
        for (a, b), c in pair_cnt.items():
            tot += c
            if (a in v_set) != (b in v_set):
                alt += c
        return 100.0 * alt / max(1, tot)

    obs = alt_rate(v_set_real)
    # Also compute exact real V->V, V->CS, CS->V, CS->CS
    mat = Counter()
    for (a, b), c in pair_cnt.items():
        ca = "V" if a in v_set_real else "CS"
        cb = "V" if b in v_set_real else "CS"
        mat[(ca, cb)] += c
    tot_p = sum(mat.values())

    rng = random.Random(42)
    nulls = []
    for _ in range(n_perms):
        vs = set(rng.sample(active, n_v))
        nulls.append(alt_rate(vs))
    m, sd = mean_sd(nulls)
    p = (1 + sum(1 for x in nulls if x >= obs)) / (n_perms + 1)

    return {
        "n_bigrams": tot_p,
        "n_V_signs": n_v,
        "n_CS_signs": len(active) - n_v,
        "obs_alt_pct": round(obs, 2),
        "null_mean_pct": round(m, 2),
        "null_sd_pct": round(sd, 2),
        "z": round((obs - m) / (sd or 1e-12), 2),
        "p": round(p, 4),
        "matrix": {f"{a}->{b}": c for (a, b), c in sorted(mat.items())},
        "VV_pct": round(100.0 * mat[("V", "V")] / max(1, mat[("V", "V")] + mat[("V", "CS")]), 1),
        "CSCS_pct": round(100.0 * mat[("CS", "CS")] / max(1, mat[("CS", "CS")] + mat[("CS", "V")]), 1),
    }


# ---------------------------------------------------------------------------
# Part 2: Frostbyrne & Rochal Mamari calendar audit
# ---------------------------------------------------------------------------

def parse_phspaelti_mamari_ca6_ca9() -> List[str]:
    """Reconstructs raw cleaned dot-joined units for Ca06..Ca09 from phspaelti C.xml."""
    root = ET.parse(PHSP_DIR / "C.xml").getroot()
    units = []
    for line in root.iter("line"):
        lid = line.attrib.get("id", "")
        if lid not in ("Ca06", "Ca07", "Ca08", "Ca09"):
            continue
        cur = []
        for g in line.findall("glyph"):
            code = (g.findtext("code") or "").strip()
            lnk = (g.findtext("link") or "").strip()
            cur.append(code)
            if lnk not in (".", ":"):
                units.append(".".join(cur))
                cur = []
        if cur:
            units.append(".".join(cur))
    return units


def parse_mamari_runs(units: Sequence[str]) -> Dict:
    def clean_u(u: str) -> str:
        u = re.sub(r"[?!*]", "", u)
        parts = []
        for c in re.split(r"[.:;']", u):
            num = re.sub(r"[^0-9]", "", c)
            if num:
                parts.append(num.zfill(3))
        return ".".join(parts)

    tagged = []
    in_marker = False
    for u in units:
        c = clean_u(u)
        if not c:
            continue
        heads = c.split(".")
        if c.startswith("390.041") or c.startswith("600.390.041") or c.startswith("390.600.041"):
            in_marker = True
        if in_marker and "040" in heads and not c.startswith("390"):
            in_marker = False
        if in_marker:
            tagged.append(("marker", c))
            if "711" in heads:
                in_marker = False
            continue
        if "040" in heads:
            tagged.append(("crescent", c))
        else:
            tagged.append(("other", c))

    start = next(i for i, (k, _) in enumerate(tagged) if k == "marker")
    cal = tagged[start:]
    runs, cur = [], []
    for k, u in cal:
        if k == "marker":
            if cur:
                runs.append(cur)
                cur = []
        else:
            cur.append((k, u))
    if cur:
        runs.append(cur)
    tail = runs[-1]
    runs = runs[:-1]
    return {
        "n_runs": len(runs),
        "rule_A": [sum(1 for k, _ in r if k == "crescent") for r in runs],
        "rule_B": [len(r) for r in runs],
        "rule_C": [sum(1 for k, u in r if not (k == "other" and u.split(".")[0] == "600")) for r in runs],
        "tail_crescents": sum(1 for k, _ in tail if k == "crescent"),
        "non_crescent_in_runs": [(i + 1, u) for i, r in enumerate(runs) for k, u in r if k == "other"],
    }


def audit_mamari_and_48_calendars() -> Dict:
    # 1. Verify Mamari run lengths independently from phspaelti C.xml AND rongopy C.csv
    phsp_ca = parse_phspaelti_mamari_ca6_ca9()
    phsp_runs = parse_mamari_runs(phsp_ca)

    rp_ca = []
    with (RONGOPY_DIR / "ga_lstm" / "tablets" / "raw" / "C.csv").open(encoding="utf-8") as f:
        for row in csv.reader(f):
            if row and row[0].strip() in ("Ca6", "Ca7", "Ca8", "Ca9"):
                rp_ca.extend(x for x in row[1].strip().rstrip("*").split("-") if x.strip())
    rp_runs = parse_mamari_runs(rp_ca)

    # 2. Load rochal's nights.txt (Métraux 1940) and compute exact boundaries
    names = {}
    for line in (ROCHAL_DIR / "data" / "rapanui" / "nights.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(\d+)\s+(.+)", line)
        if m:
            names[int(m.group(1))] = m.group(2).strip()
    n_nights = max(names)

    def r_base(nm: str) -> str:
        return re.sub(r"\s+(tahi|rua|toru|ha|rima|ono|Tane|nui|kero)$", "", re.sub(r"\(.*?\)", "", nm)).strip()

    classes = []
    for n in range(1, n_nights + 1):
        b = r_base(names[n])
        shared = sum(1 for nm in names.values() if r_base(nm) == b) > 1
        classes.append(b if shared else "own")
    name_boundaries = {g for g in range(1, n_nights) if classes[g - 1] != classes[g]}

    # 3. Recompute rochal's calendar_nights.py (anchored & best-offset) AND review_checks §8 (Kokore-framing)
    rng = random.Random(20261231)
    n_draws = 5000
    rochal_rules = {}
    for rule_name, lens in [("A", phsp_runs["rule_A"]), ("B", phsp_runs["rule_B"]), ("C", phsp_runs["rule_C"])]:
        gaps = []
        s = 0
        for L in lens[:-1]:
            s += L
            gaps.append(s)
        anc = sum(1 for g in gaps if g in name_boundaries)
        best_off, best_hit = max(
            ((o, sum(1 for g in gaps if (((g + o - 1) % n_nights) + 1) in name_boundaries)) for o in range(n_nights)),
            key=lambda x: x[1],
        )
        all_g = list(range(1, n_nights))
        ge_anc = 0
        ge_best = 0
        for _ in range(n_draws):
            rg = rng.sample(all_g, len(gaps))
            if sum(1 for x in rg if x in name_boundaries) >= anc:
                ge_anc += 1
            mb = max(sum(1 for x in rg if (((x + o - 1) % n_nights) + 1) in name_boundaries) for o in range(n_nights))
            if mb >= best_hit:
                ge_best += 1
        rochal_rules[rule_name] = {
            "lens": lens,
            "total": sum(lens),
            "gaps": gaps,
            "anchored_hits": f"{anc}/{len(gaps)}",
            "p_anchored": round((1 + ge_anc) / (n_draws + 1), 4),
            "best_offset": best_off,
            "best_hits": f"{best_hit}/{len(gaps)}",
            "p_best": round((1 + ge_best) / (n_draws + 1), 4),
        }

    # Exact Kokore-framing test on Métraux nights.txt (nights 5..10 and 19..23)
    # Interior gaps framing both stretches: {4, 10, 18, 23}, forbidden inside: {5,6,7,8,9, 19,20,21,22}
    def kokore_frame_ok(gaps_set: Set[int], needed: Set[int], forbid: Set[int]) -> bool:
        return needed.issubset(gaps_set) and gaps_set.isdisjoint(forbid)

    k_need = {4, 10, 18, 23}
    k_forbid = {5, 6, 7, 8, 9, 19, 20, 21, 22}
    c_gaps = rochal_rules["C"]["gaps"]
    c_offs = [o for o in range(n_nights) if kokore_frame_ok({(((g + o - 1) % n_nights) + 1) for g in c_gaps}, k_need, k_forbid)]
    n_kdraws = 10000
    k_hits = 0
    for _ in range(n_kdraws):
        rg = rng.sample(range(1, n_nights), 6)
        if any(kokore_frame_ok({(((x + o - 1) % n_nights) + 1) for x in rg}, k_need, k_forbid) for o in range(n_nights)):
            k_hits += 1
    rochal_kokore = {
        "rule_C_offsets_matching": c_offs,
        "p_kokore_framing": round((1 + k_hits) / (n_kdraws + 1), 4),
        "n_draws": n_kdraws,
    }

    # 4. Independently verify Frostbyrne's 48-calendar panel AND cross-test "frame all >=4-night runs"
    cals = json.loads((FROST_DIR / "data" / "lunar_calendars.json").read_text(encoding="utf-8"))
    NUM = {'tahi', 'rua', 'toru', 'faa', 'fa', 'rima', 'ono', 'fitu', 'waru', 'iwa', 'hiwa', 'ʔiwa', 'ŋahuru',
           'tasi', 'lua', 'ha', 'ʔono', 'ʔiva', 'iva', 'hitu', 'vau', 'ʔiti', 'iti', 'nui', 'mua', 'roto', 'muri'}
    ARTICLES = {'ko', 'so', 'a', 'te', 'o', 'ʔo', 'ho', 'he', 'e'}

    def f_root(code: str) -> str:
        toks = [t for t in code.split('_') if t.rstrip('0123456789') not in NUM] or code.split('_')
        t = toks[0].split('/')[0]
        if '#' in t:
            first = t.split('#')[0]
            t = t if first in ARTICLES else first
        return t.rstrip('0123456789')

    def f_runs(codes: List[str]) -> List[Tuple[int, int, str]]:
        n = len(codes)
        r = [f_root(c) for c in codes]
        out, i = [], 0
        while i < n:
            j = i
            while j + 1 < n and r[j + 1] == r[i]:
                j += 1
            out.append((i, j, r[i]))
            i = j + 1
        return out

    def f_edges(codes: List[str]) -> Set[int]:
        n = len(codes)
        E = set()
        for a, b, _ in f_runs(codes):
            if b > a:
                E.add((a - 1) % n)
                E.add(b % n)
        return E

    def f_long_groups(codes: List[str], min_len: int = 3) -> List[Tuple[int, int]]:
        return [(a, b) for a, b, _ in f_runs(codes) if (b - a + 1) >= min_len]

    # Recompute Frostbyrne Rule C (both original 7-boundary wraparound AND 6 interior gaps only)
    frost_7 = []
    frost_6 = []
    frame_panel = []
    runs_c = [3, 6, 4, 4, 5, 3, 5]
    # 7-boundary cyclic (exact Frostbyrne)
    b7_rel = []
    pos = -1
    for L in runs_c:
        pos += L
        b7_rel.append(pos)
    # 6-interior gaps (rochal-style)
    b6_rel = b7_rel[:-1]

    for c in cals:
        n = len(c["normalized"])
        E = f_edges(c["normalized"])
        m7 = {x % n for x in b7_rel}
        m6 = {x % n for x in b6_rel}
        obs7 = max(len({(x + o) % n for x in m7} & E) for o in range(n))
        obs6 = max(len({(x + o) % n for x in m6} & E) for o in range(n))
        ge7 = 0
        ge6 = 0
        n_mc = 1000
        for _ in range(n_mc):
            s7 = set(rng.sample(range(n), len(m7)))
            s6 = set(rng.sample(range(n), len(m6)))
            if max(len({(x + o) % n for x in s7} & E) for o in range(n)) >= obs7:
                ge7 += 1
            if max(len({(x + o) % n for x in s6} & E) for o in range(n)) >= obs6:
                ge6 += 1
        frost_7.append((c["label"], c["culture"], n, len(E), obs7, (ge7 + 1) / (n_mc + 1)))
        frost_6.append((c["label"], c["culture"], n, len(E), obs6, (ge6 + 1) / (n_mc + 1)))

        # Cross-test: does Mamari's Rule C frame ALL >=4-night named groups cleanly?
        lgs = f_long_groups(c["normalized"], min_len=4)
        if lgs:
            need = set()
            forb = set()
            for a, b in lgs:
                need.add((a - 1) % n)
                need.add(b % n)
                for k in range(a, b):
                    forb.add(k % n)
            hits_off = [o for o in range(n) if need.issubset({(x + o) % n for x in m6}) and forb.isdisjoint({(x + o) % n for x in m6})]
            frame_panel.append((c["label"], c["culture"], len(lgs), [b - a + 1 for a, b in lgs], len(hits_off) > 0, hits_off))

    frost_7.sort(key=lambda r: r[5])
    frost_6.sort(key=lambda r: r[5])

    def summarize_panel(rows):
        rpn = [(r[0], r[4], r[3], round(r[5], 3), i + 1) for i, r in enumerate(rows) if r[1] == "Rapanui"]
        mr = sum(x[4] for x in rpn) / max(1, len(rpn))
        null_mr = [sum(rng.sample(range(1, len(rows) + 1), len(rpn))) / len(rpn) for _ in range(5000)]
        p_pan = (1 + sum(1 for x in null_mr if x <= mr)) / 5001
        return {"rapanui": rpn, "mean_rank": round(mr, 2), "p_panel": round(p_pan, 3), "n_lt_005": sum(1 for r in rows if r[5] < 0.05)}

    frame_hits = [(r[0], r[1], r[3], r[5]) for r in frame_panel if r[4]]
    frame_rpn = [(r[0], r[3], r[4], r[5]) for r in frame_panel if r[1] == "Rapanui"]

    return {
        "phspaelti_mamari": phsp_runs,
        "rongopy_mamari": rp_runs,
        "rochal_name_boundaries": sorted(name_boundaries),
        "rochal_rules": rochal_rules,
        "rochal_kokore_framing": rochal_kokore,
        "frostbyrne_ruleC_7bound_recomp": summarize_panel(frost_7),
        "frostbyrne_ruleC_6interior_recomp": summarize_panel(frost_6),
        "kokore_frame_rule_on_48_panel": {
            "calendars_with_ge4_group": len(frame_panel),
            "total_calendars_framed_by_ruleC": len(frame_hits),
            "matching_calendars": frame_hits,
            "rapanui_results": frame_rpn,
        },
        "rpn2_n_edges_check": len(f_edges(next(c["normalized"] for c in cals if c["label"] == "RPN2"))),
        "rpn2_edges_sorted": sorted(f_edges(next(c["normalized"] for c in cals if c["label"] == "RPN2"))),
    }


# ---------------------------------------------------------------------------
# Part 3: Multi-encoding loaders & core structural law evaluator
# ---------------------------------------------------------------------------

def load_horley_map() -> Dict[str, str]:
    spec = importlib.util.spec_from_file_location("horley_encoding", RONGOPY_DIR / "horley_encoding.py")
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


def load_enc_horley(hmap: Dict[str, str]) -> List[Dict]:
    raw_dir = RONGOPY_DIR / "ga_lstm" / "tablets" / "raw"
    lines = []
    for path in sorted(raw_dir.glob("*.csv")):
        tablet = path.stem
        with path.open(encoding="utf-8") as f:
            for row in csv.reader(f):
                if len(row) < 2:
                    continue
                line_id = row[0].strip()
                seq = row[1].strip().rstrip("*")
                # Drop parenthesized lacuna notes like (10-20)! before splitting
                seq = re.sub(r"\([^)]*\)[!?]*", "", seq)
                blocks = []
                for grp in seq.split("-"):
                    grp = grp.strip()
                    if not grp:
                        continue
                    signs = []
                    for part in re.split(r"[.:]+", grp):
                        signs.extend(map_horley(part, hmap))
                    if signs:
                        blocks.append(signs)
                if blocks:
                    lines.append({
                        "tablet": tablet,
                        "line_id": line_id,
                        "blocks": blocks,
                        "block_strs": [".".join(b) for b in blocks],
                    })
    return lines


def load_enc_barthel_raw_base() -> List[Dict]:
    """rongopy raw CSVs, NO Horley merge/decomposition, strip leading zeros & variant letters."""
    raw_dir = RONGOPY_DIR / "ga_lstm" / "tablets" / "raw"
    lines = []
    for path in sorted(raw_dir.glob("*.csv")):
        tablet = path.stem
        with path.open(encoding="utf-8") as f:
            for row in csv.reader(f):
                if len(row) < 2:
                    continue
                line_id = row[0].strip()
                seq = re.sub(r"\([^)]*\)[!?]*", "", row[1].strip().rstrip("*"))
                blocks = []
                for grp in seq.split("-"):
                    grp = grp.strip()
                    if not grp:
                        continue
                    signs = []
                    for part in re.split(r"[.:]+", grp):
                        s = norm_int_str(part)
                        if s:
                            signs.append(s)
                    if signs:
                        blocks.append(signs)
                if blocks:
                    lines.append({
                        "tablet": tablet,
                        "line_id": line_id,
                        "blocks": blocks,
                        "block_strs": [".".join(b) for b in blocks],
                    })
    return lines


def load_enc_rongopy_simple() -> List[Dict]:
    """tablets_simple.json: NO ligature boundaries (every token is a 1-element block)."""
    data = json.loads((RONGOPY_DIR / "ga_lstm" / "tablets" / "tablets_simple.json").read_text(encoding="utf-8"))
    lines = []
    for tablet in sorted(data.keys()):
        for line_id, seq in sorted(data[tablet].items()):
            blocks = []
            for part in seq.split("-"):
                s = norm_int_str(part)
                if s:
                    blocks.append([s])
            if blocks:
                lines.append({
                    "tablet": tablet,
                    "line_id": line_id,
                    "blocks": blocks,
                    "block_strs": [b[0] for b in blocks],
                })
    return lines


def load_enc_phspaelti() -> List[Dict]:
    """Independent CEIPP/Spaelti XML corpus (A..F), preserving `.` and `:` ligature boundaries."""
    lines = []
    for xp in sorted(PHSP_DIR.glob("*.xml")):
        tablet = xp.stem
        root = ET.parse(xp).getroot()
        for line in root.iter("line"):
            lid = line.attrib.get("id", "")
            blocks = []
            cur = []
            for g in line.findall("glyph"):
                raw_code = (g.findtext("code") or "").strip()
                lnk = (g.findtext("link") or "").strip()
                # Skip lacuna placeholders like "_" or "000"
                s = norm_int_str(raw_code)
                if s and not raw_code.startswith("("):
                    cur.append(s)
                if lnk not in (".", ":"):
                    if cur:
                        blocks.append(cur)
                        cur = []
            if cur:
                blocks.append(cur)
            if blocks:
                lines.append({
                    "tablet": tablet,
                    "line_id": lid,
                    "blocks": blocks,
                    "block_strs": [".".join(b) for b in blocks],
                })
    return lines


def eval_w42(lines: List[Dict], unique_blocks_only: bool = False, treat_adjacent_as_pairs: bool = False) -> Dict:
    counts = defaultdict(lambda: [0, 0])
    seen = set()
    for ln in lines:
        bs = ln["blocks"]
        if treat_adjacent_as_pairs:
            # Used ONLY for rongopy_simple (no compound boundaries exist)
            flat = [b[0] for b in bs]
            for i in range(len(flat) - 1):
                a, c = flat[i], flat[i + 1]
                if a in LEFT_LOCKS and c in RIGHT_LOCKS:
                    counts["ADJ_FLAT_ALL"][0] += 1
                    counts[f"ADJ_{sign_class(a)}->{sign_class(c)}"][0] += 1
                elif a in RIGHT_LOCKS and c in LEFT_LOCKS:
                    counts["ADJ_FLAT_ALL"][1] += 1
                    counts[f"ADJ_{sign_class(c)}->{sign_class(a)}"][1] += 1
            continue
        for b in bs:
            if unique_blocks_only:
                k = tuple(b)
                if k in seen:
                    continue
                seen.add(k)
            for i in range(len(b) - 1):
                a, c = b[i], b[i + 1]
                if a in LEFT_LOCKS and c in RIGHT_LOCKS:
                    counts["IN_ALL"][0] += 1
                    counts[f"IN_{sign_class(a)}->{sign_class(c)}"][0] += 1
                elif a in RIGHT_LOCKS and c in LEFT_LOCKS:
                    counts["IN_ALL"][1] += 1
                    counts[f"IN_{sign_class(c)}->{sign_class(a)}"][1] += 1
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


def eval_w54(lines: List[Dict], unique_blocks_only: bool = False) -> Dict:
    slot_pos = defaultdict(lambda: [0, 0])
    pair_cnt = Counter()
    seen = set()
    n_l3 = 0
    for ln in lines:
        for b in ln["blocks"]:
            if len(b) < 3:
                continue
            if unique_blocks_only:
                k = tuple(b)
                if k in seen:
                    continue
                seen.add(k)
            n_l3 += 1
            tail = b[1:]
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

    ok = viol = 0
    by_cls = defaultdict(lambda: [0, 0])
    for (a, b), c in pair_cnt.items():
        sa, sb = slot_of(a), slot_of(b)
        if sa and sb and sa != sb:
            cls = f"{sign_class(a)}->{sign_class(b)}"
            if sa < sb:
                ok += c
                by_cls[cls][0] += c
            else:
                viol += c
                by_cls[cls][1] += c
    tot = ok + viol
    return {
        "n_l3": n_l3,
        "ok": ok,
        "viol": viol,
        "pct": round(100.0 * ok / tot, 1) if tot else None,
        "p": binom_two_sided_p(ok, tot),
        "by_class": {k: (v[0], v[1], round(100.0 * v[0] / max(1, sum(v)), 1)) for k, v in sorted(by_cls.items())},
        "sign_3_in_out": tuple(slot_pos["3"]),
        "sign_76_in_out": tuple(slot_pos["76"]),
    }


def eval_w58(lines: List[Dict], n_shuffles: int = 500, flat_tokens: bool = False) -> Dict:
    s6 = sorted(WAVE57_SLOT3_SIX)
    cooccur = Counter()
    total_outer_6 = 0
    if not flat_tokens:
        for ln in lines:
            for b in ln["blocks"]:
                if len(b) < 2:
                    continue
                tail = b[1:]
                if tail[-1] in WAVE57_SLOT3_SIX:
                    total_outer_6 += 1
                present = sorted({t for t in tail if t in WAVE57_SLOT3_SIX})
                for i in range(len(present)):
                    for j in range(i + 1, len(present)):
                        cooccur[(present[i], present[j])] += 1
        line_outers = [[b[-1] if len(b) >= 2 else None for b in ln["blocks"]] for ln in lines]
    else:
        line_outers = [[b[0] for b in ln["blocks"]] for ln in lines]

    n_pairs = len(s6) * (len(s6) - 1) // 2
    zero_pairs = n_pairs - len(cooccur)
    cooccur_events = sum(cooccur.values())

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
        m1, sd1 = mean_sd(null_d1[s])
        m2, sd2 = mean_sd(null_d2[s])
        concord[s] = {
            "d1": obs_d1[s], "d1_z": round((obs_d1[s] - m1) / (sd1 or 1e-9), 2),
            "d2": obs_d2[s], "d2_z": round((obs_d2[s] - m2) / (sd2 or 1e-9), 2),
        }
    return {
        "n_pairs": n_pairs,
        "zero_pairs": zero_pairs if not flat_tokens else None,
        "cooccur_events": cooccur_events if not flat_tokens else None,
        "total_outer_6": total_outer_6 if not flat_tokens else None,
        "excl_pct": round(100.0 * (1.0 - cooccur_events / max(1, total_outer_6)), 2) if (not flat_tokens and total_outer_6) else None,
        "concord": concord,
    }


def eval_w60(lines: List[Dict], n_shuffles: int = 500) -> Dict:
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

    rng = random.Random(42)
    nulls = []
    for _ in range(n_shuffles):
        s_tab = {}
        for t in tabs:
            cp = list(tab_blocks[t])
            rng.shuffle(cp)
            s_tab[t] = {tuple(cp[k:k + 3]) for k in range(len(cp) - 2)}
        tot = 0
        for i in range(len(tabs)):
            for j in range(i + 1, len(tabs)):
                if not same_family(tabs[i], tabs[j]):
                    tot += len(s_tab[tabs[i]] & s_tab[tabs[j]])
        nulls.append(tot)
    m, sd = mean_sd(nulls)
    p = (1 + sum(1 for x in nulls if x >= total_cross)) / (n_shuffles + 1)
    top = sorted(pair_hits.items(), key=lambda kv: -kv[1])[:6]
    return {
        "n_tablets": len(tabs),
        "cross_family_3gram_types": total_cross,
        "null_mean": round(m, 2),
        "null_sd": round(sd, 2),
        "z": round((total_cross - m) / (sd or 1e-9), 2),
        "p": round(p, 4),
        "top_pairs": top,
    }


def main() -> None:
    print("Loading lexicons, chants, and external phonetic keys...")
    roussel = load_roussel()
    kk_words, kk_set, kk_bigrams = load_kaikai()
    alba_strict_leaked = load_alba_strict(include_leaked=True, include_single_vowels=True)
    alba_strict_clean_v = load_alba_strict(include_leaked=False, include_single_vowels=True)
    alba_strict_clean_nov = load_alba_strict(include_leaked=False, include_single_vowels=False)
    alba_leaked_only = load_alba_leaked_only()

    alba_grid, alba_types = load_alba_grid()
    kmf_grid, kmf_dets = load_kmasterfleek_key()
    rrlab_grid = load_rrlab_key()

    dedup_10 = [t for t in CLASSIC_13 if t not in DEDUP_DROP]
    alba_lines_13 = load_alba_db_lines(CLASSIC_13)
    alba_lines_10 = load_alba_db_lines(dedup_10)
    simple_lines_10 = load_rongopy_simple_lines(dedup_10)

    csv_rows = []
    def add_csv(section, subject, control, metric, value, detail=""):
        csv_rows.append({
            "section": section, "subject": subject, "control": control,
            "metric": metric, "value": value, "detail": detail,
        })

    # ------------------------------------------------------------------
    # PART 1: Phonetic Keys Stress-Test
    # ------------------------------------------------------------------
    print("Part 1: Stress-testing ALBA_48, KMASTERFLEEK_48, RONGO_LAB_49 (500x nulls)...")
    alba_seps = {"200", "400"}
    p1_results = []

    # ALBA_48 battery
    alba_specs = [
        ("ALBA_48", "ALBA_db_ALL13", alba_lines_13, alba_strict_leaked, "ALBA_STRICT_LEAKED", False, 1, True, True),
        ("ALBA_48", "ALBA_db_ALL13", alba_lines_13, alba_strict_clean_v, "ALBA_STRICT_CLEAN_WITH_V", False, 1, True, True),
        ("ALBA_48", "ALBA_db_ALL13", alba_lines_13, alba_strict_clean_nov, "ALBA_STRICT_CLEAN_LEN2+", False, 2, True, True),
        ("ALBA_48", "ALBA_db_DEDUP10", alba_lines_10, alba_strict_clean_nov, "ALBA_STRICT_CLEAN_LEN2+", False, 2, True, True),
        ("ALBA_48", "ALBA_db_DEDUP10", alba_lines_10, alba_strict_clean_nov, "ALBA_STRICT_CLEAN_LEN4+", False, 4, True, True),
        ("ALBA_48", "ALBA_db_DEDUP10", alba_lines_10, alba_strict_clean_nov, "ALBA_STRICT_CLEAN_LEN2+", True, 2, True, True),
        ("ALBA_48", "ALBA_db_ALL13", alba_lines_13, roussel, "ROUSSEL_1908", False, 1, True, True),
        ("ALBA_48", "ALBA_db_DEDUP10", alba_lines_10, roussel, "ROUSSEL_1908", False, 1, True, True),
        ("ALBA_48", "ALBA_db_DEDUP10", alba_lines_10, roussel, "ROUSSEL_1908_LEN4+", False, 4, True, True),
        ("ALBA_48", "ALBA_db_DEDUP10", alba_lines_10, roussel, "ROUSSEL_1908", True, 1, True, True),
        ("ALBA_48", "ALBA_db_DEDUP10", alba_lines_10, kk_set, "KAIKAI_CHANTS", False, 1, True, True),
        ("ALBA_48", "ALBA_db_DEDUP10", alba_lines_10, kk_set, "KAIKAI_LEN4+", False, 4, True, True),
        ("ALBA_48", "ALBA_db_DEDUP10", alba_lines_10, kk_set, "KAIKAI_CHANTS", True, 1, True, True),
        ("ALBA_48", "rongopy_simple_DEDUP10", simple_lines_10, roussel, "ROUSSEL_1908", False, 1, True, True),
    ]
    for key_n, corp_n, lns, lex, lex_n, uniq, mlen, c_null, f_null in alba_specs:
        r = eval_phonetic_key(
            key_n, corp_n, lns, alba_grid, alba_seps, lex, lex_n,
            kaikai_bigrams=kk_bigrams if "KAIKAI" in lex_n else None,
            type_map=alba_types, n_perms=500, seed=42,
            unique_types=uniq, min_len=mlen,
            run_class_null=c_null, run_freq_vowel_null=f_null,
        )
        p1_results.append(r)

    # Exact leakage hit count from corpus_derived_vocab.txt on ALBA_db ALL_13 & DEDUP_10
    def count_leaked_hits(lns):
        hits = Counter()
        for _tid, _lid, seq in lns:
            for s in segment_line(seq, alba_seps):
                if all(g in alba_grid for g in s):
                    w = "".join(alba_grid[g] for g in s)
                    if w in alba_leaked_only:
                        hits[w] += 1
        return sum(hits.values()), dict(hits.most_common())

    leak_13_n, leak_13_d = count_leaked_hits(alba_lines_13)
    leak_10_n, leak_10_d = count_leaked_hits(alba_lines_10)

    # Single-vowel hit count on ALBA_db
    def count_single_v_hits(lns):
        c = Counter()
        for _tid, _lid, seq in lns:
            for s in segment_line(seq, alba_seps):
                if all(g in alba_grid for g in s):
                    w = "".join(alba_grid[g] for g in s)
                    if w in ("a", "e", "i", "o", "u"):
                        c[w] += 1
        return sum(c.values()), dict(c)
    sv_13_n, sv_13_d = count_single_v_hits(alba_lines_13)

    # ALBA Pozdniakov CV alternation audit
    alba_cv_13 = audit_alba_pozdniakov_cv(alba_lines_13, alba_grid, n_perms=500)
    alba_cv_10 = audit_alba_pozdniakov_cv(alba_lines_10, alba_grid, n_perms=500)

    # KMASTERFLEEK_48 battery (determinatives include 200, 000, 901, 076, 062)
    kmf_specs = [
        ("KMASTERFLEEK_48", "rongopy_simple_DEDUP10", simple_lines_10, roussel, "ROUSSEL_1908", False, 1),
        ("KMASTERFLEEK_48", "rongopy_simple_DEDUP10", simple_lines_10, roussel, "ROUSSEL_1908_LEN4+", False, 4),
        ("KMASTERFLEEK_48", "rongopy_simple_DEDUP10", simple_lines_10, roussel, "ROUSSEL_1908", True, 1),
        ("KMASTERFLEEK_48", "rongopy_simple_DEDUP10", simple_lines_10, kk_set, "KAIKAI_CHANTS", False, 1),
        ("KMASTERFLEEK_48", "rongopy_simple_DEDUP10", simple_lines_10, kk_set, "KAIKAI_LEN4+", False, 4),
    ]
    for key_n, corp_n, lns, lex, lex_n, uniq, mlen in kmf_specs:
        p1_results.append(eval_phonetic_key(
            key_n, corp_n, lns, kmf_grid, kmf_dets, lex, lex_n,
            kaikai_bigrams=kk_bigrams if "KAIKAI" in lex_n else None,
            n_perms=500, seed=42, unique_types=uniq, min_len=mlen,
        ))

    # RONGO_LAB_49 battery (no SEP inside key; split on 200/400/000/901 if absent, here 200/400/000/901 are NOT in mapping)
    rrlab_seps = {"200", "400", "000", "901"}
    for key_n, corp_n, lns, lex, lex_n, uniq, mlen in [
        ("RONGO_LAB_49", "rongopy_simple_DEDUP10", simple_lines_10, roussel, "ROUSSEL_1908", False, 1),
        ("RONGO_LAB_49", "rongopy_simple_DEDUP10", simple_lines_10, roussel, "ROUSSEL_1908_LEN4+", False, 4),
        ("RONGO_LAB_49", "rongopy_simple_DEDUP10", simple_lines_10, roussel, "ROUSSEL_1908", True, 1),
        ("RONGO_LAB_49", "rongopy_simple_DEDUP10", simple_lines_10, kk_set, "KAIKAI_CHANTS", False, 1),
    ]:
        p1_results.append(eval_phonetic_key(
            key_n, corp_n, lns, rrlab_grid, rrlab_seps, lex, lex_n,
            kaikai_bigrams=kk_bigrams if "KAIKAI" in lex_n else None,
            n_perms=500, seed=42, unique_types=uniq, min_len=mlen,
        ))

    for r in p1_results:
        ctrl = f"{r['corpus']}|{'UNIQ' if r['unique_types'] else 'TOK'}"
        add_csv(
            "PHONETIC_KEY", f"{r['key']}:{r['lexicon']}", ctrl,
            "fwd_vs_bwd_pct", f"{r['fwd_rate']}% vs {r['bwd_rate']}%",
            f"fwd={r['fwd_hits']}/{r['n_segs_fwd']},bwd={r['bwd_hits']}/{r['n_segs_bwd']},"
            f"nullA={r['nullA_mean_pct']}+/-{r['nullA_sd_pct']}%(z={r['nullA_z']},p={r['nullA_p']})"
            + (f",nullB={r['nullB_class_mean_pct']}+/-{r['nullB_class_sd_pct']}%(z={r['nullB_class_z']},p={r['nullB_class_p']})" if "nullB_class_z" in r else "")
            + (f",nullC_freqV={r['nullC_freqV_mean_pct']}+/-{r['nullC_freqV_sd_pct']}%(z={r['nullC_freqV_z']},p={r['nullC_freqV_p']})" if "nullC_freqV_z" in r else "")
            + (f",bg_fwd={r['kaikai_bg_fwd']},bg_bwd={r['kaikai_bg_bwd']}" if "kaikai_bg_fwd" in r else ""),
        )
    add_csv("ALBA_AUDIT", "corpus_derived_vocab_leakage", "ALL_13|DEDUP_10", "leaked_hits", f"{leak_13_n}|{leak_10_n}", f"ALL_13={leak_13_d}")
    add_csv("ALBA_AUDIT", "single_vowel_inflation", "ALL_13", "single_v_hits", str(sv_13_n), str(sv_13_d))
    add_csv("ALBA_AUDIT", "pozdniakov_cv_alternation", "ALL_13", "obs_vs_null_pct", f"{alba_cv_13['obs_alt_pct']}% vs {alba_cv_13['null_mean_pct']}%", f"z={alba_cv_13['z']},p={alba_cv_13['p']},VV={alba_cv_13['VV_pct']}%,CSCS={alba_cv_13['CSCS_pct']}%")
    add_csv("ALBA_AUDIT", "pozdniakov_cv_alternation", "DEDUP_10", "obs_vs_null_pct", f"{alba_cv_10['obs_alt_pct']}% vs {alba_cv_10['null_mean_pct']}%", f"z={alba_cv_10['z']},p={alba_cv_10['p']}")

    # ------------------------------------------------------------------
    # PART 2: Frostbyrne & Rochal Mamari Calendar Audit
    # ------------------------------------------------------------------
    print("Part 2: Auditing Frostbyrne (48 calendars) & Rochal (Mamari Ca6-Ca9)...")
    p2 = audit_mamari_and_48_calendars()
    add_csv("CALENDAR", "Mamari_runs_phspaelti", "C.xml", "rule_C_lens", str(p2["phspaelti_mamari"]["rule_C"]), f"A={p2['phspaelti_mamari']['rule_A']},B={p2['phspaelti_mamari']['rule_B']},tail={p2['phspaelti_mamari']['tail_crescents']}")
    add_csv("CALENDAR", "Mamari_runs_rongopy", "C.csv", "rule_C_lens", str(p2["rongopy_mamari"]["rule_C"]), f"A={p2['rongopy_mamari']['rule_A']},B={p2['rongopy_mamari']['rule_B']},tail={p2['rongopy_mamari']['tail_crescents']}")
    for rk, rv in p2["rochal_rules"].items():
        add_csv("CALENDAR", f"Rochal_rule_{rk}", "Metraux_1940", "anchored_and_best", f"anc={rv['anchored_hits']}(p={rv['p_anchored']});best={rv['best_hits']}(off={rv['best_offset']},p={rv['p_best']})", f"lens={rv['lens']},total={rv['total']}")
    add_csv("CALENDAR", "Rochal_Kokore_framing", "Metraux_1940", "p_kokore_framing", str(p2["rochal_kokore_framing"]["p_kokore_framing"]), f"offsets={p2['rochal_kokore_framing']['rule_C_offsets_matching']}")
    add_csv("CALENDAR", "Frostbyrne_ruleC_7bound", "48_calendars", "RPN_mean_rank_p", f"rank={p2['frostbyrne_ruleC_7bound_recomp']['mean_rank']}/48,p={p2['frostbyrne_ruleC_7bound_recomp']['p_panel']}", str(p2["frostbyrne_ruleC_7bound_recomp"]["rapanui"]))
    add_csv("CALENDAR", "Frostbyrne_ruleC_6interior", "48_calendars", "RPN_mean_rank_p", f"rank={p2['frostbyrne_ruleC_6interior_recomp']['mean_rank']}/48,p={p2['frostbyrne_ruleC_6interior_recomp']['p_panel']}", str(p2["frostbyrne_ruleC_6interior_recomp"]["rapanui"]))
    add_csv("CALENDAR", "Kokore_frame_rule_on_48_panel", "48_calendars", "n_framed_by_ruleC", f"{p2['kokore_frame_rule_on_48_panel']['total_calendars_framed_by_ruleC']}/{p2['kokore_frame_rule_on_48_panel']['calendars_with_ge4_group']}", f"RPN={p2['kokore_frame_rule_on_48_panel']['rapanui_results']}")

    # ------------------------------------------------------------------
    # PART 3: Multi-Encoding Sensitivity Test of W42, W54, W58, W60
    # ------------------------------------------------------------------
    print("Part 3: Running encoding-sensitivity audit (4 encodings x W42/W54/W58/W60)...")
    hmap = load_horley_map()
    encodings = {
        "Horley_2021": load_enc_horley(hmap),
        "Barthel_Raw_Base": load_enc_barthel_raw_base(),
        "rongopy_simple": load_enc_rongopy_simple(),
        "phspaelti_RR_corpus": load_enc_phspaelti(),
    }

    p3 = {}
    for enc_name, all_lines in encodings.items():
        is_simple = enc_name == "rongopy_simple"
        is_phsp = enc_name == "phspaelti_RR_corpus"
        dedup_lines = all_lines if is_phsp else [ln for ln in all_lines if ln["tablet"] not in DEDUP_DROP]
        tabs = sorted({ln["tablet"] for ln in dedup_lines})

        n_blocks_d = sum(len(ln["blocks"]) for ln in dedup_lines)
        n_atoms_d = sum(len(b) for ln in dedup_lines for b in ln["blocks"])
        n_multi_d = sum(1 for ln in dedup_lines for b in ln["blocks"] if len(b) >= 2)
        n_l3_d = sum(1 for ln in dedup_lines for b in ln["blocks"] if len(b) >= 3)

        enc_res = {
            "n_tablets_all": len({ln["tablet"] for ln in all_lines}),
            "n_tablets_dedup": len(tabs),
            "tablets_dedup": tabs,
            "dedup_lines": len(dedup_lines),
            "dedup_blocks": n_blocks_d,
            "dedup_atoms": n_atoms_d,
            "dedup_L2": n_multi_d,
            "dedup_L3": n_l3_d,
        }
        if is_simple:
            enc_res["W42_DEDUP"] = eval_w42(dedup_lines, treat_adjacent_as_pairs=True)
            enc_res["W42_UNIQUE"] = None
            enc_res["W54_DEDUP"] = None
            enc_res["W54_UNIQUE"] = None
            enc_res["W58_DEDUP"] = eval_w58(dedup_lines, n_shuffles=500, flat_tokens=True)
            enc_res["W60_DEDUP"] = eval_w60(dedup_lines, n_shuffles=500)
        else:
            enc_res["W42_ALL"] = eval_w42(all_lines)
            enc_res["W42_DEDUP"] = eval_w42(dedup_lines)
            enc_res["W42_UNIQUE"] = eval_w42(dedup_lines, unique_blocks_only=True)
            enc_res["W54_ALL"] = eval_w54(all_lines)
            enc_res["W54_DEDUP"] = eval_w54(dedup_lines)
            enc_res["W54_UNIQUE"] = eval_w54(dedup_lines, unique_blocks_only=True)
            enc_res["W58_DEDUP"] = eval_w58(dedup_lines, n_shuffles=500, flat_tokens=False)
            enc_res["W60_DEDUP"] = eval_w60(dedup_lines, n_shuffles=500)
        p3[enc_name] = enc_res

        # Record key CSV rows
        add_csv("ENCODING", enc_name, "CORPUS", "blocks/atoms/L2/L3", f"{n_blocks_d}/{n_atoms_d}/{n_multi_d}/{n_l3_d}", f"tabs={len(tabs)}({','.join(tabs)})")
        if is_simple:
            adj = enc_res["W42_DEDUP"].get("ADJ_FLAT_ALL", {})
            add_csv("ENCODING", enc_name, "DEDUP_10", "W42_adj_flat_LR", f"{adj.get('lr_pct')}%", f"LR={adj.get('lr')},RL={adj.get('rl')},p={adj.get('p',1):.3e} (ligature boundaries destroyed)")
        else:
            for ctrl_k, label in [("W42_DEDUP", "DEDUP"), ("W42_UNIQUE", "UNIQUE")]:
                w = enc_res[ctrl_k]
                in_all = w.get("IN_ALL", {})
                g2g = w.get("IN_GEO->GEO", {})
                f2g = w.get("IN_FIG->GEO", {})
                add_csv("ENCODING", enc_name, label, "W42_IN_ALL", f"{in_all.get('lr_pct')}%", f"LR={in_all.get('lr')},RL={in_all.get('rl')},p={in_all.get('p',1):.3e}")
                add_csv("ENCODING", enc_name, label, "W42_GEO->GEO", f"{g2g.get('lr_pct')}%", f"LR={g2g.get('lr')},RL={g2g.get('rl')},p={g2g.get('p',1):.3e}")
                add_csv("ENCODING", enc_name, label, "W42_FIG->GEO", f"{f2g.get('lr_pct')}%", f"LR={f2g.get('lr')},RL={f2g.get('rl')},p={f2g.get('p',1):.3e}")
            ac = enc_res["W42_DEDUP"].get("ACROSS_ALL", {})
            add_csv("ENCODING", enc_name, "DEDUP", "W42_ACROSS_ALL", f"{ac.get('lr_pct')}%", f"LR={ac.get('lr')},RL={ac.get('rl')},p={ac.get('p',1):.3e}")
            for ctrl_k, label in [("W54_DEDUP", "DEDUP"), ("W54_UNIQUE", "UNIQUE")]:
                w = enc_res[ctrl_k]
                add_csv("ENCODING", enc_name, label, "W54_slot_monotonic", f"{w['pct']}%", f"ok={w['ok']},viol={w['viol']},p={w['p']:.3e},by_cls={w['by_class']}")
            w58 = enc_res["W58_DEDUP"]
            add_csv("ENCODING", enc_name, "DEDUP", "W58_slot3_mutual_excl", f"{w58['excl_pct']}%", f"zero_pairs={w58['zero_pairs']}/{w58['n_pairs']},cooccur={w58['cooccur_events']}/{w58['total_outer_6']}")
        w58c = enc_res["W58_DEDUP"]["concord"]
        add_csv("ENCODING", enc_name, "DEDUP", "W58_concord_3_10_6", f"3:({w58c['3']['d1_z']},{w58c['3']['d2_z']});10:({w58c['10']['d1_z']},{w58c['10']['d2_z']});6:({w58c['6']['d1_z']},{w58c['6']['d2_z']})", "format=(d1_z,d2_z)")
        w60 = enc_res["W60_DEDUP"]
        add_csv("ENCODING", enc_name, "DEDUP", "W60_cross_family_3gram", str(w60["cross_family_3gram_types"]), f"null={w60['null_mean']}+/-{w60['null_sd']},z={w60['z']},p={w60['p']},top={w60['top_pairs'][:4]}")

    # Write CSV
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["section", "subject", "control", "metric", "value", "detail"])
        w.writeheader()
        w.writerows(csv_rows)

    # Also compute W54 excluding the single Aa7 vertical-stack order conflict (5<->9)
    def eval_w54_no59(lines: List[Dict], unique_blocks_only: bool = False) -> Dict:
        slot_pos = defaultdict(lambda: [0, 0])
        pair_cnt = Counter()
        seen = set()
        for ln in lines:
            for b in ln["blocks"]:
                if len(b) < 3:
                    continue
                if unique_blocks_only:
                    k = tuple(b)
                    if k in seen:
                        continue
                    seen.add(k)
                tail = b[1:]
                for i in range(len(tail)):
                    for j in range(i + 1, len(tail)):
                        a, c = tail[i], tail[j]
                        if a != c and {a, c} != {"5", "9"}:
                            pair_cnt[(a, c)] += 1
        def slot_of(s: str) -> int:
            if s in SLOT1_INNER: return 1
            if s in SLOT2_MEDIAL: return 2
            if s in SLOT3_OUTER: return 3
            return 0
        ok = viol = 0
        for (a, c), cnt in pair_cnt.items():
            sa, sc = slot_of(a), slot_of(c)
            if sa and sc and sa != sc:
                if sa < sc: ok += cnt
                else: viol += cnt
        tot = ok + viol
        return {"ok": ok, "viol": viol, "pct": round(100.0 * ok / tot, 1) if tot else None, "p": binom_two_sided_p(ok, tot)}

    # Also cross-check Horley_2021 vs Barthel_Raw_Base vs phspaelti A..E counts
    ae_compare = {}
    for enc_name in ("Horley_2021", "Barthel_Raw_Base", "phspaelti_RR_corpus"):
        sub = [ln for ln in encodings[enc_name] if ln["tablet"] in {"A", "B", "C", "D", "E"}]
        w42d = eval_w42(sub)
        w54d = eval_w54(sub)
        w54_no59 = eval_w54_no59(sub)
        w58d = eval_w58(sub, n_shuffles=500)
        w60d = eval_w60(sub, n_shuffles=500)
        ae_compare[enc_name] = {
            "blocks": sum(len(ln["blocks"]) for ln in sub),
            "atoms": sum(len(b) for ln in sub for b in ln["blocks"]),
            "W42_IN_ALL": w42d.get("IN_ALL"),
            "W42_GEO_GEO": w42d.get("IN_GEO->GEO"),
            "W42_ACROSS": w42d.get("ACROSS_ALL"),
            "W54": w54d,
            "W54_no59": w54_no59,
            "W58_excl": w58d["excl_pct"],
            "W58_zero": f"{w58d['zero_pairs']}/{w58d['n_pairs']}",
            "W58_cooccur": f"{w58d['cooccur_events']}/{w58d['total_outer_6']}",
            "W60": w60d,
        }
        add_csv("ENCODING_AE_NO59", enc_name, "A-E", "W54_excl_5_9_stack", f"{w54_no59['pct']}%", f"ok={w54_no59['ok']},viol={w54_no59['viol']},p={w54_no59['p']:.3e}")
    # Also add full CSV rows for the 5<->9 check and re-write CSV cleanly
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["section", "subject", "control", "metric", "value", "detail"])
        w.writeheader()
        w.writerows(csv_rows)

    # Build Markdown Report
    md = []
    md.append("# Independent External Claims & Cross-Encoding Sensitivity Audit")
    md.append("")
    md.append("**Script:** [`scripts/external_claims_and_encoding_audit.py`](../scripts/external_claims_and_encoding_audit.py) (pure Python stdlib; zero external dependencies)  ")
    md.append("**CSV Output:** [`data/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.csv`](../data/SWARM_EXTERNAL_CLAIMS_AND_ENCODING_AUDIT.csv)  ")
    md.append("**Controls enforced:** `ALL_13` + `DEDUP_10` (drop `K, P, Q`) + `UNIQUE_TYPES` + `Fwd vs. Bwd` + `≥500×` permutation nulls (Phipson-Smyth `+1` smoothing).")
    md.append("")
    md.append("---")
    md.append("")
    md.append("## Executive Verdict")
    md.append("")
    md.append("| Audit Pillar | Verdict | Headline Evidence |")
    md.append("| :--- | :---: | :--- |")
    md.append("| **1a. `Alba-Research` 48-sign phonetic grid** | **FALSIFIED / CONFOUNDED** | **Circular leakage** (`corpus_derived_vocab.txt` injected into strict validation dictionary), **20/48 signs → 5 vowels** (`a×9, u×5`), **class-preserving null & `len≥4` & `Fwd vs Bwd` collapse** the claimed signal. |")
    md.append("| **1b. `kmasterfleek` 48-sign key (`null-test.ts`)** | **NULL** | No advantage over multiplicity-preserving shuffle or Bwd control on `ROUSSEL_1908` / `KAIKAI`. |")
    md.append("| **1c. `rongorongo-lab` 49-sign key (`best_mapping.json`)** | **NULL** | Consistent with its own author's warning: no genuine Rapa Nui decoding above null/Bwd. |")
    md.append("| **2a. `Frostbyrne` (48-calendar panel) vs. `rochal` (Mamari)** | **RECONCILED** | Different null hypotheses: Rochal's `p=0.007` tests **Kokore-framing** on Métraux's 1 list; Frostbyrne tests **7-boundary exact edge overlap** across 48 calendars (RPN ranks `31.5/48`). Cross-testing the **Kokore-framing rule across all 48 calendars** resolves the conflict directly (see §2). |")
    md.append("| **2b. `rochal` (\"Structure Without Reading\")** | **HIGH-QUALITY / PARTIAL CONFLICT** | Independent confirmation of families, `380.1` lists, `1→9` order, unit word-likeness, and non-verse line structure; challenges over-reading free strokes as affixes and highlights **46% mostly-head / 14% fused-vs-free** attachments. |")
    md.append("| **3. Core claims encoding sensitivity (4 encodings)** | **STRONGLY SURVIVES (LIGATURE-BOUND)** | `W42`, `W54`, `W58`, and `W60` hold across **Horley (2021)**, **raw Barthel (no Horley merge)**, AND independent **phspaelti CEIPP XMLs (`A–F`)** — and **collapse when ligature boundaries are stripped (`rongopy_simple`)**! |")
    md.append("")
    md.append("---")
    md.append("")
    md.append("## 1. Stress-Testing External Phonetic / Syllabic Keys")
    md.append("")
    md.append("### 1.1 Forensic Code Audit of `Alba-Research/rongorongo-decipherment`")
    md.append("")
    md.append("Inspecting `scripts/alba_rongorongo_family_out.py`, `scripts/robustness_checks.py`, and `scripts/alba_rongorongo_pozdniakov.py` revealed **six severe methodological flaws**:")
    md.append("")
    md.append(f"1. **Direct circular data leakage (`data/corpus_derived_vocab.txt`):** The file header literally states *\"words found in decoded rongorongo that are not in any existing dictionary but follow Polynesian CV phonotactics and appear 3+ times on 2+ tablets\"* (14 words: `uu, oeu, araa, ute, urau, ri, oui, aei, amae, ieai, anoenae, uera, uraaraa, oiio`). `load_strict()` injects all 14 — **plus their `haka-`, `-ga`, `-haga`, and reduplicated forms** — straight into the validation dictionary! This accounts for **`{leak_13_n}` hits in `ALL_13` (`{leak_10_n}` in `DEDUP_10`)**: `{leak_13_d}`.")
    md.append(f"2. **Single-vowel injection (`['a','e','i','o','u']`):** `load_strict()` injects single letters `a,e,i,o,u` as valid words (`{sv_13_n}` hits in `ALL_13`: `{sv_13_d}`), while `GRILLE` maps **20 of 48 glyphs to just 5 vowels** (`a×9, u×5, e×2, i×2, o×2`) and assigns those vowels to the **highest-frequency Barthel signs** (`006→a, 003→e, 001→i, 010→o, 061/062/066/009→u`).")
    md.append("3. **Broken permutation null:** Their null shuffles all 48 values *indiscriminately* across frequency ranks, stripping vowels off top-frequency signs and putting rare consonants (`ng, v, hua`) on them. Any random assignment that puts 20 vowels (with `a×9`) on high-frequency glyphs beats that null!")
    md.append("4. **No `Fwd vs. Bwd` reading-direction control:** Real decipherment must score higher forward than backward.")
    md.append("5. **Invalid p-value smoothing & Fisher pooling:** `p = sum(h >= obs) / N` (no `+1` Phipson-Smyth smoothing, floored at `1e-10` inside `-2 sum log(p)`), inflating combined Z-scores; `test_random_grilles` only samples `n_grilles=10`.")
    md.append("6. **Flattened corpus (`rongorongo.db`):** Uses `tablets_simple.json` (18,275 glyphs, 0 ligature dots `.`), destroying all compound-block boundaries.")
    md.append("")
    md.append("### 1.2 Independent Re-Test Table (500× Permutations, `Fwd vs. Bwd`, Exact Multiplicity Control)")
    md.append("")
    md.append("- **Null A (`z_A, p_A`):** Exact multiplicity-preserving shuffle across all 48/49 signs (same multiset of values).")
    md.append("- **Null B (`z_B, p_B`):** Class-preserving shuffle (vowels↔vowels, consonants↔consonants, syllabograms↔syllabograms).")
    md.append("- **Null C (`z_C, p_C`):** Frequency-rank vowel-on-top control (20 vowels shuffled onto the 20 most frequent signs).")
    md.append("")
    md.append("| Key | Corpus | Lexicon | Mode | Fwd Hits (%) | Bwd Hits (%) | Fwd−Bwd | Null A (`z, p`) | Null B Class (`z, p`) | Null C FreqV (`z, p`) |")
    md.append("| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for r in p1_results:
        mode = "UNIQ" if r["unique_types"] else "TOK"
        nb = f"{r['nullB_class_mean_pct']}% (`{r['nullB_class_z']:+.2f}, {r['nullB_class_p']:.3f}`)" if "nullB_class_z" in r else "—"
        nc = f"{r['nullC_freqV_mean_pct']}% (`{r['nullC_freqV_z']:+.2f}, {r['nullC_freqV_p']:.3f}`)" if "nullC_freqV_z" in r else "—"
        md.append(
            f"| `{r['key']}` | `{r['corpus']}` | `{r['lexicon']}` | {mode} | "
            f"`{r['fwd_hits']}/{r['n_segs_fwd']}` (**{r['fwd_rate']}%**) | `{r['bwd_hits']}/{r['n_segs_bwd']}` ({r['bwd_rate']}%) | "
            f"`{r['fwd_minus_bwd_pp']:+.2f} pp` | `{r['nullA_mean_pct']}%` (`{r['nullA_z']:+.2f}, {r['nullA_p']:.3f}`) | {nb} | {nc} |"
        )
    md.append("")
    md.append("**Kaikai adjacent word-bigram matches (`Fwd` vs `Bwd`):**")
    for r in p1_results:
        if "kaikai_bg_fwd" in r:
            md.append(f"- `{r['key']}` ({r['corpus']}, {r['lexicon']}, {'UNIQ' if r['unique_types'] else 'TOK'}): `Fwd = {r['kaikai_bg_fwd']}`, `Bwd = {r['kaikai_bg_bwd']}`")
    md.append("")
    md.append("### 1.3 Audit of Alba's Pozdniakov CV-Alternation Claim (`alba_rongorongo_pozdniakov.py`)")
    md.append("")
    md.append(f"- **`ALL_13` (`n = {alba_cv_13['n_bigrams']}` active bigrams, `20 V` / `27 CS`):** observed `V↔CS` alternation = **`{alba_cv_13['obs_alt_pct']}%`** vs. 500 random `20-V / 27-CS` partitions = **`{alba_cv_13['null_mean_pct']}% ± {alba_cv_13['null_sd_pct']}%`** (`z = {alba_cv_13['z']:+.2f}`, `p = {alba_cv_13['p']:.4f}`). Internal matrix: `{alba_cv_13['matrix']}` (`V→V = {alba_cv_13['VV_pct']}%`, `CS→CS = {alba_cv_13['CSCS_pct']}%`).")
    md.append(f"- **`DEDUP_10` (`n = {alba_cv_10['n_bigrams']}`):** observed **`{alba_cv_10['obs_alt_pct']}%`** vs. null **`{alba_cv_10['null_mean_pct']}% ± {alba_cv_10['null_sd_pct']}%`** (`z = {alba_cv_10['z']:+.2f}`, `p = {alba_cv_10['p']:.4f}`).")
    md.append(f"- **Verdict — FALSIFIED:** ALBA claims `V↔CS` alternation matches Pozdniakov's `75.9%`, but our exact replication on `rongorongo.db` yields only **`{alba_cv_13['obs_alt_pct']}%` (`ALL_13`) / `{alba_cv_10['obs_alt_pct']}%` (`DEDUP_10`)**, indistinguishable from 500 random `20-V / 27-CS` partitions (`z = {alba_cv_13['z']:+.2f}, p = {alba_cv_13['p']:.4f}` and `z = {alba_cv_10['z']:+.2f}, p = {alba_cv_10['p']:.4f}`). Over half of transitions from vowels go straight to another vowel (`V→V = {alba_cv_13['VV_pct']}%`), directly reflecting the 20/48 vowel-heavy mapping (`a×9, u×5`).")
    md.append("- **Note on `ALBA_48` `ROUSSEL_1908` `LEN4+` vs. `Null C`:** Because `ALBA_48` maps **6 signs → `ra`** and **9 signs → `a`**, its `35/439` `ROUSSEL_1908_LEN4+` hits are dominated by `ra`/`a` collisions (`tara×9, aara×5, rara×3, rarara×2, rarau, raua, rano, nara, hara, arai`). `Null C` artificially removes `ra` from high-frequency slots (making `Null C` drop to `2.72%`), whereas exact multiset-preserving **`Null A` is completely non-significant** (`p = 0.341` on `ROUSSEL_1908_LEN4+`, `p = 0.473` on `ALBA_STRICT_CLEAN_LEN4+`), class-preserving **`Null B` is non-significant** (`p = 0.070` / `0.068`), and **`KAIKAI_LEN4+` reverses backward** (`Fwd 1.595% < Bwd 2.733%`, `p = 0.549`; bigrams `Fwd 4/657 < Bwd 6/657`).")
    md.append("")
    md.append("---")
    md.append("")
    md.append("## 2. Audit of `Frostbyrne/rongorongo-tested` & `rochal/rongorongo`")
    md.append("")
    md.append("### 2.1 Mamari Calendar (`Ca6–Ca9`): Reconciling `p = 0.007` (Rochal) vs. `p = 0.674` (Frostbyrne)")
    md.append("")
    md.append(f"- **Independent transcription check of run lengths:**")
    md.append(f"  - `phspaelti C.xml` (`Ca06–Ca09`): Rule A = `{p2['phspaelti_mamari']['rule_A']}` (`sum={sum(p2['phspaelti_mamari']['rule_A'])}`), Rule B = `{p2['phspaelti_mamari']['rule_B']}` (`sum={sum(p2['phspaelti_mamari']['rule_B'])}`), Rule C (excl. `600`) = **`{p2['phspaelti_mamari']['rule_C']}`** (`sum={sum(p2['phspaelti_mamari']['rule_C'])}`), tail crescents = `{p2['phspaelti_mamari']['tail_crescents']}`.")
    md.append(f"  - `rongopy C.csv` (`Ca6–Ca9`): Rule A = `{p2['rongopy_mamari']['rule_A']}` (`sum={sum(p2['rongopy_mamari']['rule_A'])}`), Rule B = `{p2['rongopy_mamari']['rule_B']}` (`sum={sum(p2['rongopy_mamari']['rule_B'])}`), Rule C = **`{p2['rongopy_mamari']['rule_C']}`** (`sum={sum(p2['rongopy_mamari']['rule_C'])}`), tail crescents = `{p2['rongopy_mamari']['tail_crescents']}`.")
    md.append(f"  - Note real transcription omission caught in `rongopy C.csv`: between `Ca7` and `Ca8`, `rongopy C.csv` drops `040-390.041` (present in `phspaelti C.xml` as `Ca08: 040-040-040-390.041-378y-...`), reducing `rongopy`'s crescent count from `26` to `23`. Also `phspaelti C.xml` encodes marker-group 5's opener as `390.600.041` vs. `rongopy`'s `600.390.41`.")
    md.append("")
    md.append(f"- **Rochal `calendar_nights.py` replication (`name_boundaries = {p2['rochal_name_boundaries']}`):**")
    for rk, rv in p2["rochal_rules"].items():
        md.append(f"  - Rule `{rk}` (`{rv['lens']}`, `sum={rv['total']}`): anchored (`offset=0`) = `{rv['anchored_hits']}` (`p = {rv['p_anchored']:.4f}`), best offset (`{rv['best_offset']}`) = `{rv['best_hits']}` (`p = {rv['p_best']:.4f}`).")
    md.append(f"- **Rochal `review_checks.md §8` Kokore-framing rule** (6 interior gaps simultaneously frame nights `5–10` and `19–23` with 0 interior splits): matches at offset **`{p2['rochal_kokore_framing']['rule_C_offsets_matching']}`**, **`p = {p2['rochal_kokore_framing']['p_kokore_framing']:.4f}`** (`{p2['rochal_kokore_framing']['n_draws']}` draws). Note: **Rule C anchored at `offset=0` is NOT significant**; the `p=0.007` result specifically requires `offset=1` (first unit = night 2, placing `152` on Motohi = 18) AND the post-hoc Kokore-framing test statistic.")
    md.append(f"- **Frostbyrne `rr2_calendar.py` independent replication (48 East Polynesian calendars):**")
    md.append(f"  - Minor README doc discrepancy found: Frostbyrne's README lists `RPN2` edges as `4, 10, 18, 23, 25, 27` (6), while the code correctly produces `n_edges = {p2['rpn2_n_edges_check']}` (`{p2['rpn2_edges_sorted']}`, including wraparound edge `29`). Also Frostbyrne wraps `mamari_bounds` to `7` boundaries (adding `30 % 30 = 0`), whereas Rochal uses `6` interior gaps.")
    md.append(f"  - Exact 7-boundary replication: RPN mean rank = **`{p2['frostbyrne_ruleC_7bound_recomp']['mean_rank']}/48`**, `p_panel = {p2['frostbyrne_ruleC_7bound_recomp']['p_panel']:.3f}`, lists `p<0.05`: `{p2['frostbyrne_ruleC_7bound_recomp']['n_lt_005']}` — details: `{p2['frostbyrne_ruleC_7bound_recomp']['rapanui']}`.")
    md.append(f"  - 6-interior-gap sensitivity check (removing wraparound boundary): RPN mean rank = **`{p2['frostbyrne_ruleC_6interior_recomp']['mean_rank']}/48`**, `p_panel = {p2['frostbyrne_ruleC_6interior_recomp']['p_panel']:.3f}`, lists `p<0.05`: `{p2['frostbyrne_ruleC_6interior_recomp']['n_lt_005']}` — details: `{p2['frostbyrne_ruleC_6interior_recomp']['rapanui']}`.")
    md.append(f"  - Frostbyrne's planted positive control is sound (`RPN2→RPN1/3/4` rank `5.35/48` at jitter=0, collapsing to `22.6/48` at jitter=2), confirming the test is calibrated for *exact* boundary alignment.")
    md.append(f"- **New Cross-Test — Rochal's Kokore-framing rule applied to ALL 48 calendars:**")
    kr = p2["kokore_frame_rule_on_48_panel"]
    md.append(f"  - Calendars with at least one `≥4`-night named run: `{kr['calendars_with_ge4_group']}`.")
    md.append(f"  - Calendars whose `≥4`-night run(s) are **framed cleanly** by Mamari Rule C (`[3,6,4,4,5,3,5]`): **`{kr['total_calendars_framed_by_ruleC']}`**!")
    md.append(f"  - Rapanui results: `{kr['rapanui_results']}`.")
    md.append(f"  - All matching calendars: `{kr['matching_calendars']}`.")
    md.append("")
    md.append("### 2.2 `rochal/rongorongo` (\"Structure Without Reading\") — Agreements, Conflicts & Audit Notes")
    md.append("")
    md.append("**Code / Data Hygiene Verified:**")
    md.append("- Rochal's `28 December 2026` review transparently withdrew 15 earlier claims/overstatements (e.g., damage hatching mistaken for glyph gradient, print stroke ratio tracking resolution at `r=-0.76`, unverified box-label shifts, and two `parse_corpus.py` bugs: unpadded `4` vs `004` on `Aa01–Aa02` and `(6 8)!` lacuna notes). Our audit also caught a **1-line lacuna bug in `rongopy` raw `D.csv` (`Da8: (10-20)!*`)**, which our script strips cleanly before parsing.")
    md.append("")
    md.append("**Agreements with Our Waves 42–60 Findings:**")
    md.append("- Parallel families `{H,P,Q}` and `{G,K}` (exact & fuzzy).")
    md.append("- `380.1` list delimiter with word-length mostly-unique entries, partly shared between `G`, `K`, and `E` (`Ev4↔Gr5`).")
    md.append("- Cross-family formula echo `Ev6 ↔ Hv12 ↔ Ra5` (`27 77 34 4 522 700 600 59`).")
    md.append("- Atomic inventory too large for a 45–50-sign CV syllabary under Barthel/Horley numbering; whole units resemble word-level statistics (though slightly more varied, lacking top-10 function-word dominance).")
    md.append("- Bare stroke pair `1→9` is firm (`10:0, p=0.002`).")
    md.append("- Lines are physical units, not textual units; no fixed verse-length period beyond `d=1, 2`.")
    md.append("")
    md.append("**Conflicts / Important Qualifications to Retain:**")
    md.append("- **Free-standing strokes fail affix selectivity (`rochal §6`):** KL divergence left vs. right shows zero one-sided host selectivity for bare `1, 2, 4, 20, 90`. Our `W42/W54` results hold specifically for **fused inside-ligature pairs (`A.B`)**, NOT bare adjacent strokes.")
    md.append("- **Mixed attachment layer (`rochal §24`, `review_checks.md §3–4`):** `46%` of fused attachment tokens (`57%` excl. `76`) are signs that appear more often as heads than attachments, and **`14%` (`60/426`)** of aligned attachment correspondences between copies are fused in one copy and free in the other (`27.6 77.34` on E vs `27 77 34` on H/R).")
    md.append("- **Weak bare-stroke stacking order (`rochal §6`):** With 1 witness per family, only `1→9` (`10:0, p=0.002`) is firm; `2→1` (`17:8, p=0.108`), `4→2` (`16:7, p=0.093`), `2→3` (`4:0, p=0.125`) are not significant alone.")
    md.append("- **Santiago Staff `I` vs `Gv` (`rochal §15`):** Patronymic chaining (`X.76 200 X`) hits `29%` (`10/34, p=0.000`) on `Gv` but only `4%` (`15/401, p=0.249`) on Staff `I` — cautioning against equating Staff triads with genealogies.")
    md.append("")
    md.append("---")
    md.append("")
    md.append("## 3. Cross-Encoding Sensitivity Audit of Our Own Core Claims (W42, W54, W58, W60)")
    md.append("")
    md.append("Tests whether our core structural laws survive changing transcription rules entirely:")
    md.append("1. **`Horley_2021`**: `rongopy` raw CSVs + `horley_encoding.py` (126-sign core, `DEDUP_10`).")
    md.append("2. **`Barthel_Raw_Base`**: `rongopy` raw CSVs, **NO Horley merge/decomposition** (raw base Barthel integers, `DEDUP_10`).")
    md.append("3. **`rongopy_simple`**: `tablets_simple.json` (flattens all `.` ligature boundaries into `-`, `DEDUP_10`).")
    md.append("4. **`phspaelti_RR_corpus`**: Independent CEIPP/Spaelti XMLs (`A..F`, 6 independent tablets preserving `<link>` `.` and `:`).")
    md.append("")
    md.append("### 3.1 Full-Encoding Comparison Table")
    md.append("")
    md.append("| Encoding | Tabs (`DEDUP`) | Blocks / Atoms / `L≥3` | W42 `IN_ALL` (`DEDUP` / `UNIQ`) | W42 `GEO→GEO` (`DEDUP` / `UNIQ`) | W42 `ACROSS` | W54 Monotonic (`DEDUP` / `UNIQ`) | W58 Mutual Excl. | W60 3-Block Echoes (`z, p`) |")
    md.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for enc_name, er in p3.items():
        if enc_name == "rongopy_simple":
            adj = er["W42_DEDUP"].get("ADJ_FLAT_ALL", {})
            w60 = er["W60_DEDUP"]
            md.append(
                f"| **`{enc_name}`** | `{er['n_tablets_dedup']}` | `{er['dedup_blocks']}` / `{er['dedup_atoms']}` / `0` | "
                f"N/A (adj flat: `{adj.get('lr_pct')}%`, `{adj.get('lr')}/{adj.get('rl')}`) | N/A | N/A | N/A (no `.`) | N/A (no `.`) | "
                f"`{w60['cross_family_3gram_types']}` (`z={w60['z']:+.2f}, p={w60['p']:.3f}`) |"
            )
        else:
            in_d = er["W42_DEDUP"].get("IN_ALL", {})
            in_u = er["W42_UNIQUE"].get("IN_ALL", {})
            g_d = er["W42_DEDUP"].get("IN_GEO->GEO", {})
            g_u = er["W42_UNIQUE"].get("IN_GEO->GEO", {})
            ac = er["W42_DEDUP"].get("ACROSS_ALL", {})
            s_d = er["W54_DEDUP"]
            s_u = er["W54_UNIQUE"]
            w58 = er["W58_DEDUP"]
            w60 = er["W60_DEDUP"]
            md.append(
                f"| **`{enc_name}`** | `{er['n_tablets_dedup']}` | `{er['dedup_blocks']}` / `{er['dedup_atoms']}` / `{er['dedup_L3']}` | "
                f"**`{in_d.get('lr_pct')}%`** (`{in_d.get('lr')}/{in_d.get('rl')}`) / **`{in_u.get('lr_pct')}%`** (`{in_u.get('lr')}/{in_u.get('rl')}`) | "
                f"**`{g_d.get('lr_pct')}%`** / **`{g_u.get('lr_pct')}%`** | "
                f"`{ac.get('lr_pct')}%` (`{ac.get('lr')}/{ac.get('rl')}`) | "
                f"**`{s_d['pct']}%`** (`{s_d['ok']}/{s_d['viol']}`) / **`{s_u['pct']}%`** (`{s_u['ok']}/{s_u['viol']}`) | "
                f"**`{w58['excl_pct']}%`** (`{w58['zero_pairs']}/{w58['n_pairs']}`, `{w58['cooccur_events']}/{w58['total_outer_6']}`) | "
                f"`{w60['cross_family_3gram_types']}` (`z={w60['z']:+.2f}, p={w60['p']:.3f}`) |"
            )
    md.append("")
    md.append("### 3.2 Matched `A–E` Subset Check (Exact Same 5 Tablets Across 3 Ligature-Preserving Encodings)")
    md.append("")
    md.append("| Encoding (`A–E` only) | Blocks / Atoms | W42 `IN_ALL` | W42 `GEO→GEO` | W42 `ACROSS` | W54 Monotonic (all) | **W54 excl. `5↔9` stack** | W58 Mutual Excl. | W60 3-Block (`z, p`) |")
    md.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for enc_name, r in ae_compare.items():
        w42i = r["W42_IN_ALL"] or {}
        w42g = r["W42_GEO_GEO"] or {}
        w42a = r["W42_ACROSS"] or {}
        w54 = r["W54"]
        w54n = r["W54_no59"]
        w60 = r["W60"]
        md.append(
            f"| **`{enc_name}`** | `{r['blocks']}` / `{r['atoms']}` | "
            f"`{w42i.get('lr_pct')}%` (`{w42i.get('lr')}/{w42i.get('rl')}`) | "
            f"`{w42g.get('lr_pct')}%` (`{w42g.get('lr')}/{w42g.get('rl')}`) | "
            f"`{w42a.get('lr_pct')}%` (`{w42a.get('lr')}/{w42a.get('rl')}`) | "
            f"`{w54['pct']}%` (`{w54['ok']}/{w54['viol']}`) | "
            f"**`{w54n['pct']}%`** (`{w54n['ok']}/{w54n['viol']}`, `p={w54n['p']:.2e}`) | "
            f"`{r['W58_excl']}%` (`{r['W58_zero']}`, `{r['W58_cooccur']}`) | "
            f"`{w60['cross_family_3gram_types']}` (`z={w60['z']:+.2f}, p={w60['p']:.3f}`) |"
        )
    md.append("")
    md.append("> **MAJOR TRANSCRIPTION CATCH (`Aa7` `009:005` vs. `005.009`):** `phspaelti A.xml` writes the repeated Tahua `Aa07` formula as **`025a.005j.009`** (`24×`, giving `5→9` violations in `W54`), whereas `rongopy A.csv` writes it as a colon-stacked **`025a.009:005j`** (`9→5` OKs in `W54`). This single vertical-stack ordering convention explains the massive `phspaelti` `W54` drop (`35.8%` → **`65.5%`**, `19/10`, `p=0.136` — underpowered on 29 raw `A–E` pairs vs. `Barthel_Raw_Base` `76.9%`, `20/6`, `p=0.0094`) — and confirms that `9→5` in `W54` is **NOT** a safe universal order rule (already flagged formula-inflated at `4:0, p=0.125` unique in `DEDUP_AND_GRAPHIC_CONTROL_AUDIT.md`).")
    md.append("")
    md.append("### 3.3 `W58` `d=1 / d=2` Concord Stability Across Encodings (`z`-scores, 500× line shuffles)")
    md.append("")
    md.append("| Sign | `Horley_2021` (`d1, d2`) | `Barthel_Raw_Base` (`d1, d2`) | `rongopy_simple` flat (`d1, d2`) | `phspaelti` `A–F` (`d1, d2`) |")
    md.append("| :---: | :---: | :---: | :---: | :---: |")
    for s in WAVE58_CORE_11:
        cells = []
        for enc_name in ("Horley_2021", "Barthel_Raw_Base", "rongopy_simple", "phspaelti_RR_corpus"):
            c = p3[enc_name]["W58_DEDUP"]["concord"][s]
            cells.append(f"`{c['d1_z']:+.2f}, {c['d2_z']:+.2f}`")
        md.append(f"| `{s}` | " + " | ".join(cells) + " |")
    md.append("")
    md.append("### 3.4 Key Encoding-Sensitivity Takeaways")
    md.append("")
    md.append("1. **Horley's 126-sign merge is NOT the source of `W42`, `W54`, `W58`, or `W60`:** Every core law holds cleanly under **`Barthel_Raw_Base`** (zero Horley merging!) AND on the independent **`phspaelti_RR_corpus`** CEIPP XMLs (`A–E`/`A–F`) — with the one crucial caveat that **`Aa7`'s colon-stacked `009:005` vs. `005.009` flips `phspaelti`'s raw `W54` from `65.5%` down to `35.8%`**.")
    md.append("2. **Position-preserving caveat on `W58`:** While `W58` Slot-3 mutual exclusion (`99.13–99.20%`) holds across ALL 3 ligature-preserving encodings, note `@geo-fig-layout` (#8) showed it reflects **single-slot positional competition** (not exceeding a position-preserving null: `O/E=1.894, p=0.964`).")
    md.append("3. **Ligature boundaries (`.`) ARE load-bearing:** In **`rongopy_simple`** (which strips all `.` dots and merges fused `A.B` with free `A-B` pairs), `W42` collapses toward chance/inversion (`ADJ_FLAT_ALL`), while `W54` monotonicity and `W58` intra-block mutual exclusion become unmeasurable. This proves why any pipeline using `tablets_simple.json` (including `Alba-Research` and `kmasterfleek`!) **cannot see the script's core bound-ligature syntax**.")
    md.append("4. **`W60` cross-family 3-block echoes** remain massively above within-tablet block-order shuffle nulls across **all four encodings** — including `rongopy_simple` (3-token sequences) and `phspaelti` (`A–F`).")
    md.append("")

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_CSV} ({len(csv_rows)} rows)")
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
