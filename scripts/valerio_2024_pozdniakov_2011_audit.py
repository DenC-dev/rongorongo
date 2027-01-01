#!/usr/bin/env python3
"""
valerio_2024_pozdniakov_2011_audit.py
-------------------------------------
Falsification-first computational cross-checks of:
  1. Miguel Valerio (2024, OUP, pp. 189-224):
     - Evaluates his 19 explicit Rapanui morpheme/logogram proposals (Figs. 10.9-10.10)
       against DEDUP_10 Fwd vs. Bwd kaikai alignment + 500x permutation null.
     - Audits his proposed "commuting / reversible" semantic pairs (3.40 vs 40.3,
       9.42 vs 42.9, 59.81 vs 81.59, 78.275/376.78) in DEDUP_10.
  2. Konstantin Pozdniakov (2011, JSO 132:39-74):
     - Verifies sign 63 (Adze) recto/verso asymmetry on Keiti E in DEDUP_10.
     - Tests Pozdniakov's 1.6 (open) vs. 6.1 (close) graphical framing hypothesis
       across DEDUP_10 with a 1,000x within-line permutation null.
     - Checks Spearman rank correlation between Pozdniakov's Table 2 50-sign
       corpus frequencies (12,414 signs) and DEDUP_10 Barthel base-sign counts.
"""
import collections
import math
import random
import re
import zipfile

DEDUP_10 = ["A", "B", "C", "D", "E", "G", "H", "N", "R", "S"]
ZIP_PATH = "artifacts/file_generation/ttl=63d/intermediate/rongopy_master.zip"
RNG = random.Random(42)

# Valerio (2024, Figs. 10.9-10.10) explicit morpheme/logogram proposals
VALERIO_2024_LEX = {
    "280": "honu",
    "81": "ahi",
    "40": "po",
    "41": "marama",
    "8": "hetuu",
    "390": "nui",
    "78": "kave",
    "74": "hua",
    "59": "hatu",
    "152": "motohi",
    "3": "maro",
    "10": "tuu",
    "30": "hiro",
    "711": "rava",
    "378": "tikea",
    "315": "tikea",
    "385": "taha",
    "38": "peka",
    "9": "rangi",
    "600": "manu",
    "7": "vaka",
}

# Pozdniakov (2011, Table 2) Reference Corpus (%) for 50-sign catalogue
POZDNIAKOV_TAB2 = {
    "6": 9.9, "200": 8.4, "10": 6.6, "400": 5.9, "1": 5.6, "3": 5.4,
    "2": 4.1, "62": 4.0, "380": 3.2, "61": 3.2, "280": 3.0,
    "700": 2.6, "4": 2.6, "41": 2.5, "660": 2.3, "22": 2.0, "9": 1.8,
    "63": 1.7, "240": 1.6, "5": 1.6, "8": 1.6, "66": 1.4,
    "730": 1.3, "95": 1.2, "44": 1.2, "7": 1.0, "34": 1.0, "69": 0.9,
    "48": 0.8, "70": 0.8, "59": 0.8, "50": 0.7,
    "99": 0.7, "76": 0.7, "45": 0.7, "60": 0.7, "67": 0.6, "53": 0.5,
    "52": 0.5, "74": 0.5, "16": 0.4, "27": 0.4, "38": 0.3,
    "28": 0.3, "71": 0.3, "91": 0.3, "25": 0.2, "15": 0.2, "720": 0.2,
    "530": 0.1, "14": 0.1,
}


def norm_sign(tok: str) -> str:
    m = re.match(r"^0*(\d+)", tok)
    return m.group(1) if m else ""


def parse_block_signs(block: str):
    return [x for x in (norm_sign(p) for p in re.split(r"[.:]", block)) if x]


def load_dedup10(zpath: str):
    lines = []
    with zipfile.ZipFile(zpath) as zf:
        for name in sorted(zf.namelist()):
            m = re.search(r"/([A-Z])\.csv$", name)
            if not m:
                continue
            tab = m.group(1)
            if tab not in DEDUP_10:
                continue
            txt = zf.read(name).decode("utf-8", errors="ignore")
            for raw in txt.splitlines():
                parts = raw.split(",")
                if len(parts) < 2:
                    continue
                lid = parts[0].strip()
                blocks = [b.strip() for b in parts[1].split("-") if b.strip()]
                if blocks:
                    lines.append((tab, lid, blocks))
    return lines


def load_kaikai_bigrams(zpath: str):
    unig = collections.Counter()
    big = collections.Counter()
    n_words = 0
    with zipfile.ZipFile(zpath) as zf:
        for fn in ("barthel.txt", "blixen.txt", "fischer.txt"):
            txt = zf.read(f"rongopy-master/rapa_nui_texts/{fn}").decode("utf-8", errors="replace").lower()
            for line in txt.splitlines():
                if not line.strip() or line.startswith("["):
                    continue
                toks = re.findall(r"[a-z]+", line)
                n_words += len(toks)
                unig.update(toks)
                big.update(zip(toks, toks[1:]))
    return unig, big, n_words


def spearman(xs, ys):
    def rank(arr):
        order = sorted(range(len(arr)), key=lambda i: arr[i])
        r = [0.0] * len(arr)
        i = 0
        while i < len(arr):
            j = i
            while j + 1 < len(arr) and arr[order[j + 1]] == arr[order[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1.0
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = rank(xs), rank(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return num / (dx * dy) if dx and dy else 0.0


def main():
    lines = load_dedup10(ZIP_PATH)
    unig, big, n_words = load_kaikai_bigrams(ZIP_PATH)
    V = max(len(unig), 1)

    # Flatten per-line sign sequences
    line_signs = [(tab, lid, [s for b in blocks for s in parse_block_signs(b)]) for tab, lid, blocks in lines]

    # ------------------------------------------------------------------
    # 1. Valerio (2024) Lexicon Fwd vs. Bwd kaikai benchmark + 500x null
    # ------------------------------------------------------------------
    print("=" * 76)
    print("1. VALERIO (2024) 21-SIGN MORPHEME PROPOSALS vs. KAIKAI (DEDUP_10)")
    print("=" * 76)
    pairs = []
    for tab, lid, seq in line_signs:
        for a, b in zip(seq, seq[1:]):
            if a in VALERIO_2024_LEX and b in VALERIO_2024_LEX:
                pairs.append((a, b))

    def score_mapping(mapping):
        ll_fwd, ll_bwd, hits_fwd, hits_bwd = 0.0, 0.0, 0, 0
        for a, b in pairs:
            wa, wb = mapping[a], mapping[b]
            cf = big[(wa, wb)]
            cb = big[(wb, wa)]
            if cf > 0: hits_fwd += 1
            if cb > 0: hits_bwd += 1
            ll_fwd += math.log((cf + 0.1) / (unig[wa] + 0.1 * V))
            ll_bwd += math.log((cb + 0.1) / (unig[wb] + 0.1 * V))
        n = max(len(pairs), 1)
        return ll_fwd / n, ll_bwd / n, hits_fwd, hits_bwd

    obs_f, obs_b, hf, hb = score_mapping(VALERIO_2024_LEX)
    obs_diff = obs_f - obs_b
    keys = list(VALERIO_2024_LEX.keys())
    vals = list(VALERIO_2024_LEX.values())
    ge = 0
    for _ in range(500):
        sh = vals[:]
        RNG.shuffle(sh)
        m = dict(zip(keys, sh))
        sf, sb, _, _ = score_mapping(m)
        if (sf - sb) >= obs_diff:
            ge += 1
    perm_p = (ge + 1) / 501
    print(f"Mapped adjacent pairs in DEDUP_10: {len(pairs)} (kaikai words={n_words}, vocab={V})")
    print(f"  Fwd LL = {obs_f:.4f} (hits={hf}) | Bwd LL = {obs_b:.4f} (hits={hb})")
    print(f"  Fwd - Bwd = {obs_diff:+.4f} | 500x permutation p = {perm_p:.4f}")

    # Commuting / reversible semantic pairs in DEDUP_10 blocks
    print("\nValerio (2024) Commuting / Reversible Compound Pairs (within-block):")
    pair_tests = [("3", "40"), ("9", "42"), ("59", "81"), ("78", "275"), ("78", "376"), ("1", "6"), ("74", "40"), ("40", "10")]
    for a, b in pair_tests:
        ab, ba = 0, 0
        for tab, lid, blocks in lines:
            for blk in blocks:
                ss = parse_block_signs(blk)
                for x, y in zip(ss, ss[1:]):
                    if x == a and y == b: ab += 1
                    elif x == b and y == a: ba += 1
        print(f"  {a}.{b} = {ab:3d}  vs.  {b}.{a} = {ba:3d}")

    # ------------------------------------------------------------------
    # 2. Pozdniakov (2011) Keiti E 63-asymmetry & 1.6/6.1 framing null
    # ------------------------------------------------------------------
    print("\n" + "=" * 76)
    print("2. POZDNIAKOV (2011) KEITI E & 1.6/6.1 GRAPHICAL FRAMING AUDIT")
    print("=" * 76)
    er63 = sum(seq.count("63") for tab, lid, seq in line_signs if tab == "E" and lid.startswith("Er"))
    ev63 = sum(seq.count("63") for tab, lid, seq in line_signs if tab == "E" and lid.startswith("Ev"))
    all63 = sum(seq.count("63") for tab, lid, seq in line_signs)
    print(f"Sign 63 (Adze) in DEDUP_10: total={all63} | Keiti Er={er63}, Ev={ev63} (Er share of E = {er63/max(er63+ev63,1)*100:.1f}%)")

    # Test 1.6 (open) -> 6.1 (close) vs 6.1 -> 1.6 within-line ordering with 1,000x permutation null
    def is_16(blk):
        ss = parse_block_signs(blk)
        return any(x == "1" and y == "6" for x, y in zip(ss, ss[1:]))

    def is_61(blk):
        ss = parse_block_signs(blk)
        return any(x == "6" and y == "1" for x, y in zip(ss, ss[1:]))

    n16, n61 = 0, 0
    fwd_pairs, bwd_pairs = 0, 0
    line_markers = []
    for tab, lid, blocks in lines:
        tags = []
        for idx, blk in enumerate(blocks):
            a = is_16(blk)
            b = is_61(blk)
            if a and not b:
                tags.append("1.6")
                n16 += 1
            elif b and not a:
                tags.append("6.1")
                n61 += 1
        if len(tags) >= 2 and "1.6" in tags and "6.1" in tags:
            line_markers.append((lid, tags))
            for i in range(len(tags)):
                for j in range(i + 1, len(tags)):
                    if tags[i] == "1.6" and tags[j] == "6.1": fwd_pairs += 1
                    elif tags[i] == "6.1" and tags[j] == "1.6": bwd_pairs += 1

    obs_fb = fwd_pairs - bwd_pairs
    null_fb = []
    ge_fb = 0
    for _ in range(1000):
        f_sim, b_sim = 0, 0
        for lid, tags in line_markers:
            t = tags[:]
            RNG.shuffle(t)
            for i in range(len(t)):
                for j in range(i + 1, len(t)):
                    if t[i] == "1.6" and t[j] == "6.1": f_sim += 1
                    elif t[i] == "6.1" and t[j] == "1.6": b_sim += 1
        d = f_sim - b_sim
        null_fb.append(d)
        if d >= obs_fb:
            ge_fb += 1
    m_fb = sum(null_fb) / len(null_fb)
    sd_fb = math.sqrt(sum((v - m_fb) ** 2 for v in null_fb) / len(null_fb))
    print(f"1.6 vs 6.1 blocks in DEDUP_10: 1.6={n16}, 6.1={n61} | lines with both={len(line_markers)}")
    print(f"  Within-line ordering: (1.6 -> 6.1)={fwd_pairs} vs (6.1 -> 1.6)={bwd_pairs}, diff={obs_fb:+d}")
    print(f"  1,000x within-line null: {m_fb:+.2f}±{sd_fb:.2f}, emp_p={(ge_fb+1)/1001:.4f}")

    # Spearman correlation between Pozdniakov Table 2 (50 signs) and DEDUP_10 Barthel base counts
    barthel_counts = collections.Counter(s for _, _, seq in line_signs for s in seq)
    tot_b = sum(barthel_counts.values())
    xs, ys = [], []
    for k, pct in POZDNIAKOV_TAB2.items():
        xs.append(pct)
        ys.append(barthel_counts[k] / tot_b * 100.0)
    rho = spearman(xs, ys)
    print(f"Pozdniakov Table 2 (50-sign %) vs DEDUP_10 Barthel base-sign % (n={len(xs)}): Spearman rho = {rho:.4f}")


if __name__ == "__main__":
    main()
