# Hackathon Submission Kit — Build the Future with the Gemini API

**Event:** Build the future with the Gemini API: New Year Virtual Hackathon (Google DeepMind & Cerebral Valley)  
**Submission Portal:** https://cerebralvalley.ai/e/gemini-new-year-hackathon/hackathon/submit  
**Waiver:** https://cerebralvalley.ai/e/gemini-new-year-hackathon/waiver  
**Deadline:** January 10, 2027, 11:59 PM PT  
**Focus Area:** Science and Discovery  
**Repository:** https://github.com/DenC-dev/rongorongo (`main`, commit `d3adce3`)

---

## 1. Project Title

**Rongorongo Epigraphy Lab**

---

## 2. One-Line Pitch (135 characters — limit: 150)

> Neuro-symbolic epigraphy engine: Gemini compiles Rongorongo claims into live 1,000× Monte Carlo permutation tests on 8,801 real blocks.

---

## 3. Project Description (Copy-Paste Ready)

### The Scientific Problem
The Rongorongo script of Rapa Nui (Easter Island) is one of humanity's last undeciphered writing systems. For over a century, decipherment proposals have suffered from an epistemological trap: because the surviving corpus is small and heavily damaged, almost any ad-hoc reading or structural pattern *looks* convincing by eye—yet rarely survives rigorous statistical null testing. Large Language Models alone make this worse if prompted to "translate" undeciphered glyphs, because they hallucinate plausible-sounding Polynesian readings with zero falsifiability.

### Our Solution: Neuro-Symbolic Falsification
**Rongorongo Epigraphy Lab** flips the paradigm from generative guessing to **falsification-first computational epigraphy**. Instead of asking an LLM to invent readings, we pair the **Gemini API** with a deterministic, seeded **in-browser 1,000× Monte Carlo permutation engine** running live on the complete deduplicated CEIPP Rongorongo corpus (**20 tablets, 8,801 glyph blocks, 1,383 stripped stems, 9 grammatical suffixes**):

1. **Stage 1 — Natural-Language Protocol Compilation (Gemini API):** Any epigrapher, linguist, or judge types a plain-English hypothesis (e.g., *"Does stem 380 avoid consecutive repetition in tablets C, E, G, and N?"* or *"Does suffix .3 mark distinct-stem enumeration lists?"*). Gemini compiles the claim into an auditable, schema-locked JSON falsification protocol specifying the statistical kernel, Barthel/Horley stem IDs, suffix filters, and tablet scope.
2. **Stage 2 — Deterministic 1,000× Real-Corpus Permutation Engine (Client-Side):** A seeded Mulberry32 PRNG executes 200–2,000 within-tablet or cross-tablet shuffles directly in the browser in milliseconds, rendering a live null-distribution histogram, exact Z-score, empirical two-sided p-value, and `CONFIRMED` / `BORDERLINE` / `FALSIFIED` verdict.
3. **Stage 3 — Grounded Epigraphic Peer Review (Gemini API):** The exact computed statistics—never ungrounded guesses—are passed back to Gemini to synthesize a falsificationist peer review contextualized against our 73-wave reproducible benchmark (`DenC-dev/rongorongo`, 63 zero-dependency Python scripts, 45 JSON archives), along with a clickable 1-click follow-up control test.

### Key Scientific Breakthroughs Embedded in the Benchmark (Waves 1–73)
- **Word-Level Typology Twin:** Collapsing 11 allographs and stripping 9 suffixes compresses 1,934 block types into 1,383 stems (`28.49%`), matching spoken Rapa Nui oral words across every statistical law (`H1 = 8.15` vs. `8.13` bits, Heaps' Law `β = 0.6491` vs. `0.6438`, Good-Turing unseen mass `9.21%` vs. `9.49%`, and `X–X` reduplication `42.72/1k`, `Z = +22.58` vs. Rapa Nui `47.98/1k`)—ruling out a pure CV syllabary (`β = 0.1974`).
- **Grammar & Reading Direction:** Forward ligature reading order (`28/29 = 96.6%, p = 1.12e-7`, refuting Guy 1982); `14/14` boustrophedon tablets verified; `92.5%` of parallel indels are optional suffixes (`62/67`) vs. obligatory Slot-2 modifiers; functional suffix split (`.3` distinct-stem lists `Z = +24.86`, `.10` reduplicative `Z = +6.60`, `.76` spaced stanza opener `Z = +12.70`).
- **Published Claims Falsified:** Wieczorek (2017) `B002` duplication (`Z = -0.20`), Keiti `Er01–Er05` second calendar (`cos = 0.0274`), and Davletshin (2022) full-26 cross-reading (`p = 0.264`).
- **Wave 73 Information-Theoretic Ceiling:** Proves why corpus-internal distributional statistics alone cannot break the phonetic barrier (`141` stems `≥10×`, `58.6%` hapax types, lag-1 `exMI = 0.256` bits vs. `0.658` in spoken Rapa Nui), motivating our active primary-source outreach to leading Rongorongo epigraphers.

---

## 4. Gemini API & Google Tools Write-Up (199 words — required: 150–300 words)

> **Rongorongo Epigraphy Lab** uses the **Gemini API** (`gemini-2.5-flash` by default, with a live model switcher for `gemini-2.5-pro`) as the reasoning and formalization layer of a three-stage neuro-symbolic scientific pipeline. Rather than using an LLM to guess translations for an undeciphered script, we constrain Gemini to two strictly auditable runtime roles via REST calls (`generateContent`) with structured JSON output (`responseMimeType: "application/json"`).
>
> In Stage 1, Gemini acts as a **Natural-Language-to-Protocol Compiler**. When a user enters an epigraphic claim in plain English, Gemini translates the claim into a schema-validated JSON test specification selecting one of six statistical kernels (suffix chaining, stem self-repulsion, reduplication rate, directed stem-pair adjacency, stem-suffix lock, or cross-tablet enrichment), exact Barthel/Horley stem IDs, suffix filters, and tablet subsets. Users can inspect or override every compiled parameter before execution.
>
> In Stage 2, a deterministic client-side Mulberry32 Monte Carlo engine runs 1,000× real-corpus permutations on all 8,801 deduplicated CEIPP glyph blocks, computing exact Z-scores and empirical p-values.
>
> In Stage 3, Gemini acts as a **Grounded Epigraphic Peer Reviewer**. Receiving only the verified statistical outputs and our 73-wave `DenC-dev/rongorongo` benchmark constraints, Gemini synthesizes a falsificationist interpretation and emits a structured follow-up control protocol that users can load and run in one click.

*(Verified word count: **199 words** — squarely inside the mandatory 150–300 word window.)*

---

## 5. 90-Second Demo Video Script (No Slide-Only Decks!)

Record your screen using Loom, OBS, or QuickTime showing the **live web app** and **GitHub repository**. Keep the pace brisk and crisp:

- **[0:00–0:15] Hook (On the live Hypothesis Lab screen):**  
  *"Rongorongo—the script of Easter Island—is still undeciphered. Ask an ordinary LLM to read it, and it will happily hallucinate. So we built the **Rongorongo Epigraphy Lab**: a neuro-symbolic scientific instrument powered by the Gemini API and 1,000× live Monte Carlo permutation tests on 8,801 real glyph blocks."*
- **[0:15–0:35] Stage 1 + 2 + 3 Live Gemini API Demo (Type a custom hypothesis with your API key active):**  
  - Type: *"In tablets C, E, G, and N, does stem 380 lock onto suffix .1 far above chance?"*
  - Click **Compile & Falsify (Gemini API)**.
  - Narrate as it runs: *"Stage 1: Gemini 2.5 Flash compiles my plain-English question into an auditable JSON protocol—kernel `suffix_lock`, stem `380`, suffix `1`, tablets `C, E, G, N`. Stage 2: our seeded in-browser engine runs 1,000 within-tablet shuffles on the real CEIPP corpus in milliseconds. Look at the histogram—observed vs. null, massive positive Z-score, `CONFIRMED`. Stage 3: Gemini peer-reviews the exact computed numbers against our 73-wave benchmark and generates a 1-click follow-up control."*
- **[0:35–0:55] Falsification Demo (Click `200 → 70 Adjacency Probe` or enter a false claim):**  
  *"Now watch what happens when a hypothesis is wrong. We test a fixed `200 → 70` formula—observed lands right inside the grey null bell curve, `FALSIFIED`. No hallucination, just exact math."*
- **[0:55–1:15] Corpus Explorer & 73-Wave Benchmark Tabs:**  
  - Click **2. Corpus Explorer**, inspect stem `380` (show tablet distribution bar chart + concordance windows).
  - Click **3. 73-Wave Benchmark & Ceiling** (show the Word-Level Typology Twin table matching Rapa Nui oral words and the Wave 73 ceiling).
- **[1:15–1:30] Open Science & Close (Show `github.com/DenC-dev/rongorongo`):**  
  *"Everything is open-source and zero-dependency—63 reproducible Python scripts, 45 JSON result archives, green CI, and a live zero-paywall web app anyone can run with a free Gemini API key. Thank you!"*

---

## 6. 2-Minute Zero-Paywall Deployment Checklist (GitHub Pages)

To get your public, zero-paywall **Live Working App URL** (`https://denc-dev.github.io/rongorongo/`):

1. Copy `rongorongo_epigraphy_lab.html` into `docs/index.html` in `DenC-dev/rongorongo` (`main` branch), and copy this kit to `hackathon/SUBMISSION_KIT.md`.
2. In GitHub: go to **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main` / `/docs` → Save**.
3. Within ~60 seconds, your live app will be public at `https://denc-dev.github.io/rongorongo/`.
4. Sign the Cerebral Valley waiver (`https://cerebralvalley.ai/e/gemini-new-year-hackathon/waiver`) and submit before **January 10, 2027, 11:59 PM PT**.
