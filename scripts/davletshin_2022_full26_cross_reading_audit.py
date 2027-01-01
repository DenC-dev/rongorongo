#!/usr/bin/env python3
"""
davletshin_2022_full26_cross_reading_audit.py
---------------------------------------------
Wave-3B Full 26-Object CEIPP Out-of-Sample Cross-Reading Audit of
Davletshin (2022, Waka Kuaka / JPS 131(2):185-220):
  Confirmed syllabic readings (4 signs / 3 values):
    1 = ki, 380/381 = ka, 730/790 = pa
  Provisional syllabic readings:
    600/400 = ma?, 68 = ra?, 76 = ko?, 300 = hi?
  Confirmed logographic readings:
    63 = TOKI ('adze', complemented by 1=ki -> 63.1 / 63-1)
    11 = MEA ('red / abound', with 10 -> 11.10)
    71/280 = TURTLE (honu?)

Tests across ALL 26 CEIPP objects (DEDUP_TABS + full 26):
  1. Out-of-sample syllabic-bigram validity against the 1,758-headword Rapa Nui
     dictionary AND the 7,419-word combined Rapa Nui oral corpus (Thomson 1891 +
     rapanui_chants + rochal recitations), testing Forward vs. Backward bigram
     log-likelihood against 1,000x class-stratified syllable permutation nulls.
  2. Out-of-sample cross-reading test of 63+1 (TOKI-ki): does 63 take .1 or -1
     significantly above the 1,000x permutation null across DEDUP_TABS?
  3. Corpus-wide distribution of Davletshin's key cross-reading signatures
     outside Hv9 x Pv10: 730/790-1 (pa-ki), 730/790 x4 (papa-papa), 11.10 (MEA-'a),
     and 380/381-68-380/381-600 (ka-ra-ka-ma).

Note: Wieczorek (2025, JPS 134(3):343-392) is staged separately in
scripts/wieczorek_2025_benchmark.py pending author offprint receipt.

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/davletshin_2022_full26_cross_reading_audit.py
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

VOWELS = set("aeiou")

# Davletshin (2022, pp. 210-213) verified syllabic & logographic sets
DAV_CORE_SYLL = {"1": "ki", "380": "ka", "381": "ka", "730": "pa", "790": "pa"}
DAV_EXT_SYLL = {**DAV_CORE_SYLL, "600": "ma", "400": "ma", "68": "ra", "76": "ko", "300": "hi"}


def syllabify_rapanui(word: str):
    w = re.sub(r"[^a-z]", "", word.lower().replace("ng", "g"))
    if not w:
        return []
    out, i = [], 0
    while i < len(w):
        if w[i] in VOWELS:
            out.append(w[i])
            i += 1
        elif i + 1 < len(w) and w[i + 1] in VOWELS:
            out.append(w[i:i + 2])
            i += 2
        else:
            i += 1
    return out


def load_rapanui_syllable_bigrams():
    """Load combined Rapa Nui oral corpus (7,419 words) + dictionary (1,758 headwords)."""
    texts = []
    p1 = os.path.join(DATA_DIR, "lab_unzipped", "rongorongo-lab-main", "data", "rapanui_chants.txt")
    p2 = os.path.join(DATA_DIR, "rochal_unzipped", "rongorongo-main", "data", "rapanui", "recitations_tokens.txt")
    if os.path.exists(p1):
        texts.append(open(p1, encoding="utf-8", errors="ignore").read())
    if os.path.exists(p2):
        texts.append(open(p2, encoding="utf-8", errors="ignore").read())
    th_dir = os.path.join(DATA_DIR, "thomson_1891")
    for fn in ("apai.html", "atua_matariri.html", "eaha_to_ran_ariki.html", "father_mourning.html", "ate_a_renga.html"):
        fp = os.path.join(th_dir, fn)
        if os.path.exists(fp):
            raw = open(fp, encoding="utf-8", errors="ignore").read()
            # Keep italicized/Rapa Nui lines or strip HTML cleanly
            clean = re.sub(r"<[^>]+>", " ", raw)
            texts.append(clean)

    # Also load kohaumotu dictionary headwords
    dict_words = set()
    dp = os.path.join(DATA_DIR, "kohaumotu_dictionary_complete.html")
    if os.path.exists(dp):
        raw = open(dp, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r"<b>([A-Za-z'āēīōūĀĒĪŌŪ\-]+)</b>", raw, re.I):
            w = re.sub(r"[^a-z]", "", m.group(1).lower())
            if len(w) >= 2:
                dict_words.add(w)

    # Count intra-word syllable bigrams from chants/recitations
    bg_counts = collections.Counter()
    uni_counts = collections.Counter()
    vocab_words = set(dict_words)
    for txt in texts[:2]:  # clean pure Rapa Nui chants + recitations
        for w in re.findall(r"[a-zA-Z]+", txt.lower()):
            vocab_words.add(w)
            syls = syllabify_rapanui(w)
            for s in syls:
                uni_counts[s] += 1
            for a, b in zip(syls, syls[1:]):
                bg_counts[(a, b)] += 1

    # Also add dictionary headwords' intra-word bigrams
    for w in dict_words:
        syls = syllabify_rapanui(w)
        for s in syls:
            uni_counts[s] += 1
        for a, b in zip(syls, syls[1:]):
            bg_counts[(a, b)] += 1

    return bg_counts, uni_counts, vocab_words


def load_all_26_ceipp():
    all_tabs = {}
    for fn in sorted(os.listdir(CEIPP_DIR)):
        if not fn.endswith(".html"):
            continue
        tab = fn.split("_")[0]
        fp = os.path.join(CEIPP_DIR, fn)
        all_tabs[tab] = parse_ceipp_file_fixed(fp)
    return all_tabs


def test_bigram_direction_null(atom_pairs, mapping, bg_counts, uni_counts, n_perm=1000):
    """
    Compare Forward vs. Backward Rapa Nui bigram log-probability on mapped
    adjacent Rongorongo sign pairs, tested against 1,000x random syllable
    re-assignments drawn from top Rapa Nui CV syllables.
    """
    tot_bg = sum(bg_counts.values())
    vocab_syls = [s for s, c in uni_counts.most_common(45) if len(s) == 2]

    def score_map(mp):
        fwd, bwd, n_hit, lex_hit = 0.0, 0.0, 0, 0
        for a, b in atom_pairs:
            if a in mp and b in mp:
                sa, sb = mp[a], mp[b]
                pf = (bg_counts[(sa, sb)] + 0.5) / (tot_bg + 0.5 * 2025)
                pb = (bg_counts[(sb, sa)] + 0.5) / (tot_bg + 0.5 * 2025)
                fwd += math.log2(pf)
                bwd += math.log2(pb)
                n_hit += 1
                if bg_counts[(sa, sb)] > 0:
                    lex_hit += 1
        if n_hit == 0:
            return 0.0, 0.0, 0.0, 0, 0
        return fwd / n_hit, bwd / n_hit, (fwd - bwd) / n_hit, n_hit, lex_hit

    f_obs, b_obs, d_obs, n_hit, lex_hit = score_map(mapping)

    # Preserve equivalence classes when permuting syllable values
    val_groups = collections.defaultdict(list)
    for k, v in mapping.items():
        val_groups[v].append(k)
    groups = list(val_groups.values())

    null_fwd, null_diff = [], []
    for _ in range(n_perm):
        chosen = random.sample(vocab_syls, len(groups))
        pmap = {}
        for grp, syl in zip(groups, chosen):
            for k in grp:
                pmap[k] = syl
        nf, nb, nd, _, _ = score_map(pmap)
        null_fwd.append(nf)
        null_diff.append(nd)

    p_fwd = (sum(1 for x in null_fwd if x >= f_obs) + 1) / (n_perm + 1)
    p_diff = (sum(1 for x in null_diff if x >= d_obs) + 1) / (n_perm + 1)
    return {
        "n_mapped_pairs": n_hit,
        "lex_attested_pairs": lex_hit,
        "fwd_log2p": round(f_obs, 4),
        "bwd_log2p": round(b_obs, 4),
        "fwd_minus_bwd": round(d_obs, 4),
        "null_fwd_mean": round(sum(null_fwd) / n_perm, 4),
        "emp_p_fwd": round(p_fwd, 4),
        "emp_p_fwd_gt_bwd": round(p_diff, 4),
    }


def test_63_1_complement_null(all_tabs, n_perm=1000):
    """Test Davletshin's TOKI-ki (63.1 / 63-1) complementation across DEDUP_TABS."""
    intra_pairs = []
    adj_pairs = []
    for tab in DEDUP_TABS:
        for l in all_tabs.get(tab, []):
            blks = l["blocks"]
            for i, b in enumerate(blks):
                atoms = [a for a in b.split(".") if a and a != "0"]
                for x, y in zip(atoms, atoms[1:]):
                    intra_pairs.append((x, y))
                if i + 1 < len(blks):
                    nxt = [a for a in blks[i + 1].split(".") if a and a != "0"]
                    if atoms and nxt:
                        adj_pairs.append((atoms[-1], nxt[0]))

    obs_intra = sum(1 for x, y in intra_pairs if x == "63" and y == "1")
    obs_adj = sum(1 for x, y in adj_pairs if x == "63" and y == "1")
    obs_tot = obs_intra + obs_adj

    # 1,000x permutation null shuffling right-hand atoms
    all_p = intra_pairs + adj_pairs
    lefts = [x for x, _ in all_p]
    rights = [y for _, y in all_p]
    idx63 = [i for i, x in enumerate(lefts) if x == "63"]
    null_cnts = []
    for _ in range(n_perm):
        random.shuffle(rights)
        null_cnts.append(sum(1 for i in idx63 if rights[i] == "1"))

    mean_n = sum(null_cnts) / n_perm
    sd_n = math.sqrt(sum((x - mean_n) ** 2 for x in null_cnts) / n_perm)
    z = (obs_tot - mean_n) / sd_n if sd_n > 0 else 0.0
    emp_p = (sum(1 for x in null_cnts if x >= obs_tot) + 1) / (n_perm + 1)
    return {
        "total_63_left_contexts": len(idx63),
        "obs_63_dot_1": obs_intra,
        "obs_63_dash_1": obs_adj,
        "obs_total_63_1": obs_tot,
        "null_mean": round(mean_n, 2),
        "null_sd": round(sd_n, 2),
        "z_score": round(z, 2),
        "emp_p": round(emp_p, 4),
    }


def scan_davletshin_signatures(all_tabs):
    """Scan all 26 CEIPP objects for Davletshin's key cross-reading signatures."""
    hits = {
        "paki_730_or_790_followed_by_1": [],
        "papapapa_730_or_790_run3plus": [],
        "mea_a_11_10": [],
        "toki_ki_63_1": [],
    }
    for tab, lines in sorted(all_tabs.items()):
        for l in lines:
            lid = l["line_id"]
            atoms = [a for b in l["blocks"] for a in b.split(".") if a and a != "0"]
            for i in range(len(atoms)):
                if atoms[i] in ("730", "790") and i + 1 < len(atoms) and atoms[i + 1] == "1":
                    hits["paki_730_or_790_followed_by_1"].append(f"{tab}:{lid}@{i} ({atoms[i]}-1)")
                if atoms[i] == "11" and i + 1 < len(atoms) and atoms[i + 1] == "10":
                    hits["mea_a_11_10"].append(f"{tab}:{lid}@{i}")
                if atoms[i] == "63" and i + 1 < len(atoms) and atoms[i + 1] == "1":
                    hits["toki_ki_63_1"].append(f"{tab}:{lid}@{i}")
            # Runs of 730/790 >= 3
            run = 0
            for i, a in enumerate(atoms):
                if a in ("730", "790"):
                    run += 1
                    if run == 3:
                        hits["papapapa_730_or_790_run3plus"].append(f"{tab}:{lid}@{i-2} ({a}x3+)")
                else:
                    run = 0
    return {k: {"count": len(v), "examples": v[:20]} for k, v in hits.items()}


def main():
    bg_counts, uni_counts, vocab_words = load_rapanui_syllable_bigrams()
    all_tabs = load_all_26_ceipp()

    # Collect adjacent atom pairs across DEDUP_TABS (within-block + cross-block)
    dedup_pairs = []
    for tab in DEDUP_TABS:
        for l in all_tabs.get(tab, []):
            atoms = [a for b in l["blocks"] for a in b.split(".") if a and a != "0"]
            for x, y in zip(atoms, atoms[1:]):
                dedup_pairs.append((x, y))

    core_res = test_bigram_direction_null(dedup_pairs, DAV_CORE_SYLL, bg_counts, uni_counts, n_perm=1000)
    ext_res = test_bigram_direction_null(dedup_pairs, DAV_EXT_SYLL, bg_counts, uni_counts, n_perm=1000)
    toki_res = test_63_1_complement_null(all_tabs, n_perm=1000)
    sigs = scan_davletshin_signatures(all_tabs)

    print("=== WAVE-3B: DAVLETSHIN (2022) FULL 26-OBJECT CEIPP CROSS-READING AUDIT ===")
    print(f"Rapa Nui reference: {len(vocab_words)} unique words, {sum(bg_counts.values())} syllable bigrams")
    print(f"Core 3-value syllabic set (1=ki, 380/381=ka, 730/790=pa): {core_res}")
    print(f"Extended 7-value syllabic set (+600/400=ma, 68=ra, 76=ko, 300=hi): {ext_res}")
    print(f"TOKI-ki (63 + 1) complementation 1,000x null (DEDUP_TABS): {toki_res}")
    print("26-object signature counts:")
    for k, v in sigs.items():
        print(f"  {k:34s}: n={v['count']:3d} | sample={v['examples'][:5]}")

    os.makedirs("results", exist_ok=True)
    out = {
        "rapanui_ref_unique_words": len(vocab_words),
        "rapanui_ref_syllable_bigrams": sum(bg_counts.values()),
        "core_syllabic_test": core_res,
        "extended_syllabic_test": ext_res,
        "toki_ki_63_1_null_test": toki_res,
        "corpus_26_signatures": sigs,
    }
    out_fp = "results/DAVLETSHIN_2022_FULL26_CROSS_READING_AUDIT.json"
    with open(out_fp, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved -> {out_fp}")


if __name__ == "__main__":
    main()
