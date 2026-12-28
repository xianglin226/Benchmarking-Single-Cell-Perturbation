---
name: update-perturbation-benchmark
description: Update the Virtual Cell Lab / Benchmarking-Single-Cell-Perturbation GitHub repo (xianglin226) with newly published single-cell perturbation models, single-cell foundation models (scFM), benchmarks and perturbation datasets, then rebuild the interactive model-architecture graph. Use when the user asks to update/refresh the perturbation benchmark repo, add new perturbation or foundation models, add new Perturb-seq datasets, or regenerate the model graph (中文: 更新扰动 benchmark 仓库 / 加新模型 / 更新 model graph).
---

# Update the single-cell perturbation model library

Repo: `xianglin226/Benchmarking-Single-Cell-Perturbation` (public, branch `master`).
This skill lives in the repo at `.claude/skills/update-perturbation-benchmark/` (the user-level copy `~/.claude/skills/update-perturbation-benchmark` is a symlink to it).
Local clone (Mac): `~/Documents/Benchmarking-Single-Cell-Perturbation`, a blobless sparse checkout that excludes the ~60 MB of existing figure images.
In a cloud scheduled run the repo is already checked out in the working directory: skip step 0's clone and read **Unattended (cloud) runs** at the end first.

## 0. Get the repo

```bash
cd ~/Documents/Benchmarking-Single-Cell-Perturbation && git pull --ff-only
```
If the folder is missing, re-create it. The network here is often slow, and a full clone stalls, so use:
```bash
cd ~/Documents && git clone --filter=blob:none --no-checkout https://github.com/xianglin226/Benchmarking-Single-Cell-Perturbation.git
cd Benchmarking-Single-Cell-Perturbation
git sparse-checkout set --no-cone '/*' '!/model_figures/*' '/model_figures/*.md' '/model_figures/*.json' '/model_figures/*.txt' '!/vc.jpg'
git checkout
```
New images can still be added under `model_figures/`; stage them with `git add --sparse`.

Graph build needs `numpy networkx matplotlib`. Install them into a venv in the scratchpad, never into the repo:
`python3 -m venv <scratch>/venv && <scratch>/venv/bin/pip install -r architecture_graph/requirements.txt`.
Start this first, because it can take 10+ minutes on this network.

## 1. Repo layout (what to edit)

| File | Content |
| --- | --- |
| `README.md` | Model tables: **Genetic and chemical response prediction**, **Spatial context and cellular dynamics**, **Target discovery and experimental design**, **Perturbation analysis and related applications**. Also **Benchmarks and challenges**, **Review**, the `<details>` full-title table, and **Perturbation datasets** (Data portals and atlases / Multiomic and optical screens / Spatial perturbation studies). |
| `scFM/README.md` | Foundation models: "Pretrained models and foundation-derived representations", "Related task-specific methods", and a `<details>` title table. |
| `model_figures/` | `<Name>_Figure1.<ext>` images, plus `structures.json`, `sources.json`, `missing.txt` and `README.md` (counts). |
| `assets/` | `virtual_cell.gif`, the pixel-art header animation of the README, and `make_banner.py`, which generates it. To regenerate: `<venv>/bin/python assets/make_banner.py assets/virtual_cell.gif`. |
| `LICENSE` | All rights reserved (unpublished work), changed from Apache 2.0 in 2026-12. Do not change the license unless the user asks. |
| `architecture_graph/` | `annotations.json` (architecture tags per model), `build_graph.py`, `sync_snapshot.py`, `embed_html.py`, and the generated outputs. Rules are in `METHODS.txt` (Chinese). |

Both READMEs carry `**Last checked: <date>.**`. That date is the start of the search window.

## 2. Find candidates (window = "Last checked" date → today)

Run several WebSearch queries in parallel, using mode `extended` for recency. Cover:
- perturbation response prediction models (genetic / chemical / combinatorial / spatial), on arXiv q-bio and cs.LG, bioRxiv, and in NeurIPS/ICML/ICLR/AAAI proceedings and journals (Nature Methods/Biotech/MI/Comms, Cell, Cell Systems, Bioinformatics, BiB)
- single-cell foundation models (new pretraining, tokenization, multimodal, cross-species), plus journal versions of preprints already listed
- benchmarks/challenges (e.g. Virtual Cell Challenge, VCBench-style), evaluation-metric papers
- datasets: genome-scale Perturb-seq, in vivo screens, drug atlases (Tahoe/Arc/CZI/Xaira), spatial and optical screens
- the OmicsML `awesome-foundation-model-single-cell-papers` list, as a cross-check

Also check whether preprints already in the tables have since been published in a journal. If so, update the venue, link and year.

Inclusion rules:
- one row per method; no duplicates (grep both READMEs first)
- a pure benchmark or metric paper goes in Benchmarks, not in the model tables
- an LLM-agent system that predicts responses goes in the response table; an experiment-design agent goes in Target discovery
- general pretrained cell encoders go in scFM, not in the main tables (the graph covers the main tables only)

## 3. Verify each candidate (never fill fields from memory)

Publisher pages (nature.com, cell.com, science.org) and bioRxiv HTML usually block automated fetches. Use these APIs instead, with `curl`:
- bioRxiv metadata and abstract: `https://api.biorxiv.org/details/biorxiv/<DOI>` (gives the posting date and a `published` field with the journal DOI)
- Crossref: `https://api.crossref.org/works/<DOI>`; search with `works?query.bibliographic=<title>`; for a Cell PII use `works?filter=alternative-id:S0092867426XXXXXX`
- Europe PMC (abstract, and `fullTextXML` for OA papers to grep `github.com` code links): `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:<doi>&format=json&resultType=core`; it rate-limits, so space calls out
- arXiv: the `abs/` page for date, venue comments and code link; the `html/<id>` page for figures
- code repos: `gh api repos/<owner>/<repo>` to confirm one exists, or `gh search repos "<name>"`

For each model, record: exact title, first online date, venue/status, a 1-sentence feature summary (core architecture + task), a short structure label (2–4 words), and the official code URL (or `—`).

## 4. Edit the tables

Row formats (keep column order exactly):
```
| [Name](paper_url) | 2026 | Venue or "bioRxiv preprint" | Features and scope. | [Structure label](model_figures/Name_Figure1.png) | [GitHub](repo) |
| [Name](paper_url) | 2026 | arXiv preprint | ... | Structure label (figure unavailable) | — |
```
In `scFM/README.md`, figure links are `../model_figures/...`. Benchmarks have five columns (no structure column). Datasets use `| **Name** | Type | Coverage and use | [Paper](..) · [Data](..) |`.
- Order: by year, then case-insensitive name. Title tables are alphabetical.
- Year: first online date for journals, proceedings year for conferences, posting year for preprints. Label preprints explicitly.
- Add every model and benchmark to the matching `<details>` full-title table.
- Update `**Last checked: …**` in both READMEs.

## 5. Figures (get one for every model; "unavailable" is a last resort)

Bundled helpers in this skill's `scripts/` folder (`.claude/skills/update-perturbation-benchmark/scripts/` in the repo). Copy them to the scratchpad before running.

Try these routes in order:
1. **arXiv HTML image**: `python3 -I arxiv_fig1.py <outdir> Name=<arxiv id> ...` takes the `<img>` whose id matches `S*.F1*.g1`.
2. **Springer/Nature open-access original image** (Nature Comms, Nat Methods and others): `https://media.springernature.com/full/springer-static/image/art%3A10.1038%2F<doi suffix>/MediaObjects/<journal>_<year>_<article no.>_Fig1_HTML.png`. Example: s41467-026-72198-x gives `41467_2026_72198_Fig1_HTML.png`. Leading zeros are dropped, e.g. s41588-025-02169-3 gives `41588_2025_2169_...`. Send a browser User-Agent.
3. **Render and crop from the PDF**. This is how most hard cases were solved. PDF sources:
   - arXiv `https://arxiv.org/pdf/<id>`
   - PMLR `https://raw.githubusercontent.com/mlresearch/v<vol>/main/assets/<key>/<key>.pdf`
   - bioRxiv `https://www.biorxiv.org/content/<doi>v<N>.full.pdf` (get the latest version N from `api.biorxiv.org/details/biorxiv/<doi>`). bioRxiv rate-limits to about one request per ~90 s, so run `biorxiv_dl.sh <dir> Name doi+vN ...` in the background; it waits 110 s between tries.
   - For a paywalled journal paper (e.g. Science or Cell), use the author's bioRxiv/arXiv preprint and record that in the note.
   On Linux (cloud runs) there is no PDFKit: use PyMuPDF (`pip install pymupdf`) or `pdftoppm -r 150 -f <p> -l <p>` to find the Figure 1 page, render it, and crop with PIL.
   On macOS render with PDFKit (no install needed): `swiftc -O -o pdfrender pdfrender.swift`, then
   `./pdfrender find X.pdf '(Figure|Fig\.)\s*1[:.\s]'` to find the page, `./pdfrender render X.pdf <page> preview.png 1.2` to preview, and
   `./pdfrender render X.pdf <page> out.png 3 x0 y0 x1 y1` to crop, with fractions of the page and the origin at top-left. Read every crop to confirm it contains the whole figure.
4. **Author repository overview image**: check the official GitHub README with `gh api repos/<o>/<r>/readme`. TranscriptFormer's `assets/model_overview.png` is an example. Record it with method `author_repository_image`.
5. **Browser screenshot** (Claude in Chrome), for publishers that block curl:
   - ACM: open `https://dl.acm.org/doi/fullHtml/<doi>` and read the `figure img` src values and captions with JS. Then open the figure jpg directly.
   - OUP: the article page lists `view-large/figure/.../*f1.tif` links.
   - On the image page, use JS to clear the page, leaving only the image, fixed at the top-left on a white background. Move the mouse out of the way. Then use `zoom` with `save_to_disk` (at scale 1) and trim the white border with PIL. Record the method as `browser_screenshot`.
   - A Cloudflare "Just a moment" page usually passes on its own after waiting about 10 s. A human check (e.g. OpenReview's "Verifying your browser") must not be completed on the user's behalf. Mark the model as missing and ask the user to download the PDF themselves.
   - Read the captions first. If every figure is a results figure (e.g. CSTATE), record "no method figure" rather than inserting a results plot.

Rules:
- Read each image. Prefer the method/architecture figure. If Figure 1 is only results, look for the method figure (e.g. Figure 2/4). Save it as `<Name>_Architecture_Figure<N>.png` and link the table to it. Only when the paper has no method figure at all (e.g. Zo-1, which uses equations only), mark "(figure unavailable)".
- Figures often correct the abstract-level labels; e.g. Bison turned out to be masked diffusion + Transformer + FSQ autoencoder. Update the structure label, the features text and `annotations.json` to match.
- File names replace spaces with `_` and `+` with `pp`.
- Record everything with `python3 apply_figs.py <repo> spec.json`. It copies files, writes `sources.json`/`structures.json` records (method `arxiv_html_image` / `publisher_image` / `rendered_pdf_crop` with `pdf_page` and `pdf_crop_box`, sha256, dimensions), relinks the README row, prunes `missing.txt`, and refreshes the counts in `model_figures/README.md`. Its docstring describes the spec format.

## 6. Rebuild the architecture graph

```bash
python3 architecture_graph/sync_snapshot.py           # README tables -> input_snapshot.json; lists models needing tags
# add a line per new model to architecture_graph/annotations.json (one model per line)
<venv>/bin/python architecture_graph/build_graph.py   # graph.json, CSVs, graphml, PNG/SVG, summary.json, taxonomy.json
python3 architecture_graph/embed_html.py              # refresh data embedded in architecture_network.html
```
Tagging rules (see `METHODS.txt`):
- Use the existing family tags when they truly apply. The families are in `BACKBONES` in `build_graph.py`: vae, autoencoder, gnn, transformer, denoising_diffusion, masked_diffusion, flow_matching, normalizing_flow, optimal_transport, gaussian_process, gan, ode_network, regulatory_network, factorization, llm_agent, cnn, causal_sde, gaussian_copula, kernel_transfer, plus the attention and compositional_latent modules.
- Only shared family/module tags create edges. Detail tags (e.g. `latent_shift`, `llm_gene_embeddings`) only affect the weight. Do not create edges from shared embeddings, priors, losses or tasks.
- Tag only what the paper or repo states. Do not infer a VAE or a transformer from a name. Add a `NOTES` entry in `build_graph.py` for judgment calls.
- A genuinely new family goes in `BACKBONES` (weight 3; parent in `PARENTS` if it is a sub-type), and in the `group` rules if it needs a display colour.
- Keep the `assert` checks in `build_graph.py` passing, and add one or two for the new families.

Then update the node and edge counts in `METHODS.txt` and the sentence "Explore N perturbation methods…" in `README.md`, using `architecture_graph/summary.json`.

## 7. Check, commit, report

- `git diff --stat`. Sanity-check that every new README row appears in `nodes.csv`, and that `architecture_network.html` still contains exactly one `data-graph-data` block.
- Optional: open `architecture_graph/architecture_network.html` locally to view it.
- Before committing or pushing, ask the user. Commit on a branch or on `master`, as the user prefers. The live graph is served by GitHub Pages from `master` (`https://xianglin226.github.io/Benchmarking-Single-Cell-Perturbation/architecture_graph/architecture_network.html`).
- Report to the user in Chinese, with a short introduction to each addition grouped as: perturbation models / scFM / benchmarks / datasets / graph changes (new nodes, edges, new families, isolates), plus anything not verified (missing code, missing figures).

## Unattended (cloud) runs

When this runs as a cloud scheduled task, nobody is there to answer questions:
- Never stop to ask. Where the steps above say "ask the user", make the conservative choice and note it in the PR description.
- No browser: skip route 5 (browser screenshot). For every model whose figure could not be fetched but might be with a browser or local tools (paywalled, Cloudflare, ACM/OUP pages, bioRxiv blocked), add one line `Name<TAB>paper URL<TAB>reason` to `model_figures/needs_local_fetch.txt` (create it with a `#` header line) and list them in the PR. A local SessionStart hook on the owner's Mac reads this file from open `auto-update/*` PRs and fills them automatically; when filled, remove the line. Models that truly have no method figure go only in `missing.txt`, not here.
- Network is normal here; a full checkout is fine. Use a venv outside the repo (e.g. `/tmp/venv`) and never commit it.
- Work on a new branch `auto-update/<YYYY-MM-DD>`, commit, push, and open a PR against `master` with `gh pr create` (or the GitHub tools available). Never push to or merge into `master`.
- No AI attribution anywhere: commit messages must not contain any `Co-Authored-By:` line, and PR titles/descriptions must not contain "Generated with Claude Code" or similar. Commit as the repo owner's configured identity only.
- If no new item passes verification, do not open a PR; only report "no new items since <Last checked date>".
- The PR description is the report: in Chinese, grouped as perturbation models / scFM / benchmarks / datasets / graph changes, plus anything unverified (missing code, missing figures, judgment calls).
