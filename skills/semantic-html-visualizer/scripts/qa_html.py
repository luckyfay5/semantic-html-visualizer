#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re
from html.parser import HTMLParser
from pathlib import Path
import validate_html as basic

class AssetParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.images=[]; self.sources=[]; self.visuals=[]
    def handle_starttag(self, tag, attrs):
        d=dict(attrs)
        if tag=='img': self.images.append({'src': d.get('src',''), 'alt': d.get('alt','')})
        if tag=='source': self.sources.append(d.get('src',''))
        if d.get('data-generated-visual')=='true': self.visuals.append(d)

def load_contracts(path: Path) -> dict:
    p = path.parent / 'references' / 'visual-contracts.json'
    # For output files, references usually are not next to the HTML; fall back to script location.
    if not p.exists():
        p = Path(__file__).resolve().parents[1] / 'references' / 'visual-contracts.json'
    if p.exists():
        return json.loads(p.read_text(encoding='utf-8')).get('contracts', {})
    return {}

def has_required_token(local: str, token: str) -> bool:
    if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_-]*', token):
        return re.search(r'class=[\"\'][^\"\']*(?<![A-Za-z0-9_-])' + re.escape(token) + r'(?![A-Za-z0-9_-])', local) is not None
    return token in local

def qa(path: Path):
    text=path.read_text(encoding='utf-8'); parsed=AssetParser(); parsed.feed(text); base=path.parent
    basic_report=basic.validate(path); warnings=[]; errors=[]; info={}
    missing=[]; external=[]; empty_alt=[]
    for img in parsed.images:
        src=img['src']
        if src.startswith(('http://','https://')): external.append(src)
        elif not src.startswith(('data:','#')) and not (base/src).exists(): missing.append(src)
        if not img['alt'].strip(): empty_alt.append(src)
    for src in parsed.sources:
        if src.startswith(('http://','https://')): external.append(src)
        elif not src.startswith(('data:','#')) and not (base/src).exists(): missing.append(src)
    if missing: warnings.append(f'missing local assets: {sorted(set(missing))}')
    if empty_alt: warnings.append(f'images with empty alt: {sorted(set(empty_alt))}')
    if external: warnings.append(f'external asset refs present: {sorted(set(external))}')

    contracts=load_contracts(path)
    for attrs in parsed.visuals:
        kind=attrs.get('data-demo-kind') or attrs.get('data-visual-kind') or ''
        declared=attrs.get('data-visual-contract') or attrs.get('data-math-contract') or ''
        contract=contracts.get(kind)
        if not kind:
            errors.append('generated visual missing data-demo-kind')
            continue
        if not declared:
            errors.append(f'{kind}: generated visual missing data-visual-contract')
        if contract:
            expected=str(contract.get('claim') or kind)
            if declared and declared != expected:
                errors.append(f'{kind}: declared contract {declared!r} does not match expected {expected!r}')
            local_match=re.search(r'<figure[^>]+data-demo-kind="'+re.escape(kind)+r'"[\s\S]*?</figure>', text)
            local=local_match.group(0) if local_match else text
            for token in contract.get('required_tokens', []):
                if not has_required_token(local, str(token)):
                    errors.append(f'{kind}: contract failed; missing required token {token!r}')
            cap_match=re.search(r'data-demo-kind="'+re.escape(kind)+r'"[\s\S]*?<figcaption[^>]*>([\s\S]*?)</figcaption>', text)
            caption=cap_match.group(1).lower() if cap_match else ''
            for term in contract.get('forbidden_caption_terms', []):
                if str(term).lower() in caption:
                    errors.append(f'{kind}: caption contains forbidden term {term!r}')
        else:
            warnings.append(f'{kind}: no visual contract found; manual review required')
        if attrs.get('data-source-grounding')=='manual-review-required':
            warnings.append(f'{kind}: source grounding requires manual review')

    if re.search(r'>\s*目录\s*<', text) and 'data-index' not in text and 'data-profile="designed-editorial"' in text:
        warnings.append('designed-editorial numbered TOC markers not detected')
    info['image_count']=len(parsed.images); info['source_count']=len(parsed.sources); info['generated_visual_count']=len(parsed.visuals); info['has_inline_assets']='data:image/' in text
    ok=basic_report.get('ok', False) and not errors
    return {'path':str(path),'basic':basic_report,'info':info,'errors':errors,'warnings':warnings,'ok':ok}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('html',type=Path); a=ap.parse_args(); r=qa(a.html); print(json.dumps(r,ensure_ascii=False,indent=2)); raise SystemExit(0 if r['ok'] else 1)
if __name__=='__main__': main()
