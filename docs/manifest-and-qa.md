# Manifest and QA

## Manifest

A manifest is a structured JSON description of the page. It is not meant to be a hand-authored website. It is a compact agreement between content and renderer.

Use a manifest when you need:

- repeatable output;
- source-preserving transformations;
- consistent visual components;
- profile previews from the same content;
- validation reports that can identify what was rendered.

Minimal example:

```json
{
  "title": "旅行打包清单：三天两夜轻装版",
  "language": "zh-CN",
  "source_type": "checklist",
  "profile": "problem-cards",
  "sections": [
    {
      "title": "核心物品",
      "blocks": [
        {
          "type": "checklist",
          "title": "必带",
          "items": ["身份证", "手机", "充电器"]
        }
      ]
    }
  ]
}
```

## QA

QA means quality assurance. In this repo, QA is a scripted review step, not an aesthetic score.

Run:

```bash
python scripts/validate_html.py output.html
python scripts/qa_html.py output.html
```

QA is useful because generated pages can fail in ways that are hard to spot manually:

- missing image files;
- empty alt text;
- unsupported remote assets;
- accidental script or editing controls;
- mismatched visual contracts;
- MathJax included or omitted incorrectly.

The renderer can generate a report automatically:

```bash
python scripts/render_semantic_html.py manifest.json output.html --profile auto
```

This creates:

```text
output.report.json
```

The report records chosen profile, recommendation source, generated files, validation result, and QA result.
