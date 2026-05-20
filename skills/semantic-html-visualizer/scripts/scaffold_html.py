#!/usr/bin/env python3
"""Generate standalone semantic HTML from a source-grounded manifest."""
from __future__ import annotations
import argparse, datetime as dt, html, json, re, sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple

SUMMARIZABLE_TYPES={"meeting-notes","meeting","transcript","asr","voice-transcript","recording"}
BLOCK_LABELS={"definition":"Definition","theorem":"Theorem","lemma":"Lemma","proposition":"Proposition","corollary":"Corollary","remark":"Remark","example":"Example","exercise":"Exercise","problem":"Problem","abstract":"Abstract","citation-note":"Citation Note","related-work":"Related Work","note":"Note","warning":"Warning","aside":"Aside"}
MATH_BLOCKS={"equation","formula","formula-block","formula-wrap","theorem","lemma","proposition","corollary","proof","solution","hint","exercise","problem","demo","visual-demo"}

def esc(v: Any) -> str: return html.escape(str(v if v is not None else ""), quote=True)
def inline(v: Any) -> str:
    s=esc(v); s=re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s); s=re.sub(r"`([^`]+)`", r"<code>\1</code>", s); return s
def slugify(s: str, fallback: str) -> str:
    out=re.sub(r"[^a-zA-Z0-9]+","-",s.strip().lower()).strip("-"); return out or fallback
def is_zh(lang: str) -> bool: return lang.lower().startswith('zh')
def labels(lang: str) -> Dict[str,str]:
    return {"skip":"跳到正文","toc":"目录","source":"来源","updated":"最后更新","feature":"重点","formula":"公式"} if is_zh(lang) else {"skip":"Skip to content","toc":"Contents","source":"Source","updated":"Updated","feature":"Feature","formula":"Formula"}



def block_identity(block: Dict[str,Any], kind: str) -> str:
    return str(block.get('id') or block.get('source_id') or block.get('source_ref') or '').strip()

def block_attrs(block: Dict[str,Any], kind: str) -> str:
    attrs=[f'data-block-type="{esc(kind)}"']
    bid=block_identity(block, kind)
    if bid:
        attrs.append(f'data-source-id="{esc(bid)}"')
    if block.get('required') is True:
        attrs.append('data-required="true"')
    if block.get('source_ref'):
        attrs.append(f'data-source-ref="{esc(block.get("source_ref"))}"')
    return ' '.join(attrs)

def wrap_block(inner: str, block: Dict[str,Any], kind: str) -> str:
    if kind == 'html' and block.get('trusted') is True and not (block_identity(block, kind) or block.get('required') is True):
        return inner
    return f'<div class="source-block" {block_attrs(block, kind)}>{inner}</div>'

def load_index() -> Dict[str,Any]:
    path=Path(__file__).resolve().parents[1]/'references'/'profile-index.json'
    return json.loads(path.read_text(encoding='utf-8'))
def profile_id(profile: Dict[str,Any]) -> str:
    return str(profile.get('id') or profile.get('slug') or 'editorial-warm')

def resolve_profile(name: str|None, manifest: Dict[str,Any]) -> Dict[str,Any]:
    idx=load_index(); name=name or manifest.get('profile') or 'editorial-warm'; name=idx.get('aliases',{}).get(name,name)
    for p in idx.get('profiles',[]):
        ids={str(p.get('id') or ''), str(p.get('slug') or '')}
        aliases=set(map(str, p.get('aliases',[]) or []))
        if name in ids or name in aliases:
            return p
    raise SystemExit('unknown profile: '+str(name))

def math_tex(tex: Any) -> str:
    raw=str(tex if tex is not None else '').strip() or r'\text{ }'
    if raw.startswith('\\[') or raw.startswith('$$'): return esc(raw)
    return '\\[\n'+esc(raw)+'\n\\]'
def math_display(tex: Any, number: Any=None, cls='math-display') -> str:
    num=f'<span class="eq-number">({inline(number)})</span>' if number else ''
    return f'<div class="{cls}" role="math">{math_tex(tex)}{num}</div>'
def paragraphs(text: Any) -> str:
    parts=[p.strip() for p in re.split(r"\n\s*\n", str(text or '')) if p.strip()]
    return '\n'.join(f'<p>{inline(p)}</p>' for p in parts)
def list_html(items: Iterable[Any], ordered=False) -> str:
    tag='ol' if ordered else 'ul'; return f'<{tag}>'+''.join(f'<li>{inline(i)}</li>' for i in items)+f'</{tag}>'

def card(block: Dict[str,Any], kind: str) -> str:
    label=block.get('label') or BLOCK_LABELS.get(kind, kind.title()); title=block.get('title'); body=block.get('body') or block.get('text') or ''
    return f'<aside class="semantic-card {esc(kind)}"><div class="card-label">{inline(label)}</div>{f"<h3>{inline(title)}</h3>" if title else ""}{paragraphs(body)}</aside>'
def details(block: Dict[str,Any], kind: str) -> str:
    label=block.get('label') or ('Proof' if kind=='proof' else 'Solution' if kind=='solution' else kind.title()); body=block.get('body') or block.get('text') or ''
    open_attr=' open' if block.get('open', kind=='proof') else ''; qed='<div class="qed">□</div>' if kind=='proof' else ''
    return f'<details class="{esc(kind)}"{open_attr}><summary>{inline(label)}</summary>{paragraphs(body)}{qed}</details>'
def quote(block: Dict[str,Any], kind: str='quote') -> str:
    q=block.get('quote') or block.get('text') or block.get('body') or ''; cite=block.get('cite') or block.get('source') or ''
    cap=f'<figcaption class="pull-quote-attr">— {inline(cite)}</figcaption>' if cite else ''
    return f'<figure class="pull-quote semantic-{esc(kind)}"><div class="pull-quote-bar"></div><blockquote class="pull-quote-content"><p class="pull-quote-text">{inline(q)}</p>{cap}</blockquote></figure>'
def highlight(block: Dict[str,Any], kind: str='highlight') -> str:
    title=block.get('title'); body=block.get('body') or block.get('text') or ''
    return f'<aside class="insight-highlight semantic-{esc(kind)}">{f"<h3>{inline(title)}</h3>" if title else ""}{paragraphs(body)}</aside>'
def formula_block(block: Dict[str,Any], lab: Dict[str,str]) -> str:
    formula=block.get('formula') or block.get('tex') or block.get('body') or ''; label=block.get('label') or lab['formula']; title=block.get('title') or ''
    body=block.get('description') or block.get('text') or ''; bullets=block.get('items') or block.get('bullets') or []
    ul='<ul>'+''.join(f'<li>{inline(i)}</li>' for i in bullets)+'</ul>' if bullets else ''
    return f'<section class="feature-block formula-wrap" aria-label="formula block"><div class="formula-left">{math_display(formula, cls="formula-display")}<div class="formula-label">{inline(label)}</div></div><div class="formula-right">{f"<h3>{inline(title)}</h3>" if title else ""}{paragraphs(body) if body else ""}{ul}</div></section>'

def formula_row(block: Dict[str,Any]) -> str:
    formulas=block.get('formulas') or block.get('items') or []
    if not formulas:
        formulas=[block.get('formula') or block.get('tex') or block.get('text') or block.get('body') or '']
    cells=[]
    for item in formulas:
        if isinstance(item, dict):
            tex=item.get('formula') or item.get('tex') or item.get('text') or item.get('body') or ''
            label=item.get('label') or ''
        else:
            tex=str(item); label=''
        cells.append(f'<div class="formula-row-item">{math_tex(tex)}{f"<span>{inline(label)}</span>" if label else ""}</div>')
    return '<div class="formula-row" role="math">'+''.join(cells)+'</div>'

def speaker_stream(block: Dict[str,Any]) -> str:
    title=block.get('title') or block.get('label') or ''
    raw=block.get('groups') or block.get('items') or []
    merged=[]
    for item in raw:
        d=item if isinstance(item, dict) else {'speaker':'Speaker','text':str(item)}
        speaker=str(d.get('speaker') or d.get('name') or d.get('label') or 'Speaker')
        role=str(d.get('role') or d.get('type') or 'participant')
        body=d.get('text') or d.get('body') or d.get('paragraphs') or ''
        if isinstance(body, list):
            body='\n\n'.join(str(x) for x in body)
        if merged and merged[-1]['speaker']==speaker and merged[-1]['role']==role:
            merged[-1]['text']=str(merged[-1].get('text') or '')+'\n\n'+str(body)
        else:
            merged.append({'speaker':speaker,'role':role,'text':str(body)})
    groups=[]
    for i,d in enumerate(merged,1):
        role_slug=slugify(d.get('role','participant'), 'participant')
        speaker=d.get('speaker','Speaker')
        groups.append(f'<div class="speaker-group role-{esc(role_slug)}" data-speaker="{esc(speaker)}"><div class="speaker-label"><span>{inline(speaker)}</span><em>{inline(d.get("role",""))}</em></div><div class="speaker-body">{paragraphs(d.get("text") or "")}</div></div>')
    return f'<section class="speaker-stream">{f"<h3>{inline(title)}</h3>" if title else ""}{"".join(groups)}</section>'

def compare(block: Dict[str,Any]) -> str:
    cards=[]
    for i,item in enumerate((block.get('items') or [])[:2],1):
        d=item if isinstance(item,dict) else {'title':str(item),'text':''}; side='left' if i==1 else 'right'
        cards.append(f'<div class="vs-card vs-{side}"><span class="vs-type">{inline(d.get("tag") or ("A" if i==1 else "B"))}</span><h3 class="vs-card-title">{inline(d.get("title") or "")}</h3>{paragraphs(d.get("text") or d.get("body") or "")}</div>')
    return '<div class="vs-grid">'+''.join(cards)+'</div>'
def key_points(block: Dict[str,Any]) -> str:
    out=[]
    for i,item in enumerate(block.get('items') or [],1):
        d=item if isinstance(item,dict) else {'title':f'{i:02d}','text':str(item)}
        out.append(f'<div class="kp-card"><span class="kp-num">{inline(d.get("num") or f"{i:02d}")}</span><h3>{inline(d.get("title") or f"Point {i}")}</h3>{paragraphs(d.get("text") or d.get("body") or "")}</div>')
    return '<div class="key-points">'+''.join(out)+'</div>'
def chain(block: Dict[str,Any]) -> str:
    rows=[]
    for i,item in enumerate(block.get('items') or [],1):
        d=item if isinstance(item,dict) else {'title':f'Step {i}','text':str(item)}
        rows.append(f'<div class="chain-item"><div class="chain-dot">{i}</div><div class="chain-body"><h4>{inline(d.get("title") or f"Step {i}")}</h4>{paragraphs(d.get("text") or d.get("body") or "")}</div></div>')
    return '<div class="chain">'+''.join(rows)+'</div>'
def checklist(block: Dict[str,Any]) -> str:
    title=block.get('title')
    items=block.get('items') or block.get('tasks') or []
    lis=[]
    for item in items:
        if isinstance(item,dict):
            checked=' checked' if item.get('checked') else ''
            text=item.get('text') or item.get('body') or item.get('title') or ''
        else:
            checked=''
            text=str(item)
        lis.append(f'<li{checked}><span class="checkmark" aria-hidden="true"></span>{inline(text)}</li>')
    return f'<aside class="checklist-block">{f"<h3>{inline(title)}</h3>" if title else ""}<ul class="checklist">{"".join(lis)}</ul></aside>'
def metric(block: Dict[str,Any]) -> str:
    items=block.get('items')
    if not items:
        items=[block]
    cards=[]
    for item in items:
        d=item if isinstance(item,dict) else {'value':str(item),'label':''}
        cards.append(f'<div class="metric-card"><strong>{inline(d.get("value") or d.get("number") or d.get("stat") or "")}</strong><span>{inline(d.get("label") or d.get("title") or "")}</span>{paragraphs(d.get("text") or d.get("body") or "")}</div>')
    return '<div class="metric-grid">'+''.join(cards)+'</div>'
_VISUAL_CONTRACTS_CACHE: Dict[str,Any] | None = None

def load_visual_contracts() -> Dict[str,Any]:
    """Load declared contracts for skill-generated visual demos."""
    global _VISUAL_CONTRACTS_CACHE
    if _VISUAL_CONTRACTS_CACHE is not None:
        return _VISUAL_CONTRACTS_CACHE
    candidates = [
        Path(__file__).resolve().parents[1] / 'references' / 'visual-contracts.json',
        Path(__file__).resolve().with_name('visual-contracts.json'),
    ]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text(encoding='utf-8'))
            _VISUAL_CONTRACTS_CACHE = data.get('contracts', {})
            return _VISUAL_CONTRACTS_CACHE
    _VISUAL_CONTRACTS_CACHE = {}
    return _VISUAL_CONTRACTS_CACHE

def demo(block: Dict[str,Any]) -> str:
    kind=str(block.get('demo') or block.get('kind') or 'quarter-circle').strip()
    caption=block.get('caption') or ''
    contracts=load_visual_contracts()
    if kind not in contracts:
        raise ValueError(f"unsupported visual demo kind '{kind}'. Supported demos: {', '.join(sorted(contracts)) or 'none'}")
    claim=str(contracts.get(kind,{}).get('claim') or kind)
    manifest_claim=block.get('visual_contract') or block.get('math_contract') or block.get('contract')
    if manifest_claim and str(manifest_claim) != claim:
        raise ValueError(f"visual demo '{kind}' declares contract='{manifest_claim}', expected '{claim}'")
    source_grounding='manifest' if (block.get('source_relation') or block.get('source_quote')) else 'manual-review-required'
    if kind=='projection': svg='<svg viewBox="0 0 260 180"><line x1="35" y1="135" x2="230" y2="135"/><line x1="55" y1="135" x2="172" y2="55"/><line class="demo-dashed" x1="172" y1="55" x2="172" y2="135"/><path class="demo-fill" d="M55 135 L172 135 L172 55 Z"/><text x="110" y="154">projection</text></svg>'
    elif kind=='curve-grid': svg='<svg viewBox="0 0 260 180"><path class="grid-line" d="M40 25 V155 M80 25 V155 M120 25 V155 M160 25 V155 M200 25 V155 M20 55 H235 M20 95 H235 M20 135 H235"/><line x1="25" y1="145" x2="235" y2="145"/><line x1="40" y1="160" x2="40" y2="20"/><path class="curve" d="M35 130 C80 120,100 40,145 64 S198 135,230 48" fill="none"/></svg>'
    elif kind=='angle-vector': svg='<svg viewBox="0 0 260 190"><line x1="45" y1="145" x2="220" y2="145"/><line x1="45" y1="145" x2="170" y2="45"/><path class="demo-arc" d="M83 145 A38 38 0 0 0 76 116"/><text x="88" y="124">θ</text><text x="222" y="150">x</text><text x="174" y="43">y</text></svg>'
    else: svg='<svg viewBox="0 0 320 220"><line x1="70" y1="165" x2="265" y2="165"/><line x1="70" y1="165" x2="70" y2="45"/><path class="demo-fill" d="M70 165 L130 165 A60 60 0 0 0 70 105 Z"/><path class="demo-arc" d="M130 165 A60 60 0 0 0 70 105"/><path class="demo-square" d="M70 165 L95 165 L95 140 L70 140"/><text x="145" y="142">90°</text><text x="272" y="170">x</text><text x="62" y="38">y</text></svg>'
    return f'<figure class="visual-demo math-demo demo-{esc(kind)}" data-generated-visual="true" data-demo-kind="{esc(kind)}" data-visual-contract="{esc(claim)}" data-math-contract="{esc(claim)}" data-source-grounding="{esc(source_grounding)}">{svg}<figcaption data-caption-role="visual-demo-caption">{inline(caption)}</figcaption></figure>'

def figure(block: Dict[str,Any]) -> str:
    src=block.get('src'); alt=block.get('alt') or 'Figure'; cap=block.get('caption') or ''
    img_attrs=[]
    if block.get('anchor_after') or block.get('data_anchor_after'):
        img_attrs.append(f'data-anchor-after="{esc(block.get("anchor_after") or block.get("data_anchor_after"))}"')
    if block.get('anchor_before') or block.get('data_anchor_before'):
        img_attrs.append(f'data-anchor-before="{esc(block.get("anchor_before") or block.get("data_anchor_before"))}"')
    if block.get('mind_map') is True or block.get('mind_map_image') is True or str(block.get('kind') or '').lower() == 'mind-map':
        img_attrs.append('data-mind-map-image="true"')
    if block.get('source_media') is not False:
        img_attrs.append('data-source-media="true"')
    extra=(' ' + ' '.join(img_attrs)) if img_attrs else ''
    vis=f'<img src="{esc(src)}" alt="{esc(alt)}"{extra}>' if src else '<div class="figure-placeholder">figure needs review</div>'
    return f'<figure class="content-figure">{vis}{f"<figcaption>{inline(cap)}</figcaption>" if cap else ""}</figure>'
def video(block: Dict[str,Any]) -> str:
    src=block.get('src'); cap=block.get('caption') or ''
    if not src: return '<figure class="media-card"><div class="figure-placeholder">video source missing</div></figure>'
    return f'<figure class="media-card"><video controls muted playsinline preload="metadata"><source src="{esc(src)}" type="{esc(block.get("mime") or "video/mp4")}"></video><figcaption>{inline(cap)}</figcaption></figure>'
def table(block: Dict[str,Any]) -> str:
    headers=block.get('headers') or []; rows=block.get('rows') or []
    thead='<thead><tr>'+''.join(f'<th>{inline(h)}</th>' for h in headers)+'</tr></thead>' if headers else ''
    tbody='<tbody>'+''.join('<tr>'+''.join(f'<td>{inline(c)}</td>' for c in (r if isinstance(r,list) else [r]))+'</tr>' for r in rows)+'</tbody>'
    cap=f'<caption>{inline(block.get("caption"))}</caption>' if block.get('caption') else ''
    return f'<div class="table-scroll"><table>{cap}{thead}{tbody}</table></div>'

def render_block(block: Dict[str,Any], lab: Dict[str,str]) -> str:
    kind=str(block.get('type','paragraph')).lower().strip()
    if kind in {'paragraph','text'}:
        inner=paragraphs(block.get('text') or block.get('body') or '')
    elif kind=='equation':
        inner=math_display(block.get('tex') or block.get('body') or '', block.get('number') or block.get('eqno'))
    elif kind in {'formula','formula-block','formula-wrap'}:
        inner=formula_block(block, lab)
    elif kind in {'formula-row','equation-row'}:
        inner=formula_row(block)
    elif kind in {'quote','pull-quote','teacher-quote'}:
        inner=quote(block, kind)
    elif kind in {'highlight','insight','callout','course-theme','life-example','concept-bridge','reflection-question','abstract','citation-note','related-work','note','warning','takeaway'}:
        inner=highlight(block, kind)
    elif kind in {'compare','comparison','vs-grid'}:
        inner=compare(block)
    elif kind in {'key-points','key_points','cards'}:
        inner=key_points(block)
    elif kind in {'checklist','check-list','task-list'}:
        inner=checklist(block)
    elif kind in {'metric','metrics','stat','stats','kpi'}:
        inner=metric(block)
    elif kind in {'chain','steps-chain','timeline'}:
        inner=chain(block)
    elif kind in {'speaker-stream','speaker_stream','transcript','utterances'}:
        inner=speaker_stream(block)
    elif kind in BLOCK_LABELS:
        inner=card(block, kind)
    elif kind in {'proof','solution','hint','details'}:
        inner=details(block, kind)
    elif kind=='code':
        code=esc(block.get('code') or block.get('text') or block.get('body') or '')
        lang=esc(block.get('language') or block.get('lang') or '')
        inner=f'<pre class="code-block"><code class="language-{lang}">{code}</code></pre>'
    elif kind in {'list','bullets'}:
        inner=list_html(block.get('items') or [])
    elif kind in {'ordered-list','steps'}:
        inner=list_html(block.get('items') or [], True)
    elif kind=='table':
        inner=table(block)
    elif kind in {'image','figure','source-image-feature'}:
        inner=figure(block)
    elif kind in {'video','media'}:
        inner=video(block)
    elif kind in {'demo','visual-demo','animation'}:
        inner=demo(block)
    elif kind=='html' and block.get('trusted') is True:
        inner=str(block.get('html') or '')
    else:
        inner=paragraphs(block.get('text') or block.get('body') or '')
    return wrap_block(inner, block, kind)

def css(profile: Dict[str,Any]) -> str:
    pal=profile['palette']; typ=profile['typography']; layout=profile['layout']; slug=profile_id(profile); h1=typ.get('scale',{}).get('h1','clamp(2rem,5vw,3.6rem)'); h2=typ.get('scale',{}).get('h2','clamp(1.4rem,3vw,2rem)')
    hero_pad='clamp(1.7rem,4vw,3rem) 0 clamp(1.25rem,3vw,2.1rem)' if layout.get('hero')!='minimal-title-band' else 'clamp(1.2rem,3vw,2rem) 0 clamp(1rem,2vw,1.5rem)'
    return f"""{typ.get('import','')}
:root{{--content-width:{layout.get('content_width','900px')};--article-width:{layout.get('article_width','780px')};--color-bg:{pal['bg']};--color-surface:{pal['surface']};--color-surface-alt:{pal['surface_alt']};--color-ink:{pal['ink']};--color-muted:{pal['muted']};--color-rule:{pal['rule']};--color-accent:{pal['accent']};--color-accent-strong:{pal['accent_strong']};--color-accent-soft:{pal['accent_soft']};--formula-bg:{pal['formula_bg']};--formula-ink:{pal['formula_ink']};--formula-accent:{pal.get('formula_accent',pal['accent'])};--theorem-bg:{pal['theorem_bg']};--proof-rule:{pal['proof_rule']};--highlight-bg:{pal['highlight_bg']};--decor-color:{pal['decor']};--font-display:{typ['display']};--font-heading:{typ['heading']};--font-body:{typ['body']};--font-sans:{typ['sans']};--font-mono:{typ['mono']};--h1-size:{h1};--h2-size:{h2};}}
*,*::before,*::after{{box-sizing:border-box}}html{{scroll-behavior:smooth}}.source-block{{display:contents}}body{{margin:0;background:var(--color-bg);color:var(--color-ink);font-family:var(--font-body);line-height:{typ.get('line_height',{}).get('body',1.88)};overflow-x:hidden}}body::before{{content:'';position:fixed;inset:0;pointer-events:none;z-index:999;opacity:.14;background:radial-gradient(circle at 12% 8%,color-mix(in srgb,var(--decor-color),transparent 82%),transparent 18rem),radial-gradient(circle at 88% 20%,color-mix(in srgb,var(--color-accent-soft),transparent 70%),transparent 22rem)}}body[data-profile="research-minimal"]::before,body[data-profile="research-atlas"]::before{{background-image:linear-gradient(to right,color-mix(in srgb,var(--color-rule),transparent 76%) 1px,transparent 1px),linear-gradient(to bottom,color-mix(in srgb,var(--color-rule),transparent 82%) 1px,transparent 1px);background-size:56px 56px;opacity:.2}}a{{color:var(--color-accent-strong)}}code{{font-family:var(--font-mono)}}.skip-link{{position:absolute;left:.75rem;top:-4rem;background:var(--color-ink);color:var(--color-surface);padding:.5rem .75rem;z-index:1000}}.skip-link:focus{{top:.75rem}}
.hero{{background:var(--color-accent-strong);color:var(--color-bg);border-bottom:1px solid color-mix(in srgb,var(--color-accent),transparent 55%);position:relative;overflow:hidden}}.hero::before{{content:'';position:absolute;right:-3rem;bottom:-7rem;width:min(30vw,300px);height:min(30vw,300px);border:1px solid color-mix(in srgb,var(--decor-color),transparent 55%);border-radius:50%;opacity:.5}}body[data-profile="research-minimal"] .hero,body[data-profile="research-atlas"] .hero{{background:var(--color-surface);color:var(--color-ink)}}body[data-profile="research-minimal"] .hero::before,body[data-profile="research-atlas"] .hero::before{{display:none}}body[data-profile="designed-editorial"] .hero::after{{content:'';position:absolute;right:10%;bottom:.7rem;width:180px;height:180px;opacity:.22;background:radial-gradient(circle,transparent 46%,var(--decor-color) 47%,transparent 48%),linear-gradient(35deg,transparent 49%,var(--decor-color) 50%,transparent 51%)}}
.hero-inner{{width:min(var(--content-width),calc(100% - 48px));margin:0 auto;padding:{hero_pad};position:relative;z-index:1}}.profile-label{{display:none}}h1{{font-family:var(--font-display);font-size:var(--h1-size);line-height:1.12;letter-spacing:-.035em;margin:0 0 .7rem;max-width:min(28ch,100%);text-wrap:balance}}.subtitle{{max-width:66ch;color:color-mix(in srgb,currentColor,transparent 25%);font-size:clamp(1rem,1.6vw,1.13rem);margin:0}}.source-note{{font:400 .76rem/1.6 var(--font-mono);color:color-mix(in srgb,currentColor,transparent 42%);margin-top:.7rem}}
.toc{{position:sticky;top:0;z-index:50;background:color-mix(in srgb,var(--color-bg),white 18%);backdrop-filter:blur(14px);border-bottom:1px solid var(--color-rule)}}.toc-inner{{width:min(var(--content-width),calc(100% - 48px));margin:0 auto;display:flex;align-items:center;gap:1rem;padding:.66rem 0}}.toc h2{{margin:0;flex:0 0 auto;font:650 .72rem/1 var(--font-sans);letter-spacing:.12em;color:var(--color-accent-strong);text-transform:uppercase}}.toc ol{{list-style:none;margin:0;padding:0;display:flex;align-items:center;gap:.35rem;overflow-x:auto;scrollbar-width:thin}}.toc a{{display:inline-flex;align-items:center;gap:.45rem;text-decoration:none;color:var(--color-ink);font:520 .84rem/1 var(--font-sans);padding:.42rem .62rem;border-bottom:1px solid transparent}}.toc a:hover{{border-color:var(--color-accent);color:var(--color-accent-strong)}}body[data-profile="designed-editorial"] .toc{{position:sticky;top:0;background:color-mix(in srgb,var(--color-bg),white 18%);backdrop-filter:blur(14px);border-bottom:1px solid var(--color-rule)}}body[data-profile="designed-editorial"] .toc-inner{{margin-top:0;margin-bottom:0;padding:.85rem 1.1rem;border:none;border-radius:0;background:transparent}}body[data-profile="designed-editorial"] .toc h2{{padding-right:1rem;border-right:1px solid var(--color-rule)}}body[data-profile="designed-editorial"] .toc a::before{{content:attr(data-index);display:inline-grid;place-items:center;width:1.55rem;height:1.55rem;border-radius:50%;background:var(--color-accent-strong);color:var(--color-accent);font:700 .72rem/1 var(--font-sans)}}
.page-shell{{width:min(var(--content-width),calc(100% - 48px));margin:0 auto;padding:clamp(2.4rem,5vw,4rem) 0 clamp(4rem,8vw,6rem)}}.page-shell.has-rail{{display:grid;grid-template-columns:minmax(180px,240px) minmax(0,1fr);gap:clamp(2rem,5vw,4rem);align-items:start}}.research-rail{{position:sticky;top:4.5rem;padding-right:1.4rem;border-right:1px solid var(--color-rule);color:var(--color-muted);font-family:var(--font-sans)}}.research-rail h2{{font-size:.86rem;color:var(--color-accent-strong);margin:0 0 .8rem}}.research-rail ol{{list-style:none;margin:0 0 1.5rem;padding:0;display:grid;gap:.55rem}}.research-rail a{{text-decoration:none;color:var(--color-ink);font-size:.88rem}}.research-meta{{border-top:1px solid var(--color-rule);padding-top:1rem;display:grid;gap:1rem;font-size:.82rem;line-height:1.65}}.research-meta strong{{display:block;color:var(--color-accent-strong);margin-bottom:.25rem}}
main,article{{min-width:0}}article{{width:min(var(--article-width),100%);margin:0 auto}}.content-section{{padding:clamp(2.2rem,5vw,3.7rem) 0;border-top:1px solid var(--color-rule)}}.content-section:first-child{{border-top:0;padding-top:0}}.section-label{{display:flex;align-items:center;gap:.85rem;margin-bottom:1.1rem}}.section-number{{font:650 .72rem/1 var(--font-mono);color:var(--color-accent);letter-spacing:.12em;text-transform:uppercase}}.section-line{{flex:1;height:1px;background:linear-gradient(to right,var(--color-rule),transparent)}}.content-section h2{{font-family:var(--font-heading);font-size:var(--h2-size);line-height:1.32;margin:0 0 1rem}}p{{margin:0 0 1.05rem;font-size:1rem}}ul,ol{{padding-left:1.35rem}}li{{margin-bottom:.45rem}}
.math-display{{margin:1.5rem 0;padding:1.1rem 1.25rem;background:var(--formula-bg);color:var(--formula-ink);border:1px solid color-mix(in srgb,var(--formula-accent),transparent 45%);border-radius:6px;overflow-x:auto;max-width:100%;position:relative}}.eq-number{{float:right;margin-left:1rem;font-family:var(--font-mono);color:var(--color-muted)}}mjx-container[display="true"]{{overflow-x:auto;overflow-y:hidden;max-width:100%;padding-block:.2rem}}
.semantic-card,details.proof,details.solution,details.hint{{margin:1.25rem 0;padding:1.15rem 1.25rem;border:1px solid var(--color-rule);border-left:3px solid var(--proof-rule);border-radius:0 6px 6px 0;background:var(--theorem-bg);box-shadow:none}}.semantic-card h3{{margin:.2rem 0 .65rem;font-family:var(--font-heading);font-size:1.05rem}}.card-label,details>summary{{font:650 .72rem/1 var(--font-mono);color:var(--color-accent);letter-spacing:.12em;text-transform:uppercase}}details>summary{{cursor:pointer;margin-bottom:.7rem}}.qed{{text-align:right;font-size:1.15rem}}
.insight-highlight{{background:var(--highlight-bg);border-left:3px solid var(--color-accent-strong);border-radius:0 6px 6px 0;padding:1.2rem 1.35rem;margin:1.55rem 0}}.pull-quote{{margin:1.75rem 0;display:flex}}.pull-quote-bar{{width:3px;background:var(--color-accent);flex-shrink:0;margin-right:24px}}.pull-quote-content{{margin:0}}.pull-quote-text{{font-family:var(--font-display);font-style:italic;font-size:clamp(1.2rem,2.6vw,1.82rem);color:var(--color-accent-strong);line-height:1.55;margin-bottom:10px}}.pull-quote-attr{{font:500 .72rem/1 var(--font-sans);letter-spacing:.1em;color:var(--color-muted)}}
.formula-wrap{{display:grid;grid-template-columns:minmax(15rem,.42fr) minmax(0,1fr);border:1px solid color-mix(in srgb,var(--formula-accent),transparent 45%);border-radius:8px;overflow:hidden;margin:1.8rem 0;box-shadow:0 8px 26px color-mix(in srgb,var(--color-ink),transparent 94%)}}.formula-left{{background:var(--formula-bg);color:var(--formula-ink);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:1.6rem 1.25rem;gap:.6rem;min-width:0}}.formula-display{{font-family:var(--font-display);font-size:clamp(1.35rem,3.8vw,2.65rem);font-weight:700;line-height:1.15;max-width:100%;overflow-x:auto}}.formula-label{{font:600 .64rem/1.4 var(--font-mono);letter-spacing:.16em;color:var(--formula-accent);text-transform:uppercase;text-align:center}}.formula-right{{background:var(--color-surface-alt);padding:1.35rem 1.55rem}}.formula-right h3{{margin:0 0 .5rem;color:var(--color-accent-strong);font-family:var(--font-heading);font-size:1rem}}.formula-right p,.formula-right li{{font-size:.94rem;line-height:1.72}}
.key-points{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:.9rem;margin:1.55rem 0}}.kp-card{{background:var(--color-surface);border:1px solid var(--color-rule);border-radius:8px;padding:1rem;box-shadow:none}}.kp-num{{display:block;font:650 .68rem/1 var(--font-mono);color:var(--color-accent);letter-spacing:.1em;margin-bottom:.65rem}}.kp-card h3{{font-family:var(--font-heading);font-size:1rem;margin:0 0 .35rem}}.kp-card p{{font-size:.92rem;color:var(--color-muted);line-height:1.75;margin-bottom:0}}
.vs-grid{{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin:1.8rem 0}}.vs-card{{border-radius:8px;padding:clamp(1.25rem,3vw,1.75rem);border:1px solid var(--color-rule);position:relative;overflow:hidden;min-height:10rem}}.vs-card::before{{content:'';position:absolute;right:-50px;bottom:-50px;width:150px;height:150px;border-radius:50%;border:1px solid currentColor;opacity:.08}}.vs-left{{background:var(--color-surface)}}.vs-right{{background:var(--color-accent-strong);border-color:var(--color-accent-strong);color:var(--color-bg)}}.vs-type{{display:inline-block;font:650 .64rem/1 var(--font-mono);letter-spacing:.15em;text-transform:uppercase;padding:.32rem .55rem;border:1px solid color-mix(in srgb,var(--color-accent),transparent 35%);margin-bottom:1rem;background:var(--color-accent-soft);color:var(--color-accent-strong)}}.vs-right .vs-type{{background:rgba(255,255,255,.12);color:rgba(255,255,255,.86)}}.vs-card-title{{font-family:var(--font-heading);font-size:clamp(1.16rem,2.3vw,1.65rem);line-height:1.35;margin:0 0 .65rem;color:var(--color-accent-strong)}}.vs-right .vs-card-title{{color:var(--color-bg)}}.vs-card p{{font-size:.94rem;line-height:1.8;color:var(--color-muted)}}.vs-right p{{color:rgba(255,255,255,.72)}}
.chain{{display:flex;flex-direction:column;margin:1.45rem 0}}.chain-item{{display:flex;gap:1rem;align-items:flex-start;position:relative;padding-bottom:1.25rem}}.chain-dot{{width:1.8rem;height:1.8rem;border-radius:50%;background:var(--color-accent-strong);color:var(--color-surface);font:650 .7rem/1 var(--font-mono);display:flex;align-items:center;justify-content:center;flex:0 0 auto}}.chain-body h4{{font-family:var(--font-heading);font-size:1rem;margin:0 0 .25rem}}.chain-body p{{font-size:.92rem;color:var(--color-muted);line-height:1.75;margin-bottom:0}}
.checklist-block{{margin:1.45rem 0;padding:1rem 1.1rem;border:1px solid var(--color-rule);border-radius:8px;background:var(--color-surface)}}.checklist-block h3{{margin:0 0 .75rem;font-family:var(--font-heading);font-size:1rem;color:var(--color-accent-strong)}}.checklist{{list-style:none;padding:0;margin:0;display:grid;gap:.55rem}}.checklist li{{display:flex;align-items:flex-start;gap:.6rem;margin:0;color:var(--color-ink)}}.checklist li[checked]{{color:var(--color-muted)}}.checkmark{{width:.9rem;height:.9rem;flex:0 0 auto;margin-top:.32rem;border:1px solid var(--color-accent);border-radius:2px;background:var(--color-surface)}}.checklist li[checked] .checkmark{{background:var(--color-accent);box-shadow:inset 0 0 0 2px var(--color-surface)}}.metric-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.8rem;margin:1.45rem 0}}.metric-card{{padding:1rem;border:1px solid var(--color-rule);border-radius:8px;background:var(--color-surface);box-shadow:none}}.metric-card strong{{display:block;font-family:var(--font-display);font-size:clamp(1.45rem,4vw,2.4rem);line-height:1;color:var(--color-accent-strong);margin-bottom:.4rem}}.metric-card span{{display:block;font:650 .72rem/1.45 var(--font-sans);letter-spacing:.08em;text-transform:uppercase;color:var(--color-accent)}}.metric-card p{{margin:.55rem 0 0;font-size:.88rem;line-height:1.65;color:var(--color-muted)}}
.formula-row{{display:flex;flex-wrap:wrap;gap:.85rem;margin:1.45rem 0;align-items:center}}.formula-row-item{{display:inline-flex;align-items:center;gap:.5rem;padding:.7rem 1rem;border:1px solid var(--color-rule);border-radius:14px;background:var(--color-surface);font-weight:650;color:var(--color-accent-strong)}}.formula-row-item mjx-container{{margin:0!important}}.formula-row-item span{{font:600 .74rem/1 var(--font-sans);color:var(--color-muted);letter-spacing:.04em}}
.speaker-stream{{margin:1.65rem 0;border:1px solid var(--color-rule);border-radius:16px;background:color-mix(in srgb,var(--color-surface),var(--color-bg) 16%);overflow:hidden}}.speaker-stream>h3{{margin:0;padding:1rem 1.15rem;border-bottom:1px solid var(--color-rule);font-family:var(--font-heading);font-size:1.05rem}}.speaker-group{{display:grid;grid-template-columns:minmax(130px,190px) 1fr;gap:1rem;padding:1.05rem 1.15rem;border-top:1px solid color-mix(in srgb,var(--color-rule),transparent 35%);position:relative}}.speaker-group:first-of-type{{border-top:0}}.speaker-group::before{{content:'';position:absolute;left:0;top:0;bottom:0;width:6px;background:var(--speaker-rail,var(--color-accent))}}.speaker-label{{font-family:var(--font-sans);padding-left:.55rem}}.speaker-label span{{display:block;font-weight:750;color:var(--color-accent-strong)}}.speaker-label em{{display:block;margin-top:.24rem;font-style:normal;font-size:.72rem;color:var(--color-muted);letter-spacing:.05em;text-transform:uppercase}}.speaker-body p{{margin-bottom:.85rem;line-height:1.78}}.role-teacher,.role-host,.role-main{{--speaker-rail:#c78945;background:linear-gradient(90deg,rgba(199,137,69,.10),transparent 42%)}}.role-student,.role-participant{{--speaker-rail:#5d9a88;background:linear-gradient(90deg,rgba(93,154,136,.10),transparent 42%)}}.role-guest,.role-parent,.role-assistant{{--speaker-rail:#8e7ab5;background:linear-gradient(90deg,rgba(142,122,181,.10),transparent 42%)}}.edit-toolbar{{position:sticky;top:3.1rem;z-index:60;margin:0 auto;padding:.55rem .75rem;width:min(var(--content-width),calc(100% - 48px));display:flex;gap:.5rem;justify-content:flex-end;background:color-mix(in srgb,var(--color-surface),transparent 12%);border:1px solid var(--color-rule);border-radius:0 0 12px 12px;backdrop-filter:blur(10px)}}.edit-toolbar button{{border:1px solid var(--color-rule);background:var(--color-surface);color:var(--color-ink);border-radius:999px;padding:.38rem .72rem;font:650 .76rem/1 var(--font-sans);cursor:pointer}}body[data-editable="true"] article[contenteditable="true"]{{outline:2px dashed color-mix(in srgb,var(--color-accent),transparent 62%);outline-offset:12px}}
.math-demo{{margin:1.75rem auto;padding:1rem;border:1px solid var(--color-rule);border-radius:8px;background:var(--color-surface);text-align:center;overflow:hidden}}.math-demo svg{{width:min(320px,100%);height:auto;color:var(--color-accent-strong)}}.math-demo line{{stroke:currentColor;stroke-width:1.4}}.math-demo text{{fill:var(--color-accent-strong);font-family:var(--font-heading);font-size:16px}}.demo-fill{{fill:color-mix(in srgb,var(--color-accent),transparent 78%);stroke:none}}.demo-arc{{fill:none;stroke:var(--color-accent);stroke-width:3}}.demo-square{{fill:none;stroke:var(--color-accent);stroke-width:2.2}}.demo-dashed{{stroke-dasharray:5 5;opacity:.65}}.grid-line{{stroke:var(--color-rule);stroke-width:1;opacity:.75}}.curve{{stroke:var(--color-accent);stroke-width:2.4}}
.code-block{{overflow-x:auto;max-width:100%;padding:1rem;border:1px solid var(--color-rule);border-radius:8px;background:var(--formula-bg);color:var(--formula-ink);font-family:var(--font-mono);line-height:1.6}}
.table-scroll{{overflow-x:auto;margin:1rem 0;max-width:100%}}table{{width:100%;border-collapse:collapse;background:var(--color-surface)}}th,td{{border:1px solid var(--color-rule);padding:.55rem .7rem;vertical-align:top}}th{{color:var(--color-accent-strong);text-align:left}}.content-figure,.media-card{{margin:1.5rem 0;padding:.75rem;border:1px solid var(--color-rule);border-radius:8px;background:var(--color-surface);overflow:hidden}}.content-figure img,.media-card video{{max-width:100%;width:100%;height:auto;display:block;border-radius:4px}}.figure-placeholder{{min-height:12rem;display:grid;place-items:center;border:1px dashed var(--color-rule);color:var(--color-muted)}}figcaption{{color:var(--color-muted);font-size:.9rem;margin-top:.55rem}}.site-footer{{width:min(var(--article-width),calc(100% - 48px));margin:0 auto 2rem;color:var(--color-muted);font:.8rem/1.7 var(--font-sans);border-top:1px solid var(--color-rule);padding-top:1rem;display:flex;justify-content:space-between;gap:1rem}}
@media(max-width:860px){{.page-shell.has-rail{{display:block}}.research-rail{{position:static;border-right:0;border-bottom:1px solid var(--color-rule);padding:0 0 1.5rem;margin-bottom:2rem}}}}@media(max-width:700px){{.hero-inner,.toc-inner,.page-shell{{width:min(100% - 32px,var(--content-width))}}.speaker-group{{grid-template-columns:1fr;gap:.45rem}}.edit-toolbar{{top:0;border-radius:0;justify-content:flex-start;overflow-x:auto}}.formula-wrap,.vs-grid{{grid-template-columns:1fr}}.site-footer{{flex-direction:column}}}}@media print{{.toc,.research-rail,.skip-link{{display:none!important}}body{{background:white;color:black}}body::before,.hero::before,.hero::after{{display:none}}.hero{{background:white;color:black;border-bottom:1px solid #999}}.page-shell{{width:100%}}article{{width:100%}}}}@media(prefers-reduced-motion:reduce){{*,*::before,*::after{{animation-duration:.001ms!important;animation-iteration-count:1!important;transition-duration:.001ms!important;scroll-behavior:auto!important}}}}
"""

def profile_css(slug: str) -> str:
    """Profile-specific component grammar: structural personality beyond color tokens."""
    return '''
/* Profile grammar layer: profiles must differ by structure, density, border, component rhythm, and material language, not hue alone. */
.profile-label{display:inline-flex;align-items:center;gap:.45rem;font:700 .68rem/1 var(--font-sans);letter-spacing:.14em;text-transform:uppercase;margin-bottom:.85rem;color:color-mix(in srgb,currentColor,transparent 16%)}
body[data-profile="editorial-warm"] .hero-inner::before{content:'Editorial System  ·  Long-form';display:block;font:700 .68rem/1 var(--font-mono);letter-spacing:.18em;text-transform:uppercase;color:var(--color-accent);margin-bottom:.78rem}
body[data-profile="editorial-warm"] .formula-left,body[data-profile="editorial-warm"] .feature-block .formula-left{background-image:linear-gradient(to right,color-mix(in srgb,var(--formula-accent),transparent 86%) 1px,transparent 1px),linear-gradient(to bottom,color-mix(in srgb,var(--formula-accent),transparent 90%) 1px,transparent 1px);background-size:22px 22px;border-right:3px solid var(--color-accent)}
body[data-profile="editorial-warm"] .semantic-card{border-radius:2px 10px 10px 2px;border-left-width:4px;background:linear-gradient(90deg,color-mix(in srgb,var(--theorem-bg),white 28%),var(--theorem-bg))}
body[data-profile="editorial-warm"] .content-section h2::after{content:'';display:block;width:3.4rem;height:2px;background:var(--color-accent);margin-top:.62rem}

body[data-profile="designed-editorial"] .hero-inner::before{content:'Designed Editorial  ·  Visual Essay';display:block;font:700 .68rem/1 var(--font-mono);letter-spacing:.18em;text-transform:uppercase;color:var(--color-accent);margin-bottom:.78rem}
body[data-profile="designed-editorial"] .formula-wrap,body[data-profile="designed-editorial"] .feature-block{border-radius:6px;border-color:color-mix(in srgb,var(--formula-accent),transparent 22%);box-shadow:0 14px 30px color-mix(in srgb,var(--color-ink),transparent 92%)}
body[data-profile="designed-editorial"] .formula-left{background-image:radial-gradient(circle at 15% 20%,color-mix(in srgb,var(--formula-accent),transparent 78%),transparent 7rem),linear-gradient(to right,color-mix(in srgb,var(--formula-accent),transparent 88%) 1px,transparent 1px);background-size:auto,24px 24px}
body[data-profile="designed-editorial"] .semantic-card,body[data-profile="designed-editorial"] .insight-highlight{border-radius:4px 14px 14px 4px;border-left-width:5px}

body[data-profile="journal-classic"]{background-image:radial-gradient(circle at 15% 8%,rgba(94,57,28,.08),transparent 18rem),linear-gradient(90deg,rgba(80,48,20,.035) 1px,transparent 1px);background-size:auto,32px 32px}
body[data-profile="journal-classic"] .hero{background:linear-gradient(90deg,var(--color-accent-strong),#4a2a18);border-bottom:4px double var(--color-rule)}
body[data-profile="journal-classic"] .hero-inner::before{content:'Journal Classic  ·  Reference Edition';display:block;font:700 .72rem/1 var(--font-display);letter-spacing:.12em;color:color-mix(in srgb,var(--color-bg),transparent 8%);margin-bottom:.65rem}
body[data-profile="journal-classic"] .formula-wrap,body[data-profile="journal-classic"] .math-display{border:4px double color-mix(in srgb,var(--formula-accent),transparent 25%);border-radius:3px;box-shadow:inset 0 0 0 1px rgba(255,255,255,.12)}
body[data-profile="journal-classic"] .semantic-card{border:3px double var(--color-rule);border-left:3px double var(--proof-rule);border-radius:2px;background:var(--theorem-bg);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--color-rule),transparent 62%)}
body[data-profile="journal-classic"] details.proof{border-style:double;border-radius:2px;background:color-mix(in srgb,var(--color-surface),var(--theorem-bg) 45%)}
body[data-profile="journal-classic"] .card-label,body[data-profile="journal-classic"] details>summary{font-family:var(--font-display);letter-spacing:.06em;text-transform:none;font-size:.9rem;color:var(--color-accent)}

body[data-profile="problem-cards"]{font-family:var(--font-sans);line-height:1.64}
body[data-profile="problem-cards"] .hero{background:var(--color-surface);color:var(--color-ink);border-top:5px solid var(--color-accent);border-bottom:2px solid var(--color-accent)}
body[data-profile="problem-cards"] .hero-inner{padding:1rem 0 .9rem}
body[data-profile="problem-cards"] h1{font-family:var(--font-heading);font-size:clamp(1.55rem,3.2vw,2.45rem);letter-spacing:-.02em}
body[data-profile="problem-cards"] .content-section{padding:1.5rem 0;border-top:2px solid var(--color-rule)}
body[data-profile="problem-cards"] .semantic-card,body[data-profile="problem-cards"] details,body[data-profile="problem-cards"] .formula-wrap,body[data-profile="problem-cards"] .kp-card,body[data-profile="problem-cards"] .checklist-block{border:2px solid var(--color-rule);border-radius:3px;box-shadow:none}
body[data-profile="problem-cards"] .semantic-card.problem{display:grid;grid-template-columns:4.2rem 1fr;gap:0;padding:0;background:var(--color-surface)}
body[data-profile="problem-cards"] .semantic-card.problem .card-label{grid-row:1 / span 3;background:var(--color-accent);color:#fff;display:grid;place-items:center;writing-mode:vertical-rl;letter-spacing:.2em;margin:0}
body[data-profile="problem-cards"] .semantic-card.problem h3,body[data-profile="problem-cards"] .semantic-card.problem p{padding:.78rem 1rem;margin:0}
body[data-profile="problem-cards"] .formula-wrap{grid-template-columns:minmax(12rem,.32fr) 1fr;border-color:var(--color-accent)}
body[data-profile="problem-cards"] .formula-left{padding:1rem;background:var(--formula-bg)}
body[data-profile="problem-cards"] .formula-display{font-size:clamp(1.08rem,2.4vw,1.8rem)}

body[data-profile="course-companion"] .hero{background:var(--color-bg);color:var(--color-ink);border-bottom:1px solid var(--color-rule)}
body[data-profile="course-companion"] .hero-inner{padding:1.05rem 0 .9rem}
body[data-profile="course-companion"] .hero-inner::before{content:'Course Companion  ·  Lesson Notes';display:block;font:700 .72rem/1 var(--font-sans);letter-spacing:.14em;color:var(--color-accent);margin-bottom:.65rem}
body[data-profile="course-companion"] h1{font-family:var(--font-heading);font-size:clamp(1.65rem,3.4vw,2.65rem)}
body[data-profile="course-companion"] .content-section{padding:2.3rem 0;border-top:1px dashed var(--color-rule)}
body[data-profile="course-companion"] .pull-quote.semantic-teacher-quote{display:block;border:1px solid color-mix(in srgb,var(--color-accent),transparent 42%);border-radius:999px;background:linear-gradient(90deg,var(--highlight-bg),var(--color-surface));padding:.65rem 1.1rem;margin:1.25rem 0}
body[data-profile="course-companion"] .pull-quote.semantic-teacher-quote .pull-quote-bar{display:none}
body[data-profile="course-companion"] .pull-quote.semantic-teacher-quote .pull-quote-text{font-family:var(--font-heading);font-style:normal;font-size:1.02rem;line-height:1.65;margin:0;color:var(--color-accent-strong)}
body[data-profile="course-companion"] .semantic-concept-bridge{border-left:0;border:1px solid var(--color-rule);border-radius:10px;background:var(--theorem-bg)}
body[data-profile="course-companion"] .semantic-reflection-question{border-left:4px solid var(--color-accent);background:linear-gradient(90deg,var(--highlight-bg),var(--color-surface));border-radius:8px}
body[data-profile="course-companion"] .formula-left{background:linear-gradient(#0000 95%,color-mix(in srgb,var(--color-rule),transparent 55%) 96%),linear-gradient(90deg,#0000 95%,color-mix(in srgb,var(--color-rule),transparent 68%) 96%),var(--formula-bg);background-size:22px 22px;color:var(--formula-ink)}
body[data-profile="course-companion"] .formula-wrap{border-radius:10px;border-color:color-mix(in srgb,var(--color-accent),transparent 40%)}

body[data-profile="notebook-margins"]{background-image:linear-gradient(to bottom,transparent 31px,color-mix(in srgb,var(--color-rule),transparent 72%) 32px),linear-gradient(to right,transparent 66px,color-mix(in srgb,#b8504b,transparent 70%) 67px,transparent 68px);background-size:100% 32px,100% 100%}
body[data-profile="notebook-margins"] .hero{background:var(--color-surface);color:var(--color-ink);border-bottom:2px solid var(--color-rule)}
body[data-profile="notebook-margins"] .hero-inner{padding:1.1rem 0 .85rem}
body[data-profile="notebook-margins"] article{border-left:2px solid color-mix(in srgb,#b8504b,transparent 55%);padding-left:clamp(1rem,3vw,2rem)}
body[data-profile="notebook-margins"] .formula-left{background:var(--formula-bg);border-right:0}
body[data-profile="notebook-margins"] .formula-wrap{border-radius:6px;border:1px solid var(--color-rule);box-shadow:0 10px 18px rgba(40,35,20,.08)}
body[data-profile="notebook-margins"] .insight-highlight,body[data-profile="notebook-margins"] .semantic-card{border:1px dashed var(--color-accent);border-left:3px solid var(--color-accent);border-radius:2px 8px 8px 2px;background:var(--theorem-bg)}
body[data-profile="notebook-margins"] .visual-demo{border-style:dashed;background:var(--color-surface)}

body[data-profile="research-minimal"] .hero{border-bottom:1px solid var(--color-rule)}
body[data-profile="research-minimal"] .hero-inner{padding:1.05rem 0 .85rem}
body[data-profile="research-minimal"] .profile-label{display:none}
body[data-profile="research-minimal"] h1{font-family:var(--font-heading);font-size:clamp(1.65rem,3.4vw,2.65rem);letter-spacing:-.015em}
body[data-profile="research-minimal"] .math-display,body[data-profile="research-minimal"] .formula-wrap{background:var(--formula-bg);color:var(--formula-ink);border:1px solid var(--color-rule);border-radius:2px;box-shadow:none}
body[data-profile="research-minimal"] .formula-left{background:transparent;color:var(--formula-ink);border-right:1px solid var(--color-rule)}
body[data-profile="research-minimal"] .semantic-card,body[data-profile="research-minimal"] details{background:transparent;border:0;border-left:3px solid var(--proof-rule);border-radius:0;padding:.85rem 0 .85rem 1rem;box-shadow:none}
body[data-profile="research-minimal"] .insight-highlight{background:var(--highlight-bg);border-left:3px solid var(--color-rule);border-radius:0;box-shadow:none}
body[data-profile="research-minimal"] .kp-card,body[data-profile="research-minimal"] .metric-card{border-radius:2px;box-shadow:none}

body[data-profile="research-atlas"] .hero{background:var(--color-surface);color:var(--color-ink);border-bottom:1px solid var(--color-rule)}
body[data-profile="research-atlas"] .research-rail{background:var(--color-surface);border:1px solid var(--color-rule);border-radius:4px;padding:1rem;box-shadow:none}
body[data-profile="research-atlas"] .research-rail h2::before{content:'Concept Index';display:block;font:.62rem/1 var(--font-mono);letter-spacing:.16em;text-transform:uppercase;color:var(--color-accent);margin-bottom:.35rem}
body[data-profile="research-atlas"] .formula-wrap,body[data-profile="research-atlas"] .math-display{background:var(--formula-bg);color:var(--formula-ink);border:1px solid var(--color-rule);border-radius:3px;box-shadow:none}
body[data-profile="research-atlas"] .formula-left{background:transparent;color:var(--formula-ink);border-right:1px solid var(--color-rule)}
body[data-profile="research-atlas"] .table-scroll,body[data-profile="research-atlas"] .key-points,body[data-profile="research-atlas"] .semantic-card{border-radius:3px}
body[data-profile="research-atlas"] .content-section{border-top:1px solid var(--color-rule);background-image:linear-gradient(to right,color-mix(in srgb,var(--color-rule),transparent 82%) 1px,transparent 1px);background-size:56px 56px;background-position:-1px 0}

body[data-profile="blackboard-studio"]{background:radial-gradient(circle at 20% 10%,rgba(255,255,255,.04),transparent 14rem),linear-gradient(90deg,rgba(255,255,255,.025) 1px,transparent 1px),var(--color-bg);background-size:auto,54px 54px;color:var(--color-ink)}
body[data-profile="blackboard-studio"] .hero{background:transparent;color:var(--color-ink);border-bottom:2px solid color-mix(in srgb,var(--color-rule),transparent 18%)}
body[data-profile="blackboard-studio"] .hero-inner::before{content:'Classroom Board  ·  chalk notes';display:block;font:700 .76rem/1 var(--font-sans);letter-spacing:.12em;color:var(--color-accent);margin-bottom:.65rem}
body[data-profile="blackboard-studio"] .toc{background:color-mix(in srgb,var(--color-bg),black 8%)}
body[data-profile="blackboard-studio"] .toc a{color:var(--color-ink)}
body[data-profile="blackboard-studio"] .math-display,body[data-profile="blackboard-studio"] .formula-wrap,body[data-profile="blackboard-studio"] .semantic-card,body[data-profile="blackboard-studio"] details,body[data-profile="blackboard-studio"] .insight-highlight{background:var(--surface-color,var(--color-surface));color:var(--color-ink);border:1px solid color-mix(in srgb,var(--color-ink),transparent 60%);border-radius:4px;box-shadow:0 0 0 1px rgba(255,255,255,.04),inset 0 0 28px rgba(0,0,0,.08)}
body[data-profile="blackboard-studio"] .formula-left{background:var(--formula-bg);color:var(--formula-ink);border-right:1px solid color-mix(in srgb,var(--color-ink),transparent 72%)}
body[data-profile="blackboard-studio"] .card-label,body[data-profile="blackboard-studio"] details>summary{color:var(--color-accent)}
body[data-profile="blackboard-studio"] .pull-quote-text{color:var(--formula-ink);text-shadow:0 0 1px rgba(255,255,255,.2)}
body[data-profile="blackboard-studio"] .visual-demo svg line,body[data-profile="blackboard-studio"] .visual-demo svg path{stroke-linecap:round;stroke-linejoin:round}


body[data-profile="transcript-companion"] .hero{background:linear-gradient(135deg,var(--color-accent-strong),color-mix(in srgb,var(--color-accent-strong),var(--color-accent) 16%));color:var(--color-bg)}
body[data-profile="transcript-companion"] .hero-inner::before{content:'';display:none}
body[data-profile="transcript-companion"] .toc-inner{padding:.75rem 0}
body[data-profile="transcript-companion"] .content-section{border-top:1px solid color-mix(in srgb,var(--color-rule),transparent 15%)}
body[data-profile="transcript-companion"] .key-points,.course-map{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:.8rem}
body[data-profile="transcript-companion"] details{border-radius:14px;border-left:1px solid var(--color-rule)}
body[data-profile="transcript-companion"] .semantic-card,body[data-profile="transcript-companion"] .insight-highlight{border-radius:14px;border-left:5px solid var(--color-accent);background:linear-gradient(90deg,color-mix(in srgb,var(--highlight-bg),white 20%),var(--color-surface))}

body[data-profile="broadsheet-dense"]{background-image:linear-gradient(90deg,color-mix(in srgb,var(--color-rule),transparent 86%) 1px,transparent 1px);background-size:32px 32px}
body[data-profile="broadsheet-dense"] .hero{background:var(--color-surface);color:var(--color-ink);border-top:6px solid var(--color-rule);border-bottom:3px solid var(--color-rule)}
body[data-profile="broadsheet-dense"] .hero-inner{padding:1rem 0}body[data-profile="broadsheet-dense"] h1{letter-spacing:-.02em}
body[data-profile="broadsheet-dense"] .content-section{padding:1.5rem 0;border-top:3px double var(--color-rule)}
body[data-profile="broadsheet-dense"] .formula-wrap,body[data-profile="broadsheet-dense"] .math-display{border:2px solid var(--color-rule);border-radius:0;box-shadow:none}
body[data-profile="broadsheet-dense"] .formula-left{background:var(--formula-bg);color:var(--formula-ink);padding:1rem}
body[data-profile="broadsheet-dense"] .semantic-card,body[data-profile="broadsheet-dense"] .kp-card,body[data-profile="broadsheet-dense"] details,body[data-profile="broadsheet-dense"] .metric-card{border:2px solid var(--color-rule);border-radius:0;background:var(--color-surface);box-shadow:none}
body[data-profile="broadsheet-dense"] .key-points{grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.55rem}
body[data-profile="broadsheet-dense"] table th,body[data-profile="broadsheet-dense"] table td{border-color:var(--color-rule);padding:.42rem .55rem}
'''

def render_sections(sections: List[Dict[str,Any]], lang: str, lab: Dict[str,str]) -> Tuple[str,List[Tuple[str,str]]]:
    parts=[]; toc=[]; used=set()
    for i,sec in enumerate(sections,1):
        title=sec.get('title') or (f'第 {i} 部分' if is_zh(lang) else f'Part {i}'); sid=slugify(str(title), f'section-{i}'); base=sid; n=2
        while sid in used: sid=f'{base}-{n}'; n+=1
        used.add(sid); toc.append((sid,str(title)))
        rendered=[]
        for b in sec.get('blocks',[]) or []:
            if isinstance(b,dict):
                rendered.append(render_block(b,lab))
        body='\n'.join(rendered)
        sec_attrs=[]
        sec_id=str(sec.get('id') or sec.get('source_id') or sec.get('source_ref') or '').strip()
        if sec_id:
            sec_attrs.append(f'data-source-id="{esc(sec_id)}"')
        sec_attrs.append('data-block-type="section"')
        attr_text=' ' + ' '.join(sec_attrs) if sec_attrs else ''
        parts.append(f'<section class="content-section" id="{esc(sid)}"{attr_text}><div class="section-label"><span class="section-number">{i:02d}</span><span class="section-line"></span></div><h2>{inline(title)}</h2>{body}</section>')
    return '\n'.join(parts), toc

def toc_html(toc: List[Tuple[str,str]], lab: Dict[str,str]) -> str:
    items=''.join(f'<li><a href="#{esc(sid)}" data-index="{i}">{inline(title)}</a></li>' for i,(sid,title) in enumerate(toc,1))
    return f'<nav class="toc toc-horizontal" aria-label="{inline(lab["toc"])}"><div class="toc-inner"><h2>{inline(lab["toc"])}</h2><ol>{items}</ol></div></nav>'
def research_rail(toc: List[Tuple[str,str]], manifest: Dict[str,Any], lab: Dict[str,str]) -> str:
    items=''.join(f'<li><a href="#{esc(sid)}">{inline(title)}</a></li>' for sid,title in toc)
    meta=[]
    if manifest.get('subtitle'): meta.append(f'<div><strong>Abstract</strong><p>{inline(manifest["subtitle"])}</p></div>')
    if manifest.get('keywords'): meta.append(f'<div><strong>Keywords</strong><p>{inline("; ".join(map(str,manifest["keywords"])))}</p></div>')
    if manifest.get('source_note'): meta.append(f'<div><strong>{inline(lab["source"])}</strong><p>{inline(manifest["source_note"])}</p></div>')
    return f'<aside class="research-rail"><h2>{inline(lab["toc"])}</h2><ol>{items}</ol><div class="research-meta">{"".join(meta)}</div></aside>'

def uses_math_extension(manifest: Dict[str,Any]) -> bool:
    exts = {str(x).lower() for x in (manifest.get('extensions') or [])}
    if 'math' in exts:
        return True
    def walk(v: Any) -> bool:
        if isinstance(v, dict):
            t=str(v.get('type','')).lower().strip()
            if t in MATH_BLOCKS:
                return True
            return any(walk(v.get(k)) for k in ('sections','blocks','items'))
        if isinstance(v, list):
            return any(walk(x) for x in v)
        return False
    return walk(manifest.get('sections', []))

def build(manifest: Dict[str,Any], profile: Dict[str,Any], editable: bool=False) -> str:
    title=manifest.get('title') or 'Semantic Note'; subtitle=manifest.get('subtitle') or ''; lang=manifest.get('language') or manifest.get('lang') or 'en'; lab=labels(lang)
    source_type=str(manifest.get('source_type') or 'article'); allow=bool(manifest.get('allow_summary', source_type in SUMMARIZABLE_TYPES)); policy='summarizable' if allow and source_type in SUMMARIZABLE_TYPES else 'preserve-original'
    sections=manifest.get('sections') or [{'title':'Part 1','blocks':[{'type':'paragraph','text':manifest.get('body','')}]}]
    body,toc=render_sections(sections,lang,lab); rail=profile.get('layout',{}).get('sidebar')=='research-rail'
    shell='page-shell has-rail' if rail else 'page-shell'; source_note=manifest.get('source_note') or ''
    math_on=uses_math_extension(manifest)
    declared_exts=list(dict.fromkeys([str(x).lower() for x in (manifest.get('extensions') or [])] + (['math'] if math_on else [])))
    ext_attr=' '.join(declared_exts) if declared_exts else 'core'
    mathjax=''
    if math_on:
        mathjax="""<script>window.MathJax={tex:{inlineMath:[['$','$'],['\\(','\\)']],displayMath:[['\\[','\\]'],['$$','$$']],processEscapes:true,tags:'ams'},svg:{fontCache:'global'}};</script><script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js"></script>"""
    today=dt.date.today().isoformat()
    features=manifest.get('features') or {}
    editable = bool(editable or features.get('editable'))
    edit_toolbar = '<div class="edit-toolbar" role="toolbar" aria-label="Edit controls"><button type="button" data-edit-save>Save locally</button><button type="button" data-edit-reset>Reset</button><button type="button" data-edit-export>Export HTML</button></div>' if editable else ''
    edit_script = '''<script>(function(){const key='semantic-html-edit:'+location.pathname;const article=document.querySelector('article[contenteditable=\"true\"]');if(!article)return;const original=article.innerHTML;const saved=localStorage.getItem(key);if(saved)article.innerHTML=saved;let t;article.addEventListener('input',()=>{clearTimeout(t);t=setTimeout(()=>localStorage.setItem(key,article.innerHTML),250)});document.querySelector('[data-edit-save]')?.addEventListener('click',()=>localStorage.setItem(key,article.innerHTML));document.querySelector('[data-edit-reset]')?.addEventListener('click',()=>{if(confirm('Reset local edits?')){localStorage.removeItem(key);article.innerHTML=original}});document.querySelector('[data-edit-export]')?.addEventListener('click',()=>{const clone=document.documentElement.cloneNode(true);clone.querySelectorAll('.edit-toolbar,script[data-edit-script]').forEach(n=>n.remove());clone.querySelectorAll('[contenteditable]').forEach(n=>n.removeAttribute('contenteditable'));const blob=new Blob(['<!doctype html>\n'+clone.outerHTML],{type:'text/html'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=(document.title||'semantic-html')+'-edited.html';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})})();</script>''' if editable else ''
    return f"""<!doctype html>
<html lang="{esc(lang)}" data-profile="{esc(profile_id(profile))}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{inline(title)}</title>
{mathjax}
<style>{css(profile)}
{profile_css(profile_id(profile))}</style></head>
<body data-content-policy="{esc(policy)}" data-source-type="{esc(source_type)}" data-profile="{esc(profile_id(profile))}" data-extensions="{esc(ext_attr)}" data-editable="{str(editable).lower()}"><a class="skip-link" href="#content">{inline(lab['skip'])}</a>
<header class="hero"><div class="hero-inner"><div class="profile-label">{inline(profile.get('name',''))}</div><h1>{inline(title)}</h1>{f'<p class="subtitle">{inline(subtitle)}</p>' if subtitle else ''}{f'<p class="source-note">{inline(source_note)}</p>' if source_note else ''}</div></header>
{toc_html(toc,lab)}{edit_toolbar}<div class="{shell}">{research_rail(toc,manifest,lab) if rail else ''}<main id="content"><article{(' contenteditable="true" spellcheck="false"' if editable else '')}>{body}</article></main></div><footer class="site-footer"><span>© {today[:4]}</span><span>{inline(lab['updated'])}: {today}</span></footer>{edit_script}</body></html>"""

def main():
    ap=argparse.ArgumentParser(description='Generate standalone semantic HTML from a manifest.'); ap.add_argument('manifest',type=Path); ap.add_argument('output',type=Path); ap.add_argument('--profile'); ap.add_argument('--editable', action='store_true', help='Add opt-in browser editing toolbar and local export')
    args=ap.parse_args(); manifest=json.loads(args.manifest.read_text(encoding='utf-8')); profile=resolve_profile(args.profile, manifest)
    args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(build(manifest,profile, editable=args.editable),encoding='utf-8'); print(f"wrote {args.output} using profile {profile_id(profile)}")
if __name__=='__main__': main()
