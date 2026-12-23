"""Draws assets/same-characters.gif: one cloud of characters that is a face from the front and a name from the side.

Every character has one fixed place in space. Its (x, y) comes from a cell of the portrait and its (z, y) comes from a
cell of the word on the same row, so both pictures are exact. Rerun: python3 scripts/sculpture.py <mono ttf> <out.gif> <word ttf>
"""
import json, os, random, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); P=json.load(open(HERE+'/portrait.json')); FONT=sys.argv[1]; OUT=sys.argv[2]; WORDFONT=sys.argv[3]
random.seed(4); np.random.seed(4)
W,H,SS=800,474,2; CW,CH=4.28,8.55; R=len(P['rows']); C=len(P['rows'][0]); FPS=14
BG=np.array([13,11,20.])
stops=[(0,(36,24,74)),(.25,(84,45,165)),(.5,(136,80,240)),(.75,(194,164,255)),(1,(252,248,255))]
def grad(v):
    v=np.clip(v,0,1); return np.stack([np.interp(v,[s[0] for s in stops],[s[1][k] for s in stops]) for k in range(3)],-1)
# the word, as tall as the portrait, on the same rows
WC=int(764/CW); big=Image.new('L',(3000,900)); d=ImageDraw.Draw(big); f=ImageFont.truetype(WORDFONT,600); d.text((40,40),'SAKSHAM',font=f,fill=255); big=big.crop(big.getbbox()).resize((WC*4,R*4),Image.LANCZOS)
word=np.array(big.resize((WC,R),Image.BOX))>112
xs=[];ys=[];zs=[];fv=[];g1=[];wx=[]
for y in range(R):
    F=[x for x in range(C) if P['rows'][y][x]!=' ']; Z=[z for z in range(WC) if word[y,z]]; n=max(len(F),len(Z)); assert F and Z,(y,len(F),len(Z))
    F2=(F*(n//len(F)+1))[:n]; Z2=(Z*(n//len(Z)+1))[:n]; random.shuffle(Z2)
    for x,z in zip(F2,Z2): xs.append((x-C/2+.5)*CW); ys.append((y-R/2+.5)*CH); zs.append((z-WC/2+.5)*CW); fv.append(P['val'][y][x]); g1.append(P['rows'][y][x]); wx.append(z/WC)
N=len(xs); X,Y,Z=map(np.array,(xs,ys,zs)); FV=np.array(fv)
WV=np.array([.80+.20*math.cos((w-.35)*4+(y_/H)*2.2) for w,y_ in zip(wx,ys)])-.10*np.random.rand(N); g2=[random.choice('SAKSHAM@#%&8WMB0') for _ in range(N)]; flip=.30+.4*np.random.rand(N)
G=sorted(set(g1+g2)); gi={c:i for i,c in enumerate(G)}; I1=np.array([gi[c] for c in g1]); I2=np.array([gi[c] for c in g2])
SIZES=np.array([.55,.7,.85,1,1.2,1.45,1.8]); MASK=[]
for s in SIZES:
    fs=ImageFont.truetype(FONT,max(4,round(CH*SS*.84*s))); w=int(CW*SS*s*1.5)+3; h=int(CH*SS*s*1.2)+3; L=[]
    for c in G:
        im=Image.new('L',(w,h)); ImageDraw.Draw(im).text((w/2,h/2),c,font=fs,fill=255,anchor='mm'); L.append(np.array(im,np.float32)/255)
    MASK.append(L)
E=lambda t:(lambda t:t*t*t*(t*(t*6-15)+10))(min(1,max(0,t)))
def frame(yaw,pitch,per,side,zoom):
    a,b=math.radians(yaw),math.radians(pitch); x=X*math.cos(a)+Z*math.sin(a); z=-X*math.sin(a)+Z*math.cos(a); y=Y*math.cos(b)-z*math.sin(b); z=Y*math.sin(b)+z*math.cos(b)
    k=1/(1+per*z/760)*zoom; sx=(W/2+x*k)*SS; sy=(H/2+y*k)*SS; o=np.argsort(-z); bright=FV*(1-side)+WV*side; bright=bright*np.clip(1-per*z/900,.35,1.25); col=grad(bright)
    glyph=np.where(side>flip,I2,I1); si=np.abs(SIZES[None]-k[:,None]).argmin(1); A=np.zeros((H*SS,W*SS,3),np.float32)+BG
    for i in o:
        m=MASK[si[i]][glyph[i]]; h,w=m.shape; px=int(round(sx[i]-w/2)); py=int(round(sy[i]-h/2))
        if px<0 or py<0 or px+w>=W*SS or py+h>=H*SS: continue
        t=A[py:py+h,px:px+w]; q=m[...,None]; np.maximum(t,BG+(col[i]-BG)*q,out=t)
    return Image.fromarray(np.clip(A,0,255).astype(np.uint8)).resize((W,H),Image.LANCZOS)
T=[]                                    # yaw, pitch, perspective, how much it is the word, zoom
hold=lambda n,s:T.extend([s]*n)
hold(19,(0,0,0,0,1))
for i in range(1,29): u=E(i/29); m=math.sin(u*math.pi); T.append((90*u,-14*m,m,u,1-.10*m))
hold(20,(90,0,0,1,1))
for i in range(1,33): u=E(i/33); m=math.sin(u*math.pi); T.append((90*(1-u),58*m,m*.9,1-u,1-.16*m))
only=os.environ.get('ONLY'); D=os.environ.get('FR','/tmp/fr'); os.makedirs(D,exist_ok=True)
if __name__=='__main__':
    from multiprocessing import Pool
    todo=[int(v) for v in only.split(',')] if only else range(len(T)); cache={}
    uniq=sorted({T[i] for i in todo})
    with Pool(6) as p: cache=dict(zip(uniq,p.starmap(frame,uniq)))
    for n,i in enumerate(todo): cache[T[i]].save(f'{D}/{n:04d}.png')
    if not only: pal=np.concatenate([BG[None],*[(BG+(grad(np.array([v]))-BG)*a) for v in (.3,.5,.72,.95) for a in (.45,.75,1)]]); pal=np.concatenate([pal,np.repeat(BG[None],256-len(pal),0)]); Image.fromarray(pal.reshape(16,16,3).astype(np.uint8)).save(D+'/pal.png'); subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-framerate',str(FPS),'-i',D+'/%04d.png','-i',D+'/pal.png','-filter_complex','paletteuse=dither=none:diff_mode=rectangle','-loop','0',OUT],check=True); print(N,'characters',len(T),'frames',round(os.path.getsize(OUT)/1e6,2),'MB')
