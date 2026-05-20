#!/usr/bin/env python3
import json
from pathlib import Path
root = Path(__file__).resolve().parent
examples = root / 'examples'
examples.mkdir(parents=True, exist_ok=True)

def write(slug, title, subtitle, source_type, sections, keywords=None):
    m = {
        'title': title,
        'subtitle': subtitle,
        'language': 'zh-CN',
        'source_type': source_type,
        'profile': slug,
        'keywords': keywords or [],
        'sections': sections,
    }
    (examples / f'{slug}.manifest.json').write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding='utf-8')

write('editorial-warm', '清晨散步，让一天更有节奏', '一篇关于慢节奏生活、晨间习惯与自我恢复的温暖长文。', 'article', [
    {'title':'从一个安静的早晨开始','blocks':[{'type':'paragraph','text':'清晨的街道，城市还在慢慢醒来，空气格外安静。窗边的光慢慢变亮，水壶发出细小的声音，桌上的笔记本还没有被任何任务填满。'}, {'type':'quote','quote':'早起不是为了多做事，而是为了把时间交还给自己。','cite':'晨间手记'}, {'type':'highlight','title':'实践建议','text':'提前十五分钟上床，起床后先喝一杯温水，然后安排一件让自己期待的小事。'}]},
    {'title':'把节奏放慢','blocks':[{'type':'key-points','items':[{'title':'小目标','text':'不必立刻追求六点起床，先从提前十五分钟开始。'},{'title':'固定动作','text':'让喝水、开窗、写三行日记成为稳定触发器。'},{'title':'温柔复盘','text':'晚上只记录做到了什么，不把习惯变成新的压力。'}]}]}
])

write('designed-editorial', '雨天城市漫步的观察手记', '一篇视觉 essay：记录雨声、反光、街角与慢下来的城市节奏。', 'article', [
    {'title':'雨把城市重新描边','blocks':[{'type':'paragraph','text':'雨天的城市有一种被擦亮的质感。路面的反光把招牌、树影和行人的脚步都叠在一起，像一张不断变化的城市底片。'}, {'type':'quote','quote':'雨把边界洗得更干净，也让我们更容易看见被忽略的细节。'}, {'type':'compare','items':[{'tag':'晴天','title':'快速通过','text':'阳光让城市清晰，但也容易让人急着抵达目的地。'}, {'tag':'雨天','title':'慢速观察','text':'雨声降低了街道的速度，细节从背景里浮出来。'}]}]},
    {'title':'观察关键词','blocks':[{'type':'key-points','items':['雨声像节拍器','橱窗反光形成第二层街景','伞面颜色让人群更有秩序','湿润空气让气味更明显']}]}]
)

write('research-minimal', '家用咖啡豆风味比较笔记', '在相同手冲参数下，对三款家用咖啡豆的风味表现做结构化记录。', 'research-brief', [
    {'title':'样本与参数','blocks':[{'type':'paragraph','text':'本次比较使用同一把手冲壶、同一滤杯、相同粉水比与水温，尽量减少器具和参数带来的差异。'}, {'type':'table','caption':'冲煮参数','headers':['项目','设置'], 'rows':[['粉水比','1:15'],['水温','92°C'],['研磨度','中细'],['器具','V60 02']]}]},
    {'title':'风味对比','blocks':[{'type':'table','caption':'主观评分 1–5','headers':['样本','香气','酸质','甜感','醇厚度','总体印象'], 'rows':[['耶加雪菲','5','5','4','3','明亮花香，层次清晰'],['哥伦比亚','4','3','4','4','均衡顺滑，坚果焦糖'],['巴西喜拉多','3','2','4','5','浓郁醇厚，可可风味']]}, {'type':'note','title':'结论','text':'若追求风味层次与明亮果酸，优先选择耶加雪菲；日常口粮推荐哥伦比亚；喜欢浓郁口感可选择巴西喜拉多。'}]}
])

write('journal-classic', '家庭阅读计划：如何让阅读成为长期习惯', '一篇古典期刊感的家庭阅读方法文章，强调仪式、环境与持续性。', 'article', [
    {'title':'阅读不是任务，而是生活方式','blocks':[{'type':'paragraph','text':'在信息纷杂的时代，阅读是我们与世界保持深度连接的方式。对家庭而言，把阅读融入日常生活，不只是增加知识，也是在建立共同的语言。'}, {'type':'quote','quote':'真正的阅读习惯，不靠意志力硬撑，而靠温柔而持续的小行动。','cite':'编者的话'}, {'type':'highlight','title':'阅读要点','text':'稳定环境、适合全家的书单、家庭阅读仪式、阅读记录与分享，是计划能长期坚持的四个支点。'}]},
    {'title':'从一个固定角落开始','blocks':[{'type':'paragraph','text':'一个小书架、一盏光线柔和的灯、几本触手可及的书，就足以把阅读从“应该做”变成“自然发生”。'}]}
])

write('notebook-margins', '英语单词记忆法复习笔记', '把联想、场景、复习周期整理成可执行的学习笔记。', 'study-note', [
    {'title':'核心思路：联想 + 场景 + 重复','blocks':[{'type':'paragraph','text':'单词记忆不是把一个中文意思贴到英文后面，而是把声音、词形、场景和例句一起存进记忆。'}, {'type':'checklist','title':'今日复习清单','items':[{'text':'复习昨天的 20 个词', 'checked':True},{'text':'为 5 个易混词各写一个例句'},{'text':'把新词放进一个生活场景'},{'text':'晚上 10 点前做一次快速回忆'}]}, {'type':'highlight','title':'页边批注','text':'describe 偏“描述外观或过程”，explain 偏“解释原因或机制”。'}]},
    {'title':'记忆小技巧','blocks':[{'type':'key-points','items':['先理解词的使用场景','用例句代替孤立释义','把易混词放在一起比较','每隔 1、3、7 天复习一次']}]}]
)

write('problem-cards', '旅行打包清单：三天两夜轻装版', '把短途旅行准备拆成高密度、可勾选、边界清晰的任务卡。', 'checklist', [
    {'title':'核心物品','blocks':[{'type':'checklist','title':'必带','items':[{'text':'身份证 / 护照 / 证件复印件', 'checked':True},{'text':'手机、充电器、数据线、充电宝', 'checked':True},{'text':'银行卡、少量现金、医保卡'},{'text':'车票、酒店确认单、景点预约记录'}]}, {'type':'checklist','title':'衣物','items':['上衣 × 3','裤子 × 2','内衣 / 袜子 × 3','轻便外套','睡衣','备用鞋袋']} ]},
    {'title':'出发前检查','blocks':[{'type':'chain','items':[{'title':'T-1 天','text':'查询天气，确认交通时间，给所有电子设备充电。'}, {'title':'出发当天','text':'检查证件、票据和充电宝，把重要物品放在随身包。'}, {'title':'到达后','text':'保存酒店地址，设置当地交通卡或地图收藏点。'}]}]}
])

write('blackboard-studio', '厨房基础课：认识常见刀工', '一节黑板课堂感的生活技能课，讲清切片、切丝、切丁和安全要点。', 'course-note', [
    {'title':'课堂目标','blocks':[{'type':'teacher-quote','quote':'不要先追求速度，先让每一刀都稳定、可控、厚薄接近。','cite':'厨房基础课'}, {'type':'key-points','items':[{'title':'切片','text':'厚薄均匀，适合黄瓜、土豆、蘑菇。'}, {'title':'切丝','text':'先切片再码齐切细，适合胡萝卜、土豆。'}, {'title':'切丁','text':'先条后丁，大小一致，受热更均匀。'}]}, {'type':'warning','title':'安全提示','text':'左手手指微弯，用指节抵住刀面；刀尖不要离开砧板太远。'}]},
    {'title':'课后练习','blocks':[{'type':'reflection-question','title':'练习问题','text':'选择一种你最不熟悉的刀工，切一小盘食材并记录厚薄是否一致。'}]}
])

write('research-atlas', '日本关西五日旅行路线图谱', '把城市、交通、景点和路线组织成图谱型参考页面。', 'travel-reference', [
    {'title':'路线概览','blocks':[{'type':'paragraph','text':'本路线覆盖大阪、京都、奈良、神户与姬路，适合第一次去关西、希望兼顾城市、寺社与轻松步行的旅行者。'}, {'type':'table','caption':'行程路线总览','headers':['天数','城市/区域','主要景点','夜宿'], 'rows':[['Day 1','大阪','心斋桥、道顿堀、通天阁','大阪'],['Day 2','京都','清水寺、祇园、伏见稻荷','京都'],['Day 3','奈良','奈良公园、春日大社','奈良'],['Day 4','神户','北野异人馆、港口塔','神户'],['Day 5','姬路→大阪','姬路城、梅田','大阪']]}]},
    {'title':'关键要点','blocks':[{'type':'key-points','items':['京都景点分布集中，建议步行与公交组合','奈良适合半日往返，行李留在车站更轻松','神户适合安排在天气较好的下午','姬路城建议早到，避开旅行团高峰']}, {'type':'note','title':'参考资料','text':'Japan Travel 官网、关西旅游局、Google Maps、各城市交通官网。'}]}
])

write('broadsheet-dense', '家庭月度预算与支出复盘', '一个高密度报表页面，用表格、指标和复盘说明展示家庭预算。', 'report', [
    {'title':'本月概览','blocks':[{'type':'metric','items':[{'label':'本月收入','value':'18,200'}, {'label':'本月支出','value':'14,632'}, {'label':'结余','value':'3,568'}, {'label':'结余率','value':'19.6%'}]}, {'type':'table','caption':'支出分类明细（单位：元）','headers':['类别','预算','实际支出','占比','环比'], 'rows':[['住房','6,000','6,000','41.0%','-'],['餐饮','2,400','2,236','15.3%','-5.1%'],['交通','1,200','1,064','7.3%','-2.8%'],['教育/学习','1,200','1,050','7.2%','-3.7%'],['娱乐','600','548','3.7%','-9.6%']]}]},
    {'title':'复盘与计划','blocks':[{'type':'key-points','items':['餐饮与娱乐支出下降，控制良好','其他类支出略超预算，需要拆分记录','下月目标结余率提升到 20% 以上']}, {'type':'checklist','title':'下月行动','items':['定期复盘小额支出','娱乐支出控制在 500 以内','增加储蓄自动转入比例']} ]}
])

write('course-companion', '新手摄影入门：光圈、快门与 ISO', '一份伴学讲义，用老师引导、概念桥和反思问题讲清曝光三要素。', 'course-note', [
    {'title':'先理解它们在控制什么','blocks':[{'type':'teacher-quote','quote':'不要一开始就追求复杂参数，先理解它们分别控制什么，再通过练习培养直觉。','cite':'摄影入门伴学讲义'}, {'type':'concept-bridge','title':'概念桥','text':'光圈控制景深与进光量；快门控制动态与进光时间；ISO 控制感光度与噪点。三者共同决定画面曝光。'}, {'type':'compare','items':[{'tag':'大光圈','title':'背景更虚化','text':'适合人像、静物和想突出主体的画面。'}, {'tag':'小光圈','title':'景深更深','text':'适合风景、建筑和需要整体清晰的场景。'}]}]},
    {'title':'课堂反思','blocks':[{'type':'reflection-question','title':'想一想','text':'今天的内容中，哪个概念最容易理解？哪个概念还比较模糊？你会如何在生活中练习它？'}, {'type':'checklist','title':'练习建议','items':['拍三张不同光线下的照片','尝试手动模式','记录参数与成片效果','下次课前挑一张照片复盘']} ]}
])
