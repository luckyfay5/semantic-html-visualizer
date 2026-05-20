#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.tags={}; self.h1=0; self.lang=False; self.title=''; self.policy=''; self.profile=''; self.source=''; self.extensions=''; self.classes=[]; self.h2=[]; self._t=False; self._h2=False; self.body_attrs={}
    def handle_starttag(self,tag,attrs):
        self.tags[tag]=self.tags.get(tag,0)+1; d=dict(attrs)
        if tag=='html' and d.get('lang'): self.lang=True
        if tag=='body':
            self.body_attrs=d; self.policy=d.get('data-content-policy',''); self.profile=d.get('data-profile',''); self.source=d.get('data-source-type',''); self.extensions=d.get('data-extensions','')
        if tag=='title': self._t=True
        if tag=='h1': self.h1+=1
        if tag=='h2': self._h2=True
        if d.get('class'): self.classes+=d['class'].split()
    def handle_endtag(self,tag):
        if tag=='title': self._t=False
        if tag=='h2': self._h2=False
    def handle_data(self,data):
        if self._t: self.title+=data.strip()
        if self._h2 and data.strip(): self.h2.append(data.strip())

def has(p,c): return c in p.classes

def count_unescaped(text, token):
    n=0; start=0
    while True:
        i=text.find(token,start)
        if i<0: return n
        bs=0; j=i-1
        while j>=0 and text[j]=='\\': bs+=1; j-=1
        if bs%2==0: n+=1
        start=i+len(token)

def validate(path:Path):
    s=path.read_text(encoding='utf-8'); p=P(); p.feed(s); errors=[]; warnings=[]
    compact=s.replace(' ','')
    if '<!doctype html>' not in s[:160].lower(): errors.append('missing <!doctype html>')
    if not p.lang: errors.append('missing html lang')
    if not p.title: errors.append('missing title')
    if p.tags.get('main',0)<1: errors.append('missing main')
    if p.h1!=1: warnings.append(f'expected one h1; found {p.h1}')
    if 'viewport' not in s: errors.append('missing viewport')
    if p.policy not in {'preserve-original','summarizable'}: errors.append('missing/invalid content policy')
    if not p.profile: warnings.append('missing data-profile')
    if not p.extensions: warnings.append('missing data-extensions')
    math_needed = ('math' in p.extensions.split()) or any(c in p.classes for c in ['math-display','formula-wrap','math-card','proof','solution','hint','math-demo'])
    if math_needed and ('MathJax' not in s or 'tex-svg.js' not in s): errors.append('math extension content missing MathJax v3')
    if not math_needed and 'tex-svg.js' in s: warnings.append('MathJax loaded on non-math page')
    if 'toc-horizontal' not in s: warnings.append('missing horizontal toc')
    if 'page-shell' not in s or 'article' not in s: warnings.append('missing page/article shell')
    if 'skip-link' not in s: warnings.append('missing skip link')
    if 'prefers-reduced-motion' not in s: warnings.append('missing reduced-motion css')
    if '@media print' not in s: warnings.append('missing print css')
    if 'Profile grammar layer' not in s: warnings.append('profile-specific grammar layer not detected')
    if 'overflow-x:auto' not in compact and 'overflow-x: auto' not in s: warnings.append('no overflow containment detected')
    for var in ['--color-bg','--color-surface','--font-body','--formula-bg','--highlight-bg']:
        if var not in s: warnings.append(f'missing token variable {var}')
    for bad in ['-clamp(', '-min(', '-max(']:
        if bad in s: errors.append(f'invalid CSS function usage {bad}; use calc(-1 * clamp(...)) style instead')
    if '--navy' in s: warnings.append('legacy --navy token detected')
    if re.search(r'font-family\s*:\s*serif\s*[;}]',s): warnings.append('generic font-family: serif primary style detected')
    if any(re.fullmatch(r'Section\s+\d+',h,re.I) for h in p.h2): errors.append('generic section headings')
    feats=['feature-block','formula-wrap','vs-grid','insight-highlight','pull-quote','key-points','chain','visual-demo','math-demo','semantic-card','math-card','proof','solution','hint','code-block','table-scroll','semantic-figure','checklist-block','metric-grid','metric-card']
    feature_count=sum(1 for c in feats if has(p,c)); p_count=len(re.findall(r'<p[\s>]',s)); sec_count=len(re.findall(r'class="content-section',s)); card_count=len(re.findall(r'class="[^"\n]*(?:semantic-card|math-card)',s))
    if p_count>=8 and feature_count<2: warnings.append('long document has too few source-grounded visual components')
    if sec_count>=3 and card_count>=sec_count and p.profile in {'editorial-warm','designed-editorial','research-minimal','course-companion'}: warnings.append('possible routine card overuse')
    if has(p,'formula-wrap') and '<div class="formula-display"' in s and '\\[' not in s: errors.append('formula-wrap lacks MathJax display delimiters')
    if p.profile=='designed-editorial' and '<aside class="research-rail"' in s: errors.append('designed-editorial must not use left rail')
    if p.profile=='designed-editorial' and 'data-index' not in s: warnings.append('designed-editorial numbered horizontal TOC not detected')
    if p.profile=='research-minimal' and 'research-rail' not in s: warnings.append('research-minimal should usually use research rail')
    if p.policy=='preserve-original' and re.search(r'>\s*(Key Takeaways|Executive Summary|Summary)\s*<',s): warnings.append('summary-like label in preserve-original page')
    if count_unescaped(s,'$')%2: warnings.append('odd dollar signs')
    if count_unescaped(s,'\\[')!=count_unescaped(s,'\\]'): warnings.append('unbalanced display math delimiters')
    if re.search(r'contenteditable\s*=\s*["\']?true', s, re.I) and 'data-editable="true"' not in s and "data-editable='true'" not in s: errors.append('contenteditable UI requires explicit data-editable=true opt-in')
    if re.search(r'(save as pdf|保存 pdf|转 pdf|export-pdf|pdf-button)', s, re.I): warnings.append('PDF/export button UI detected; keep disabled unless explicitly requested')
    if re.search(r'(deploy|publish to|netlify|vercel|github pages)', s, re.I): warnings.append('deployment UI/workflow text detected; keep out of default output')
    if p.source in {'meeting-notes','meeting','transcript','asr','voice-transcript','recording'} and 'speaker-stream' not in s and len(re.findall(r'<p>', s)) > 30:
        warnings.append('long transcript-like output without speaker-stream; consider layered transcript companion design')
    if 'Voice Transcript Organized' in s or '把长语音转文字整理成' in s or 'reading path' in s.lower():
        errors.append('final HTML exposes internal transcript design scaffolding')
    if 'data-generated-visual="true"' in s and 'data-visual-contract' not in s:
        warnings.append('generated visual detected without data-visual-contract')
    return {'path':str(path),'bytes':path.stat().st_size,'h1_count':p.h1,'feature_count':feature_count,'horizontal_toc':'toc-horizontal' in s,'profile':p.profile,'content_policy':p.policy,'source_type':p.source,'extensions':p.extensions,'mathjax':'MathJax' in s,'errors':errors,'warnings':warnings,'ok':not errors}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('html',type=Path); a=ap.parse_args(); r=validate(a.html); print(json.dumps(r,ensure_ascii=False,indent=2)); sys.exit(0 if r['ok'] else 1)
if __name__=='__main__': main()
