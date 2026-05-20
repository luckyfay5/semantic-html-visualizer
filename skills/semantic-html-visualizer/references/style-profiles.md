# Style Profiles

Use this file when choosing or reviewing a visual profile. Machine-readable tokens live in `profile-index.json`; this file explains selection, grammar, and anti-palette-swap rules.

## Selection method

1. Match by content archetype first: article, course note, research brief, report, task/workbook, blackboard lesson, atlas/reference, or math extension.
2. Then match mood, density, occasion, and user intent.
3. Read `profile-index.json`; do not rely only on prose descriptors.
4. When the user has not fixed a profile and taste is ambiguous, generate three real-content previews.
5. Previews must use the same representative source content and differ structurally, not only by color.

Useful commands:

```bash
python scripts/recommend_profiles.py manifest.json references/profile-index.json --top 3
python scripts/generate_profile_previews.py manifest.json previews --top 3
python scripts/render_semantic_html.py manifest.json output.html --profile auto --previews
```

## Closed visual system rule

A profile is not a palette. It is:

```text
tokens + layout contract + component grammar + decoration vocabulary + density policy
```

Profiles must differ through at least several of these axes:

- hero weight and masthead behavior;
- feature/formula treatment;
- semantic block grammar;
- border language;
- radius;
- density;
- annotation rhythm;
- decoration vocabulary;
- table/checklist/metric treatment;
- print/editorial rhythm.

Do not let profiles collapse into the same SaaS card layout with different hues.

## Profile grammar matrix

### `editorial-warm`

- Identity: warm publication default for long-form reading.
- Best for: essays, reflective articles, newsletters, gentle explainers, mixed prose and features.
- Grammar: short masthead, warm paper, open sections, refined rules, restrained pull quotes, occasional feature panel.
- Avoid: dense dashboards, heavy metrics pages, formal theorem chains.

### `designed-editorial`

- Identity: stronger visual essay with memorable graphic composition.
- Best for: visual essays, image-forward articles, cultural/lifestyle explainers, feature pieces.
- Grammar: designed horizontal contents, stronger feature panel, geometric or image-feature rhythm, more expressive accent.
- Avoid: purely academic research notes or quiet official reports.

### `research-minimal`

- Identity: academic minimal, not UI minimal.
- Best for: research notes, structured briefs, evidence-led explainers, technical memos, optional math notes.
- Grammar: near-monochrome palette, thin rules, research rail, small radius, left-rule notes, numbered formula/table rhythm.
- Avoid: warm lifestyle essays, playful course pages, brand-heavy editorial pages.

### `journal-classic`

- Identity: bookish journal / manuscript atmosphere.
- Best for: reflective long-form reading, formal essays, historical notes, rigorous explainers, classical math aliases.
- Grammar: serif tone, double-rule frames, manuscript highlight blocks, calm paper, low-saturation accent.
- Avoid: high-density metric dashboards or task checklists.

### `notebook-margins`

- Identity: notebook page with visible margins and annotations.
- Best for: study notes, class recaps, revision logs, worked examples, personal learning records.
- Grammar: paper lines, margin rules, hole-punch feeling, dashed notes, handwritten-feel annotation, darker worked block when needed.
- Avoid: formal research briefs, executive reports, polished institutional landing pages.

### `problem-cards`

- Identity: task cards / worksheet system.
- Best for: checklists, problem sets, workbook pages, packing lists, process steps, training tasks.
- Grammar: small radius, strong borders, high information density, labeled blocks, compact cards, explicit required/optional/status sections.
- Avoid: quiet narrative essays or pages that should breathe.

### `blackboard-studio`

- Identity: classroom chalkboard, not neon dashboard.
- Best for: lesson pages, teacher-led explanations, short guided demos, workshop boards.
- Grammar: desaturated dark board, chalk white/yellow, chalk-stroke borders, teacher prompts, hand-drawn sketches, classroom sections.
- Avoid: long reports, dense tables, brand dashboards, low-contrast body text.

### `research-atlas`

- Identity: atlas/reference system with index and structural lines.
- Best for: travel/reference guides, concept maps, research explainers, route maps, structured knowledge pages.
- Grammar: index rail, section grid, notation/reference tables, route/concept map panels, controlled cool palette.
- Avoid: simple personal essays or pages that do not need a reference-system feel.

### `broadsheet-dense`

- Identity: broadsheet / ledger / dense report page.
- Best for: reports, monthly recaps, budgets, metrics, formula references, tables, dense summary sheets.
- Grammar: newspaper rules, compact columns, ledger tables, dense feature blocks, tiny radius, strong hierarchy.
- Avoid: delicate reflective essays or beginner-friendly gentle lessons.

### `course-companion`

- Identity: guided lesson / companion handout.
- Best for: teacher-guided lessons, onboarding explainers, course newsletters, learning reflections.
- Grammar: low hero, teacher quote strip, concept bridge, reflection question, margin-note feeling, warm grid/paper anchors.
- Avoid: cold technical reports or content lacking teacher/guide/reflection source material.

### `transcript-companion`

- Use for long ASR, classroom transcripts, interviews, workshops, and meetings.
- It is not a chat UI. It is a layered reading page: agenda/map first, key claims and examples second, lightly cleaned speaker-group narration in collapsible details.
- Default speaker style is grouped side color rails: consecutive paragraphs from the same speaker share one label and one rail; relabel only when the speaker changes.
- Clean only when permitted: remove fillers, repeated false starts, ASR glitches, and irrelevant logistics; preserve sequence, examples, questions, answers, speaker mood, and rhetorical force.
- Do not expose process labels such as “voice transcript organized” or “reading path” in the final page.

## Legacy aliases

Legacy math-oriented profile names may remain available as aliases for compatibility with older manifests:

```text
math-editorial -> editorial-warm
theorem-journal -> journal-classic
olympiad-cards -> problem-cards
algebra-broadsheet -> broadsheet-dense
course-companion-editorial -> course-companion
```

Use aliases only for older manifests; prefer the generalized profile IDs for new generic content.

## Preview rule

A useful preview must show how profiles handle real semantic components. Prefer an excerpt containing:

- title/subtitle;
- one paragraph;
- one quote/callout/feature block if present;
- one table/checklist/metric/chain when present;
- one image/figure/video when present;
- math formula/theorem/problem only when the manifest uses the math extension.

If a preview lacks representative blocks, it may under-show a profile's personality. Do not invent content just to make the preview look stronger.

## Anti-monotony rules

For 8+ paragraph documents:

- Do not output only paragraphs and dividers.
- Use source-grounded formula blocks, quotes, comparisons, key-point cards, proof/problem blocks, diagrams, tables, checklists, metrics, or visual demos when the source supports them.
- If no natural trigger exists, keep clean article typography rather than inventing content.
- Do not use routine cards for every ordinary paragraph.
- Do not use unrelated decorative props, random blobs, sparkles, generic glass spheres, or ornaments that do not reflect source meaning.

## Scope boundary

Profile styling must not introduce unsupported features. Do not add by default:

- PDF/export buttons;
- deployment or publishing workflows;
- online editing/contenteditable controls;
- private publishing or export targets;
- external dashboards or analytics widgets.

## Generalized lessons from vertical profile optimization

These rules are generic, not math-only:

- A profile defines visual DNA, not a locked template. Keep the profile's palette, type, rhythm, component grammar, and density stable, but let each document choose its own composition.
- Compress TOCs. Do not create entries for greetings, closing prompts, sharing notes, or tiny sections.
- Preserve source images and place them near the corresponding text. Do not add automatic “source image / page number” captions.
- Use emphasis selectively. Short key clauses in running prose should usually remain inline with a light highlight; only standalone pivots deserve a panel.
- Avoid line clutter. Ordinary bridge sentences and reflection prompts should not be wrapped in repeated horizontal rules.
- Keep hero titles readable and preferably one-line on desktop by adapting size/width rather than dramatizing the title.
- For long transcripts, build a layered companion page rather than dumping paragraphs. Speaker identity should be visible through grouped side color rails, not repeated labels on every paragraph.
