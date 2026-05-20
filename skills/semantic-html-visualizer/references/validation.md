# Validation

Use this file before delivery or after editing scripts, profiles, examples, or references.

## Required commands

Profile edits:

```bash
python scripts/validate_profile_index.py references/profile-index.json
```

Render with the primary wrapper:

```bash
python scripts/render_semantic_html.py manifest.json output.html --profile auto
```

Direct HTML, QA, and fidelity checks:

```bash
python scripts/validate_html.py output.html
python scripts/qa_html.py output.html
python scripts/audit_content_preservation.py manifest.json output.html
```

For visual profile comparison:

```bash
python scripts/render_semantic_html.py manifest.json output.html --profile auto --previews --preview-dir previews
```

Open `previews/index.html` to compare the top recommended profiles using the same source excerpt.

## Build report expectations

The one-command renderer writes `output.report.json`. It should include:

- `ok` boolean;
- selected/chosen profile;
- whether the profile came from CLI, manifest, recommendation, or fallback;
- recommendation candidates with reasons and risks;
- generated files;
- preview report and `previews/index.html` when previews are used;
- profile-index validation;
- HTML validation;
- QA report;
- fidelity audit report;
- warnings and blocking errors.

Do not deliver as final if validation, QA, or fidelity audit reports blocking errors.

## Fidelity audit checks

`audit_content_preservation.py` checks a manifest against rendered HTML. It is intentionally lightweight: it catches common omissions but does not prove semantic equivalence.

It checks:

- required block IDs when blocks declare `id`, `source_id`, or `source_ref` with `required: true`;
- `required_text` and `source_quote` snippets;
- required paragraph/quote/highlight text snippets;
- formula snippets;
- expected `source_media_count`;
- expected `mind_map_count`;
- image anchor order for `anchor_after` / `anchor_before`.

Use `required: true`, `required_text`, and `source_quote` only for source-critical blocks. Do not over-mark every small paragraph as required.

## HTML checks

`validate_html.py` checks for:

- `<!doctype html>`;
- `<html lang>`;
- one `<h1>` warning if not exactly one;
- `<main id="content">`;
- viewport meta;
- `data-content-policy`;
- `data-source-type`;
- `data-profile`;
- `data-extensions`;
- conditional MathJax loading only when math is needed;
- `.toc.toc-horizontal`;
- `.page-shell` and article shell;
- skip link;
- print CSS;
- `prefers-reduced-motion`;
- profile-specific grammar layer;
- local overflow containment for formulas/tables;
- token variables;
- generic section headings;
- invalid CSS functions such as `-clamp(`, `-min(`, `-max(`;
- editing UI opt-in markers;
- default-output scope leaks such as export or deployment UI text.

## Visual/profile checks

Manually inspect or review warnings for:

- ordinary sections not all cardified;
- profile grammar visible beyond palette changes;
- long documents have source-grounded structure when the source supports it;
- designed-editorial keeps horizontal contents and no left research rail;
- research-minimal uses a quiet research rail when appropriate;
- content-relevant decoration only;
- no hue-only profile differences;
- enough contrast between base, surface, emphasis, formula/feature, and rule planes;
- hero/title line length and contrast on desktop and mobile.

## Generated visual contract checks

Known generated visuals are governed by `references/visual-contracts.json` and checked by `qa_html.py`.

Rules:

- Any skill-generated visual with semantic meaning must include `data-generated-visual="true"`.
- It must declare `data-demo-kind` or `data-visual-kind`.
- It must declare `data-visual-contract`.
- Known kinds must match the expected contract claim.
- Required tokens must be present.
- Captions must not contain forbidden terms.
- `data-source-grounding="manual-review-required"` is a warning and requires human review.

For math demos, contract failures are blocking. For example, `quarter-circle` must include the right-angle marker and `90°` label.

## Math extension checks

When math extension content is present:

- MathJax v3 must load.
- Formula displays must use balanced delimiters.
- Formula-block must wrap formulas in display delimiters.
- Theorem/proof/problem components must preserve order and wording.
- Captions and diagrams must agree.
- The visualizer is not a theorem prover; it should preserve source math unless asked to review or correct it.

When no math extension content is present:

- MathJax should not load.
- Non-math pages should not look like math pages by default.

## Asset checks

`qa_html.py` checks:

- missing local image/video assets;
- images with empty alt text;
- external image/video refs;
- inline assets;
- generated visual contracts.

External asset refs are warnings unless the user explicitly wants an online page. For single-file deliverables, use:

```bash
python scripts/inline_assets.py output.html output-standalone.html
```

## Scope checks

The default skill must not include:

- visible PDF/export buttons;
- deployment buttons or instructions in generated pages;
- online editing/contenteditable UI;
- publishing/account authentication flows;
- private/local example libraries or personal project archives.

If the user explicitly requests one of these, treat it as a scoped feature discussion rather than default behavior.

## Documentation consistency checks

Before packaging, confirm that `SKILL.md`, `references/`, and `examples/` point only to existing files and supported command flags. The current generic entry point is:

```bash
python scripts/render_semantic_html.py manifest.json output.html --profile auto
```

The canonical preview flags are:

```bash
--previews --preview-dir previews
```

`--previews-dir previews` remains a compatibility alias and also enables preview generation.

## Added generic release checks

- Hero contrast and title readability are blocking visual requirements.
- Optional editing is allowed only when the output body declares `data-editable="true"` and the user requested it.
- Deployment scripts may exist in the Skill package, but generated HTML must not advertise publishing unless the user requested deployment.
- Transcript pages should not be raw paragraph dumps when the user asked for organization. Use visible map/key blocks and grouped `speaker-stream` details.
- Same-speaker consecutive paragraphs should share one label and one side rail.
- Public release packages must not include `.DS_Store`, `__MACOSX`, `._*`, `__pycache__`, `.pyc`, `few_shots/`, `local_few_shots/`, or internal cleanup reports.
