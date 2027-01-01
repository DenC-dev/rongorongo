#!/usr/bin/env python3
"""
davletshin_complement_audit.py
------------------------------
Falsification-first test of Davletshin (2012, JPS 121:243-274):
Does Standing Man (300, and 200/300) behave as an optional final phonetic
complement to Crescent (40/41/42) in DEDUP_10?

Key predictions tested (both block-level and flattened sign-level, with
DEDUP_10 token counts, unique-frame counts, tablet stratification, and
2,000x permutation nulls):
  1. Inventory & Tablet Concentration: Exact breakdown of 40/41/42 + 300
     (and +200) across DEDUP_10 tablets, separating within-block ligatures
     (e.g. 40.300) from across-block adjacency (40 - 300).
  2. Bilateral (L, R) Frame Overlap: Do bare C and C+300 occur in identical
     (L, R) frames more often than expected under:
       (a) Random-subset null (randomly splitting C tokens into size |C+300|
           vs |C_bare|? No, that tests if C+300 is a *random* subset of C,
           which is actually what optional complementation predicts for L,
           while for R we must test whether R_after(C+300) matches R_after(C_bare)
           MORE than a shifted/permuted right-context null!).
       (b) Right-context permutation null: randomly pairing each C+300 token
           with the right neighbor of another 300 token (non-C + 300) or a
           random sign in the corpus.
  3. Right-Context Diagnostic (Complement vs. Independent Sign):
     If 300 is an optional phonetic complement to C, then what follows C+300
     should resemble what follows bare C:
       sim(R(C+300), R(C_bare))  vs.  sim(R(C+300), R(nonC+300))
     Also benchmarked against other frequent successors X of C (3, 670, 5, 700, 40).
  4. Left-Context Diagnostic:
     Is L(C+300) drawn from the same left-context distribution as L(C_bare)
     (consistent with optional spelling variant), or is C+300 restricted to a
     narrow, distinct phrase/formula? Tested via 2,000x label permutation of C
     occurrences.
  5. Reduplication & Passage Audit: Prints every exact (L, R) shared frame
     with tablet/line provenance so we can see if matches are cross-tablet or
     confined to a single repetitive passage (e.g., Keiti Er1-4).
"""
import collections
import math
import random
import re
import zipfile

DEDUP_10 = ["A", "B", "C", "D", "E", "G", "H", "N", "R", "S"]
ZIP_PATH = "artifacts/file_generation/ttl=63d/intermediate/rongopy_master.zip"
CRESCENTS = {"40", "41", "42"}
N_PERM = 2000
RNG = random.Random(42)


def norm_sign(tok: str) -> str:
    m = re.match(r"^0*(\d+)", tok)
    return m.group(1) if m else ""


def parse_block_signs(block: str):
    parts = re.split(r"[.:]", block)
    out = [norm_sign(p) for p in parts]
    return [x for x in out if x]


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


def cosine(c1: collections.Counter, c2: collections.Counter) -> float:
    keys = set(c1) & set(c2)
    num = sum(c1[k] * c2[k] for k in keys)
    d1 = math.sqrt(sum(v * v for v in c1.values()))
    d2 = math.sqrt(sum(v * v for v in c2.values()))
    return num / (d1 * d2) if d1 and d2 else 0.0


def jaccard(s1: set, s2: set) -> float:
    u = s1 | s2
    return len(s1 & s2) / len(u) if u else 0.0


def extract_sign_stream(lines):
    """
    Returns per-line sign streams where each item is (sign_id, block_idx, raw_block).
    """
    streams = []
    for tab, lid, blocks in lines:
        seq = []
        for bi, b in enumerate(blocks):
            for s in parse_block_signs(b):
                seq.append((s, bi, b))
        streams.append((tab, lid, seq))
    return streams


def analyze_complement(streams, comp_set, label: str):
    print("=" * 78)
    print(f"AUDIT: Crescent {sorted(CRESCENTS)} + {label} ({sorted(comp_set)})")
    print("=" * 78)

    c_comp = []      # (tab, lid, L, c_sign, s_sign, R, same_block, raw_ctx)
    c_bare = []      # (tab, lid, L, c_sign, R, raw_ctx)
    nonc_comp = []   # (tab, lid, L, s_sign, R)
    all_R_pool = []  # all non-BOS/EOS right neighbors in corpus

    for tab, lid, seq in streams:
        n = len(seq)
        for i in range(n):
            s, bi, b = seq[i]
            if i + 1 < n:
                all_R_pool.append(seq[i + 1][0])

            # Check non-C followed by comp_set
            if s in comp_set:
                prev_s = seq[i - 1][0] if i > 0 else "<BOS>"
                next_s = seq[i + 1][0] if i + 1 < n else "<EOS>"
                if prev_s not in CRESCENTS:
                    nonc_comp.append((tab, lid, prev_s, s, next_s))

            if s in CRESCENTS:
                L = seq[i - 1][0] if i > 0 else "<BOS>"
                if i + 1 < n and seq[i + 1][0] in comp_set:
                    s2, bi2, b2 = seq[i + 1]
                    R = seq[i + 2][0] if i + 2 < n else "<EOS>"
                    same_blk = (bi == bi2)
                    c_comp.append((tab, lid, L, s, s2, R, same_blk, f"{b} | {b2}" if not same_blk else b))
                else:
                    R = seq[i + 1][0] if i + 1 < n else "<EOS>"
                    c_bare.append((tab, lid, L, s, R, b))

    # 1. Inventory & Stratification
    tab_counts = collections.Counter(x[0] for x in c_comp)
    same_blk_cnt = sum(1 for x in c_comp if x[6])
    pair_counts = collections.Counter((x[3], x[4]) for x in c_comp)
    print(f"Total Crescent tokens: {len(c_comp) + len(c_bare)} "
          f"(C+{label}: {len(c_comp)}, bare C: {len(c_bare)}, non-C {label}: {len(nonc_comp)})")
    print(f"  Within-block ligature: {same_blk_cnt}/{len(c_comp)} | Across-block adjacent: {len(c_comp)-same_blk_cnt}/{len(c_comp)}")
    print(f"  By tablet ({len(tab_counts)}/10): {dict(sorted(tab_counts.items()))}")
    print(f"  By sign pair: {dict(pair_counts.most_common())}")

    # 2. Exact bilateral (L, R) frame overlap
    bare_frames = collections.defaultdict(list)
    for x in c_bare:
        bare_frames[(x[2], x[4])].append(x)

    comp_frames = collections.defaultdict(list)
    for x in c_comp:
        comp_frames[(x[2], x[5])].append(x)

    shared_unique_frames = set(bare_frames) & set(comp_frames)
    shared_comp_tokens = sum(len(comp_frames[f]) for f in shared_unique_frames)

    # Strict: exclude BOS/EOS and require non-crescent L/R to avoid trivial 40-40-40 chains
    strict_shared = [f for f in shared_unique_frames if f[0] not in ("<BOS>", "<EOS>") and f[1] not in ("<BOS>", "<EOS>")]

    print(f"\nExact Bilateral (L, R) Frame Overlap:")
    print(f"  Unique (L, R) frames: C+{label}={len(comp_frames)}, bare C={len(bare_frames)}")
    print(f"  Shared unique frames: {len(shared_unique_frames)} (strict non-edge: {len(strict_shared)})")
    print(f"  C+{label} tokens in shared frames: {shared_comp_tokens}/{len(c_comp)}")
    for f in sorted(shared_unique_frames):
        comp_lids = sorted({x[1] for x in comp_frames[f]})
        bare_lids = sorted({x[1] for x in bare_frames[f]})
        cross_tab = len({x[0] for x in comp_frames[f]} | {x[0] for x in bare_frames[f]})
        print(f"    Frame ({f[0]} _ {f[1]}): C+{label} x{len(comp_frames[f])} {comp_lids}  <->  bare C x{len(bare_frames[f])} {bare_lids} [tablets={cross_tab}]")

    # 3. Context distributions (L and R)
    L_comp = collections.Counter(x[2] for x in c_comp)
    R_comp = collections.Counter(x[5] for x in c_comp)
    L_bare = collections.Counter(x[2] for x in c_bare)
    R_bare = collections.Counter(x[4] for x in c_bare)
    R_nonc = collections.Counter(x[4] for x in nonc_comp)
    L_nonc = collections.Counter(x[2] for x in nonc_comp)

    # Remove <BOS>/<EOS> for clean lexical cosine
    def clean(c):
        return collections.Counter({k: v for k, v in c.items() if k not in ("<BOS>", "<EOS>")})

    cos_L_bare = cosine(clean(L_comp), clean(L_bare))
    cos_R_bare = cosine(clean(R_comp), clean(R_bare))
    cos_R_nonc = cosine(clean(R_comp), clean(R_nonc))
    # Also without Crescent self-repetition in R_bare (since bare C often precedes another 40!)
    R_bare_no40 = collections.Counter({k: v for k, v in clean(R_bare).items() if k not in CRESCENTS})
    R_comp_no40 = collections.Counter({k: v for k, v in clean(R_comp).items() if k not in CRESCENTS})
    R_nonc_no40 = collections.Counter({k: v for k, v in clean(R_nonc).items() if k not in CRESCENTS})
    cos_R_bare_no40 = cosine(R_comp_no40, R_bare_no40)
    cos_R_nonc_no40 = cosine(R_comp_no40, R_nonc_no40)

    print(f"\nContext Similarity (Cosine, excluding <BOS>/<EOS>):")
    print(f"  Left  cos(L[C+{label}], L[bare C])         = {cos_L_bare:.4f}  (top L[C+{label}]: {clean(L_comp).most_common(5)})")
    print(f"  Right cos(R[C+{label}], R[bare C])         = {cos_R_bare:.4f}  (no-40/41/42: {cos_R_bare_no40:.4f})")
    print(f"  Right cos(R[C+{label}], R[non-C {label}])  = {cos_R_nonc:.4f}  (no-40/41/42: {cos_R_nonc_no40:.4f})")
    print(f"  Top R[C+{label}]:     {clean(R_comp).most_common(6)}")
    print(f"  Top R[bare C]:        {clean(R_bare).most_common(6)}")
    print(f"  Top R[non-C {label}]: {clean(R_nonc).most_common(6)}")

    # 4. Permutation Nulls (2,000x)
    # Null 1 (Complement vs. Independent-300 Right-Context Null):
    # Replace each C+comp token's R with a random draw from R(non-C + comp) (without replacement).
    # Tests whether C+comp matches bare C's right context & (L,R) frames MORE than ordinary 300 tokens do!
    nonc_R_list = [x[4] for x in nonc_comp]
    ge_frames_nonc = 0
    ge_cosR_nonc = 0
    null_frames_nonc = []
    null_cosR_nonc = []
    c_comp_L = [x[2] for x in c_comp]
    bare_frame_set = set(bare_frames)

    for _ in range(N_PERM):
        sampled_R = RNG.sample(nonc_R_list, len(c_comp)) if len(nonc_R_list) >= len(c_comp) else [RNG.choice(nonc_R_list) for _ in c_comp]
        sim_frames = {(c_comp_L[i], sampled_R[i]) for i in range(len(c_comp))}
        ov = len(sim_frames & bare_frame_set)
        null_frames_nonc.append(ov)
        if ov >= len(shared_unique_frames):
            ge_frames_nonc += 1
        sim_R_cnt = clean(collections.Counter(sampled_R))
        c_val = cosine(sim_R_cnt, clean(R_bare))
        null_cosR_nonc.append(c_val)
        if c_val >= cos_R_bare:
            ge_cosR_nonc += 1

    # Null 2 (Corpus-wide R shuffle null): replace each C+comp's R with a random R from corpus
    ge_frames_corp = 0
    ge_cosR_corp = 0
    null_frames_corp = []
    null_cosR_corp = []
    for _ in range(N_PERM):
        sampled_R = RNG.sample(all_R_pool, len(c_comp))
        sim_frames = {(c_comp_L[i], sampled_R[i]) for i in range(len(c_comp))}
        ov = len(sim_frames & bare_frame_set)
        null_frames_corp.append(ov)
        if ov >= len(shared_unique_frames):
            ge_frames_corp += 1
        sim_R_cnt = clean(collections.Counter(sampled_R))
        c_val = cosine(sim_R_cnt, clean(R_bare))
        null_cosR_corp.append(c_val)
        if c_val >= cos_R_bare:
            ge_cosR_corp += 1

    # Null 3 (Left-context exchangeability null): randomly pick |c_comp| tokens from all C tokens
    # and check if observed cos_L_bare is typical or anomalously LOW (formula-locked)
    all_C_L = [x[2] for x in c_comp] + [x[2] for x in c_bare]
    n_comp = len(c_comp)
    le_cosL = 0
    null_cosL = []
    idx_all = list(range(len(all_C_L)))
    for _ in range(N_PERM):
        chosen = set(RNG.sample(idx_all, n_comp))
        l1 = clean(collections.Counter(all_C_L[i] for i in chosen))
        l2 = clean(collections.Counter(all_C_L[i] for i in idx_all if i not in chosen))
        cv = cosine(l1, l2)
        null_cosL.append(cv)
        if cv <= cos_L_bare:
            le_cosL += 1

    def stats(arr):
        m = sum(arr) / len(arr)
        sd = math.sqrt(sum((v - m) ** 2 for v in arr) / len(arr))
        return m, sd

    m_fn, sd_fn = stats(null_frames_nonc)
    m_rn, sd_rn = stats(null_cosR_nonc)
    m_fc, sd_fc = stats(null_frames_corp)
    m_rc, sd_rc = stats(null_cosR_corp)
    m_l, sd_l = stats(null_cosL)

    print(f"\nPermutation Nulls ({N_PERM}x):")
    print(f"  [Null 1: R drawn from non-C {label}]")
    print(f"    Shared (L,R) frames: obs={len(shared_unique_frames)} vs null={m_fn:.2f}±{sd_fn:.2f}, emp_p={(ge_frames_nonc+1)/(N_PERM+1):.4f}")
    print(f"    Right cos(R, R_bare): obs={cos_R_bare:.4f} vs null={m_rn:.4f}±{sd_rn:.4f}, emp_p={(ge_cosR_nonc+1)/(N_PERM+1):.4f}")
    print(f"  [Null 2: R drawn from corpus]")
    print(f"    Shared (L,R) frames: obs={len(shared_unique_frames)} vs null={m_fc:.2f}±{sd_fc:.2f}, emp_p={(ge_frames_corp+1)/(N_PERM+1):.4f}")
    print(f"    Right cos(R, R_bare): obs={cos_R_bare:.4f} vs null={m_rc:.4f}±{sd_rc:.4f}, emp_p={(ge_cosR_corp+1)/(N_PERM+1):.4f}")
    print(f"  [Null 3: Left-context exchangeability among all C tokens]")
    print(f"    Left cos(L_comp, L_bare): obs={cos_L_bare:.4f} vs null={m_l:.4f}±{sd_l:.4f}, lower_tail_p={(le_cosL+1)/(N_PERM+1):.4f}")


def benchmark_other_successors(streams, candidates):
    print("\n" + "=" * 78)
    print("BENCHMARK: C + X across top successors X of Crescent (40/41/42)")
    print("=" * 78)
    print(f"{'X':>4s} | {'N':>3s} | {'Tabs':>4s} | {'InBlk':>5s} | {'ShFrm':>5s} | {'cosL(C)':>7s} | {'cosR(C)':>7s} | {'cosR(X)':>7s} | {'R_ratio(C/X)':>12s}")
    print("-" * 78)
    for x_sign in candidates:
        comp_set = {x_sign}
        c_comp, c_bare, nonc_comp = [], [], []
        for tab, lid, seq in streams:
            n = len(seq)
            for i in range(n):
                s, bi, b = seq[i]
                if s in comp_set:
                    prev_s = seq[i - 1][0] if i > 0 else "<BOS>"
                    next_s = seq[i + 1][0] if i + 1 < n else "<EOS>"
                    if prev_s not in CRESCENTS:
                        nonc_comp.append((tab, lid, prev_s, s, next_s))
                if s in CRESCENTS:
                    L = seq[i - 1][0] if i > 0 else "<BOS>"
                    if i + 1 < n and seq[i + 1][0] in comp_set:
                        R = seq[i + 2][0] if i + 2 < n else "<EOS>"
                        c_comp.append((tab, lid, L, s, seq[i+1][0], R, bi == seq[i+1][1]))
                    else:
                        R = seq[i + 1][0] if i + 1 < n else "<EOS>"
                        c_bare.append((tab, lid, L, s, R))

        def clean(c):
            return collections.Counter({k: v for k, v in c.items() if k not in ("<BOS>", "<EOS>")})

        sh_f = len({(z[2], z[5]) for z in c_comp} & {(z[2], z[4]) for z in c_bare})
        cL = cosine(clean(collections.Counter(z[2] for z in c_comp)), clean(collections.Counter(z[2] for z in c_bare)))
        cRc = cosine(clean(collections.Counter(z[5] for z in c_comp)), clean(collections.Counter(z[4] for z in c_bare)))
        cRx = cosine(clean(collections.Counter(z[5] for z in c_comp)), clean(collections.Counter(z[4] for z in nonc_comp)))
        ratio = f"{cRc/cRx:.2f}x" if cRx > 0 else "inf"
        tabs = len({z[0] for z in c_comp})
        inblk = sum(1 for z in c_comp if z[6])
        print(f"{x_sign:>4s} | {len(c_comp):3d} | {tabs:4d} | {inblk:5d} | {sh_f:5d} | {cL:7.4f} | {cRc:7.4f} | {cRx:7.4f} | {ratio:>12s}")


def main():
    lines = load_dedup10(ZIP_PATH)
    streams = extract_sign_stream(lines)
    analyze_complement(streams, {"300"}, "300")
    analyze_complement(streams, {"200", "300"}, "200/300")
    benchmark_other_successors(streams, ["300", "200", "40", "3", "670", "5", "700", "6", "1"])


if __name__ == "__main__":
    main()
