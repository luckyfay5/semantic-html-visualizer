#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any

COURSE_BLOCKS={'teacher-quote','life-example','concept-bridge','reflection-question','course-theme'}
MATH_BLOCKS={'equation','formula','formula-block','theorem','lemma','proof','problem','solution','hint','demo','visual-demo'}
FORMAL_BLOCKS={'definition','theorem','lemma','proposition','corollary','proof','remark','citation-note'}
PROBLEM_BLOCKS={'problem','exercise','hint','solution','checklist'}
VISUAL_BLOCKS={'image','figure','video','media','demo','visual-demo','compare','table'}
TRANSCRIPT_BLOCKS={'speaker-stream','speaker_stream','transcript','utterances'}
TRANSCRIPT_TYPES={'meeting-notes','meeting','transcript','asr','voice-transcript','recording','interview','webinar'}
REPORT_BLOCKS={'abstract','table','key-points','metric','citation-note','related-work'}

PROFILE_HINTS={
    'course-companion': COURSE_BLOCKS,
    'research-minimal': FORMAL_BLOCKS | REPORT_BLOCKS | {'equation','formula-block','code'},
    'journal-classic': FORMAL_BLOCKS | MATH_BLOCKS,
    'problem-cards': PROBLEM_BLOCKS,
    'designed-editorial': VISUAL_BLOCKS | {'source-image-feature'},
    'research-atlas': REPORT_BLOCKS | VISUAL_BLOCKS | {'citation-note','related-work'},
    'broadsheet-dense': MATH_BLOCKS | REPORT_BLOCKS | {'table','definition'},
    'blackboard-studio': {'teacher-quote','life-example','demo','visual-demo','concept-bridge'},
    'notebook-margins': {'example','exercise','hint','solution','key-points','concept-bridge','code'},
    'editorial-warm': {'paragraph','quote','highlight','callout','compare','key-points','formula-block'},
    'transcript-companion': TRANSCRIPT_BLOCKS | {'timeline','chain','key-points','checklist','compare','details'},
}
TEXT_HINTS={
    'course-companion':['course','newsletter','reflection','teacher','mentor','companion','learning','student','lesson','课程','讲义','老师','反思','学习'],
    'research-minimal':['research','paper','notation','proof','technical','survey','memo','研究','论文','证明','技术','综述'],
    'journal-classic':['theorem','lemma','proof','proposition','definition','textbook','定理','证明','命题','定义'],
    'problem-cards':['problem set','worksheet','contest','quiz','exercise','练习','题解','试题','竞赛'],
    'designed-editorial':['visual','feature','diagram','media','geometry','story','视觉','图形','几何','专题'],
    'research-atlas':['atlas','map','figure','citation','overview','literature','图谱','引用','概览','文献'],
    'broadsheet-dense':['dense','reference','formula sheet','matrix','compact','密集','参考','公式表','矩阵'],
    'blackboard-studio':['classroom','chalk','blackboard','lecture','课堂','黑板','板书','讲解'],
    'notebook-margins':['notebook','worked example','study guide','notes','笔记','例题','讲义','错题'],
    'editorial-warm':['essay','article','explainer','long-form','lecture recap','文章','科普','讲座回顾'],
    'transcript-companion':['meeting','transcript','asr','voice','recording','interview','workshop','webinar','speaker','utterance','会议','语音','转写','逐字稿','访谈','发言','多人','讲座'],
}

def norm(s: Any) -> str: return str(s or '').lower()
def profile_id(profile: dict[str, Any]) -> str:
    return str(profile.get('id') or profile.get('slug') or '')
def block_type(block: Any) -> str:
    return norm(block.get('type') or 'paragraph').strip() if isinstance(block, dict) else ''
def collect_text(value: Any, limit: int=24000) -> str:
    parts=[]
    def walk(v: Any):
        if len(' '.join(parts))>limit: return
        if isinstance(v, dict):
            for k,val in v.items():
                if k in {'text','body','title','subtitle','caption','quote','source_note','keywords','mood','occasion','profile_request','description','label','tone'}: walk(val)
                elif k in {'sections','blocks','items','bullets'}: walk(val)
        elif isinstance(v, list):
            for item in v: walk(item)
        elif isinstance(v,(str,int,float)): parts.append(str(v))
    walk(value); return norm(' '.join(parts))[:limit]
def manifest_features(manifest: dict[str,Any]) -> dict[str,Any]:
    blocks=[]
    def walk(v: Any):
        if isinstance(v, dict):
            t=block_type(v)
            if t: blocks.append(t)
            for key in ('sections','blocks','items'): walk(v.get(key))
        elif isinstance(v, list):
            for item in v: walk(item)
    walk(manifest.get('sections', []))
    text=collect_text(manifest)
    bset=set(blocks)
    return {'text':text,'blocks':blocks,'block_set':bset,'block_count':len(blocks),'math_count':sum(1 for b in blocks if b in MATH_BLOCKS),'formal_count':sum(1 for b in blocks if b in FORMAL_BLOCKS),'course_count':sum(1 for b in blocks if b in COURSE_BLOCKS),'problem_count':sum(1 for b in blocks if b in PROBLEM_BLOCKS),'visual_count':sum(1 for b in blocks if b in VISUAL_BLOCKS),'report_count':sum(1 for b in blocks if b in REPORT_BLOCKS),'transcript_count':sum(1 for b in blocks if b in TRANSCRIPT_BLOCKS),'source_type':norm(manifest.get('source_type') or 'article'),'requested_mood':norm(manifest.get('mood') or manifest.get('tone') or ''),'requested_occasion':norm(manifest.get('occasion') or '')}
def token_match_score(needles: list[str], haystack: str) -> tuple[float,list[str]]:
    hits=[]
    for raw in needles:
        n=norm(raw).strip()
        if n and n in haystack: hits.append(raw)
    return float(len(hits)), hits
def score_profile(profile: dict[str,Any], feat: dict[str,Any]) -> dict[str,Any]:
    pid=profile_id(profile); slug=profile.get('slug') or pid; text=feat['text']+' '+feat['requested_mood']+' '+feat['requested_occasion']+' '+feat['source_type']; score=0.0; why=[]; risk=[]
    for field,weight in [('occasion',2.7),('tone',1.8),('archetypes',2.2),('best_for',2.0),('mood',1.4),('signature_elements',0.8)]:
        val=profile.get(field,[]); vals=val if isinstance(val,list) else [val]
        _,hits=token_match_score(vals,text)
        if hits:
            score+=min(len(hits),3)*weight; why.append(f"matches {field}: "+', '.join(map(str,hits[:3])))
    matched=sorted(feat['block_set'] & PROFILE_HINTS.get(slug,set()))
    if matched:
        score+=min(len(matched),6)*2.3; why.append('matches block types: '+', '.join(matched[:6]))
    _,word_hits=token_match_score(TEXT_HINTS.get(slug,[]), text)
    if word_hits:
        score+=min(len(word_hits),4)*1.4; why.append('matches text hints: '+', '.join(word_hits[:4]))
    if slug=='course-companion' and feat['course_count']: score+=feat['course_count']*3.0; why.append('course/teacher/reflection blocks present')
    if slug=='transcript-companion' and (feat['source_type'] in TRANSCRIPT_TYPES or feat.get('transcript_count')):
        score+=9.0 + feat.get('transcript_count',0)*2.5; why.append('transcript/meeting source or speaker-stream blocks present')
    if slug in {'research-minimal','journal-classic'} and feat['formal_count']: score+=feat['formal_count']*2.0; why.append('formal structure present')
    if slug=='problem-cards' and feat['problem_count']: score+=feat['problem_count']*3.0; why.append('problem/hint/solution structure present')
    if slug=='designed-editorial' and feat['visual_count']: score+=feat['visual_count']*2.0; why.append('visual/media/compare components present')
    if slug=='broadsheet-dense' and (feat['math_count']>=4 or feat['block_count']>=24): score+=5.0; why.append('dense technical or formula structure')
    if slug=='research-atlas' and (feat['report_count'] or (feat['visual_count'] and feat['formal_count'])): score+=3.0; why.append('research/report structure plus visuals')
    if slug=='editorial-warm' and not why: score+=2.0; why.append('safe default for narrative long-form content')
    avoid=profile.get('avoid_for',[]) or []
    _,avoid_hits=token_match_score(avoid if isinstance(avoid,list) else [avoid],text)
    if avoid_hits: score-=len(avoid_hits)*2.5; risk.append('avoid_for matched: '+', '.join(map(str,avoid_hits[:3])))
    risk.extend((profile.get('risk_notes') or [])[:2])
    if not why: why.append('general profile compatibility')
    return {'profile':pid,'slug':slug,'name':profile.get('name',pid),'score':round(max(0,min(1,score/30.0)),3),'raw_score':round(score,2),'why':why[:5],'risk':risk[:4],'signature_elements':(profile.get('signature_elements') or [])[:5],'preview_recipe':profile.get('preview_recipe',{})}
def recommend(manifest: dict[str,Any], index: dict[str,Any], top:int=3) -> dict[str,Any]:
    feat=manifest_features(manifest); candidates=[score_profile(p,feat) for p in index.get('profiles',[])]; candidates.sort(key=lambda c:(c['raw_score'],c['score']), reverse=True)
    return {'manifest_title':manifest.get('title',''),'source_type':manifest.get('source_type','article'),'signals':{'block_count':feat['block_count'],'math_count':feat['math_count'],'formal_count':feat['formal_count'],'course_count':feat['course_count'],'problem_count':feat['problem_count'],'visual_count':feat['visual_count'],'report_count':feat['report_count'],'transcript_count':feat['transcript_count'],'block_types':sorted(feat['block_set'])},'candidates':candidates[:top]}
def main():
    ap=argparse.ArgumentParser(description='Recommend visual profiles for a semantic HTML manifest.'); ap.add_argument('manifest',type=Path); ap.add_argument('profile_index',type=Path,nargs='?',default=Path(__file__).resolve().parents[1]/'references'/'profile-index.json'); ap.add_argument('--top',type=int,default=3); ap.add_argument('--text',action='store_true'); ap.add_argument('--emit-commands',action='store_true'); ap.add_argument('--preview-dir',default='previews')
    args=ap.parse_args(); manifest=json.loads(args.manifest.read_text(encoding='utf-8')); index=json.loads(args.profile_index.read_text(encoding='utf-8')); report=recommend(manifest,index,args.top)
    if args.emit_commands:
        for c in report['candidates']:
            slug=c['profile']; c['preview_command']=f"python scripts/scaffold_html.py {args.manifest} {args.preview_dir}/{slug}.html --profile {slug}"
    if args.text:
        print(f"Profile recommendations for: {report.get('manifest_title') or args.manifest.name}")
        for i,c in enumerate(report['candidates'],1):
            print(f"{i}. {c['profile']} score={c['score']}"); print('   why: '+'; '.join(c['why'][:3]));
            if c['risk']: print('   risk: '+'; '.join(c['risk'][:2]))
            if args.emit_commands: print('   '+c['preview_command'])
    else: print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
