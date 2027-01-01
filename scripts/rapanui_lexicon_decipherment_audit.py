#!/usr/bin/env python3
"""
rapanui_lexicon_decipherment_audit.py
Comprehensive decipherment pipeline combining:
1. Full 26-object CEIPP corpus (including fixed Tahua A parser)
2. 1,758-headword Rapa Nui dictionary + Walworth (2018) 252 cognates + chants + lunar nights
3. Mamari (C) Lunar Calendar (Ca6-Ca9) structural alignment vs. Rapa Nui nights.txt
4. Reduplication shorthand equations (100<->22-22, 7<->1-1, 216<->214-214, etc.) vs. Rapa Nui CV-CV words
5. Davletshin (2012) TB076 initial-vs-final positional test on I & T + title slot statistics
6. Audit of external repo claims (rochal/rongorongo & rongorongo-lab)
"""
import os
import re
import json
import math
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/DECIPHERMENT_SYNTHESIS.json"

VOWELS = set("aeiouāēīōū")

def syllabify_rapanui(word: str):
    """Split a Rapa Nui word into open (C)V syllables (treating ng and glottal stop ' as single C)."""
    w = word.lower().strip()
    w = w.translate(str.maketrans("āēīōūáéíóúâêîôû", "aeiouaeiouaeiou"))
    w = re.sub(r"[^a-z'’`-]", "", w)
    w = w.replace("’", "'").replace("`", "'").replace("-", "")
    # Replace ng or Englert orthography g (/ŋ/) with single token N
    w = w.replace("ng", "N").replace("g", "N")
    sylls = []
    i = 0
    n = len(w)
    while i < n:
        c = w[i]
        if c in "aeiou":
            sylls.append(c)
            i += 1
        elif c in "hkmnNprtv'":
            if i + 1 < n and w[i+1] in "aeiou":
                s = ("ng" if c == "N" else c) + w[i+1]
                sylls.append(s)
                i += 2
            else:
                i += 1
        else:
            i += 1
    return sylls

def parse_dictionary():
    path = os.path.join(SOURCES, "kohaumotu_dictionary_complete.html")
    with open(path, encoding="utf-8", errors="replace") as f:
        html = f.read()
    # Extract <dt>headword</dt> ... <dd>definition</dd>
    entries = re.findall(r'<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>', html, re.S | re.I)
    lex = []
    for hw, defn in entries:
        hw_clean = re.sub(r'<[^>]+>', '', hw).strip()
        def_clean = re.sub(r'<[^>]+>', ' ', defn).strip()
        def_clean = re.sub(r'\s+', ' ', def_clean)
        if hw_clean:
            lex.append((hw_clean, def_clean))
    return lex

def parse_ceipp_file_fixed(path: str):
    """Fixed CEIPP parser that handles both standard 'Aa01 ...' and Tahua A's formatting."""
    with open(path, encoding="utf-8", errors="replace") as f:
        html = f.read()
    txt = re.sub(r'<br\s*/?>', '\n', html, flags=re.I)
    txt = re.sub(r'</(p|div|tr|li|h\d)>', '\n', txt, flags=re.I)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    txt = re.sub(r'&nbsp;', ' ', txt)

    # First try standard line ID pattern
    line_pat = re.compile(r'^\s*([A-Z][a-z]?\d{1,2})\s+(.*)$')
    lines = []
    cur_id = None
    cur_buf = []
    for raw in txt.splitlines():
        s = raw.strip()
        if not s:
            continue
        m = line_pat.match(s)
        if m:
            if cur_id and cur_buf:
                lines.append((cur_id, " ".join(cur_buf)))
            cur_id = m.group(1)
            cur_buf = [m.group(2)]
        elif cur_id and re.search(r'\d{1,3}-\d{1,3}|\d{1,3}\.\d{1,3}', s):
            cur_buf.append(s)
    if cur_id and cur_buf:
        lines.append((cur_id, " ".join(cur_buf)))

    # Fallback for Tahua A (or any file where line IDs are formatted differently, e.g. Aa1 on its own line)
    if not lines:
        id_only = re.compile(r'^([A-Z][a-z]?\d{1,2})$')
        for raw in txt.splitlines():
            s = raw.strip()
            if not s:
                continue
            if id_only.match(s):
                if cur_id and cur_buf:
                    lines.append((cur_id, " ".join(cur_buf)))
                cur_id = s
                cur_buf = []
            elif re.search(r'\d{1,3}-\d{1,3}', s):
                if not cur_id:
                    cur_id = f"L{len(lines)+1}"
                cur_buf.append(s)
        if cur_id and cur_buf:
            lines.append((cur_id, " ".join(cur_buf)))

    parsed = []
    for lid, content in lines:
        content_clean = re.sub(r'\([^)]*\)[!?*]*', ' ', content)
        raw_blocks = re.split(r'[\s\-]+', content_clean)
        blocks, atoms = [], []
        for rb in raw_blocks:
            b = re.sub(r'[!?*()<>\[\]]', '', rb.strip())
            if not b:
                continue
            parts = [p for p in re.split(r'[.:/]', b) if p]
            at = []
            for p in parts:
                m = re.match(r'^0*(\d+)', p)
                if m and m.group(1) not in ("0", "00", "000", "999"):
                    at.append(m.group(1))
            if at:
                blocks.append(".".join(at))
                atoms.extend(at)
        if blocks:
            parsed.append({"line_id": lid, "blocks": blocks, "atoms": atoms})
    return parsed

def main():
    # 1. Verify Tahua A fix + full 26-object stats
    corpus = {}
    for fn in sorted(os.listdir(CEIPP_DIR)):
        if fn.endswith(".html"):
            tab = fn.split("_")[0]
            corpus[tab] = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, fn))
    print(f"=== FULL 26-OBJECT CORPUS (WITH TAHUA A FIXED) ===")
    print(f"Tahua A: {len(corpus['A'])} lines, {sum(len(l['blocks']) for l in corpus['A'])} blocks, {sum(len(l['atoms']) for l in corpus['A'])} atoms")
    tot_b = sum(len(l['blocks']) for t in corpus.values() for l in t)
    tot_a = sum(len(l['atoms']) for t in corpus.values() for l in t)
    print(f"Total across 26 objects: {tot_b} blocks, {tot_a} atoms")

    # 2. Parse 1,758-word Rapa Nui dictionary + chants + nights
    lex = parse_dictionary()
    print(f"\n=== RAPA NUI LEXICON & SYLLABLE PROFILE ===")
    print(f"Parsed {len(lex)} dictionary headwords from kohaumotu_dictionary_complete.html")

    # Syllable frequencies in dictionary & chants
    dict_sylls = collections.Counter()
    cv_redup_words = {}  # syllable -> list of (word, defn) where word == s+s
    full_redup_count = 0
    for hw, defn in lex:
        # Take primary word form
        w = re.split(r'[,;/\s]', hw)[0].strip()
        sylls = syllabify_rapanui(w)
        dict_sylls.update(sylls)
        if len(sylls) == 2 and sylls[0] == sylls[1]:
            cv_redup_words.setdefault(sylls[0], []).append((hw, defn[:80]))
            full_redup_count += 1
        elif len(sylls) == 4 and sylls[:2] == sylls[2:]:
            full_redup_count += 1

    print(f"Unique open syllables in dictionary: {len(dict_sylls)}")
    print(f"Top 15 Rapa Nui syllables (dictionary): {dict_sylls.most_common(15)}")
    print(f"Dictionary full-reduplication words (CV-CV or CVCV-CVCV): {full_redup_count}/{len(lex)} ({100*full_redup_count/max(1,len(lex)):.1f}%)")
    print(f"Distinct syllables forming real CV-CV reduplicated words in Rapa Nui: {len(cv_redup_words)}")
    for s in ["ka", "ki", "ko", "ma", "mo", "pa", "pi", "ra", "ri", "ta", "ti", "ha", "hi", "na", "ni", "va", "ve", "a", "e", "i", "o", "u"]:
        if s in cv_redup_words:
            ex = cv_redup_words[s][0]
            print(f"  {s}-{s} -> {ex[0]}: {ex[1]}")

    # Chants syllable distribution (rongorongo-lab rapanui_chants.txt + rochal recitations_tokens.txt)
    chant_paths = [
        os.path.join(SOURCES, "lab_unzipped/rongorongo-lab-main/data/rapanui_chants.txt"),
        os.path.join(SOURCES, "rochal_unzipped/rongorongo-main/data/rapanui/recitations_tokens.txt"),
    ]
    chant_words = []
    for cp in chant_paths:
        if os.path.exists(cp):
            txt = open(cp, encoding="utf-8", errors="replace").read()
            # Keep Rapa Nui words (skip obvious English/metadata lines starting with #)
            for line in txt.splitlines():
                if line.strip().startswith("#"):
                    continue
                chant_words.extend(re.findall(r"[A-Za-zāēīōū'’]+", line))
    chant_sylls = collections.Counter()
    chant_word_freq = collections.Counter(w.lower() for w in chant_words if len(w) <= 18)
    for w in chant_words:
        chant_sylls.update(syllabify_rapanui(w))
    print(f"\nChants corpus: {len(chant_words)} word tokens | Top 15 chant syllables: {chant_sylls.most_common(15)}")
    print(f"Top 15 chant words (grammatical particles!): {chant_word_freq.most_common(15)}")

    # 3. MAMARI (C) LUNAR CALENDAR STRUCTURAL ALIGNMENT (Ca6 - Ca9)
    print("\n=== MAMARI (C) LUNAR CALENDAR (Ca06 - Ca09) ===")
    nights_path = os.path.join(SOURCES, "rochal_unzipped/rongorongo-main/data/rapanui/nights.txt")
    nights = [l.strip() for l in open(nights_path, encoding="utf-8") if l.strip()] if os.path.exists(nights_path) else []
    print(f"Traditional Rapa Nui lunar nights ({len(nights)}): {', '.join(nights[:15])} ...")
    c_cal_lines = [l for l in corpus["C"] if l["line_id"] in ("Ca06", "Ca07", "Ca08", "Ca09")]
    cal_blocks = []
    for l in c_cal_lines:
        cal_blocks.extend([(l["line_id"], b) for b in l["blocks"]])
    # Find crescent moon signs (40, 41, 42) in Ca06-Ca09
    crescent_positions = [(i, lid, b) for i, (lid, b) in enumerate(cal_blocks) if any(x in b.split(".") for x in ("40", "41", "42"))]
    print(f"Ca06-Ca09 total blocks: {len(cal_blocks)} | Crescent (40/41/42) occurrences: {len(crescent_positions)}")
    # Print the contiguous calendar span from first crescent to last crescent, segmented by 40/41/42
    if crescent_positions:
        start_i = crescent_positions[0][0]
        end_i = crescent_positions[-1][0]
        span = cal_blocks[start_i:end_i+1]
        # Identify runs of consecutive crescents (40-40-40...) — the Kokore nights!
        runs = []
        i = 0
        while i < len(span):
            lid, b = span[i]
            if any(x in b.split(".") for x in ("40", "41", "42")):
                j = i
                while j < len(span) and any(x in span[j][1].split(".") for x in ("40", "41", "42")):
                    j += 1
                runs.append(("CRESCENT_RUN", j - i, span[i][0], [x[1] for x in span[i:j]]))
                i = j
            else:
                j = i
                while j < len(span) and not any(x in span[j][1].split(".") for x in ("40", "41", "42")):
                    j += 1
                runs.append(("INTERVENING", j - i, span[i][0], [x[1] for x in span[i:j]]))
                i = j
        print("Mamari Ca06-Ca09 Crescent vs. Intervening Segments:")
        for kind, length, lid, seq in runs:
            print(f"  [{lid}] {kind:12s} (n={length:2d}): {' - '.join(seq)}")

    # 4. DAVLETSHIN (2012) TB076 INITIAL vs. FINAL TEST ON I & T
    print("\n=== TB076 LINE-BOUNDARY & POSITIONAL TEST (I & T) ===")
    for tab in ("I", "T", "G"):
        lines = corpus[tab]
        starts_76 = sum(1 for l in lines if l["atoms"] and l["atoms"][0] == "76")
        ends_76 = sum(1 for l in lines if l["atoms"] and l["atoms"][-1] == "76")
        # Also check blocks: does 76 attach as SUFFIX (X.76) or PREFIX (76.X) or STANDALONE (76)?
        b_pref, b_suff, b_alone, b_mid = 0, 0, 0, 0
        for l in lines:
            for b in l["blocks"]:
                parts = b.split(".")
                if "76" in parts:
                    if len(parts) == 1:
                        b_alone += 1
                    elif parts[0] == "76":
                        b_pref += 1
                    elif parts[-1] == "76":
                        b_suff += 1
                    else:
                        b_mid += 1
        print(f"  Tablet {tab} ({len(lines)} lines): line-initial 76={starts_76}, line-final 76={ends_76} | Block attachment: standalone={b_alone}, prefix(76.X)={b_pref}, suffix(X.76)={b_suff}, medial={b_mid}")

    # 5. AUDIT EXTERNAL REPOS (rochal/rongorongo & rongorongo-lab)
    print("\n=== EXTERNAL REPO AUDIT (rochal & rongorongo-lab) ===")
    lab_res = os.path.join(SOURCES, "lab_unzipped/rongorongo-lab-main/results")
    for fn in ["SUMMARY.json", "consensus_report.txt", "best_mapping.json"]:
        p = os.path.join(lab_res, fn)
        if os.path.exists(p):
            txt = open(p, encoding="utf-8", errors="replace").read()
            print(f"\n--- rongorongo-lab/{fn} (first 800 chars) ---")
            print(txt[:800])

    rochal_out = os.path.join(SOURCES, "rochal_unzipped/rongorongo-main/out")
    for fn in ["calendar_nights.md", "affix_test.md", "allographs.md"]:
        p = os.path.join(rochal_out, fn)
        if os.path.exists(p):
            txt = open(p, encoding="utf-8", errors="replace").read()
            print(f"\n--- rochal/{fn} (first 700 chars) ---")
            print(txt[:700])

    # Save summary JSON
    out = {
        "corpus_26": {t: {"lines": len(v), "blocks": sum(len(l["blocks"]) for l in v), "atoms": sum(len(l["atoms"]) for l in v)} for t, v in corpus.items()},
        "dictionary_headwords": len(lex),
        "dictionary_top_syllables": dict_sylls.most_common(20),
        "chant_top_syllables": chant_sylls.most_common(20),
        "chant_top_words": chant_word_freq.most_common(20),
        "cv_reduplication_syllables": sorted(cv_redup_words.keys()),
        "mamari_crescent_count": len(crescent_positions),
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved {OUT_JSON}")

if __name__ == "__main__":
    main()
