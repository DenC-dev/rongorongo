#!/usr/bin/env python3
"""
ceipp_26_substitution_miner.py
Parses all 26 CEIPP Rongorongo transliteration files (A-Z), runs a 4-anchor
parallel substitution miner (1<->1, 1<->2, 0<->1) across the entire surviving
corpus, checks newly added objects (F, J, L, M, O, T, U, V, W, X, Y, Z), and
audits Davletshin (2012) title/076 and syllabic equations across all 26 texts.
"""
import os
import re
import json
import collections

CEIPP_DIR = os.path.join(os.environ.get("RONGORONGO_DATA_DIR", os.path.join("data", "sources")), "ceipp_25")
OUT_JSON = "results/CEIPP_26_SUBSTITUTIONS.json"

EXISTING_14 = {"A", "B", "C", "D", "E", "G", "H", "I", "K", "N", "P", "Q", "R", "S"}

def clean_atom(tok: str) -> str:
    """Normalize a Barthel atom like '006x?' -> '6', '200a!' -> '200'."""
    m = re.match(r'^0*(\d+)', tok)
    if not m:
        return ""
    num = m.group(1)
    if num in ("0", "00", "000", "999"):
        return "0"
    return num

def normalize_block(block: str) -> str:
    """Normalize a compound block like '050.010.037x' -> '50.10.37'."""
    # Remove uncertainty/damage suffixes and parentheses
    b = re.sub(r'[!?*()<>\[\]]', '', block)
    parts = [p for p in re.split(r'[.:/]', b) if p]
    atoms = [clean_atom(p) for p in parts]
    atoms = [a for a in atoms if a and a != "0"]
    return ".".join(atoms)

def parse_ceipp_file(path: str):
    """Extract ordered line records and block/atom sequences from a CEIPP HTML file."""
    with open(path, encoding="utf-8", errors="replace") as f:
        html = f.read()
    # Strip tags, preserve line breaks
    txt = re.sub(r'<br\s*/?>', '\n', html, flags=re.I)
    txt = re.sub(r'</(p|div|tr|li|h\d)>', '\n', txt, flags=re.I)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    txt = re.sub(r'&nbsp;', ' ', txt)
    lines = []
    # Match lines starting with tablet line ID like Aa01, Br02, Ca01, Fa02, Ta01, etc.
    line_pat = re.compile(r'^\s*([A-Z][a-z]?\d{1,2})\s+(.*)$')
    current_id = None
    current_buf = []
    for raw in txt.splitlines():
        s = raw.strip()
        if not s:
            continue
        m = line_pat.match(s)
        if m:
            if current_id and current_buf:
                lines.append((current_id, " ".join(current_buf)))
            current_id = m.group(1)
            current_buf = [m.group(2)]
        elif current_id and re.search(r'\d{2,3}-\d{2,3}|\d{2,3}\.\d{2,3}', s):
            # Continuation line of glyph codes
            current_buf.append(s)
    if current_id and current_buf:
        lines.append((current_id, " ".join(current_buf)))

    parsed_lines = []
    for lid, content in lines:
        # Remove gap annotations like (10-20)!* or (2-3)
        content_clean = re.sub(r'\([^)]*\)[!?*]*', ' ', content)
        # Split on whitespace or hyphens between blocks
        raw_blocks = re.split(r'[\s\-]+', content_clean)
        blocks = []
        atoms = []
        for rb in raw_blocks:
            rb = rb.strip()
            if not rb:
                continue
            nb = normalize_block(rb)
            if nb:
                blocks.append(nb)
                atoms.extend(nb.split("."))
        if blocks:
            parsed_lines.append({"line_id": lid, "blocks": blocks, "atoms": atoms})
    return parsed_lines

def mine_substitutions(corpus_seqs, unit_key="blocks"):
    """
    4-anchor exact-flank substitution miner:
    For every position i, context key = (seq[i-2], seq[i-1], seq[i+k], seq[i+k+1])
    where k in {0 (deletion/insertion), 1 (single unit), 2 (bigram)}.
    """
    ctx_map = collections.defaultdict(list)
    for tab, lid, seq in corpus_seqs:
        n = len(seq)
        for i in range(2, n - 2):
            L = (seq[i-2], seq[i-1])
            # k = 0 (empty slot between i-1 and i)
            if i + 1 < n:
                R0 = (seq[i], seq[i+1])
                ctx_map[(L, R0)].append((tab, lid, i, ()))
            # k = 1
            if i + 2 < n:
                R1 = (seq[i+1], seq[i+2])
                ctx_map[(L, R1)].append((tab, lid, i, (seq[i],)))
            # k = 2
            if i + 3 < n:
                R2 = (seq[i+2], seq[i+3])
                ctx_map[(L, R2)].append((tab, lid, i, (seq[i], seq[i+1])))

    sub_1_1 = collections.defaultdict(set)
    sub_1_2 = collections.defaultdict(set)
    ins_0_1 = collections.defaultdict(set)

    for ctx, occs in ctx_map.items():
        # Group distinct payloads per context
        by_payload = collections.defaultdict(set)
        for tab, lid, idx, payload in occs:
            by_payload[payload].add(tab)
        payloads = list(by_payload.keys())
        if len(payloads) < 2:
            continue
        ctx_str = f"{ctx[0][0]}-{ctx[0][1]} _ {ctx[1][0]}-{ctx[1][1]}"
        for a_i in range(len(payloads)):
            for b_i in range(a_i + 1, len(payloads)):
                p1, p2 = payloads[a_i], payloads[b_i]
                tabs_pair = tuple(sorted(by_payload[p1] | by_payload[p2]))
                # Record context frame + tablets involved
                if len(p1) == 1 and len(p2) == 1:
                    pair = tuple(sorted([p1[0], p2[0]]))
                    sub_1_1[pair].add((ctx_str, tabs_pair))
                elif (len(p1) == 1 and len(p2) == 2) or (len(p1) == 2 and len(p2) == 1):
                    single = p1[0] if len(p1) == 1 else p2[0]
                    bigram = "-".join(p2) if len(p1) == 1 else "-".join(p1)
                    sub_1_2[(single, bigram)].add((ctx_str, tabs_pair))
                elif (len(p1) == 0 and len(p2) == 1) or (len(p1) == 1 and len(p2) == 0):
                    ins = p2[0] if len(p1) == 0 else p1[0]
                    ins_0_1[ins].add((ctx_str, tabs_pair))

    return sub_1_1, sub_1_2, ins_0_1

def main():
    corpus = {}
    summary = {}
    all_block_seqs = []
    all_atom_seqs = []

    for fn in sorted(os.listdir(CEIPP_DIR)):
        if not fn.endswith(".html"):
            continue
        tab = fn.split("_")[0]
        parsed = parse_ceipp_file(os.path.join(CEIPP_DIR, fn))
        corpus[tab] = parsed
        n_blocks = sum(len(l["blocks"]) for l in parsed)
        n_atoms = sum(len(l["atoms"]) for l in parsed)
        # Count sign 76
        c76 = sum(l["atoms"].count("76") for l in parsed)
        summary[tab] = {
            "lines": len(parsed),
            "blocks": n_blocks,
            "atoms": n_atoms,
            "sign_76_count": c76,
            "sign_76_pct": round(100.0 * c76 / n_atoms, 2) if n_atoms else 0.0,
            "is_new_object": tab not in EXISTING_14,
        }
        for l in parsed:
            all_block_seqs.append((tab, l["line_id"], l["blocks"]))
            all_atom_seqs.append((tab, l["line_id"], l["atoms"]))

    tot_blocks = sum(v["blocks"] for v in summary.values())
    tot_atoms = sum(v["atoms"] for v in summary.values())
    new_blocks = sum(v["blocks"] for v in summary.values() if v["is_new_object"])
    new_atoms = sum(v["atoms"] for v in summary.values() if v["is_new_object"])

    print(f"Parsed {len(corpus)} CEIPP objects: {tot_blocks} blocks, {tot_atoms} atoms total.")
    print(f"Newly added 12 objects (not in 14-tablet set): {new_blocks} blocks, {new_atoms} atoms.")
    print("\nPer-object inventory (new objects marked *):")
    for tab in sorted(summary):
        s = summary[tab]
        mark = "*" if s["is_new_object"] else " "
        print(f"  {tab}{mark}: {s['lines']:3d} lines | {s['blocks']:4d} blocks | {s['atoms']:4d} atoms | sign 76: {s['sign_76_count']:3d} ({s['sign_76_pct']:5.2f}%)")

    # Mine substitutions on blocks and atoms
    b_11, b_12, b_01 = mine_substitutions(all_block_seqs, "blocks")
    a_11, a_12, a_01 = mine_substitutions(all_atom_seqs, "atoms")

    print(f"\n=== 26-OBJECT BLOCK SUBSTITUTIONS ===")
    print(f"1<->1 pairs: {len(b_11)} | 1<->2 equations: {len(b_12)} | 0<->1 insertions: {len(b_01)}")
    print("\nTop 1<->1 block allograph pairs (by distinct 4-anchor frames):")
    for pair, frames in sorted(b_11.items(), key=lambda x: (-len(x[1]), x[0]))[:20]:
        tabs = sorted({t for _, ts in frames for t in ts})
        has_new = any(t not in EXISTING_14 for t in tabs)
        print(f"  {pair[0]} <-> {pair[1]} : {len(frames)} frames | tabs={','.join(tabs)} {'[NEW OBJ]' if has_new else ''}")

    print("\nTop 1<->2 block equations (including reduplications X <-> Y-Y):")
    redups_block = []
    for (single, bg), frames in sorted(b_12.items(), key=lambda x: (-len(x[1]), x[0])):
        p = bg.split("-")
        if len(p) == 2 and p[0] == p[1]:
            redups_block.append((single, bg, len(frames), sorted({t for _, ts in frames for t in ts})))
    print("  Reduplication shorthands (X <-> Y-Y) at block level:")
    for s, bg, n, tabs in redups_block:
        print(f"    {s} <-> {bg} ({n} frames, tabs={','.join(tabs)})")
    print("  Top multi-frame or non-trivial 1<->2 block equations:")
    for (single, bg), frames in sorted(b_12.items(), key=lambda x: (-len(x[1]), x[0]))[:20]:
        tabs = sorted({t for _, ts in frames for t in ts})
        print(f"    {single} <-> {bg} : {len(frames)} frames | tabs={','.join(tabs)}")

    print("\nTop 0<->1 optional block insertions:")
    for ins, frames in sorted(b_01.items(), key=lambda x: (-len(x[1]), x[0]))[:15]:
        tabs = sorted({t for _, ts in frames for t in ts})
        print(f"  0 <-> {ins} : {len(frames)} frames | tabs={','.join(tabs)}")

    print(f"\n=== 26-OBJECT ATOM SUBSTITUTIONS ===")
    print(f"1<->1 atom pairs: {len(a_11)} | 1<->2 atom equations: {len(a_12)} | 0<->1 atom insertions: {len(a_01)}")
    print("Top 1<->1 atom pairs:")
    for pair, frames in sorted(a_11.items(), key=lambda x: (-len(x[1]), x[0]))[:15]:
        tabs = sorted({t for _, ts in frames for t in ts})
        print(f"  {pair[0]} <-> {pair[1]} : {len(frames)} frames | tabs={','.join(tabs)}")
    print("Reduplication shorthands (X <-> Y-Y) at atom level:")
    for (single, bg), frames in sorted(a_12.items(), key=lambda x: (-len(x[1]), x[0])):
        p = bg.split("-")
        if len(p) == 2 and p[0] == p[1]:
            tabs = sorted({t for _, ts in frames for t in ts})
            print(f"    {single} <-> {bg} ({len(frames)} frames, tabs={','.join(tabs)})")
    print("Top 0<->1 optional atom insertions:")
    for ins, frames in sorted(a_01.items(), key=lambda x: (-len(x[1]), x[0]))[:15]:
        tabs = sorted({t for _, ts in frames for t in ts})
        print(f"  0 <-> {ins} : {len(frames)} frames | tabs={','.join(tabs)}")

    # Davletshin (2012) Audit across I, T, Gv (and all 26 objects)
    print("\n=== DAVLETSHIN (2012) TITLE & SYLLABIC EQUATION AUDIT ===")
    # Check title sequences immediately after 76 on I, T, Gv
    for tab in ["I", "T", "G"]:
        atoms = [a for l in corpus.get(tab, []) for a in l["atoms"]]
        idx76 = [i for i, a in enumerate(atoms) if a == "76"]
        gaps = [idx76[k+1] - idx76[k] for k in range(len(idx76)-1)]
        rav = round(sum(gaps)/len(gaps), 2) if gaps else 0.0
        after76_1 = collections.Counter(atoms[i+1] for i in idx76 if i+1 < len(atoms))
        after76_2 = collections.Counter(f"{atoms[i+1]}-{atoms[i+2]}" for i in idx76 if i+2 < len(atoms))
        t530 = sum(1 for i in idx76 if i+1 < len(atoms) and atoms[i+1] == "530")
        t21_530 = sum(1 for i in idx76 if i+2 < len(atoms) and atoms[i+1] == "21" and atoms[i+2] == "530")
        t20_10 = sum(1 for i in idx76 if i+2 < len(atoms) and atoms[i+1] == "20" and atoms[i+2] == "10")
        t10_79 = sum(1 for i in idx76 if i+2 < len(atoms) and atoms[i+1] == "10" and atoms[i+2] == "79")
        print(f"  Tablet {tab}: n_atoms={len(atoms)}, 76_count={len(idx76)}, RAV(76-76)={rav}")
        print(f"    After 76 titles: 530={t530}, 21-530={t21_530}, 20-10={t20_10}, 10-79={t10_79}")
        print(f"    Top 6 signs immediately after 76: {after76_1.most_common(6)}")
        print(f"    Top 6 bigrams immediately after 76: {after76_2.most_common(6)}")

    # Check Davletshin (2012) Fig. 4 syllabic equations across all 26 objects:
    # 769 <-> 430-432, 350 <-> 432-2, 200 <-> 62-73
    for single, bg in [("769", "430-432"), ("350", "432-2"), ("200", "62-73"), ("600", "400")]:
        c_s = sum(l["atoms"].count(single) for tab in corpus for l in corpus[tab])
        p1, p2 = bg.split("-") if "-" in bg else (bg, None)
        if p2:
            c_bg = sum(1 for tab in corpus for l in corpus[tab] for i in range(len(l["atoms"])-1) if l["atoms"][i]==p1 and l["atoms"][i+1]==p2)
            in_sub = len(a_12.get((single, bg), set()))
            print(f"  Eq check {single} ({c_s}x) vs {bg} ({c_bg}x): 4-anchor exact matches={in_sub}")

    # Save structured output
    out = {
        "inventory": summary,
        "totals": {"objects": len(corpus), "blocks": tot_blocks, "atoms": tot_atoms, "new_blocks": new_blocks, "new_atoms": new_atoms},
        "block_1_1_top": [
            {"pair": list(p), "frames": len(f), "tablets": sorted({t for _, ts in f for t in ts}), "examples": [c for c, _ in sorted(f)[:3]]}
            for p, f in sorted(b_11.items(), key=lambda x: (-len(x[1]), x[0]))[:40]
        ],
        "block_1_2_top": [
            {"single": p[0], "bigram": p[1], "frames": len(f), "tablets": sorted({t for _, ts in f for t in ts}), "examples": [c for c, _ in sorted(f)[:3]]}
            for p, f in sorted(b_12.items(), key=lambda x: (-len(x[1]), x[0]))[:40]
        ],
        "block_0_1_top": [
            {"sign": k, "frames": len(f), "tablets": sorted({t for _, ts in f for t in ts}), "examples": [c for c, _ in sorted(f)[:3]]}
            for k, f in sorted(b_01.items(), key=lambda x: (-len(x[1]), x[0]))[:30]
        ],
        "atom_1_1_top": [
            {"pair": list(p), "frames": len(f), "tablets": sorted({t for _, ts in f for t in ts})}
            for p, f in sorted(a_11.items(), key=lambda x: (-len(x[1]), x[0]))[:40]
        ],
        "atom_1_2_reduplications": [
            {"single": p[0], "bigram": p[1], "frames": len(f), "tablets": sorted({t for _, ts in f for t in ts})}
            for p, f in sorted(a_12.items(), key=lambda x: (-len(x[1]), x[0]))
            if len(p[1].split("-")) == 2 and p[1].split("-")[0] == p[1].split("-")[1]
        ],
        "atom_0_1_top": [
            {"sign": k, "frames": len(f), "tablets": sorted({t for _, ts in f for t in ts})}
            for k, f in sorted(a_01.items(), key=lambda x: (-len(x[1]), x[0]))[:30]
        ],
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved {OUT_JSON}")

if __name__ == "__main__":
    main()
