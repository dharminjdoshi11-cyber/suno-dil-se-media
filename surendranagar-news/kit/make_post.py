"""Render news slides (1080x1350 JPG). Usage: python3 make_post.py post.json OUTDIR PREFIX
post.json: {"date":"1 જાન્યુઆરી 2027, શુક્રવાર","slides":[{"tag":"તાજા સમાચાર","headline":"... <b>red part</b>",
"bullets":["..."],"source":"સંદેશ, દેશગુજરાત","art":"<svg elements on a 1080x560 canvas, navy background>"}]}"""
import sys,json,pathlib
from playwright.sync_api import sync_playwright
K=pathlib.Path(__file__).resolve().parent
d=json.load(open(sys.argv[1],encoding='utf-8'));out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
css=''.join(f"@font-face{{font-family:A;font-weight:{w};src:url(file://{K}/fonts/anek-gujarati-{s}-{w}-normal.woff2);unicode-range:{r}}}" for s,r in(('gujarati','U+0A80-0AFF,U+200C-200D,U+25CC'),('latin','U+0000-00FF,U+2000-200B,U+2010-206F,U+20B9')) for w in(500,600,800))
css+='''*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:#fff;font-family:A;color:#0B1B3A;position:relative;overflow:hidden}
.top{height:590px;background:#0B1B3A;position:relative;overflow:hidden}svg.a{position:absolute;left:0;top:30px}.a text{font-family:A}
.tag{position:absolute;left:60px;top:548px;background:#D9111F;color:#fff;font:800 40px/1 A;padding:22px 30px 16px}
.date{position:absolute;right:60px;top:612px;font:600 32px/1 A;color:#4A5775}
#m{position:absolute;left:60px;top:664px;width:960px}h1{font-weight:800;font-size:84px;line-height:1.16}h1 b{color:#D9111F}
ul{list-style:none;padding:0;margin-top:26px}li{font:600 39px/1.35 A;padding-left:38px;position:relative;margin-bottom:18px}li:before{content:"";position:absolute;left:0;top:15px;width:18px;height:18px;background:#D9111F}
.n{position:absolute;right:60px;top:40px;background:#FFC629;color:#0B1B3A;font:800 32px/1 A;padding:14px 20px 9px;border-radius:30px}
.foot{position:absolute;bottom:0;left:0;width:1080px;height:132px;background:#0B1B3A;color:#fff;display:flex;align-items:center;padding:0 60px;gap:24px}.foot img{width:100px;height:100px;border-radius:50%;border:3px solid #fff}.foot p{font:600 32px/1.2 A}.foot span{margin-left:auto;font:500 27px/1.3 A;color:#C4CDDE;text-align:right;max-width:330px}'''
S=d['slides'];bad=0
with sync_playwright() as p:
    try:b=p.chromium.launch()
    except Exception:b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    g=b.new_page(viewport={'width':1080,'height':1350})
    for i,s in enumerate(S,1):
        h=f'''<meta charset=utf8><style>{css}</style><div class=top><svg class=a width=1080 height=560 viewBox="0 0 1080 560">{s['art']}</svg></div>
<div class=tag>{s.get('tag','તાજા સમાચાર')}</div><div class=date>{d['date']}</div>{f'<div class=n>{i}/{len(S)}</div>' if len(S)>1 else ''}
<div id=m><h1>{s['headline']}</h1><ul>{''.join(f'<li>{x}</li>' for x in s.get('bullets',[]))}</ul></div>
<div class=foot><img src="file://{K}/logo.png"><p>@aapdu_surendranagar_official</p><span>{('સ્ત્રોત: '+s['source']+'<br>') if s.get('source') else ''}ચિત્ર: પ્રતીકાત્મક</span></div>'''
        t=out/'_t.html';t.write_text(h,encoding='utf-8');g.goto(f'file://{t.resolve()}');g.evaluate('document.fonts.ready');g.wait_for_timeout(400)
        ok=g.evaluate('''()=>{const m=document.getElementById('m'),h=m.querySelector('h1');let f=84;while(m.scrollHeight>535&&f>58){f-=2;h.style.fontSize=f+'px'}
return m.scrollHeight<=535&&m.scrollWidth<=960}''')
        f=out/f"{sys.argv[3]}-{i}.jpg";g.screenshot(path=str(f),type='jpeg',quality=94);print(f,'OK' if ok else 'TEXT TOO LONG: shorten it');bad|=not ok;t.unlink()
sys.exit(bad)
