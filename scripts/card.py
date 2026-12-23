"""Draws assets/neofetch-v15.svg, the terminal card at the top of the README. Rerun: python3 scripts/card.py <folder with the JetBrains Mono ttf files>"""
import json,os,sys,base64,io,random
from html import escape as X
from fontTools import subset
from fontTools.ttLib import TTFont
HERE=os.path.dirname(os.path.abspath(__file__)); P=json.load(open(HERE+'/portrait.json')); FD,OUT=sys.argv[1:3]
W,H=1270,640; COLS=68; L0=594; LH=20; FS=16; CWI=9.6
ramp=['#33226b','#5a32ab','#7d48d8','#9a6bff','#b996ff','#d9c6ff','#fbf8ff']
info=[('h','saksham@sksm-os'),('OS','SKSM-OS 2.1 x86_64'),('Host','saksham.digital'),('Kernel','quant-5.4.0'),('Shell','sksm-sh'),('CPU','brain @ 2.7M thoughts/s'),('Memory','infinite (caffeine-driven)'),None,
('Languages.Programming','C++20, Python, TypeScript'),('Focus','data science, quant research, AI'),None,('h','Running'),('ecx','one memory for every AI agent'),('margin','lectures in, study notes out'),('latch','full screen, Escape does nothing'),None,
('h','Contact'),('Email','saksham10arora@gmail.com'),('LinkedIn','saksham-arora10'),('GitHub','saksham10arora-dotcom'),None,('h','Achievements'),('DevDay 2026','selected, SF (invite-only)'),('Hackathons','2x winner (Elastic, Paytm)'),('CP Rating','LC 1543 · CC 1760 (3★)')]
used=set(' $neofetchsaksham@sksm-os:~.:★·—─█▌'); body=[]; y=70; n=0
for it in info:
    if it is None: y+=LH*.55; continue
    d=f'{1.5+n*.055:.2f}'; n+=1
    if it[0]=='h': t=it[1]; bar='─'*(COLS-len(t)-1); s=f'<tspan class="h">{X(t)}</tspan><tspan class="c"> {bar}</tspan>'; plain=t+bar
    else:
        k,v=it; dots='.'*(COLS-len(k)-len(v)-5); s=f'<tspan class="c">. </tspan><tspan class="k">{X(k)}</tspan><tspan class="c">: {dots} </tspan><tspan class="v">{X(v)}</tspan>'; plain=k+v
    used|=set(plain); body.append(f'<text x="{L0}" y="{y:.0f}" class="l" textLength="{COLS*CWI:.0f}" style="animation-delay:{d}s">{s}</text>'); y+=LH
sw=''.join(f'<rect x="{L0+i*34}" y="{y+4:.0f}" width="34" height="16" fill="{c}"/>' for i,c in enumerate(ramp+['#ff9cc0','#ffd36b','#8fe3b5'])); cur=y+44
face=[]; PX,PY,PC,PH=26,66,5.2,10.75
for r,(row,val) in enumerate(zip(P['rows'],P['val'])):
    used|=set(row); a=len(row)-len(row.lstrip()); s=row.strip(); a_v=val[a:a+len(s)]; runs=[]
    for c,v in zip(s,a_v):
        k=min(6,int(v*7)) if c!=' ' else (runs[-1][0] if runs else 0)
        if runs and runs[-1][0]==k: runs[-1][1]+=c
        else: runs.append([k,c])
    face.append(f'<text x="{PX+a*PC:.1f}" y="{PY+r*PH:.1f}" textLength="{len(s)*PC:.1f}">'+''.join(f'<tspan class="p{k}">{X(t)}</tspan>' for k,t in runs)+'</text>')
def font(name,chars):
    f=TTFont(f'{FD}/{name}.ttf'); o=subset.Options(); o.flavor='woff2'; o.layout_features=[]; o.hinting=False; s=subset.Subsetter(o); s.populate(text=''.join(chars)); s.subset(f); f.flavor='woff2'; b=io.BytesIO(); f.save(b); return base64.b64encode(b.getvalue()).decode()
B=font('JetBrainsMono-Bold',used); FH=len(P['rows'])*PH
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Saksham Arora, terminal card with an ASCII portrait">
<style>
@font-face{{font-family:J;font-weight:700;src:url(data:font/woff2;base64,{B})}}
text{{font-family:J,'JetBrains Mono',Consolas,Menlo,monospace;font-weight:700;font-size:{FS}px;white-space:pre}}
.f text{{font-size:8.7px}}{''.join(f'.p{i}{{fill:{c}}}' for i,c in enumerate(ramp))}
.h{{fill:#fff}}.k{{fill:#c2a4ff}}.v{{fill:#f0ebf7}}.c{{fill:#4d4168}}.t{{fill:#8d7bb5}}
.l{{animation:on .01s steps(1) backwards}}.cmd{{animation:type .7s steps(8) .35s backwards}}.b{{animation:blink 1.1s steps(1) infinite}}
.scan{{animation:scan 1.7s cubic-bezier(.4,0,.3,1) .2s backwards}}.bar{{animation:bar 1.7s cubic-bezier(.4,0,.3,1) .2s both}}.sheen{{animation:sheen 7s cubic-bezier(.5,0,.4,1) 3s infinite backwards}}
@keyframes on{{from{{opacity:0}}}}@keyframes type{{from{{transform:scaleX(1)}}to{{transform:scaleX(0)}}}}@keyframes blink{{50%{{opacity:0}}}}
@keyframes scan{{from{{transform:translateY(-{FH:.0f}px)}}}}@keyframes bar{{from{{transform:translateY(0);opacity:1}}95%{{opacity:1}}to{{transform:translateY({FH:.0f}px);opacity:0}}}}
@keyframes sheen{{0%{{transform:translate(-420px,0)}}45%,100%{{transform:translate(900px,0)}}}}
.cover{{transform-origin:100% 0;transform-box:fill-box;transform:scaleX(0)}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.bar,.sheen{{display:none}}}}
</style>
<defs><clipPath id="r"><rect x="0" y="{PY-12}" width="580" height="{FH+8:.0f}" class="scan"/></clipPath><clipPath id="w"><rect width="{W}" height="{H}" rx="15"/></clipPath>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="gb" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#9a6bff" stop-opacity="0"/><stop offset="1" stop-color="#e9ddff" stop-opacity=".75"/></linearGradient>
<g id="f" class="f">{''.join(face)}</g><mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="600" height="{H}"><use href="#f" xlink:href="#f"/></mask></defs>
<g clip-path="url(#w)"><rect width="{W}" height="{H}" fill="#0d0b14"/><rect width="{W}" height="36" fill="#171325"/><circle cx="24" cy="18" r="6" fill="#ff5f57"/><circle cx="45" cy="18" r="6" fill="#febc2e"/><circle cx="66" cy="18" r="6" fill="#28c840"/><text x="{W/2}" y="23" class="t" text-anchor="middle" style="font-size:13px">saksham@sksm-os: ~</text>
<g clip-path="url(#r)"><use href="#f" xlink:href="#f"/><g mask="url(#m)"><g class="sheen"><rect x="0" y="-60" width="230" height="{H+160}" fill="url(#g)" transform="skewX(-18)"/></g></g></g>
<rect class="bar" x="20" y="{PY-60}" width="550" height="52" fill="url(#gb)"/>
{chr(10).join(body)}
<g class="l" style="animation-delay:{1.5+n*.055:.2f}s">{sw}</g>
<g class="l" style="animation-delay:{1.6+n*.055:.2f}s"><text x="{L0}" y="{cur:.0f}"><tspan class="k">$</tspan></text><rect class="b" x="{L0+20}" y="{cur-13:.0f}" width="9" height="17" fill="#c2a4ff"/></g>
</g></svg>'''
open(OUT,'w').write(svg); print(len(svg)//1024,'KB','last y',cur)
