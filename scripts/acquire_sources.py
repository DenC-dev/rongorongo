#!/usr/bin/env python3
"""Acquire public Rongorongo research materials into an untracked local folder.
Run: python scripts/acquire_sources.py
Downloaded files are stored under research_materials/downloads; the local log records SHA-256.
Check each source's terms before reuse or redistribution.
"""
from __future__ import annotations
import hashlib, json, pathlib, urllib.request, time
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "research_materials" / "downloads"
LOG = ROOT / "research_materials" / "acquisition_log.json"
SOURCES = [
 {"id":"de_souza_2024_santiago_staff_data","filename":"santiago-staff-master.zip","url":"https://zenodo.org/api/records/14251061/files/santiago-staff-master.zip/content","type":"archive","rights":"Verify archive-level license and embedded input rights."},
 {"id":"korovina_2026_full_proceedings","filename":"lt4hala_2026_proceedings.pdf","url":"https://lirias.kuleuven.be/retrieve/876a9a58-0370-4ee8-9f4e-12a775dbab70","type":"direct","rights":"Proceedings state CC BY-NC 4.0; cite and comply with non-commercial terms."},
 {"id":"ferrara_2024_open_access","filename":"ferrara_etal_2024_pmc.xml","url":"https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_xml/PMC10837134/unicode","type":"direct","rights":"Verify article-specific Creative Commons license and attribution."},
 {"id":"horley_2009","filename":"horley_2009.pdf","url":"https://kohaumotu.org/Rongorongo/Papers/Horley_2009.pdf","type":"direct","rights":"Publicly hosted; no redistribution license verified. Local research copy only."},
 {"id":"routledge_1919","filename":"routledge_1919_mystery_of_easter_island.txt","url":"https://www.gutenberg.org/cache/epub/69807/pg69807.txt","type":"direct","rights":"Project Gutenberg public-domain text; preserve edition metadata."},
 {"id":"korovina_2026_lt4hala","filename":None,"url":"https://lrec.elra.info/lrec2026-ws-lt4hala-16","type":"manual","rights":"Official proceedings landing page; download PDF manually and check proceedings license."},
 {"id":"thomson_1891","filename":None,"url":"https://www.sacred-texts.com/pac/ei/index.htm","type":"manual","rights":"Landing page; verify exact edition and rights."},
 {"id":"kieviet_2017_grammar","filename":None,"url":"https://zenodo.org/records/235525","type":"manual","rights":"Zenodo landing page; obtain deposited file and verify version license."}
]
def acquire(item):
 if item["type"] == "manual":
  return {**item,"status":"manual_download_required","sha256":None,"bytes":None}
 dest = OUT / item["filename"]
 req = urllib.request.Request(item["url"],headers={"User-Agent":"RongorongoResearchAcquisition/1.0"})
 try:
  with urllib.request.urlopen(req,timeout=90) as response:
   data=response.read(); ctype=response.headers.get("Content-Type","")
  if not data: raise ValueError("empty response")
  dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data)
  return {**item,"status":"downloaded","sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data),"content_type":ctype,"local_path":str(dest.relative_to(ROOT))}
 except Exception as exc:
  return {**item,"status":"failed","error":str(exc),"sha256":None,"bytes":None}
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 results=[acquire(x) for x in SOURCES]
 for x in results: print(x["id"]+": "+x["status"])
 LOG.parent.mkdir(parents=True,exist_ok=True)
 LOG.write_text(json.dumps({"results":results,"acquired_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())},indent=2)+"\n",encoding="utf-8")
 print("Log:",LOG.relative_to(ROOT))
if __name__=="__main__": main()
