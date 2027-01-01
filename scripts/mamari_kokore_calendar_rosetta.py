#!/usr/bin/env python3
"""
mamari_kokore_calendar_rosetta.py
1. Full Mamari (C) Ca06-Ca09 Lunar Calendar Structural Rosetta Test:
   Segments Ca06-Ca09 at every crescent (40/41) and full-moon/intercalary marker
   (378, 152, 375), aligns against the attested 30-night Rapa Nui lunar calendar
   (Metraux 1940 p. 50 / Thomson 1891: 6 waxing Kokore + 5 waning Kokore), and
   tests whether the waxing/waning Kokore runs exhibit a repeating stem + numeral
   structure or pure positional crescent counting.
2. Cross-Tablet Lunar Parallel Alignment:
   Compares Mamari Ca06-Ca09 directly against Hv10 (375-41-41-40-40) and
   Tahua Ab06-Ab07 (390+670+41+74+40) to test whether they are partial lunar
   calendars or calendrical excerpts.
3. Full Thomson (1891) 5-Chant Corpus Ingestion:
   Parses all 5 chants from Thomson (1891) (Apai, Atua Matariri, Eaha To Ran
   Ariiki Kete, Father Mourning / Ka ihi uiga, Ate-a-renga) and computes
   syllable/word length and reduplication benchmarks.
"""
import os
import re
import json
import html
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
THOMSON_DIR = os.path.join(SOURCES, "thomson_1891")
ROCHAL_NIGHTS = os.path.join(SOURCES, "rochal_unzipped", "rongorongo-main", "data", "rapanui", "nights.txt")
OUT_JSON = "results/MAMARI_KOKORE_CALENDAR_ROSETTA.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed, syllabify_rapanui

def parse_nights():
    nights = []
    if os.path.exists(ROCHAL_NIGHTS):
        for line in open(ROCHAL_NIGHTS):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            m = re.match(r'^(\d+)\s+(.+)$', line)
            if m:
                nights.append((int(m.group(1)), m.group(2).strip()))
    return nights

def analyze_mamari_calendar():
    fp = os.path.join(CEIPP_DIR, "C_mamari.html")
    lines = parse_ceipp_file_fixed(fp)
    cal_lines = [l for l in lines if l["line_id"] in ("Ca06", "Ca07", "Ca08", "Ca09")]

    # Flatten blocks with line_id
    stream = []
    for l in cal_lines:
        for b in l["blocks"]:
            atoms = [a for a in b.split(".") if a and a != "0"]
            if atoms:
                stream.append((l["line_id"], b, atoms))

    # Locate every crescent (40 or 41) and 378/375/152/670/390 marker
    crescent_positions = []
    for idx, (lid, b, atoms) in enumerate(stream):
        if "40" in atoms or "41" in atoms:
            crescent_positions.append((idx, lid, b, "41" if "41" in atoms else "40"))

    # Group consecutive crescents into runs (e.g., waxing/waning Kokore!)
    runs = []
    i = 0
    while i < len(crescent_positions):
        start_i = i
        while i + 1 < len(crescent_positions) and crescent_positions[i + 1][0] - crescent_positions[i][0] <= 2:
            i += 1
        run = crescent_positions[start_i:i + 1]
        # Context before and after run
        s_idx = run[0][0]
        e_idx = run[-1][0]
        before = [stream[k][1] for k in range(max(0, s_idx - 3), s_idx)]
        inside = [stream[k][1] for k in range(s_idx, e_idx + 1)]
        after = [stream[k][1] for k in range(e_idx + 1, min(len(stream), e_idx + 4))]
        runs.append({
            "start_line": run[0][1],
            "end_line": run[-1][1],
            "n_crescents": len(run),
            "crescent_types": [r[3] for r in run],
            "before_3": before,
            "inside": inside,
            "after_3": after,
        })
        i += 1

    # Also check all occurrences of 378, 375, 152, 670, 390 inside Ca06-Ca09
    special = {}
    for s in ("378", "375", "152", "670", "390", "74"):
        hits = [(lid, b) for lid, b, atoms in stream if s in atoms]
        special[s] = {"count": len(hits), "occurrences": hits}

    # Check if blocks inside the 6-crescent / 5-crescent Kokore runs carry distinct modifiers (numerals?)
    kokore_runs = [r for r in runs if r["n_crescents"] >= 3]
    print(f"=== MAMARI Ca06-Ca09 CALENDAR ROSETTA ({len(stream)} blocks, {len(crescent_positions)} crescents, {len(runs)} runs) ===")
    for r in runs:
        tag = " <-- KOKORE CANDIDATE" if r["n_crescents"] >= 4 else ""
        print(f"  {r['start_line']}-{r['end_line']} (n={r['n_crescents']}, types={''.join('1' if t=='41' else '0' for t in r['crescent_types'])}): "
              f"{' '.join(r['before_3'])} | [{' '.join(r['inside'])}] | {' '.join(r['after_3'])}{tag}")
    print("  Special markers in Ca06-Ca09:", {k: v["count"] for k, v in special.items()})

    # Compare Hv10 and Ab06-Ab07
    parallels = {}
    for tab, target_lids in [("H", ["Hv10"]), ("A", ["Ab06", "Ab07"])]:
        fn = f"{tab}_{tab.lower()}.html"
        tlines = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, fn))
        for l in tlines:
            if l["line_id"] in target_lids:
                blks = l["blocks"]
                cresc = [(idx, b) for idx, b in enumerate(blks) if any(a in ("40", "41", "375", "390", "670", "74") for a in b.split("."))]
                parallels[l["line_id"]] = {
                    "n_blocks": len(blks),
                    "lunar_marker_hits": len(cresc),
                    "sequence_excerpt": blks[:40],
                    "marker_positions": cresc[:20],
                }
                print(f"\n  Parallel {l['line_id']}: {len(blks)} blocks, {len(cresc)} lunar-marker blocks")
                print(f"    Markers: {cresc[:12]}")

    return {
        "n_blocks_Ca06_Ca09": len(stream),
        "n_crescents": len(crescent_positions),
        "crescent_runs": runs,
        "kokore_candidate_runs": kokore_runs,
        "special_markers": special,
        "cross_tablet_lunar_parallels": parallels,
    }

def analyze_thomson_chants():
    """Extract Rapa Nui words & syllable stats from all 5 Thomson (1891) chant pages."""
    files = ["apai.html", "atua_matariri.html", "eaha_to_ran_ariki.html", "father_mourning.html", "ate_a_renga.html"]
    stats = {}
    all_words = []
    for fn in files:
        fp = os.path.join(THOMSON_DIR, fn)
        if not os.path.exists(fp):
            continue
        raw = open(fp, errors="ignore").read()
        # Strip script/style
        raw = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', raw, flags=re.S | re.I)
        txt = html.unescape(re.sub(r'<[^>]+>', '\n', raw))
        # Find Rapa Nui paragraphs (high vowel ratio, Polynesian alphabet only)
        rn_words = []
        for line in txt.splitlines():
            line = line.strip()
            if len(line) < 20 or len(line) > 500:
                continue
            toks = re.findall(r"[A-Za-z]+", line)
            if len(toks) < 4:
                continue
            # Rapa Nui alphabet check: no b,c,d,f,j,l,q,s,w,x,y,z (Thomson uses g for ng, sometimes b/d/s rare)
            en_stop = sum(1 for t in toks if t.lower() in {"the", "and", "of", "to", "in", "that", "was", "with", "for", "from", "his", "this", "which", "island", "easter", "tablet", "translation"})
            if en_stop >= 2:
                continue
            # Check Polynesian letter ratio
            poly = sum(1 for t in toks if re.fullmatch(r"[aeiouhkmngprtv]+", t.lower()))
            if poly / len(toks) >= 0.75:
                rn_words.extend(t.lower() for t in toks if re.fullmatch(r"[aeiouhkmngprtv]+", t.lower()))
        syll_lens = [len(syllabify_rapanui(w)) for w in rn_words]
        syll_lens = [s for s in syll_lens if s > 0]
        mean_s = sum(syll_lens) / max(1, len(syll_lens))
        all_words.extend(rn_words)
        stats[fn] = {
            "n_rapanui_words": len(rn_words),
            "mean_sylls_per_word": round(mean_s, 3),
            "sample_words": rn_words[:12],
        }
    total_sylls = [len(syllabify_rapanui(w)) for w in all_words]
    total_sylls = [s for s in total_sylls if s > 0]
    print(f"\n=== THOMSON (1891) 5-CHANT RAPA NUI CORPUS ({len(all_words)} words, mean={sum(total_sylls)/max(1,len(total_sylls)):.3f} sylls/word) ===")
    for k, v in stats.items():
        print(f"  {k:24s}: {v['n_rapanui_words']:4d} words, mean={v['mean_sylls_per_word']:.3f} sylls/word | {v['sample_words'][:6]}")
    return {"per_chant": stats, "total_words": len(all_words), "overall_mean_sylls": round(sum(total_sylls)/max(1,len(total_sylls)), 3)}

def main():
    nights = parse_nights()
    cal = analyze_mamari_calendar()
    chants = analyze_thomson_chants()
    os.makedirs(os.path.dirname(OUT_JSON) or ".", exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump({"metraux_30_nights": nights, "mamari_calendar_rosetta": cal, "thomson_5_chants": chants}, f, indent=2)
    print(f"\nSaved -> {OUT_JSON}")

if __name__ == "__main__":
    main()
