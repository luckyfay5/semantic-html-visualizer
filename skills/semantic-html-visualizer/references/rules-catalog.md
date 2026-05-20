# Rules Catalog

This reference stores the detailed rules behind the short Core Rules in `SKILL.md`. Use it when a task involves fidelity, transcript handling, profile grammar, optional publishing, or a judgment call about emphasis.

## Fidelity and media

- Preserve source wording and meaning by default for ordinary articles, reports, notes, imported documents, worksheets, technical explainers, and preserve-original transcripts.
- Do not add new claims, examples, summaries, conclusions, missing proofs, or interpretation unless the user asks for transformation.
- Preserve source images, charts, screenshots, diagrams, and mind maps near their source location. Use the original or a high-quality extracted asset.
- Do not add artificial captions such as “source image page 2” unless the source contains that caption.

## Readability and layout

- Hero titles must stay readable and should avoid unnecessary desktop wrapping through adaptive sizing and reasonable width.
- Comparison cards must never use low-contrast text on pale or dark surfaces.
- Avoid repeated top/bottom full-width rules around ordinary bridge sentences or reflection prompts.
- Ordinary prose should remain open. Do not turn every paragraph into a card.

## Profile grammar

- A profile is a visual language: typography, palette, rhythm, density, component budget, border language, decoration vocabulary, and media handling.
- A profile is not a fixed template; each document should receive a content-specific composition within the profile’s boundaries.
- TOC entries must represent real conceptual phases. Do not add entries for greetings, short opening notes, generic reflection/share/closing sections, or forced subtopics.
- Cards, panels, formula rows, comparison blocks, theorem/proof/problem blocks, and generated visuals must be source-triggered.
- Incidental numbers, ratios, percentages, or short expression fragments stay inline unless the source makes them structurally central.

## Transcript and meeting handling

- Long ASR, meeting, interview, and voice transcript sources should be layered when organization is requested: map or agenda first, then key examples/decisions/tasks, then lightly cleaned collapsible narration.
- Cleaning removes fillers, false starts, duplicated lines, ASR glitches, and irrelevant logistics. It must not remove substantive examples, questions, answers, rhetorical flow, or mood.
- For multi-speaker content, use grouped side color rails by default. Consecutive turns from the same speaker are merged into one group with one label. Re-label only when speaker changes.
- Keep design-process explanations in reports, not the final reader-facing HTML.

## Math and domain extensions

- Use math-specific blocks only when the content needs formulas, theorem/proof/problem structures, MathJax, or generated mathematical visuals.
- Skill-generated mathematical visuals must satisfy their visual contract; if a visual contradicts its stated meaning, fix or remove it.
- Non-math documents should not inherit math styling merely because the generic renderer supports math.

## Optional features

- Editing UI is opt-in only with `--editable` or `features.editable: true`.
- Cloudflare Pages publishing is opt-in only with `--deploy cloudflare` or an explicit user request.
- Do not add PDF/export buttons or external publishing flows by default.


## Public package hygiene

- Keep private examples, local few-shot libraries, personal project names, internal course series, and user-specific archives outside the release package.
- Public galleries should contain only generic, reusable examples.
- Do not register local examples in `gallery/`, `references/`, or profile catalogs unless the user explicitly asks to publish them.
- Exclude `.DS_Store`, `__MACOSX`, `._*`, `__pycache__`, `.pyc`, generated reports, old `dist/` assets, and local scratch outputs from release packages.
