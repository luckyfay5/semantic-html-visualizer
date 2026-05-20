#!/usr/bin/env python3
from __future__ import annotations
import argparse, base64, mimetypes, re
from pathlib import Path

def to_data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
    data = base64.b64encode(path.read_bytes()).decode('ascii')
    return f'data:{mime};base64,{data}'

def inline_html_assets(html_path: Path, output_path: Path) -> None:
    text = html_path.read_text(encoding='utf-8')
    base = html_path.parent
    def repl(match):
        quote = match.group(1)
        url = match.group(2)
        if re.match(r'^(?:https?:|data:|#)', url):
            return match.group(0)
        asset = (base / url).resolve()
        if not asset.exists() or not asset.is_file():
            return match.group(0)
        return f'src={quote}{to_data_uri(asset)}{quote}'
    text = re.sub(r'src=("|\')(.*?)(\1)', repl, text)
    output_path.write_text(text, encoding='utf-8')

def main() -> None:
    ap = argparse.ArgumentParser(description='Inline local assets in an HTML file to produce a standalone deliverable.')
    ap.add_argument('input_html', type=Path)
    ap.add_argument('output_html', type=Path)
    args = ap.parse_args()
    inline_html_assets(args.input_html, args.output_html)
    print(f'Wrote {args.output_html}')

if __name__ == '__main__':
    main()
