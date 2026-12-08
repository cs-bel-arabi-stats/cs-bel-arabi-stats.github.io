import json,re,subprocess,html,datetime,os
H=os.path.dirname(os.path.abspath(__file__))+'/'
def get(u):
    return subprocess.run(['curl','-sL','-A','Mozilla/5.0','-H','Accept-Language: en',u],capture_output=True,text=True).stdout
yt=get('https://www.youtube.com/@KareemDiaa-d1b/videos?hl=en')
subs=int(re.search(r'([\d.,]+)\s*subscribers',yt).group(1).replace(',',''))
i=yt.index('ytInitialData = ')+16
d,_=json.JSONDecoder().raw_decode(yt[i:])
r=[]
def walk(o):
    if isinstance(o,dict):
        if 'richItemRenderer' in o: r.append(o['richItemRenderer']['content']['lockupViewModel'])
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(d)
vids=[]
for l in r:
    m=l['metadata']['lockupMetadataViewModel']
    p=[x['text']['content'] for row in m['metadata']['contentMetadataViewModel']['metadataRows'] for x in row.get('metadataParts',[])]
    vids.append({'id':l['contentId'],'title':m['title']['content'],'views':int(p[0].replace(',','').split()[0]) if p[0].replace(',','').split()[0].isdigit() else 0,'age':p[1] if len(p)>1 else ''})
from concurrent.futures import ThreadPoolExecutor
def detail(v):
    w=get('https://www.youtube.com/watch?v='+v['id']+'&hl=en')
    m=re.search(r'([\d,]+) likes',w); v['likes']=int(m.group(1).replace(',','')) if m else 0
    m=re.search(r'"contextualInfo":\{"runs":\[\{"text":"([\d,]+)"',w); v['comments']=int(m.group(1).replace(',','')) if m else 0
    return v
with ThreadPoolExecutor(6) as ex: vids=list(ex.map(detail,vids))
ab=get('https://www.youtube.com/@KareemDiaa-d1b/about?hl=en')
m=re.search(r'"viewCountText":"([\d,]+) views"',ab); chv=int(m.group(1).replace(',','')) if m else 0
m=re.search(r'"videoCountText":"(\d+) videos"',ab); chn=int(m.group(1)) if m else len(vids)
fb=get('https://www.facebook.com/profile.php?id=61596874413589')
m=re.search(r'([\d.,KM]+) followers?',fb); fol=m.group(1) if m else '?'
m=re.search(r'([\d.,KM]+) talking about this',fb); talk=m.group(1) if m else '?'
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2)))
hp=H+'history.json'
hist=json.load(open(hp)) if os.path.exists(hp) else []
tv=sum(v['views'] for v in vids)
prev=hist[-1] if hist else None
def num(x):
    try: return float(str(x).replace(',','').replace('K','e3').replace('M','e6'))
    except: return 0
def delta(cur,key):
    if not prev: return '<span class="d g0">— 0</span>'
    a,b=num(cur),num(prev.get(key,cur))
    if a>b: return f'<span class="d up">▲ +{int(a-b)}</span>'
    if a<b: return f'<span class="d dn">▼ -{int(b-a)}</span>'
    return '<span class="d g0">— 0</span>'
hist.append({'t':now.strftime('%Y-%m-%d %H:%M'),'subs':subs,'views':tv,'videos':chn,'ch_views':chv,'likes':sum(v['likes'] for v in vids),'comments':sum(v['comments'] for v in vids),'fb_followers':fol,'fb_talking':talk})
json.dump(hist,open(hp,'w'),ensure_ascii=False)
top=sorted(vids,key=lambda v:-v['views'])[:5]
def card(c,emoji,label,val,key=None):
    dl=delta(val,key) if key else ''
    return f'<div class="card" style="background:{c}"><div class="e">{emoji}</div><div class="n">{val}</div>{dl}<div class="l">{label}</div></div>'
mx=max([v['views'] for v in vids]+[1])
rows=''.join(f'<div class="row"><div class="t">{html.escape(v["title"].split("|")[0].strip()+" | "+(v["title"].split("|")[1].strip() if "|" in v["title"] else ""))[:60]}</div><div class="bar"><span style="width:{max(4,100*v["views"]//mx)}%"></span></div><b>{v["views"]}</b><span class="lc">👍{v["likes"]} 💬{v["comments"]}</span><small>{v["age"]}</small></div>' for v in vids[:12])
hrows=''.join(f'<tr><td>{h["t"]}</td><td>{h["subs"]}</td><td>{h["views"]}</td><td>{h["fb_followers"]}</td></tr>' for h in hist[-8:][::-1])
page=f'''<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="1800"><title>إحصائيات كومبيوتر ساينس بالعربي</title><style>
body{{margin:0;font-family:system-ui,'Segoe UI',Tahoma,sans-serif;background:#0f1020;color:#f1f1f7;padding:20px}}
.w{{max-width:900px;margin:auto}}h1{{font-size:28px;margin:0 0 4px}}.sub{{color:#9aa0b8;margin-bottom:18px}}
.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin-bottom:20px}}
.card{{border-radius:22px;padding:18px;color:#fff;box-shadow:0 6px 16px #0002}}.e{{font-size:30px}}.n{{font-size:38px;font-weight:800}}.l{{opacity:.95}}
.box{{background:#1a1b30;border-radius:22px;padding:18px;margin-bottom:20px;box-shadow:0 4px 14px #0006}}h2{{margin:0 0 12px;font-size:20px}}
.row{{display:grid;grid-template-columns:3fr 1.5fr 30px 70px 55px;gap:8px;align-items:center;margin:8px 0;font-size:14px}}
.bar{{background:#2c2e4a;border-radius:99px;height:12px;overflow:hidden}}.bar span{{display:block;height:100%;background:linear-gradient(90deg,#ff6b6b,#ffd93d,#6bcB77);border-radius:99px}}small{{color:#9aa0b8}}.lc{{font-size:12px;color:#cfd3ea;white-space:nowrap}}.need li{{margin:6px 0}}.d{{display:inline-block;font-weight:800;font-size:14px;padding:2px 10px;border-radius:99px;background:#0f1020}}.up{{color:#2ee66b}}.dn{{color:#ff4d4d}}.g0{{color:#9ca3af}}
table{{width:100%;border-collapse:collapse}}td,th{{padding:6px;text-align:center;border-bottom:1px solid #2c2e4a}}</style>
<div class="w"><h1>📊 إحصائيات كومبيوتر ساينس بالعربي</h1><div class="sub">آخر تحديث: {now.strftime('%Y-%m-%d %H:%M')} (توقيت مصر) • أرقام عامة فقط</div>
<div class="g">{card('#ff6b6b','▶️','مشتركين اليوتيوب',subs,'subs')}{card('#4d96ff','👁️','مشاهدات القناة (الكل)',chv,'ch_views')}{card('#2ec4b6','🎬','فيديوهات القناة',chn,'videos')}{card('#e5389b','👍','لايكات الفيديوهات',sum(v['likes'] for v in vids),'likes')}{card('#ffb703','💬','تعليقات الفيديوهات',sum(v['comments'] for v in vids),'comments')}{card('#a66cff','🙋','متابعين الصفحة',fol,'fb_followers')}{card('#ff9f1c','🔥','بيتكلموا عن الصفحة',talk,'fb_talking')}</div>
<div class="box"><h2>🔥 أحدث الفيديوهات ومشاهداتها</h2>{rows}</div>
<div class="box need"><h2>🔒 أرقام محتاجة تسجيل دخول (مش ظاهرة هنا)</h2><ul><li>مشاهدات وتفاعل ريلز وبوستات الفيسبوك (ريأكشنز، كومنتات، شير، وصول)</li><li>إنسايتس الصفحة: الوصول، الزوار، مصادر المتابعين</li><li>يوتيوب Studio: وقت المشاهدة، الانطباعات، نسبة النقر، الجمهور، الإيرادات</li><li>الشورتس: تفاصيل أداء الشورتس محتاجة تسجيل دخول يوتيوب ستوديو</li></ul></div>
<div class="box"><h2>🕒 سجل التحديثات</h2><table><tr><th>الوقت</th><th>مشتركين</th><th>مشاهدات</th><th>متابعين الصفحة</th></tr>{hrows}</table></div></div></html>'''
open(H+'index.html','w',encoding='utf8').write(page)
print(subs,tv,len(vids),fol,talk)
