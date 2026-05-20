# Architecture

Semantic HTML Visualizer uses a deterministic, file-based workflow:

```text
source content
  ↓
semantic manifest JSON
  ↓
profile recommendation / explicit profile choice
  ↓
profile-aware HTML scaffold
  ↓
standalone HTML
  ↓
validation + QA report
```

## Main pieces

### Manifest

The manifest is the source-of-truth content plan. It declares title, language, source type, profile, sections, and semantic blocks.

### Renderer

The renderer lives in:

```text
skills/semantic-html-visualizer/scripts/scaffold_html.py
```

The one-command wrapper lives in:

```text
skills/semantic-html-visualizer/scripts/render_semantic_html.py
```

### Profiles

Profiles are machine-readable visual systems stored in:

```text
skills/semantic-html-visualizer/references/profile-index.json
```

Each profile defines typography, palette, layout, component budget, visual grammar, and risk notes.

### Validation and QA

Validation checks basic HTML structure, profile use, MathJax conditions, overflow, scope boundaries, and CSS gotchas.

QA checks assets, alt text, generated visual contracts, and unsafe or unsupported output patterns.

## Why this structure

The project is built around separation of concerns:

- manifests preserve content;
- profiles preserve visual intent;
- renderers produce HTML;
- validators catch structural problems;
- QA catches delivery risks.

This keeps profile changes from rewriting source content and makes outputs easier to reproduce.
