# Profile System

Profiles are closed visual systems, not color skins.

Each profile combines:

- typography;
- palette;
- layout skeleton;
- component grammar;
- density;
- border and radius language;
- annotation rhythm;
- generated visual rules;
- best-use and avoid-use metadata.

## Built-in profiles

| Profile | Personality |
| --- | --- |
| `editorial-warm` | Warm publication-like default for long-form reading. |
| `designed-editorial` | More graphic, image-forward, visual essay feel. |
| `research-minimal` | Quiet academic/brief style with thin rules and evidence hierarchy. |
| `journal-classic` | Bookish, formal, double-rule journal mood. |
| `notebook-margins` | Notebook paper, side notes, study-record rhythm. |
| `problem-cards` | Compact task cards with strong borders and clear scanning. |
| `blackboard-studio` | Chalkboard classroom grammar for guided lessons. |
| `research-atlas` | Reference system with index rails, maps, and structured tables. |
| `broadsheet-dense` | Newspaper/ledger density for reports and operational reviews. |
| `course-companion` | Teacher-guided course notes with concept bridges and reflection prompts. |

## Selection rule

When the user has not fixed a profile, generate real-content previews and choose by sight.

```bash
python scripts/render_semantic_html.py manifest.json output.html --profile auto --previews --preview-dir previews
```

The preview process should show structural differences, not only hue changes.
