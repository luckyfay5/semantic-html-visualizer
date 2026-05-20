# Authoring Guide

Use this file when creating or reviewing a manifest. It consolidates manifest authoring, semantic components, fidelity rules, and optional math behavior into one reference.

## Fidelity first

- Preserve source wording by default for articles, course notes, research notes, reports, DOCX/PDF-derived text, Markdown, worksheets, and technical documents.
- Do not add summaries, conclusions, new examples, hints, missing proofs, recommendations, or claims unless the user explicitly allows transformation.
- Keep named attribution, questions, rhetorical order, and paragraph → image → remark sequence when they matter.
- Transformation is allowed only when the manifest or user instruction clearly says so; otherwise treat visual components as presentation, not rewriting.

## Manifest shape

```json
{
  "title": "Required title",
  "subtitle": "Optional subtitle",
  "language": "zh-CN",
  "source_type": "article",
  "profile": "editorial-warm",
  "extensions": [],
  "keywords": ["optional", "metadata"],
  "source_note": "Optional exact source note",
  "sections": [
    {
      "id": "optional-section-id",
      "title": "Section title",
      "blocks": [
        {"id": "optional-block-id", "type": "paragraph", "text": "Exact source text."}
      ]
    }
  ]
}
```

Fields:

- `title`: page title.
- `subtitle`: optional summary-like subtitle only if supplied or explicitly allowed.
- `language` / `lang`: HTML language.
- `source_type`: article, course-note, research-note, report, transcript, worksheet, technical-note, etc.
- `profile`: optional. Use `auto` through the renderer when not fixed.
- `extensions`: add `"math"` only when math components or MathJax are needed.
- `sections`: ordered source sections. Preserve order.
- `blocks`: semantic source-grounded blocks.

## Source identity and audit fields

Use these fields when specific source elements must be checked after rendering:

- `id`, `source_id`, or `source_ref`: stable source identity for a section or block.
- `required: true`: the block must be visibly rendered.
- `required_text`: exact snippet or list of snippets that must appear in output.
- `source_quote`: exact source quote that must appear in output.
- `source_media_count`: top-level expected count of rendered source images.
- `mind_map_count`: top-level expected count of rendered mind-map images.
- `anchor_after` / `anchor_before`: image placement hints checked against rendered `data-source-id` anchors.

Do not mark every small block as required. Reserve these fields for claims, media, quotes, formulas, or source passages whose omission would materially change the page.

## Core block types

Use these for general content:

- `paragraph`: open article prose; never a routine card.
- `quote` / `pull-quote`: exact quote or named remark.
- `callout`, `highlight`, `note`, `warning`: exact source emphasis; do not invent conclusions.
- `compare`: source-grounded A/B contrast.
- `key-points`: source already lists three or more reasons, properties, or steps.
- `chain` / `timeline`: ordered reasoning, process, or sequence.
- `checklist`: task list or review list supplied by the source.
- `metric` / `stats`: source-provided metrics or KPI-like numbers.
- `table`: source table or structured comparison.
- `code`: code block or command snippet.
- `image`, `source-image-feature`, `figure`, `video`: local or referenced media with captions and alt text.
- `details`: expandable exact source detail.

Education/course blocks:

- `teacher-quote`: exact teacher/guide statement.
- `life-example`: source-grounded everyday-life scene that introduces an idea.
- `concept-bridge`: bridges two ideas using source wording.
- `reflection-question`: preserves an ending discussion prompt or open question.
- `course-theme`: small thematic note for recurring course-series framing.

Math extension blocks:

- `equation`: standalone MathJax display formula.
- `formula-block`: formula paired with exact source definition/explanation.
- `definition`, `theorem`, `lemma`, `proposition`, `corollary`, `remark`, `example`, `problem`: semantic math blocks.
- `proof`, `solution`, `hint`: details blocks; preserve order and wording.
- `demo` / `visual-demo`: source-grounded SVG/CSS demo with visual contract.

## Formula block example

```json
{
  "type": "formula-block",
  "formula": "f'(x)=\\lim_{h\\to0}\\frac{f(x+h)-f(x)}{h}",
  "label": "导数定义式",
  "title": "导数的极限定义",
  "items": ["当这个极限存在时，函数在该点可导。"]
}
```

## Math extension rules

- Use `extensions: ["math"]` when the page contains equation, formula-block, theorem/proof/problem, solution/hint, or math demo blocks.
- Non-math pages should not load MathJax.
- Formulas, notation, symbols, quantities, units, and labels must remain faithful to the source.
- If a generated math visual depicts a relation, the geometry must be correct. A visually attractive but false diagram is unacceptable.

## Generated visual boundary

Generated visuals include demo SVGs, diagram-like CSS/SVG, decorative line art that implies relationships, and skill-made charts/figures.

Rules:

- Use visual demos or line art only when the source contains the relationship being visualized.
- Any skill-generated visual with semantic meaning must declare `data-generated-visual="true"` and satisfy `references/visual-contracts.json`, or be marked for manual review.
- Captions must agree with diagrams.
- Do not add unrelated props, decorative objects, or visual metaphors that imply unsupported claims.

Supported demo kinds currently include:

```text
quarter-circle
angle-vector
projection
curve-grid
```

## Trusted HTML boundary

`type: "html"` with `trusted: true` is a narrow escape hatch for trusted local content only.

Do not use trusted HTML to bypass:

- content preservation rules;
- generated visual contracts;
- script bans or scope limits;
- asset checks;
- `contenteditable` / online editing restrictions;
- PDF/export/deploy UI restrictions.

Trusted HTML must not include `script`, event handlers, forms, unknown external assets, deployment controls, or online editing controls unless the user explicitly requests and the output target allows them.

## Transcript and meeting handling

Use this policy for ASR, meeting notes, recordings, interviews, and live class transcripts.

### Preserve-original mode

If the user asks for exact preservation, keep transcript wording and only restructure the page around it. Use collapsible `details` or `speaker-stream` groups to reduce visual pressure without changing the text.

### Light-clean mode

If the user asks for organization or allows cleanup, remove fillers, repeated false starts, duplicated lines, obvious ASR glitches, and irrelevant logistics. Do not remove core arguments, examples, questions, answers, sequence, speaker mood, or rhetorical emphasis. The output should read like lightly edited classroom or meeting notes, not a heavy summary.

Keep the original transcript in the workspace or package when possible and state the treatment in the report.

### Speaker stream block

Use grouped side color rails for multiple speakers. Consecutive paragraphs from the same speaker should be merged into one group and labeled once.

```json
{
  "type": "speaker-stream",
  "title": "课堂讲述整理",
  "groups": [
    {"speaker": "A", "role": "host", "text": "欢迎大家。今天先看主线。\n\n第二段仍然属于 A。"},
    {"speaker": "B", "role": "participant", "text": "这里是不是可以先画图？"},
    {"speaker": "A", "role": "host", "text": "对，这正是下一步。"}
  ]
}
```

Supported roles include `teacher`, `host`, `participant`, `student`, `guest`, and `assistant`. Roles only affect color tone; preserve source names when provided and use neutral labels otherwise.

## Optional editable output

Set manifest `features.editable: true` or pass `--editable` to add an edit toolbar, contenteditable article region, localStorage autosave, reset, and export-edited-HTML button. Do not include editing features by default.

## Optional Cloudflare Pages publishing

Publishing is opt-in. Use `scripts/deploy_cloudflare.sh` after rendering, or pass `--deploy cloudflare --project-name <name>` to `render_semantic_html.py`. A single HTML file is copied to a temporary `index.html` folder together with local asset references before Wrangler uploads it.
