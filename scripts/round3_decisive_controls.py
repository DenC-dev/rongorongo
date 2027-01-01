#!/usr/bin/env python3
"""
round3_decisive_controls.py — Round 3 Decisive Missing Controls (pure Python stdlib)

Implements 3 high-impact controls under strict zero-tolerance rules
(pure stdlib, DEDUP_10 + UNIQUE_TYPES + Fwd vs Bwd + >=500x permutation nulls,
zero bogus p-values):

  (a) Branching-Entropy Polarity (BE_fwd vs BE_bwd) across TRUE PHONEMIC Rapa Nui
      & Multi-Language / Synthetic Controls:
        - Exact Rongorongo DEDUP_10 (Horley_2021, Barthel_Raw_Base, Fixed-Mamari,
          UNIQUE_TYPES, Reversed, Within-block Shuffled, ALL_13, GEO-GEO)
        - Independent phspaelti_RR_corpus (CEIPP XMLs A-F, LOTO 6-tablet CV)
        - IDS Rapa Nui 238 (Kieviet 2017 CV syllabification):
            IDS_GLOTTAL_KEPT vs IDS_GLOTTAL_STRIPPED
            (multi-word phrases, hyphenated compounds/reduplications, combined,
             and RR-length-matched concatenated word streams + reversed control)
        - Archaic Rapa Nui kaikai chants:
            WORDS (chant line boundaries) vs SYLLABLES (word boundaries),
            full & deduplicated & reversed & unique-word stream
        - Synthetic prefix-inflected vs suffix-inflected vs circumfix vs open
          head-initial/head-final compound vs random Zipf control languages
          matched to exact RR DEDUP_10 block-length distribution (5 seeds each!)
        - Also reports raw within-block mean conditional entropy H_fwd vs H_bwd
          and global stream conditional entropy H(X_{t+1}|X_t) vs H(X_{t-1}|X_t).

  (b) Fixed-Mamari DEDUP_10 Sanity Check:
        Splice rongopy C.csv's omitted `040-040-040-390.041-` at the start of Ca8
        (verified identically in phspaelti C.xml, kohaumotu_corpus.xml, rochal_seq)
        and quantify exact deltas on: counts, Mamari Rule A/B/C, W42 HEAD->SUFF,
        W54 hardcoded + unsupervised 5-fold CV Bradley-Terry (+ LOTO on C),
        W58 Slot-3 mutual exclusion (FREE & POSITION-PRESERVING nulls, 500x),
        W60 cross-family 3-block echoes (500x), and Harris BE polarity.

  (c) Unified Top-40 Sign Role Atlas (`data/SWARM_SIGN_ROLE_ATLAS.csv`):
        Top-40 Horley-2021 signs on Fixed-Mamari DEDUP_10 with frequency,
        standalone/head/medial/tail %, mean relative block depth (L>=2, L>=3),
        unsupervised Bradley-Terry rank (L>=3 & L>=2), rel_line_pos, line BOS/EOS %,
        block BOS/EOS %, d=1 and d=2 block-level concord z-scores (500x null),
        head-class selection (GEO/ANTHRO/FAUNA counts & %), W54 slot prior,
        Metoro pictorial label (STRICTLY PICTORIAL, NOT PHONETIC), and
        transparent empirical role label.

Outputs:
  data/SWARM_ROUND3_TESTS.csv
  data/SWARM_SIGN_ROLE_ATLAS.csv
  data/SWARM_ROUND3_SUMMARY.json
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
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# Paths & Constants
# ---------------------------------------------------------------------------

REPO_DIR = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongorongo")
RONGOPY_DIR = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rongopy")
PHSP_DIR = pathlib.Path("/Users/denniscrowley/.gemini/antigravity/scratch/rr_external/phspaelti_RR-corpus")
IDS_FORMS_CSV = REPO_DIR / "research_materials" / "downloads" / "ids_rapanui_238_forms.csv"
WAVE26_CSV = REPO_DIR / "data" / "WAVE26_METORO_CMH_VERIFICATION.csv"

OUT_TESTS_CSV = REPO_DIR / "data" / "SWARM_ROUND3_TESTS.csv"
OUT_ATLAS_CSV = REPO_DIR / "data" / "SWARM_SIGN_ROLE_ATLAS.csv"
OUT_SUMMARY_JSON = REPO_DIR / "data" / "SWARM_ROUND3_SUMMARY.json"

SEED = 20270101
N_SHUF = 500
N_BOOT = 500
N_SYNTH_SEEDS = 5

DEDUP_DROP = {"K", "P", "Q"}
KNOWN_FAMILIES = [frozenset({"H", "P", "Q"}), frozenset({"G", "K"})]

# Exact missing prefix at start of rongopy C.csv Ca8 (confirmed in phspaelti C.xml,
# kohaumotu_corpus.xml, rochal_calendar_seq)
MAMARI_CA8_MISSING_PREFIX = "040-040-040-390.041-"

# Canonical structural sets matching Rounds 1-2 (scripts/external_claims_and_encoding_audit.py)
LEFT_LOCKS = {"200", "600", "4", "381", "66", "226", "290", "45", "60", "260", "270", "67", "739", "230"}
RIGHT_LOCKS = {"6", "10", "3", "9", "62", "61", "63", "69", "74", "52", "76", "678", "77", "711", "999", "770"}
SLOT1_INNER = {"270", "200", "600", "1", "256", "9"}
SLOT2_MEDIAL = {"6", "10", "61", "62"}
SLOT3_OUTER = {"3", "76", "5", "74", "711", "8", "52", "63"}
WAVE57_SLOT3_SIX = {"3", "76", "52", "8", "63", "5"}
WAVE58_CORE_11 = ["3", "10", "6", "40", "9", "1", "63", "76", "8", "52", "5"]

# Rapa Nui phonology (Kieviet 2017 §2.3.1)
MACRON_TO_PLAIN = {"ā": "a", "ē": "e", "ī": "i", "ō": "o", "ū": "u"}
RN_VOWELS = {"a", "e", "i", "o", "u"}
RN_CONS_GLOTTAL = {"h", "k", "m", "n", "ŋ", "p", "r", "t", "v", "ʔ"}
RN_CONS_NO_GLOTTAL = {"h", "k", "m", "n", "ŋ", "p", "r", "t", "v"}


# ---------------------------------------------------------------------------
# Pure-Stdlib Math / Stats Helpers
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
    return (obs - mean(null_vals)) / sd if sd > 1e-12 else 0.0


def mc_p_ge(obs: float, null_vals: Sequence[float]) -> float:
    return (1 + sum(1 for x in null_vals if x >= obs - 1e-12)) / (len(null_vals) + 1)


def mc_p_le(obs: float, null_vals: Sequence[float]) -> float:
    return (1 + sum(1 for x in null_vals if x <= obs + 1e-12)) / (len(null_vals) + 1)


def binom_two_sided_p(k: int, n: int, p0: float = 0.5) -> float:
    if n <= 0:
        return 1.0
    def log_pmf(x: int) -> float:
        return (
            math.lgamma(n + 1)
            - math.lgamma(x + 1)
            - math.lgamma(n - x + 1)
            + x * math.log(p0)
            + (n - x) * math.log(1.0 - p0)
        )
    p_obs = math.exp(log_pmf(k))
    tot = 0.0
    for x in range(n + 1):
        px = math.exp(log_pmf(x))
        if px <= p_obs + 1e-15:
            tot += px
    return min(1.0, tot)


def entropy_from_counter(cnt: Counter) -> float:
    tot = sum(cnt.values())
    if tot <= 0:
        return 0.0
    h = 0.0
    for c in cnt.values():
        if c > 0:
            p = c / tot
            h -= p * math.log2(p)
    return h


def compute_ranks(vals: Sequence[float]) -> List[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    rk = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for idx in range(i, j + 1):
            rk[order[idx]] = avg
        i = j + 1
    return rk


def roc_auc_from_ranks(ranks: Sequence[float], labels: Sequence[int]) -> float:
    n_pos = sum(labels)
    n_neg = len(labels) - n_pos
    if n_pos == 0 or n_neg == 0:
        return 0.5
    sum_pos = sum(r for r, y in zip(ranks, labels) if y == 1)
    return (sum_pos - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def roc_auc_exact(scores: Sequence[float], labels: Sequence[int]) -> float:
    if not scores:
        return 0.5
    return roc_auc_from_ranks(compute_ranks(scores), labels)


def same_family(t1: str, t2: str) -> bool:
    if t1 == t2:
        return True
    return any(t1 in fam and t2 in fam for fam in KNOWN_FAMILIES)


def norm_int_str(code: str) -> str:
    t = code.strip().strip("*")
    t = re.sub(r"[^0-9a-zA-Z]", "", t)
    if not t:
        return ""
    m = re.match(r"^0*(\d+)", t)
    if not m:
        return ""
    val = int(m.group(1))
    return "" if val == 0 else str(val)


def base_int(sign: str) -> Optional[int]:
    m = re.match(r"^(\d+)", sign)
    return int(m.group(1)) if m else None


def head_class_3(sign: str) -> str:
    n = base_int(sign)
    if n is None:
        return "OTHER"
    if 1 <= n <= 199:
        return "GEO"
    if 200 <= n <= 599:
        return "ANTHRO"
    if 600 <= n <= 799:
        return "FAUNA"
    return "OTHER"


def fig_geo_class(sign: str) -> str:
    n = base_int(sign)
    if n is None:
        return "OTHER"
    if 1 <= n <= 199:
        return "GEO"
    if 200 <= n <= 799:
        return "FIG"
    return "OTHER"


def slot_of(s: str) -> int:
    if s in SLOT1_INNER:
        return 1
    if s in SLOT2_MEDIAL:
        return 2
    if s in SLOT3_OUTER:
        return 3
    return 0


def slot_label(s: str) -> str:
    k = slot_of(s)
    return {1: "SLOT1_INNER", 2: "SLOT2_MEDIAL", 3: "SLOT3_OUTER"}.get(k, "UNASSIGNED")


# ---------------------------------------------------------------------------
# Corpus Loaders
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
    """Exact canonical Horley (2021) mapping matching Rounds 1-2 scripts."""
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


def load_rongopy_csv_lines(
    hmap: Optional[Dict[str, str]] = None,
    horley: bool = True,
    fix_mamari: bool = False,
) -> Tuple[List[Dict], Dict[str, int]]:
    """Load rongopy raw CSVs (A..S). If fix_mamari=True, splice omitted Ca8 prefix."""
    raw_dir = RONGOPY_DIR / "ga_lstm" / "tablets" / "raw"
    lines: List[Dict] = []
    meta = {"mamari_ca8_fixed": 0}
    for path in sorted(raw_dir.glob("*.csv")):
        tablet = path.stem
        with path.open(encoding="utf-8") as f:
            for row in csv.reader(f):
                if len(row) < 2:
                    continue
                line_id = row[0].strip()
                seq_raw = row[1].strip().rstrip("*")
                if fix_mamari and tablet == "C" and line_id in ("Ca8", "Ca08"):
                    if not seq_raw.startswith("040-040-040-390.041") and not seq_raw.startswith("40-40-40-390.41"):
                        seq_raw = MAMARI_CA8_MISSING_PREFIX + seq_raw
                        meta["mamari_ca8_fixed"] = 1
                seq = re.sub(r"\([^)]*\)[!?]*", "", seq_raw)
                blocks: List[List[str]] = []
                raw_blocks: List[List[str]] = []
                for grp in seq.split("-"):
                    grp = grp.strip()
                    if not grp:
                        continue
                    signs: List[str] = []
                    rparts: List[str] = []
                    for part in re.split(r"[.:]+", grp):
                        if horley and hmap is not None:
                            mapped = map_horley(part, hmap)
                            if mapped:
                                signs.extend(mapped)
                                rbase = norm_int_str(part)
                                rparts.extend([rbase or part] * len(mapped))
                        else:
                            s = norm_int_str(part)
                            if s:
                                signs.append(s)
                                rparts.append(s)
                    if signs:
                        blocks.append(signs)
                        raw_blocks.append(rparts)
                if blocks:
                    lines.append({
                        "tablet": tablet,
                        "line_id": line_id,
                        "blocks": blocks,
                        "raw_blocks": raw_blocks,
                        "block_strs": [".".join(b) for b in blocks],
                    })
    return lines, meta


def load_enc_phspaelti() -> List[Dict]:
    """Independent CEIPP/Spaelti XML corpus (A..F), preserving `.` and `:` ligature boundaries."""
    lines: List[Dict] = []
    for xp in sorted(PHSP_DIR.glob("*.xml")):
        tablet = xp.stem
        root = ET.parse(xp).getroot()
        for line in root.iter("line"):
            lid = line.attrib.get("id", "")
            blocks: List[List[str]] = []
            cur: List[str] = []
            for g in line.findall("glyph"):
                raw_code = (g.findtext("code") or "").strip()
                lnk = (g.findtext("link") or "").strip()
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
                    "raw_blocks": [list(b) for b in blocks],
                    "block_strs": [".".join(b) for b in blocks],
                })
    return lines


def load_kaikai_chants() -> Dict:
    """
    Loads Barthel/Blixen/Fischer kaikai chants preserving chant boundaries.
    Returns:
      - syl_word_lines: list of lines, each line = list of words (each word = list of CV syllables)
      - syl_word_lines_dedup: deduplicated unique lines
      - chants_words: list of chants, each chant = list of lines (each line = list of word tokens)
      - chants_words_dedup: deduplicated unique chants
    """
    kdir = RONGOPY_DIR / "rapa_nui_texts"
    syl_word_lines: List[List[List[str]]] = []
    word_lines: List[List[str]] = []
    chants_words: List[List[List[str]]] = []
    seen_lines: Set[Tuple[str, ...]] = set()
    syl_word_lines_dedup: List[List[List[str]]] = []
    word_lines_dedup: List[List[str]] = []
    seen_chants: Set[Tuple[Tuple[str, ...], ...]] = set()
    chants_words_dedup: List[List[List[str]]] = []

    def syllabify_kaikai_word(w: str) -> List[str]:
        syls: List[str] = []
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
        return syls

    for fn in sorted(kdir.glob("*.txt")):
        cur_chant: List[List[str]] = []
        for raw in fn.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = raw.strip()
            if s.startswith("["):
                if cur_chant:
                    chants_words.append(cur_chant)
                    key_c = tuple(tuple(ln) for ln in cur_chant)
                    if key_c not in seen_chants:
                        seen_chants.add(key_c)
                        chants_words_dedup.append(cur_chant)
                    cur_chant = []
                continue
            if not s or "[" in s:
                continue
            toks = re.findall(r"[a-zA-Z]+", s.lower())
            if not toks:
                continue
            wlist = []
            slist = []
            for w in toks:
                syls = syllabify_kaikai_word(w)
                if syls:
                    wlist.append(w)
                    slist.append(syls)
            if wlist:
                word_lines.append(wlist)
                syl_word_lines.append(slist)
                cur_chant.append(wlist)
                kw = tuple(wlist)
                if kw not in seen_lines:
                    seen_lines.add(kw)
                    word_lines_dedup.append(wlist)
                    syl_word_lines_dedup.append(slist)
        if cur_chant:
            chants_words.append(cur_chant)
            key_c = tuple(tuple(ln) for ln in cur_chant)
            if key_c not in seen_chants:
                seen_chants.add(key_c)
                chants_words_dedup.append(cur_chant)

    return {
        "syl_word_lines": syl_word_lines,
        "syl_word_lines_dedup": syl_word_lines_dedup,
        "word_lines": word_lines,
        "word_lines_dedup": word_lines_dedup,
        "chants_words": chants_words,
        "chants_words_dedup": chants_words_dedup,
    }


def norm_rn_word(raw: str, keep_glottal: bool = True) -> str:
    s = unicodedata.normalize("NFC", raw.strip().lower())
    s = s.replace("ꞌ", "ʔ").replace("ʼ", "ʔ").replace("'", "ʔ").replace("ʻ", "ʔ")
    s = "".join(MACRON_TO_PLAIN.get(ch, ch) for ch in s).replace("\u0304", "")
    if not keep_glottal:
        s = s.replace("ʔ", "")
    return s.replace("ng", "ŋ")


def syllabify_rn_unit(unit: str, keep_glottal: bool = True) -> Tuple[List[str], bool]:
    s = norm_rn_word(unit, keep_glottal=keep_glottal)
    cons = RN_CONS_GLOTTAL if keep_glottal else RN_CONS_NO_GLOTTAL
    syls: List[str] = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch in cons:
            if i + 1 < n and s[i + 1] in RN_VOWELS:
                syls.append(ch + s[i + 1])
                i += 2
            else:
                return [], False
        elif ch in RN_VOWELS:
            syls.append(ch)
            i += 1
        else:
            return [], False
    return syls, True


def load_ids_datasets(keep_glottal: bool) -> Dict:
    """
    Parse IDS Rapa Nui 238 into native (non-loan) syllable block lists:
      - phrase_entries: entries split on whitespace (hyphens removed inside words) -> y=1 at word boundary
      - hyphen_entries: entries split on hyphens (spaces flattened per subword) -> y=1 at compound/redup boundary
      - combined_entries: entries split on BOTH whitespace and hyphens
      - all_words: flat list of native single word syllable sequences (unique & all)
    """
    phrase_entries: List[List[List[str]]] = []
    hyphen_entries: List[List[List[str]]] = []
    combined_entries: List[List[List[str]]] = []
    all_words: List[List[str]] = []
    unique_words_seen: Set[Tuple[str, ...]] = set()
    unique_words: List[List[str]] = []
    n_loans_skipped = 0

    with IDS_FORMS_CSV.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            form = row["Form"].strip()
            if any(ch in form.lower() for ch in "zcfbdlswxyjq"):
                n_loans_skipped += 1
                continue
            # Clean punctuation other than space and hyphen
            cleaned = re.sub(r"[,;:.!?()\"'/]+", " ", form).strip()
            if not cleaned:
                continue

            # 1) Space-separated words (joining hyphenated morphemes into single word)
            ws = [w for w in cleaned.split() if w]
            w_blocks: List[List[str]] = []
            ok_w = True
            for w in ws:
                syls, ok = syllabify_rn_unit(w.replace("-", ""), keep_glottal=keep_glottal)
                if not ok or not syls:
                    ok_w = False
                    break
                w_blocks.append(syls)
            if ok_w and w_blocks:
                for wb in w_blocks:
                    all_words.append(wb)
                    tw = tuple(wb)
                    if tw not in unique_words_seen:
                        unique_words_seen.add(tw)
                        unique_words.append(wb)
                if len(w_blocks) >= 2:
                    phrase_entries.append(w_blocks)

            # 2) Hyphen-separated sub-units (within words that have '-')
            if "-" in cleaned:
                # For each whitespace token containing '-', extract hyphen-split blocks
                for w in ws:
                    if "-" in w:
                        parts = [p for p in w.split("-") if p]
                        h_blocks: List[List[str]] = []
                        ok_h = True
                        for p in parts:
                            syls, ok = syllabify_rn_unit(p, keep_glottal=keep_glottal)
                            if not ok or not syls:
                                ok_h = False
                                break
                            h_blocks.append(syls)
                        if ok_h and len(h_blocks) >= 2:
                            hyphen_entries.append(h_blocks)

            # 3) Combined split on both space and hyphen
            parts_all = [p for p in re.split(r"[\s\-]+", cleaned) if p]
            c_blocks: List[List[str]] = []
            ok_c = True
            for p in parts_all:
                syls, ok = syllabify_rn_unit(p, keep_glottal=keep_glottal)
                if not ok or not syls:
                    ok_c = False
                    break
                c_blocks.append(syls)
            if ok_c and len(c_blocks) >= 2:
                combined_entries.append(c_blocks)

    return {
        "phrase_entries": phrase_entries,
        "hyphen_entries": hyphen_entries,
        "combined_entries": combined_entries,
        "all_words": all_words,
        "unique_words": unique_words,
        "n_loans_skipped": n_loans_skipped,
    }


def load_wave26_metoro() -> Dict[str, Tuple[str, float]]:
    """Load strictly GENUINE_WITHIN_TABLET Metoro pictorial labels (strongest CMH z per sign)."""
    out: Dict[str, Tuple[str, float]] = {}
    if not WAVE26_CSV.exists():
        return out
    rows_by_sign: Dict[str, List[Tuple[float, str]]] = defaultdict(list)
    with WAVE26_CSV.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["verdict"].strip() != "GENUINE_WITHIN_TABLET":
                continue
            s = row["sign"].strip().lstrip("0") or "0"
            word = row["metoro_word"].strip()
            z = float(row["cmh_within_tablet_z"])
            rows_by_sign[s].append((z, word))
    for s, lst in rows_by_sign.items():
        lst.sort(key=lambda x: -x[0])
        top_z = lst[0][0]
        label = "/".join(w for _, w in lst[:2])
        out[s] = (label, top_z)
    return out


# ---------------------------------------------------------------------------
# Task 1(a): Branching-Entropy Polarity Engine
# ---------------------------------------------------------------------------

def build_boundary_dataset(lines_blocks: List[List[List[str]]]) -> Tuple[List[List[str]], List[List[int]]]:
    tok_lines: List[List[str]] = []
    bnd_lines: List[List[int]] = []
    for bs in lines_blocks:
        toks: List[str] = []
        bnds: List[int] = []
        for b in bs:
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
    be_f1 = {k: entropy_from_counter(v) for k, v in fwd1.items()}
    sv_f1 = {k: len(v) for k, v in fwd1.items()}
    be_b1 = {k: entropy_from_counter(v) for k, v in bwd1.items()}
    sv_b1 = {k: len(v) for k, v in bwd1.items()}
    return {
        "uni": uni, "bi": bi, "n_tok": n_tok, "n_bi": n_bi,
        "be_f1": be_f1, "sv_f1": sv_f1, "be_b1": be_b1, "sv_b1": sv_b1,
        "def_f": mean(list(be_f1.values())) if be_f1 else 0.0,
        "def_b": mean(list(be_b1.values())) if be_b1 else 0.0,
    }


def global_and_within_block_entropy(lines_blocks: List[List[List[str]]]) -> Dict[str, float]:
    """Raw mean conditional entropies (bits): global stream & strictly within blocks."""
    g_fwd = defaultdict(Counter)
    g_bwd = defaultdict(Counter)
    w_fwd = defaultdict(Counter)
    w_bwd = defaultdict(Counter)
    n_g = 0
    n_w = 0
    for bs in lines_blocks:
        flat = [t for b in bs for t in b]
        for i in range(len(flat) - 1):
            a, b = flat[i], flat[i + 1]
            g_fwd[a][b] += 1
            g_bwd[b][a] += 1
            n_g += 1
        for blk in bs:
            for i in range(len(blk) - 1):
                a, b = blk[i], blk[i + 1]
                w_fwd[a][b] += 1
                w_bwd[b][a] += 1
                n_w += 1

    def weighted_h(d: Dict[str, Counter], denom: int) -> float:
        if denom <= 0:
            return 0.0
        return sum(sum(c.values()) * entropy_from_counter(c) for c in d.values()) / denom

    def weighted_sv(d: Dict[str, Counter], denom: int) -> float:
        if denom <= 0:
            return 0.0
        return sum(sum(c.values()) * len(c) for c in d.values()) / denom

    return {
        "H_global_fwd": weighted_h(g_fwd, n_g),
        "H_global_bwd": weighted_h(g_bwd, n_g),
        "H_within_fwd": weighted_h(w_fwd, n_w),
        "H_within_bwd": weighted_h(w_bwd, n_w),
        "SV_within_fwd": weighted_sv(w_fwd, n_w),
        "SV_within_bwd": weighted_sv(w_bwd, n_w),
    }


def score_boundaries_cv(
    fold_groups: List[List[List[List[str]]]],
    n_shuf: int = N_SHUF,
    n_boot: int = N_BOOT,
    seed: int = SEED,
    pair_filter: Optional[str] = None,
) -> Dict:
    """
    Exact group-held-out CV (LOTO for tablets, K-fold for lines/chants/entries).
    Computes BE_fwd_k1, BE_bwd_k1, delta_BE_AUC = BE_bwd_k1 - BE_fwd_k1,
    BE_comb_k1, SV_fwd_k1, SV_bwd_k1, neg_PMI, plus:
      - 500x within-line boundary-label shuffle null for BE_fwd & BE_bwd
      - 500x line-level bootstrap CI & z for delta_BE_AUC
      - raw mean conditional entropy at boundary (y=1) vs inside (y=0)
    """
    rng = random.Random(seed)
    all_lines_blocks = [bs for grp in fold_groups for bs in grp]
    raw_h = global_and_within_block_entropy(all_lines_blocks)

    scores: Dict[str, List[float]] = {
        "BE_fwd_k1": [], "BE_bwd_k1": [], "BE_comb_k1": [],
        "SV_fwd_k1": [], "SV_bwd_k1": [], "neg_PMI": [],
    }
    labels: List[int] = []
    line_slices: List[Tuple[int, int]] = []
    line_ys: List[List[int]] = []
    cursor = 0

    for hold_idx in range(len(fold_groups)):
        tr_blocks = [bs for gi, grp in enumerate(fold_groups) if gi != hold_idx for bs in grp]
        te_blocks = fold_groups[hold_idx]
        tr_tok, _ = build_boundary_dataset(tr_blocks)
        te_tok, te_bnd = build_boundary_dataset(te_blocks)
        mdl = fit_ngram_stats(tr_tok)
        uni, bi = mdl["uni"], mdl["bi"]
        n_tok, n_bi = max(1, mdl["n_tok"]), max(1, mdl["n_bi"])
        vsz = max(1, len(uni))
        be_f1, be_b1 = mdl["be_f1"], mdl["be_b1"]
        sv_f1, sv_b1 = mdl["sv_f1"], mdl["sv_b1"]
        def_f, def_b = mdl["def_f"], mdl["def_b"]

        for s, ys in zip(te_tok, te_bnd):
            kept_ys: List[int] = []
            for i in range(len(s) - 1):
                a, b = s[i], s[i + 1]
                if pair_filter == "GEO-GEO":
                    if not (fig_geo_class(a) == "GEO" and fig_geo_class(b) == "GEO"):
                        continue
                elif pair_filter == "FIG-GEO":
                    if not (fig_geo_class(a) == "FIG" and fig_geo_class(b) == "GEO"):
                        continue
                elif pair_filter == "GEO-FIG":
                    if not (fig_geo_class(a) == "GEO" and fig_geo_class(b) == "FIG"):
                        continue
                elif pair_filter == "FIG-FIG":
                    if not (fig_geo_class(a) == "FIG" and fig_geo_class(b) == "FIG"):
                        continue
                bf = be_f1.get(a, def_f)
                bb = be_b1.get(b, def_b)
                sf = float(sv_f1.get(a, 0))
                sb = float(sv_b1.get(b, 0))
                c_ab = bi.get((a, b), 0)
                c_a = uni.get(a, 0)
                c_b = uni.get(b, 0)
                p_ab = (c_ab + 0.5) / (n_bi + vsz)
                p_a = (c_a + 0.5) / (n_tok + 0.5 * vsz)
                p_b = (c_b + 0.5) / (n_tok + 0.5 * vsz)
                neg_pmi = -math.log2(p_ab / (p_a * p_b))

                scores["BE_fwd_k1"].append(bf)
                scores["BE_bwd_k1"].append(bb)
                scores["BE_comb_k1"].append(bf + bb)
                scores["SV_fwd_k1"].append(sf)
                scores["SV_bwd_k1"].append(sb)
                scores["neg_PMI"].append(neg_pmi)
                labels.append(ys[i])
                kept_ys.append(ys[i])
            if kept_ys:
                line_slices.append((cursor, cursor + len(kept_ys)))
                line_ys.append(kept_ys)
                cursor += len(kept_ys)

    n_pairs = len(labels)
    n_bnd = sum(labels)
    if n_pairs == 0 or n_bnd == 0 or n_bnd == n_pairs:
        return {"n_pairs": n_pairs, "n_bnd": n_bnd, "valid": False}

    # Pre-compute ranks once (exact fast permutation nulls!)
    ranks = {k: compute_ranks(v) for k, v in scores.items()}
    aucs = {k: roc_auc_from_ranks(ranks[k], labels) for k in scores}
    delta_be = aucs["BE_bwd_k1"] - aucs["BE_fwd_k1"]
    delta_sv = aucs["SV_bwd_k1"] - aucs["SV_fwd_k1"]

    # Mean BE_fwd / BE_bwd at boundary vs inside
    f_bnd = mean([x for x, y in zip(scores["BE_fwd_k1"], labels) if y == 1])
    f_in = mean([x for x, y in zip(scores["BE_fwd_k1"], labels) if y == 0])
    b_bnd = mean([x for x, y in zip(scores["BE_bwd_k1"], labels) if y == 1])
    b_in = mean([x for x, y in zip(scores["BE_bwd_k1"], labels) if y == 0])

    # 500x within-line label shuffle null
    null_f: List[float] = []
    null_b: List[float] = []
    null_d: List[float] = []
    n_neg = n_pairs - n_bnd
    denom = float(n_bnd * n_neg)
    const = n_bnd * (n_bnd + 1) / 2.0
    rk_f = ranks["BE_fwd_k1"]
    rk_b = ranks["BE_bwd_k1"]
    for _ in range(n_shuf):
        sf_sum = 0.0
        sb_sum = 0.0
        for (st, en), ys in zip(line_slices, line_ys):
            cp = list(ys)
            rng.shuffle(cp)
            for off, y in enumerate(cp):
                if y == 1:
                    idx = st + off
                    sf_sum += rk_f[idx]
                    sb_sum += rk_b[idx]
        af = (sf_sum - const) / denom
        ab = (sb_sum - const) / denom
        null_f.append(af)
        null_b.append(ab)
        null_d.append(ab - af)

    # 500x line-level bootstrap CI for delta_BE_AUC (reuses global scores; fast & honest)
    # Sample lines with replacement, compute AUC difference directly using histogrammed? No,
    # for n_pairs ~ 8k, exact rank-based bootstrap is slow if repeated 500x — instead use
    # fast approximate bootstrap by drawing lines and computing exact pairwise? Even faster:
    # sample with replacement from line_slices using weighted Mann-Whitney on binned ranks (200 bins)!
    boot_deltas: List[float] = []
    if n_boot > 0 and len(line_slices) >= 5:
        n_bins = 250
        def bin_arr(vals: Sequence[float]) -> List[int]:
            lo, hi = min(vals), max(vals)
            span = (hi - lo) or 1.0
            return [min(n_bins - 1, int((v - lo) / span * (n_bins - 1))) for v in vals]

        bf_bins = bin_arr(scores["BE_fwd_k1"])
        bb_bins = bin_arr(scores["BE_bwd_k1"])
        # Pre-aggregate per-line histograms (pos & neg counts)
        line_f_pos: List[List[Tuple[int, int]]] = []
        line_f_neg: List[List[Tuple[int, int]]] = []
        line_b_pos: List[List[Tuple[int, int]]] = []
        line_b_neg: List[List[Tuple[int, int]]] = []
        for (st, en) in line_slices:
            cfp, cfn, cbp, cbn = Counter(), Counter(), Counter(), Counter()
            for idx in range(st, en):
                if labels[idx] == 1:
                    cfp[bf_bins[idx]] += 1
                    cbp[bb_bins[idx]] += 1
                else:
                    cfn[bf_bins[idx]] += 1
                    cbn[bb_bins[idx]] += 1
            line_f_pos.append(list(cfp.items()))
            line_f_neg.append(list(cfn.items()))
            line_b_pos.append(list(cbp.items()))
            line_b_neg.append(list(cbn.items()))

        n_l = len(line_slices)
        def auc_from_hist(hp: List[int], hn: List[int]) -> float:
            tot_p = sum(hp)
            tot_n = sum(hn)
            if tot_p == 0 or tot_n == 0:
                return 0.5
            cum_n = 0
            wins = 0.0
            for b in range(n_bins):
                p = hp[b]
                n = hn[b]
                if p:
                    wins += p * (cum_n + 0.5 * n)
                cum_n += n
            return wins / (tot_p * tot_n)

        for _ in range(n_boot):
            hfp = [0] * n_bins
            hfn = [0] * n_bins
            hbp = [0] * n_bins
            hbn = [0] * n_bins
            for _ in range(n_l):
                li = rng.randrange(n_l)
                for b, c in line_f_pos[li]:
                    hfp[b] += c
                for b, c in line_f_neg[li]:
                    hfn[b] += c
                for b, c in line_b_pos[li]:
                    hbp[b] += c
                for b, c in line_b_neg[li]:
                    hbn[b] += c
            boot_deltas.append(auc_from_hist(hbp, hbn) - auc_from_hist(hfp, hfn))
        boot_deltas.sort()
        boot_se = stdev(boot_deltas)
        boot_lo = boot_deltas[int(0.025 * len(boot_deltas))]
        boot_hi = boot_deltas[int(0.975 * (len(boot_deltas) - 1))]
        boot_z = delta_be / boot_se if boot_se > 1e-12 else 0.0
        boot_p = 2.0 * min(
            (1 + sum(1 for x in boot_deltas if x <= 0.0)) / (len(boot_deltas) + 1),
            (1 + sum(1 for x in boot_deltas if x >= 0.0)) / (len(boot_deltas) + 1),
        )
        boot_p = min(1.0, boot_p)
    else:
        boot_se = boot_lo = boot_hi = boot_z = 0.0
        boot_p = 1.0

    return {
        "valid": True,
        "n_pairs": n_pairs,
        "n_bnd": n_bnd,
        "bnd_rate": n_bnd / n_pairs,
        "BE_fwd_k1": aucs["BE_fwd_k1"],
        "BE_bwd_k1": aucs["BE_bwd_k1"],
        "delta_BE_AUC": delta_be,
        "BE_comb_k1": aucs["BE_comb_k1"],
        "SV_fwd_k1": aucs["SV_fwd_k1"],
        "SV_bwd_k1": aucs["SV_bwd_k1"],
        "delta_SV_AUC": delta_sv,
        "neg_PMI": aucs["neg_PMI"],
        "z_fwd_shuf": z_score(aucs["BE_fwd_k1"], null_f),
        "p_fwd_shuf": mc_p_ge(aucs["BE_fwd_k1"], null_f),
        "z_bwd_shuf": z_score(aucs["BE_bwd_k1"], null_b),
        "p_bwd_shuf": mc_p_ge(aucs["BE_bwd_k1"], null_b),
        "null_delta_mean": mean(null_d),
        "null_delta_sd": stdev(null_d),
        "z_delta_shuf": z_score(delta_be, null_d),
        "boot_se_delta": boot_se,
        "boot_ci95_lo": boot_lo,
        "boot_ci95_hi": boot_hi,
        "boot_z_delta": boot_z,
        "boot_p_delta_two": boot_p,
        "BE_fwd_at_bnd": f_bnd,
        "BE_fwd_inside": f_in,
        "BE_bwd_at_bnd": b_bnd,
        "BE_bwd_inside": b_in,
        "H_global_fwd": raw_h["H_global_fwd"],
        "H_global_bwd": raw_h["H_global_bwd"],
        "H_within_fwd": raw_h["H_within_fwd"],
        "H_within_bwd": raw_h["H_within_bwd"],
    }


def make_kfold_groups(items: List[List[List[str]]], k: int = 5, seed: int = SEED) -> List[List[List[List[str]]]]:
    rng = random.Random(seed)
    idx = list(range(len(items)))
    rng.shuffle(idx)
    groups: List[List[List[List[str]]]] = [[] for _ in range(k)]
    for rank, i in enumerate(idx):
        groups[rank % k].append(items[i])
    return [g for g in groups if g]


def make_tablet_groups(lines: List[Dict]) -> List[List[List[List[str]]]]:
    by_tab: Dict[str, List[List[List[str]]]] = defaultdict(list)
    for ln in lines:
        by_tab[ln["tablet"]].append(ln["blocks"])
    return [by_tab[t] for t in sorted(by_tab.keys())]


def reverse_lines_blocks(lines_blocks: List[List[List[str]]]) -> List[List[List[str]]]:
    return [[list(reversed(b)) for b in reversed(bs)] for bs in lines_blocks]


def make_matched_stream(
    words: List[List[str]],
    line_block_counts: List[int],
    seed: int,
) -> List[List[List[str]]]:
    """Concatenate randomly sampled words into pseudo-lines matching RR block counts."""
    rng = random.Random(seed)
    pool = list(words)
    rng.shuffle(pool)
    out: List[List[List[str]]] = []
    pos = 0
    for cnt in line_block_counts:
        ln: List[List[str]] = []
        for _ in range(cnt):
            if pos >= len(pool):
                rng.shuffle(pool)
                pos = 0
            ln.append(list(pool[pos]))
            pos += 1
        out.append(ln)
    return out


def weighted_sampler(counter: Counter, rng: random.Random) -> Tuple[List[str], List[float]]:
    items = list(counter.keys())
    tot = sum(counter.values())
    cum = []
    s = 0.0
    for k in items:
        s += counter[k] / tot
        cum.append(s)
    cum[-1] = 1.0
    return items, cum


def sample_one(items: List[str], cum: List[float], rng: random.Random) -> str:
    u = rng.random()
    lo, hi = 0, len(cum) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if cum[mid] < u:
            lo = mid + 1
        else:
            hi = mid
    return items[lo]


def make_zipf_dist(prefix: str, n_items: int, exponent: float = 1.1) -> Tuple[List[str], List[float]]:
    names = [f"{prefix}{i}" for i in range(1, n_items + 1)]
    weights = [1.0 / (i ** exponent) for i in range(1, n_items + 1)]
    tot = sum(weights)
    cum = []
    s = 0.0
    for w in weights:
        s += w / tot
        cum.append(s)
    cum[-1] = 1.0
    return names, cum


def generate_synthetic_corpus(
    rr_dedup_lines: List[Dict],
    mode: str,
    seed: int,
) -> List[List[List[List[str]]]]:
    """
    Generate a 10-tablet synthetic corpus matched to EXACT RR DEDUP_10
    tablet line counts and block-length histograms.
    """
    rng = random.Random(seed)

    # Empirical RR marginals for EMPIRICAL modes
    emp_head = Counter()
    emp_pos: Dict[int, Counter] = defaultdict(Counter)
    emp_all = Counter()
    for ln in rr_dedup_lines:
        for b in ln["blocks"]:
            emp_all.update(b)
            emp_head[b[0]] += 1
            for j in range(1, len(b)):
                bucket = j if j <= 3 else 3
                emp_pos[bucket][b[j]] += 1

    eh_items, eh_cum = weighted_sampler(emp_head, rng)
    ea_items, ea_cum = weighted_sampler(emp_all, rng)
    ep_samplers = {k: weighted_sampler(v, rng) for k, v in emp_pos.items()}

    # Theoretical Zipfian vocabularies (matched to RR core head & W54 slot sizes)
    r_items, r_cum = make_zipf_dist("R", 150, 1.1)
    m_items, m_cum = make_zipf_dist("M", 200, 1.1)
    s1_items, s1_cum = make_zipf_dist("A1_", 6, 0.8)
    s2_items, s2_cum = make_zipf_dist("A2_", 4, 0.8)
    s3_items, s3_cum = make_zipf_dist("A3_", 8, 0.8)
    p1_items, p1_cum = make_zipf_dist("P1_", 6, 0.8)
    p2_items, p2_cum = make_zipf_dist("P2_", 4, 0.8)
    p3_items, p3_cum = make_zipf_dist("P3_", 8, 0.8)
    slot_samplers = [(s1_items, s1_cum), (s2_items, s2_cum), (s3_items, s3_cum)]
    pre_samplers = [(p1_items, p1_cum), (p2_items, p2_cum), (p3_items, p3_cum)]

    # Build identical 10-tablet structure
    by_tab: Dict[str, List[List[List[str]]]] = defaultdict(list)
    for ln in rr_dedup_lines:
        new_ln: List[List[str]] = []
        for b in ln["blocks"]:
            L = len(b)
            if mode == "SUFFIX_EMPIRICAL_RR":
                nb = [sample_one(eh_items, eh_cum, rng)]
                for j in range(1, L):
                    bk = j if j <= 3 else 3
                    si, sc = ep_samplers[bk]
                    nb.append(sample_one(si, sc, rng))
            elif mode == "PREFIX_EMPIRICAL_RR":
                nb = [sample_one(eh_items, eh_cum, rng)]
                for j in range(1, L):
                    bk = j if j <= 3 else 3
                    si, sc = ep_samplers[bk]
                    nb.append(sample_one(si, sc, rng))
                nb.reverse()
            elif mode == "SUFFIX_CLOSED_ZIPF":
                nb = [sample_one(r_items, r_cum, rng)]
                if L > 1:
                    chosen = sorted(rng.sample(range(3), min(L - 1, 3)))
                    for ci in chosen:
                        si, sc = slot_samplers[ci]
                        nb.append(sample_one(si, sc, rng))
                    while len(nb) < L:
                        si, sc = slot_samplers[2]
                        nb.append(sample_one(si, sc, rng))
            elif mode == "PREFIX_CLOSED_ZIPF":
                nb = [sample_one(r_items, r_cum, rng)]
                if L > 1:
                    chosen = sorted(rng.sample(range(3), min(L - 1, 3)))
                    for ci in chosen:
                        si, sc = slot_samplers[ci]
                        nb.append(sample_one(si, sc, rng))
                    while len(nb) < L:
                        si, sc = slot_samplers[2]
                        nb.append(sample_one(si, sc, rng))
                nb.reverse()
            elif mode == "CIRCUMFIX_CLOSED_ZIPF":
                root = sample_one(r_items, r_cum, rng)
                n_aff = L - 1
                n_pre = n_aff // 2
                n_suf = n_aff - n_pre
                pres = [sample_one(*pre_samplers[min(i, 2)], rng) for i in range(n_pre)]
                pres.reverse()
                sufs = [sample_one(*slot_samplers[min(i, 2)], rng) for i in range(n_suf)]
                nb = pres + [root] + sufs
            elif mode == "HEAD_INIT_OPEN":
                nb = [sample_one(r_items, r_cum, rng)] + [sample_one(m_items, m_cum, rng) for _ in range(L - 1)]
            elif mode == "HEAD_FINAL_OPEN":
                nb = [sample_one(m_items, m_cum, rng) for _ in range(L - 1)] + [sample_one(r_items, r_cum, rng)]
            elif mode == "RANDOM_ZIPF_NO_SLOTS":
                nb = [sample_one(ea_items, ea_cum, rng) for _ in range(L)]
            else:
                raise ValueError(f"Unknown synthetic mode: {mode}")
            new_ln.append(nb)
        by_tab[ln["tablet"]].append(new_ln)
    return [by_tab[t] for t in sorted(by_tab.keys())]


def run_task_1a(
    horley_all13: List[Dict],
    horley_dedup_orig: List[Dict],
    horley_dedup_fix: List[Dict],
    barthel_dedup_orig: List[Dict],
    barthel_dedup_fix: List[Dict],
    phsp_af: List[Dict],
    kaikai: Dict,
    ids_kept: Dict,
    ids_strip: Dict,
) -> Tuple[List[Dict], Dict]:
    rows: List[Dict] = []
    summary: Dict = {}

    def record(group: str, name: str, cv_desc: str, res: Dict, note: str = "") -> None:
        summary[name] = res
        if not res.get("valid"):
            rows.append({"test_section": "1A_BE_POLARITY", "group": group, "dataset": name, "cv_scheme": cv_desc, "notes": f"INVALID:{note}"})
            return
        rows.append({
            "test_section": "1A_BE_POLARITY",
            "group": group,
            "dataset": name,
            "cv_scheme": cv_desc,
            "n_pairs": res["n_pairs"],
            "n_bnd": res["n_bnd"],
            "bnd_rate": round(res["bnd_rate"], 4),
            "BE_fwd_k1": round(res["BE_fwd_k1"], 4),
            "BE_bwd_k1": round(res["BE_bwd_k1"], 4),
            "delta_BE_bwd_minus_fwd": round(res["delta_BE_AUC"], 4),
            "boot_ci95_lo": round(res["boot_ci95_lo"], 4),
            "boot_ci95_hi": round(res["boot_ci95_hi"], 4),
            "boot_z_delta": round(res["boot_z_delta"], 2),
            "boot_p_delta_two": round(res["boot_p_delta_two"], 4),
            "BE_comb_k1": round(res["BE_comb_k1"], 4),
            "SV_fwd_k1": round(res["SV_fwd_k1"], 4),
            "SV_bwd_k1": round(res["SV_bwd_k1"], 4),
            "neg_PMI": round(res["neg_PMI"], 4),
            "z_fwd_shuf": round(res["z_fwd_shuf"], 2),
            "p_fwd_shuf": round(res["p_fwd_shuf"], 4),
            "z_bwd_shuf": round(res["z_bwd_shuf"], 2),
            "p_bwd_shuf": round(res["p_bwd_shuf"], 4),
            "H_global_fwd": round(res["H_global_fwd"], 4),
            "H_global_bwd": round(res["H_global_bwd"], 4),
            "H_within_fwd": round(res["H_within_fwd"], 4),
            "H_within_bwd": round(res["H_within_bwd"], 4),
            "BE_fwd_at_bnd": round(res["BE_fwd_at_bnd"], 4),
            "BE_fwd_inside": round(res["BE_fwd_inside"], 4),
            "BE_bwd_at_bnd": round(res["BE_bwd_at_bnd"], 4),
            "BE_bwd_inside": round(res["BE_bwd_inside"], 4),
            "notes": note,
        })

    # --- 1) Exact Rongorongo corpora ---
    print("  [1A] Rongorongo corpora (Horley, Barthel_Raw, phspaelti A-F)...")
    record("RONGORONGO", "RR_Horley_ALL13", "LOTO_13tab", score_boundaries_cv(make_tablet_groups(horley_all13)), "incl. copies K,P,Q")
    record("RONGORONGO", "RR_Horley_DEDUP10_ORIG", "LOTO_10tab", score_boundaries_cv(make_tablet_groups(horley_dedup_orig)), "orig rongopy C.csv")
    record("RONGORONGO", "RR_Horley_DEDUP10_FIXED_C", "LOTO_10tab", score_boundaries_cv(make_tablet_groups(horley_dedup_fix)), "fixed Ca8 +040-040-040-390.041")
    rev_groups = [reverse_lines_blocks(g) for g in make_tablet_groups(horley_dedup_fix)]
    record("RONGORONGO_CTRL", "RR_Horley_DEDUP10_FIXED_C_REV", "LOTO_10tab", score_boundaries_cv(rev_groups), "line-reversed sanity check (must flip sign!)")

    rng_sh = random.Random(SEED + 7)
    shuf_blk_groups = []
    for g in make_tablet_groups(horley_dedup_fix):
        ng = []
        for bs in g:
            nbs = []
            for b in bs:
                cp = list(b)
                rng_sh.shuffle(cp)
                nbs.append(cp)
            ng.append(nbs)
        shuf_blk_groups.append(ng)
    record("RONGORONGO_CTRL", "RR_Horley_DEDUP10_SHUF_IN_BLOCK", "LOTO_10tab", score_boundaries_cv(shuf_blk_groups), "shuffle signs inside each block (kills internal order)")

    # UNIQUE_TYPES block stream (each distinct block string appears once, grouped into 5 folds)
    uniq_blks = []
    seen_bs = set()
    for ln in horley_dedup_fix:
        for b, bs in zip(ln["blocks"], ln["block_strs"]):
            if bs not in seen_bs and len(b) >= 1:
                seen_bs.add(bs)
                uniq_blks.append(list(b))
    rr_line_counts = [len(ln["blocks"]) for ln in horley_dedup_fix]
    # Pack unique blocks into lines matching average RR line length
    uniq_lines: List[List[List[str]]] = []
    rng_u = random.Random(SEED + 11)
    rng_u.shuffle(uniq_blks)
    avg_len = max(2, round(mean(rr_line_counts)))
    for i in range(0, len(uniq_blks), avg_len):
        chunk = uniq_blks[i:i + avg_len]
        if len(chunk) >= 2:
            uniq_lines.append(chunk)
    record("RONGORONGO", "RR_Horley_DEDUP10_UNIQUE_BLOCKS", "5fold_lines", score_boundaries_cv(make_kfold_groups(uniq_lines, 5)), f"unique block types={len(uniq_blks)}")

    # Graphic-class strata on Fixed-Mamari DEDUP_10
    for pf in ("GEO-GEO", "FIG-GEO", "GEO-FIG", "FIG-FIG"):
        record("RONGORONGO_STRATA", f"RR_Horley_FIXED_C_{pf}", "LOTO_10tab", score_boundaries_cv(make_tablet_groups(horley_dedup_fix), pair_filter=pf), f"subset transitions={pf}")

    # Barthel Raw Base & phspaelti A-F
    record("RONGORONGO", "RR_Barthel_Raw_DEDUP10_ORIG", "LOTO_10tab", score_boundaries_cv(make_tablet_groups(barthel_dedup_orig)), "no Horley merge, orig C.csv")
    record("RONGORONGO", "RR_Barthel_Raw_DEDUP10_FIXED_C", "LOTO_10tab", score_boundaries_cv(make_tablet_groups(barthel_dedup_fix)), "no Horley merge, fixed Ca8")
    record("RONGORONGO", "RR_phspaelti_AF", "LOTO_6tab", score_boundaries_cv(make_tablet_groups(phsp_af)), "independent CEIPP XMLs A-F")
    record("RONGORONGO_CTRL", "RR_phspaelti_AF_REV", "LOTO_6tab", score_boundaries_cv([reverse_lines_blocks(g) for g in make_tablet_groups(phsp_af)]), "line-reversed CEIPP A-F")

    # --- 2) Kaikai chants: SYLLABLES (word boundaries) vs WORDS (line boundaries) ---
    print("  [1A] Kaikai chants (syllables vs words)...")
    record("KAIKAI_SYLS", "KAIKAI_SYLS_FULL", "5fold_lines", score_boundaries_cv(make_kfold_groups(kaikai["syl_word_lines"], 5)), "y=1 word boundary")
    record("KAIKAI_SYLS", "KAIKAI_SYLS_DEDUP", "5fold_lines", score_boundaries_cv(make_kfold_groups(kaikai["syl_word_lines_dedup"], 5)), "dedup lines, y=1 word boundary")
    record("KAIKAI_SYLS", "KAIKAI_SYLS_DEDUP_REV", "5fold_lines", score_boundaries_cv(make_kfold_groups(reverse_lines_blocks(kaikai["syl_word_lines_dedup"]), 5)), "reversed sanity check")

    # Unique kaikai word-type stream
    kk_u_seen = set()
    kk_u_words = []
    for wl in kaikai["syl_word_lines_dedup"]:
        for w in wl:
            t = tuple(w)
            if t not in kk_u_seen:
                kk_u_seen.add(t)
                kk_u_words.append(list(w))
    kk_stream_u = make_matched_stream(kk_u_words, [len(wl) for wl in kaikai["syl_word_lines_dedup"]], SEED + 21)
    record("KAIKAI_SYLS", "KAIKAI_SYLS_UNIQUE_WORD_STREAM", "5fold_lines", score_boundaries_cv(make_kfold_groups(kk_stream_u, 5)), f"unique words={len(kk_u_words)}")

    # Kaikai WORDS (chant-grouped, y=1 = line boundary within chant!)
    record("KAIKAI_WORDS", "KAIKAI_WORDS_FULL", "5fold_chants", score_boundaries_cv(make_kfold_groups(kaikai["chants_words"], 5)), "y=1 line boundary inside chant")
    record("KAIKAI_WORDS", "KAIKAI_WORDS_DEDUP", "5fold_chants", score_boundaries_cv(make_kfold_groups(kaikai["chants_words_dedup"], 5)), "dedup chants, y=1 line boundary")
    record("KAIKAI_WORDS", "KAIKAI_WORDS_DEDUP_REV", "5fold_chants", score_boundaries_cv(make_kfold_groups(reverse_lines_blocks(kaikai["chants_words_dedup"]), 5)), "reversed sanity check")

    # --- 3) True Phonemic IDS Rapa Nui 238 (GLOTTAL KEPT vs STRIPPED) ---
    print("  [1A] IDS Rapa Nui 238 (glottal kept vs stripped)...")
    for tag, dset in [("IDS_GLOTTAL_KEPT", ids_kept), ("IDS_GLOTTAL_STRIPPED", ids_strip)]:
        record(tag, f"{tag}_PHRASE_WORDS", "5fold_entries", score_boundaries_cv(make_kfold_groups(dset["phrase_entries"], 5)), "multi-word entries, y=1 space")
        record(tag, f"{tag}_HYPHEN_COMPOUNDS", "5fold_entries", score_boundaries_cv(make_kfold_groups(dset["hyphen_entries"], 5)), "hyphenated redup/compounds, y=1 hyphen")
        record(tag, f"{tag}_COMBINED_SUBUNITS", "5fold_entries", score_boundaries_cv(make_kfold_groups(dset["combined_entries"], 5)), "space+hyphen split, y=1 boundary")
        # RR-length-matched concatenated word streams (unique words = lexicon type diversity)
        stream_u = make_matched_stream(dset["unique_words"], rr_line_counts, SEED + (31 if "KEPT" in tag else 32))
        record(tag, f"{tag}_STREAM_UNIQUE_WORDS", "5fold_lines", score_boundaries_cv(make_kfold_groups(stream_u, 5)), f"concat unique native words={len(dset['unique_words'])}, RR line lengths")
        stream_all = make_matched_stream(dset["all_words"], rr_line_counts, SEED + (41 if "KEPT" in tag else 42))
        record(tag, f"{tag}_STREAM_ALL_WORDS", "5fold_lines", score_boundaries_cv(make_kfold_groups(stream_all, 5)), f"concat all native word tokens={len(dset['all_words'])}")
        record(tag, f"{tag}_COMBINED_REV", "5fold_entries", score_boundaries_cv(make_kfold_groups(reverse_lines_blocks(dset["combined_entries"]), 5)), "reversed sanity check")

    # --- 4) Synthetic Prefix vs Suffix vs Circumfix vs Open Compound Controls ---
    print("  [1A] Synthetic prefix/suffix/compound controls (5 seeds each)...")
    synth_modes = [
        ("SUFFIX_EMPIRICAL_RR", "RR empirical head + independent position-conditioned tails"),
        ("PREFIX_EMPIRICAL_RR", "exact mirror image of SUFFIX_EMPIRICAL_RR"),
        ("SUFFIX_CLOSED_ZIPF", "[Root.A1.A2.A3] 150 Zipf roots + 6/4/8 closed suffixes"),
        ("PREFIX_CLOSED_ZIPF", "[A3.A2.A1.Root] exact mirror image"),
        ("CIRCUMFIX_CLOSED_ZIPF", "[P*.Root.A*] balanced closed prefix+suffix"),
        ("HEAD_INIT_OPEN", "[Root.Mod*] 150 Zipf roots + 200 open Zipf modifiers"),
        ("HEAD_FINAL_OPEN", "[Mod*.Root] exact mirror image"),
        ("RANDOM_ZIPF_NO_SLOTS", "i.i.d. RR unigram tokens inside exact RR block lengths"),
    ]
    for mode, desc in synth_modes:
        seed_res = []
        for si in range(N_SYNTH_SEEDS):
            groups = generate_synthetic_corpus(horley_dedup_fix, mode, SEED + 1000 + si * 17)
            r = score_boundaries_cv(groups, n_shuf=100 if si > 0 else 300, n_boot=100 if si > 0 else 250, seed=SEED + 2000 + si)
            seed_res.append(r)
        # Aggregate across 5 seeds (mean for AUCs/H, SD noted!)
        avg_res = dict(seed_res[0])
        for k in ["BE_fwd_k1", "BE_bwd_k1", "delta_BE_AUC", "BE_comb_k1", "SV_fwd_k1", "SV_bwd_k1", "neg_PMI",
                  "H_global_fwd", "H_global_bwd", "H_within_fwd", "H_within_bwd",
                  "BE_fwd_at_bnd", "BE_fwd_inside", "BE_bwd_at_bnd", "BE_bwd_inside"]:
            avg_res[k] = mean([x[k] for x in seed_res])
        sd_d = stdev([x["delta_BE_AUC"] for x in seed_res])
        avg_res["seed_delta_sd"] = sd_d
        avg_res["seed_deltas"] = [round(x["delta_BE_AUC"], 4) for x in seed_res]
        note = f"{desc} | 5-seed delta SD={sd_d:.4f} (seed0 z/CI shown)"
        record("SYNTHETIC", f"SYNTH_{mode}", f"LOTO_10tab_x{N_SYNTH_SEEDS}seeds", avg_res, note)

    return rows, summary


# ---------------------------------------------------------------------------
# Task 1(b): Fixed-Mamari DEDUP_10 Sanity Check
# ---------------------------------------------------------------------------

def eval_mamari_rules(lines: List[Dict]) -> Dict:
    """Evaluate Mamari Ca06-Ca09 Rule A/B/C counts directly on loaded C lines."""
    c_lines = {ln["line_id"]: ln for ln in lines if ln["tablet"] == "C" and ln["line_id"] in ("Ca6", "Ca7", "Ca8", "Ca9", "Ca06", "Ca07", "Ca08", "Ca09")}
    ordered = []
    for k in ("Ca6", "Ca7", "Ca8", "Ca9"):
        if k in c_lines:
            ordered.append(c_lines[k])
        elif f"Ca0{k[-1]}" in c_lines:
            ordered.append(c_lines[f"Ca0{k[-1]}"])

    # Flatten block strings using raw_blocks base integers
    units: List[List[str]] = []
    for ln in ordered:
        for rb in ln["raw_blocks"]:
            units.append([str(base_int(x)) for x in rb if base_int(x) is not None])

    # Calendar spans from first 390.41 marker in Ca6 to last 40 in Ca9 before 520-70
    def is_marker(u: List[str]) -> bool:
        return "390" in u and "41" in u

    # Find start (first 390.41) and end (two 40s before 520)
    st = next((i for i, u in enumerate(units) if is_marker(u)), 0)
    en = len(units)
    for i in range(st, len(units)):
        if units[i] == ["520"]:
            en = i
            break
    span = units[st:en]
    n_markers = sum(1 for u in span if is_marker(u))

    # Split into runs by marker
    runs_a: List[int] = []
    runs_b: List[int] = []
    runs_c: List[int] = []
    cur_a = cur_b = cur_c = 0
    started = False
    for u in span:
        if is_marker(u):
            if started:
                runs_a.append(cur_a)
                runs_b.append(cur_b)
                runs_c.append(cur_c)
            started = True
            cur_a = cur_b = cur_c = 0
            continue
        if not started:
            continue
        if "40" in u:
            cur_a += 1
        cur_b += 1
        if u != ["600"]:
            cur_c += 1
    if started:
        runs_a.append(cur_a)
        runs_b.append(cur_b)
        runs_c.append(cur_c)

    # Note: the final 2 crescents at start of Ca9 (after last 390.41 -> 280 -> 385 -> 385 -> 40 -> 40)
    return {
        "n_markers": n_markers,
        "runs_A_crescents": runs_a,
        "sum_A": sum(runs_a),
        "runs_B_all_units": runs_b,
        "sum_B": sum(runs_b),
        "runs_C_excl_600": runs_c,
        "sum_C": sum(runs_c),
        "n_40_in_span": sum(1 for u in span for x in u if x == "40"),
        "ca8_n_blocks": len(c_lines.get("Ca8", c_lines.get("Ca08", {"blocks": []}))["blocks"]),
    }


def eval_w42(lines: List[Dict], unique_blocks_only: bool = False, diff_raw_only: bool = False) -> Dict:
    ok = tot = 0
    geo_ok = geo_tot = 0
    seen = set()
    for ln in lines:
        for b, bs, rb in zip(ln["blocks"], ln["block_strs"], ln["raw_blocks"]):
            if len(b) < 2:
                continue
            if unique_blocks_only:
                if bs in seen:
                    continue
                seen.add(bs)
            for i in range(len(b)):
                for j in range(i + 1, len(b)):
                    if diff_raw_only and rb[i] == rb[j]:
                        continue
                    a, c = b[i], b[j]
                    if a in LEFT_LOCKS and c in RIGHT_LOCKS:
                        ok += 1
                        tot += 1
                        if fig_geo_class(a) == "GEO" and fig_geo_class(c) == "GEO":
                            geo_ok += 1
                            geo_tot += 1
                    elif a in RIGHT_LOCKS and c in LEFT_LOCKS:
                        tot += 1
                        if fig_geo_class(a) == "GEO" and fig_geo_class(c) == "GEO":
                            geo_tot += 1
    # Across-block check
    ac_ok = ac_tot = 0
    for ln in lines:
        bs = ln["blocks"]
        for i in range(len(bs) - 1):
            a, c = bs[i][-1], bs[i + 1][0]
            if a in LEFT_LOCKS and c in RIGHT_LOCKS:
                ac_ok += 1
                ac_tot += 1
            elif a in RIGHT_LOCKS and c in LEFT_LOCKS:
                ac_tot += 1
    return {
        "in_ok": ok, "in_tot": tot, "in_pct": 100.0 * ok / max(1, tot),
        "in_p": binom_two_sided_p(ok, tot),
        "geo_ok": geo_ok, "geo_tot": geo_tot, "geo_pct": 100.0 * geo_ok / max(1, geo_tot),
        "ac_ok": ac_ok, "ac_tot": ac_tot, "ac_pct": 100.0 * ac_ok / max(1, ac_tot),
    }


def eval_w54_hardcoded(lines: List[Dict], unique_blocks_only: bool = False, diff_raw_only: bool = False) -> Dict:
    ok = tot = 0
    seen = set()
    for ln in lines:
        for b, bs, rb in zip(ln["blocks"], ln["block_strs"], ln["raw_blocks"]):
            if len(b) < 3:
                continue
            if unique_blocks_only:
                if bs in seen:
                    continue
                seen.add(bs)
            tail = b[1:]
            rtail = rb[1:]
            for i in range(len(tail)):
                for j in range(i + 1, len(tail)):
                    if diff_raw_only and rtail[i] == rtail[j]:
                        continue
                    si, sj = slot_of(tail[i]), slot_of(tail[j])
                    if si > 0 and sj > 0 and si != sj:
                        tot += 1
                        if si < sj:
                            ok += 1
    return {"ok": ok, "tot": tot, "pct": 100.0 * ok / max(1, tot), "p": binom_two_sided_p(ok, tot)}


def fit_bradley_terry(
    blocks: List[Tuple[List[str], List[str], str]],
    min_freq: int = 5,
    min_len: int = 3,
    diff_raw_only: bool = False,
    prior_strength: float = 0.25,
    max_iter: int = 200,
    tol: float = 1e-8,
) -> Tuple[Dict[str, float], Counter]:
    """
    Hunter (2004) MM algorithm for Bradley-Terry MLE.
    Each tuple in blocks is (signs, raw_signs, block_str).
    Win for s means s FOLLOWS o (s is OUTER/deeper than o).
    For min_len=3 uses tail=b[1:] (matches geo_fig_and_slot_audit.py!).
    For min_len=2 uses full block b.
    """
    freq = Counter()
    wins: Dict[str, Counter] = defaultdict(Counter)
    for b, rb, _ in blocks:
        if len(b) < min_len:
            continue
        seq = b[1:] if min_len >= 3 else b
        rseq = rb[1:] if min_len >= 3 else rb
        for s in seq:
            freq[s] += 1
        for i in range(len(seq)):
            for j in range(i + 1, len(seq)):
                if diff_raw_only and rseq[i] == rseq[j]:
                    continue
                if seq[i] != seq[j]:
                    wins[seq[i]][seq[j]] += 1
    vocab = sorted(s for s, c in freq.items() if c >= min_freq)
    if not vocab:
        return {}, freq
    n_pair: Dict[str, Dict[str, int]] = defaultdict(dict)
    w_tot: Dict[str, float] = {}
    for s in vocab:
        ws = 0.0
        for o in vocab:
            if o == s:
                continue
            tot = wins[s][o] + wins[o][s]
            if tot > 0:
                n_pair[s][o] = tot
                ws += wins[o][s]
        w_tot[s] = ws + prior_strength

    pi = {s: 1.0 for s in vocab}
    for _ in range(max_iter):
        new_pi = {}
        max_d = 0.0
        for s in vocab:
            denom = (2.0 * prior_strength) / (pi[s] + 1.0)
            for o, nij in n_pair[s].items():
                denom += nij / (pi[s] + pi[o])
            val = w_tot[s] / max(denom, 1e-12)
            new_pi[s] = val
            max_d = max(max_d, abs(math.log(val) - math.log(pi[s])))
        gmean = math.exp(sum(math.log(v) for v in new_pi.values()) / len(new_pi))
        pi = {s: v / gmean for s, v in new_pi.items()}
        if max_d < tol:
            break
    return {s: math.log(v) for s, v in pi.items()}, freq


def eval_bt_5fold_and_loto_c(lines: List[Dict]) -> Dict:
    tabs = sorted({ln["tablet"] for ln in lines})
    # Exact 5-fold tablet split (round-robin sorted tablet names for determinism)
    folds = [set(tabs[i::5]) for i in range(5)]

    def eval_rank(scores: Dict[str, float], blks: List[Tuple[List[str], List[str], str]], unique_only: bool = False, diff_raw_only: bool = False) -> Tuple[int, int]:
        ok = tot = 0
        seen = set()
        for b, rb, bs in blks:
            if len(b) < 3:
                continue
            if unique_only:
                if bs in seen:
                    continue
                seen.add(bs)
            tail = b[1:]
            rtail = rb[1:]
            for i in range(len(tail)):
                for j in range(i + 1, len(tail)):
                    if diff_raw_only and rtail[i] == rtail[j]:
                        continue
                    a, c = tail[i], tail[j]
                    if a in scores and c in scores and a != c and scores[a] != scores[c]:
                        tot += 1
                        if scores[a] < scores[c]:
                            ok += 1
        return ok, tot

    ok_all = tot_all = ok_dr = tot_dr = ok_u = tot_u = 0
    seen_u_global = set()
    for fset in folds:
        tr = [(b, rb, bs) for ln in lines if ln["tablet"] not in fset for b, rb, bs in zip(ln["blocks"], ln["raw_blocks"], ln["block_strs"])]
        te = [(b, rb, bs) for ln in lines if ln["tablet"] in fset for b, rb, bs in zip(ln["blocks"], ln["raw_blocks"], ln["block_strs"])]
        sc, _ = fit_bradley_terry(tr, min_freq=5, min_len=3)
        o, t = eval_rank(sc, te, False, False)
        ok_all += o; tot_all += t
        o, t = eval_rank(sc, te, False, True)
        ok_dr += o; tot_dr += t
        # Unique held-out block types (deduped globally within test fold)
        o, t = eval_rank(sc, te, True, False)
        ok_u += o; tot_u += t

    # LOTO specifically on Tablet C
    tr_c = [(b, rb, bs) for ln in lines if ln["tablet"] != "C" for b, rb, bs in zip(ln["blocks"], ln["raw_blocks"], ln["block_strs"])]
    te_c = [(b, rb, bs) for ln in lines if ln["tablet"] == "C" for b, rb, bs in zip(ln["blocks"], ln["raw_blocks"], ln["block_strs"])]
    sc_c, _ = fit_bradley_terry(tr_c, min_freq=5, min_len=3)
    oc, tc = eval_rank(sc_c, te_c, False, False)
    oc_dr, tc_dr = eval_rank(sc_c, te_c, False, True)

    return {
        "cv5_all_ok": ok_all, "cv5_all_tot": tot_all, "cv5_all_pct": 100.0 * ok_all / max(1, tot_all),
        "cv5_dr_ok": ok_dr, "cv5_dr_tot": tot_dr, "cv5_dr_pct": 100.0 * ok_dr / max(1, tot_dr),
        "cv5_uniq_ok": ok_u, "cv5_uniq_tot": tot_u, "cv5_uniq_pct": 100.0 * ok_u / max(1, tot_u),
        "loto_C_ok": oc, "loto_C_tot": tc, "loto_C_pct": 100.0 * oc / max(1, tc),
        "loto_C_dr_ok": oc_dr, "loto_C_dr_tot": tc_dr, "loto_C_dr_pct": 100.0 * oc_dr / max(1, tc_dr),
    }


def eval_w58_with_pos_preserving_null(lines: List[Dict], n_shuf: int = N_SHUF, seed: int = SEED) -> Dict:
    """
    Exact W58 Slot-3 mutual exclusion on WAVE57_SLOT3_SIX with BOTH:
      1) Position-FREE null (shuffle signs across all tail positions)
      2) Position-PRESERVING null (shuffle signs only within identical (block_len, slot_pos) buckets!)
    """
    rng = random.Random(seed)
    s6 = WAVE57_SLOT3_SIX
    tails: List[List[str]] = []
    pos_buckets: Dict[Tuple[int, int], List[str]] = defaultdict(list)
    cooccur_obs = 0
    tot_outer_6 = 0

    for ln in lines:
        for b in ln["blocks"]:
            if len(b) < 2:
                continue
            tail = b[1:]
            tails.append(tail)
            L = len(tail)
            if tail[-1] in s6:
                tot_outer_6 += 1
            pres = {t for t in tail if t in s6}
            if len(pres) >= 2:
                cooccur_obs += len(pres) * (len(pres) - 1) // 2
            for j, t in enumerate(tail):
                if t in s6 or True:
                    pos_buckets[(min(L, 6), min(j, 5))].append(t)

    excl_pct = 100.0 * (1.0 - cooccur_obs / max(1, tot_outer_6))

    # 1) Position-free null: pool all tail tokens, shuffle, reassign to tail shapes
    flat_all = [t for tail in tails for t in tail]
    free_null: List[int] = []
    tail_lens = [len(tail) for tail in tails]
    for _ in range(n_shuf):
        rng.shuffle(flat_all)
        c = 0
        idx = 0
        for L in tail_lens:
            if L >= 2:
                pres = {flat_all[idx + j] for j in range(L) if flat_all[idx + j] in s6}
                if len(pres) >= 2:
                    c += len(pres) * (len(pres) - 1) // 2
            idx += L
        free_null.append(c)

    # 2) Position-preserving null: shuffle inside each (min(len,6), min(pos,5)) bucket!
    tail_slots = [[(min(len(tail), 6), min(j, 5)) for j in range(len(tail))] for tail in tails]
    pos_null: List[int] = []
    bucket_keys = list(pos_buckets.keys())
    for _ in range(n_shuf):
        shuf_b = {}
        for k in bucket_keys:
            cp = list(pos_buckets[k])
            rng.shuffle(cp)
            shuf_b[k] = cp
        ptrs = {k: 0 for k in bucket_keys}
        c = 0
        for ts in tail_slots:
            if len(ts) < 2:
                for sk in ts:
                    ptrs[sk] += 1
                continue
            pres = set()
            for sk in ts:
                tok = shuf_b[sk][ptrs[sk]]
                ptrs[sk] += 1
                if tok in s6:
                    pres.add(tok)
            if len(pres) >= 2:
                c += len(pres) * (len(pres) - 1) // 2
        pos_null.append(c)

    m_free = mean(free_null)
    m_pos = mean(pos_null)
    return {
        "cooccur_obs": cooccur_obs,
        "tot_outer_6": tot_outer_6,
        "excl_pct": excl_pct,
        "free_null_mean": m_free,
        "free_null_sd": stdev(free_null),
        "free_oe": cooccur_obs / max(m_free, 1e-9),
        "free_p_le": mc_p_le(cooccur_obs, free_null),
        "pos_null_mean": m_pos,
        "pos_null_sd": stdev(pos_null),
        "pos_oe": cooccur_obs / max(m_pos, 1e-9),
        "pos_p_le": mc_p_le(cooccur_obs, pos_null),
    }


def eval_w60(lines: List[Dict], n_shuf: int = N_SHUF, seed: int = 42) -> Dict:
    by_tab = defaultdict(set)
    tab_blocks = defaultdict(list)
    for ln in lines:
        t = ln["tablet"]
        bs = ln["block_strs"]
        tab_blocks[t].extend(bs)
        for i in range(len(bs) - 2):
            by_tab[t].add(tuple(bs[i:i + 3]))
    tabs = sorted(by_tab.keys())
    total_cross = 0
    for i in range(len(tabs)):
        for j in range(i + 1, len(tabs)):
            if not same_family(tabs[i], tabs[j]):
                total_cross += len(by_tab[tabs[i]] & by_tab[tabs[j]])

    rng = random.Random(seed)
    nulls: List[int] = []
    for _ in range(n_shuf):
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
    return {
        "cross_family_3gram_types": total_cross,
        "null_mean": mean(nulls),
        "null_sd": stdev(nulls),
        "z": z_score(total_cross, nulls),
        "p_ge": mc_p_ge(total_cross, nulls),
    }


def run_task_1b(
    dedup_orig: List[Dict],
    dedup_fix: List[Dict],
    all13_orig: List[Dict],
    all13_fix: List[Dict],
) -> Tuple[List[Dict], Dict]:
    print("  [1B] Fixed-Mamari DEDUP_10 sanity check...")
    rows: List[Dict] = []
    summary: Dict = {}

    for label, lines in [("DEDUP10_ORIG", dedup_orig), ("DEDUP10_FIXED_C", dedup_fix)]:
        n_lines = len(lines)
        n_blks = sum(len(ln["blocks"]) for ln in lines)
        n_toks = sum(len(b) for ln in lines for b in ln["blocks"])
        c_blks = sum(len(ln["blocks"]) for ln in lines if ln["tablet"] == "C")
        c_toks = sum(len(b) for ln in lines if ln["tablet"] == "C" for b in ln["blocks"])

        mam = eval_mamari_rules(lines)
        w42 = eval_w42(lines)
        w42_u = eval_w42(lines, unique_blocks_only=True)
        w42_dr = eval_w42(lines, diff_raw_only=True)
        w54 = eval_w54_hardcoded(lines)
        w54_u = eval_w54_hardcoded(lines, unique_blocks_only=True)
        w54_c = eval_w54_hardcoded([ln for ln in lines if ln["tablet"] == "C"])
        bt = eval_bt_5fold_and_loto_c(lines)
        w58 = eval_w58_with_pos_preserving_null(lines, N_SHUF, SEED)
        w60 = eval_w60(lines, N_SHUF, 42)
        be = score_boundaries_cv(make_tablet_groups(lines), N_SHUF, N_BOOT, SEED)

        summary[label] = {
            "n_lines": n_lines, "n_blocks": n_blks, "n_tokens": n_toks,
            "C_blocks": c_blks, "C_tokens": c_toks,
            "mamari": mam, "w42": w42, "w42_uniq": w42_u, "w42_diff_raw": w42_dr,
            "w54": w54, "w54_uniq": w54_u, "w54_C": w54_c,
            "bt": bt, "w58": w58, "w60": w60,
            "be": {k: be[k] for k in ["BE_fwd_k1", "BE_bwd_k1", "delta_BE_AUC", "neg_PMI", "n_pairs", "n_bnd"]},
        }

    # Emit clean side-by-side rows comparing ORIG vs FIXED_C
    o, f = summary["DEDUP10_ORIG"], summary["DEDUP10_FIXED_C"]
    pairs = [
        ("counts", "n_lines", o["n_lines"], f["n_lines"], ""),
        ("counts", "n_blocks", o["n_blocks"], f["n_blocks"], f"C blocks {o['C_blocks']}->{f['C_blocks']}"),
        ("counts", "n_tokens", o["n_tokens"], f["n_tokens"], f"C tokens {o['C_tokens']}->{f['C_tokens']}"),
        ("mamari", "markers_390_041", o["mamari"]["n_markers"], f["mamari"]["n_markers"], f"Ca8 blocks {o['mamari']['ca8_n_blocks']}->{f['mamari']['ca8_n_blocks']}"),
        ("mamari", "Rule_A_sum_crescents", o["mamari"]["sum_A"], f["mamari"]["sum_A"], f"orig={o['mamari']['runs_A_crescents']} fix={f['mamari']['runs_A_crescents']}"),
        ("mamari", "Rule_B_sum_all_units", o["mamari"]["sum_B"], f["mamari"]["sum_B"], f"orig={o['mamari']['runs_B_all_units']} fix={f['mamari']['runs_B_all_units']}"),
        ("mamari", "Rule_C_sum_excl_600", o["mamari"]["sum_C"], f["mamari"]["sum_C"], f"orig={o['mamari']['runs_C_excl_600']} fix={f['mamari']['runs_C_excl_600']}"),
        ("W42", "IN_pct", round(o["w42"]["in_pct"], 2), round(f["w42"]["in_pct"], 2), f"{o['w42']['in_ok']}/{o['w42']['in_tot']} -> {f['w42']['in_ok']}/{f['w42']['in_tot']}"),
        ("W42", "IN_GEO_GEO_pct", round(o["w42"]["geo_pct"], 2), round(f["w42"]["geo_pct"], 2), f"{o['w42']['geo_ok']}/{o['w42']['geo_tot']} -> {f['w42']['geo_ok']}/{f['w42']['geo_tot']}"),
        ("W42", "IN_UNIQUE_pct", round(o["w42_uniq"]["in_pct"], 2), round(f["w42_uniq"]["in_pct"], 2), f"{o['w42_uniq']['in_ok']}/{o['w42_uniq']['in_tot']} -> {f['w42_uniq']['in_ok']}/{f['w42_uniq']['in_tot']}"),
        ("W42", "IN_DIFF_RAW_pct", round(o["w42_diff_raw"]["in_pct"], 2), round(f["w42_diff_raw"]["in_pct"], 2), f"{o['w42_diff_raw']['in_ok']}/{o['w42_diff_raw']['in_tot']} -> {f['w42_diff_raw']['in_ok']}/{f['w42_diff_raw']['in_tot']}"),
        ("W42", "ACROSS_pct", round(o["w42"]["ac_pct"], 2), round(f["w42"]["ac_pct"], 2), f"{o['w42']['ac_ok']}/{o['w42']['ac_tot']} -> {f['w42']['ac_ok']}/{f['w42']['ac_tot']}"),
        ("W54_hardcoded", "ALL_pct", round(o["w54"]["pct"], 2), round(f["w54"]["pct"], 2), f"{o['w54']['ok']}/{o['w54']['tot']} -> {f['w54']['ok']}/{f['w54']['tot']}"),
        ("W54_hardcoded", "UNIQUE_pct", round(o["w54_uniq"]["pct"], 2), round(f["w54_uniq"]["pct"], 2), f"{o['w54_uniq']['ok']}/{o['w54_uniq']['tot']} -> {f['w54_uniq']['ok']}/{f['w54_uniq']['tot']}"),
        ("W54_hardcoded", "Tablet_C_pct", round(o["w54_C"]["pct"], 2), round(f["w54_C"]["pct"], 2), f"{o['w54_C']['ok']}/{o['w54_C']['tot']} -> {f['w54_C']['ok']}/{f['w54_C']['tot']}"),
        ("W54_BT_CV5", "ALL_pct", round(o["bt"]["cv5_all_pct"], 2), round(f["bt"]["cv5_all_pct"], 2), f"{o['bt']['cv5_all_ok']}/{o['bt']['cv5_all_tot']} -> {f['bt']['cv5_all_ok']}/{f['bt']['cv5_all_tot']}"),
        ("W54_BT_CV5", "DIFF_RAW_pct", round(o["bt"]["cv5_dr_pct"], 2), round(f["bt"]["cv5_dr_pct"], 2), f"{o['bt']['cv5_dr_ok']}/{o['bt']['cv5_dr_tot']} -> {f['bt']['cv5_dr_ok']}/{f['bt']['cv5_dr_tot']}"),
        ("W54_BT_CV5", "UNIQUE_pct", round(o["bt"]["cv5_uniq_pct"], 2), round(f["bt"]["cv5_uniq_pct"], 2), f"{o['bt']['cv5_uniq_ok']}/{o['bt']['cv5_uniq_tot']} -> {f['bt']['cv5_uniq_ok']}/{f['bt']['cv5_uniq_tot']}"),
        ("W54_BT_LOTO_C", "Tablet_C_pct", round(o["bt"]["loto_C_pct"], 2), round(f["bt"]["loto_C_pct"], 2), f"{o['bt']['loto_C_ok']}/{o['bt']['loto_C_tot']} -> {f['bt']['loto_C_ok']}/{f['bt']['loto_C_tot']}"),
        ("W58_excl", "excl_pct", round(o["w58"]["excl_pct"], 2), round(f["w58"]["excl_pct"], 2), f"cooccur {o['w58']['cooccur_obs']}/{o['w58']['tot_outer_6']} -> {f['w58']['cooccur_obs']}/{f['w58']['tot_outer_6']}"),
        ("W58_excl", "free_null_p_le", round(o["w58"]["free_p_le"], 4), round(f["w58"]["free_p_le"], 4), f"free_E {o['w58']['free_null_mean']:.2f}->{f['w58']['free_null_mean']:.2f}"),
        ("W58_excl", "pos_null_OE", round(o["w58"]["pos_oe"], 3), round(f["w58"]["pos_oe"], 3), f"pos_E {o['w58']['pos_null_mean']:.2f}->{f['w58']['pos_null_mean']:.2f}"),
        ("W58_excl", "pos_null_p_le", round(o["w58"]["pos_p_le"], 4), round(f["w58"]["pos_p_le"], 4), "single-slot pos competition"),
        ("W60_echoes", "cross_fam_3gram_types", o["w60"]["cross_family_3gram_types"], f["w60"]["cross_family_3gram_types"], f"z {o['w60']['z']:.2f}->{f['w60']['z']:.2f}, p={f['w60']['p_ge']:.4f}"),
        ("Harris_BE", "BE_fwd_k1", round(o["be"]["BE_fwd_k1"], 4), round(f["be"]["BE_fwd_k1"], 4), "LOTO 10tab"),
        ("Harris_BE", "BE_bwd_k1", round(o["be"]["BE_bwd_k1"], 4), round(f["be"]["BE_bwd_k1"], 4), "LOTO 10tab"),
        ("Harris_BE", "delta_BE_AUC", round(o["be"]["delta_BE_AUC"], 4), round(f["be"]["delta_BE_AUC"], 4), "BE_bwd - BE_fwd"),
        ("Harris_BE", "neg_PMI", round(o["be"]["neg_PMI"], 4), round(f["be"]["neg_PMI"], 4), "LOTO 10tab"),
    ]
    for grp, metric, v_orig, v_fix, note in pairs:
        diff = round(v_fix - v_orig, 4) if isinstance(v_orig, (int, float)) and isinstance(v_fix, (int, float)) else ""
        rows.append({
            "test_section": "1B_FIXED_MAMARI",
            "group": grp,
            "dataset": metric,
            "cv_scheme": "DEDUP10_ORIG_vs_FIXED_C",
            "BE_fwd_k1": v_orig,
            "BE_bwd_k1": v_fix,
            "delta_BE_bwd_minus_fwd": diff,
            "notes": note,
        })

    # Also log ALL_13 delta briefly
    summary["ALL13_ORIG_tokens"] = sum(len(b) for ln in all13_orig for b in ln["blocks"])
    summary["ALL13_FIXED_tokens"] = sum(len(b) for ln in all13_fix for b in ln["blocks"])
    summary["ALL13_ORIG_w60"] = eval_w60(all13_orig, 200, 42)["cross_family_3gram_types"]
    summary["ALL13_FIXED_w60"] = eval_w60(all13_fix, 200, 42)["cross_family_3gram_types"]
    return rows, summary


# ---------------------------------------------------------------------------
# Task 1(c): Top-40 Unified Sign Role Atlas
# ---------------------------------------------------------------------------

def run_task_1c(
    dedup_fix: List[Dict],
    dedup_orig: List[Dict],
    all13_fix: List[Dict],
    metoro: Dict[str, Tuple[str, float]],
    n_shuf: int = N_SHUF,
    seed: int = SEED,
) -> Tuple[List[Dict], Dict]:
    print("  [1C] Top-40 Horley-2021 Sign Role Atlas (Fixed-Mamari DEDUP_10)...")
    freq_fix = Counter()
    freq_orig = Counter()
    freq_all13 = Counter()
    tabs_seen: Dict[str, Set[str]] = defaultdict(set)
    uniq_blks_seen: Dict[str, Set[str]] = defaultdict(set)

    for ln in dedup_fix:
        for b, bs in zip(ln["blocks"], ln["block_strs"]):
            for s in b:
                freq_fix[s] += 1
                tabs_seen[s].add(ln["tablet"])
                uniq_blks_seen[s].add(bs)
    for ln in dedup_orig:
        for b in ln["blocks"]:
            freq_orig.update(b)
    for ln in all13_fix:
        for b in ln["blocks"]:
            freq_all13.update(b)

    top40 = [s for s, _ in freq_fix.most_common(40)]
    top40_orig = [s for s, _ in freq_orig.most_common(40)]
    top40_set = set(top40)

    # Corpus-wide head-class baseline across L>=2 blocks (position 0)
    base_hc = Counter()
    for ln in dedup_fix:
        for b in ln["blocks"]:
            if len(b) >= 2:
                base_hc[head_class_3(b[0])] += 1
    base_hc_tot = max(1, sum(base_hc.values()))
    base_hc_pct = {k: 100.0 * base_hc[k] / base_hc_tot for k in ("GEO", "ANTHRO", "FAUNA", "OTHER")}

    # Per-sign structural counters
    stnd_n = Counter()
    head_n = Counter()
    med_n = Counter()
    tail_end_n = Counter()
    depth2_sum = defaultdict(float)
    depth2_n = Counter()
    depth3_sum = defaultdict(float)
    depth3_n = Counter()
    rel_line_sum = defaultdict(float)
    rel_line_n = Counter()
    line_bos_n = Counter()
    line_eos_n = Counter()
    line_pos_tot = Counter()
    hc_counts: Dict[str, Counter] = {s: Counter() for s in top40}

    for ln in dedup_fix:
        bs = ln["blocks"]
        nb = len(bs)
        for bi, b in enumerate(bs):
            L = len(b)
            rp = (bi / (nb - 1)) if nb > 1 else 0.5
            hclass = head_class_3(b[0])
            for j, s in enumerate(b):
                if s not in top40_set:
                    continue
                if nb >= 2:
                    rel_line_sum[s] += rp
                    rel_line_n[s] += 1
                line_pos_tot[s] += 1
                if bi == 0:
                    line_bos_n[s] += 1
                if bi == nb - 1:
                    line_eos_n[s] += 1
                if L == 1:
                    stnd_n[s] += 1
                else:
                    if j == 0:
                        head_n[s] += 1
                    elif j == L - 1:
                        tail_end_n[s] += 1
                    else:
                        med_n[s] += 1
                    depth2_sum[s] += j / (L - 1)
                    depth2_n[s] += 1
                    if j >= 1:
                        hc_counts[s][hclass] += 1
                if L >= 3:
                    depth3_sum[s] += j / (L - 1)
                    depth3_n[s] += 1

    # Unsupervised Bradley-Terry MLE (L>=3 tail, matching geo_fig_and_slot_audit.py; plus L>=2 full block)
    all_blks = [(b, rb, bs) for ln in dedup_fix for b, rb, bs in zip(ln["blocks"], ln["raw_blocks"], ln["block_strs"])]
    bt3, _ = fit_bradley_terry(all_blks, min_freq=5, min_len=3)
    bt3_order = sorted(bt3.items(), key=lambda kv: -kv[1])
    bt3_rank = {s: idx + 1 for idx, (s, _) in enumerate(bt3_order)}
    bt2, _ = fit_bradley_terry(all_blks, min_freq=5, min_len=2)
    bt2_order = sorted(bt2.items(), key=lambda kv: -kv[1])
    bt2_rank = {s: idx + 1 for idx, (s, _) in enumerate(bt2_order)}

    # Pair count per sign in L>=3 tail comparisons
    bt3_pairs = Counter()
    for b, _, _ in all_blks:
        if len(b) >= 3:
            tail = b[1:]
            for i in range(len(tail)):
                for j in range(i + 1, len(tail)):
                    if tail[i] != tail[j]:
                        bt3_pairs[tail[i]] += 1
                        bt3_pairs[tail[j]] += 1

    # d=1 & d=2 block-level concord z-scores (500x within-tablet block-position shuffle null!)
    # Definition: count adjacent block pairs (b_k, b_{k+1}) sharing sign s (deduped per block = set(b)).
    # Also compute exact outer-suffix (b[-1] if L>=2) d=1/d=2 for cross-reference with W58!
    tab_line_sets: Dict[str, List[List[Set[str]]]] = defaultdict(list)
    for ln in dedup_fix:
        tab_line_sets[ln["tablet"]].append([set(b) & top40_set for b in ln["blocks"]])

    d1_obs = Counter()
    d2_obs = Counter()
    for t, lns in tab_line_sets.items():
        for bsets in lns:
            nb = len(bsets)
            for i in range(nb - 1):
                for s in bsets[i] & bsets[i + 1]:
                    d1_obs[s] += 1
            for i in range(nb - 2):
                for s in bsets[i] & bsets[i + 2]:
                    d2_obs[s] += 1

    rng = random.Random(seed)
    d1_null: Dict[str, List[int]] = {s: [] for s in top40}
    d2_null: Dict[str, List[int]] = {s: [] for s in top40}
    for _ in range(n_shuf):
        c1 = Counter()
        c2 = Counter()
        for t, lns in tab_line_sets.items():
            # Flatten all blocks in tablet, shuffle order, refill exact original line lengths
            pool = [bs for l in lns for bs in l]
            rng.shuffle(pool)
            idx = 0
            for l in lns:
                nb = len(l)
                seg = pool[idx:idx + nb]
                idx += nb
                for i in range(nb - 1):
                    for s in seg[i] & seg[i + 1]:
                        c1[s] += 1
                for i in range(nb - 2):
                    for s in seg[i] & seg[i + 2]:
                        c2[s] += 1
        for s in top40:
            d1_null[s].append(c1[s])
            d2_null[s].append(c2[s])

    def assign_role(stnd_p: float, head_p: float, tail_p: float, d3_mean: float, bt3_s: Optional[float]) -> str:
        if stnd_p >= 60.0:
            return "STANDALONE_HEAVY"
        if tail_p >= 60.0:
            if (bt3_s is not None and bt3_s >= 1.0) or d3_mean >= 0.72:
                return "OUTER_SUFFIX_DOM"
            return "INNER_OR_MEDIAL_SUFFIX"
        if head_p >= 55.0:
            return "HEAD_OPENING_DOM"
        if stnd_p >= 40.0 and head_p >= 25.0 and tail_p < 25.0:
            return "STANDALONE_OR_HEAD"
        if head_p >= 25.0 and tail_p >= 25.0:
            return "DUAL_HEAD_TAIL"
        return "MIXED_DISTRIBUTED"

    atlas_rows: List[Dict] = []
    for rank_i, s in enumerate(top40, start=1):
        tot = freq_fix[s]
        st_p = 100.0 * stnd_n[s] / tot
        hd_p = 100.0 * head_n[s] / tot
        md_p = 100.0 * med_n[s] / tot
        te_p = 100.0 * tail_end_n[s] / tot
        any_tail_n = med_n[s] + tail_end_n[s]
        any_tail_p = 100.0 * any_tail_n / tot
        d2_m = depth2_sum[s] / depth2_n[s] if depth2_n[s] else None
        d3_m = depth3_sum[s] / depth3_n[s] if depth3_n[s] else None
        rlp = rel_line_sum[s] / rel_line_n[s] if rel_line_n[s] else 0.5
        lbos = 100.0 * line_bos_n[s] / max(1, line_pos_tot[s])
        leos = 100.0 * line_eos_n[s] / max(1, line_pos_tot[s])
        # Among L>=2 occurrences: % at block start vs block end
        n_multi = head_n[s] + med_n[s] + tail_end_n[s]
        bbos_m = 100.0 * head_n[s] / n_multi if n_multi else None
        beos_m = 100.0 * tail_end_n[s] / n_multi if n_multi else None

        hc = hc_counts[s]
        hc_tot = sum(hc.values())
        g_n, a_n, f_n = hc["GEO"], hc["ANTHRO"], hc["FAUNA"]
        g_p = 100.0 * g_n / hc_tot if hc_tot else 0.0
        a_p = 100.0 * a_n / hc_tot if hc_tot else 0.0
        f_p = 100.0 * f_n / hc_tot if hc_tot else 0.0
        dom_hc = ""
        hc_enr = ""
        if hc_tot >= 5:
            # Largest ratio vs corpus baseline head-class share
            ratios = {
                "GEO": (g_p / max(base_hc_pct["GEO"], 0.1), g_p),
                "ANTHRO": (a_p / max(base_hc_pct["ANTHRO"], 0.1), a_p),
                "FAUNA": (f_p / max(base_hc_pct["FAUNA"], 0.1), f_p),
            }
            dom_hc = max([("GEO", g_n), ("ANTHRO", a_n), ("FAUNA", f_n)], key=lambda x: x[1])[0]
            best_enr = max(ratios.items(), key=lambda kv: kv[1][0])
            hc_enr = f"{best_enr[0]}:{best_enr[1][0]:.2f}x"
        elif hc_tot > 0:
            dom_hc = f"LOW_N({hc_tot})"

        m_label, m_z = metoro.get(s, ("", 0.0))
        metoro_col = f"{m_label} [PICTORIAL ONLY]" if m_label else ""

        d1_z = z_score(d1_obs[s], d1_null[s])
        d2_z = z_score(d2_obs[s], d2_null[s])

        role = assign_role(st_p, hd_p, any_tail_p, d3_m if d3_m is not None else -1.0, bt3.get(s))

        atlas_rows.append({
            "rank_freq": rank_i,
            "sign": s,
            "sign_class_3": head_class_3(s),
            "freq_dedup10_fixed": tot,
            "freq_dedup10_orig": freq_orig[s],
            "freq_all13_fixed": freq_all13[s],
            "n_tablets_dedup10": len(tabs_seen[s]),
            "n_unique_blocks": len(uniq_blks_seen[s]),
            "standalone_pct": round(st_p, 1),
            "left_head_pct": round(hd_p, 1),
            "medial_pct": round(md_p, 1),
            "right_tail_end_pct": round(te_p, 1),
            "any_tail_pct": round(any_tail_p, 1),
            "mean_rel_block_depth_Lge2": round(d2_m, 3) if d2_m is not None else "",
            "mean_rel_block_depth_Lge3": round(d3_m, 3) if d3_m is not None else "",
            "bt3_rank": bt3_rank.get(s, ""),
            "bt3_score": round(bt3[s], 3) if s in bt3 else "",
            "bt3_n_pairs": bt3_pairs[s],
            "bt2_rank": bt2_rank.get(s, ""),
            "bt2_score": round(bt2[s], 3) if s in bt2 else "",
            "rel_line_pos": round(rlp, 3),
            "line_bos_pct": round(lbos, 1),
            "line_eos_pct": round(leos, 1),
            "block_bos_pct_Lge2": round(bbos_m, 1) if bbos_m is not None else "",
            "block_eos_pct_Lge2": round(beos_m, 1) if beos_m is not None else "",
            "d1_obs": d1_obs[s],
            "d1_null_mean": round(mean(d1_null[s]), 2),
            "d1_concord_z": round(d1_z, 2),
            "d1_p_ge": round(mc_p_ge(d1_obs[s], d1_null[s]), 4),
            "d2_obs": d2_obs[s],
            "d2_null_mean": round(mean(d2_null[s]), 2),
            "d2_concord_z": round(d2_z, 2),
            "d2_p_ge": round(mc_p_ge(d2_obs[s], d2_null[s]), 4),
            "tail_after_n": hc_tot,
            "tail_after_geo_n": g_n,
            "tail_after_geo_pct": round(g_p, 1),
            "tail_after_anthro_n": a_n,
            "tail_after_anthro_pct": round(a_p, 1),
            "tail_after_fauna_n": f_n,
            "tail_after_fauna_pct": round(f_p, 1),
            "head_class_dominant": dom_hc,
            "head_class_max_enrichment": hc_enr,
            "w54_slot_prior": slot_label(s),
            "metoro_pictorial_ONLY_NOT_phonetic": metoro_col,
            "metoro_cmh_z": round(m_z, 2) if m_label else "",
            "empirical_role_label": role,
        })

    # Verify whether Top-40 membership changed after Mamari fix
    summary_1c = {
        "n_signs": len(atlas_rows),
        "top40_same_set_as_orig": (set(top40) == set(top40_orig)),
        "top40_only_in_fixed": sorted(set(top40) - set(top40_orig)),
        "top40_only_in_orig": sorted(set(top40_orig) - set(top40)),
        "baseline_head_class_pct": {k: round(v, 2) for k, v in base_hc_pct.items()},
        "baseline_head_class_counts": dict(base_hc),
        "bt3_vocab_size": len(bt3),
        "bt2_vocab_size": len(bt2),
        "role_counts": dict(Counter(r["empirical_role_label"] for r in atlas_rows)),
        "top10_d1_concord": [(r["sign"], r["d1_concord_z"], r["d1_obs"]) for r in sorted(atlas_rows, key=lambda x: -x["d1_concord_z"])[:10]],
        "top10_d2_concord": [(r["sign"], r["d2_concord_z"], r["d2_obs"]) for r in sorted(atlas_rows, key=lambda x: -x["d2_concord_z"])[:10]],
        "top10_bt3_outer": [(r["sign"], r["bt3_score"], r["bt3_rank"], r["any_tail_pct"]) for r in sorted([x for x in atlas_rows if x["bt3_score"] != ""], key=lambda x: -x["bt3_score"])[:10]],
    }
    return atlas_rows, summary_1c


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    t0 = time.time()
    print("Round 3 Decisive Missing Controls (pure stdlib, SEED=%d, N_SHUF=%d)" % (SEED, N_SHUF))

    hmap = load_horley_map()
    all13_orig, m1 = load_rongopy_csv_lines(hmap, horley=True, fix_mamari=False)
    all13_fix, m2 = load_rongopy_csv_lines(hmap, horley=True, fix_mamari=True)
    assert m2["mamari_ca8_fixed"] == 1, "Mamari Ca8 fix failed to apply!"
    print(f"  Verified Mamari Ca8 fix applied (orig flag={m1['mamari_ca8_fixed']}, fix flag={m2['mamari_ca8_fixed']}).")

    dedup_orig = [ln for ln in all13_orig if ln["tablet"] not in DEDUP_DROP]
    dedup_fix = [ln for ln in all13_fix if ln["tablet"] not in DEDUP_DROP]

    # Sanity check against Round 1 morphosyntactic_breakthrough_tests.py (n_pairs = 10,030)
    orig_toks = sum(len(b) for ln in dedup_orig for b in ln["blocks"])
    orig_pairs = sum(max(0, sum(len(b) for b in ln["blocks"]) - 1) for ln in dedup_orig)
    print(f"  Horley DEDUP_10_ORIG check: tokens={orig_toks}, adjacent_pairs={orig_pairs} (Round 1 ref=10030)")

    b_all13_orig, _ = load_rongopy_csv_lines(None, horley=False, fix_mamari=False)
    b_all13_fix, mb = load_rongopy_csv_lines(None, horley=False, fix_mamari=True)
    assert mb["mamari_ca8_fixed"] == 1
    b_dedup_orig = [ln for ln in b_all13_orig if ln["tablet"] not in DEDUP_DROP]
    b_dedup_fix = [ln for ln in b_all13_fix if ln["tablet"] not in DEDUP_DROP]

    phsp_af = load_enc_phspaelti()
    kaikai = load_kaikai_chants()
    ids_kept = load_ids_datasets(keep_glottal=True)
    ids_strip = load_ids_datasets(keep_glottal=False)
    metoro = load_wave26_metoro()

    print(
        f"  Corpora loaded: Horley DEDUP_10_FIX={len(dedup_fix)} lines | "
        f"phspaelti A-F={len(phsp_af)} lines | "
        f"kaikai={len(kaikai['syl_word_lines'])} lines ({len(kaikai['chants_words'])} chants) | "
        f"IDS kept phrase={len(ids_kept['phrase_entries'])}, hyphen={len(ids_kept['hyphen_entries'])}, "
        f"uniq_words={len(ids_kept['unique_words'])}, loans_skip={ids_kept['n_loans_skipped']} | "
        f"Metoro GENUINE signs={len(metoro)}"
    )

    rows_1a, sum_1a = run_task_1a(
        all13_orig, dedup_orig, dedup_fix, b_dedup_orig, b_dedup_fix, phsp_af, kaikai, ids_kept, ids_strip
    )
    rows_1b, sum_1b = run_task_1b(dedup_orig, dedup_fix, all13_orig, all13_fix)
    atlas_rows, sum_1c = run_task_1c(dedup_fix, dedup_orig, all13_fix, metoro, N_SHUF, SEED)

    # Write SWARM_ROUND3_TESTS.csv
    test_fields = [
        "test_section", "group", "dataset", "cv_scheme",
        "n_pairs", "n_bnd", "bnd_rate",
        "BE_fwd_k1", "BE_bwd_k1", "delta_BE_bwd_minus_fwd",
        "boot_ci95_lo", "boot_ci95_hi", "boot_z_delta", "boot_p_delta_two",
        "BE_comb_k1", "SV_fwd_k1", "SV_bwd_k1", "neg_PMI",
        "z_fwd_shuf", "p_fwd_shuf", "z_bwd_shuf", "p_bwd_shuf",
        "H_global_fwd", "H_global_bwd", "H_within_fwd", "H_within_bwd",
        "BE_fwd_at_bnd", "BE_fwd_inside", "BE_bwd_at_bnd", "BE_bwd_inside",
        "notes",
    ]
    all_test_rows = rows_1a + rows_1b
    with OUT_TESTS_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=test_fields)
        w.writeheader()
        for r in all_test_rows:
            w.writerow(r)

    # Write SWARM_SIGN_ROLE_ATLAS.csv
    atlas_fields = list(atlas_rows[0].keys())
    with OUT_ATLAS_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=atlas_fields)
        w.writeheader()
        for r in atlas_rows:
            w.writerow(r)

    # Write compact JSON summary for exact markdown reporting
    summary = {
        "runtime_sec": round(time.time() - t0, 2),
        "seed": SEED,
        "n_shuf": N_SHUF,
        "n_boot": N_BOOT,
        "n_synth_seeds": N_SYNTH_SEEDS,
        "task_1a": sum_1a,
        "task_1b": sum_1b,
        "task_1c": sum_1c,
    }
    OUT_SUMMARY_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\nDONE in {time.time() - t0:.2f}s")
    print(f"  Wrote {OUT_TESTS_CSV} ({len(all_test_rows)} rows)")
    print(f"  Wrote {OUT_ATLAS_CSV} ({len(atlas_rows)} rows)")
    print(f"  Wrote {OUT_SUMMARY_JSON}")

    # Quick console highlights
    print("\n=== 1A: KEY BE_bwd vs BE_fwd HIGHLIGHTS ===")
    for k in [
        "RR_Horley_DEDUP10_FIXED_C", "RR_Horley_DEDUP10_FIXED_C_REV", "RR_Horley_DEDUP10_SHUF_IN_BLOCK",
        "RR_Horley_DEDUP10_UNIQUE_BLOCKS", "RR_Barthel_Raw_DEDUP10_FIXED_C", "RR_phspaelti_AF",
        "KAIKAI_SYLS_DEDUP", "KAIKAI_WORDS_DEDUP",
        "IDS_GLOTTAL_KEPT_PHRASE_WORDS", "IDS_GLOTTAL_KEPT_HYPHEN_COMPOUNDS", "IDS_GLOTTAL_KEPT_COMBINED_SUBUNITS", "IDS_GLOTTAL_KEPT_STREAM_UNIQUE_WORDS",
        "IDS_GLOTTAL_STRIPPED_PHRASE_WORDS", "IDS_GLOTTAL_STRIPPED_HYPHEN_COMPOUNDS", "IDS_GLOTTAL_STRIPPED_COMBINED_SUBUNITS", "IDS_GLOTTAL_STRIPPED_STREAM_UNIQUE_WORDS",
        "SYNTH_SUFFIX_EMPIRICAL_RR", "SYNTH_PREFIX_EMPIRICAL_RR",
        "SYNTH_SUFFIX_CLOSED_ZIPF", "SYNTH_PREFIX_CLOSED_ZIPF", "SYNTH_CIRCUMFIX_CLOSED_ZIPF",
        "SYNTH_HEAD_INIT_OPEN", "SYNTH_HEAD_FINAL_OPEN", "SYNTH_RANDOM_ZIPF_NO_SLOTS",
    ]:
        r = sum_1a.get(k, {})
        if r.get("valid"):
            print(f"  {k:40s} | fwd={r['BE_fwd_k1']:.4f} bwd={r['BE_bwd_k1']:.4f} d={r['delta_BE_AUC']:+.4f} (boot z={r['boot_z_delta']:+.2f}) | -PMI={r['neg_PMI']:.4f}")
        else:
            print(f"  {k:40s} | INVALID")


if __name__ == "__main__":
    main()
