#!/usr/bin/env python3
"""
fsu_papers_audit.py
-------------------
Tests concrete, falsifiable predictions extracted from the newly uploaded FSU
Library papers against DEDUP_10 + UNIQUE_TYPES + Fwd vs. Bwd controls:
  1. Davletshin (2012, JPS 121:243-274):
     - Reduplication (AA, AAA, AAAA, ABAB) test for proposed syllabic signs
       (4, 200, 300) vs. proposed word-signs (63, 280, 22) vs. Crescent (40/41/42).
     - Optional complementation rate of Crescent (40/41/42) + Standing Man (200/300).
  2. de Souza (2025, DSH 40:1126-1142):
     - Evaluates his 10 explicit logographic/name proposals (76=ure, 600=manu,
       430=moa, 10=tuu, 71=pua, 70=vai, 59=atua, 790=patuki, 87=ao, 700=ika)
       against DEDUP_10 Fwd vs. Bwd kaikai alignment + 500x permutation null.
  3. Lastilla, Ravanelli, Valerio & Ferrara (2022, DSH 37:497-516):
     - Runs HEAD->SUFF and 4-slot order directly on their 3D-verified Tablet D
       transcription (Da1-Da8, Db1-Db6, pp. 509-510) vs. rongopy D.csv.
"""
import collections
import json
import math
import random
import re
import zipfile

DEDUP_10 = ["A", "B", "C", "D", "E", "G", "H", "N", "R", "S"]
ZIP_PATH = "artifacts/file_generation/ttl=63d/intermediate/rongopy_master.zip"

# Lastilla et al. (2022, pp. 509-510) 3D-verified Tablet D transcription
TABLET_D_3D = {
    "Da1": "2.1.6-381-700-208-7y-7-94-207-63.207s-734-204-5f-522f-99",
    "Da2": "60-78-306y-56-460.90-590V.s-205-75.300y.301s-441.95x.3-445.107.1-594-284-605-5.225-6",
    "Da3": "600-42:200.41-610-2-200.52x-600-2-200.52x.52-600-460-200.52x.69-600-200.52x.69-200.52x-600",
    "Da4": "7-371.61-700-207-7-2V-700-73.64-52x.590.52x-6x.206s-42:2-73.6-590.52-204-34-370.1",
    "Da5": "380y-2V.3-730-1.400-1-700-400-93-1.380y-2V.3-730-93-20cfy-20bfy-2-1-2V-381-20dy-37",
    "Da6": "59-470-3.3.52-50-1.6-38-20.78-400-50-700.240-700-243-7-60",
    "Da7": "202-95-94a-81-450-526-739-301y.6-83-590.61-607-206-739-605",
    "Da8": "2-2.2-3.6-84",
    "Db1": "246-1-200.52-371-371-306.56-41-3.2-464-2-68-464-2-3",
    "Db2": "590.56-25.10-9.6.3-606s.3-82.6.3-670.3-93f.93f-606s-73.6-8-59.6-520f",
    "Db3": "383-383-13.6.74-1.63-1.63-7.3-4.6-4.94a-2-2-280.63-12-93-200",
    "Db4": "1-381-630-50-50-1-700.244-700.244-240.8-240.8-22-7-600-7.10",
    "Db5": "522f.700-2.9-200.524f.78-6-700:6-622-381-1-8-40V-8-69.108-445-445",
    "Db6": "244-55-9-44-608V-6-7-600-7-68-234-93f-42:9-22f",
}

SLOT_MAP = {
    "6": 2, "10": 2, "61": 2, "62": 2,
    "3": 3, "76": 3, "5": 3, "74": 3, "711": 3, "8": 3, "52": 3, "63": 3, "37": 3, "77": 3,
}
SUFFIX_SET = set(SLOT_MAP.keys())


def clean_atom(tok: str) -> str:
    m = re.match(r"^0*(\d+)", tok.replace("!", "").replace("?", "").replace("*", "").strip())
    return m.group(1) if m else ""


def load_dedup10():
    lines = []
    with zipfile.ZipFile(ZIP_PATH) as zf:
        for tid in DEDUP_10:
            raw = zf.read(f"rongopy-master/ga_lstm/tablets/raw/{tid}.csv").decode("utf-8", "replace")
            for row in raw.splitlines():
                if "," not in row:
                    continue
                _, seq = row.split(",", 1)
                blks = []
                for blk in seq.strip().split("-"):
                    atoms = [clean_atom(a) for a in re.split(r"[.:]+", blk) if clean_atom(a)]
                    atoms = [a for a in atoms if a != "0"]
                    if atoms:
                        blks.append(atoms)
                if blks:
                    lines.append((tid, blks))
    return lines


def load_kaikai():
    uni = collections.Counter()
    bi = collections.Counter()
    with zipfile.ZipFile(ZIP_PATH) as zf:
        for fn in ("barthel.txt", "blixen.txt", "fischer.txt"):
            txt = zf.read(f"rongopy-master/rapa_nui_texts/{fn}").decode("utf-8", "replace")
            for line in txt.splitlines():
                if not line.strip() or line.startswith("["):
                    continue
                words = [re.sub(r"[^a-z]", "", w.lower()) for w in line.split()]
                words = [w for w in words if w]
                for w in words:
                    uni[w] += 1
                for i in range(len(words) - 1):
                    bi[(words[i], words[i + 1])] += 1
    return uni, bi


def audit_davletshin_2012(lines):
    targets = ["4", "200", "300", "63", "280", "22", "40", "41", "42"]
    counts = collections.Counter()
    aa = collections.Counter()
    aaa = collections.Counter()
    abab = collections.Counter()
    crescent_next = collections.Counter()
    crescents = {"40", "41", "42"}

    for _, blks in lines:
        seq = [a for b in blks for a in b]
        for i, a in enumerate(seq):
            counts[a] += 1
            if i + 1 < len(seq):
                if a in crescents:
                    crescent_next[seq[i + 1]] += 1
                if seq[i + 1] == a:
                    aa[a] += 1
            if i + 2 < len(seq) and seq[i + 1] == a and seq[i + 2] == a:
                aaa[a] += 1
            if i + 3 < len(seq) and seq[i + 2] == a and seq[i + 3] == seq[i + 1] and seq[i + 1] != a:
                abab[a] += 1

    print("=== 1. DAVLETSHIN (2012) REDUPLICATION & COMPLEMENT CHECK (DEDUP_10) ===")
    for s in targets:
        print(f"  Sign {s:>3s}: freq={counts[s]:4d} | AA={aa[s]:3d} | AAA+={aaa[s]:2d} | ABAB={abab[s]:2d}")
    tot_c = sum(crescent_next.values())
    man_after_c = crescent_next["200"] + crescent_next["300"]
    print(f"  After Crescent (40/41/42): total={tot_c}, followed by 200/300={man_after_c} ({100*man_after_c/tot_c:.1f}%), top next={crescent_next.most_common(6)}")


def audit_desouza_2025(lines, k_uni, k_bi, n_perm=500, seed=42):
    mapping = {
        "76": "ure", "600": "manu", "430": "moa", "10": "tuu",
        "71": "pua", "70": "vai", "59": "atua", "790": "patuki",
        "87": "ao", "700": "ika",
    }
    V = len(k_uni)

    def score(mp):
        def run_dir(rev=False):
            ll = 0.0
            n = 0
            hits = 0
            for _, blks in lines:
                seq = [a for b in blks for a in b]
                if rev:
                    seq = list(reversed(seq))
                mseq = [mp.get(a) for a in seq]
                for i in range(len(mseq) - 1):
                    w1, w2 = mseq[i], mseq[i + 1]
                    if w1 and w2:
                        n += 1
                        c = k_bi.get((w1, w2), 0)
                        if c > 0:
                            hits += 1
                        ll += math.log2((c + 0.1) / (k_uni.get(w1, 0) + 0.1 * V))
            return (ll / n if n else 0.0), hits, n
        f_ll, f_h, n = run_dir(False)
        b_ll, b_h, _ = run_dir(True)
        return f_ll, b_ll, f_ll - b_ll, f_h, b_h, n

    f_ll, b_ll, delta, f_h, b_h, n = score(mapping)
    rng = random.Random(seed)
    keys = list(mapping.keys())
    vals = list(mapping.values())
    ge = 0
    for _ in range(n_perm):
        rng.shuffle(vals)
        _, _, d, _, _, _ = score(dict(zip(keys, vals)))
        if d >= delta:
            ge += 1
    p = (ge + 1) / (n_perm + 1)
    print("\n=== 2. DE SOUZA (2025) 10 LOGOGRAPHIC/NAME PROPOSALS (DEDUP_10 vs KAIKAI) ===")
    print(f"  Mapped adjacent pairs={n} | Fwd LL={f_ll:.4f} (hits={f_h}) | Bwd LL={b_ll:.4f} (hits={b_h}) | Fwd-Bwd={delta:+.4f} | perm_p={p:.4f}")


def audit_lastilla_3d_tablet_d():
    hs_ok = hs_viol = 0
    slot_ok = slot_viol = 0
    geo_ok = geo_viol = 0
    uniq_blocks = set()
    uniq_hs_ok = uniq_hs_viol = 0

    for lid, seq in TABLET_D_3D.items():
        for blk in seq.split("-"):
            atoms = [clean_atom(a) for a in re.split(r"[.:]+", blk) if clean_atom(a)]
            if len(atoms) < 2:
                continue
            bkey = ".".join(atoms)
            is_new = bkey not in uniq_blocks
            uniq_blocks.add(bkey)
            for i in range(len(atoms) - 1):
                a, b = atoms[i], atoms[i + 1]
                a_suf = a in SUFFIX_SET
                b_suf = b in SUFFIX_SET
                if (not a_suf) and b_suf:
                    hs_ok += 1
                    if is_new:
                        uniq_hs_ok += 1
                    if int(a) <= 99 and int(b) <= 99:
                        geo_ok += 1
                elif a_suf and (not b_suf):
                    hs_viol += 1
                    if is_new:
                        uniq_hs_viol += 1
                    if int(a) <= 99 and int(b) <= 99:
                        geo_viol += 1
                if a in SLOT_MAP and b in SLOT_MAP and SLOT_MAP[a] != SLOT_MAP[b]:
                    if SLOT_MAP[a] < SLOT_MAP[b]:
                        slot_ok += 1
                    else:
                        slot_viol += 1

    print("\n=== 3. LASTILLA ET AL. (2022) 3D-SCANNED TABLET D GRAMMAR VERIFICATION ===")
    print(f"  HEAD->SUFF tokens: {hs_ok}/{hs_ok+hs_viol} = {100*hs_ok/(hs_ok+hs_viol):.1f}% (ok={hs_ok}, viol={hs_viol})")
    print(f"  HEAD->SUFF unique: {uniq_hs_ok}/{uniq_hs_ok+uniq_hs_viol} = {100*uniq_hs_ok/(uniq_hs_ok+uniq_hs_viol):.1f}% (ok={uniq_hs_ok}, viol={uniq_hs_viol})")
    print(f"  Pure GEO->GEO:     {geo_ok}/{geo_ok+geo_viol} = {100*geo_ok/(geo_ok+geo_viol):.1f}% (ok={geo_ok}, viol={geo_viol})")
    print(f"  Slot 2->3 order:   {slot_ok}/{slot_ok+slot_viol} = {100*slot_ok/(slot_ok+slot_viol):.1f}% (ok={slot_ok}, viol={slot_viol})")


def main():
    lines = load_dedup10()
    k_uni, k_bi = load_kaikai()
    audit_davletshin_2012(lines)
    audit_desouza_2025(lines, k_uni, k_bi)
    audit_lastilla_3d_tablet_d()


if __name__ == "__main__":
    main()
