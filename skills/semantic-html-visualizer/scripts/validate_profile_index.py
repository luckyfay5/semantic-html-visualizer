#!/usr/bin/env python3
from __future__ import annotations
import json, re, sys
from pathlib import Path

REQ_TOP = [
    'id','slug','name','layout','typography','palette','component_budget','decorations','tonal_planes',
    'occasion','tone','signature_elements','component_grammar','visual_grammar','risk_notes','preview_recipe'
]
REQ_LAYOUT = ['skeleton','toc','hero','article_width','content_width','sidebar']
REQ_TYPO = ['display','heading','body','sans','mono','scale','line_height']
REQ_PAL = [
    'bg','surface','surface_alt','ink','muted','rule','accent','accent_strong','accent_soft',
    'formula_bg','formula_ink','formula_accent','theorem_bg','proof_rule','highlight_bg','decor',
    'feature_bg','feature_ink','feature_accent','semantic_bg','detail_rule'
]
HEX = re.compile(r'^#[0-9a-fA-F]{6}$')
KEBAB = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')

def rgb(h: str):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def dist(a: str, b: str) -> float:
    ra, ga, ba = rgb(a); rb, gb, bb = rgb(b)
    return ((ra-rb)**2 + (ga-gb)**2 + (ba-bb)**2) ** 0.5

def profile_id(profile: dict) -> str:
    return str(profile.get('id') or profile.get('slug') or '<missing>')

def validate(path: Path):
    d = json.loads(path.read_text(encoding='utf-8'))
    errors: list[str] = []
    warnings: list[str] = []
    seen_ids: set[str] = set()
    seen_slugs: set[str] = set()
    id_or_slug: set[str] = set()

    profiles = d.get('profiles', [])
    for p in profiles:
        pid = str(p.get('id') or '')
        slug = str(p.get('slug') or '')
        label = pid or slug or '<missing>'
        if not pid:
            errors.append(f'{label}: missing id')
        elif not KEBAB.match(pid):
            errors.append(f'{label}: id must be kebab-case')
        elif pid in seen_ids:
            errors.append(f'duplicate id {pid}')
        else:
            seen_ids.add(pid)
            id_or_slug.add(pid)

        if not slug:
            errors.append(f'{label}: missing slug')
        elif not KEBAB.match(slug):
            errors.append(f'{label}: slug must be kebab-case')
        elif slug in seen_slugs:
            errors.append(f'duplicate slug {slug}')
        else:
            seen_slugs.add(slug)
            id_or_slug.add(slug)

        for k in REQ_TOP:
            if k not in p:
                errors.append(f'{label}: missing {k}')
        for k in REQ_LAYOUT:
            if k not in p.get('layout', {}):
                errors.append(f'{label}: missing layout.{k}')
        for k in REQ_TYPO:
            if k not in p.get('typography', {}):
                errors.append(f'{label}: missing typography.{k}')
        pal = p.get('palette', {})
        for k in REQ_PAL:
            v = pal.get(k)
            if v is None:
                errors.append(f'{label}: missing palette.{k}')
            elif not HEX.match(str(v)):
                errors.append(f'{label}: palette.{k} is not #RRGGBB')
        for a, b, t in [('bg','surface',6),('surface','highlight_bg',8),('bg','formula_bg',12),('bg','rule',18),('surface','feature_bg',8)]:
            if HEX.match(str(pal.get(a, ''))) and HEX.match(str(pal.get(b, ''))) and dist(pal[a], pal[b]) < t:
                warnings.append(f'{label}: weak tonal difference {a}/{b}')
        sig = p.get('signature_elements') or []
        if isinstance(sig, list) and len(sig) < 3:
            warnings.append(f'{label}: few signature_elements; profile may feel like palette-only')
        grammar = p.get('component_grammar') or {}
        if isinstance(grammar, dict) and len(grammar) < 3:
            warnings.append(f'{label}: sparse component_grammar')
        vg = p.get('visual_grammar') or {}
        if isinstance(vg, dict) and len(vg) < 5:
            warnings.append(f'{label}: sparse visual_grammar; profile may not be structurally distinct')

    for req in ['editorial-warm','designed-editorial','research-minimal','course-companion']:
        if req not in id_or_slug:
            errors.append(f'missing required profile {req}')
    for alias, target in d.get('aliases', {}).items():
        if target not in id_or_slug:
            errors.append(f'alias {alias} targets unknown profile {target}')
    if 'profile_grammar_policy' not in d:
        warnings.append('missing top-level profile_grammar_policy')
    if 'identifier_policy' not in d:
        warnings.append('missing top-level identifier_policy')
    return {
        'path': str(path),
        'profile_count': len(profiles),
        'profile_ids': sorted(seen_ids),
        'version': d.get('version'),
        'errors': errors,
        'warnings': warnings,
        'ok': not errors,
    }

def main():
    if len(sys.argv) != 2:
        print('Usage: validate_profile_index.py references/profile-index.json')
        sys.exit(2)
    r = validate(Path(sys.argv[1]))
    print(json.dumps(r, ensure_ascii=False, indent=2))
    sys.exit(0 if r['ok'] else 1)

if __name__ == '__main__':
    main()
