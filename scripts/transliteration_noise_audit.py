#!/usr/bin/env python3
"""
transliteration_noise_audit.py
------------------------------
Wave-3C Multi-Transliteration Noise Audit (CEIPP vs. Ferrara 3D vs. rongopy vs. Horley):
  1. Tablet D (Echancree) Ground-Truth Audit:
     Compares CEIPP (D_d.html) against Ferrara et al. (2022, DSH 37(2):497-518)
     sub-millimetre 3D-verified transcription (tablets_echancree.json) line-by-line
     and sign-by-sign.
  2. 13-Tablet Cross-Corpus Audit (A,B,C,D,E,G,H,K,N,P,Q,R,S):
     Compares CEIPP HTML transliterations against rongopy (tablets_simple.json)
     on total token counts, inventory size, and orthographic-school allograph
     ratios (400/(400+600), 200/(200+300), 6/(6+64)) to verify that Wave-2B's
     scribal-school split is NOT a modern transliteration artifact.
  3. Santiago Staff (I) CEIPP vs. de Souza (2025) Horley Encoding (I.csv):
     Measures inventory compression, token counts, and .76 hub stability between
     raw CEIPP Barthel and Horley-normalized encoding.

Usage:
  RONGORONGO_DATA_DIR=path/to/sources python3 scripts/transliteration_noise_audit.py
"""
import collections
import csv
import io
import json
import os
import re
import zipfile

from phonetic_complement_and_rebus_audit import (
    CEIPP_DIR,
    parse_ceipp_file_fixed,
)
DATA_DIR = os.path.dirname(CEIPP_DIR)


def clean_num(tok: str) -> str:
    m = re.match(r"^0*(\d+)", tok.strip().replace("?", "").replace("!", "").replace("*", ""))
    return m.group(1) if m else ""


def ratio(a: int, b: int):
    return round(a / (a + b), 3) if (a + b) > 0 else None


def audit_echancree_3d():
    """Compare CEIPP D_d.html vs Ferrara et al. (2022) 3D-verified tablets_echancree.json."""
    fp_3d = os.path.join(DATA_DIR, "lab_unzipped", "rongorongo-lab-main", "data", "tablets_echancree.json")
    fp_ceipp = os.path.join(CEIPP_DIR, "D_d.html")
    if not os.path.exists(fp_3d) or not os.path.exists(fp_ceipp):
        return {"error": "missing D files"}

    d3 = json.loads(open(fp_3d, encoding="utf-8").read())["D"]
    c_lines = parse_ceipp_file_fixed(fp_ceipp)

    # Extract atoms per line for both
    c_atoms_all = []
    c_by_line = {}
    for l in c_lines:
        # Normalize Dr01 -> Dr1, Dv01 -> Dv1
        lid = re.sub(r"([rvab])0+(\d)", r"\1\2", l["line_id"])
        atoms = [a for b in l["blocks"] for a in b.split(".") if a and a != "0"]
        c_by_line[lid] = atoms
        c_atoms_all.extend(atoms)

    f_atoms_all = []
    f_by_line = {}
    for lid, seq in d3.items():
        if isinstance(seq, str):
            toks = [clean_num(t) for t in re.split(r"[\s\-.:/]+", seq) if clean_num(t)]
        elif isinstance(seq, list):
            toks = [clean_num(str(t)) for t in seq if clean_num(str(t))]
        else:
            continue
        toks = [t for t in toks if t != "0"]
        lid_n = re.sub(r"([rvab])0+(\d)", r"\1\2", lid)
        f_by_line[lid_n] = toks
        f_atoms_all.extend(toks)

    c_cnt = collections.Counter(c_atoms_all)
    f_cnt = collections.Counter(f_atoms_all)
    shared_types = set(c_cnt) & set(f_cnt)
    union_types = set(c_cnt) | set(f_cnt)

    # L1 distribution overlap (1 - 0.5 * L1) on normalized sign frequencies
    nc, nf = sum(c_cnt.values()), sum(f_cnt.values())
    l1 = sum(abs(c_cnt[s] / max(1, nc) - f_cnt[s] / max(1, nf)) for s in union_types)
    overlap = 1.0 - 0.5 * l1

    # Check key allograph ratios on D in both corpora
    ratios = {
        "ceipp_400_600": ratio(c_cnt["400"], c_cnt["600"]),
        "ferrara3d_400_600": ratio(f_cnt["400"], f_cnt["600"]),
        "ceipp_200_300": ratio(c_cnt["200"], c_cnt["300"]),
        "ferrara3d_200_300": ratio(f_cnt["200"], f_cnt["300"]),
        "ceipp_6_64": ratio(c_cnt["6"], c_cnt["64"]),
        "ferrara3d_6_64": ratio(f_cnt["6"], f_cnt["64"]),
    }
    return {
        "ceipp_lines": len(c_by_line),
        "ferrara3d_lines": len(f_by_line),
        "ceipp_atoms": nc,
        "ferrara3d_atoms": nf,
        "ceipp_unique_signs": len(c_cnt),
        "ferrara3d_unique_signs": len(f_cnt),
        "type_jaccard": round(len(shared_types) / max(1, len(union_types)), 4),
        "freq_overlap_1_minus_halfL1": round(overlap, 4),
        "allograph_ratios": ratios,
    }


def audit_ceipp_vs_rongopy_13():
    """Compare CEIPP vs rongopy tablets_simple.json across all 13 shared tablets."""
    fp_rp = os.path.join(DATA_DIR, "lab_unzipped", "rongorongo-lab-main", "data", "tablets_simple.json")
    if not os.path.exists(fp_rp):
        return {"error": "missing tablets_simple.json"}
    rp = json.loads(open(fp_rp, encoding="utf-8").read())

    rows = []
    max_school_deltas = {"400_600": [], "200_300": [], "6_64": []}
    for tab in sorted(rp.keys()):
        fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
        fp = os.path.join(CEIPP_DIR, fn)
        if not os.path.exists(fp):
            continue
        c_atoms = [a for l in parse_ceipp_file_fixed(fp) for b in l["blocks"] for a in b.split(".") if a and a != "0"]
        r_atoms = []
        for lid, seq in rp[tab].items():
            for t in re.split(r"[\s\-.:/]+", str(seq)):
                cn = clean_num(t)
                if cn and cn != "0":
                    r_atoms.append(cn)

        cc, rc = collections.Counter(c_atoms), collections.Counter(r_atoms)
        nc, nr = len(c_atoms), len(r_atoms)
        u = set(cc) | set(rc)
        ov = 1.0 - 0.5 * sum(abs(cc[s] / max(1, nc) - rc[s] / max(1, nr)) for s in u)

        c46, r46 = ratio(cc["400"], cc["600"]), ratio(rc["400"], rc["600"])
        c23, r23 = ratio(cc["200"], cc["300"]), ratio(rc["200"], rc["300"])
        c664, r664 = ratio(cc["6"], cc["64"]), ratio(rc["6"], rc["64"])
        if c46 is not None and r46 is not None:
            max_school_deltas["400_600"].append(abs(c46 - r46))
        if c23 is not None and r23 is not None:
            max_school_deltas["200_300"].append(abs(c23 - r23))
        if c664 is not None and r664 is not None:
            max_school_deltas["6_64"].append(abs(c664 - r664))

        rows.append({
            "tablet": tab,
            "ceipp_atoms": nc,
            "rongopy_atoms": nr,
            "freq_overlap": round(ov, 4),
            "r400_600": [c46, r46],
            "r200_300": [c23, r23],
            "r6_64": [c664, r664],
        })

    mean_ov = round(sum(r["freq_overlap"] for r in rows) / max(1, len(rows)), 4)
    mean_deltas = {k: round(sum(v) / max(1, len(v)), 4) for k, v in max_school_deltas.items()}
    return {
        "n_tablets": len(rows),
        "mean_freq_overlap": mean_ov,
        "mean_allograph_ratio_abs_delta": mean_deltas,
        "per_tablet": rows,
    }


def audit_i_ceipp_vs_desouza_horley():
    """Compare CEIPP I_i.html vs de Souza (2025) Horley-encoded I.csv."""
    # Locate santiago-staff-master.zip relative to DATA_DIR or parent workspace
    zfp = os.environ.get("SANTIAGO_ZIP")
    if not zfp or not os.path.exists(zfp):
        cur = os.path.abspath(DATA_DIR)
        for _ in range(7):
            for sub in ("santiago-staff-master.zip", os.path.join("sources", "santiago-staff-master.zip"),
                        os.path.join("user_uploaded_files", "ttl=63d", "user_uploaded", "santiago-staff-master.zip")):
                cand = os.path.join(cur, sub)
                if os.path.exists(cand):
                    zfp = cand
                    break
            if zfp and os.path.exists(zfp):
                break
            cur = os.path.dirname(cur)
    if not zfp:
        return {"skipped": "santiago-staff-master.zip not found"}

    c_atoms = [a for l in parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, "I_i.html"))
               for b in l["blocks"] for a in b.split(".") if a and a != "0"]
    with zipfile.ZipFile(zfp) as zf:
        imem = next((n for n in zf.namelist() if n.endswith("I.csv")), None)
        if not imem:
            return {"skipped": "I.csv not inside zip"}
        raw = zf.read(imem).decode("utf-8", "ignore")

    h_atoms = []
    for row in csv.reader(io.StringIO(raw)):
        for cell in row:
            for t in re.split(r"[\s\-.:/]+", cell):
                cn = clean_num(t)
                if cn and cn != "0":
                    h_atoms.append(cn)

    cc, hc = collections.Counter(c_atoms), collections.Counter(h_atoms)
    return {
        "ceipp_I_atoms": len(c_atoms),
        "ceipp_I_unique_signs": len(cc),
        "ceipp_I_76_count": cc["76"],
        "horley_I_atoms": len(h_atoms),
        "horley_I_unique_signs": len(hc),
        "horley_I_76_count": hc["76"],
        "inventory_compression_pct": round(100 * (1 - len(hc) / max(1, len(cc))), 2),
        "ceipp_I_top5": cc.most_common(5),
        "horley_I_top5": hc.most_common(5),
    }


def main():
    d3 = audit_echancree_3d()
    rp13 = audit_ceipp_vs_rongopy_13()
    ih = audit_i_ceipp_vs_desouza_horley()

    print("=== WAVE-3C: MULTI-TRANSLITERATION NOISE AUDIT ===")
    print(f"1. Tablet D (CEIPP vs Ferrara 2022 3D-verified): {d3}")
    print(f"2. 13 Tablets (CEIPP vs rongopy): n={rp13.get('n_tablets')} | mean_freq_overlap={rp13.get('mean_freq_overlap')} | mean_allograph_deltas={rp13.get('mean_allograph_ratio_abs_delta')}")
    print(f"3. Santiago Staff I (CEIPP vs de Souza Horley I.csv): {ih}")

    os.makedirs("results", exist_ok=True)
    out = {
        "echancree_ceipp_vs_ferrara3d": d3,
        "tablets13_ceipp_vs_rongopy": rp13,
        "santiago_I_ceipp_vs_desouza_horley": ih,
    }
    out_fp = "results/TRANSLITERATION_NOISE_AUDIT.json"
    with open(out_fp, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved -> {out_fp}")


if __name__ == "__main__":
    main()
