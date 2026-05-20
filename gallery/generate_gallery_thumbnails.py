#!/usr/bin/env python3
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json, math, textwrap

ROOT = Path(__file__).resolve().parents[1]
GALLERY = ROOT / 'gallery'
OUT = GALLERY / 'images'
OUT.mkdir(parents=True, exist_ok=True)
PROFILE_INDEX = ROOT / 'skills' / 'semantic-html-visualizer' / 'references' / 'profile-index.json'
profiles = {p['slug']: p for p in json.loads(PROFILE_INDEX.read_text(encoding='utf-8'))['profiles']}
FONT_REG = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FONT_BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'

def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

def rgb(hex_color):
    hex_color = hex_color.strip().lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def mix(c1, c2, a):
    r1,g1,b1 = c1; r2,g2,b2 = c2
    return (int(r1*(1-a)+r2*a), int(g1*(1-a)+g2*a), int(b1*(1-a)+b2*a))

def draw_rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def text_wrapped(draw, xy, text, fnt, fill, width_chars, line_gap=6):
    x,y = xy
    lines=[]
    for para in str(text).split('\n'):
        if not para:
            lines.append('')
        else:
            lines.extend(textwrap.wrap(para, width=width_chars, break_long_words=False, replace_whitespace=False) or [''])
    for line in lines:
        draw.text((x,y), line, font=fnt, fill=fill)
        y += fnt.size + line_gap
    return y

samples = {
    'editorial-warm': ('清晨散步，让一天更有节奏', '温暖出版物 / 长文阅读 / 默认主题', ['短 masthead', 'pull quote', 'feature box']),
    'designed-editorial': ('雨天城市漫步的观察手记', '视觉 essay / 图文并重 / 记忆点', ['graphic panel', 'quote block', 'visual rhythm']),
    'research-minimal': ('家用咖啡豆风味比较笔记', '学术极简 / 近单色 / 细线', ['thin rules', 'comparison table', 'evidence note']),
    'journal-classic': ('家庭阅读计划：如何长期坚持', '古典期刊 / 书卷感 / 双线框', ['double rule', 'bookish note', 'editorial quote']),
    'notebook-margins': ('英语单词记忆法复习笔记', '笔记本 / 页边线 / 批注', ['margin notes', 'checklist', 'paper lines']),
    'problem-cards': ('旅行打包清单：三天两夜轻装版', '任务卡片 / 高密度 / 步骤清晰', ['hard border', 'checklists', 'compact cards']),
    'blackboard-studio': ('厨房基础课：认识常见刀工', '黑板课堂 / 粉笔语法 / 教学氛围', ['chalk box', 'teacher prompt', 'sketch']),
    'research-atlas': ('日本关西五日旅行路线图谱', '图谱参考 / 索引 / 知识地图', ['index rail', 'route table', 'reference sidebar']),
    'broadsheet-dense': ('家庭月度预算与支出复盘', '高密度报表 / ledger / 新闻纸', ['metrics', 'dense table', 'newspaper rules']),
    'course-companion': ('新手摄影入门：光圈、快门与 ISO', '伴学讲义 / 老师引导 / 反思', ['teacher quote', 'concept bridge', 'reflection']),
    'transcript-companion': ('产品评审会：从反馈到路线', '会议整理 / 主线地图 / 多人发言', ['speaker rails', 'action items', 'folded notes'])
}

def draw_preview(slug):
    p = profiles[slug]
    pal = p['palette']
    bg = rgb(pal.get('bg', '#f6f1e8'))
    surface = rgb(pal.get('surface', '#ffffff'))
    alt = rgb(pal.get('surface_alt', '#eee8dc'))
    ink = rgb(pal.get('ink', '#171717'))
    muted = rgb(pal.get('muted', '#6b6258'))
    rule = rgb(pal.get('rule', '#d0c5b3'))
    accent = rgb(pal.get('accent', '#b56b44'))
    strong = rgb(pal.get('accent_strong', '#1e344f'))
    soft = rgb(pal.get('accent_soft', '#efe4d7'))
    formula_bg = rgb(pal.get('formula_bg', pal.get('accent_strong', '#18283c')))
    formula_ink = rgb(pal.get('formula_ink', '#f8f4e8'))
    theorem_bg = rgb(pal.get('theorem_bg', pal.get('highlight_bg', '#fff6e8')))
    W,H=1000,620
    im=Image.new('RGB',(W,H),bg)
    d=ImageDraw.Draw(im)
    # Background personality
    if slug=='blackboard-studio':
        for y in range(0,H,5):
            d.line((0,y,W,y),fill=mix(bg,(255,255,255),0.025),width=1)
    if slug in {'notebook-margins'}:
        for y in range(104,H,30): d.line((58,y,W-40,y),fill=mix(rule,(255,255,255),0.25),width=1)
        d.line((92,80,92,H-40),fill=mix(accent,(255,255,255),0.35),width=3)
        for y in range(112,H,72): d.ellipse((38,y,52,y+14),outline=rule,width=2)
    if slug in {'research-minimal','research-atlas'}:
        for x in range(40,W,80): d.line((x,0,x,H),fill=mix(rule,bg,0.62),width=1)
        for y in range(80,H,80): d.line((0,y,W,y),fill=mix(rule,bg,0.72),width=1)
    # Page card
    card=(54,54,W-54,H-44)
    radius = 26 if slug not in {'problem-cards','journal-classic','broadsheet-dense','research-minimal'} else (8 if slug!='journal-classic' else 3)
    fill = surface if slug!='blackboard-studio' else rgb(pal['surface'])
    outline = rule
    draw_rounded(d, card, radius, fill, outline, 2)
    title, desc, tags = samples[slug]
    # Header treatment
    x0,y0,x1,y1=card
    if slug=='journal-classic':
        d.rectangle((x0+18,y0+18,x1-18,y0+92),outline=rule,width=2)
        d.line((x0+18,y0+96,x1-18,y0+96),fill=rule,width=2)
    elif slug=='problem-cards':
        d.rectangle((x0,y0,x1,y0+72),fill=soft,outline=accent,width=3)
    elif slug=='blackboard-studio':
        d.line((x0+26,y0+82,x1-26,y0+82),fill=accent,width=3)
    elif slug=='broadsheet-dense':
        d.line((x0+24,y0+88,x1-24,y0+88),fill=ink,width=3)
        d.line((x0+24,y0+96,x1-24,y0+96),fill=rule,width=1)
    else:
        d.rectangle((x0,y0,x1,y0+80),fill=strong if slug in {'editorial-warm','designed-editorial'} else surface)
    head_color = bg if slug in {'editorial-warm','designed-editorial'} else ink
    if slug=='blackboard-studio': head_color = formula_ink
    d.text((x0+30,y0+22),slug,font=font(21,True),fill=head_color)
    d.text((x1-260,y0+26),desc,font=font(18),fill=head_color if slug in {'editorial-warm','designed-editorial','blackboard-studio'} else muted)
    # title
    title_y = y0+112 if slug not in {'problem-cards'} else y0+96
    d.text((x0+30,title_y),title,font=font(32,True),fill=ink if slug!='blackboard-studio' else formula_ink)
    d.line((x0+30,title_y+52,x0+190,title_y+52),fill=accent,width=4)
    # left content
    body_y=title_y+78
    para='这是一段源内容保真的日常文章片段。页面通过语义组件组织内容，而不是把所有段落堆成相同卡片。'
    if slug=='research-minimal': para='本页记录样本、参数与观察结果。版式依赖留白、细线、表格与证据层级，而不是装饰。'
    if slug=='research-atlas': para='本页把路线、节点、表格与参考资料组织成地图册式的信息系统。'
    if slug=='problem-cards': para='每个任务都有清晰边界，可快速扫描、勾选和执行。'
    if slug=='blackboard-studio': para='老师在黑板上拆解步骤：先讲概念，再给提示，最后留下练习问题。'
    if slug=='broadsheet-dense': para='高密度报表用指标、表格和复盘摘要承载大量信息。'
    text_wrapped(d,(x0+30,body_y),para,font(20),formula_ink if slug=='blackboard-studio' else ink,36)
    # feature blocks by profile
    fy=body_y+98
    if slug in {'broadsheet-dense','research-minimal','research-atlas'}:
        # table grid
        tb=(x0+30,fy,x1-300,fy+156)
        d.rectangle(tb,fill=alt,outline=rule,width=2)
        for i in range(1,4): d.line((tb[0],tb[1]+i*39,tb[2],tb[1]+i*39),fill=rule,width=1)
        for i in range(1,4): d.line((tb[0]+i*(tb[2]-tb[0])//4,tb[1],tb[0]+i*(tb[2]-tb[0])//4,tb[3]),fill=rule,width=1)
        d.text((tb[0]+16,tb[1]+12),'项目',font=font(17,True),fill=ink)
        d.text((tb[0]+160,tb[1]+12),'观察',font=font(17,True),fill=ink)
        d.text((tb[0]+310,tb[1]+12),'结论',font=font(17,True),fill=ink)
        # side index/metric
        side=(x1-270,fy,x1-30,fy+156)
        d.rectangle(side,fill=surface,outline=accent,width=2)
        d.text((side[0]+16,side[1]+16),'结构索引',font=font(20,True),fill=accent)
        for i,t in enumerate(['01 概览','02 对比','03 结论'],0): d.text((side[0]+18,side[1]+52+i*30),t,font=font(17),fill=muted)
    elif slug=='blackboard-studio':
        fb=(x0+30,fy,x1-330,fy+142)
        d.rounded_rectangle(fb,radius=10,outline=accent,width=3,fill=mix(fill,(0,0,0),0.08))
        d.text((fb[0]+22,fb[1]+20),'板书步骤',font=font(24,True),fill=accent)
        for i,t in enumerate(['① 观察形状','② 保护手指','③ 稳定节奏'],0): d.text((fb[0]+24,fb[1]+60+i*28),t,font=font(20),fill=formula_ink)
        d.arc((x1-280,fy+20,x1-90,fy+140),20,340,fill=accent,width=4)
    elif slug=='notebook-margins':
        fb=(x0+132,fy,x1-280,fy+128)
        d.rounded_rectangle(fb,radius=8,fill=formula_bg,outline=accent,width=2)
        d.text((fb[0]+20,fb[1]+24),'今日复习清单',font=font(23,True),fill=formula_ink)
        for i,t in enumerate(['□ 复习旧词','□ 写例句','□ 对比易混词'],0): d.text((fb[0]+24,fb[1]+66+i*27),t,font=font(19),fill=formula_ink)
        d.text((x1-240,fy+10),'旁注：\n例句比释义\n更容易记住',font=font(18),fill=accent)
    elif slug=='course-companion':
        q=(x0+30,fy,x1-30,fy+70)
        d.rounded_rectangle(q,radius=18,fill=soft,outline=accent,width=2)
        d.text((q[0]+22,q[1]+18),'老师说：先理解概念，再通过练习培养直觉。',font=font(21,True),fill=ink)
        b=(x0+30,fy+92,x1-30,fy+174)
        d.rounded_rectangle(b,radius=16,fill=alt,outline=rule,width=1)
        d.text((b[0]+22,b[1]+18),'概念桥：输入 → 理解 → 练习 → 反思',font=font(22,True),fill=accent)
    elif slug=='problem-cards':
        for i,t in enumerate(['必带','衣物','电子设备'],0):
            bx=x0+30+i*280; by=fy; bw=250; bh=136
            d.rectangle((bx,by,bx+bw,by+bh),fill=surface,outline=accent,width=3)
            d.rectangle((bx,by,bx+bw,by+34),fill=soft,outline=accent,width=0)
            d.text((bx+14,by+8),t,font=font(18,True),fill=ink)
            for j,li in enumerate(['☑ 项目一','☐ 项目二','☐ 项目三'],0): d.text((bx+16,by+50+j*26),li,font=font(17),fill=muted)
    else:
        fb=(x0+30,fy,x1-310,fy+136)
        d.rounded_rectangle(fb,radius=18,fill=theorem_bg,outline=rule,width=2)
        d.text((fb[0]+22,fb[1]+18),'重点摘录',font=font(23,True),fill=accent)
        text_wrapped(d,(fb[0]+22,fb[1]+56),'结构化内容让页面既有阅读节奏，也保留来源语气。',font(19),ink,28)
        side=(x1-280,fy,x1-30,fy+136)
        d.rounded_rectangle(side,radius=18,fill=soft,outline=accent,width=2)
        for i,t in enumerate(tags,0): d.text((side[0]+20,side[1]+22+i*34),'• '+t,font=font(18,True),fill=strong)
    # footer chips
    chip_y=H-86
    for i,t in enumerate(tags):
        tw=d.textlength(t,font=font(16,True))
        cx=x0+30+i*210
        d.rounded_rectangle((cx,chip_y,cx+tw+30,chip_y+34),radius=17,fill=mix(accent,surface,0.76),outline=None)
        d.text((cx+15,chip_y+6),t,font=font(16,True),fill=ink if slug!='blackboard-studio' else formula_ink)
    out=OUT/f'{slug}.png'
    im.save(out, quality=92)
    return out

for slug in samples:
    print(draw_preview(slug))
