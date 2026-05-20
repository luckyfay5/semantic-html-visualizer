# Quickstart

Use this file only when you need the fastest working path. For manifest details, read `authoring-guide.md`; for profile choice and visual grammar, read `style-profiles.md`; for QA, read `validation.md`.

## One-command render

```bash
python scripts/render_semantic_html.py examples/editorial-article.manifest.json output/editorial.html --profile auto
```

This writes:

```text
output/editorial.html
output/editorial.report.json
```

The report includes the selected profile, recommendation candidates, generated files, profile-index validation, content-preservation audit, HTML validation, and QA result.

## Generate real-content previews

When no profile is fixed and visual taste is ambiguous, generate previews using the same source content:

```bash
python scripts/render_semantic_html.py examples/course-note.manifest.json output/course.html --profile auto --previews
```

To choose the preview folder explicitly:

```bash
python scripts/render_semantic_html.py examples/course-note.manifest.json output/course.html --profile auto --previews --preview-dir output/course-previews
```

Open `output/course-previews/index.html` and compare structure, component behavior, density, and readability, not only color.

## Force a profile

```bash
python scripts/render_semantic_html.py examples/research-brief.manifest.json output/research.html --profile research-minimal
```

Useful profile slugs include:

```text
editorial-warm
designed-editorial
research-minimal
journal-classic
notebook-margins
problem-cards
blackboard-studio
research-atlas
broadsheet-dense
course-companion
transcript-companion
```

Legacy math aliases such as `math-editorial`, `theorem-journal`, `olympiad-cards`, `algebra-broadsheet`, and `course-companion-editorial` are also accepted.

## Inline local assets

```bash
python scripts/render_semantic_html.py examples/editorial-article.manifest.json output/editorial.html --inline-assets
```

This creates a standalone copy with local image/video `src` assets inlined as data URIs when possible.

## Math extension example

```bash
python scripts/render_semantic_html.py examples/math-extension.manifest.json output/math.html --profile auto
```

MathJax loads only when the manifest declares math or uses math blocks such as `equation`, `formula-block`, `theorem`, `proof`, `problem`, `solution`, `hint`, `demo`, or `visual-demo`.

## Minimal manifest

```json
{
  "title": "清晨散步，让一天更有节奏",
  "language": "zh-CN",
  "source_type": "article",
  "sections": [
    {
      "title": "从一个安静的早晨开始",
      "blocks": [
        {"type": "paragraph", "text": "清晨的街道，城市还在慢慢醒来。"},
        {"type": "quote", "text": "早起不是为了多做事，而是为了把时间交还给自己。"}
      ]
    }
  ]
}
```

## Optional editing and Cloudflare deploy

Editable HTML:

```bash
python scripts/render_semantic_html.py manifest.json output.html --editable
```

Cloudflare Pages deployment through Wrangler:

```bash
python scripts/render_semantic_html.py manifest.json output.html --deploy cloudflare --project-name my-project
# or deploy an existing output
bash scripts/deploy_cloudflare.sh output.html my-project
```

Both features are off by default.


## Fidelity audit

The one-command renderer runs the fidelity audit by default. To run it directly:

```bash
python scripts/audit_content_preservation.py manifest.json output.html
```

Use `required: true`, `required_text`, `source_quote`, `source_media_count`, and `mind_map_count` in manifests when specific source elements must be checked.
