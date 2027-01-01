#!/usr/bin/env python3
"""
kieviet_ids_phonemic_benchmark.py — Tier A Rapa Nui Linguistic Benchmark
(Kieviet 2017 Grammar of Rapa Nui + IDS Rapa Nui 238 Phonemic Lexicon)

Pure Python stdlib (zero external dependencies). Fixed seed for reproducibility.
Outputs:
  - data/SWARM_KIEVIET_IDS_BENCHMARK.csv
  - data/SWARM_KIEVIET_IDS_BENCHMARK_SUMMARY.json
  - analysis/SWARM_KIEVIET_IDS_BENCHMARK.md (generated separately after inspection)

Enforces:
  - ALL_13, DEDUP_10 (dropping parallel copies K, P, Q), UNIQUE_TYPES_DEDUP_10
  - Forward (Fwd) vs Backward (Bwd) controls on every directional test
  - Exact multiplicity control for many-to-one syllable mappings
  - >= 1,000x Monte Carlo permutation nulls (SEED = 20261231)
  - Honest reporting of ʔ-preserving vs ʔ-stripped phonemic modes & loan exclusions
"""

from __future__ import annotations

import csv
import importlib.util
import itertools
import json
import math
import pathlib
import random
import re
import time
import unicodedata
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Set, Tuple

# Paths
REPO_DIR = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongorongo")
RONGOPY_DIR = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongopy")
IDS_FORMS_CSV = REPO_DIR / "research_materials" / "downloads" / "ids_rapanui_238_forms.csv"
IDS_PARAMS_CSV = REPO_DIR / "research_materials" / "downloads" / "ids_parameters.csv"
ROUSSEL_CSV = REPO_DIR / "data" / "ROUSSEL_1908_LEXICON_EXTRACTED.csv"
WAVE57_CSV = REPO_DIR / "data" / "WAVE57_GLOTTOGRAPHIC_AND_REBUS_AUDIT.csv"
OUT_CSV = REPO_DIR / "data" / "SWARM_KIEVIET_IDS_BENCHMARK.csv"
OUT_JSON = REPO_DIR / "data" / "SWARM_KIEVIET_IDS_BENCHMARK_SUMMARY.json"

SEED = 20261231
N_PERMS = 1000
N_PERMS_HOM = 2000
N_PERMS_BE = 1000

DEDUP_DROP = {"K", "P", "Q"}

# Rapa Nui phoneme sets (Kieviet 2017 §2.2, p. 28-33)
RN_CONSONANTS_WITH_GLOTTAL = {"h", "k", "m", "n", "ŋ", "p", "r", "t", "v", "ʔ"}
RN_CONSONANTS_NO_GLOTTAL = {"h", "k", "m", "n", "ŋ", "p", "r", "t", "v"}
RN_VOWELS = {"a", "e", "i", "o", "u"}
MACRON_TO_PLAIN = {"ā": "a", "ē": "e", "ī": "i", "ō": "o", "ū": "u"}
PLAIN_TO_LONG = {"a": "ā", "e": "ē", "i": "ī", "o": "ō", "u": "ū"}

# Kieviet (2017) verified grammatical particle inventory (Tables 5.1, 5.2, 7.1, 7.2, pp. 229-230, 313)
# Preserves glottal stop distinctions (especially ai vs ʔai, a/e/i/o vs ʔa/ʔe/ʔi/ʔo!)
KIEVIET_PARTICLES: Dict[str, List[Tuple[str, str]]] = {
    "PRE_VP_AM": [
        ("he", "neutral aspect"),
        ("i", "perfective aspect"),
        ("e", "imperfective aspect"),
        ("ka", "contiguity aspect"),
        ("ku", "perfect (ku V ʔā)"),
        ("ko", "perfect/prominent"),
        ("mo", "purpose/modal"),
        ("ki", "subordinator/to"),
        ("ana", "irrealis/if"),
        ("ʔo", "lest"),
        ("mai", "subordinator"),
        ("kai", "negator"),
    ],
    "PRE_VP_MOD": [
        ("taʔe", "constituent negator"),
        ("rava", "habitual"),
        ("vara", "habitual"),
        ("ʔata", "degree: more"),
        ("ʔapa", "degree: somewhat"),
        ("haka", "causative"),
    ],
    "POST_VP": [
        ("tahi", "adverb: one/alone"),
        ("iho", "adverb: just"),
        ("takoʔa", "adverb: also"),
        ("hia", "yet"),
        ("rō", "asseverative"),
        ("nō", "limitative"),
        ("mai", "directional: hither"),
        ("atu", "directional: away"),
        ("nei", "PVD proximal"),
        ("ena", "PVD medial"),
        ("era", "PVD distal"),
        ("ai", "PVD anaphoric (no glottal)"),
        ("ʔā", "identity/continuative"),
        ("ʔana", "continuative"),
        ("ʔai", "final particle (glottal)"),
    ],
    "PRE_NP": [
        ("kuā", "collective"),
        ("te", "article"),
        ("he", "predicate article"),
        ("ŋā", "plural"),
        ("mau", "plural/emph"),
        ("ʔi", "locative prep"),
        ("ʔa", "a-possessive prep"),
        ("ʔe", "and"),
        ("a", "proper article/toward"),
        ("e", "agentive"),
        ("o", "o-possessive"),
    ],
    "POST_NP": [
        ("mau", "emphatic"),
        ("nō", "limitative"),
        ("nei", "PND proximal"),
        ("ena", "PND medial"),
        ("era", "PND distal"),
        ("ʔā", "identity marker"),
        ("ʔana", "identity marker"),
        ("ai", "deictic (no glottal)"),
    ],
}

# Build unique particle list preserving glottal-kept & glottal-stripped forms
KIEVIET_PARTICLE_MAP: Dict[str, Set[str]] = defaultdict(set)
for cat, plist in KIEVIET_PARTICLES.items():
    for form, _desc in plist:
        KIEVIET_PARTICLE_MAP[form].add(cat)
KIEVIET_PARTICLE_LIST = sorted(KIEVIET_PARTICLE_MAP.keys())

# Published Core Phonetic Keys (exact, with transparent source tags)
PUBLISHED_KEYS: Dict[str, Dict] = {
    "Davletshin_2012_2022": {
        "mapping": {"1": "ki", "76": "ko", "2": "e", "600": "ma", "21": "a", "200": "te"},
        "source": "Davletshin (2012 JSO 134 / 2022 JPS 131(2) summary per Wave 38/39)",
        "many_to_one": False,
    },
    "Korovina_2026_Core": {
        "mapping": {"200": "a", "6": "i", "4": "ka", "1": "e", "10": "ko"},
        "source": "Korovina (2026 LT4HALA p.181: 200=a/i, 6=i/te) + rongopy top ranks",
        "many_to_one": False,
    },
    "Korovina_2026_Alt": {
        "mapping": {"200": "i", "6": "te", "4": "i", "1": "a", "10": "e"},
        "source": "Korovina (2026 LT4HALA p.181 alt) + rongopy (many-to-one: 200,4->i)",
        "many_to_one": True,
    },
    "Horley_Pozdniakov_Core": {
        "mapping": {"6": "a", "2": "a", "600": "ta", "1": "e", "200": "te"},
        "source": "Horley / Pozdniakov (2007) core (many-to-one: 6,2->a)",
        "many_to_one": True,
    },
    "Horley_Pozdniakov_1to1": {
        "mapping": {"6": "a", "600": "ta", "1": "e", "200": "te"},
        "source": "Horley / Pozdniakov core minus duplicate 2=a (strictly 1-to-1)",
        "many_to_one": False,
    },
    "deSouza_2023_StarEnd_README": {
        "mapping": {"4": "ka", "6": "a", "1": "e", "10": "ko", "600": "i", "711": "na"},
        "source": "Reconstructed rank-aligned from rongopy README.md pp.64-130 (Wave 39 script absent)",
        "many_to_one": False,
    },
    "Davletshin_2012_Tahi_Hi": {
        "mapping": {"40": "ta", "200": "hi", "6": "a"},
        "source": "Davletshin (2012 JPS 121(3):264) test proxy (040=tahi[logog], StandingMan=hi)",
        "many_to_one": False,
    },
    "Davletshin_2012_Tahi_I": {
        "mapping": {"40": "ta", "200": "i", "6": "a"},
        "source": "Davletshin (2012 JPS 121(3):264) test proxy (040=tahi[logog], StandingMan=i)",
        "many_to_one": False,
    },
}

# Wave 54 / Round 1 verified slot groups for comparison in Module (c)
SLOT1_INNER = {"270", "200", "600", "1", "256", "9"}
SLOT2_MEDIAL = {"6", "10", "61", "62"}
SLOT3_OUTER = {"3", "76", "5", "74", "711", "8", "52", "63"}
DISC_NEW_OUTER = {"37", "77"}
SUPP_SIGN = ("6", "rima", "SUPPLEMENTARY_NOT_IN_CMH23", False)

# ---------------------------------------------------------------------------
# Normalization & Strict Kieviet (2017) §2.3.1 (C)V(ː) Syllabification
# ---------------------------------------------------------------------------

def norm_rn_word(raw: str, keep_glottal: bool = True, keep_length: bool = False) -> str:
    """Normalize a Rapa Nui lexical string into canonical NFC phonemic representation."""
    s = unicodedata.normalize("NFC", raw.strip().lower())
    # Standardize glottal variants
    s = s.replace("ꞌ", "ʔ").replace("ʼ", "ʔ").replace("'", "ʔ").replace("ʻ", "ʔ")
    # Standardize velar nasal if written 'ng' or 'g' in Roussel/Kaikai/Metoro
    # For IDS we keep native ŋ, handled separately in orthography helper
    if not keep_length:
        s = "".join(MACRON_TO_PLAIN.get(ch, ch) for ch in s)
        # Strip any residual combining macron
        s = s.replace("\u0304", "")
    if not keep_glottal:
        s = s.replace("ʔ", "")
    return s


def norm_ng_to_ascii(s: str) -> str:
    """Map ŋ -> g (Roussel/Metoro convention) and drop macron/glottal for ASCII matching."""
    out = norm_rn_word(s, keep_glottal=False, keep_length=False)
    out = out.replace("ŋ", "g").replace("ng", "g")
    out = re.sub(r"[^a-z]", "", out)
    return out


def norm_ng_standard(s: str, keep_glottal: bool = True, keep_length: bool = False) -> str:
    """Canonical internal phonemic form: ŋ kept, optional ʔ & vowel length."""
    s = norm_rn_word(s, keep_glottal=keep_glottal, keep_length=keep_length)
    s = s.replace("ng", "ŋ")
    return s


def syllabify_word_cv(
    word: str,
    keep_glottal: bool = True,
    keep_length: bool = False,
    ng_as_g: bool = False,
    strict_native: bool = True,
) -> Tuple[List[str], bool]:
    """
    Syllabify a single Rapa Nui word strictly per Kieviet (2017) §2.3.1:
    Every syllable is (C)V(ː); NO diphthongs — consecutive vowels are separate syllables.
    Returns (syllables, is_clean_native).
    """
    s = norm_rn_word(word, keep_glottal=keep_glottal, keep_length=keep_length)
    if ng_as_g:
        s = s.replace("ng", "g").replace("ŋ", "g")
        cons = {"h", "k", "m", "n", "g", "p", "r", "t", "v"} | ({"ʔ"} if keep_glottal else set())
    else:
        s = s.replace("ng", "ŋ")
        cons = RN_CONSONANTS_WITH_GLOTTAL if keep_glottal else RN_CONSONANTS_NO_GLOTTAL
    # Remove hyphens inside lexical entries (e.g. rare-rare -> rarerare, vai-kava -> vaikava)
    s = s.replace("-", "")
    if not s:
        return [], True

    vowel_set = set(RN_VOWELS) | (set(PLAIN_TO_LONG.values()) if keep_length else set())
    syls: List[str] = []
    i = 0
    n = len(s)
    clean = True
    while i < n:
        ch = s[i]
        if ch in cons:
            if i + 1 < n and s[i + 1] in vowel_set:
                syls.append(ch + s[i + 1])
                i += 2
            else:
                clean = False
                if not strict_native:
                    # Drop illicit coda/cluster consonant in non-strict mode
                    i += 1
                else:
                    return [], False
        elif ch in vowel_set:
            syls.append(ch)
            i += 1
        else:
            clean = False
            if strict_native:
                return [], False
            i += 1
    return syls, clean


def syllabify_phrase(
    text: str,
    keep_glottal: bool = True,
    keep_length: bool = False,
    ng_as_g: bool = False,
    strict_native: bool = True,
) -> Tuple[List[List[str]], bool]:
    """Split a phrase/entry into word-level syllable lists."""
    # Split on whitespace and hyphens? No: keep hyphens splitting compounds or inside words:
    # For IDS we also keep raw hyphenated subwords for reduplication analysis separately.
    words = [w for w in re.split(r"[\s,;:.!?()\"'/]+", text.strip()) if w]
    out: List[List[str]] = []
    all_clean = True
    for w in words:
        syls, ok = syllabify_word_cv(
            w,
            keep_glottal=keep_glottal,
            keep_length=keep_length,
            ng_as_g=ng_as_g,
            strict_native=strict_native,
        )
        if not ok:
            all_clean = False
            if strict_native:
                return [], False
        if syls:
            out.append(syls)
    return out, all_clean


# ---------------------------------------------------------------------------
# Load Corpora (IDS 238, Roussel 1908, Kaikai chants, Rongorongo)
# ---------------------------------------------------------------------------

def load_ids_rapanui() -> Tuple[List[Dict], Dict[str, Dict]]:
    params: Dict[str, Dict] = {}
    with IDS_PARAMS_CSV.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            params[row["ID"]] = row
    entries: List[Dict] = []
    with IDS_FORMS_CSV.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            form = row["Form"].strip()
            pid = row["Parameter_ID"].strip()
            pinfo = params.get(pid, {})
            # Identify explicit loans (Spanish/Tahitian z, c, f)
            has_loan_char = any(ch in form.lower() for ch in ("z", "c", "f", "b", "d", "l", "s", "w", "x", "y", "j", "q"))
            entries.append({
                "id": row["ID"],
                "param_id": pid,
                "param_name": pinfo.get("Name", ""),
                "concepticon_gloss": pinfo.get("Concepticon_Gloss", ""),
                "form_raw": form,
                "comment": row.get("Comment", ""),
                "has_loan_char": has_loan_char,
            })
    return entries, params


def load_roussel() -> List[Dict]:
    rows: List[Dict] = []
    with ROUSSEL_CSV.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            toks = [t.strip().lower() for t in row["rapanui_tokens_filtered"].split() if t.strip()]
            rows.append({
                "entry_id": row["entry_id"],
                "headword": row["french_headword"],
                "tokens": toks,
                "raw_def": row["raw_ocr_definition"],
            })
    return rows


def load_kaikai_lines() -> List[List[str]]:
    """Load archaic Rapa Nui kaikai chants from rongopy/rapa_nui_texts/."""
    lines: List[List[str]] = []
    for fname in ("barthel.txt", "blixen.txt", "fischer.txt"):
        path = RONGOPY_DIR / "rapa_nui_texts" / fname
        if not path.exists():
            continue
        for raw_line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "[" in raw_line or not raw_line.strip():
                continue
            words = [w.lower() for w in re.findall(r"[a-zA-Z]+", raw_line) if w]
            if words:
                lines.append(words)
    return lines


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
    return m.group(1) + m.group(2).lower()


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


def load_rongopy_raw_tablets(horley_map: Dict[str, str]) -> List[Dict]:
    """Load all 13 tablets directly from rongopy/ga_lstm/tablets/raw/*.csv (zero sibling deps)."""
    raw_dir = RONGOPY_DIR / "ga_lstm" / "tablets" / "raw"
    lines_out: List[Dict] = []
    for path in sorted(raw_dir.glob("*.csv")):
        tablet = path.stem
        with path.open(encoding="utf-8") as f:
            for row in csv.reader(f):
                if len(row) < 2:
                    continue
                line_id = row[0].strip()
                seq = row[1].strip().rstrip("*")
                barthel_blocks: List[List[str]] = []
                horley_blocks: List[List[str]] = []
                for grp in seq.split("-"):
                    grp = grp.strip()
                    if not grp:
                        continue
                    b_parts: List[str] = []
                    h_parts: List[str] = []
                    for part in re.split(r"[.:]+", grp):
                        bt = clean_barthel_token(part)
                        if bt:
                            b_parts.append(bt)
                        h_parts.extend(map_horley(part, horley_map))
                    if h_parts:
                        horley_blocks.append(h_parts)
                    if b_parts:
                        barthel_blocks.append(b_parts)
                if horley_blocks:
                    lines_out.append({
                        "tablet": tablet,
                        "line_id": line_id,
                        "barthel_blocks": barthel_blocks,
                        "horley_blocks": horley_blocks,
                    })
    return lines_out


# ---------------------------------------------------------------------------
# Statistical Helpers (Pure Stdlib)
# ---------------------------------------------------------------------------

def shannon_entropy(counter: Counter) -> float:
    tot = sum(counter.values())
    if tot == 0:
        return 0.0
    h = 0.0
    for c in counter.values():
        if c > 0:
            p = c / tot
            h -= p * math.log2(p)
    return h


def conditional_entropies(seqs: Sequence[Sequence[str]]) -> Tuple[float, float, float, float]:
    """Return (H1, H2_fwd, H2_bwd, MI_bigram) computed strictly within sequences."""
    uni = Counter()
    bi_fwd = Counter()
    bi_bwd = Counter()
    ctx_fwd = Counter()
    ctx_bwd = Counter()
    for seq in seqs:
        for t in seq:
            uni[t] += 1
        for i in range(len(seq) - 1):
            a, b = seq[i], seq[i + 1]
            bi_fwd[(a, b)] += 1
            ctx_fwd[a] += 1
            bi_bwd[(b, a)] += 1
            ctx_bwd[b] += 1
    h1 = shannon_entropy(uni)
    tot_bi = sum(bi_fwd.values())
    if tot_bi == 0:
        return h1, 0.0, 0.0, 0.0
    h2_fwd = 0.0
    for (a, b), c in bi_fwd.items():
        p_ab = c / tot_bi
        p_b_a = c / ctx_fwd[a]
        h2_fwd -= p_ab * math.log2(p_b_a)
    h2_bwd = 0.0
    for (b, a), c in bi_bwd.items():
        p_ba = c / tot_bi
        p_a_b = c / ctx_bwd[b]
        h2_bwd -= p_ba * math.log2(p_a_b)
    return h1, h2_fwd, h2_bwd, h1 - h2_fwd


def zipf_slope_ols(counter: Counter, top_k: int = 40) -> float:
    vals = [c for _, c in counter.most_common(top_k) if c > 0]
    if len(vals) < 3:
        return 0.0
    xs = [math.log(i + 1) for i in range(len(vals))]
    ys = [math.log(v) for v in vals]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den > 0 else 0.0


def zipf_cosine(c1: Counter, c2: Counter, top_k: int = 40) -> float:
    v1 = [c for _, c in c1.most_common(top_k)]
    v2 = [c for _, c in c2.most_common(top_k)]
    k = min(len(v1), len(v2))
    if k == 0:
        return 0.0
    v1, v2 = v1[:k], v2[:k]
    n1 = math.sqrt(sum(x * x for x in v1))
    n2 = math.sqrt(sum(x * x for x in v2))
    if n1 == 0 or n2 == 0:
        return 0.0
    return sum(a * b for a, b in zip(v1, v2)) / (n1 * n2)


def reduplication_metrics(seqs: Sequence[Sequence[str]]) -> Dict[str, float]:
    """Compute AA, ABAB (x!=y), ABCABC (not all same), A_X_A_Y vs X_A_Y_A symmetry per 1,000 tokens."""
    n_tok = sum(len(s) for s in seqs)
    n_bg = sum(max(0, len(s) - 1) for s in seqs)
    n_4 = sum(max(0, len(s) - 3) for s in seqs)
    n_6 = sum(max(0, len(s) - 5) for s in seqs)
    aa = abab = abab_any = abcabc = axay = xaya = 0
    for s in seqs:
        L = len(s)
        for i in range(L - 1):
            if s[i] == s[i + 1]:
                aa += 1
        for i in range(L - 3):
            if s[i] == s[i + 2] and s[i + 1] == s[i + 3]:
                abab_any += 1
                if s[i] != s[i + 1]:
                    abab += 1
            if s[i] == s[i + 2] and s[i + 1] != s[i + 3]:
                axay += 1
            if s[i + 1] == s[i + 3] and s[i] != s[i + 2]:
                xaya += 1
        for i in range(L - 5):
            if s[i : i + 3] == s[i + 3 : i + 6] and len(set(s[i : i + 3])) >= 2:
                abcabc += 1
    tot_anch = axay + xaya
    return {
        "n_tokens": n_tok,
        "aa_count": aa,
        "aa_pct_bg": (100.0 * aa / n_bg) if n_bg else 0.0,
        "aa_per_1k": (1000.0 * aa / n_tok) if n_tok else 0.0,
        "abab_count": abab,
        "abab_per_1k": (1000.0 * abab / n_tok) if n_tok else 0.0,
        "abab_pct_4": (100.0 * abab / n_4) if n_4 else 0.0,
        "abab_any_count": abab_any,
        "abcabc_count": abcabc,
        "abcabc_per_1k": (1000.0 * abcabc / n_tok) if n_tok else 0.0,
        "axay_count": axay,
        "xaya_count": xaya,
        "prefix_anchor_pct": (100.0 * axay / tot_anch) if tot_anch else 50.0,
    }


def branching_entropy_polarity(seqs: Sequence[Sequence[str]]) -> Dict[str, float]:
    """
    Compute mean token-level forward branching entropy H(next | curr) and
    backward branching entropy H(prev | curr) weighted by token occurrence,
    plus polarity = mean_BE_bwd - mean_BE_fwd (and edge-type entropy).
    """
    fwd_next: Dict[str, Counter] = defaultdict(Counter)
    bwd_prev: Dict[str, Counter] = defaultdict(Counter)
    freq = Counter()
    for s in seqs:
        for i, tok in enumerate(s):
            freq[tok] += 1
            if i + 1 < len(s):
                fwd_next[tok][s[i + 1]] += 1
            if i > 0:
                bwd_prev[tok][s[i - 1]] += 1
    # Token-weighted average over tokens with both contexts
    w_tot = 0
    be_fwd_sum = 0.0
    be_bwd_sum = 0.0
    for tok, c in freq.items():
        if fwd_next[tok] and bwd_prev[tok]:
            be_fwd_sum += c * shannon_entropy(fwd_next[tok])
            be_bwd_sum += c * shannon_entropy(bwd_prev[tok])
            w_tot += c
    # Also exact bigram-boundary transition H2_bwd vs H2_fwd
    h1, h2_fwd, h2_bwd, mi = conditional_entropies(seqs)
    return {
        "weighted_BE_fwd": be_fwd_sum / w_tot if w_tot else 0.0,
        "weighted_BE_bwd": be_bwd_sum / w_tot if w_tot else 0.0,
        "BE_bwd_minus_fwd": (be_bwd_sum - be_fwd_sum) / w_tot if w_tot else 0.0,
        "H2_fwd": h2_fwd,
        "H2_bwd": h2_bwd,
        "H2_bwd_minus_fwd": h2_bwd - h2_fwd,
        "H1": h1,
        "MI": mi,
    }


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    if len(a) > len(b):
        a, b = b, a
    prev = list(range(len(a) + 1))
    for j, cb in enumerate(b, 1):
        curr = [j]
        for i, ca in enumerate(a, 1):
            curr.append(min(prev[i] + 1, curr[i - 1] + 1, prev[i - 1] + (0 if ca == cb else 1)))
        prev = curr
    return prev[-1]


def mean_std(vals: Sequence[float]) -> Tuple[float, float]:
    n = len(vals)
    if n == 0:
        return 0.0, 0.0
    m = sum(vals) / n
    if n == 1:
        return m, 0.0
    v = sum((x - m) ** 2 for x in vals) / (n - 1)
    return m, math.sqrt(v)


def spearman_rho(xs: Sequence[float], ys: Sequence[float]) -> float:
    def rankdata(arr: Sequence[float]) -> List[float]:
        indexed = sorted(enumerate(arr), key=lambda x: x[1])
        ranks = [0.0] * len(arr)
        i = 0
        while i < len(indexed):
            j = i
            while j + 1 < len(indexed) and indexed[j + 1][1] == indexed[i][1]:
                j += 1
            r = (i + j) / 2.0 + 1.0
            for k in range(i, j + 1):
                ranks[indexed[k][0]] = r
            i = j + 1
        return ranks

    rx, ry = rankdata(xs), rankdata(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return num / (dx * dy) if dx > 0 and dy > 0 else 0.0


def perm_diff_test(a_vals: Sequence[float], b_vals: Sequence[float], n_perms: int, rng: random.Random) -> Tuple[float, float, float]:
    """Two-sided permutation test for mean(a) - mean(b). Returns (diff, z, p_two_sided)."""
    na, nb = len(a_vals), len(b_vals)
    obs = (sum(a_vals) / na) - (sum(b_vals) / nb)
    pooled = list(a_vals) + list(b_vals)
    diffs = []
    ge = 0
    for _ in range(n_perms):
        rng.shuffle(pooled)
        d = (sum(pooled[:na]) / na) - (sum(pooled[na:]) / nb)
        diffs.append(d)
        if abs(d) >= abs(obs) - 1e-12:
            ge += 1
    m, sd = mean_std(diffs)
    z = (obs - m) / sd if sd > 0 else 0.0
    p = (ge + 1) / (n_perms + 1)
    return obs, z, p


def wilson_ci(k: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


# ---------------------------------------------------------------------------
# Bigram Language Model for Module (b1)
# ---------------------------------------------------------------------------

class BigramLM:
    def __init__(self, seqs: Sequence[Sequence[str]], alpha: float = 0.5):
        self.uni = Counter()
        self.bi = Counter()
        for s in seqs:
            for t in s:
                self.uni[t] += 1
            for i in range(len(s) - 1):
                self.bi[(s[i], s[i + 1])] += 1
        self.vocab = sorted(self.uni.keys())
        self.V = len(self.vocab)
        self.alpha = alpha
        self.total_bi = sum(self.bi.values())
        self.denom_cache = {t: self.uni[t] + self.alpha * self.V for t in self.vocab}
        # Precompute context denominator from outgoing bigrams
        self.out_tot = Counter()
        for (a, _), c in self.bi.items():
            self.out_tot[a] += c
        self.log2_probs: Dict[Tuple[str, str], float] = {}
        for a in self.vocab:
            denom = self.out_tot[a] + self.alpha * self.V
            for b in self.vocab:
                self.log2_probs[(a, b)] = math.log2((self.bi[(a, b)] + self.alpha) / denom)
        self.oov_log2 = math.log2(self.alpha / (self.alpha * max(1, self.V)))

    def score_pairs(self, pair_counts: Dict[Tuple[str, str], int], mapping: Dict[str, str], reverse: bool = False) -> Tuple[int, float]:
        tot_n = 0
        tot_ll = 0.0
        for (s1, s2), c in pair_counts.items():
            if reverse:
                s1, s2 = s2, s1
            y1 = mapping[s1]
            y2 = mapping[s2]
            tot_ll += c * self.log2_probs.get((y1, y2), self.oov_log2)
            tot_n += c
        return tot_n, (tot_ll / tot_n if tot_n else 0.0)


def extract_sign_pairs(lines: Sequence[Sequence[str]], key_signs: Set[str]) -> Dict[Tuple[str, str], int]:
    """Count adjacent sign pairs (s1, s2) within lines where BOTH signs are in key_signs."""
    pc: Counter = Counter()
    for line in lines:
        for i in range(len(line) - 1):
            a, b = line[i], line[i + 1]
            if a in key_signs and b in key_signs:
                pc[(a, b)] += 1
    return dict(pc)


def unique_multiset_perms(items: Sequence[str]) -> List[Tuple[str, ...]]:
    return sorted(set(itertools.permutations(items)))


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def load_rongorongo_via_rongopy_csvs(horley_map: Dict[str, str]) -> List[Dict]:
    """Parse rongopy corpus directly via git show on tablets / existing helper."""
    # Check rongopy/data/data or reuse geo_fig_and_slot_audit.py loader
    spec = importlib.util.spec_from_file_location(
        "gfsa", REPO_DIR / "scripts" / "geo_fig_and_slot_audit.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    # Try known loader function names
    if hasattr(mod, "load_corpus"):
        res = mod.load_corpus(RONGOPY_DIR, horley_map)
        return res
    raise RuntimeError("Could not find load_corpus in geo_fig_and_slot_audit.py")


def build_rongorongo_lines_direct(horley_map: Dict[str, str]) -> List[Dict]:
    """Direct, self-contained loader for rongopy CSVs (zero dependency on sibling scripts)."""
    import subprocess

    # First check if CSVs are on disk or inside git/data
    csv_dir = RONGOPY_DIR / "data"
    # List tablet CSVs using git ls-tree inside rongopy OR inspect rongopy/data/data
    # Wait: check how geo_fig_and_slot_audit.py actually loads tablets!
    raw_dir = RONGOPY_DIR / "data" / "data"
    if raw_dir.is_file():
        import pickle
        # Check magic bytes — NO, never unpickle blindly; inspect scripts instead
        pass
    raise RuntimeError("Need direct tablet JSON/CSV path check.")


def main() -> None:
    t0 = time.time()
    rng = random.Random(SEED)
    csv_rows: List[Dict] = []

    def add_row(module: str, subgroup: str, corpus: str, metric: str, value, extra: str = "", verdict: str = "") -> None:
        csv_rows.append({
            "module": module,
            "subgroup": subgroup,
            "corpus": corpus,
            "metric": metric,
            "value": f"{value:.6f}" if isinstance(value, float) else str(value),
            "extra": extra,
            "verdict": verdict,
        })

    # --- 1. Inspect & Load Corpora ---
    print("[1/5] Loading IDS Rapa Nui 238, Roussel 1908, Kaikai chants, and Rongorongo...")
    ids_entries, ids_params = load_ids_rapanui()
    roussel_rows = load_roussel()
    kaikai_word_lines = load_kaikai_lines()
    horley_map = load_horley_map()

    # Load all 13 tablets directly from rongopy/ga_lstm/tablets/raw/*.csv
    rr_tablets = load_rongopy_raw_tablets(horley_map)
    print(f"  Loaded {len(rr_tablets)} lines across {len(set(r['tablet'] for r in rr_tablets))} tablets")

    # =========================================================================
    # MODULE (a): IDS Rapa Nui 238 Phonemic (C)V Syllables vs Roussel vs RR
    # =========================================================================
    print("[2/5] Module (a): IDS phonemic (C)V distributions, glottal impact, Zipf, H1/H2, reduplication...")

    # Separate native vs loan-character IDS entries
    ids_native = [e for e in ids_entries if not e["has_loan_char"]]
    ids_loans = [e for e in ids_entries if e["has_loan_char"]]
    print(f"  IDS entries: {len(ids_entries)} total | {len(ids_native)} native-phonology | {len(ids_loans)} loan-char excluded")

    # Build syllabified corpora
    def syllabify_ids(entries: List[Dict], keep_glottal: bool, keep_length: bool) -> Tuple[List[List[str]], List[List[str]], int]:
        """Returns (word_level_seqs, entry_level_seqs, skipped_count)."""
        word_seqs: List[List[str]] = []
        entry_seqs: List[List[str]] = []
        skipped = 0
        for e in entries:
            w_syls_list, ok = syllabify_phrase(e["form_raw"], keep_glottal=keep_glottal, keep_length=keep_length, strict_native=True)
            if not ok or not w_syls_list:
                skipped += 1
                continue
            flat: List[str] = []
            for ws in w_syls_list:
                word_seqs.append(ws)
                flat.extend(ws)
            entry_seqs.append(flat)
        return word_seqs, entry_seqs, skipped

    ids_kept_w, ids_kept_e, ids_kept_skip = syllabify_ids(ids_native, True, False)
    ids_strip_w, ids_strip_e, ids_strip_skip = syllabify_ids(ids_native, False, False)
    ids_kept_m_w, ids_kept_m_e, ids_kept_m_skip = syllabify_ids(ids_native, True, True)
    ids_strip_m_w, ids_strip_m_e, ids_strip_m_skip = syllabify_ids(ids_native, False, True)

    # Deduplicated unique IDS lemmas (form_raw unique)
    seen_forms = set()
    ids_unique_native = []
    for e in ids_native:
        if e["form_raw"] not in seen_forms:
            seen_forms.add(e["form_raw"])
            ids_unique_native.append(e)
    ids_kept_u_w, _, _ = syllabify_ids(ids_unique_native, True, False)
    ids_strip_u_w, _, _ = syllabify_ids(ids_unique_native, False, False)

    # Quantify minimal-pair homograph mergers when ʔ is stripped!
    kept_to_stripped: Dict[str, str] = {}
    stripped_to_kept: Dict[str, Set[str]] = defaultdict(set)
    for e in ids_native:
        fk = norm_rn_word(e["form_raw"], keep_glottal=True, keep_length=True)
        fs = norm_rn_word(e["form_raw"], keep_glottal=False, keep_length=True)
        kept_to_stripped[fk] = fs
        stripped_to_kept[fs].add(fk)
    merged_groups = {fs: sorted(fks) for fs, fks in stripped_to_kept.items() if len(fks) >= 2}
    # Same without macron
    sk_nom: Dict[str, Set[str]] = defaultdict(set)
    for e in ids_native:
        fk = norm_rn_word(e["form_raw"], keep_glottal=True, keep_length=False)
        fs = norm_rn_word(e["form_raw"], keep_glottal=False, keep_length=False)
        sk_nom[fs].add(fk)
    merged_groups_nomacron = {fs: sorted(fks) for fs, fks in sk_nom.items() if len(fks) >= 2}

    # Roussel 1908 syllabification (OCR noisy — compare strict vs non-strict)
    roussel_words_all = [t for r in roussel_rows for t in r["tokens"]]
    roussel_w_strict: List[List[str]] = []
    roussel_skip = 0
    for w in roussel_words_all:
        syls, ok = syllabify_word_cv(w, keep_glottal=False, keep_length=False, ng_as_g=True, strict_native=True)
        if ok and syls:
            roussel_w_strict.append(syls)
        else:
            roussel_skip += 1

    # Unique Roussel types (fair comparison to IDS lexicon!)
    roussel_unique_toks = sorted(set(roussel_words_all))
    roussel_u_strict: List[List[str]] = []
    for w in roussel_unique_toks:
        syls, ok = syllabify_word_cv(w, keep_glottal=False, keep_length=False, ng_as_g=True, strict_native=True)
        if ok and syls:
            roussel_u_strict.append(syls)

    # Kaikai chants (lines & words)
    kaikai_syl_lines: List[List[str]] = []
    kaikai_syl_words: List[List[str]] = []
    for lw in kaikai_word_lines:
        l_syls: List[str] = []
        for w in lw:
            syls, ok = syllabify_word_cv(w, keep_glottal=False, keep_length=False, ng_as_g=True, strict_native=False)
            if syls:
                kaikai_syl_words.append(syls)
                l_syls.extend(syls)
        if l_syls:
            kaikai_syl_lines.append(l_syls)

    # Rongorongo corpora (ALL_13, DEDUP_10, UNIQUE_TYPES_DEDUP_10)
    # rr_tablets dict structure checked dynamically
    rr_lines_h13: List[List[str]] = []
    rr_lines_h10: List[List[str]] = []
    rr_lines_b13: List[List[str]] = []
    rr_lines_b10: List[List[str]] = []
    rr_blocks_h13: List[List[str]] = []
    rr_blocks_h10: List[List[str]] = []
    rr_blocks_b13: List[List[str]] = []
    rr_blocks_b10: List[List[str]] = []

    for row in rr_tablets:
        tab = row["tablet"]
        hb = row["horley_blocks"]
        bb = row["barthel_blocks"]
        h_flat = [x for b in hb for x in b]
        b_flat = [x for b in bb for x in b]
        if h_flat:
            rr_lines_h13.append(h_flat)
            rr_blocks_h13.extend(hb)
            if tab not in DEDUP_DROP:
                rr_lines_h10.append(h_flat)
                rr_blocks_h10.extend(hb)
        if b_flat:
            rr_lines_b13.append(b_flat)
            rr_blocks_b13.extend(bb)
            if tab not in DEDUP_DROP:
                rr_lines_b10.append(b_flat)
                rr_blocks_b10.extend(bb)

    # UNIQUE_TYPES_DEDUP_10: unique Horley compound blocks (sorted tuple set)
    rr_uniq_blocks_h10 = [list(bt) for bt in sorted(set(tuple(b) for b in rr_blocks_h10))]
    rr_uniq_blocks_b10 = [list(bt) for bt in sorted(set(tuple(b) for b in rr_blocks_b10))]
    # Also unique Barthel-level lines for DEDUP_10 line-level check
    rr_uniq_lines_h10 = [list(lt) for lt in sorted(set(tuple(l) for l in rr_lines_h10))]

    # Reference counters for Zipf cosine
    ids_kept_uni = Counter(s for seq in ids_kept_w for s in seq)
    ids_strip_uni = Counter(s for seq in ids_strip_w for s in seq)

    # Compute full distributional summary table
    corpora_a = [
        ("IDS_GLOTTAL_KEPT_words", ids_kept_w, "IDS 238 (ʔ kept, short V, native strict)"),
        ("IDS_GLOTTAL_STRIPPED_words", ids_strip_w, "IDS 238 (ʔ stripped, short V, native strict)"),
        ("IDS_GLOTTAL_KEPT_UNIQUE_words", ids_kept_u_w, "IDS 238 unique lemmas (ʔ kept, short V)"),
        ("IDS_GLOTTAL_STRIPPED_UNIQUE_words", ids_strip_u_w, "IDS 238 unique lemmas (ʔ stripped, short V)"),
        ("IDS_GLOTTAL_KEPT_MACRON_words", ids_kept_m_w, "IDS 238 (ʔ kept, ā-length kept)"),
        ("IDS_GLOTTAL_STRIPPED_MACRON_words", ids_strip_m_w, "IDS 238 (ʔ stripped, ā-length kept)"),
        ("ROUSSEL_1908_OCR_tokens", roussel_w_strict, f"Roussel 1908 strict CV (skipped={roussel_skip})"),
        ("ROUSSEL_1908_OCR_unique", roussel_u_strict, "Roussel 1908 unique clean wordtypes"),
        ("KAIKAI_CHANTS_lines", kaikai_syl_lines, "Kaikai archaic chants (603 lines)"),
        ("KAIKAI_CHANTS_words", kaikai_syl_words, "Kaikai archaic chants (word-internal)"),
        ("RR_HORLEY_ALL13_lines", rr_lines_h13, "Rongorongo Horley 2021 (13 tablets, lines)"),
        ("RR_HORLEY_DEDUP10_lines", rr_lines_h10, "Rongorongo Horley 2021 (DEDUP_10, lines)"),
        ("RR_HORLEY_DEDUP10_blocks", rr_blocks_h10, "Rongorongo Horley 2021 (DEDUP_10, compound blocks)"),
        ("RR_HORLEY_UNIQUE_BLOCKS_DEDUP10", rr_uniq_blocks_h10, "Rongorongo Horley 2021 (unique block types)"),
        ("RR_BARTHEL_ALL13_lines", rr_lines_b13, "Rongorongo Barthel raw (13 tablets, lines)"),
        ("RR_BARTHEL_DEDUP10_lines", rr_lines_b10, "Rongorongo Barthel raw (DEDUP_10, lines)"),
        ("RR_BARTHEL_DEDUP10_blocks", rr_blocks_b10, "Rongorongo Barthel raw (DEDUP_10, compound blocks)"),
        ("RR_BARTHEL_UNIQUE_BLOCKS_DEDUP10", rr_uniq_blocks_b10, "Rongorongo Barthel raw (unique block types)"),
    ]

    mod_a_summary: Dict[str, Dict] = {}
    for cname, seqs, desc in corpora_a:
        uni = Counter(t for s in seqs for t in s)
        h1, h2f, h2b, mi = conditional_entropies(seqs)
        zslope = zipf_slope_ols(uni, 40)
        zcos_k = zipf_cosine(uni, ids_kept_uni, 40)
        zcos_s = zipf_cosine(uni, ids_strip_uni, 40)
        red = reduplication_metrics(seqs)
        be = branching_entropy_polarity(seqs)
        # Bare V onset % (relevant for syllable corpora)
        n_tok = sum(uni.values())
        v_onset = sum(c for tok, c in uni.items() if tok and tok[0] in "aeioūāēīōu")
        glottal_tok = sum(c for tok, c in uni.items() if "ʔ" in tok)
        row_d = {
            "desc": desc,
            "n_seqs": len(seqs),
            "n_tokens": n_tok,
            "V": len(uni),
            "H1": h1,
            "H2_fwd": h2f,
            "H2_bwd": h2b,
            "H2_bwd_minus_fwd": h2b - h2f,
            "MI": mi,
            "zipf_slope_top40": zslope,
            "zipf_cos_ids_kept": zcos_k,
            "zipf_cos_ids_stripped": zcos_s,
            "bare_v_syl_pct": (100.0 * v_onset / n_tok) if n_tok else 0.0,
            "glottal_syl_pct": (100.0 * glottal_tok / n_tok) if n_tok else 0.0,
            "BE_fwd": be["weighted_BE_fwd"],
            "BE_bwd": be["weighted_BE_bwd"],
            "BE_bwd_minus_fwd": be["BE_bwd_minus_fwd"],
            **red,
        }
        mod_a_summary[cname] = row_d
        for mk in ("n_seqs", "n_tokens", "V", "H1", "H2_fwd", "H2_bwd", "H2_bwd_minus_fwd", "MI",
                   "zipf_slope_top40", "zipf_cos_ids_kept", "zipf_cos_ids_stripped",
                   "bare_v_syl_pct", "glottal_syl_pct", "aa_per_1k", "abab_per_1k",
                   "abcabc_per_1k", "prefix_anchor_pct", "BE_fwd", "BE_bwd", "BE_bwd_minus_fwd"):
            add_row("A_DISTRIBUTION", cname, cname, mk, row_d[mk], desc)

    # Kieviet (2017) Table 2.5 phoneme frequencies vs IDS Rapa Nui 238 segment frequencies
    ids_seg_cnt = Counter()
    for e in ids_native:
        s = norm_rn_word(e["form_raw"], keep_glottal=True, keep_length=True).replace("-", "").replace(" ", "")
        for ch in s:
            if ch in RN_CONSONANTS_WITH_GLOTTAL or ch in RN_VOWELS or ch in MACRON_TO_PLAIN:
                ids_seg_cnt[ch] += 1
    tot_segs = sum(ids_seg_cnt.values())
    glottal_seg_pct = 100.0 * ids_seg_cnt["ʔ"] / tot_segs if tot_segs else 0.0
    add_row("A_GLOTTAL_IMPACT", "IDS_vs_Kieviet_Table2_5", "IDS_238", "glottal_segment_pct", glottal_seg_pct,
            "Compare Kieviet (2017 Table 2.5, p.33) 1.6M corpus glottal = 6.2%")
    add_row("A_GLOTTAL_IMPACT", "IDS_vs_Roussel_merger", "IDS_238", "merged_groups_with_macron", len(merged_groups),
            "; ".join(f"{k}:{v}" for k, v in list(merged_groups.items())[:12]))
    add_row("A_GLOTTAL_IMPACT", "IDS_vs_Roussel_merger", "IDS_238", "merged_groups_no_macron", len(merged_groups_nomacron),
            "; ".join(f"{k}:{v}" for k, v in list(merged_groups_nomacron.items())[:12]))

    # Kieviet §2.6.1 lexical reduplication check in IDS 238 (Type 1 vs Type 2)
    def classify_ids_redup(entries: List[Dict], keep_glottal: bool) -> Dict[str, int]:
        c = Counter()
        for e in entries:
            for w in re.split(r"[\s]+", e["form_raw"].strip()):
                w_clean = w.replace("-", "")
                syls, ok = syllabify_word_cv(w_clean, keep_glottal=keep_glottal, keep_length=False, strict_native=True)
                if not ok or len(syls) < 2:
                    continue
                c["total_polysyl_words"] += 1
                # Full ABAB (4 syls, s0s1==s2s3) or hyphenated exact repeat
                if "-" in w:
                    parts = [p for p in w.split("-") if p]
                    if len(parts) >= 2 and parts[0] == parts[1]:
                        c["hyphen_full_dup"] += 1
                if len(syls) >= 4 and syls[0:2] == syls[2:4] and syls[0] != syls[1]:
                    c["type2_prefix_ABAB"] += 1
                elif len(syls) >= 4 and syls[-4:-2] == syls[-2:] and syls[-2] != syls[-1]:
                    c["type2_suffix_BCBC"] += 1
                elif len(syls) == 3 and syls[0] == syls[1]:
                    c["type1_prefix_AAB"] += 1
                elif len(syls) == 3 and syls[1] == syls[2]:
                    c["suffix_ABB"] += 1
                elif len(syls) == 2 and syls[0] == syls[1]:
                    c["exact_AA"] += 1
        return dict(c)

    ids_red_kept = classify_ids_redup(ids_native, True)
    ids_red_strip = classify_ids_redup(ids_native, False)
    for k, v in ids_red_kept.items():
        add_row("A_KIEVIET_REDUP", "IDS_GLOTTAL_KEPT", "IDS_238", k, v, "Kieviet §2.6.1 lexical reduplication")
    for k, v in ids_red_strip.items():
        add_row("A_KIEVIET_REDUP", "IDS_GLOTTAL_STRIPPED", "IDS_238", k, v, "Kieviet §2.6.1 lexical reduplication")

    # =========================================================================
    # MODULE (b1): Published Core Phonetic Keys vs IDS (ʔ-kept & ʔ-stripped) + Kaikai
    # =========================================================================
    print(f"[3/5] Module (b1): Testing {len(PUBLISHED_KEYS)} published keys (1,000x nulls + exact multiplicity control)...")

    lms = {
        "IDS_GLOTTAL_KEPT": BigramLM(ids_kept_w, alpha=0.5),
        "IDS_GLOTTAL_STRIPPED": BigramLM(ids_strip_w, alpha=0.5),
        "KAIKAI_CHANTS": BigramLM(kaikai_syl_lines, alpha=0.5),
    }

    rr_splits = {
        "Horley_ALL13": rr_lines_h13,
        "Horley_DEDUP10": rr_lines_h10,
        "Horley_UNIQUE_BLOCKS_DEDUP10": rr_uniq_blocks_h10,
        "Barthel_ALL13": rr_lines_b13,
        "Barthel_DEDUP10": rr_lines_b10,
        "Barthel_UNIQUE_BLOCKS_DEDUP10": rr_uniq_blocks_b10,
    }

    mod_b1_results: List[Dict] = []
    for kname, kinfo in PUBLISHED_KEYS.items():
        mapping = kinfo["mapping"]
        signs = sorted(mapping.keys())
        target_syls = [mapping[s] for s in signs]
        key_sign_set = set(signs)
        m2o = kinfo["many_to_one"]
        # Precompute unique internal permutations for exact multiplicity control
        internal_perms = unique_multiset_perms(target_syls)
        # Count multiplicity signature (e.g. [2,1,1,1] for many-to-one)
        mult_sig = sorted(Counter(target_syls).values(), reverse=True)

        for rname, rlines in rr_splits.items():
            pc = extract_sign_pairs(rlines, key_sign_set)
            n_pairs = sum(pc.values())
            if n_pairs == 0:
                continue
            for lm_name, lm in lms.items():
                _, fwd_ll = lm.score_pairs(pc, mapping, reverse=False)
                _, bwd_ll = lm.score_pairs(pc, mapping, reverse=True)
                diff = fwd_ll - bwd_ll

                # 1,000x random distinct syllable null preserving multiplicity signature
                null_lls = []
                ge = 0
                for _ in range(N_PERMS):
                    chosen = rng.sample(lm.vocab, len(mult_sig))
                    syl_pool = []
                    for syl_c, mult in zip(chosen, mult_sig):
                        syl_pool.extend([syl_c] * mult)
                    rng.shuffle(syl_pool)
                    rmap = dict(zip(signs, syl_pool))
                    _, nll = lm.score_pairs(pc, rmap, reverse=False)
                    null_lls.append(nll)
                    if nll >= fwd_ll - 1e-12:
                        ge += 1
                nm, nsd = mean_std(null_lls)
                perm_z = (fwd_ll - nm) / nsd if nsd > 0 else 0.0
                perm_p = (ge + 1) / (N_PERMS + 1)

                # Exact internal multiset shuffle (rank among all distinct assignments of the key's own syllables!)
                better_or_eq = 0
                for perm_vals in internal_perms:
                    pmap = dict(zip(signs, perm_vals))
                    _, pll = lm.score_pairs(pc, pmap, reverse=False)
                    if pll >= fwd_ll - 1e-12:
                        better_or_eq += 1
                exact_p = better_or_eq / len(internal_perms)

                # Honest verdict
                if fwd_ll < bwd_ll:
                    verdict = "FAIL_BWD_GE_FWD"
                elif exact_p <= 0.05 and perm_p <= 0.05:
                    verdict = "PASS_BOTH"
                elif perm_p <= 0.05 and exact_p > 0.05:
                    verdict = "BORDERLINE_MULT_ARTIFACT" if m2o else "BORDERLINE_FAILS_EXACT"
                else:
                    verdict = "NULL"

                rec = {
                    "key": kname,
                    "many_to_one": m2o,
                    "rr_split": rname,
                    "lm": lm_name,
                    "n_pairs": n_pairs,
                    "fwd_ll": fwd_ll,
                    "bwd_ll": bwd_ll,
                    "fwd_minus_bwd": diff,
                    "null_mean": nm,
                    "null_sd": nsd,
                    "perm_z": perm_z,
                    "perm_p_1000x": perm_p,
                    "exact_rank": f"{better_or_eq}/{len(internal_perms)}",
                    "exact_p": exact_p,
                    "verdict": verdict,
                }
                mod_b1_results.append(rec)
                add_row("B1_CORE_KEYS", f"{kname}|{rname}", lm_name, "fwd_ll", fwd_ll,
                        f"n={n_pairs};bwd={bwd_ll:.4f};d={diff:+.4f};null={nm:.4f}±{nsd:.4f};z={perm_z:+.2f};p={perm_p:.4f};exact={better_or_eq}/{len(internal_perms)}({exact_p:.4f})",
                        verdict)

    # Empirical check of Davletshin (2012, p.264) 040 ('tahi') + 200 ('Standing Man' = hi/i) reduplication motif
    dav_motif_rows = {}
    for rname, rlines in [("Horley_ALL13", rr_lines_h13), ("Horley_DEDUP10", rr_lines_h10),
                          ("Barthel_ALL13", rr_lines_b13), ("Barthel_DEDUP10", rr_lines_b10)]:
        c40 = c40_40 = c40_200 = c40_200_40_200 = c40_40_40 = 0
        for line in rlines:
            for i, t in enumerate(line):
                if t == "40":
                    c40 += 1
                    if i + 1 < len(line) and line[i + 1] == "40":
                        c40_40 += 1
                    if i + 2 < len(line) and line[i + 1] == "40" and line[i + 2] == "40":
                        c40_40_40 += 1
                    if i + 1 < len(line) and line[i + 1] == "200":
                        c40_200 += 1
                    if i + 3 < len(line) and line[i : i + 4] == ["40", "200", "40", "200"]:
                        c40_200_40_200 += 1
        dav_motif_rows[rname] = {"c40": c40, "c40_40": c40_40, "c40_40_40": c40_40_40, "c40_200": c40_200, "c40_200_40_200": c40_200_40_200}
        add_row("B1_DAVLETSHIN_2012_MOTIF", rname, rname, "40_200_counts", c40_200,
                f"40={c40};40-40={c40_40};40x3={c40_40_40};40-200={c40_200};40-200-40-200={c40_200_40_200}",
                "EMPIRICAL_CHECK")

    # =========================================================================
    # MODULE (b2): Metoro-Gloss Homophony / Rebus Collision Check vs IDS Rapa Nui
    # =========================================================================
    print("[4/5] Module (b2): Metoro-gloss homophony & particle-rebus test vs TRUE PHONEMIC IDS Rapa Nui...")

    # Load Wave 57 23 CMH-verified Metoro signs
    w57_signs: List[Dict] = []
    with WAVE57_CSV.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            glosses = [g.strip().lower() for g in row["metoro_word"].split("/") if g.strip()]
            w57_signs.append({
                "sign": row["horley_sign"].strip(),
                "glosses": glosses,
                "primary_gloss": glosses[0],
                "outer_suffix_freq": int(row["outer_suffix_freq"]),
                "distinct_heads": int(row["distinct_heads_suffixed"]),
                "standalone_freq": int(row["standalone_freq"]),
                "is_slot3": row["is_wave54_slot3_outer"].strip().lower() == "true",
                "classification": row["classification"].strip(),
            })

    # Build IDS lexemes index (both ʔ-kept and ʔ-stripped, native only)
    ids_word_forms_kept: List[str] = []
    ids_word_forms_stripped: List[str] = []
    ids_ascii_to_kept: Dict[str, Set[str]] = defaultdict(set)
    ids_ascii_to_params: Dict[str, Set[str]] = defaultdict(set)
    ids_kept_to_params: Dict[str, Set[str]] = defaultdict(set)

    for e in ids_native:
        # Split multi-word entries into constituent lemmas AND keep full form without hyphen
        toks = [t for t in re.split(r"[\s,;]+", e["form_raw"].strip()) if t]
        for t in toks:
            tk = norm_ng_standard(t.replace("-", ""), keep_glottal=True, keep_length=False)
            ts = norm_ng_standard(t.replace("-", ""), keep_glottal=False, keep_length=False)
            ta = norm_ng_to_ascii(t.replace("-", ""))
            if not ta:
                continue
            ids_word_forms_kept.append(tk)
            ids_word_forms_stripped.append(ts)
            ids_ascii_to_kept[ta].add(tk)
            ids_ascii_to_params[ta].add(e["param_id"])
            ids_kept_to_params[tk].add(e["param_id"])

    uniq_kept = sorted(set(ids_word_forms_kept))
    uniq_stripped = sorted(set(ids_word_forms_stripped))

    # Build Roussel index (same method for direct comparison)
    roussel_counts = Counter(norm_ng_to_ascii(w) for w in roussel_words_all if norm_ng_to_ascii(w))
    roussel_uniq = sorted(roussel_counts.keys())

    # Precompute Kieviet particle ASCII & phonemic forms
    ptcl_kept = [norm_ng_standard(p, keep_glottal=True, keep_length=False) for p in KIEVIET_PARTICLE_LIST]
    ptcl_stripped = sorted(set(norm_ng_standard(p, keep_glottal=False, keep_length=False) for p in KIEVIET_PARTICLE_LIST))
    ptcl_ascii = sorted(set(norm_ng_to_ascii(p) for p in KIEVIET_PARTICLE_LIST))

    def gloss_ids_stats(gloss: str) -> Dict[str, float]:
        ga = norm_ng_to_ascii(gloss)
        # Resolve Metoro's unglottaled gloss to candidate IDS ʔ-kept form(s)
        cands_kept = sorted(ids_ascii_to_kept.get(ga, set()))
        # If exact missing, pick closest in IDS ASCII
        best_d = 99
        if not cands_kept:
            for k_asc, k_set in ids_ascii_to_kept.items():
                d = levenshtein(ga, k_asc)
                if d < best_d:
                    best_d = d
                    cands_kept = sorted(k_set)
                elif d == best_d:
                    cands_kept.extend(sorted(k_set))
            cands_kept = sorted(set(cands_kept))
        exact_hit_in_ids = 1 if ga in ids_ascii_to_kept else 0

        # True phonemic ʔ-kept distinct concepts & near-homophones (edit dist <= 1 on ʔ-kept forms!)
        kept_concepts = len(ids_kept_to_params[cands_kept[0]]) if exact_hit_in_ids and cands_kept else 0
        kept_glottal_splits = len(cands_kept) if exact_hit_in_ids else 0
        kept_d1 = sum(1 for u in uniq_kept if levenshtein(cands_kept[0], u) == 1) if exact_hit_in_ids and cands_kept else 0
        # ʔ-stripped concepts & d=1 near-homophones (same ASCII = ʔ-stripped + ŋ->g)
        stripped_concepts = len(ids_ascii_to_params.get(ga, set()))
        stripped_d1 = sum(1 for u in uniq_stripped if levenshtein(ga.replace("g", "ŋ"), u) == 1)
        # Roussel exact entries & d=1
        roussel_exact = roussel_counts.get(ga, 0)
        roussel_d1 = sum(1 for u in roussel_uniq if levenshtein(ga, u) == 1)

        # Syllable length in TRUE phonemic IDS (ʔ-kept) vs ASCII
        syls_k, ok_k = syllabify_word_cv(cands_kept[0], keep_glottal=True, keep_length=False, strict_native=False) if cands_kept else ([], False)
        syls_s, _ = syllabify_word_cv(ga, keep_glottal=False, keep_length=False, ng_as_g=True, strict_native=False)
        n_syl_kept = len(syls_k) if exact_hit_in_ids else len(syls_s)
        has_glottal = 1 if (exact_hit_in_ids and any("ʔ" in x for x in cands_kept)) else 0

        # Best normalized Levenshtein similarity to ANY Kieviet (2017) particle (ʔ-kept vs ʔ-stripped)
        best_sim_kept = max((1.0 - levenshtein(cands_kept[0], p) / max(len(cands_kept[0]), len(p), 1)) for p in ptcl_kept) if (exact_hit_in_ids and cands_kept) else 0.0
        best_sim_strip = max((1.0 - levenshtein(ga, p) / max(len(ga), len(p), 1)) for p in ptcl_ascii)
        exact_ptcl_kept = 1 if (exact_hit_in_ids and cands_kept and cands_kept[0] in ptcl_kept) else 0
        exact_ptcl_strip = 1 if ga in ptcl_ascii else 0

        return {
            "exact_hit_in_ids": exact_hit_in_ids,
            "resolved_kept": "|".join(cands_kept[:3]) if exact_hit_in_ids else f"~{cands_kept[0]}(d={best_d})" if cands_kept else "",
            "kept_concepts": kept_concepts,
            "kept_glottal_splits": kept_glottal_splits,
            "kept_d1_near": kept_d1,
            "stripped_concepts": stripped_concepts,
            "stripped_d1_near": stripped_d1,
            "roussel_exact": roussel_exact,
            "roussel_d1_near": roussel_d1,
            "n_syl_kept": n_syl_kept,
            "n_syl_stripped": len(syls_s),
            "le2_syl_kept": 1 if n_syl_kept <= 2 else 0,
            "has_glottal_in_ids": has_glottal,
            "best_ptcl_sim_kept": best_sim_kept,
            "best_ptcl_sim_strip": best_sim_strip,
            "exact_ptcl_kept": exact_ptcl_kept,
            "exact_ptcl_strip": exact_ptcl_strip,
        }

    sign_hom_rows: List[Dict] = []
    for rec in w57_signs:
        gs = gloss_ids_stats(rec["primary_gloss"])
        # Also check best across secondary glosses (e.g. 5: tea/hau, 760: moko/rau/hei)
        sec_best_sim_k = max(gloss_ids_stats(g)["best_ptcl_sim_kept"] for g in rec["glosses"])
        sec_best_sim_s = max(gloss_ids_stats(g)["best_ptcl_sim_strip"] for g in rec["glosses"])
        gs["max_gloss_ptcl_sim_kept"] = sec_best_sim_k
        gs["max_gloss_ptcl_sim_strip"] = sec_best_sim_s
        sign_hom_rows.append({**rec, **gs})
        add_row("B2_METORO_IDS_ITEM", rec["classification"], "IDS_238", f"{rec['sign']}:{rec['primary_gloss']}",
                gs["best_ptcl_sim_kept"],
                f"kept={gs['resolved_kept']};hit={gs['exact_hit_in_ids']};glottal={gs['has_glottal_in_ids']};k_conc={gs['kept_concepts']};k_d1={gs['kept_d1_near']};s_d1={gs['stripped_d1_near']};r_ex={gs['roussel_exact']};syl_k={gs['n_syl_kept']};ptcl_s={gs['best_ptcl_sim_strip']:.3f};max_s={sec_best_sim_s:.3f}")

    # Test DUAL_9 vs PURE_8 across 2,000 permutations
    dual9 = [r for r in sign_hom_rows if r["classification"] == "DUAL_REBUS_OR_GRAMMATICALIZED"]
    pure8 = [r for r in sign_hom_rows if r["classification"] == "PURE_LOGOGRAM_ROOT"]
    metrics_b2 = [
        ("kept_concepts", "IDS ʔ-kept exact concept count"),
        ("kept_d1_near", "IDS ʔ-kept d=1 near-homophones"),
        ("stripped_concepts", "IDS ʔ-stripped exact concept count"),
        ("stripped_d1_near", "IDS ʔ-stripped d=1 near-homophones"),
        ("roussel_exact", "Roussel 1908 exact entries"),
        ("roussel_d1_near", "Roussel 1908 d=1 near-homophones"),
        ("n_syl_kept", "IDS ʔ-kept syllable length (shorter predicted for rebus)"),
        ("le2_syl_kept", "IDS ʔ-kept <=2 syllables rate"),
        ("has_glottal_in_ids", "IDS glottal stop presence rate"),
        ("best_ptcl_sim_kept", "Primary gloss max sim to Kieviet 2017 particles (ʔ-kept)"),
        ("best_ptcl_sim_strip", "Primary gloss max sim to Kieviet 2017 particles (ʔ-stripped)"),
        ("max_gloss_ptcl_sim_strip", "Max-across-glosses sim to Kieviet 2017 particles (ʔ-stripped)"),
    ]
    b2_tests: List[Dict] = []
    for mk, mdesc in metrics_b2:
        av = [float(r[mk]) for r in dual9]
        bv = [float(r[mk]) for r in pure8]
        diff, z, p = perm_diff_test(av, bv, N_PERMS_HOM, rng)
        all_x = [float(r["outer_suffix_freq"]) for r in sign_hom_rows]
        all_y = [float(r[mk]) for r in sign_hom_rows]
        rho = spearman_rho(all_x, all_y)
        verd = "SUPPORTED" if p < 0.05 else "NULL"
        b2_tests.append({
            "metric": mk, "desc": mdesc,
            "dual9_mean": sum(av) / len(av), "pure8_mean": sum(bv) / len(bv),
            "diff": diff, "perm_z": z, "perm_p_2k": p, "spearman_rho_all23": rho, "verdict": verd,
        })
        add_row("B2_DUAL9_VS_PURE8", mk, "IDS_238", diff,
                f"dual9={sum(av)/len(av):.3f};pure8={sum(bv)/len(bv):.3f};z={z:+.2f};p={p:.4f};rho23={rho:+.3f}",
                verd)

    # Also test phonetic particle match of ALL 23 Metoro glosses vs length-matched IDS_238 random words (1,000x!)
    ids_len_buckets_k: Dict[int, List[str]] = defaultdict(list)
    ids_len_buckets_s: Dict[int, List[str]] = defaultdict(list)
    for w in uniq_kept:
        ids_len_buckets_k[len(w)].append(w)
    for w in uniq_stripped:
        ids_len_buckets_s[len(w)].append(w)

    def max_sim_to_list(w: str, targets: Sequence[str]) -> float:
        return max((1.0 - levenshtein(w, p) / max(len(w), len(p), 1)) for p in targets)

    obs_sim_k_vals = [r["best_ptcl_sim_kept"] for r in sign_hom_rows if r["exact_hit_in_ids"]]
    obs_sim_k_mean = sum(obs_sim_k_vals) / len(obs_sim_k_vals)
    obs_len_k = [len(r["resolved_kept"].split("|")[0]) for r in sign_hom_rows if r["exact_hit_in_ids"]]
    null_sim_k = []
    ge_k = 0
    for _ in range(N_PERMS):
        draws = [rng.choice(ids_len_buckets_k.get(L) or uniq_kept) for L in obs_len_k]
        m = sum(max_sim_to_list(d, ptcl_kept) for d in draws) / len(draws)
        null_sim_k.append(m)
        if m >= obs_sim_k_mean - 1e-12:
            ge_k += 1
    nmk, nsdk = mean_std(null_sim_k)
    zk = (obs_sim_k_mean - nmk) / nsdk if nsdk > 0 else 0.0
    pk = (ge_k + 1) / (N_PERMS + 1)
    add_row("B2_PHONETIC_PTCL_NULL", "ALL_IDS_HITS_GLOTTAL_KEPT", "IDS_238", obs_sim_k_mean,
            f"n_hits={len(obs_sim_k_vals)}/23;null={nmk:.4f}±{nsdk:.4f};z={zk:+.2f};p={pk:.4f}",
            "NULL" if pk > 0.05 else "SUPPORTED")

    # Same ʔ-stripped length-matched IDS null (all 23 glosses)
    obs_sim_s_mean = sum(r["best_ptcl_sim_strip"] for r in sign_hom_rows) / len(sign_hom_rows)
    obs_len_s = [len(norm_ng_to_ascii(r["primary_gloss"])) for r in sign_hom_rows]
    null_sim_s = []
    ge_s = 0
    for _ in range(N_PERMS):
        draws = [rng.choice(ids_len_buckets_s.get(L) or uniq_stripped) for L in obs_len_s]
        m = sum(max_sim_to_list(d, ptcl_stripped) for d in draws) / len(draws)
        null_sim_s.append(m)
        if m >= obs_sim_s_mean - 1e-12:
            ge_s += 1
    nms, nsds = mean_std(null_sim_s)
    zs = (obs_sim_s_mean - nms) / nsds if nsds > 0 else 0.0
    ps = (ge_s + 1) / (N_PERMS + 1)
    add_row("B2_PHONETIC_PTCL_NULL", "ALL_23_GLOTTAL_STRIPPED", "IDS_238", obs_sim_s_mean,
            f"n=23;null={nms:.4f}±{nsds:.4f};z={zs:+.2f};p={ps:.4f}",
            "NULL" if ps > 0.05 else "SUPPORTED")

    # Functional-slot Fwd vs Bwd correlation with Kieviet (2017) particle positions in Kaikai chants!
    # Recompute exact sign positions (BOS, EOS, rel_pos) in Horley ALL_13, DEDUP_10, UNIQUE_BLOCKS_DEDUP10
    def seq_pos_profile(seqs: Sequence[Sequence[str]], targets: Set[str]) -> Dict[str, Tuple[float, float, float, int]]:
        """Returns {tok: (mean_rel_pos, bos_rate, eos_rate, count)}."""
        stats: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
        for s in seqs:
            L = len(s)
            if L < 2:
                continue
            for i, tok in enumerate(s):
                if tok in targets:
                    rel = i / (L - 1)
                    st = stats[tok]
                    st[0] += rel
                    if i == 0:
                        st[1] += 1.0
                    if i == L - 1:
                        st[2] += 1.0
                    st[3] += 1.0
        return {t: (v[0] / v[3], v[1] / v[3], v[2] / v[3], int(v[3])) for t, v in stats.items() if v[3] > 0}

    ptcl_set_ascii = set(ptcl_ascii)
    kaikai_pos = seq_pos_profile(kaikai_word_lines, ptcl_set_ascii)

    def cosine3(a: Tuple[float, float, float], b: Tuple[float, float, float]) -> float:
        na = math.sqrt(sum(x * x for x in a))
        nb = math.sqrt(sum(x * x for x in b))
        return sum(x * y for x, y in zip(a, b)) / (na * nb) if na > 0 and nb > 0 else 0.0

    # Joint phonetic x functional alignment (Fwd vs Bwd, 1,000x gloss shuffle!)
    joint_results = {}
    cmh_signs_set = {r["sign"] for r in sign_hom_rows}
    for sname, sseqs in [
        ("ALL_13_lines", rr_lines_h13),
        ("DEDUP_10_lines", rr_lines_h10),
        ("DEDUP_10_blocks", rr_blocks_h10),
        ("UNIQUE_BLOCKS_DEDUP10", rr_uniq_blocks_h10),
    ]:
        rr_pos = seq_pos_profile(sseqs, cmh_signs_set)
        # Build sign vectors (Fwd & Bwd) and gloss best-matching Kieviet particle vectors
        paired = []
        for r in sign_hom_rows:
            if r["sign"] not in rr_pos:
                continue
            ga = norm_ng_to_ascii(r["primary_gloss"])
            # Best particle in kaikai_pos by phonetic similarity
            best_p, best_sim = None, -1.0
            for p in kaikai_pos:
                sim = 1.0 - levenshtein(ga, p) / max(len(ga), len(p), 1)
                if sim > best_sim:
                    best_sim = sim
                    best_p = p
            if best_p is not None:
                rel, bos, eos, _ = rr_pos[r["sign"]]
                paired.append((r["sign"], (rel, bos, eos), (1.0 - rel, eos, bos), best_sim, kaikai_pos[best_p][:3]))
        if not paired:
            continue
        obs_fwd = sum(s * cosine3(vf, vp) for _, vf, _, s, vp in paired) / len(paired)
        obs_bwd = sum(s * cosine3(vb, vp) for _, _, vb, s, vp in paired) / len(paired)
        # 1,000x shuffle of particle match (sim, vp) across signs
        p_info = [(s, vp) for _, _, _, s, vp in paired]
        null_f, null_b = [], []
        gef = geb = 0
        for _ in range(N_PERMS):
            rng.shuffle(p_info)
            mf = sum(p_info[i][0] * cosine3(paired[i][1], p_info[i][1]) for i in range(len(paired))) / len(paired)
            mb = sum(p_info[i][0] * cosine3(paired[i][2], p_info[i][1]) for i in range(len(paired))) / len(paired)
            null_f.append(mf)
            null_b.append(mb)
            if mf >= obs_fwd - 1e-12:
                gef += 1
            if mb >= obs_bwd - 1e-12:
                geb += 1
        mfm, mfsd = mean_std(null_f)
        mbm, mbsd = mean_std(null_b)
        zf = (obs_fwd - mfm) / mfsd if mfsd > 0 else 0.0
        zb = (obs_bwd - mbm) / mbsd if mbsd > 0 else 0.0
        pf = (gef + 1) / (N_PERMS + 1)
        pb = (geb + 1) / (N_PERMS + 1)
        verd = "BWD_BEATS_FWD" if obs_bwd > obs_fwd else ("SUPPORTED_FWD" if pf <= 0.05 else "NULL")
        joint_results[sname] = {
            "n_signs": len(paired), "obs_fwd": obs_fwd, "obs_bwd": obs_bwd,
            "z_fwd": zf, "p_fwd": pf, "z_bwd": zb, "p_bwd": pb, "verdict": verd,
        }
        add_row("B2_JOINT_PHON_FUNC", sname, "KIEVIET_PTCL_KAIKAI", obs_fwd,
                f"n={len(paired)};bwd={obs_bwd:.4f};z_fwd={zf:+.2f}(p={pf:.4f});z_bwd={zb:+.2f}(p={pb:.4f})",
                verd)

    # =========================================================================
    # MODULE (c): Kieviet (2017) Nominal/Verbal Template vs Verified RR Structure
    # =========================================================================
    print("[5/5] Module (c): Recomputing RR template metrics & comparing vs Kieviet (2017) NP/VP rules...")

    def compute_rr_sign_template(blocks: Sequence[Sequence[str]], lines: Sequence[Sequence[str]], target_signs: Set[str]) -> Dict[str, Dict]:
        blk_stats: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0])  # rel, bos, eos, stnd, n
        for b in blocks:
            L = len(b)
            for i, tok in enumerate(b):
                if tok in target_signs:
                    st = blk_stats[tok]
                    st[4] += 1.0
                    if L == 1:
                        st[3] += 1.0
                    else:
                        st[0] += i / (L - 1)
                        if i == 0:
                            st[1] += 1.0
                        if i == L - 1:
                            st[2] += 1.0
        out = {}
        for s in sorted(target_signs):
            st = blk_stats[s]
            n_tot = int(st[4])
            n_in = int(st[4] - st[3])
            out[s] = {
                "n_total": n_tot,
                "n_in_compound": n_in,
                "standalone_pct": (100.0 * st[3] / n_tot) if n_tot else 0.0,
                "rel_pos_in_blk": (st[0] / n_in) if n_in else -1.0,
                "bos_pct": (100.0 * st[1] / n_in) if n_in else 0.0,
                "eos_pct": (100.0 * st[2] / n_in) if n_in else 0.0,
            }
        return out

    key_rr_signs = {"4", "70", "200", "600", "270", "1", "256", "9", "6", "10", "61", "62", "3", "76", "5", "74", "711", "8", "52", "63", "37", "77"}
    rr_tpl_13 = compute_rr_sign_template(rr_blocks_h13, rr_lines_h13, key_rr_signs)
    rr_tpl_10 = compute_rr_sign_template(rr_blocks_h10, rr_lines_h10, key_rr_signs)
    rr_tpl_u = compute_rr_sign_template(rr_uniq_blocks_h10, rr_uniq_blocks_h10, key_rr_signs)

    for s in sorted(key_rr_signs):
        d10 = rr_tpl_10[s]
        du = rr_tpl_u[s]
        role = (
            "OPENER_CAND" if s in {"4", "70"} else
            "SLOT1_INNER" if s in SLOT1_INNER else
            "SLOT2_MEDIAL" if s in SLOT2_MEDIAL else
            "SLOT3_OUTER" if s in SLOT3_OUTER else
            "DISC_OUTER_R1"
        )
        add_row("C_RR_SLOT_PROFILE", role, "DEDUP_10_vs_UNIQUE", s,
                d10["rel_pos_in_blk"],
                f"d10_n={d10['n_in_compound']};bos={d10['bos_pct']:.1f}%;eos={d10['eos_pct']:.1f}%;stnd={d10['standalone_pct']:.1f}%|uniq_n={du['n_in_compound']};u_rel={du['rel_pos_in_blk']:.3f};u_bos={du['bos_pct']:.1f}%;u_eos={du['eos_pct']:.1f}%",
                "INITIAL_ONLY_SIGN_4" if s == "4" else ("SUFFIX_LIKE_CORR" if s == "70" else role))

    # Branching-entropy polarity comparison across ALL corpora (1,000x edge-swap note: direct exact paired check!)
    polarity_rows = []
    for cname in ("IDS_GLOTTAL_KEPT_words", "IDS_GLOTTAL_STRIPPED_words", "ROUSSEL_1908_OCR_tokens",
                  "KAIKAI_CHANTS_words", "KAIKAI_CHANTS_lines",
                  "RR_HORLEY_ALL13_lines", "RR_HORLEY_DEDUP10_lines",
                  "RR_HORLEY_DEDUP10_blocks", "RR_HORLEY_UNIQUE_BLOCKS_DEDUP10",
                  "RR_BARTHEL_DEDUP10_blocks"):
        d = mod_a_summary[cname]
        pol = "BWD_DOMINATED" if d["BE_bwd_minus_fwd"] > 0.02 else ("FWD_DOMINATED" if d["BE_bwd_minus_fwd"] < -0.02 else "SYMMETRIC")
        polarity_rows.append((cname, d["BE_fwd"], d["BE_bwd"], d["BE_bwd_minus_fwd"], d["H2_fwd"], d["H2_bwd"], pol))
        add_row("C_BE_POLARITY", cname, cname, d["BE_bwd_minus_fwd"],
                f"BE_fwd={d['BE_fwd']:.4f};BE_bwd={d['BE_bwd']:.4f};H2_fwd={d['H2_fwd']:.4f};H2_bwd={d['H2_bwd']:.4f}",
                pol)

    # Kieviet (2017) exact NP & VP pre- vs post-nuclear positional profile in Kaikai chants
    pre_vp_set = {norm_ng_to_ascii(p) for p, _ in KIEVIET_PARTICLES["PRE_VP_AM"]}
    post_vp_set = {norm_ng_to_ascii(p) for p, _ in KIEVIET_PARTICLES["POST_VP"]}
    pre_np_set = {norm_ng_to_ascii(p) for p, _ in KIEVIET_PARTICLES["PRE_NP"]}
    post_np_set = {norm_ng_to_ascii(p) for p, _ in KIEVIET_PARTICLES["POST_NP"]}
    for label, pset in [("PRE_VP_AM", pre_vp_set), ("POST_VP_DIR_PVD", post_vp_set), ("PRE_NP_DET_PREP", pre_np_set), ("POST_NP_DEM_DEICTIC", post_np_set)]:
        prof = seq_pos_profile(kaikai_word_lines, pset)
        if prof:
            w_tot = sum(v[3] for v in prof.values())
            w_rel = sum(v[0] * v[3] for v in prof.values()) / w_tot
            w_bos = 100.0 * sum(v[1] * v[3] for v in prof.values()) / w_tot
            w_eos = 100.0 * sum(v[2] * v[3] for v in prof.values()) / w_tot
            add_row("C_KIEVIET_TEMPLATE_KAIKAI", label, "KAIKAI_CHANTS", w_rel,
                    f"n={int(w_tot)};BOS={w_bos:.1f}%;EOS={w_eos:.1f}%",
                    "PRE_NUCLEAR" if w_rel < 0.45 else "POST_NUCLEAR")

    # Write CSV & JSON
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["module", "subgroup", "corpus", "metric", "value", "extra", "verdict"])
        writer.writeheader()
        writer.writerows(csv_rows)

    summary = {
        "runtime_sec": round(time.time() - t0, 2),
        "seed": SEED,
        "n_perms": N_PERMS,
        "n_perms_hom": N_PERMS_HOM,
        "ids_counts": {
            "total": len(ids_entries),
            "native": len(ids_native),
            "loans_excluded": len(ids_loans),
            "loan_forms": [e["form_raw"] for e in ids_loans],
            "unique_native_forms": len(ids_unique_native),
            "glottal_seg_pct_ids": round(glottal_seg_pct, 2),
            "glottal_seg_pct_kieviet_table2_5": 6.2,
            "merged_groups_with_macron": len(merged_groups),
            "merged_groups_no_macron": len(merged_groups_nomacron),
            "merged_examples_with_macron": merged_groups,
            "merged_examples_no_macron": merged_groups_nomacron,
            "ids_kept_skip": ids_kept_skip,
            "ids_strip_skip": ids_strip_skip,
            "roussel_strict_skip": roussel_skip,
        },
        "module_a": mod_a_summary,
        "ids_redup_kept": ids_red_kept,
        "ids_redup_strip": ids_red_strip,
        "module_b1": mod_b1_results,
        "davletshin_2012_motif": dav_motif_rows,
        "module_b2_items": sign_hom_rows,
        "module_b2_tests": b2_tests,
        "module_b2_ptcl_nulls": {
            "kept_obs": obs_sim_k_mean, "kept_null_mean": nmk, "kept_null_sd": nsdk, "kept_z": zk, "kept_p": pk, "kept_n": len(obs_sim_k_vals),
            "strip_obs": obs_sim_s_mean, "strip_null_mean": nms, "strip_null_sd": nsds, "strip_z": zs, "strip_p": ps,
        },
        "module_b2_joint_phon_func": joint_results,
        "module_c_rr_tpl_dedup10": rr_tpl_10,
        "module_c_rr_tpl_unique": rr_tpl_u,
        "module_c_be_polarity": polarity_rows,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[DONE] Wrote {OUT_CSV} ({len(csv_rows)} rows) and {OUT_JSON} in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
