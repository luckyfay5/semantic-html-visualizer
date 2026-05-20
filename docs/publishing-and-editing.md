# Optional editing and Cloudflare publishing

Semantic HTML Visualizer keeps generated pages dependency-light and standalone by default. Editing and deployment are optional.

## Editable output

Use `--editable` only when the user asks to edit text directly in the browser. The generated HTML includes a small toolbar, localStorage autosave, reset, and local export of edited HTML.

```bash
python skills/semantic-html-visualizer/scripts/render_semantic_html.py manifest.json output.html --editable
```

## Cloudflare Pages Direct Upload

Cloudflare publishing uses Wrangler and deploys either a folder containing `index.html` or a single HTML file copied into a temporary `index.html` folder with local assets.

```bash
bash skills/semantic-html-visualizer/scripts/deploy_cloudflare.sh output.html my-project-name
```

The renderer can trigger deployment after validation when explicitly requested:

```bash
python skills/semantic-html-visualizer/scripts/render_semantic_html.py manifest.json output.html --deploy cloudflare --project-name my-project-name
```

No deployment is attempted by default.
