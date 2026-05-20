# Examples

Use the primary renderer from the skill root:

```bash
python scripts/render_semantic_html.py examples/editorial-article.manifest.json output/editorial.html --profile auto
```

Generate real-content previews:

```bash
python scripts/render_semantic_html.py examples/course-note.manifest.json output/course.html --profile auto --previews --preview-dir output/course-previews
```

Example manifests:

- `editorial-article.manifest.json`: everyday editorial article.
- `course-note.manifest.json`: course companion / guided lesson.
- `research-brief.manifest.json`: research-style brief.
- `report-metrics.manifest.json`: metrics/report page.
- `math-extension.manifest.json`: optional MathJax/math components.
