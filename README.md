# CRCO CA Prompt Repository: Phases 1 and 2

A structured, browsable library of AI prompts for Chartered Accountancy students and members. Every prompt follows the **RTCCEF** structure (Role, Task, Context, Constraints, Examples, Format) and one reasoning mode (**Zero-shot, CoT, ToT or Chain**).

## Live site

**https://crcoca-prompt.pages.dev/** (Cloudflare Pages, main address)
and **https://aiforvijay.github.io/crco-ca-prompt-repository/** (GitHub Pages, mirror).
Both work on phones, tablets and desktops. To install it, use *Add to Home Screen* (phone) or *Install app* (Chrome/Edge).

To publish changes: edit the files, run `python tools/build_bundle.py`, commit, then `git push`. Both sites update by themselves: Cloudflare in under a minute, GitHub Pages in 1–2 minutes.

## Deploying elsewhere (Cloudflare Pages, Netlify, Vercel)

The site is plain static files with **no build step** (`data/bundle.js` is committed), so any static host works. Settings for all three are already in the repo:

| File | Used by |
| --- | --- |
| `_headers` | Cloudflare Pages and Netlify: security headers (CSP, nosniff, frame and referrer policy) and caching |
| `netlify.toml` | Netlify: publish the repo root, no build command |
| `vercel.json`, `.vercelignore` | Vercel: same headers and caching; skips `tools/` and `supabase/` |

Each host deploys again automatically on every `git push`.

**Cloudflare Pages (recommended).** Free, unlimited bandwidth, global network.
1. Sign in at dash.cloudflare.com, then go to Workers & Pages › Create › Pages › Connect to Git.
2. Pick `crco-ca-prompt-repository`. Framework preset: **None**. Build command: *(leave empty)*. Output directory: **/** (or `.`).
3. Deploy. The address is `https://<project>.pages.dev` (this one is `crcoca-prompt`), and a custom domain can be added under Custom domains.

**Netlify.** Add new site › Import an existing project › GitHub › pick the repo. `netlify.toml` fills in the settings; just deploy.

**Vercel.** Add New › Project › import the repo. Framework preset: **Other**. Leave the build command and output directory empty (`vercel.json` sets them), then deploy.

Before changing the security headers, note that the page needs inline scripts and styles plus Google Fonts (`fonts.googleapis.com`, `fonts.gstatic.com`). If you later add Supabase reads in the browser, add its URL to `connect-src`.

## How to open it locally

Double-click **`index.html`**. It runs entirely in the browser, offline, with no server, login or expiry.

## How it is organised (4 axes)

| Axis | Values |
|---|---|
| Phase → Sub-phase | Student → Exam Preparation, Articleship · Member → Practice, Industry |
| Level / area → Domain | e.g. Intermediate → Taxation · Practice → Assurance → Statutory Audit |
| Activity | Plan, Learn, Practise, Get evaluated, Diagnose, Remediate, Revise, Exam technique, Wellbeing, Draft, Compute, Review, Check compliance, Analyse, Communicate |
| Reasoning mode | Zero-shot, CoT, ToT, Chain |

Drill down with the tiles, narrow the list with the Mode and Activity chips, or search. Open a prompt to see the RTCCEF breakdown or the full assembled prompt. **[Highlighted placeholders]** mark what to fill in. Use **Copy full prompt** to paste it into ChatGPT, Claude, Gemini or another AI tool.

The exam-preparation section follows the learning loop **Plan → Learn → Practise → Get evaluated → Diagnose → Remediate → Revise**, with AI acting as tutor, question setter, examiner and study coach.

## The RTCCEF Builder (Phase 2)

Open the **RTCCEF Builder** tab, or click **Customise in builder** on any repository prompt.

| Part | How you give it |
|---|---|
| **R**ole | Select from 37 roles grouped by area, then edit the text if needed |
| **T**ask | Select from 40 tasks (filtered to suit the role; tick *Show tasks for all roles* to see everything), then edit |
| **C**ontext | Type your facts, data and question |
| **C**onstraints | Tick the 8 standard modules and 13 extra constraints, and add your own, one per line |
| **E**xamples | Type or paste a sample (optional) |
| **F**ormat | Select from 19 formats, then edit |
| Resources | Optional links, ICAI material references or knowledge-base extracts |

The output panel shows the same prompt in three versions:

- **Zero-shot:** the six RTCCEF parts assembled into one instruction.
- **CoT:** Zero-shot plus the task's expert steps and "show your reasoning, then answer". Edit the steps under *Reasoning settings*.
- **ToT:** CoT plus branching. The model generates options, scores them on the criteria, prunes, expands each surviving branch through the CoT steps, and selects the best.

Each task marks one version as *recommended*. When you add resources, the prompt gets a grounding section that requires citations, and ToT also scores each branch on how well the sources support it. A warning lists any `[placeholders]` still left to fill.

Your work is saved automatically in the browser, so it survives a refresh. **Save as repository JSON** downloads the prompt as a record you can complete and add to `data/prompts.json`.

The builder's lists live in `data/libraries.json`, alongside the roles, tasks (with their steps and ToT branches and criteria), constraints and formats. Edit that file, then run `python tools/build_bundle.py`.

**Official resources.** `resources` in the same file links official ICAI past papers:
[Intermediate question papers with suggested answers](https://www.icai.org/post/suggested-answer-intermediate),
[Final question papers](https://www.icai.org/post/question-papers-final-course) and
[Final suggested answers](https://www.icai.org/post/suggested-answer-final-course). Each entry's `applies` (phase, subphase, groups)
decides which prompts show it, in an "Official ICAI past papers" box in the prompt detail. "Customise in builder" pre-fills them
as resources, and the builder has one-click buttons to add them. The site only links to ICAI; it does not copy ICAI material.

## Files

```
index.html               Dashboard (single file, no dependencies)
data/taxonomy.json       Phases, sub-phases, groups, activities, modes, reusable constraint modules
data/prompts.json        THE PROMPTS: source of truth, edit this
data/libraries.json      Builder lists: roles, tasks (steps / ToT), constraints, formats, official resources
data/bundle.js           Generated from the two JSON files (do not edit)
tools/build_bundle.py    Validates the JSON and regenerates bundle.js
tools/export_supabase.py Generates supabase/seed.sql from the JSON
tools/make_icons.py      Builds the header logo and all icons from assets/crcoca-hyderabad-source.webp
supabase/schema.sql      Tables, indexes and read-only public access policies
supabase/seed.sql        Generated insert/upsert statements
```

## Adding or editing a prompt

1. Copy an existing prompt object in `data/prompts.json` and change it. The fields are:
   - **Placement:** `phase`, `subphase`, `group` (must exist in taxonomy.json), `domain`, `paper` (optional), `activity`, `mode`.
   - **RTCCEF:** `role` (written to follow "You are …"), `task`, `context` (use `[placeholders]`), `constraints` (list), `examples`, `format`.
   - **Reasoning:** `steps` (needed for CoT and Chain), and `tot` with `branches` and `criteria` (needed for ToT; `prune`, `expand` and `select` are optional).
   - **Modules:** codes of reusable constraints such as `CONF`, `CITE`, `JUR`, `AMD`, `STRICT`, `TUTOR`, `VERIFY`, `REVIEW` (see taxonomy.json).
   - **Housekeeping:** a unique `id`, `summary`, `tags`, `law_as_of`, `version`.
2. Run:
   ```
   python tools/build_bundle.py
   ```
   It validates every prompt (required fields, a valid taxonomy path, steps for CoT, branches for ToT, unique IDs) and rebuilds `data/bundle.js`.
3. Refresh `index.html`.

**ID pattern:** `PHASE-SUBPHASE-DOMAIN-ACTIVITY-MODE-NNN`, for example `MEM-PRC-GST-DRF-COT-084`.

## Moving to Supabase (optional, for multi-user use later)

1. Create a free project at supabase.com and open SQL Editor.
2. Run `supabase/schema.sql`.
3. Run `python tools/export_supabase.py`, then paste and run `supabase/seed.sql`.

The free tier **pauses a project after about a week of inactivity**. Your data is kept, and you restore the project from the Supabase dashboard. For zero-expiry sharing, put this folder in a GitHub repository and enable GitHub Pages instead; the dashboard works there unchanged.

## Governance

- Every prompt carries `law_as_of`. Review the tax, GST, LODR and Companies Act prompts after each Finance Act, major notification or ICAI applicability notice. This matters especially now: the Income-tax Act, 2025 has replaced the 1961 Act for later years.
- AI output is a first draft. Verify it against the bare Act, notifications and ICAI pronouncements. Professional judgment and signing responsibility remain with the CA.
- Use masked data and enterprise or no-training AI settings for client information.

## Roadmap

- **Phase 2:** done. The RTCCEF builder is described above.
- **Phase 3 (optional):** a Run button calling an AI API, retrieval (RAG) over a local knowledge base, and Supabase logins, ratings and contributions.
