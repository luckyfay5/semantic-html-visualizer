# Contributing

Thanks for helping improve Semantic HTML Visualizer.

## Local checks

From the repository root:

```bash
python scripts/release_check.py
```

Inside the Skill:

```bash
cd skills/semantic-html-visualizer
python scripts/validate_profile_index.py references/profile-index.json
python scripts/render_semantic_html.py examples/editorial-article.manifest.json out/editorial.html --profile auto
python scripts/validate_html.py out/editorial.html
python scripts/qa_html.py out/editorial.html
```

## Contribution boundaries

Please keep the core project dependency-light and source-preserving. Do not add PDF export, deployment workflows, online editing, platform-specific publishing, or API publishing as default behavior without first opening a design discussion.

When adding a new profile, update:

- `references/profile-index.json`
- `references/style-profiles.md`
- gallery manifest and thumbnail
- release checks when appropriate
