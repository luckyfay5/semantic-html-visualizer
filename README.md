# Semantic HTML Visualizer

Semantic HTML Visualizer is a dependency-light ChatGPT Skill for turning source-grounded content manifests into polished standalone HTML pages.

It is designed for long-form articles, course notes, research briefs, reports, checklists, newsletters, learning pages, media-rich notes, and optional math-extension pages, transcript companions, and opt-in editable or Cloudflare-published pages. The core idea is not "theme swapping". Each profile is a closed visual system: layout rhythm, component grammar, border language, density, annotation behavior, and generated-visual contracts all work together.

## What is a manifest?

A **manifest** is a small JSON file that describes the content and structure of a page before it is rendered.

Think of it as the page's **content blueprint**:

```json
{
  "title": "清晨散步，让一天更有节奏",
  "language": "zh-CN",
  "source_type": "article",
  "profile": "editorial-warm",
  "sections": [
    {
      "title": "从一个安静的早晨开始",
      "blocks": [
        {
          "type": "paragraph",
          "text": "清晨的街道，城市还在慢慢醒来。"
        },
        {
          "type": "quote",
          "quote": "早起不是为了多做事，而是为了把时间交还给自己。"
        }
      ]
    }
  ]
}
```

The manifest is useful because it keeps content decisions separate from visual decisions:

- The source content stays explicit and reviewable.
- The renderer knows which parts are paragraphs, quotes, checklists, metrics, tables, concept bridges, or visual demos.
- Profile choice can change the page's look without rewriting the source content.
- Validation and QA scripts can check whether the output still follows the declared structure.

Without a manifest, every render depends more on ad-hoc interpretation. With a manifest, the workflow is easier to reproduce, audit, and improve.

## What does QA mean here?

**QA** means **quality assurance**: a set of checks run after rendering.

In this project, QA does not try to judge whether the page is beautiful. It catches avoidable failures, such as:

- missing local images or media sources;
- empty image alt text;
- unsupported scripts or editing controls;
- external asset references that may break offline use;
- generated visual demos that violate their declared contract;
- MathJax/HTML structure issues when math extension content is used.

Typical flow:

```bash
python scripts/render_semantic_html.py manifest.json output.html --profile auto
python scripts/validate_html.py output.html
python scripts/qa_html.py output.html
```

When you use the one-command renderer, profile validation, HTML validation, QA, and fidelity audit run automatically unless you pass `--no-validate`.

## Quick start

```bash
cd skills/semantic-html-visualizer
python scripts/render_semantic_html.py examples/editorial-article.manifest.json out/editorial.html --profile auto
python scripts/render_semantic_html.py examples/editorial-article.manifest.json out/editorial.html --profile auto --previews --preview-dir out/previews
python scripts/render_semantic_html.py examples/transcript-companion.manifest.json out/transcript.html --profile transcript-companion --editable
bash scripts/deploy_cloudflare.sh out/editorial.html my-page-name
python scripts/validate_html.py out/editorial.html
python scripts/qa_html.py out/editorial.html
python scripts/audit_content_preservation.py examples/editorial-article.manifest.json out/editorial.html
```

To package the Skill for upload from the repository root:

```bash
python scripts/package_skill.py
```

This creates:

```text
dist/semantic-html-visualizer-skill.zip
```

To also create a ChatGPT-style upload file named `skill.zip`, run:

```bash
python scripts/package_skill.py --also-skill-zip
```

## Profile gallery

The gallery below shows all built-in profiles using everyday content forms. Each image links to a generated standalone HTML preview; each card also has a source manifest in `gallery/examples/`.

| Profile | Preview | Best for |
| --- | --- | --- |
| `editorial-warm` | [![editorial-warm](gallery/images/editorial-warm.png)](gallery/html/editorial-warm.html) | Warm long-form essays and default editorial pages. |
| `designed-editorial` | [![designed-editorial](gallery/images/designed-editorial.png)](gallery/html/designed-editorial.html) | Visual essays, image-forward stories, memorable feature pages. |
| `research-minimal` | [![research-minimal](gallery/images/research-minimal.png)](gallery/html/research-minimal.html) | Quiet research briefs, comparisons, evidence-led notes. |
| `journal-classic` | [![journal-classic](gallery/images/journal-classic.png)](gallery/html/journal-classic.html) | Bookish essays, formal notes, classic publication mood. |
| `notebook-margins` | [![notebook-margins](gallery/images/notebook-margins.png)](gallery/html/notebook-margins.html) | Study notes, margin annotations, learning records. |
| `problem-cards` | [![problem-cards](gallery/images/problem-cards.png)](gallery/html/problem-cards.html) | Checklists, task systems, compact action guides. |
| `blackboard-studio` | [![blackboard-studio](gallery/images/blackboard-studio.png)](gallery/html/blackboard-studio.html) | Guided lessons, chalkboard-style explanations, teaching pages. |
| `research-atlas` | [![research-atlas](gallery/images/research-atlas.png)](gallery/html/research-atlas.html) | Reference systems, route maps, structured knowledge guides. |
| `broadsheet-dense` | [![broadsheet-dense](gallery/images/broadsheet-dense.png)](gallery/html/broadsheet-dense.html) | Dense reports, ledgers, tables, operational reviews. |
| `course-companion` | [![course-companion](gallery/images/course-companion.png)](gallery/html/course-companion.html) | Teacher-guided course notes, concept bridges, reflection prompts. |
| `transcript-companion` | [![transcript-companion](gallery/images/transcript-companion.png)](gallery/html/transcript-companion.html) | Long transcripts, meetings, speaker-group notes, layered companion pages. |

Open the full gallery page locally:

```text
gallery/index.html
```

## Repository layout

```text
.
├── skills/
│   └── semantic-html-visualizer/
├── gallery/
│   ├── examples/      # profile-specific source manifests
│   ├── html/          # generated standalone HTML previews
│   ├── images/        # README gallery thumbnails
│   └── index.html
├── scripts/
│   ├── package_skill.py
│   └── release_check.py
├── docs/
│   ├── architecture.md
│   ├── manifest-and-qa.md
│   ├── profile-system.md
│   └── release-checklist.md
├── .github/workflows/ci.yml
├── README.md
├── CONTRIBUTING.md
├── SECURITY.md
├── CHANGELOG.md
└── LICENSE
```

## Design principles

1. **Fidelity first.** Preserve source wording and structure unless transformation is explicitly allowed.
2. **Semantic manifests.** Use block types such as `paragraph`, `quote`, `highlight`, `checklist`, `metric`, `table`, `compare`, `chain`, `teacher-quote`, and `visual-demo`.
3. **Preview-first selection.** When a profile is not fixed, generate real-content previews so users choose by sight.
4. **Closed profile systems.** Profiles differ by component grammar and layout behavior, not only hue.
5. **Generated visual contracts.** Visual meaning introduced by the Skill must satisfy declared contracts.
6. **Narrow scope.** PDF export, external publishing workflows, and API publishing remain out of scope by default. Browser editing and Cloudflare Pages publishing are supported only as explicit opt-in features.
7. **Public package hygiene.** Keep private examples, local few-shot libraries, client archives, personal project names, and internal course series out of the GitHub repository and upload package.

## Requirements

- Python 3.10+
- No required third-party Python packages
- Generated HTML may load web fonts, and MathJax only when math content requires it

## License

MIT. See [LICENSE](LICENSE).
