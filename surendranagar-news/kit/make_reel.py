"""Animated 1080x1920 news Reel with original music.
Usage: python3 make_reel.py post.json OUT.mp4   (same JSON as make_post.py; optional "mood":"sober" for deaths or disasters,
and "music": "news", "desi", "modern" or "breaking"; get the day's track with make_music.pick("YYYY-MM-DD","morning"|"evening"))
1 to 4 slides. 11 s for one item, 9 s per item for several, plus a 3 s end card. Also writes OUT-cover.jpg and OUT-check.jpg (look at both)."""
import sys,json,pathlib,subprocess,tempfile
from playwright.sync_api import sync_playwright
K=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(K));import make_music
d=json.load(open(sys.argv[1],encoding='utf-8'));O=pathlib.Path(sys.argv[2]).resolve();S=d['slides'][:4];sober=d.get('mood')=='sober'
MUSIC='sober' if sober else d.get('music') or 'news'
D=11 if len(S)==1 else 9;E=D*len(S);T=E+3;FPS=30
css=''.join(f"@font-face{{font-family:A;font-weight:{w};src:url(file://{K}/fonts/anek-gujarati-{s}-{w}-normal.woff2);unicode-range:{r}}}" for s,r in(('gujarati','U+0A80-0AFF,U+200C-200D,U+25CC'),('latin','U+0000-00FF,U+2000-200B,U+2010-206F,U+20B9')) for w in(500,600,800))
css+='''*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;background:#0B1B3A;font-family:A;color:#0B1B3A;overflow:hidden;position:relative}
.hd{position:absolute;left:60px;right:60px;top:150px;display:flex;align-items:center;gap:22px;color:#fff;z-index:5}.hd img{width:112px;height:112px;border-radius:50%;border:4px solid #fff}.hd b{font:800 42px/1.15 A}.hd i{display:block;font:500 30px/1.2 A;color:#C4CDDE}
.live{margin-left:auto;background:#D9111F;font:800 32px/1 A;padding:17px 22px 12px;display:flex;gap:12px;align-items:center}.live u{width:16px;height:16px;border-radius:50%;background:#fff;margin-top:-5px}
.s{position:absolute;inset:0}.art{position:absolute;left:0;top:290px;width:1080px;height:560px;overflow:hidden}.art svg{transform-origin:50% 55%}.art text{font-family:A}
.card{position:absolute;left:0;top:850px;width:1080px;height:640px;background:#fff}
.tag{position:absolute;left:60px;top:808px;background:#D9111F;color:#fff;font:800 42px/1 A;padding:24px 30px 17px}.n{position:absolute;right:60px;top:812px;background:#FFC629;font:800 38px/1 A;padding:20px 24px 13px}
.m{position:absolute;left:60px;top:926px;width:960px}h1{font-weight:800;font-size:84px;line-height:1.16}h1 b{color:#D9111F}ul{list-style:none;padding:0;margin-top:24px}li{font:600 42px/1.32 A;padding-left:40px;position:relative;margin-bottom:16px}li:before{content:"";position:absolute;left:0;top:16px;width:20px;height:20px;background:#D9111F}
.src{position:absolute;left:60px;top:1584px;font:500 29px/1.3 A;color:#C4CDDE}
.tk{position:absolute;left:0;top:1490px;width:1080px;height:78px;background:#FFC629;overflow:hidden;z-index:4}.tk p{position:absolute;white-space:nowrap;font:800 38px/1 A;top:23px}.bar{position:absolute;left:0;top:1484px;height:6px;background:#D9111F;z-index:5}
.w{position:absolute;inset:-10px;z-index:8;transform:translateX(-110%)}
#end{position:absolute;inset:0;background:#0B1B3A;z-index:7;color:#fff;text-align:center}#end img{width:460px;height:460px;border-radius:50%;border:10px solid #fff;margin-top:430px}#end h2{font:800 76px/1.2 A;margin-top:56px}#end p{display:inline-block;background:#D9111F;font:800 52px/1 A;padding:30px 44px 21px;margin-top:34px}#end em{display:block;font:600 38px/1 A;font-style:normal;color:#C4CDDE;margin-top:40px}'''
plain=lambda h:__import__('re').sub('<[^>]+>','',h)
sl=''.join(f'''<div class=s id=s{i}><div class=art><svg width=1080 height=560 viewBox="0 0 1080 560">{s['art']}</svg></div><div class=card></div><div class=tag>{s.get('tag','તાજા સમાચાર')}</div>{f'<div class=n>{i+1}/{len(S)}</div>' if len(S)>1 else ''}
<div class=m><h1>{s['headline']}</h1><ul>{''.join(f'<li>{x}</li>' for x in s.get('bullets',[]))}</ul></div><div class=src>{('સ્ત્રોત: '+s['source']+' | ') if s.get('source') else ''}ચિત્ર: પ્રતીકાત્મક</div></div>''' for i,s in enumerate(S))
tick='  •  '.join(plain(s['headline']) for s in S)+'  •  @aapdu_surendranagar_official  •  '
html=f'''<meta charset=utf8><style>{css}</style><div class=hd><img src="file://{K}/logo.png"><div><b>આપણું સુરેન્દ્રનગર</b><i>{d['date']}</i></div>{'' if sober else '<div class=live><u></u>NEWS</div>'}</div>{sl}
<div class=bar></div><div class=tk><p>{tick*6}</p></div><div class=w id=w1 style="background:#FFC629"></div><div class=w id=w2 style="background:#D9111F"></div>
<div id=end><img src="file://{K}/logo.png"><h2>રોજના તાજા સમાચાર માટે</h2><p>ફોલો કરો</p><em>@aapdu_surendranagar_official</em></div>
<script>const n={len(S)},D={D},E={E},sober={str(sober).lower()},q=(s,r=document)=>[...r.querySelectorAll(s)],c=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),eo=x=>1-Math.pow(1-c(x),4);
window.fit=()=>{{let bad=[];for(let i=0;i<n;i++){{const s=document.getElementById('s'+i),m=q('.m',s)[0],h=q('h1',s)[0];let f=84;while(m.scrollHeight>545&&f>56){{f-=2;h.style.fontSize=f+'px'}}if(m.scrollHeight>545)bad.push(i+1)}}return bad}};
window.at=t=>{{for(let i=0;i<n;i++){{const s=document.getElementById('s'+i),u=t-i*D;s.style.display=(u>=0&&(u<D||i==n-1))?'':'none';if(u<0)continue;const beat=sober?0:Math.exp(-((t%.5)/.12));
q('.art svg',s)[0].style.transform=`scale(${{1+.05*c(u/D)+(sober?0:.10*Math.exp(-u*6)+.008*beat)}})`;
const a=i==0?1:eo((u-.25)/.45);q('.tag',s)[0].style.transform=`translateX(${{-700*(1-a)}}px)`;const h=q('h1',s)[0];h.style.opacity=i==0?1:c((u-.3)/.2);h.style.transform=`translateY(${{i==0?0:70*(1-eo((u-.3)/.5))}}px) scale(${{1+(i==0&&!sober?.05*Math.exp(-u*7):0)}})`;h.style.transformOrigin='0 50%';
q('li',s).forEach((l,k)=>{{const z=eo((u-(.9+k*1.4))/.5);l.style.opacity=c(z*1.5);l.style.transform=`translateX(${{-120*(1-z)}}px)`}})}}
q('.tk p')[0].style.left=(40-t*150)+'px';q('.bar')[0].style.width=1080*c(t/E)+'px';const u=q('.live u')[0];if(u)u.style.opacity=(t%1)<.5?1:.25;
let w=-110,w2=-110;for(let i=1;i<=n;i++){{const x=(t-(i*D-.35))/.7;if(x>0&&x<1){{const g=y=>-110+220*(y<.5?4*y*y*y:1-Math.pow(-2*y+2,3)/2);w=g(c(x*1.12));w2=g(c(x*1.12-.06))}}}}w1.style.transform=`translateX(${{w}}%)`;window.w2.style.transform=`translateX(${{w2}}%)`;
const e=document.getElementById('end'),v=t-E;e.style.display=v>=0?'':'none';if(v>=0){{q('img',e)[0].style.transform=`scale(${{.7+.3*eo(v/.5)}})`;q('p',e)[0].style.transform=`scale(${{eo((v-.4)/.35)+(sober?0:.03*Math.sin(v*9))}})`}}}}</script>'''
with tempfile.TemporaryDirectory() as tmp:
    tmp=pathlib.Path(tmp);(tmp/'r.html').write_text(html,encoding='utf-8')
    make_music.make(T,[D*i for i in range(1,len(S))],E,MUSIC,str(tmp/'m.wav'))
    with sync_playwright() as p:
        try:b=p.chromium.launch()
        except Exception:b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
        g=b.new_page(viewport={'width':1080,'height':1920});g.goto(f'file://{tmp}/r.html');g.evaluate('document.fonts.ready');g.wait_for_timeout(500)
        bad=g.evaluate('fit()')
        if bad:sys.exit(f'TEXT TOO LONG on slide {bad}: shorten headline or bullets')
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate',str(FPS),'-i','-','-i',str(tmp/'m.wav'),'-af','loudnorm=I=-14:TP=-2:LRA=7,alimiter=limit=0.75:level=false','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-r',str(FPS),'-c:a','aac','-b:a','192k','-ar','44100','-t',str(T),'-movflags','+faststart',str(O)],stdin=subprocess.PIPE)
        for k in range(T*FPS):
            g.evaluate(f'at({k/FPS})');j=g.screenshot(type='jpeg',quality=92)
            if k==0:O.with_name(O.stem+'-cover.jpg').write_bytes(j)
            ff.stdin.write(j)
        ff.stdin.close();assert ff.wait()==0
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(O),'-vf',f'fps=12/{T},scale=360:-1,tile=6x2','-frames:v','1',str(O.with_name(O.stem+'-check.jpg'))],check=True)
print('OK',O,T,'seconds, music:',MUSIC)
