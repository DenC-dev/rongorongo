#!/usr/bin/env python3
"""
abvd_and_barthel_audit.py — Glottal-stop-preserving ABVD East Polynesian
sister-language benchmark (13 Polynesian varieties from lexibank/abvd CLDF).
Zero external dependencies (pure Python stdlib).

Usage:
  python3 scripts/abvd_and_barthel_audit.py \
    --abvd /Users/denniscrowley/.gemini/antigravity/scratch/rr_external/lexibank_abvd \
    --out-csv data/SWARM_ABVD_AND_BARTHEL_AUDIT.csv
"""
from __future__ import annotations

import argparse
import csv
import math
import pathlib
import re
from collections import Counter, defaultdict
from typing import Dict, List, Set, Tuple

TARGET_LANGS = [
    ("264", "Rapanui"),
    ("239", "Mangareva"),
    ("38", "Marquesan"),
    ("654", "Marquesan_Nukuhiva"),
    ("246", "Tuamotu"),
    ("130", "Tahitian_18c"),
    ("481", "Tahitian_1773"),
    ("85", "Maori"),
    ("479", "Maori_1773"),
    ("52", "Hawaiian"),
    ("58", "Rarotongan"),
    ("1628", "Penrhyn"),
    ("1214", "Old_Rapa"),
    ("118", "Samoan"),
    ("136", "Tongan"),
]

GLOTTAL_CHARS = set("ʔ'ʻ’‘`")
VOWELS = set("aeiouāēīōū")


def norm_form(raw: str, keep_glottal: bool = True) -> str:
    s = raw.strip().lower()
    # strip parentheticals / leading hyphens / commas
    s = re.sub(r"\([^)]*\)", "", s)
    out = []
    for ch in s:
        if ch in GLOTTAL_CHARS:
            if keep_glottal:
                out.append("ʔ")
        elif ch in "ā":
            out.append("a")
        elif ch in "ē":
            out.append("e")
        elif ch in "ī":
            out.append("i")
        elif ch in "ō":
            out.append("o")
        elif ch in "ū":
            out.append("u")
        elif ch.isalpha() or ch in " -":
            out.append(ch)
    cleaned = "".join(out).replace("ng", "ŋ").replace("wh", "f")
    cleaned = re.sub(r"[^a-zʔŋ\s]", "", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def syllabify(text: str) -> List[str]:
    syls: List[str] = []
    for w in text.split():
        i = 0
        while i < len(w):
            ch = w[i]
            if ch in "aeiou":
                syls.append(ch)
                i += 1
            elif ch in "ʔŋptkmnlrsvhfw" and i + 1 < len(w) and w[i + 1] in "aeiou":
                syls.append(ch + w[i + 1])
                i += 2
            else:
                i += 1
    return syls


def entropy(cnt: Counter) -> float:
    n = sum(cnt.values())
    if not n:
        return 0.0
    return -sum((c / n) * math.log2(c / n) for c in cnt.values())


def jsd(p: Counter, q: Counter) -> float:
    keys = set(p) | set(q)
    np_, nq_ = sum(p.values()), sum(q.values())
    if not np_ or not nq_:
        return 1.0
    pm = {k: p[k] / np_ for k in keys}
    qm = {k: q[k] / nq_ for k in keys}
    mm = {k: 0.5 * (pm[k] + qm[k]) for k in keys}
    def kl(a, b):
        return sum(a[k] * math.log2(a[k] / b[k]) for k in keys if a[k] > 0)
    return 0.5 * kl(pm, mm) + 0.5 * kl(qm, mm)


def pearson(p: Counter, q: Counter) -> float:
    keys = list(set(p) | set(q))
    np_, nq_ = sum(p.values()), sum(q.values())
    if not np_ or not nq_ or len(keys) < 2:
        return 0.0
    xs = [p[k] / np_ for k in keys]
    ys = [q[k] / nq_ for k in keys]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx and dy else 0.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--abvd", type=pathlib.Path, required=True)
    ap.add_argument("--out-csv", type=pathlib.Path, required=True)
    args = ap.parse_args()

    cldf = args.abvd / "cldf"
    target_ids = {lid for lid, _ in TARGET_LANGS}
    name_of = dict(TARGET_LANGS)

    forms_kept: Dict[str, List[str]] = defaultdict(list)
    forms_strip: Dict[str, List[str]] = defaultdict(list)
    form_id_to_lang: Dict[str, str] = {}
    form_id_to_param: Dict[str, str] = {}

    with (cldf / "forms.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lid = r["Language_ID"]
            if lid not in target_ids:
                continue
            raw = r.get("Form") or r.get("Value") or ""
            fk = norm_form(raw, keep_glottal=True)
            fs = norm_form(raw, keep_glottal=False)
            if fk:
                forms_kept[lid].append(fk)
            if fs:
                forms_strip[lid].append(fs)
            form_id_to_lang[r["ID"]] = lid
            form_id_to_param[r["ID"]] = r["Parameter_ID"]

    # Cognate sets per (language, param)
    cogs_by_lang: Dict[str, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))
    with (cldf / "cognates.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            fid = r["Form_ID"]
            lid = form_id_to_lang.get(fid)
            if not lid:
                continue
            cid = r.get("Cognateset_ID", "")
            pid = form_id_to_param.get(fid, "")
            if cid and pid:
                cogs_by_lang[lid][pid].add(cid)

    # Syllable distributions
    syl_kept = {lid: Counter(s for fm in forms_kept[lid] for s in syllabify(fm)) for lid, _ in TARGET_LANGS}
    syl_strip = {lid: Counter(s for fm in forms_strip[lid] for s in syllabify(fm)) for lid, _ in TARGET_LANGS}

    rn_id = "264"
    rn_kept = syl_kept[rn_id]
    rn_strip = syl_strip[rn_id]
    rn_cogs = cogs_by_lang[rn_id]

    rows = []
    for lid, nm in TARGET_LANGS:
        ck = syl_kept[lid]
        cs = syl_strip[lid]
        nk = sum(ck.values())
        ns = sum(cs.values())
        v_onset_k = sum(v for k, v in ck.items() if len(k) == 1) / max(1, nk)
        v_onset_s = sum(v for k, v in cs.items() if len(k) == 1) / max(1, ns)
        g_rate = sum(v for k, v in ck.items() if k.startswith("ʔ")) / max(1, nk)
        # Shared cognate concepts with Rapanui
        shared_concepts = 0
        total_concepts = 0
        for pid, rset in rn_cogs.items():
            if pid in cogs_by_lang[lid]:
                total_concepts += 1
                if rset & cogs_by_lang[lid][pid]:
                    shared_concepts += 1
        cog_pct = round(100.0 * shared_concepts / max(1, total_concepts), 1)
        row = {
            "lang_id": lid,
            "language": nm,
            "n_forms": len(forms_kept[lid]),
            "n_syl_kept": nk,
            "types_kept": len(ck),
            "H1_kept": round(entropy(ck), 3),
            "glottal_syl_pct": round(100.0 * g_rate, 2),
            "bare_V_kept_pct": round(100.0 * v_onset_k, 1),
            "bare_V_strip_pct": round(100.0 * v_onset_s, 1),
            "r_vs_RN_kept": round(pearson(ck, rn_kept), 4),
            "jsd_vs_RN_kept": round(jsd(ck, rn_kept), 4),
            "r_vs_RN_strip": round(pearson(cs, rn_strip), 4),
            "jsd_vs_RN_strip": round(jsd(cs, rn_strip), 4),
            "cog_shared_with_RN": shared_concepts,
            "cog_compared": total_concepts,
            "cog_pct_RN": cog_pct,
            "top5_syl_kept": " ".join(f"{k}:{v}" for k, v in ck.most_common(5)),
        }
        rows.append(row)

    rows.sort(key=lambda r: (-r["cog_pct_RN"], r["jsd_vs_RN_kept"]))
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    with args.out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"{'Lang':20s} {'Forms':>5} {'ʔ%':>6} {'V%_k':>6} {'V%_s':>6} {'H1_k':>6} {'r_k':>7} {'JSD_k':>7} {'r_s':>7} {'Cog%':>6}  Top5(kept)")
    for r in rows:
        print(
            f"{r['language']:20s} {r['n_forms']:5d} {r['glottal_syl_pct']:6.2f} "
            f"{r['bare_V_kept_pct']:6.1f} {r['bare_V_strip_pct']:6.1f} {r['H1_kept']:6.3f} "
            f"{r['r_vs_RN_kept']:7.4f} {r['jsd_vs_RN_kept']:7.4f} {r['r_vs_RN_strip']:7.4f} "
            f"{r['cog_pct_RN']:6.1f}  {r['top5_syl_kept']}"
        )


if __name__ == "__main__":
    main()
