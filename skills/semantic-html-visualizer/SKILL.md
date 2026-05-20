---
name: semantic-html-visualizer
description: convert source-grounded long-form content, essays, reports, research notes, course notes, newsletters, technical explainers, media-rich articles, worksheets, meeting notes, voice transcripts, and optional math/latex formula-rich materials into polished standalone html pages with semantic components, tokenized visual profiles, automatic profile recommendations, real-content preview comparisons, content-preservation audit, generated-visual contracts, optional mathjax support, optional in-browser editing, optional cloudflare pages publishing, one-command rendering, and qa checks. use when the user asks to turn structured content into readable visual html, web notes, course pages, reports, editorial articles, transcript companions, or profile-driven visual documents.
---

# Semantic HTML Visualizer

Turn source-grounded material into polished standalone HTML. Preserve source content first, then redesign presentation through a coherent visual profile so the result reads like a designed publication rather than generic AI UI.

## Core operating rules

Treat these IDs as priority anchors. Keep `SKILL.md` compact; put detailed cases in `references/`.

### A. Blocking requirements

- **A1 Source fidelity.** Preserve source wording and meaning by default for articles, reports, course notes, research notes, technical explainers, imported documents, worksheets, and preserve-original transcripts. Do not add summaries, claims, examples, conclusions, recommendations, missing proofs, hints, or solutions unless the user explicitly asks.
- **A2 Source media.** Keep source images, screenshots, charts, diagrams, videos, and mind maps in the HTML near the matching source position. Do not drop media, move all media to the end, or invent page-number/source captions not present in the source.
- **A3 Visual truth.** Skill-generated diagrams, charts, demos, line art, and visual metaphors must be true to their declared meaning and source grounding. Styling never outranks factual, mathematical, technical, or domain correctness.
- **A4 Readability.** Hero/title contrast, body contrast, table/formula overflow, mobile layout, and card legibility are blocking quality requirements. Avoid dark-on-dark text, low-alpha overlays, oversized titles that wrap unnecessarily, repeated full-width rules, and card clutter.

### B. Source-type policy

- **B1 Preserve ordinary sources.** Non-ASR articles, reports, research notes, course notes, technical notes, Markdown, PDF/DOCX-derived text, and worksheets are preserve-original unless the user asks for transformation.
- **B2 Handle high-entropy sources differently.** Meetings, recordings, interviews, webinars, and voice transcripts may be cleaned or summarized only when requested or when the manifest sets a transform policy.
- **B3 Light-clean, do not rewrite.** When transcript optimization is allowed, remove fillers, false starts, duplicated chatter, ASR glitches, and irrelevant logistics, while preserving speaker sequence, claims, examples, questions, answers, rhetorical force, and mood.
- **B4 Layer long transcripts.** Do not expose a long raw transcript as a wall of text. Use a reading layer such as agenda, claims, examples, decisions, tasks, method ladder, or route map, plus grouped speaker-stream details.
- **B5 Group speakers.** For multi-speaker content, use grouped side color rails by default. Show one speaker label per continuous run and re-label only when the speaker changes.

### C. Profile and component grammar

- **C1 Profiles are visual languages, not fixed templates.** Keep typography, palette, rhythm, density, component boundaries, decoration language, and component budget stable within a profile, but compose each document from its source structure.
- **C2 Use profile tokens.** Read `references/profile-index.json` and prefer machine-readable `id` values. Use aliases only as documented compatibility inputs.
- **C3 Compress TOCs.** Do not create table-of-contents entries for greetings, closings, tiny topic shifts, generic sharing notes, or ordinary paragraph turns. Use TOC items only for real conceptual phases.
- **C4 Keep prose open.** Ordinary paragraphs are editorial prose, not routine cards. Use cards and panels only for source-grounded emphasis such as definitions, quotes, comparisons, metrics, tables, media, tasks, formulas, or named remarks.
- **C5 Emphasize with discipline.** Short key clauses stay in running prose or light inline emphasis. Use rounded panels only for standalone conceptual pivots or source-provided emphasis.
- **C6 Do not fake feature focus.** Incidental numbers, percentages, expression fragments, or examples in prose are not automatically metric cards, formula blocks, or chips.
- **C7 Decorations must be content-relevant.** Use line art, grids, arrows, axes, routes, arcs, or symbolic decorations only when they reflect the source. Avoid random blobs, sparkles, glass spheres, and unrelated props.
- **C8 Allow content-triggered local borrowing.** The chosen profile defines the page's dominant tone, but local components may borrow another profile's grammar when the source strongly calls for it, translated into the active profile rather than pasted as a template.
- **C9 Keep math optional.** Use MathJax and math components only when the manifest uses math extension content. Non-math pages should not look mathematical by default.

### D. Delivery and validation

- **D1 Use the wrapper.** Prefer `scripts/render_semantic_html.py`; it handles recommendation, rendering, profile validation, content-preservation audit, HTML validation, QA, previews, reports, optional asset inlining, and optional deployment.
- **D2 Offer visual comparison when taste is ambiguous.** When the user provides new material without a fixed visual direction, generate automatic profile recommendations and real-content previews before final polishing unless the task is explicitly one-shot.
- **D3 Validate before delivery.** Run profile validation, content-preservation audit, HTML validation, and QA. Fix blocking errors rather than explaining them away.
- **D4 Keep optional features opt-in.** Editing UI, Cloudflare deployment, PDF/export buttons, and external publishing flows are disabled by default. Use `--editable`, `features.editable: true`, or `--deploy cloudflare` only when explicitly requested.
- **D5 Keep public packages public-safe.** Do not bundle or register private project examples, local few-shot material, personal notes, private gallery cases, or project-specific profile defaults. Gallery and examples must remain generic, reusable, and safe for public repositories.
- **D6 Keep design scaffolding out of final HTML.** Phrases explaining internal strategy belong in reports, not reader-facing pages.

## Primary workflow

Fast path:

```bash
python scripts/render_semantic_html.py manifest.json output.html --profile auto
```

When the user has not fixed a visual direction, generate previews:

```bash
python scripts/render_semantic_html.py manifest.json output.html --profile auto --top 3 --previews --preview-dir previews
```

The preview flow writes:

```text
previews/index.html
previews/preview-index.json
previews/<profile>.html
previews/<profile>.manifest.json
```

Show `previews/index.html` or package the `previews/` directory for review. Summarize the top candidates with reasons and risks, then let the user choose. If the user asks for a one-shot final deliverable, use the top recommended profile automatically and include the recommendation report when useful.

The wrapper writes `output.report.json` and runs:

- `scripts/validate_profile_index.py`
- `scripts/audit_content_preservation.py`
- `scripts/validate_html.py`
- `scripts/qa_html.py`

## Optional workflows

Inline local image/video assets when a single-file deliverable is needed:

```bash
python scripts/render_semantic_html.py manifest.json output.html --profile auto --inline-assets
```

Use editing only when requested:

```bash
python scripts/render_semantic_html.py manifest.json output.html --editable
```

Use Cloudflare Pages deployment only when requested:

```bash
python scripts/render_semantic_html.py manifest.json output.html --deploy cloudflare --project-name my-page
```

## Manual/advanced path

1. Classify source type and content policy.
2. Build a semantic manifest for `scripts/scaffold_html.py`.
3. Add `extensions: ["math"]` only when math components, MathJax, theorem/proof/problem blocks, formulas, or math demos are needed.
4. For every generated visual, use a supported kind from `references/visual-contracts.json` and keep the caption source-grounded.
5. For transcripts, prefer grouped `speaker-stream` blocks instead of repeated single-speaker tags.
6. Generate profile recommendations and previews when profile choice is not fixed.
7. Render, audit, validate, and inspect.

Lower-level commands for debugging:

```bash
python scripts/recommend_profiles.py manifest.json references/profile-index.json --top 3
python scripts/generate_profile_previews.py manifest.json previews --top 3
python scripts/scaffold_html.py manifest.json output.html --profile editorial-warm
python scripts/audit_content_preservation.py manifest.json output.html
python scripts/validate_html.py output.html
python scripts/qa_html.py output.html
python scripts/inline_assets.py output.html output-standalone.html
python scripts/smoke_test_package.py
```

## Progressive reference map

Read only the reference needed for the current step:

- `references/quickstart.md`: practical commands, previews, inline assets, optional editing/deploy, minimal manifest.
- `references/authoring-guide.md`: manifest shape, block types, fidelity, transcript handling, math extension, trusted HTML boundary.
- `references/style-profiles.md`: profile selection, real-content preview rules, profile grammar, anti-monotony, scope boundaries.
- `references/validation.md`: profile validation, content audit, HTML checks, visual/card-budget checks, generated-visual contracts, source media checks.
- `references/profile-index.json`: machine-readable profile tokens and matching metadata.
- `references/visual-contracts.json`: machine-readable contracts for skill-generated visuals.
- `gallery/index.html`: local gallery for public-safe generic profile previews only.
