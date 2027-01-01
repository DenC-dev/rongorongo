#!/usr/bin/env python3
"""
rapanui_oral_corpus_semantic_audit.py
-------------------------------------
Wave-3D Expanded Pre-1900 Rapa Nui Oral Corpus & Iconic Semantic Co-Occurrence Audit:
  Combines 3 primary Rapa Nui oral corpora:
    1. rapanui_chants.txt (4,951 words, kaikai & traditional chants)
    2. rochal/rongorongo recitations_tokens.txt (1,365 words)
    3. Thomson (1891) 5 chants (Apai, Atua Matariri, Eaha To Ran Ariki,
       Father Mourning, Ate-a-renga)
  Measures pairwise semantic-domain co-occurrence (window = +/-8 words) across
  8 iconic Rongorongo logogram candidates:
    700 -> ika (fish)
    71  -> honu (turtle)
    280 -> moko (lizard)
    40  -> mahina/marama (moon)
    600/400 -> manu (bird)
    200 -> tangata (person/man)
    63  -> toki (adze)
    730 -> pakia/tupa (seal/crab)
  Compares the 8x8 Rongorongo windowed co-occurrence PMI matrix (DEDUP_TABS)
  against the 8x8 Rapa Nui oral-corpus co-occurrence PMI matrix using a
  1,000x Mantel permutation test (shuffling node labels).

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/rapanui_oral_corpus_semantic_audit.py
"""
import collections
import json
import math
import os
import random
import re

from phonetic_complement_and_rebus_audit import (
    CEIPP_DIR,
    DEDUP_TABS,
    parse_ceipp_file_fixed,
)
DATA_DIR = os.path.dirname(CEIPP_DIR)

random.seed(42)

# 8 iconic Rongorongo sign classes paired with Rapa Nui semantic-domain lexemes
ICONIC_DOMAINS = [
    ("FISH",   {"700", "710"},             {"ika"}),
    ("TURTLE", {"71", "70"},               {"honu"}),
    ("LIZARD", {"280", "290"},             {"moko"}),
    ("MOON",   {"40", "41"},               {"mahina", "marama", "hina"}),
    ("BIRD",   {"600", "400", "430"},      {"manu", "kiakia", "kope", "tara"}),
    ("HUMAN",  {"200", "300"},             {"tangata", "tagata", "tama", "poki"}),
    ("ADZE",   {"63"},                     {"toki"}),
    ("SEAL",   {"730", "790"},             {"pakia", "tupa"}),
]


def load_expanded_rapanui_oral_tokens():
    """Load combined Rapa Nui oral tokens from 3 primary sources."""
    sources = {}
    p1 = os.path.join(DATA_DIR, "lab_unzipped", "rongorongo-lab-main", "data", "rapanui_chants.txt")
    if os.path.exists(p1):
        toks = re.findall(r"[a-zA-Z]+", open(p1, encoding="utf-8", errors="ignore").read().lower())
        sources["rapanui_chants"] = toks

    p2 = os.path.join(DATA_DIR, "rochal_unzipped", "rongorongo-main", "data", "rapanui", "recitations_tokens.txt")
    if os.path.exists(p2):
        toks = re.findall(r"[a-zA-Z]+", open(p2, encoding="utf-8", errors="ignore").read().lower())
        sources["rochal_recitations"] = toks

    # Thomson (1891) 5 Rapa Nui chants using clean Sacred-Texts body parser
    th_toks = []
    th_dir = os.path.join(DATA_DIR, "thomson_1891")
    en_stop = {"the", "and", "of", "to", "in", "was", "with", "from", "that", "which", "this", "for", "his", "her", "their", "they", "were", "have", "been", "not", "but", "into", "upon", "island", "easter", "tablet", "translation", "var", "function", "window", "document", "return", "true", "false", "null", "https", "http", "div", "span", "class", "style", "href", "src"}
    for fn in ("apai.html", "atua_matariri.html", "eaha_to_ran_ariki.html", "father_mourning.html", "ate_a_renga.html"):
        fp = os.path.join(th_dir, fn)
        if not os.path.exists(fp):
            continue
        raw = open(fp, encoding="utf-8", errors="ignore").read()
        raw = re.sub(r"<script[^>]*>.*?</script>", " ", raw, flags=re.S | re.I)
        raw = re.sub(r"<style[^>]*>.*?</style>", " ", raw, flags=re.S | re.I)
        m_main = re.search(r"<main[^>]*>(.*?)</main>", raw, flags=re.S | re.I)
        body = m_main.group(1) if m_main else raw
        for line in re.split(r"<br\s*/?>|</p>|</tr>|\n", body, flags=re.I):
            clean = re.sub(r"<[^>]+>", " ", line).strip()
            ws = re.findall(r"[a-zA-Z]+", clean.lower())
            if len(ws) >= 3:
                en_hits = sum(1 for w in ws if w in en_stop)
                # Rapa Nui open-syllable filter: high vowel ratio and no English consonant clusters
                rn_like = sum(1 for w in ws if re.fullmatch(r"[aeioupktmnghrv]+", w) and w[-1] in "aeiou")
                if en_hits == 0 and rn_like / len(ws) >= 0.65:
                    th_toks.extend(ws)
    sources["thomson_1891_chants"] = th_toks
    return sources


def compute_domain_cooc_matrix(token_streams, domain_sets, window=8):
    """Compute pairwise log-PMI matrix across domains within +/- window."""
    k = len(domain_sets)
    uni = [0] * k
    cooc = [[0] * k for _ in range(k)]
    tot_pos = 0

    for stream in token_streams:
        n = len(stream)
        tot_pos += n
        # map positions to domain indices
        pos_doms = []
        for tok in stream:
            ds = [idx for idx, dset in enumerate(domain_sets) if tok in dset]
            pos_doms.append(ds)
            for idx in ds:
                uni[idx] += 1
        for i in range(n):
            if not pos_doms[i]:
                continue
            hi = min(n, i + window + 1)
            for j in range(i + 1, hi):
                if not pos_doms[j]:
                    continue
                for di in pos_doms[i]:
                    for dj in pos_doms[j]:
                        if di != dj:
                            cooc[di][dj] += 1
                            cooc[dj][di] += 1

    # Smoothed PMI
    pmi = [[0.0] * k for _ in range(k)]
    for i in range(k):
        for j in range(k):
            if i == j:
                continue
            exp = (uni[i] * uni[j] * 2 * window) / max(1, tot_pos)
            pmi[i][j] = math.log2((cooc[i][j] + 0.5) / (exp + 0.5))
    return uni, cooc, pmi


def pearson(xs, ys):
    n = len(xs)
    if n < 2:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx > 0 and dy > 0 else 0.0


def mantel_test(m1, m2, n_perm=1000):
    k = len(m1)
    pairs = [(i, j) for i in range(k) for j in range(i + 1, k)]
    v1 = [m1[i][j] for i, j in pairs]
    v2 = [m2[i][j] for i, j in pairs]
    obs_r = pearson(v1, v2)

    idx = list(range(k))
    null_r = []
    for _ in range(n_perm):
        random.shuffle(idx)
        vp = [m2[idx[i]][idx[j]] for i, j in pairs]
        null_r.append(pearson(v1, vp))
    emp_p = (sum(1 for r in null_r if r >= obs_r) + 1) / (n_perm + 1)
    return round(obs_r, 4), round(sum(null_r) / n_perm, 4), round(emp_p, 4)


def main():
    oral_sources = load_expanded_rapanui_oral_tokens()
    oral_streams = list(oral_sources.values())
    total_oral_words = sum(len(s) for s in oral_streams)

    # Rongorongo DEDUP_TABS line atom streams
    rr_streams = []
    for tab in DEDUP_TABS:
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        for l in parse_ceipp_file_fixed(fp):
            atoms = [a for b in l["blocks"] for a in b.split(".") if a and a != "0"]
            if atoms:
                rr_streams.append(atoms)

    labels = [d[0] for d in ICONIC_DOMAINS]
    rr_sets = [d[1] for d in ICONIC_DOMAINS]
    rn_sets = [d[2] for d in ICONIC_DOMAINS]

    rr_uni, rr_cooc, rr_pmi = compute_domain_cooc_matrix(rr_streams, rr_sets, window=8)
    rn_uni, rn_cooc, rn_pmi = compute_domain_cooc_matrix(oral_streams, rn_sets, window=8)

    # Mantel correlation on active domains (those with >= 2 hits in oral corpus)
    active = [i for i in range(len(labels)) if rn_uni[i] >= 2 and rr_uni[i] >= 5]
    sub_rr = [[rr_pmi[i][j] for j in active] for i in active]
    sub_rn = [[rn_pmi[i][j] for j in active] for i in active]
    obs_r, null_r, emp_p = mantel_test(sub_rr, sub_rn, n_perm=1000)

    # Top co-occurring domain pairs in both corpora
    top_rr, top_rn = [], []
    for i in range(len(labels)):
        for j in range(i + 1, len(labels)):
            top_rr.append((round(rr_pmi[i][j], 3), rr_cooc[i][j], f"{labels[i]}-{labels[j]}"))
            top_rn.append((round(rn_pmi[i][j], 3), rn_cooc[i][j], f"{labels[i]}-{labels[j]}"))
    top_rr.sort(reverse=True)
    top_rn.sort(reverse=True)

    print("=== WAVE-3D: EXPANDED RAPA NUI ORAL CORPUS & SEMANTIC CO-OCCURRENCE AUDIT ===")
    print(f"Oral corpus breakdown: { {k: len(v) for k, v in oral_sources.items()} } | Total={total_oral_words} words")
    print("Domain counts (Rongorongo DEDUP vs Rapa Nui oral):")
    for i, lbl in enumerate(labels):
        print(f"  {lbl:8s}: RR={rr_uni[i]:4d} | Oral={rn_uni[i]:4d}")
    print(f"Mantel PMI correlation ({len(active)} active domains, 1,000x perm): r={obs_r} vs null={null_r} (emp_p={emp_p})")
    print(f"Top 5 Rongorongo iconic PMI pairs: {top_rr[:5]}")
    print(f"Top 5 Rapa Nui oral PMI pairs:     {top_rn[:5]}")

    os.makedirs("results", exist_ok=True)
    out = {
        "oral_corpus_word_counts": {k: len(v) for k, v in oral_sources.items()},
        "total_oral_words": total_oral_words,
        "domain_counts": {labels[i]: {"rr_dedup": rr_uni[i], "rapanui_oral": rn_uni[i]} for i in range(len(labels))},
        "active_domains": [labels[i] for i in active],
        "mantel_pmi_test": {"obs_r": obs_r, "null_mean_r": null_r, "emp_p": emp_p},
        "top_rr_pmi_pairs": top_rr[:10],
        "top_rn_pmi_pairs": top_rn[:10],
    }
    out_fp = "results/RAPANUI_ORAL_CORPUS_SEMANTIC_AUDIT.json"
    with open(out_fp, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved -> {out_fp}")


if __name__ == "__main__":
    main()
