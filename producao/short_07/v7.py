# Short 07: bastidor do Magic Zone. Tabuleiro isometrico em pixel art, zonas que giram de cor, cartas genericas.
# Rodar na pasta com m_0..m_6.wav (say7.py) e ps.ttf (short_01). Uso: python3 v7.py [still t1 t2 ...]
import numpy as np, cv2, math, random, sys, subprocess, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
W,H,FPS=1080,1920,30; LW,LH=270,480; SR=24000
BG=(16,10,34); INK=(255,255,255); YEL=(255,214,64); DARK=(10,6,22)
PUR=(132,72,214); GOLD=(244,190,64); CY=(64,214,232); GRY=(104,98,128); GRN=(110,236,150); RED=(240,84,96)
FP='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
voz=[sf.read(f'm_{i}.wav')[0].astype('f4') for i in range(7)]
T=[];t=.05
for i,v in enumerate(voz): T.append((t,t+len(v)/SR)); t=T[-1][1]+(.24 if i in(0,2,4) else .16)
TOT=round((T[6][1]+.12)*FPS)/FPS; N=round(TOT*FPS); B=[0]+[T[i][0]-.07 for i in range(1,7)]+[TOT]
CAP=["Neste jogo|de cartas,|o *melhor deck|*não garante|a vitória",
"O criador|de *Magic Zone|queria fugir|de um problema:|partida *previsível,|sempre com|a *mesma estratégia",
"Então ele|transformou|o *cenário|em *mecânica",
"Cada zona|do campo|tem um *efeito.|E elas|*mudam|durante a partida",
"O que te dava|*vantagem|em um turno|pode *não servir|no seguinte",
"Não basta|ter um deck forte.|Você precisa|*se adaptar",
"Cada jornada|vira um|*desafio novo,|mesmo com|o *mesmo deck.|E é por isso que..."]
caps=[]
for i,((a,b),c) in enumerate(zip(T,CAP)):
    p=c.split('|'); w=[len(x.strip('*'))+3+(3 if x[-1] in ',.:' else 0) for x in p]; s=a
    for x,k in zip(p,w): e=s+(b-a)*k/sum(w); caps.append((s,e,x)); s=e
@lru_cache(None)
def txt(s,size,c,stroke=0,cap=0):
    f=ImageFont.truetype(FP if cap else 'ps.ttf',size); b=f.getbbox(s,stroke_width=stroke)
    im=Image.new('RGBA',(int(b[2]-b[0])+2,int(b[3]-b[1])+2)); ImageDraw.Draw(im).text((-b[0]+1,-b[1]+1),s,font=f,fill=c,stroke_width=stroke,stroke_fill=(20,12,30)); return np.array(im)
@lru_cache(None)
def ctxt(s):
    hl=s.startswith('*'); parts=[]
    for w in s.split(' '):
        if w.startswith('*'): hl=True; w=w[1:]
        parts.append((w,hl))
    size=104
    while True:
        f=ImageFont.truetype(FP,size); full=' '.join(w for w,_ in parts); b=f.getbbox(full,stroke_width=12); wd=int(b[2]-b[0])+22*(len(parts)-1)
        if wd<=860: break
        size-=4
    im=Image.new('RGBA',(wd+30,int(b[3]-b[1])+8)); d=ImageDraw.Draw(im); x=-b[0]+4
    for i,(w,h) in enumerate(parts):
        ww=w+(' ' if i<len(parts)-1 else ''); d.text((x,-b[1]+4),ww,font=f,fill=YEL if h else INK,stroke_width=12,stroke_fill=(20,12,30)); x+=f.getlength(ww)+22
    return np.array(im)
def put(F,im,cx,cy,k=1):
    if k!=1: im=cv2.resize(im,None,fx=k,fy=k)
    h,w=im.shape[:2]; x=int(cx-w/2); y=int(cy-h/2); x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    s=im[y0-y:y1-y,x0-x:x1-x]; a=s[...,3:].astype(np.uint16); d=F[y0:y1,x0:x1]; d[:]=((s[...,:3]*a+d*(255-a))//255).astype(np.uint8)
pop=lambda t:1 if t>.14 else .78+.3*(t/.09) if t<.09 else 1.08-.08*(t-.09)/.05
ease=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def caption(F,t):
    cur=[c for c in caps if c[0]<=t]
    if not cur: return
    a,b,s=cur[-1]
    if t>b+.35: return
    put(F,ctxt(s),W//2,1320,pop(t-a))
sh=lambda c,k:tuple(int(min(255,v*k)) for v in c)
P=lambda pts:np.array([[int(round(x)),int(round(y))] for x,y in pts],np.int32)
# ---------- fundo: degradê roxo com faíscas lentas
GRAD=np.zeros((LH,LW,3),np.uint8)
for y in range(LH): GRAD[y]=[int(16+14*y/LH),int(10+4*y/LH),int(34+22*y/LH)]
SPK=[(random.Random(k).random()*LW,random.Random(k+99).random()*300,random.Random(k+7).random()) for k in range(40)]
def bg(L,t):
    L[:]=GRAD
    for x,y,p in SPK:
        yy=(y-t*6*(.5+p))%300; b=.5+.5*math.sin(t*3+p*20)
        if b>.3: L[int(yy),int(x)]=sh(GOLD if p>.6 else CY,.4+.6*b)
# ---------- tabuleiro isometrico 3x3; zona = diagonal gx
OX,OY,TW,TH=135,165,76,38
ZC=[PUR,GOLD,CY]
def sym(L,cx,cy,k,c,s=1.):
    if k==0: cv2.ellipse(L,(int(cx),int(cy)),(int(9*s),int(4.5*s)),0,0,360,c,2,cv2.LINE_4)
    elif k==1: cv2.polylines(L,[P([(cx,cy-5*s),(cx+9*s,cy+4*s),(cx-9*s,cy+4*s)])],True,c,2,cv2.LINE_4)
    else: cv2.polylines(L,[P([(cx-10*s+q*2.5*s,cy+math.sin(q*1.2)*3*s) for q in range(9)])],False,c,2,cv2.LINE_4)
def tile(L,cx,cy,col,h=8,sq=1.,k=None):
    th=TH*sq; tw=TW
    top=[(cx,cy-th/2),(cx+tw/2,cy),(cx,cy+th/2),(cx-tw/2,cy)]
    cv2.fillPoly(L,[P([(cx-tw/2,cy),(cx,cy+th/2),(cx,cy+th/2+h),(cx-tw/2,cy+h)])],sh(col,.55),cv2.LINE_4)
    cv2.fillPoly(L,[P([(cx+tw/2,cy),(cx,cy+th/2),(cx,cy+th/2+h),(cx+tw/2,cy+h)])],sh(col,.38),cv2.LINE_4)
    cv2.fillPoly(L,[P(top)],col,cv2.LINE_4)
    cv2.polylines(L,[P(top)],True,sh(col,1.35),1,cv2.LINE_4)
    if k is not None and sq>.3: sym(L,cx,cy,k,sh(col,.45),sq)
def tc(gx,gy): return OX+(gx-gy)*TW/2, OY+(gx+gy)*TH/2
def board(L,t,colf,lift=lambda gx,gy:0,sqf=lambda gx,gy:1.,symf=None,oy=0):
    for s in range(5):
        for gx in range(3):
            gy=s-gx
            if 0<=gy<3:
                x,y=tc(gx,gy); c=colf(gx,gy); tile(L,x,y+oy-lift(gx,gy),c,8,sqf(gx,gy),symf(gx,gy) if symf else None)
def card(L,x,y,c=PUR,glow=0,face=True):  # base em (x,y)
    w,h=22,32
    if glow>0: cv2.rectangle(L,(int(x-w/2-2),int(y-h-2)),(int(x+w/2+2),int(y+2)),sh(GOLD,.5+.5*glow),-1)
    cv2.rectangle(L,(int(x-w/2+2),int(y-h+2)),(int(x+w/2+2),int(y+2)),DARK,-1)
    cv2.rectangle(L,(int(x-w/2),int(y-h)),(int(x+w/2),int(y)),sh(c,.6),-1)
    cv2.rectangle(L,(int(x-w/2),int(y-h)),(int(x+w/2),int(y)),GOLD,1)
    if face: cv2.fillPoly(L,[P([(x,y-h/2-6),(x+5,y-h/2),(x,y-h/2+6),(x-5,y-h/2)])],CY,cv2.LINE_4)
def deck(L,x,y,n=5,glow=0):
    for q in range(n): card(L,x-q*2+(n-1),y-q*3+(n-1)*1.5,glow=glow if q==n-1 else 0)
def trophy(L,x,y,c,crack=0.):
    cv2.fillPoly(L,[P([(x-14,y-26),(x+14,y-26),(x+10,y-10),(x+3,y-6),(x+3,y+2),(x+9,y+6),(x-9,y+6),(x-3,y+2),(x-3,y-6),(x-10,y-10)])],c,cv2.LINE_4)
    cv2.ellipse(L,(int(x-15),int(y-19)),(5,6),0,90,270,c,2,cv2.LINE_4); cv2.ellipse(L,(int(x+15),int(y-19)),(5,6),0,-90,90,c,2,cv2.LINE_4)
    if crack>0:
        pts=[(x-2,y-26),(x+3,y-20),(x-3,y-15),(x+2,y-9),(x-1,y-4)]
        n=max(2,int(len(pts)*min(1,crack)+.99)); cv2.polylines(L,[P(pts[:n])],False,DARK,2,cv2.LINE_4)
def arrowv(L,x,y,up,c):
    if up: cv2.fillPoly(L,[P([(x,y-10),(x+8,y),(x-8,y)])],c,cv2.LINE_4); cv2.rectangle(L,(int(x-3),int(y)),(int(x+3),int(y+9)),c,-1)
    else: cv2.fillPoly(L,[P([(x,y+10),(x+8,y),(x-8,y)])],c,cv2.LINE_4); cv2.rectangle(L,(int(x-3),int(y-9)),(int(x+3),int(y)),c,-1)
def zcol(p,flip=None):  # cor/simbolo da zona gx no estado p
    return lambda gx,gy: ZC[(gx+p)%3]
def rot(lt,t0,dur,p0):  # rotação com virada escalonada por casa
    def st(gx,gy):
        f=(lt-t0-(gx+gy)*.06)/dur
        f=min(1,max(0,f)); return f
    colf=lambda gx,gy: ZC[(gx+p0+(1 if st(gx,gy)>=.5 else 0))%3]
    sqf=lambda gx,gy: max(.12,abs(math.cos(math.pi*st(gx,gy))))
    symf=lambda gx,gy: (gx+p0+(1 if st(gx,gy)>=.5 else 0))%3 if gy==1 else None
    return colf,sqf,symf
def scene(t):
    i=max(j for j in range(7) if B[j]<=t); lt=t-B[i]; L=np.empty((LH,LW,3),np.uint8); hud=[]; bg(L,t)
    cx,cy=tc(1,1)
    if i==0:
        board(L,t,zcol(0),symf=lambda gx,gy:gx if gy==1 else None)
        g=ease(lt/.5); deck(L,cx,cy-120*(1-g)+2,glow=.5+.5*math.sin(t*8))
        a=ease((lt-1.0)/.4); 
        if a>0:
            cr=(lt-2.0)/.5; drop=max(0,(lt-2.6))*80
            trophy(L,cx,cy-70+drop,sh(GOLD,1 if cr<0 else .8) if a>=1 else sh(GOLD,a),max(0,cr))
            if lt>2.1: hud.append(('?',W//2+170,520,YEL))
        hud.append(('*MELHOR DECK',W//2,1150,YEL))
    elif i==1:
        grayf=lambda gx,gy: sh(GRY,.8+.1*((gx+gy)%2))
        board(L,t,grayf)
        per=1.35; n=int(lt/per)+1; f=(lt%per)/per; g=ease(f/.6)
        x0,y0=30,118; x=x0+(cx-x0)*g; y=y0+(cy-y0)*g-math.sin(math.pi*g)*40
        for q in range(12):  # rastro identico, sempre o mesmo
            s=q/11; xx=x0+(cx-x0)*s; yy=y0+(cy-y0)*s-math.sin(math.pi*s)*40
            if q%2==0: cv2.rectangle(L,(int(xx),int(yy)),(int(xx+1),int(yy+1)),sh(GRY,1.6),-1)
        deck(L,x0,y0,3); card(L,x,y)
        hud=[(f'PARTIDA {n}',W//2,400,INK),('*PREVISÍVEL',W//2,1150,sh(GRY,1.9))]
        if lt>3.4: hud[1]=('*SEMPRE IGUAL',W//2,1150,sh(GRY,1.9))
    elif i==2:
        def lift(gx,gy):
            g=ease((lt-.15-(gx+gy)*.14)/.35); return 14*math.sin(math.pi*g)
        def colf(gx,gy):
            g=(lt-.15-(gx+gy)*.14)/.35; return ZC[gx] if g>.5 else sh(GRY,.8+.1*((gx+gy)%2))
        symf=lambda gx,gy: gx if gy==1 and (lt-.15-(gx+gy)*.14)/.35>.5 else None
        board(L,t,colf,lift,symf=symf)
        hud=[('*CENÁRIO = MECÂNICA',W//2,1150,YEL)]
    elif i==3:
        mid=T[3][0]+ (T[3][1]-T[3][0])*.5-B[3]
        colf,sqf,symf=rot(lt,mid,.35,0)
        board(L,t,colf,sqf=sqf,symf=symf)
        if lt<mid:
            for gx in range(3):
                x,y=tc(gx,1); k=ease((lt-.2-gx*.35)/.25)
                if k>0: put_dot=None; cv2.circle(L,(int(x),int(y-30)),int(3+2*k),ZC[gx],-1,cv2.LINE_4); sym(L,x,y-44,gx,ZC[gx],k)
        hud=[('3 ZONAS',W//2,400,INK)] if lt<mid else [('MUDOU!',W//2,400,YEL)]
    elif i==4:
        mid=(T[4][1]-T[4][0])*.45+.07
        colf,sqf,symf=rot(lt,mid,.35,1)  # dourado em gx=0, vira ciano
        board(L,t,colf,sqf=sqf,symf=symf)
        ax,ay=tc(0,1); card(L,ax,ay+2)
        if lt<mid+.2: arrowv(L,ax+26,ay-36+math.sin(t*8)*2,True,GRN); hud=[('TURNO 1',W//2,400,INK),('*VANTAGEM',W//2,1150,GRN)]
        else: arrowv(L,ax+26,ay-36,False,GRY); hud=[('TURNO 2',W//2,400,INK),('*NÃO SERVE',W//2,1150,sh(GRY,1.7))]
    elif i==5:
        colf=zcol(2); board(L,t,colf,symf=lambda gx,gy:(gx+2)%3 if gy==1 else None)
        tx,ty=tc(2,1)  # dourado agora no gx=2
        sx,sy=tc(0,1); g=ease((lt-.5)/.7)
        x=sx+(tx-sx)*g; y=sy+(ty-sy)*g-math.sin(math.pi*g)*26
        card(L,x,y+2)
        if g>=1: arrowv(L,tx+26,ty-36+math.sin(t*8)*2,True,GRN)
        hud=[('*ADAPTE-SE',W//2,1150,YEL)]
        if 1.4<lt<3.7: hud.append(('SUB',0,0,0))
    elif i==6:
        n=4; per=(B[7]-B[6]-.8)/n; k=min(n-1,int(lt/per)); f=(lt-k*per)/per
        if lt<n*per:
            colf,sqf,symf=rot(f,.45,.3,k+2)
            board(L,t,colf,sqf=sqf,symf=symf); deck(L,30,118,3)
            hud=[(f'JORNADA {k+1}',W//2,400,INK),('*MESMO DECK',W//2,1150,YEL)]
        else:
            g=ease((lt-n*per)/.6)
            board(L,t,zcol(0),symf=lambda gx,gy:gx if gy==1 else None)
            deck(L,cx,cy-120*g+2,glow=.5); hud=[('*MELHOR DECK',W//2,1150,YEL)] if g>.9 else []
    return L,hud
def frame(t):
    L,hud=scene(t)
    F=cv2.resize(L,(W,H),interpolation=cv2.INTER_NEAREST); F[::4]=(F[::4]*.93).astype(np.uint8)
    for s,x,y,c in hud:
        if s=='SUB':
            put(F,txt('Inscreva-se:',64,YEL,9,1),W//2,130); put(F,txt('um segredo dos games a cada 2 dias',54,INK,9,1),W//2,212); continue
        put(F,txt(s[1:],76,c,9,1) if s[0]=='*' else txt(s,64 if len(s)<10 else 52,c,8),x,y)
    caption(F,t); return F
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='still':
        for a in sys.argv[2:]: cv2.imwrite(f'st_{a}.png',cv2.cvtColor(frame(float(a)),cv2.COLOR_RGB2BGR))
        print('TOT',TOT,'B',[round(b,2) for b in B]); sys.exit()
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p v_tmp.mp4',shell=True,stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(frame(f/FPS).tobytes())
    p.stdin.close(); p.wait()
    mix=np.zeros(int(TOT*SR)+SR,'f4')
    for (a,b),v in zip(T,voz): s=int(a*SR); mix[s:s+len(v)]+=v
    tt=np.arange(len(mix))/SR
    mix+=(sum(np.sin(2*np.pi*f*tt) for f in (110,164.8,220))*.011*(.6+.4*np.sin(2*np.pi*tt/5))).astype('f4')
    def tick(t0,f,d,a):
        s=int(t0*SR); n=int(d*SR); e=np.exp(-np.arange(n)/(n/5)); seg=mix[s:s+n]; seg+=(a*e*np.sin(2*np.pi*f*np.arange(n)/SR))[:len(seg)]
    tick(B[3]+(T[3][1]-T[3][0])*.5+.15,660,.18,.06); tick(B[4]+(T[4][1]-T[4][0])*.45+.25,440,.18,.06)
    for k in range(4): tick(B[6]+.6+k*(B[7]-B[6]-.8)/4,600+k*80,.15,.05)
    mix=mix[:int(TOT*SR)]; mix/=max(1,abs(mix).max()/.95); sf.write('mix.wav',mix,SR)
    subprocess.check_call(f'ffmpeg -v error -y -i v_tmp.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-15:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 192k -movflags +faststart -t {TOT} out.mp4',shell=True)
    print('ok',TOT)
