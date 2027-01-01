#!/usr/bin/env python3
"""Audit Mamari Ca06-Ca09 across ALL available transcriptions and reconcile
with the 48 East Polynesian lunar calendars (Valerio, Tamburini & Corazza 2026).

Pure Python stdlib (zero third-party dependencies).
Sources compared for Mamari Ca06-Ca09:
  1. phspaelti_C_xml        (/rr_external/phspaelti_RR-corpus/C.xml)
  2. kohaumotu_corpus_xml   (/rr_external/KubaFracek.../kohaumotu_corpus.xml)
  3. kubafracek_unified     (/rr_external/KubaFracek.../rongorongo_unified.json)
  4. rongorongo_top_json    (/rr_external/KubaFracek.../rongorongo_top_corpus.json)
  5. rongopy_C_csv          (/rongopy/ga_lstm/tablets/raw/C.csv)
  6. rochal_calendar_seq    (/rr_external/rochal_rongorongo/out/calendar_sequence.csv)

48-calendar dataset:
  /rr_external/Frostbyrne_rongorongo-tested/data/lunar_calendars.json
  (parsed from Valerio, Tamburini & Corazza 2026, PLOS ONE e0353287, Zenodo 20702913)

Outputs:
  data/SWARM_CALENDAR_AND_LITERATURE_AUDIT.csv
  data/SWARM_CALENDAR_AND_LITERATURE_AUDIT.json
"""

from __future__ import annotations

import csv
import difflib
import json
import os
import random
import re
import xml.etree.ElementTree as ET
from collections import Counter

BASE_DIR = "/Users/denniscrowley/.gemini/antigravity/scratch"
REPO_DIR = os.path.join(BASE_DIR, "rongorongo")
RONGOPY_C = os.path.join(BASE_DIR, "rongopy", "ga_lstm", "tablets", "raw", "C.csv")
PHSPAELTI_C = os.path.join(BASE_DIR, "rr_external", "phspaelti_RR-corpus", "C.xml")
KF_DIR = os.path.join(BASE_DIR, "rr_external", "KubaFracek_rongorongo-decipherment-lab")
KOHAUMOTU_ALL = os.path.join(KF_DIR, "data", "external", "rongorongo", "kohaumotu_corpus.xml")
KF_UNIFIED = os.path.join(KF_DIR, "data", "processed", "rongorongo_unified.json")
RT_JSON = os.path.join(KF_DIR, "data", "external", "rongorongo", "rongorongo_top_corpus.json")
ROCHAL_SEQ = os.path.join(BASE_DIR, "rr_external", "rochal_rongorongo", "out", "calendar_sequence.csv")
FB_CALS = os.path.join(BASE_DIR, "rr_external", "Frostbyrne_rongorongo-tested", "data", "lunar_calendars.json")

OUT_CSV = os.path.join(REPO_DIR, "data", "SWARM_CALENDAR_AND_LITERATURE_AUDIT.csv")
OUT_JSON = os.path.join(REPO_DIR, "data", "SWARM_CALENDAR_AND_LITERATURE_AUDIT.json")

TARGET_LINES = ["Ca06", "Ca07", "Ca08", "Ca09"]
SHORT_TO_CANON = {"Ca6": "Ca06", "Ca7": "Ca07", "Ca8": "Ca08", "Ca9": "Ca09"}

# Branch assignments directly from Valerio, Tamburini & Corazza (2026, PLOS ONE e0353287, Abstract & Fig 3B/4)
DISTAL_CULTURES = {"Rapanui", "Mangarevan", "Marquesan"}


def extract_base(tok: str) -> str:
    """Normalize a single atomic Barthel code to zero-padded 3-digit base number where numeric."""
    t = tok.strip()
    if t in ("_", "?", "", "*"):
        return t
    m = re.search(r"(\d+)", t)
    if m:
        return f"{int(m.group(1)):03d}"
    return t


def split_atomic_from_units(units: list[str]) -> list[str]:
    """Flatten compound units (split on '.' and ':') into atomic sign tokens."""
    out = []
    for u in units:
        for part in re.split(r"[.:]", u):
            if part:
                out.append(part)
    return out


def unit_base_sig(unit: str) -> str:
    parts = [extract_base(p) for p in re.split(r"[.:]", unit) if p]
    return ".".join(parts)


# ---------------------------------------------------------------------------
# 1. LOADERS FOR ALL 6 DIGITAL MAMARI SOURCES
# ---------------------------------------------------------------------------

def load_phspaelti_c() -> dict[str, dict]:
    tree = ET.parse(PHSPAELTI_C)
    root = tree.getroot()
    res = {}
    for ln in root.iter("line"):
        lid = ln.attrib.get("id", "")
        if lid not in TARGET_LINES:
            continue
        atoms = []
        links = []
        units = []
        cur = []
        for g in ln.findall("glyph"):
            code = (g.findtext("code") or "").strip()
            link = (g.findtext("link") or "").strip()
            gid = g.attrib.get("id", "")
            atoms.append({"id": gid, "raw": code, "base": extract_base(code), "link_after": link})
            cur.append(code)
            if link in ("-", "", "*"):
                units.append(".".join(cur))
                cur = []
            elif link in (".", ":"):
                # keep joining with actual link char by storing later
                pass
        # Rebuild units preserving exact '.' vs ':'
        units = []
        cur_str = ""
        for a in atoms:
            cur_str += a["raw"]
            if a["link_after"] in (".", ":"):
                cur_str += a["link_after"]
            else:
                units.append(cur_str)
                cur_str = ""
        if cur_str:
            units.append(cur_str)
        res[lid] = {"atoms": atoms, "units": units}
    return res


def load_kohaumotu_all() -> dict[str, dict]:
    tree = ET.parse(KOHAUMOTU_ALL)
    root = tree.getroot()
    res = {}
    for tab in root.findall("tablet"):
        tcode = (tab.findtext("tablet-code") or "").strip()
        if tcode != "C":
            continue
        for side in tab.findall("side"):
            scode = (side.findtext("side-code") or "").strip()
            if scode != "a":
                continue
            for ln in side.findall("line"):
                lcode = (ln.findtext("line-code") or "").strip()
                lid = f"C{scode}{int(lcode):02d}"
                if lid not in TARGET_LINES:
                    continue
                atoms = []
                units = []
                cur_str = ""
                for idx, g in enumerate(ln.findall("glyph"), 1):
                    ceipp_el = g.find("./code/ceipp")
                    raw = (ceipp_el.text or "").strip() if ceipp_el is not None else ""
                    gnum = (g.findtext("./loc/glyph-num") or "").strip()
                    if not raw and gnum in ("00", "99"):
                        # Image-strip boundary marker in kohaumotu_corpus.xml, not a carved glyph
                        continue
                    if not raw:
                        code_el = g.find("code")
                        raw = "".join(code_el.itertext()).strip() if code_el is not None else ""
                        if not raw:
                            raw = "_"
                    link_el = g.find("link")
                    link = (link_el.text or "").strip() if link_el is not None else "-"
                    parts = re.split(r"([.:])", raw)
                    toks = [p for p in parts if p not in (".", ":", "")]
                    seps = [p for p in parts if p in (".", ":")]
                    for i, tok in enumerate(toks):
                        sep = seps[i] if i < len(seps) else link
                        atoms.append({
                            "id": f"{lid}-{len(atoms)+1:03d}",
                            "raw": tok,
                            "base": extract_base(tok),
                            "link_after": sep,
                        })
                        cur_str += tok
                        if sep in (".", ":"):
                            cur_str += sep
                        else:
                            units.append(cur_str)
                            cur_str = ""
                if cur_str:
                    units.append(cur_str)
                res[lid] = {"atoms": atoms, "units": units}
    return res


def load_kf_unified() -> dict[str, dict]:
    data = json.load(open(KF_UNIFIED, encoding="utf-8"))
    res = {}
    for ln in data["C"]["lines"]:
        raw_lid = ln["line_id"]
        lid = SHORT_TO_CANON.get(raw_lid, raw_lid)
        if lid not in TARGET_LINES:
            continue
        units = list(ln["intact"])
        atoms = []
        idx = 0
        for u in units:
            parts = re.split(r"([.:])", u)
            toks = [p for p in parts if p not in (".", ":", "")]
            seps = [p for p in parts if p in (".", ":")]
            for i, tok in enumerate(toks):
                idx += 1
                sep = seps[i] if i < len(seps) else "-"
                atoms.append({"id": f"{lid}-{idx:03d}", "raw": tok, "base": extract_base(tok), "link_after": sep})
        res[lid] = {"atoms": atoms, "units": units}
    return res


def load_rongorongo_top() -> dict[str, dict]:
    data = json.load(open(RT_JSON, encoding="utf-8"))
    res = {}
    for t in data["tablets"]:
        if t.get("code") != "C":
            continue
        for ln in t["lines"]:
            if ln.get("side") != "a" or ln.get("line") not in (6, 7, 8, 9):
                continue
            lid = f"Ca{ln['line']:02d}"
            units = []
            atoms = []
            idx = 0
            for occ in ln["occurrences"]:
                if occ["type"] == "ligature":
                    raw_u = occ.get("ligature") or ".".join(occ.get("ligature_glyphs") or [])
                    toks = occ.get("ligature_glyphs") or raw_u.split(".")
                    units.append(raw_u)
                    for i, tok in enumerate(toks):
                        idx += 1
                        sep = "." if i < len(toks) - 1 else "-"
                        atoms.append({
                            "id": f"{lid}-{idx:03d}",
                            "raw": tok + ("?" if "uncertain" in (occ.get("modifiers") or []) else ""),
                            "base": extract_base(tok),
                            "link_after": sep,
                        })
                else:
                    tok = occ.get("rendering") or occ.get("glyph") or "_"
                    mods = occ.get("modifiers") or []
                    raw_tok = tok
                    if "uncertain" in mods and "?" not in raw_tok:
                        raw_tok += "?"
                    units.append(raw_tok)
                    idx += 1
                    atoms.append({
                        "id": f"{lid}-{idx:03d}",
                        "raw": raw_tok,
                        "base": extract_base(tok),
                        "link_after": "-",
                    })
            res[lid] = {"atoms": atoms, "units": units}
    return res


def load_rongopy_c() -> dict[str, dict]:
    res = {}
    with open(RONGOPY_C, encoding="utf-8") as f:
        for row in csv.reader(f):
            if not row:
                continue
            raw_lid = row[0].strip()
            lid = SHORT_TO_CANON.get(raw_lid, raw_lid)
            if lid not in TARGET_LINES:
                continue
            seq = row[1].strip().rstrip("*")
            units = [u for u in seq.split("-") if u]
            atoms = []
            idx = 0
            for u in units:
                parts = re.split(r"([.:])", u)
                toks = [p for p in parts if p not in (".", ":", "")]
                seps = [p for p in parts if p in (".", ":")]
                for i, tok in enumerate(toks):
                    idx += 1
                    sep = seps[i] if i < len(seps) else "-"
                    atoms.append({"id": f"{lid}-{idx:03d}", "raw": tok, "base": extract_base(tok), "link_after": sep})
            res[lid] = {"atoms": atoms, "units": units}
    return res


def load_rochal_seq() -> dict[str, dict]:
    by_line: dict[str, list[str]] = {lid: [] for lid in TARGET_LINES}
    with open(ROCHAL_SEQ, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            lid = row["line"].strip()
            if lid in by_line:
                by_line[lid].append(row["unit"].strip())
    res = {}
    for lid, units in by_line.items():
        atoms = []
        idx = 0
        for u in units:
            parts = re.split(r"([.:])", u)
            toks = [p for p in parts if p not in (".", ":", "")]
            seps = [p for p in parts if p in (".", ":")]
            for i, tok in enumerate(toks):
                idx += 1
                sep = seps[i] if i < len(seps) else "-"
                atoms.append({"id": f"{lid}-{idx:03d}", "raw": tok, "base": extract_base(tok), "link_after": sep})
        res[lid] = {"atoms": atoms, "units": units}
    return res


# ---------------------------------------------------------------------------
# 2. DIFFING & CALENDAR SEGMENTATION
# ---------------------------------------------------------------------------

def align_and_diff(ref_name: str, ref_atoms: list[dict], src_name: str, src_atoms: list[dict], lid: str) -> list[dict]:
    """Catalog EVERY atomic discrepancy (base-code, modifier, placeholder, ligature-boundary)."""
    diffs = []
    # Align on base code (treating '_' as placeholder)
    a_seq = [x["base"] for x in ref_atoms]
    b_seq = [x["base"] for x in src_atoms]
    sm = difflib.SequenceMatcher(None, a_seq, b_seq, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                ra = ref_atoms[i1 + k]
                sb = src_atoms[j1 + k]
                # modifier diff?
                r_norm = re.sub(r"^0+(?=\d)", "", ra["raw"])
                s_norm = re.sub(r"^0+(?=\d)", "", sb["raw"])
                if r_norm != s_norm:
                    diffs.append({
                        "line": lid,
                        "source": src_name,
                        "ref": ref_name,
                        "diff_type": "MODIFIER_OR_VARIANT",
                        "ref_pos": ra["id"],
                        "ref_raw": ra["raw"],
                        "src_raw": sb["raw"],
                        "ref_link": ra["link_after"],
                        "src_link": sb["link_after"],
                        "notes": f"Same base {ra['base']}; raw {ra['raw']} vs {sb['raw']}",
                    })
                # ligature boundary diff ('.' / ':' vs '-')
                r_bound = "JOIN" if ra["link_after"] in (".", ":") else "SEP"
                s_bound = "JOIN" if sb["link_after"] in (".", ":") else "SEP"
                if r_bound != s_bound:
                    next_r = ref_atoms[i1 + k + 1]["raw"] if (i1 + k + 1) < len(ref_atoms) else "EOL"
                    next_s = src_atoms[j1 + k + 1]["raw"] if (j1 + k + 1) < len(src_atoms) else "EOL"
                    diffs.append({
                        "line": lid,
                        "source": src_name,
                        "ref": ref_name,
                        "diff_type": "LIGATURE_BOUNDARY",
                        "ref_pos": ra["id"],
                        "ref_raw": f"{ra['raw']}{ra['link_after']}{next_r}",
                        "src_raw": f"{sb['raw']}{sb['link_after']}{next_s}",
                        "ref_link": ra["link_after"],
                        "src_link": sb["link_after"],
                        "notes": f"Boundary after {ra['raw']} differs ({ra['link_after'] or '-'} vs {sb['link_after'] or '-'})",
                    })
        else:
            ref_slice = [x["raw"] for x in ref_atoms[i1:i2]]
            src_slice = [x["raw"] for x in src_atoms[j1:j2]]
            ref_pos = ref_atoms[i1]["id"] if i1 < len(ref_atoms) else f"{lid}-END"
            if tag == "delete":
                dtype = "PLACEHOLDER_DROPPED" if all(x == "_" for x in ref_slice) else "MISSING_IN_SOURCE"
            elif tag == "insert":
                dtype = "PLACEHOLDER_ADDED" if all(x == "_" for x in src_slice) else "EXTRA_IN_SOURCE"
            else:
                dtype = "BASE_CODE_DIFF"
            diffs.append({
                "line": lid,
                "source": src_name,
                "ref": ref_name,
                "diff_type": dtype,
                "ref_pos": ref_pos,
                "ref_raw": " ".join(ref_slice) if ref_slice else "(none)",
                "src_raw": " ".join(src_slice) if src_slice else "(none)",
                "ref_link": "",
                "src_link": "",
                "notes": f"opcode={tag} ref[{i1}:{i2}] vs src[{j1}:{j2}]",
            })
    return diffs


def analyze_calendar_counts(src_name: str, lines_dict: dict[str, dict]) -> dict:
    """Detect marker groups I-VIII and compute Rule A / B / C night counts from raw units."""
    stream = []
    for lid in TARGET_LINES:
        for u in lines_dict[lid]["units"]:
            parts = [extract_base(p) for p in re.split(r"[.:]", u) if p]
            if all(p == "_" for p in parts):
                continue
            stream.append((lid, u, parts))

    # Locate marker group starts: units containing '390' or '315' preceded by '600'
    # In Mamari Ca06-09, each delimiter ends with '711' except Group II which ends after '041' (on Ca06).
    # More robustly: detect every unit whose bases contain '390' OR (for KF_UNIFIED's dropped 390) '600.041'.
    marker_spans = []
    i = 0
    while i < len(stream):
        lid, u, parts = stream[i]
        is_start = ("390" in parts and "041" in parts) or (parts == ["600", "041"])
        # Note: phspaelti has 390(.) 041(-) on Ca06/07/08, EXCEPT Group V which is 390(-) 600(-) 041(-)
        if not is_start and parts == ["390"] and i + 1 < len(stream):
            # Look ahead up to 2 units for 041
            p1 = stream[i + 1][2]
            if "041" in p1 or (i + 2 < len(stream) and "041" in stream[i + 2][2] and p1 == ["600"]):
                is_start = True
        if is_start:
            start = i
            j = i + 1
            # Advance to '711' or next crescent run (for Group II which lacks 711 in Barthel/CEIPP)
            found_711 = False
            while j < len(stream) and j - start < 9:
                pj = stream[j][2]
                if "711" in pj:
                    j += 1
                    found_711 = True
                    break
                # Stop if we hit a pure crescent '040' (like Group II -> Run 2)
                if "040" in pj:
                    break
                j += 1
            # Special case: Group V in phspaelti/RT where 600 is separated from 390/041
            marker_spans.append({
                "start": start,
                "end": j,
                "line": lid,
                "units": [x[1] for x in stream[start:j]],
                "found_711": found_711,
            })
            i = j
        else:
            i += 1

    # Compute runs between consecutive marker spans
    runs_a, runs_b, runs_c = [], [], []
    run_details = []
    for k in range(len(marker_spans) - 1):
        s_end = marker_spans[k]["end"]
        n_start = marker_spans[k + 1]["start"]
        mid = stream[s_end:n_start]
        cresc = sum(1 for _, _, p in mid if "040" in p)
        tot_units = len(mid)
        no600 = sum(1 for _, _, p in mid if p != ["600"])
        runs_a.append(cresc)
        runs_b.append(tot_units)
        runs_c.append(no600)
        run_details.append([x[1] for x in mid])

    # Trailing crescents after last marker group (before 520)
    last_end = marker_spans[-1]["end"] if marker_spans else 0
    post_cresc = 0
    for _, _, p in stream[last_end:]:
        if "040" in p:
            post_cresc += 1
        elif "520" in p:
            break

    return {
        "source": src_name,
        "n_units_excl_placeholder": len(stream),
        "n_markers": len(marker_spans),
        "marker_lines": [m["line"] for m in marker_spans],
        "marker_units": [" ".join(m["units"]) for m in marker_spans],
        "marker_has_711": [m["found_711"] for m in marker_spans],
        "runs_A_crescents": runs_a,
        "sum_A": sum(runs_a),
        "runs_B_all_units": runs_b,
        "sum_B": sum(runs_b),
        "runs_C_excl_600": runs_c,
        "sum_C": sum(runs_c),
        "post_last_crescents": post_cresc,
        "total_crescents_cal_plus_2": sum(runs_a) + post_cresc,
        "run_details": run_details,
    }


# ---------------------------------------------------------------------------
# 3. 48 EAST POLYNESIAN CALENDARS: ROCHAL RULE C KOKORE-FRAMING & FROSTBYRNE
# ---------------------------------------------------------------------------

NUM_WORDS = {
    "tahi", "rua", "toru", "faa", "fa", "rima", "ono", "fitu", "waru", "iwa", "hiwa",
    "ʔiwa", "ŋahuru", "tasi", "lua", "ha", "ʔono", "ʔiva", "iva", "hitu", "vau",
    "ʔiti", "iti", "nui", "mua", "roto", "muri", "pau", "tama", "tu", "tutahi",
    "turua", "tutoru", "tuwha", "turima", "whitu", "waru", "fakaoti",
}
ARTICLES = {"ko", "so", "a", "te", "o", "ʔo", "ho", "he", "e"}


def fb_root(code: str) -> str:
    toks = [t for t in code.split("_") if t.rstrip("0123456789") not in NUM_WORDS] or code.split("_")
    t = toks[0].split("/")[0]
    if "#" in t:
        first = t.split("#")[0]
        t = t if first in ARTICLES else first
    return t.rstrip("0123456789")


def fb_edges(codes: list[str]) -> tuple[set[int], list[tuple[str, int, int]]]:
    n = len(codes)
    roots = [fb_root(c) for c in codes]
    runs = []
    i = 0
    while i < n:
        j = i
        while j + 1 < n and roots[j + 1] == roots[i]:
            j += 1
        if j > i:
            runs.append((roots[i], i, j))
        i = j + 1
    E = set()
    for _, a, b in runs:
        E.add((a - 1) % n)
        E.add(b % n)
    return E, runs


def mamari_bounds(runs: list[int], n: int) -> set[int]:
    pos = -1
    out = []
    for L in runs:
        pos += L
        out.append(pos % n)
    return set(out)


def check_rochal_kokore_framing(codes: list[str], runs_rule_c: list[int]) -> dict:
    """Check whether Rule C [3,6,4,4,5,3,5] marker gaps frame ALL >=4-night series (like Kokore/Korekore/'Ole/Tamatea)."""
    n = len(codes)
    roots = [fb_root(c) for c in codes]
    # Also detect normalized 'kore' / 'ʔole' / 'tamatea' / 'ra' series
    series = []
    i = 0
    while i < n:
        j = i
        while j + 1 < n and roots[j + 1] == roots[i]:
            j += 1
        length = j - i + 1
        if length >= 4:
            series.append((roots[i], i + 1, j + 1, length))  # 1-indexed nights
        i = j + 1
    # Check if there is an offset o in 0..n-1 where every >=4-night series lies wholly inside ONE Rule C run
    # (i.e., NO interior gap of Rule C cuts inside a >=4-night series!)
    M_rel = mamari_bounds(runs_rule_c, n)
    # Interior gaps: exclude the wrap-around end of the last run (index pos after sum=30 -> n-1)
    good_offsets_all_ge4 = []
    good_offsets_strict_edges = []
    for o in range(n):
        cuts = {(b + o) % n for b in M_rel}
        # Does any cut split a >=4-night series (cut in [a, b-1] 0-indexed)?
        splits = False
        framed_both = True
        for _, a1, b1, _ in series:
            a0, b0 = a1 - 1, b1 - 1
            for g in range(a0, b0):
                if g in cuts:
                    splits = True
                    break
            if splits:
                break
            if not (((a0 - 1) % n) in cuts and (b0 % n) in cuts):
                framed_both = False
        if not splits:
            good_offsets_all_ge4.append(o)
            if framed_both:
                good_offsets_strict_edges.append(o)

    # Also check Valerio et al. (2026) Branch 1 vs Branch 2 diagnostic features
    raw_joined = " ".join(codes).lower()
    has_tamatea = "tamatea" in raw_joined
    raakau_count = sum(1 for c in codes if "raakau" in c.lower() or "laaʔau" in c.lower() or "rakau" in c.lower() or "ʔaakau" in c.lower())
    has_vari = "vari" in raw_joined

    # Check Frostbyrne boundary overlap score with Rule C
    E, _ = fb_edges(codes)
    fb_score = max(len({(b + o) % n for b in M_rel} & E) for o in range(n))

    return {
        "n_nights": n,
        "n_ge4_series": len(series),
        "ge4_series": "; ".join(f"{r}:{a}-{b}(L={L})" for r, a, b, L in series),
        "no_split_offsets": good_offsets_all_ge4,
        "strict_framed_offsets": good_offsets_strict_edges,
        "n_no_split_offsets": len(good_offsets_all_ge4),
        "n_strict_framed_offsets": len(good_offsets_strict_edges),
        "n_fb_edges": len(E),
        "fb_rule_c_score": fb_score,
        "has_tamatea": has_tamatea,
        "raakau_count": raakau_count,
        "has_vari": has_vari,
    }


def main():
    ph = load_phspaelti_c()
    koh = load_kohaumotu_all()
    kfu = load_kf_unified()
    rt = load_rongorongo_top()
    rpy = load_rongopy_c()
    roch = load_rochal_seq()

    sources = {
        "phspaelti_C_xml": ph,
        "kohaumotu_corpus_xml": koh,
        "kubafracek_unified": kfu,
        "rongorongo_top_json": rt,
        "rongopy_C_csv": rpy,
        "rochal_calendar_seq": roch,
    }

    csv_rows = []
    summary = {"line_counts": {}, "diffs": {}, "calendar_rules": {}, "calendars_48": {}}

    # 1. Line-level counts
    for lid in TARGET_LINES:
        summary["line_counts"][lid] = {}
        for sname, sdata in sources.items():
            atoms = sdata[lid]["atoms"]
            units = sdata[lid]["units"]
            n_no_ph = sum(1 for a in atoms if a["base"] != "_")
            n_040 = sum(1 for a in atoms if a["base"] == "040")
            summary["line_counts"][lid][sname] = {
                "n_atoms_raw": len(atoms),
                "n_atoms_no_ph": n_no_ph,
                "n_units": len(units),
                "n_040": n_040,
            }

    # 2. Full discrepancy catalog against phspaelti_C_xml
    all_diffs = []
    for sname in ["kohaumotu_corpus_xml", "kubafracek_unified", "rongorongo_top_json", "rongopy_C_csv", "rochal_calendar_seq"]:
        s_diffs = []
        for lid in TARGET_LINES:
            s_diffs.extend(align_and_diff("phspaelti_C_xml", ph[lid]["atoms"], sname, sources[sname][lid]["atoms"], lid))
        all_diffs.extend(s_diffs)
        by_type = Counter(d["diff_type"] for d in s_diffs)
        summary["diffs"][sname] = dict(by_type)
        for d in s_diffs:
            csv_rows.append({
                "section": "MAMARI_GLYPH_DIFF",
                "entity": d["line"],
                "source_or_list": d["source"],
                "metric_or_type": d["diff_type"],
                "value_1": d["ref_raw"],
                "value_2": d["src_raw"],
                "value_3": d["ref_pos"],
                "value_4": f"ref_link={d['ref_link']}|src_link={d['src_link']}",
                "notes": d["notes"],
            })

    # 3. Also direct Rongopy vs rongorongo.top check? We already capture both vs phspaelti.
    # Print concise summary of Rule A/B/C per source
    for sname, sdata in sources.items():
        cal = analyze_calendar_counts(sname, sdata)
        summary["calendar_rules"][sname] = cal
        csv_rows.append({
            "section": "MAMARI_CALENDAR_RULES",
            "entity": "Ca06-Ca09",
            "source_or_list": sname,
            "metric_or_type": "RULE_A_B_C",
            "value_1": f"A={cal['runs_A_crescents']} sum={cal['sum_A']} post={cal['post_last_crescents']} tot040={cal['total_crescents_cal_plus_2']}",
            "value_2": f"B={cal['runs_B_all_units']} sum={cal['sum_B']}",
            "value_3": f"C={cal['runs_C_excl_600']} sum={cal['sum_C']}",
            "value_4": f"markers={cal['n_markers']} lines={cal['marker_lines']}",
            "notes": f"n_units={cal['n_units_excl_placeholder']}",
        })
        for idx, (ml, mu, h711) in enumerate(zip(cal["marker_lines"], cal["marker_units"], cal["marker_has_711"]), 1):
            csv_rows.append({
                "section": "MAMARI_MARKER_GROUP",
                "entity": f"G{idx}",
                "source_or_list": sname,
                "metric_or_type": f"line={ml}",
                "value_1": mu,
                "value_2": f"has_711={h711}",
                "value_3": "",
                "value_4": "",
                "notes": "",
            })

    # 4. Reconcile 48 East Polynesian calendars (Valerio et al. 2026) with rochal Rule C & Frostbyrne
    cals = json.load(open(FB_CALS, encoding="utf-8"))
    runs_c = [3, 6, 4, 4, 5, 3, 5]
    rng = random.Random(20261231)

    cal_results = []
    ge4_total = 0
    ge4_no_split = 0
    ge4_strict_framed = 0
    distal_tamatea = 0
    proximal_tamatea = 0
    distal_raakau_1 = 0
    proximal_raakau_ge2 = 0
    distal_n = 0
    proximal_n = 0

    for c in cals:
        branch = "Branch1_Distal" if c["culture"] in DISTAL_CULTURES else "Branch2_Proximal"
        res = check_rochal_kokore_framing(c["normalized"], runs_c)
        res["label"] = c["label"]
        res["culture"] = c["culture"]
        res["branch"] = branch
        # Quick Monte Carlo p for strict framing (does random 7-cut placement avoid splitting all >=4 series?)
        n = res["n_nights"]
        if res["n_ge4_series"] > 0:
            ge4_total += 1
            if res["n_no_split_offsets"] > 0:
                ge4_no_split += 1
            if res["n_strict_framed_offsets"] > 0:
                ge4_strict_framed += 1
        if branch == "Branch1_Distal":
            distal_n += 1
            if res["has_tamatea"]:
                distal_tamatea += 1
            if res["raakau_count"] == 1:
                distal_raakau_1 += 1
        else:
            proximal_n += 1
            if res["has_tamatea"]:
                proximal_tamatea += 1
            if res["raakau_count"] >= 2:
                proximal_raakau_ge2 += 1

        cal_results.append(res)
        csv_rows.append({
            "section": "EP_48_CALENDARS",
            "entity": c["label"],
            "source_or_list": f"{c['culture']}|{branch}",
            "metric_or_type": f"n={res['n_nights']}|ge4={res['n_ge4_series']}",
            "value_1": f"no_split_offsets={res['no_split_offsets']}",
            "value_2": f"strict_framed_offsets={res['strict_framed_offsets']}",
            "value_3": f"fb_score={res['fb_rule_c_score']}/{res['n_fb_edges']}",
            "value_4": f"tamatea={res['has_tamatea']}|raakau={res['raakau_count']}|vari={res['has_vari']}",
            "notes": res["ge4_series"],
        })

    # Also test exact Rapa Nui strict Kokore-framing permutation p on RPN1, RPN2, RPN3, RPN4
    rpn_perm = {}
    for c in [x for x in cals if x["culture"] == "Rapanui"]:
        n = len(c["normalized"])
        # get exact kokore stretches
        roots = [fb_root(x) for x in c["normalized"]]
        ge4 = []
        i = 0
        while i < n:
            j = i
            while j + 1 < n and roots[j + 1] == roots[i]:
                j += 1
            if j - i + 1 >= 4:
                ge4.append((i, j))
            i = j + 1
        # Monte Carlo: random placement of 7 cuts (like Rule C's 7 run boundaries, 10000 draws)
        hits_no_split = 0
        hits_strict = 0
        N_MC = 10000
        for _ in range(N_MC):
            cuts = set(rng.sample(range(n), 7))
            ok_ns = True
            ok_st = True
            for a0, b0 in ge4:
                if any(g in cuts for g in range(a0, b0)):
                    ok_ns = False
                    ok_st = False
                    break
                if not (((a0 - 1) % n) in cuts and (b0 % n) in cuts):
                    ok_st = False
            if ok_ns:
                hits_no_split += 1
            if ok_st:
                hits_strict += 1
        rpn_perm[c["label"]] = {
            "n_nights": n,
            "ge4": ge4,
            "p_random_7cuts_no_split": round((hits_no_split + 1) / (N_MC + 1), 4),
            "p_random_7cuts_strict_framed": round((hits_strict + 1) / (N_MC + 1), 4),
        }

    # Verify all-48 Rule C non-split probability (for any offset vs fixed offset=1)
    ge4_list = [r for r in cal_results if r["n_ge4_series"] > 0]
    offset1_no_split = [r["label"] for r in ge4_list if 1 in r["no_split_offsets"]]
    any_offset_no_split = [r["label"] for r in ge4_list if r["n_no_split_offsets"] > 0]
    any_offset_no_split_fail = [r["label"] for r in ge4_list if r["n_no_split_offsets"] == 0]
    strict_framed_labels = [r["label"] for r in ge4_list if r["n_strict_framed_offsets"] > 0]

    # Also test specifically >=4-night runs matching rochal's README claim "14 of 17"
    # Note: let's check BOTH fb_root runs AND literal 'kore' runs AND rule C strict framing!
    kore_exact_stats = []
    for c in cals:
        n = len(c["normalized"])
        # Find stretches with length >= 4 containing 'kore' or 'ʔole' or 'tamatea' or 'maseʔa'
        roots = [fb_root(x) for x in c["normalized"]]
        ge4 = []
        i = 0
        while i < n:
            j = i
            while j + 1 < n and roots[j + 1] == roots[i]:
                j += 1
            if j - i + 1 >= 4 and ("kore" in roots[i] or "ʔole" in roots[i] or "ole" in roots[i]):
                ge4.append((roots[i], i, j, j - i + 1))
            i = j + 1
        if ge4:
            # Rule C run ranges at offset o=0..n-1: check if every ge4 is framed at BOTH ends by Rule C cuts
            M_rel = mamari_bounds(runs_c, n)
            hits_o_strict = []
            hits_o_contain = []
            for o in range(n):
                cuts = {(b + o) % n for b in M_rel}
                if all(not any(g in cuts for g in range(a0, b0)) for _, a0, b0, _ in ge4):
                    hits_o_contain.append(o)
                if all(((a0 - 1) % n) in cuts and (b0 % n) in cuts for _, a0, b0, _ in ge4):
                    hits_o_strict.append(o)
            kore_exact_stats.append({
                "label": c["label"],
                "culture": c["culture"],
                "n": n,
                "kore_ge4": [(r, a + 1, b + 1, L) for r, a, b, L in ge4],
                "contain_offsets": hits_o_contain,
                "strict_offsets": hits_o_strict,
            })

    summary["calendars_48"] = {
        "n_calendars": len(cal_results),
        "branch1_distal_n": distal_n,
        "branch1_tamatea": distal_tamatea,
        "branch1_raakau_1": distal_raakau_1,
        "branch2_proximal_n": proximal_n,
        "branch2_tamatea": proximal_tamatea,
        "branch2_raakau_ge2": proximal_raakau_ge2,
        "ge4_all_roots_n": ge4_total,
        "ge4_no_split_any_offset_n": ge4_no_split,
        "ge4_no_split_labels": any_offset_no_split,
        "ge4_no_split_fail_labels": any_offset_no_split_fail,
        "ge4_strict_framed_n": ge4_strict_framed,
        "ge4_strict_framed_labels": strict_framed_labels,
        "ge4_no_split_offset1_labels": offset1_no_split,
        "rpn_perm": rpn_perm,
        "kore_ole_ge4_n": len(kore_exact_stats),
        "kore_ole_contain_n": sum(1 for x in kore_exact_stats if x["contain_offsets"]),
        "kore_ole_strict_n": sum(1 for x in kore_exact_stats if x["strict_offsets"]),
        "kore_ole_details": kore_exact_stats,
    }

    # Check if there is a 17-calendar subset with >=4-night runs in Valerio's dataset:
    # Let's count >=4-night runs of >=2-series or exact `kore` runs of length >=4
    kore_2runs = [x for x in kore_exact_stats if len(x["kore_ge4"]) >= 2]
    summary["calendars_48"]["kore_ole_ge2_runs_n"] = len(kore_2runs)

    # 5. Also test the "contained inside a single Rule C run of length >= L" metric
    # (i.e. a 6-night and 5-night Kokore stretch fit inside Rule C's [6,5] or [3,6,4,4,5,3,5])
    # Check strictly by calendar where all >=4-night runs are framed by marker group cuts (exact or +-1)
    # Add 7-PDF literature metadata rows
    lit_rows = [
        ("LITERATURE_PDF", "Valerio_Tamburini_Corazza_2026", "PLOS ONE 21(7):e0353287", "TIER_A_OA_CCBY4",
         "18p, 58782 chars extracted", "DOI:10.1371/journal.pone.0353287", "48 calendars, avg delta=0.2544",
         "Zenodo 20702913", "Published July 29, 2026; Branch 1 Distal (RPN,MGV,MRQ) vs Branch 2 Proximal"),
        ("LITERATURE_PDF", "Horley_2011", "JSO 132:17-38", "TIER_A_OA",
         "23p, 73921 chars extracted", "DOI:10.4000/jso.6314", "30 nights, 8 delimiters I-VIII",
         "Mamari Ca6-Ca9 + panel 31-44", "41h IV/VI & abandoned bird 670 V are scribal insertions; v631By.78 edge glyph on Ca7"),
        ("LITERATURE_PDF", "Berthin_Schoch_2024", "GLA 12:597-632 (pub 2026)", "TIER_B_PEER_REV_CONF",
         "36p, 78386 chars extracted", "DOI:10.36824/2024-graf-bert", "17 tablets regression R=0.94 (n=5 14C)",
         "Note on Authorship: primarily GGB", "14C classical era ~1800-1860; D Podocarpus 1476 excluded; K outlier 1806 vs Verfallszeit"),
        ("LITERATURE_PDF", "Schoch_Melka_2019", "Asian African Studies 28(2):113-148", "TIER_B_PEER_REV_J",
         "41p, 102955 chars extracted", "Rangitoki bark-cloth (March 1869)", "15.5 x 4.5 cm, ~9-10 painted glyphs",
         "Private coll., no 14C/chem test", "50-95h-600-46.76-700-V76-7?-200-87/88?/127?; provenance via dealer/family oral tradition"),
        ("LITERATURE_PDF", "Schoch_Melka_2020", "Asian African Studies 29(1):26-41", "TIER_B_PEER_REV_J",
         "24p, 42499 chars extracted", "Rangitoki follow-up", "nib pen vs ball-point visual check",
         "No destructive ink/paper test", "Re-evaluates last glyph as V95x? and 7? as 26x?; German note reading revised to überreicht"),
        ("LITERATURE_PDF", "Melka_Schoch_2021", "Asian African Studies 30(1):137-172", "TIER_B_PEER_REV_J",
         "41p, 102435 chars extracted", "Lutz-Terasaki fragment Part I", "3.7 x 3.4 x 2.5 cm, 1 glyph",
         "No wood ID/14C, modern wood putty", "Unprovenanced prior to 1970s Basel fair; visual estimate mako'i; glyph ~664/674 (Gv4)"),
        ("LITERATURE_PDF", "Benseddik_2026", "OSF wdh5m (anonymous preprint)", "TIER_C_PREPRINT",
         "18p, 42206 chars extracted", "DOI:10.17605/OSF.IO/WDH5M", "Audits Kiley (2025) & Phaistos Disc",
         "Claude-drafted/coded (disclosed)", "Sound 6-step audit checklist; uses rongopy (11,739 tok, 13 tabs, NO K/P/Q dedup); 041 ranks 60th/568"),
    ]
    for row in lit_rows:
        csv_rows.append({
            "section": row[0],
            "entity": row[1],
            "source_or_list": row[2],
            "metric_or_type": row[3],
            "value_1": row[4],
            "value_2": row[5],
            "value_3": row[6],
            "value_4": row[7],
            "notes": row[8],
        })

    # Write CSV
    fieldnames = ["section", "entity", "source_or_list", "metric_or_type", "value_1", "value_2", "value_3", "value_4", "notes"]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(csv_rows)

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    # Console digest
    print(f"Wrote {len(csv_rows)} rows -> {OUT_CSV}")
    print("\n=== MAMARI Ca06-Ca09 COUNTS (atoms raw / no-placeholder / units / 040s) ===")
    for lid in TARGET_LINES:
        print(f"  {lid}:")
        for sname in sources:
            c = summary["line_counts"][lid][sname]
            print(f"    {sname:22s}: atoms={c['n_atoms_raw']:2d} (no_ph={c['n_atoms_no_ph']:2d}) units={c['n_units']:2d} 040={c['n_040']:2d}")

    print("\n=== DISCREPANCY COUNTS VS phspaelti_C_xml ===")
    for sname, counts in summary["diffs"].items():
        print(f"  {sname:22s}: {counts}")

    print("\n=== CALENDAR RULE COUNTS PER SOURCE ===")
    for sname in sources:
        c = summary["calendar_rules"][sname]
        print(f"  {sname:22s}: markers={c['n_markers']} A={c['runs_A_crescents']}({c['sum_A']}+{c['post_last_crescents']}) B={c['runs_B_all_units']}({c['sum_B']}) C={c['runs_C_excl_600']}({c['sum_C']})")

    print("\n=== 48 EAST POLYNESIAN CALENDARS RECONCILIATION ===")
    c48 = summary["calendars_48"]
    print(f"  Branch 1 Distal (n={c48['branch1_distal_n']}): tamatea={c48['branch1_tamatea']}, raakau==1={c48['branch1_raakau_1']}")
    print(f"  Branch 2 Proximal (n={c48['branch2_proximal_n']}): tamatea={c48['branch2_tamatea']}, raakau>=2={c48['branch2_raakau_ge2']}")
    print(f"  Any >=4-night run (all roots): {c48['ge4_all_roots_n']}/48; no-split any offset: {c48['ge4_no_split_any_offset_n']}; strict framed: {c48['ge4_strict_framed_n']}")
    print(f"  No-split fail labels: {c48['ge4_no_split_fail_labels']}")
    print(f"  Strict framed labels: {c48['ge4_strict_framed_labels']}")
    print(f"  No-split at offset=1: {len(offset1_no_split)} -> {offset1_no_split}")
    print(f"  kore/ole >=4-night calendars: {c48['kore_ole_ge4_n']}; contained={c48['kore_ole_contain_n']}; strict_framed={c48['kore_ole_strict_n']}; >=2 runs={c48['kore_ole_ge2_runs_n']}")
    print("  RPN Monte Carlo (10,000 random 7-cut draws):")
    for k, v in c48["rpn_perm"].items():
        print(f"    {k}: {v}")


if __name__ == "__main__":
    main()
