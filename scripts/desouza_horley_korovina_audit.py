#!/usr/bin/env python3
"""
desouza_horley_korovina_audit.py
--------------------------------
Reproducible, zero-dependency pure-stdlib audit of:
  1. Jonas de Souza (2025) santiago-staff-master.zip (Horley 2021 encoding of
     Santiago Staff I.csv, I_stanzas.txt, Gv_stanzas.txt, T_stanzas.txt, plus
     Rapa Nui male_names.txt and female_names.txt):
     - HEAD->SUFF and Slot 2->3 order compliance (tokens + unique types),
       stratified by graphic class (FIG->GEO, GEO->GEO, GEO->FIG, FIG->FIG),
       both WITH and WITHOUT the .76 triad marker.
     - Santiago Staff I.csv line-group check (Ia01-Ia06 vs. Ia07-Ia14).
     - Inverted Harris branching-entropy polarity (BE_fwd vs. BE_bwd) on I, Gv, T.
     - Position-1 .76 attachment, stanza length distribution, patronymic chaining
       (Slot 2/3 -> next stanza Slot 1 vs. 1,000x stanza-order permutation null),
       cross-tablet I/Gv/T stem overlap, and comparison against Rapa Nui names.
  2. Evgeniya Korovina (2026, LT4HALA @ LREC 2026, pp. 177-183):
     - Frequency-rank, graphic-class, and block-positional audit of her only
       two stabilized glyphs (200 -> a/i, 006 -> i/te) across Tablet A, Tablet B,
       and DEDUP_10 (raw Barthel vs. Horley-encoded).
     - Top-10 Horley signs on DEDUP_10 vs. top-10 Rapa Nui kaikai syllables
       (standalone / initial / medial / final positional profiles + L1/JSD).

Usage:
  python3 scripts/desouza_horley_korovina_audit.py \
      --santiago-zip path/to/santiago-staff-master.zip \
      --rongopy-zip path/to/rongopy_master.zip
"""
import argparse
import collections
import json
import math
import random
import re
import types
import zipfile

DEDUP_10 = ["A", "B", "C", "D", "E", "G", "H", "N", "R", "S"]
SLOT_MAP = {
    "6": 2, "10": 2, "61": 2, "62": 2,
    "3": 3, "76": 3, "5": 3, "74": 3, "711": 3, "8": 3, "52": 3, "63": 3, "37": 3, "77": 3,
}
SUFFIX_SET = set(SLOT_MAP.keys())
VOWELS = set("aeiou")


def clean_atom(tok: str) -> str:
    m = re.match(r"^0*(\d+)", tok.replace("!", "").replace("?", "").replace("*", "").strip())
    return m.group(1) if m else ""


def graphic_class(atom: str) -> str:
    if not atom.isdigit():
        return "UNK"
    n = int(atom)
    if n == 0:
        return "GAP"
    return "GEO" if n <= 99 else "FIG"


def load_horley_converter(santiago_zip: str):
    """Loads convert_to_horley directly from santiago-staff-master/src/horley_encoding.py."""
    with zipfile.ZipFile(santiago_zip) as zf:
        code = zf.read("santiago-staff-master/src/horley_encoding.py").decode("utf-8", "replace")
    mod = types.ModuleType("horley_encoding_mod")
    exec(compile(code, "horley_encoding.py", "exec"), mod.__dict__)
    return mod.convert_to_horley


def parse_blocks_raw(seq: str):
    blocks = []
    for blk in seq.strip().split("-"):
        blk = blk.replace("(", "").replace(")", "")
        if not blk or blk in ("999", "999t"):
            continue
        atoms = [clean_atom(a) for a in re.split(r"[.:]+", blk) if clean_atom(a)]
        atoms = [a for a in atoms if a != "0" and a != "999"]
        if atoms:
            blocks.append(atoms)
    return blocks


def parse_blocks_horley(seq: str, convert_fn):
    """Applies de Souza's cleaning + Horley encoding, returning list of atom lists per block."""
    s = seq.strip()
    for old, new in (
        ("(", ""), (")", ""), ("128", "001V.076"),
        ("-999", ""), (".076.", ".076-"), ("-022h-", "-"), ("-021h-", "-"),
    ):
        s = s.replace(old, new)
    blocks = []
    for blk in s.split("-"):
        blk = blk.strip()
        if not blk or blk.startswith("999"):
            continue
        h = convert_fn(blk)
        atoms = [clean_atom(a) for a in re.split(r"[.:]+", h) if clean_atom(a)]
        atoms = [a for a in atoms if a != "0" and a != "999"]
        if atoms:
            blocks.append(atoms)
    return blocks


def evaluate_head_suff(blocks_list, exclude_76: bool = False):
    """Evaluates HEAD->SUFF and Slot 2->3 order on compound blocks (tokens + unique types)."""
    def run_on(blocks_iter):
        hs_ok = hs_tot = 0
        s23_ok = s23_tot = 0
        by_class = collections.defaultdict(lambda: [0, 0])
        for blk in blocks_iter:
            atoms = [a for a in blk if not (exclude_76 and a == "76")]
            if len(atoms) < 2:
                continue
            for i in range(len(atoms) - 1):
                a, b = atoms[i], atoms[i + 1]
                a_s, b_s = a in SUFFIX_SET, b in SUFFIX_SET
                if a_s != b_s:
                    ok = 1 if (not a_s and b_s) else 0
                    hs_tot += 1
                    hs_ok += ok
                    cls_pair = f"{graphic_class(a)}->{graphic_class(b)}"
                    by_class[cls_pair][0] += ok
                    by_class[cls_pair][1] += 1
                elif a_s and b_s and SLOT_MAP[a] != SLOT_MAP[b]:
                    ok = 1 if SLOT_MAP[a] < SLOT_MAP[b] else 0
                    s23_tot += 1
                    s23_ok += ok
        return {
            "hs_ok": hs_ok, "hs_tot": hs_tot,
            "hs_pct": round(100.0 * hs_ok / hs_tot, 1) if hs_tot else None,
            "s23_ok": s23_ok, "s23_tot": s23_tot,
            "s23_pct": round(100.0 * s23_ok / s23_tot, 1) if s23_tot else None,
            "by_class": {
                k: {
                    "ok": v[0], "tot": v[1],
                    "pct": round(100.0 * v[0] / v[1], 1) if v[1] else None,
                }
                for k, v in sorted(by_class.items())
            },
        }

    unique_blocks = sorted(set(tuple(b) for b in blocks_list))
    return {
        "tokens": run_on(blocks_list),
        "unique_types": run_on(unique_blocks),
    }


def branching_polarity(blocks_list, class_filter=None, exclude_76: bool = False):
    """Normalized forward/backward branching entropy over within-block atom bigrams."""
    fwd = collections.defaultdict(collections.Counter)
    bwd = collections.defaultdict(collections.Counter)
    n_pairs = 0
    for blk in blocks_list:
        atoms = [a for a in blk if not (exclude_76 and a == "76")]
        for i in range(len(atoms) - 1):
            a, b = atoms[i], atoms[i + 1]
            if class_filter and f"{graphic_class(a)}->{graphic_class(b)}" != class_filter:
                continue
            fwd[a][b] += 1
            bwd[b][a] += 1
            n_pairs += 1
    if n_pairs == 0:
        return {"n_pairs": 0, "BE_fwd": None, "BE_bwd": None, "delta": None}

    def weighted_norm_entropy(mapping):
        num = 0.0
        den = 0
        for _, ctr in mapping.items():
            tot = sum(ctr.values())
            if tot < 2:
                continue
            h = -sum((c / tot) * math.log2(c / tot) for c in ctr.values())
            h_max = math.log2(tot)
            num += tot * (h / h_max if h_max > 0 else 0.0)
            den += tot
        return num / den if den else 0.0

    be_fwd = weighted_norm_entropy(fwd)
    be_bwd = weighted_norm_entropy(bwd)
    return {
        "n_pairs": n_pairs,
        "BE_fwd": round(be_fwd, 4),
        "BE_bwd": round(be_bwd, 4),
        "delta": round(be_bwd - be_fwd, 4),
    }


def syllabify_rapanui(word: str):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return []
    syls = []
    i = 0
    while i < len(w):
        if w[i] in VOWELS:
            syls.append(w[i])
            i += 1
        else:
            if i + 1 < len(w) and w[i] == "n" and w[i + 1] == "g":
                onset = "ng"
                i += 2
            else:
                onset = w[i]
                i += 1
            if i < len(w) and w[i] in VOWELS:
                syls.append(onset + w[i])
                i += 1
            else:
                syls.append(onset)
    return syls


def jsd_4bin(p, q):
    """Jensen-Shannon divergence (bits) between two 4-bin probability dicts."""
    keys = ("standalone", "initial", "medial", "final")
    m = {k: 0.5 * (p[k] + q[k]) for k in keys}
    def kl(a, b):
        return sum(a[k] * math.log2(a[k] / b[k]) for k in keys if a[k] > 0 and b[k] > 0)
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def audit_stanzas(lines, convert_fn, seed: int = 42, n_perm: int = 1000):
    stanza_lens = collections.Counter()
    pos1_76 = 0
    pre76_classes = collections.Counter()
    slot_vocab = [collections.Counter() for _ in range(4)]
    all_blocks_horley = []
    stanza_stems = []  # list of [stem1, stem2, stem3, ...]

    for line in lines:
        if not line.strip():
            continue
        blks_h = parse_blocks_horley(line, convert_fn)
        all_blocks_horley.extend(blks_h)
        if not blks_h:
            continue
        stanza_lens[len(blks_h)] += 1
        if "76" in blks_h[0]:
            pos1_76 += 1
            idx = blks_h[0].index("76")
            if idx > 0:
                pre76_classes[graphic_class(blks_h[0][idx - 1])] += 1
            else:
                pre76_classes["NONE_INIT"] += 1
        stems = []
        for s_idx, blk in enumerate(blks_h):
            stem = ".".join(a for a in blk if not (s_idx == 0 and a == "76"))
            stems.append(stem)
            if s_idx < 4 and stem:
                slot_vocab[s_idx][stem] += 1
        stanza_stems.append(stems)

    # Patronymic chaining test: does Slot 1(i) match Slot 1(i+1), Slot 2(i) -> Slot 1(i+1),
    # or Slot 3(i) -> Slot 1(i+1) more often than 1,000 random stanza permutations?
    def chain_counts(seq_list):
        s1_s1 = s2_s1 = s3_s1 = s23_s1 = 0
        s1_next23 = 0
        for i in range(len(seq_list) - 1):
            cur, nxt = seq_list[i], seq_list[i + 1]
            c1 = cur[0] if len(cur) > 0 else ""
            c2 = cur[1] if len(cur) > 1 else ""
            c3 = cur[2] if len(cur) > 2 else ""
            n1 = nxt[0] if len(nxt) > 0 else ""
            n2 = nxt[1] if len(nxt) > 1 else ""
            n3 = nxt[2] if len(nxt) > 2 else ""
            if n1:
                if c1 and c1 == n1:
                    s1_s1 += 1
                if c2 and c2 == n1:
                    s2_s1 += 1
                if c3 and c3 == n1:
                    s3_s1 += 1
                if (c2 and c2 == n1) or (c3 and c3 == n1):
                    s23_s1 += 1
            if c1 and ((n2 and c1 == n2) or (n3 and c1 == n3)):
                s1_next23 += 1
        return s1_s1, s2_s1, s3_s1, s23_s1, s1_next23

    obs = chain_counts(stanza_stems)
    rng = random.Random(seed)
    perm_idx = list(range(len(stanza_stems)))
    ge = [0] * 5
    null_sum = [0.0] * 5
    for _ in range(n_perm):
        rng.shuffle(perm_idx)
        shuf = [stanza_stems[j] for j in perm_idx]
        c = chain_counts(shuf)
        for k in range(5):
            null_sum[k] += c[k]
            if c[k] >= obs[k]:
                ge[k] += 1

    labels = ("s1_to_next_s1", "s2_to_next_s1", "s3_to_next_s1", "s2or3_to_next_s1", "s1_to_next_s2or3")
    chaining = {
        labels[k]: {
            "obs": obs[k],
            "null_mean": round(null_sum[k] / n_perm, 2),
            "emp_p": round((ge[k] + 1) / (n_perm + 1), 4),
        }
        for k in range(5)
    }

    n_stanzas = sum(stanza_lens.values())
    return {
        "n_stanzas": n_stanzas,
        "pos1_76_count": pos1_76,
        "pos1_76_pct": round(100.0 * pos1_76 / n_stanzas, 1) if n_stanzas else 0.0,
        "pre76_classes": dict(pre76_classes),
        "stanza_lengths": dict(sorted(stanza_lens.items())),
        "patronymic_chaining": chaining,
        "slot_vocab_sets": {
            f"slot{i+1}": sorted(c.keys()) for i, c in enumerate(slot_vocab[:3])
        },
        "slot_ttr": [
            {
                "slot": i + 1,
                "tokens": sum(c.values()),
                "types": len(c),
                "ttr": round(len(c) / sum(c.values()), 3) if sum(c.values()) else 0.0,
                "top5": c.most_common(5),
            }
            for i, c in enumerate(slot_vocab[:3])
        ],
        "head_suff_horley_with_76": evaluate_head_suff(all_blocks_horley, exclude_76=False),
        "head_suff_horley_no_76": evaluate_head_suff(all_blocks_horley, exclude_76=True),
        "polarity_horley_all": branching_polarity(all_blocks_horley, None, exclude_76=False),
        "polarity_horley_geo_geo_no_76": branching_polarity(all_blocks_horley, "GEO->GEO", exclude_76=True),
        "polarity_horley_fig_geo_no_76": branching_polarity(all_blocks_horley, "FIG->GEO", exclude_76=True),
    }


def audit_names(lines):
    word_lens = collections.Counter()
    vocab = collections.Counter()
    n_names = 0
    for line in lines:
        s = re.sub(r"\([^)]*\)", "", line.lower()).strip()
        words = [w.strip("'") for w in re.split(r"\s+", s) if w.strip("'")]
        if not words:
            continue
        n_names += 1
        word_lens[len(words)] += 1
        for w in words:
            vocab[w] += 1
    return {
        "n_names": n_names,
        "word_count_dist": dict(sorted(word_lens.items())),
        "total_word_tokens": sum(vocab.values()),
        "unique_word_types": len(vocab),
        "ttr": round(len(vocab) / sum(vocab.values()), 3) if vocab else 0.0,
        "top10_words": vocab.most_common(10),
    }


def audit_korovina_glyphs(rongopy_zip: str, convert_fn):
    """
    Audits Korovina (2026)'s two stabilized glyphs (200 -> a/i, 006 -> i/te)
    plus the top-10 Horley signs on DEDUP_10 vs. top-10 Rapa Nui kaikai syllables.
    """
    results = {}
    with zipfile.ZipFile(rongopy_zip) as zf:
        raw_tablets = {}
        for tid in DEDUP_10:
            raw_tablets[tid] = zf.read(f"rongopy-master/ga_lstm/tablets/raw/{tid}.csv").decode("utf-8", "replace").splitlines()

        for scope_name, tids in (("Tablet_A", ["A"]), ("Tablet_B", ["B"]), ("DEDUP_10", DEDUP_10)):
            scope_res = {}
            for mode in ("raw_barthel", "horley_encoded"):
                atom_counts = collections.Counter()
                fig_counts = collections.Counter()
                geo_counts = collections.Counter()
                pos_stats = collections.defaultdict(collections.Counter)
                uniq_pos_stats = collections.defaultdict(collections.Counter)
                seen_blocks = set()

                for tid in tids:
                    for row in raw_tablets[tid]:
                        if "," not in row:
                            continue
                        _, seq = row.split(",", 1)
                        blks = parse_blocks_raw(seq) if mode == "raw_barthel" else parse_blocks_horley(seq, convert_fn)
                        for blk in blks:
                            btup = tuple(blk)
                            is_new = btup not in seen_blocks
                            seen_blocks.add(btup)
                            for idx, a in enumerate(blk):
                                atom_counts[a] += 1
                                gc = graphic_class(a)
                                if gc == "FIG":
                                    fig_counts[a] += 1
                                elif gc == "GEO":
                                    geo_counts[a] += 1
                                if len(blk) == 1:
                                    p = "standalone"
                                elif idx == 0:
                                    p = "initial"
                                elif idx == len(blk) - 1:
                                    p = "final"
                                else:
                                    p = "medial"
                                pos_stats[a][p] += 1
                                if is_new:
                                    uniq_pos_stats[a][p] += 1

                tot = sum(atom_counts.values())
                all_ranked = [k for k, _ in atom_counts.most_common()]
                fig_ranked = [k for k, _ in fig_counts.most_common()]
                geo_ranked = [k for k, _ in geo_counts.most_common()]

                def glyph_summary(g):
                    c = atom_counts[g]
                    gc = graphic_class(g)
                    cls_rank = (fig_ranked.index(g) + 1 if g in fig_ranked else None) if gc == "FIG" else (geo_ranked.index(g) + 1 if g in geo_ranked else None)
                    ps = pos_stats[g]
                    ups = uniq_pos_stats[g]
                    multi = ps["initial"] + ps["medial"] + ps["final"]
                    u_multi = ups["initial"] + ups["medial"] + ups["final"]
                    probs = {k: round(ps[k] / c, 4) if c else 0.0 for k in ("standalone", "initial", "medial", "final")}
                    return {
                        "glyph": g,
                        "count": c,
                        "share_pct": round(100.0 * c / tot, 2) if tot else 0.0,
                        "overall_rank": all_ranked.index(g) + 1 if g in all_ranked else None,
                        "class": gc,
                        "class_rank": cls_rank,
                        "pos_tokens": dict(ps),
                        "pos_probs": probs,
                        "standalone_pct": round(100.0 * ps["standalone"] / c, 1) if c else None,
                        "initial_pct_of_multi_tokens": round(100.0 * ps["initial"] / multi, 1) if multi else None,
                        "final_pct_of_multi_tokens": round(100.0 * ps["final"] / multi, 1) if multi else None,
                        "pos_unique_blocks": dict(ups),
                        "initial_pct_of_multi_unique": round(100.0 * ups["initial"] / u_multi, 1) if u_multi else None,
                        "final_pct_of_multi_unique": round(100.0 * ups["final"] / u_multi, 1) if u_multi else None,
                    }

                scope_res[mode] = {
                    "total_atoms": tot,
                    "glyph_200": glyph_summary("200"),
                    "glyph_006": glyph_summary("6"),
                    "top10_profiles": [glyph_summary(g) for g, _ in atom_counts.most_common(10)],
                }
            results[scope_name] = scope_res

        # Kaikai syllable reference profile (top 10)
        syl_counts = collections.Counter()
        syl_pos = collections.defaultdict(collections.Counter)
        for fn in ("barthel.txt", "blixen.txt", "fischer.txt"):
            txt = zf.read(f"rongopy-master/rapa_nui_texts/{fn}").decode("utf-8", "replace")
            for w in re.findall(r"[a-zA-Z']+", txt.lower()):
                syls = syllabify_rapanui(w)
                for idx, sy in enumerate(syls):
                    syl_counts[sy] += 1
                    if len(syls) == 1:
                        p = "standalone"
                    elif idx == 0:
                        p = "initial"
                    elif idx == len(syls) - 1:
                        p = "final"
                    else:
                        p = "medial"
                    syl_pos[sy][p] += 1

        tot_s = sum(syl_counts.values())
        top10_syls = []
        for rank_idx, (sy, c) in enumerate(syl_counts.most_common(10), 1):
            ps = syl_pos[sy]
            multi = ps["initial"] + ps["medial"] + ps["final"]
            probs = {k: round(ps[k] / c, 4) if c else 0.0 for k in ("standalone", "initial", "medial", "final")}
            top10_syls.append({
                "rank": rank_idx,
                "syllable": sy,
                "count": c,
                "share_pct": round(100.0 * c / tot_s, 2),
                "pos_tokens": dict(ps),
                "pos_probs": probs,
                "standalone_pct": round(100.0 * ps["standalone"] / c, 1),
                "initial_pct_of_multi": round(100.0 * ps["initial"] / multi, 1) if multi else None,
                "final_pct_of_multi": round(100.0 * ps["final"] / multi, 1) if multi else None,
            })

        # Rank-paired positional divergence: DEDUP_10 top-10 Horley glyphs vs. top-10 kaikai syllables
        dedup_top10 = results["DEDUP_10"]["horley_encoded"]["top10_profiles"]
        rank_paired_jsd = []
        for r in range(10):
            g_prof = dedup_top10[r]
            s_prof = top10_syls[r]
            jsd = jsd_4bin(g_prof["pos_probs"], s_prof["pos_probs"])
            l1 = sum(abs(g_prof["pos_probs"][k] - s_prof["pos_probs"][k]) for k in ("standalone", "initial", "medial", "final"))
            rank_paired_jsd.append({
                "rank": r + 1,
                "glyph": g_prof["glyph"],
                "glyph_class": g_prof["class"],
                "syllable": s_prof["syllable"],
                "jsd_bits": round(jsd, 4),
                "l1_dist": round(l1, 4),
            })

        results["kaikai_syllables"] = {
            "total_syllables": tot_s,
            "top10_profiles": top10_syls,
            "rank_paired_divergence_dedup10_vs_kaikai": rank_paired_jsd,
            "mean_rank_paired_jsd": round(sum(x["jsd_bits"] for x in rank_paired_jsd) / 10.0, 4),
            "mean_rank_paired_l1": round(sum(x["l1_dist"] for x in rank_paired_jsd) / 10.0, 4),
        }
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--santiago-zip",
        default="user_uploaded_files/ttl=63d/user_uploaded/santiago-staff-master.zip",
    )
    ap.add_argument(
        "--rongopy-zip",
        default="artifacts/file_generation/ttl=63d/intermediate/rongopy_master.zip",
    )
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()

    convert_fn = load_horley_converter(args.santiago_zip)
    out = {}

    with zipfile.ZipFile(args.santiago_zip) as zf:
        i_csv_lines = zf.read("santiago-staff-master/data/I.csv").decode("utf-8", "replace").splitlines()
        i_stanzas = zf.read("santiago-staff-master/data/I_stanzas.txt").decode("utf-8", "replace").splitlines()
        gv_stanzas = zf.read("santiago-staff-master/data/Gv_stanzas.txt").decode("utf-8", "replace").splitlines()
        t_stanzas = zf.read("santiago-staff-master/data/T_stanzas.txt").decode("utf-8", "replace").splitlines()
        male_names = zf.read("santiago-staff-master/data/male_names.txt").decode("utf-8", "replace").splitlines()
        female_names = zf.read("santiago-staff-master/data/female_names.txt").decode("utf-8", "replace").splitlines()

    # 1. Santiago Staff I.csv overall + Ia01-Ia06 vs Ia07-Ia14 split
    i_all_h, i_1_6_h, i_7_14_h, i_all_r = [], [], [], []
    for row in i_csv_lines:
        if "," not in row:
            continue
        lid, seq = row.split(",", 1)
        m = re.search(r"(\d+)$", lid.strip())
        lnum = int(m.group(1)) if m else 0
        blks_h = parse_blocks_horley(seq, convert_fn)
        blks_r = parse_blocks_raw(seq)
        i_all_h.extend(blks_h)
        i_all_r.extend(blks_r)
        if 1 <= lnum <= 6:
            i_1_6_h.extend(blks_h)
        elif 7 <= lnum <= 14:
            i_7_14_h.extend(blks_h)

    out["santiago_I_csv"] = {
        "n_blocks_horley": len(i_all_h),
        "raw_head_suff_no_76": evaluate_head_suff(i_all_r, exclude_76=True),
        "horley_head_suff_with_76": evaluate_head_suff(i_all_h, exclude_76=False),
        "horley_head_suff_no_76": evaluate_head_suff(i_all_h, exclude_76=True),
        "horley_Ia01_Ia06_no_76": evaluate_head_suff(i_1_6_h, exclude_76=True),
        "horley_Ia07_Ia14_no_76": evaluate_head_suff(i_7_14_h, exclude_76=True),
        "polarity_horley_all_with_76": branching_polarity(i_all_h, None, exclude_76=False),
        "polarity_horley_all_no_76": branching_polarity(i_all_h, None, exclude_76=True),
        "polarity_horley_geo_geo_no_76": branching_polarity(i_all_h, "GEO->GEO", exclude_76=True),
        "polarity_horley_fig_geo_no_76": branching_polarity(i_all_h, "FIG->GEO", exclude_76=True),
    }

    st_i = audit_stanzas(i_stanzas, convert_fn)
    st_gv = audit_stanzas(gv_stanzas, convert_fn)
    st_t = audit_stanzas(t_stanzas, convert_fn)

    # Cross-tablet stem overlap across I, Gv, T
    def stem_union(st):
        return set(st["slot_vocab_sets"]["slot1"]) | set(st["slot_vocab_sets"]["slot2"]) | set(st["slot_vocab_sets"]["slot3"])
    u_i, u_gv, u_t = stem_union(st_i), stem_union(st_gv), stem_union(st_t)
    cross_overlap = {
        "I_stems": len(u_i), "Gv_stems": len(u_gv), "T_stems": len(u_t),
        "I_and_Gv": len(u_i & u_gv), "I_and_T": len(u_i & u_t), "Gv_and_T": len(u_gv & u_t),
        "all_three": sorted(u_i & u_gv & u_t),
    }

    # Drop verbose full vocab lists from JSON output after computing overlap
    for st in (st_i, st_gv, st_t):
        del st["slot_vocab_sets"]

    out["stanzas"] = {
        "I_stanzas": st_i,
        "Gv_stanzas": st_gv,
        "T_stanzas": st_t,
        "cross_tablet_stem_overlap": cross_overlap,
    }
    out["rapanui_names"] = {
        "male_names": audit_names(male_names),
        "female_names": audit_names(female_names),
    }
    out["korovina_2026_audit"] = audit_korovina_glyphs(args.rongopy_zip, convert_fn)

    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)

    print("=== 1. SANTIAGO STAFF (I.csv, Horley-encoded) ===")
    si = out["santiago_I_csv"]
    for label, key in (
        ("All I (with .76)", "horley_head_suff_with_76"),
        ("All I (excl .76)", "horley_head_suff_no_76"),
        ("Ia01-Ia06 (excl .76)", "horley_Ia01_Ia06_no_76"),
        ("Ia07-Ia14 (excl .76)", "horley_Ia07_Ia14_no_76"),
    ):
        t = si[key]["tokens"]
        u = si[key]["unique_types"]
        g2g = t["by_class"].get("GEO->GEO", {"ok": 0, "tot": 0, "pct": None})
        print(
            f"  {label:22s}: TOK {t['hs_ok']}/{t['hs_tot']} ({t['hs_pct']}%) | "
            f"UNIQ {u['hs_ok']}/{u['hs_tot']} ({u['hs_pct']}%) | "
            f"GEO->GEO {g2g['ok']}/{g2g['tot']} ({g2g['pct']}%) | "
            f"S2->S3 {t['s23_ok']}/{t['s23_tot']} ({t['s23_pct']}%)"
        )

    print("\n=== 2. PATRONYMIC CHAINING & CROSS-TABLET OVERLAP (I, Gv, T) ===")
    for k in ("I_stanzas", "Gv_stanzas", "T_stanzas"):
        ch = out["stanzas"][k]["patronymic_chaining"]
        print(f"  {k}:")
        for ck, cv in ch.items():
            print(f"    {ck:18s}: obs={cv['obs']:3d}, null_mean={cv['null_mean']:5.2f}, emp_p={cv['emp_p']:.4f}")
    print(f"  Cross-tablet stem overlap: {cross_overlap}")

    print("\n=== 3. KOROVINA (2026) TOP-10 HORLEY (DEDUP_10) vs TOP-10 KAIKAI SYLLABLES ===")
    ka = out["korovina_2026_audit"]
    d10 = ka["DEDUP_10"]["horley_encoded"]["top10_profiles"]
    ks = ka["kaikai_syllables"]
    for r in range(10):
        g = d10[r]
        s = ks["top10_profiles"][r]
        dv = ks["rank_paired_divergence_dedup10_vs_kaikai"][r]
        print(
            f"  #{r+1:2d} | Glyph {g['glyph']:>3s} ({g['class']}, {g['share_pct']:4.2f}%): "
            f"std={g['standalone_pct']:4.1f}% init/fin(multi)={g['initial_pct_of_multi_tokens']:4.1f}%/{g['final_pct_of_multi_tokens']:4.1f}% | "
            f"Syl '{s['syllable']:>2s}' ({s['share_pct']:5.2f}%): "
            f"std={s['standalone_pct']:4.1f}% init/fin(multi)={s['initial_pct_of_multi']:4.1f}%/{s['final_pct_of_multi']:4.1f}% | "
            f"JSD={dv['jsd_bits']:.3f} L1={dv['l1_dist']:.3f}"
        )
    print(
        f"  Mean rank-paired divergence (Top 10): JSD={ks['mean_rank_paired_jsd']:.4f} bits, "
        f"L1={ks['mean_rank_paired_l1']:.4f}"
    )


if __name__ == "__main__":
    main()
