# Release Checklist

Before publishing a GitHub release:

1. Run release checks.

```bash
python scripts/release_check.py
```

2. Package the Skill.

```bash
python scripts/package_skill.py --also-skill-zip
```

3. Upload `dist/semantic-html-visualizer-skill.zip` as the GitHub release asset. Use `dist/skill.zip` only when an upload surface requires that exact filename.

4. Include release notes covering:

- profile changes;
- manifest or component changes;
- validation or QA changes;
- breaking command changes;
- known limitations.

5. Confirm README gallery still renders and links to generated HTML previews.

6. Confirm no private examples, local few-shot libraries, personal project names, internal course series, `.DS_Store`, `__MACOSX`, `._*`, `__pycache__`, or cleanup reports are present in the repository or packaged Skill.
