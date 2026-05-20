# Changelog

## 0.1.0 - Public preview starter

- Publish only the `semantic-html-visualizer` Skill.
- Use MIT license.
- Add comprehensive README gallery covering all 10 built-in profiles.
- Add manifest and QA explanations for first-time users.
- Keep PDF export, deployment, online editing, and publishing integrations out of scope.

## 2026-05-16 — Generic v8 sync from math-html-visualizer field testing

- Synchronized generic fidelity, TOC compression, hero contrast, emphasis, formula, image-placement, and line-clutter rules from the math-html-visualizer field-tested workflow.
- Added `transcript-companion` profile without removing existing profiles.
- Added grouped side color rail speaker rendering via `speaker-stream` blocks.
- Added opt-in browser editing (`--editable`) with localStorage autosave and local HTML export.
- Added opt-in Cloudflare Pages publishing script (`scripts/deploy_cloudflare.sh`) and renderer flags (`--deploy cloudflare --project-name`).
- Kept GitHub public package free of private project examples, local few-shot libraries, and internal source archives.
