#!/usr/bin/env python3
"""
final_deep_audit_pozdniakov_horley_rochal.py
Exhaustive final audit covering:
  1. 54-sign Pozdniakov-decomposed stream vs. 55-syllable Rapa Nui chant stream:
     unigram entropy H(X), conditional bigram entropy H(Xt|Xt-1), mutual
     information I(Xt-1;Xt), forward-backward asymmetry, Zipf JSD/L1, and
     top-15 positional JSD/L1.
  2. Horley (2009) physical scribal corrections/erasures on A, B, C & Fluxus
     GLA10 Rongorongo quantitative validation benchmarks.
  3. Complete audit of rochal/rongorongo's alternations_report.md,
     attachments.md, collocations.md, and chant.md.
"""
import os
import re
import json
import math
import collections
from pypdf import PdfReader

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
OUT_JSON = "results/FINAL_DEEP_AUDIT.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed, syllabify_rapanui
from pozdniakov_feature_reduction_audit import decompose_pozdniakov, DEDUP_TABS

def entropy(counter):
    tot = sum(counter.values())
    if tot == 0: return 0.0
    return -sum((c/tot) * math.log2(c/tot) for c in counter.values() if c > 0)

def cond_entropy(seq):
    """Compute H(X_t | X_{t-1}) and H(X_{t-1} | X_t) in bits."""
    uni = collections.Counter(seq)
    bg = collections.Counter(zip(seq, seq[1:]))
    H_x = entropy(uni)
    H_xy = entropy(bg)
    H_y_given_x = H_xy - H_x
    # Backward: H(X_{t-1} | X_t) = H(X_{t-1}, X_t) - H(X_t) (using marginal of right tokens)
    uni_r = collections.Counter(seq[1:])
    uni_l = collections.Counter(seq[:-1])
    H_fwd = H_xy - entropy(uni_l)
    H_bwd = H_xy - entropy(uni_r)
    MI = entropy(uni_l) + entropy(uni_r) - H_xy
    return {
        "N": len(seq),
        "V": len(uni),
        "H_unigram": round(H_x, 4),
        "H_fwd_cond": round(H_fwd, 4),
        "H_bwd_cond": round(H_bwd, 4),
        "delta_H_bwd_minus_fwd": round(H_bwd - H_fwd, 4),
        "MI_bigram": round(MI, 4),
    }

def jsd_l1(p_vec, q_vec):
    """Jensen-Shannon divergence (bits) and L1 distance between two probability vectors."""
    l1 = sum(abs(p - q) for p, q in zip(p_vec, q_vec))
    m = [0.5*(p + q) for p, q in zip(p_vec, q_vec)]
    def kl(a, b):
        return sum(x * math.log2(x / y) for x, y in zip(a, b) if x > 0 and y > 0)
    jsd = 0.5 * kl(p_vec, m) + 0.5 * kl(q_vec, m)
    return round(jsd, 4), round(l1, 4)

def positional_profile(blocks_list):
    """Return dict sign -> [p_alone, p_init, p_med, p_fin]."""
    st = collections.defaultdict(lambda: [0, 0, 0, 0])
    for b in blocks_list:
        if len(b) == 1:
            st[b[0]][0] += 1
        elif len(b) >= 2:
            st[b[0]][1] += 1
            st[b[-1]][3] += 1
            for m in b[1:-1]:
                st[m][2] += 1
    out = {}
    for k, v in st.items():
        s = sum(v)
        out[k] = [x / s for x in v] if s else [0, 0, 0, 0]
    return out

def main():
    # =========================================================================
    # 1. 54-SIGN POZDNIAKOV STREAM vs. 55-SYLLABLE RAPA NUI CHANTS
    # =========================================================================
    print("=== 1. 54-SIGN POZDNIAKOV-DECOMPOSED STREAM vs. 55-SYLLABLE RAPA NUI CHANTS ===")
    ceipp_dir = os.path.join(SOURCES, "ceipp_25")
    corpus = {}
    for fn in sorted(os.listdir(ceipp_dir)):
        if fn.endswith(".html"):
            corpus[fn.split("_")[0]] = parse_ceipp_file_fixed(os.path.join(ceipp_dir, fn))

    # Build Pozdniakov-decomposed streams: (a) DEDUP_ALL, (b) DEDUP_CHANTS (excl. I, T, Gv)
    pozd_all_blocks, pozd_all_seq = [], []
    pozd_chant_blocks, pozd_chant_seq = [], []
    for tab in sorted(DEDUP_TABS):
        for l in corpus.get(tab, []):
            for b in l["blocks"]:
                dec = []
                for p in b.split("."):
                    _, d = decompose_pozdniakov(p)
                    dec.extend(d)
                pozd_all_blocks.append(dec)
                pozd_all_seq.extend(dec)
                if tab not in ("I", "T", "G"):
                    pozd_chant_blocks.append(dec)
                    pozd_chant_seq.extend(dec)

    # Project onto top-54 Pozdniakov core signs (collapsing tail to <RARE> OR filtering to top-54 bigrams)
    top54_all = {s for s, _ in collections.Counter(pozd_all_seq).most_common(54)}
    top54_chant = {s for s, _ in collections.Counter(pozd_chant_seq).most_common(54)}
    pozd_54_all = [s for s in pozd_all_seq if s in top54_all]
    pozd_54_chant = [s for s in pozd_chant_seq if s in top54_chant]

    # Build Rapa Nui chant syllable stream & word-blocks
    chants_p = os.path.join(SOURCES, "lab_unzipped/rongorongo-lab-main/data/rapanui_chants.txt")
    rn_word_blocks, rn_syll_seq = [], []
    with open(chants_p, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.strip().startswith("#"): continue
            for w in re.findall(r"[A-Za-zāēīōū'’]+", line.lower()):
                sy = syllabify_rapanui(w)
                if sy:
                    rn_word_blocks.append(sy)
                    rn_syll_seq.extend(sy)

    m_rn = cond_entropy(rn_syll_seq)
    m_p_all = cond_entropy(pozd_all_seq)
    m_p54_all = cond_entropy(pozd_54_all)
    m_p54_ch = cond_entropy(pozd_54_chant)

    print(f"Rapa Nui Chants (55 sylls):        {m_rn}")
    print(f"Pozdniakov DEDUP Full (410 signs): {m_p_all}")
    print(f"Pozdniakov Top-54 (DEDUP All):     {m_p54_all}")
    print(f"Pozdniakov Top-54 (Chant tabs):    {m_p54_ch}")

    # Zipf rank-frequency divergence (top 50 ranks)
    rn_top50 = [c for _, c in collections.Counter(rn_syll_seq).most_common(50)]
    p50 = [c for _, c in collections.Counter(pozd_54_chant).most_common(50)]
    rn_p = [c / sum(rn_top50) for c in rn_top50]
    rr_p = [c / sum(p50) for c in p50]
    zipf_jsd, zipf_l1 = jsd_l1(rn_p, rr_p)
    print(f"Top-50 Zipf Rank-Frequency Divergence (Pozdniakov Chant-tabs vs. RN Chants): JSD={zipf_jsd} bits, L1={zipf_l1}")

    # Positional divergence on top-15 ranks (standalone, initial, medial, final)
    rn_pos = positional_profile(rn_word_blocks)
    rr_pos = positional_profile(pozd_chant_blocks)
    rn_ranks = [s for s, _ in collections.Counter(rn_syll_seq).most_common(15)]
    rr_ranks = [s for s, _ in collections.Counter(pozd_chant_seq).most_common(15)]
    pos_jsds, pos_l1s = [], []
    for r_rn, r_rr in zip(rn_ranks, rr_ranks):
        j, l = jsd_l1(rn_pos[r_rn], rr_pos[r_rr])
        pos_jsds.append(j)
        pos_l1s.append(l)
    print(f"Top-15 Rank-Paired Positional Divergence (Pozdniakov Chant-tabs vs. RN Chants): mean JSD={sum(pos_jsds)/15:.4f} bits, mean L1={sum(pos_l1s)/15:.4f}")
    print("Top 5 positional comparison (alone, init, med, fin):")
    for idx in range(5):
        s_rr, s_rn = rr_ranks[idx], rn_ranks[idx]
        print(f"  Rank {idx+1}: RR '{s_rr:3s}'={[round(x,2) for x in rr_pos[s_rr]]} vs RN '{s_rn:3s}'={[round(x,2) for x in rn_pos[s_rn]]}")

    # =========================================================================
    # 2. HORLEY (2009) SCRIBAL CORRECTIONS & FLUXUS GLA10 BENCHMARKS
    # =========================================================================
    print("\n=== 2. HORLEY (2009) SCRIBAL CORRECTIONS (A, B, C) ===")
    hor_p = os.path.join(SOURCES, "horley_2009_carving_corrections.pdf")
    if os.path.exists(hor_p):
        r = PdfReader(hor_p)
        full_h = "\n".join((pg.extract_text() or "") for pg in r.pages)
        # Find concrete tablet/line mentions with 'correction', 'erased', 'over-carved', 'mistake', 'replaced', 'glyph'
        corr_sents = re.findall(r'[^.\n]*(?:correction|eras|mistake|replac|over-?carv|error|mis-?carv)[^.\n]*\.', full_h, re.I)
        print(f"Horley (2009): {len(r.pages)} pages, {len(corr_sents)} correction-related sentences found.")
        for s in corr_sents[:10]:
            s_clean = re.sub(r'\s+', ' ', s).strip()
            if len(s_clean) > 40:
                print(f"  - {s_clean[:180]}")

    print("\n=== 3. FLUXUS GLA10 RONGORONGO VALIDATION BENCHMARKS ===")
    flx_p = os.path.join(SOURCES, "fluxus_gla10_validation.pdf")
    if os.path.exists(flx_p):
        r = PdfReader(flx_p)
        print(f"Fluxus GLA10 PDF: {len(r.pages)} pages")
        # Scan for Rongorongo abstract/conclusions/table metrics
        rr_hits = []
        for i, pg in enumerate(r.pages):
            t = pg.extract_text() or ""
            if re.search(r'rongorongo', t, re.I) and re.search(r'abstract|conclusion|entropy|zipf|ttr|result|table|validat', t, re.I):
                rr_hits.append((i+1, re.sub(r'\s+', ' ', t).strip()[:320]))
        for pno, sn in rr_hits[:5]:
            print(f"  [p.{pno}] {sn}")

    # =========================================================================
    # 3. ROCHAL/RONGORONGO REMAINING STRUCTURAL REPORTS AUDIT
    # =========================================================================
    print("\n=== 4. ROCHAL/RONGORONGO REMAINING REPORTS AUDIT ===")
    rochal_out = os.path.join(SOURCES, "rochal_unzipped/rongorongo-main/out")
    rochal_digests = {}
    for fn in ["alternations_report.md", "attachments.md", "collocations.md", "chant.md"]:
        p = os.path.join(rochal_out, fn)
        if os.path.exists(p):
            txt = open(p, encoding="utf-8", errors="replace").read()
            lines = [l for l in txt.splitlines() if l.strip()]
            rochal_digests[fn] = "\n".join(lines[:14])
            print(f"\n--- rochal/{fn} ({len(lines)} lines) ---")
            print("\n".join(lines[:14]))

    out = {
        "pozdniakov_54_vs_rn_55": {
            "rn_chants": m_rn,
            "pozd_full": m_p_all,
            "pozd_54_all": m_p54_all,
            "pozd_54_chant": m_p54_ch,
            "zipf_top50_jsd": zipf_jsd,
            "zipf_top50_l1": zipf_l1,
            "pos_top15_mean_jsd": round(sum(pos_jsds)/15, 4),
            "pos_top15_mean_l1": round(sum(pos_l1s)/15, 4),
        },
        "rochal_digests": list(rochal_digests.keys()),
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved {OUT_JSON}")

if __name__ == "__main__":
    main()
