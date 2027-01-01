#!/usr/bin/env python3
"""
santiago_staff_hierarchy_audit.py
Deep structural dissection of the Santiago Staff (I) vs. Small Santiago (Gv)
and Honolulu (T) .76-segmented entries:
  1. Top-15 Slot-1 hubs and cumulative concentration (testing clan/mata-like
     8-10 hub partitioning).
  2. Exact extraction of all consecutive identical Slot-1 runs on I, plus a
     1,000x segment-order permutation null testing whether consecutive Slot-1
     grouping is intentional (clustered) vs. random.
  3. Full map of all vertical-bar (999) stanzas on I: length, .76 count,
     opening Slot-1 hub, dominant hub, and within-stanza hub purity.
"""
import os
import re
import json
import math
import random
import collections

SOURCES = os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources"))
CEIPP_DIR = os.path.join(SOURCES, "ceipp_25")
OUT_JSON = "results/SANTIAGO_STAFF_HIERARCHY_AUDIT.json"

from rapanui_lexicon_decipherment_audit import parse_ceipp_file_fixed

def extract_76_segments_with_lines(tab):
    fn = "C_mamari.html" if tab == "C" else f"{tab}_{tab.lower()}.html"
    lines = parse_ceipp_file_fixed(os.path.join(CEIPP_DIR, fn))
    segs = []
    cur = None
    for l in lines:
        if tab == "G" and not l["line_id"].startswith("Gv"):
            continue
        for b in l["blocks"]:
            atoms = [a for a in b.split(".") if a and a != "0"]
            if not atoms:
                continue
            if "76" in atoms:
                if cur is not None:
                    segs.append(cur)
                stem = ".".join(a for a in atoms if a != "76") or "76"
                cur = {"line": l["line_id"], "slot1": stem, "raw_slot1": b, "rest": []}
            else:
                if cur is not None:
                    cur["rest"].append(".".join(atoms))
    if cur is not None:
        segs.append(cur)
    return segs

def extract_vertical_bar_stanzas_I():
    """Parse raw I_i.html to locate exact vertical-bar (999 / |) stanza boundaries."""
    fp = os.path.join(CEIPP_DIR, "I_i.html")
    raw = open(fp, errors="ignore").read()
    # Extract CEIPP transliteration lines for I (Ia01..Ia14)
    stanzas = []
    cur_stanza = {"id": 1, "start_line": None, "blocks": [], "slot1_hubs": []}
    lines = parse_ceipp_file_fixed(fp)
    # Also scan raw HTML for 999 markers per line
    raw_lines = re.findall(r'(Ia\d+)[^<]*?([0-9.\-/:x?a-zA-Z\s]+)', re.sub(r'<[^>]+>', ' ', raw))
    # Use parsed lines + check raw 999 tokens directly from HTML lines
    bar_positions = []
    for m in re.finditer(r'<LI[^>]*>\s*<A[^>]*>(Ia\d{2})</A>(.*?)</LI>', raw, re.S | re.I):
        lid = m.group(1)
        body = re.sub(r'<[^>]+>', '', m.group(2))
        body = body.replace('\n', '').replace('\r', '')
        toks = re.split(r'[\s\-]+', body.strip())
        for tok in toks:
            if not tok:
                continue
            if "999" in tok or "|" in tok:
                if cur_stanza["blocks"]:
                    stanzas.append(cur_stanza)
                    cur_stanza = {"id": len(stanzas) + 1, "start_line": lid, "blocks": [], "slot1_hubs": []}
            else:
                atoms = [str(int(x)) for x in re.findall(r'\d+', tok) if int(x) != 0]
                if atoms:
                    if cur_stanza["start_line"] is None:
                        cur_stanza["start_line"] = lid
                    cur_stanza["blocks"].append(".".join(atoms))
                    if "76" in atoms:
                        stem = ".".join(a for a in atoms if a != "76") or "76"
                        cur_stanza["slot1_hubs"].append(stem)
    if cur_stanza["blocks"]:
        stanzas.append(cur_stanza)
    return stanzas

def gini(counts):
    vals = sorted(counts)
    n = len(vals)
    if n == 0 or sum(vals) == 0:
        return 0.0
    cum = sum((i + 1) * v for i, v in enumerate(vals))
    return (2 * cum) / (n * sum(vals)) - (n + 1) / n

def analyze_staff():
    segs_I = extract_76_segments_with_lines("I")
    segs_G = extract_76_segments_with_lines("G")
    segs_T = extract_76_segments_with_lines("T")

    s1_I = [s["slot1"] for s in segs_I]
    c1_I = collections.Counter(s1_I)
    n_I = len(s1_I)

    # Top-15 hubs & cumulative share at 5, 8, 10, 15
    top15 = c1_I.most_common(15)
    cum_shares = {}
    for k in (5, 8, 10, 15, 20):
        cum_shares[f"top_{k}"] = round(sum(c for _, c in c1_I.most_common(k)) / max(1, n_I), 4)

    # Consecutive identical Slot-1 runs
    runs = []
    i = 0
    while i < n_I:
        j = i
        while j + 1 < n_I and s1_I[j + 1] == s1_I[i]:
            j += 1
        if j > i:
            runs.append({
                "line": segs_I[i]["line"],
                "hub": s1_I[i],
                "run_len": j - i + 1,
                "entries": [segs_I[k]["rest"][:3] for k in range(i, j + 1)],
            })
        i = j + 1
    obs_consec = sum(1 for k in range(n_I - 1) if s1_I[k] == s1_I[k + 1])

    # 1,000x permutation null for consecutive identical Slot-1 clustering
    rng = random.Random(42)
    perm_s1 = s1_I[:]
    null_consec = []
    for _ in range(1000):
        rng.shuffle(perm_s1)
        null_consec.append(sum(1 for k in range(n_I - 1) if perm_s1[k] == perm_s1[k + 1]))
    null_mu = sum(null_consec) / len(null_consec)
    null_sd = math.sqrt(sum((x - null_mu) ** 2 for x in null_consec) / len(null_consec)) or 1e-9
    z_consec = (obs_consec - null_mu) / null_sd
    emp_p_consec = (sum(1 for x in null_consec if x >= obs_consec) + 1) / 1001.0

    # Vertical-bar stanzas on I
    stanzas = extract_vertical_bar_stanzas_I()
    stanza_summary = []
    for st in stanzas:
        hc = collections.Counter(st["slot1_hubs"])
        dom_hub, dom_c = hc.most_common(1)[0] if hc else ("none", 0)
        stanza_summary.append({
            "stanza_id": st["id"],
            "start_line": st["start_line"],
            "n_blocks": len(st["blocks"]),
            "n_76_entries": len(st["slot1_hubs"]),
            "unique_hubs": len(hc),
            "opening_hub": st["slot1_hubs"][0] if st["slot1_hubs"] else None,
            "dominant_hub": dom_hub,
            "dominant_hub_share": round(dom_c / max(1, len(st["slot1_hubs"])), 3),
        })

    # Compare Gini across I, Gv, T
    gini_comp = {
        "I": round(gini(list(c1_I.values())), 4),
        "Gv": round(gini(list(collections.Counter(s["slot1"] for s in segs_G).values())), 4),
        "T": round(gini(list(collections.Counter(s["slot1"] for s in segs_T).values())), 4),
    }

    print(f"=== SANTIAGO STAFF (I) HIERARCHY & CLAN/ROSTER AUDIT (N={n_I} .76 entries, {len(c1_I)} unique hubs) ===")
    print("  Cumulative Slot-1 hub share:", cum_shares, "| Gini(I/Gv/T):", gini_comp)
    print("  Top 10 Slot-1 hubs on I:", top15[:10])
    print(f"  Consecutive identical Slot-1 repeats: obs={obs_consec} vs null={null_mu:.2f} +/- {null_sd:.2f} "
          f"(Z={z_consec:+.2f}, emp_p={emp_p_consec:.4f}, {len(runs)} runs)")
    print(f"  Top 8 consecutive runs:")
    for r in sorted(runs, key=lambda x: -x["run_len"])[:8]:
        print(f"    {r['line']} hub={r['hub']:>8s} len={r['run_len']} | entries={r['entries']}")
    print(f"\n  Vertical-bar (999) stanzas on I: {len(stanza_summary)} stanzas")
    for st in stanza_summary[:15]:
        print(f"    S{st['stanza_id']:02d} ({st['start_line']}): {st['n_blocks']:3d} blks, {st['n_76_entries']:2d} .76-entries, "
              f"uniq={st['unique_hubs']:2d}, open={st['opening_hub']}, dom={st['dominant_hub']}({st['dominant_hub_share']*100:.0f}%)")

    out = {
        "n_entries_I": n_I,
        "unique_hubs_I": len(c1_I),
        "cumulative_hub_shares": cum_shares,
        "gini_I_Gv_T": gini_comp,
        "top15_hubs_I": top15,
        "consecutive_slot1_clustering": {
            "obs": obs_consec,
            "null_mean": round(null_mu, 2),
            "null_sd": round(null_sd, 2),
            "z_score": round(z_consec, 2),
            "emp_p": round(emp_p_consec, 4),
            "n_runs": len(runs),
            "runs": runs,
        },
        "vertical_bar_stanzas_I": stanza_summary,
    }
    os.makedirs(os.path.dirname(OUT_JSON) or ".", exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved -> {OUT_JSON}")

if __name__ == "__main__":
    analyze_staff()
