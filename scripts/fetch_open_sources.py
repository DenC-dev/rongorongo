#!/usr/bin/env python3
"""
fetch_open_sources.py
Downloads all open-access Rongorongo corpora, Rapa Nui lexicons, grammar,
and reference PDFs into data/sources/ so every audit script in scripts/
runs reproducibly on any machine.
"""
import os
import sys
import json
import zipfile
import urllib.request

UA = "Mozilla/5.0 (compatible; DenC-rongorongo-repro/1.0)"

CEIPP_PAGES = [
    ("A", "a.html"), ("B", "b.html"), ("C", "mamari.html"), ("D", "d.html"),
    ("E", "e.html"), ("F", "f.html"), ("G", "g.html"), ("H", "h.html"),
    ("I", "i.html"), ("J", "j.html"), ("K", "k.html"), ("L", "l.html"),
    ("M", "m.html"), ("N", "n.html"), ("O", "o.html"), ("P", "p.html"),
    ("Q", "q.html"), ("R", "r.html"), ("S", "s.html"), ("T", "t.html"),
    ("U", "u.html"), ("V", "v.html"), ("W", "w.html"), ("X", "x.html"),
    ("Y", "y.html"), ("Z", "z.html"),
]

STATIC_SOURCES = [
    ("polynesian-aligned_22112018.tsv", "https://zenodo.org/api/records/1689909/files/polynesian-aligned_22112018.tsv/content"),
    ("kohaumotu_dictionary_complete.html", "http://kohaumotu.org/Rongorongo/Dictionary/dictionary_complete.html"),
    ("kieviet_2017_rapanui_grammar.pdf", "https://zenodo.org/api/records/235525/files/main.pdf/content"),
    ("rochal_rongorongo_master.zip", "https://github.com/rochal/rongorongo/archive/refs/heads/master.zip"),
    ("rongorongo_lab_main.zip", "https://github.com/john-agentic-ai-tools/rongorongo-lab/archive/refs/heads/main.zip"),
    ("pozdniakov_2016_graphical_features.pdf", "http://pozdniakov.free.fr/publications/2016_Correlation_of_graphical_features.pdf"),
    ("horley_2009_carving_corrections.pdf", "http://kohaumotu.org/Rongorongo/Papers/Horley_2009.pdf"),
]

def download(url: str, dest: str):
    if os.path.exists(dest) and os.path.getsize(dest) > 500:
        print(f"[skip] {os.path.basename(dest)} already exists")
        return
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        f.write(r.read())
    print(f"[ok]   {os.path.basename(dest)} ({os.path.getsize(dest):,} B)")

def main():
    out_root = sys.argv[1] if len(sys.argv) > 1 else os.path.join("data", "sources")
    ceipp_dir = os.path.join(out_root, "ceipp_25")
    os.makedirs(ceipp_dir, exist_ok=True)

    print(f"Downloading open-access Rongorongo sources into {out_root}/ ...")
    for name, url in STATIC_SOURCES:
        try:
            download(url, os.path.join(out_root, name))
        except Exception as e:
            print(f"[warn] {name}: {e}")

    for zname, sub in [("rochal_rongorongo_master.zip", "rochal_unzipped"), ("rongorongo_lab_main.zip", "lab_unzipped")]:
        zp = os.path.join(out_root, zname)
        if os.path.exists(zp):
            out = os.path.join(out_root, sub)
            os.makedirs(out, exist_ok=True)
            with zipfile.ZipFile(zp) as z:
                z.extractall(out)

    for code, fn in CEIPP_PAGES:
        url = f"http://kohaumotu.org/rongorongo_org/translit/{fn}"
        try:
            download(url, os.path.join(ceipp_dir, f"{code}_{fn}"))
        except Exception as e:
            print(f"[warn] CEIPP {code}: {e}")

    print("Done. Run any script in scripts/ from the repository root.")

if __name__ == "__main__":
    main()
