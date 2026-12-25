# Short 06: labirinto proprio visto de cima, em linhas de neon com brilho, quatro formas geometricas
# que seguem as regras de alvo descritas na narracao. Rodar na pasta com m_0..m_6.wav (say6.py) e ps.ttf.
# Uso: python3 v6.py [still t1 t2 ...]
import numpy as np, cv2, math, random, sys, subprocess, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from collections import deque
W,H,FPS,S=1080,1920,30,4; LW,LH=270,480; SR=24000
BG=(8,6,18); INK=(255,255,255); YEL=(255,214,64); DARK=(16,14,32)
WALL=(150,80,255); WALL2=(34,18,66)
RED=(255,70,70); PNK=(255,120,200); CYA=(70,230,255); ORG=(255,150,40); PLY=(255,255,255)
FP='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
voz=[sf.read(f'm_{i}.wav')[0].astype('f4') for i in range(7)]
T=[];t=.05
for i,v in enumerate(voz): T.append((t,t+len(v)/SR)); t=T[-1][1]+(.22 if i in(0,1) else .14)
TOT=round((T[6][1]+.12)*FPS)/FPS; N=round(TOT*FPS); B=[0]+[T[i][0]-.07 for i in range(1,7)]+[TOT]
CAP=["Os quatro|*fantasmas|do Pac-Man|*não perseguem você|do mesmo jeito",
"*Em 1980,|o criador,|*Toru Iwatani,|contou que|todos atrás de você|em fila|*seria chato.|Cada um|precisava de uma|*personalidade",
"O *vermelho|mira exatamente|*onde você está",
"O *rosa|mira *quatro casas|à sua frente,|para cortar|*o seu caminho",
"O *azul|calcula o alvo|usando a posição|*do vermelho",
"E o *laranja|vem atrás,|mas quando|*chega perto,|*desiste|e volta|para o canto",
"Quatro regras|*simples|parecem um cerco|*combinado.|E é por isso que..."]
caps=[]
for i,((a,b),c) in enumerate(zip(T,CAP)):
    p=c.split('|'); w=[len(x.strip('*'))+3+(3 if x[-1] in ',.:' else 0) for x in p]; s=a
    for x,k in zip(p,w): e=s+(b-a)*k/sum(w); caps.append((s,e,x)); s=e
@lru_cache(None)
def txt(s,size,c,stroke=0,cap=0):
    f=ImageFont.truetype(FP if cap else 'ps.ttf',size); b=f.getbbox(s,stroke_width=stroke)
    im=Image.new('RGBA',(int(b[2]-b[0])+2,int(b[3]-b[1])+2)); ImageDraw.Draw(im).text((-b[0]+1,-b[1]+1),s,font=f,fill=c,stroke_width=stroke,stroke_fill=(10,8,20)); return np.array(im)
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
        ww=w+(' ' if i<len(parts)-1 else ''); d.text((x,-b[1]+4),ww,font=f,fill=YEL if h else INK,stroke_width=12,stroke_fill=(10,8,20)); x+=f.getlength(ww)+22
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
# ---------- labirinto proprio: grade de corredores com alguns trechos fechados
NC,NR,TS,X0,Y0=22,25,9,36,52
OPEN=np.zeros((NR,NC),bool)
for r in range(NR):
    for c in range(NC): OPEN[r,c]=(r%3==0 or c%3==0)
def conn(O):
    st=[(0,0)]; seen={(0,0)}
    while st:
        r,c=st.pop()
        for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
            q=(r+dr,c+dc)
            if 0<=q[0]<NR and 0<=q[1]<NC and O[q] and q not in seen: seen.add(q); st.append(q)
    return len(seen)==O.sum()
rnd=random.Random(6)
for _ in range(60):
    if rnd.random()<.5: r=rnd.randrange(1,8)*3; c=rnd.randrange(0,7)*3; cells=[(r,c+1),(r,c+2)]
    else: r=rnd.randrange(0,8)*3; c=rnd.randrange(1,7)*3; cells=[(r+1,c),(r+2,c)]
    O=OPEN.copy()
    for q in cells: O[q]=False
    deg=lambda rr,cc:sum(1 for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)) if 0<=rr+dr<NR and 0<=cc+dc<NC and O[rr+dr,cc+dc])
    if conn(O) and all(deg(rr,cc)>=2 for rr in range(NR) for cc in range(NC) if O[rr,cc]) and (OPEN.sum()-O.sum())<=24: OPEN=O
DIRS={'U':(0,-1),'D':(0,1),'L':(-1,0),'R':(1,0)}
REV={'U':'D','D':'U','L':'R','R':'L'}
def isopen(c,r): return 0<=c<NC and 0<=r<NR and OPEN[r,c]
def px(c,r): return X0+c*TS+TS/2, Y0+r*TS+TS/2
def bfs(a,b):
    prev={a:None}; q=deque([a])
    while q:
        u=q.popleft()
        if u==b: break
        for d,(dc,dr) in DIRS.items():
            v=(u[0]+dc,u[1]+dr)
            if isopen(*v) and v not in prev: prev[v]=u; q.append(v)
    p=[b]
    while prev[p[-1]] is not None: p.append(prev[p[-1]])
    return p[::-1]
# rota do jogador: volta pelo labirinto
WP=[(0,0),(9,0),(9,9),(21,9),(21,24),(12,24),(12,15),(0,15),(0,0)]
ROUTE=[]
for a,b in zip(WP,WP[1:]): ROUTE+=bfs(a,b)[:-1]
def player_at(t,off,v=4.6):
    s=(t*v+off)%len(ROUTE); i=int(s); f=s-i; a=ROUTE[i]; b=ROUTE[(i+1)%len(ROUTE)]
    d=[k for k,(dc,dr) in DIRS.items() if (a[0]+dc,a[1]+dr)==b]; d=d[0] if d else 'R'
    return (a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f), a, d
CORNER={'R':(NC+1,-3),'P':(-2,-3),'C':(NC+1,NR+2),'O':(-2,NR+2)}
def target(k,pt,pd,red,mode,ghost):
    dc,dr=DIRS[pd]
    if mode=='fila' or k=='R': return pt
    if k=='P':
        tx,ty=pt[0]+4*dc,pt[1]+4*dr
        return (tx,ty)
    if k=='C':
        pv=(pt[0]+2*dc,pt[1]+2*dr); return (2*pv[0]-red[0],2*pv[1]-red[1])
    if k=='O':
        d=math.hypot(ghost[0]-pt[0],ghost[1]-pt[1]); return pt if d>8 else CORNER['O']
# simulacao por cena: estado inicial proprio, passo fixo
def simulate(dur,start,off,mode,v=3.9,dt=1/120,t0=0):
    G={k:{'a':s,'d':d,'f':0.} for k,(s,d) in start.items()}; out=[]; n=int(dur/dt)+2; tr={k:[] for k in G}
    for i in range(n):
        t=i*dt+t0; _,pt,pd=player_at(t,off)
        snap={}
        for k,g in G.items():
            g['f']+=v*dt
            while g['f']>=1:
                g['f']-=1; dc,dr=DIRS[g['d']]; g['a']=(g['a'][0]+dc,g['a'][1]+dr)
                red=G['R']['a'] if 'R' in G else pt
                tg=target(k,pt,pd,red,mode(t) if callable(mode) else mode,g['a'])
                opts=[d for d,(dc,dr) in DIRS.items() if d!=REV[g['d']] and isopen(g['a'][0]+dc,g['a'][1]+dr)] or [REV[g['d']]]
                order='URDL'.index
                g['d']=min(opts,key=lambda d:(math.hypot(g['a'][0]+DIRS[d][0]-tg[0],g['a'][1]+DIRS[d][1]-tg[1]),'ULDR'.index(d)))
            dc,dr=DIRS[g['d']]; snap[k]=(g['a'][0]+dc*g['f'],g['a'][1]+dr*g['f'],g['a'])
        if i%4==0: out.append(snap)
    return out  # amostras a cada 1/30 s
SC=[]
def startpos(): return {'R':((21,0),'L'),'P':((21,24),'U'),'C':((0,24),'R'),'O':((12,12),'U')}
SC.append(dict(off=6,mode='real',st=startpos()))
LAG={"R":4,"P":8,"C":12,"O":16}; QT=6.0
def qpos(lt,off,k): return player_at(lt,off-LAG[k])
def qstart(off):
    st={}
    for k in LAG:
        _,a,d=qpos(QT,off,k); st[k]=(a,d)
    return st
SC.append(dict(off=40,mode='real',st=qstart(40),t0=QT))
SC.append(dict(off=12,mode='real',st={'R':((15,15),'U'),'P':((0,24),'R'),'C':((21,24),'L'),'O':((3,3),'D')}))
SC.append(dict(off=75,mode='real',st={'R':((21,24),'U'),'P':((12,21),'U'),'C':((0,24),'R'),'O':((0,3),'D')}))
SC.append(dict(off=20,mode='real',st={'R':((3,12),'R'),'P':((0,24),'U'),'C':((15,24),'L'),'O':((21,0),'L')}))
SC.append(dict(off=44,mode='real',st={'R':((21,0),'L'),'P':((21,24),'U'),'C':((0,0),'R'),'O':((11,18),'L')}))
SC.append(dict(off=6,mode='real',st={'R':((12,3),'L'),'P':((21,3),'L'),'C':((21,15),'U'),'O':((3,21),'U')}))
for i,s in enumerate(SC): s['sim']=simulate(B[i+1]-B[i]+.2,s['st'],s['off'],s['mode'],t0=s.get('t0',0))
# cena 5 roteirizada: jogador devagar no alto, laranja com a regra real (longe: persegue; a 8 casas ou menos: canto)
def p5(t): x=3+min(6,1.4*t); return (x,3.0),(int(x),3),'R'
def sim5(st,d,v=4.2,dt=1/120,dur=4.6):
    a=st;f=0.;out=[]
    for i in range(int(dur/dt)+2):
        t=i*dt; _,pt,_=p5(t); f+=v*dt
        while f>=1:
            f-=1; a=(a[0]+DIRS[d][0],a[1]+DIRS[d][1])
            dd=math.hypot(a[0]-pt[0],a[1]-pt[1]); tg=pt if dd>8 else CORNER['O']
            opts=[q for q,(dc,dr) in DIRS.items() if q!=REV[d] and isopen(a[0]+dc,a[1]+dr)] or [REV[d]]
            d=min(opts,key=lambda q:(math.hypot(a[0]+DIRS[q][0]-tg[0],a[1]+DIRS[q][1]-tg[1]),'ULDR'.index(q)))
        if i%4==0: out.append((a[0]+DIRS[d][0]*f,a[1]+DIRS[d][1]*f,a))
    return out
S5O=sim5((21,9),'L')
for j in range(len(SC[5]['sim'])): SC[5]['sim'][j]['O']=S5O[min(j,len(S5O)-1)]
SC[5]['ent']=next(j for j,q in enumerate(S5O) if math.hypot(q[2][0]-p5(j/30)[1][0],q[2][1]-p5(j/30)[1][1])<=8)/30
COL={'R':RED,'P':PNK,'C':CYA,'O':ORG}
# ---------- desenho
def wallimg():
    L=np.zeros((LH,LW,3),np.uint8); E=np.zeros((LH,LW,3),np.uint8)
    for r in range(-1,NR+1):
        for c in range(-1,NC+1):
            if not isopen(c,r):
                x,y=X0+c*TS,Y0+r*TS
                if -1<c<NC and -1<r<NR or True: cv2.rectangle(L,(x,y),(x+TS-1,y+TS-1),WALL2,-1)
    M=np.zeros((LH,LW),np.uint8)
    for r in range(NR):
        for c in range(NC):
            if OPEN[r,c]: x,y=X0+c*TS,Y0+r*TS; M[y:y+TS,x:x+TS]=255
    k=cv2.dilate(M,np.ones((3,3),np.uint8))-M; E[k>0]=WALL
    L[:Y0-TS]=0; L[Y0+(NR+1)*TS:]=0; L[:, :X0-TS]=0; L[:, X0+(NC+1)*TS:]=0
    return L,E
WL,WE=wallimg()
def shape(L,k,x,y,s,col,ang=0):
    if k=='R': P=[(0,-1.15),(1.05,.85),(-1.05,.85)]
    elif k=='P': P=[(0,-1.2),(1,0),(0,1.2),(-1,0)]
    elif k=='C': P=[(math.cos(a*math.pi/3+ang),math.sin(a*math.pi/3+ang)) for a in range(6)]
    else: P=[(-.9,-.9),(.9,-.9),(.9,.9),(-.9,.9)]
    pts=np.array([[x+s*a,y+s*b] for a,b in P],np.int32); cv2.fillPoly(L,[pts],col,cv2.LINE_4)
def star(L,x,y,s,col):
    pts=[]
    for q in range(8):
        r=s if q%2==0 else s*.38; a=q*math.pi/4-math.pi/2
        pts.append([x+r*math.cos(a),y+r*math.sin(a)])
    cv2.fillPoly(L,[np.array(pts,np.int32)],col,cv2.LINE_4)
def cross(L,x,y,s,col):
    cv2.circle(L,(int(x),int(y)),s,col,1,cv2.LINE_4)
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)): cv2.line(L,(int(x+dx*(s-3)),int(y+dy*(s-3))),(int(x+dx*(s+3)),int(y+dy*(s+3))),col,1,cv2.LINE_4)
def dashed(L,a,b,col,seg=4,ph=0):
    n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/seg))
    for q in range(n):
        if (q+ph)%2: continue
        u,v=q/n,(q+1)/n
        cv2.line(L,(int(a[0]+(b[0]-a[0])*u),int(a[1]+(b[1]-a[1])*u)),(int(a[0]+(b[0]-a[0])*v),int(a[1]+(b[1]-a[1])*v)),col,1,cv2.LINE_4)
def dim(c,k): return tuple(int(x*k) for x in c)
def scene(t):
    i=max(j for j in range(7) if B[j]<=t); lt=t-B[i]; sc=SC[i]; sim=sc['sim']
    t0=sc.get('t0',0)
    if i==1:
        Q=[{k:(*qpos(u/30,sc['off'],k)[0],None) for k in LAG} for u in range(int(QT*30)+1)]; sim=Q+sim
    fi=min(len(sim)-1,int(lt*30))
    L=WL.copy(); E=WE.copy(); hud=[]
    pp,pt,pd=player_at(lt,sc['off']) if i!=5 else p5(lt)
    focus={0:'RPCO',1:'RPCO',2:'R',3:'P',4:'C',5:'O',6:'RPCO'}[i]
    if i==4: focus='CR'
    # rastros
    for k in 'RPCO':
        on=k in focus; c=COL[k] if on else dim(COL[k],.25)
        pts=[px(*sim[j][k][:2]) for j in range(max(0,fi-14),fi+1)]
        for q in range(1,len(pts)):
            a=q/len(pts); cv2.line(E,(int(pts[q-1][0]),int(pts[q-1][1])),(int(pts[q][0]),int(pts[q][1])),dim(c,.55*a),2,cv2.LINE_4)
    P=px(*pp); dc,dr=DIRS[pd]
    if i==2 and lt>.4:
        cross(E,*P,7+int(2*math.sin(lt*10)),YEL); g=sim[fi]['R']; dashed(E,px(*g[:2]),P,RED,4,int(lt*12))
    if i==3 and lt>.5:
        n=min(4,int((lt-.5)/.35)+1)
        for q in range(1,n+1):
            x,y=px(pt[0]+q*dc,pt[1]+q*dr); cv2.rectangle(E,(int(x-3),int(y-3)),(int(x+3),int(y+3)),PNK,1)
        if n==4:
            x,y=px(pt[0]+4*dc,pt[1]+4*dr); cross(E,x,y,7+int(2*math.sin(lt*10)),YEL); dashed(E,px(*sim[fi]['P'][:2]),(x,y),PNK,4,int(lt*12))
        if n==4:
            x,y=px(pt[0]+4*dc,pt[1]+4*dr); hud.append(('+4',int(min(max(x,40),200)*S),int(y*S)-56,PNK))
    if i==4 and lt>.3:
        rd=sim[fi]['R'][2]; pv=(pt[0]+2*dc,pt[1]+2*dr); tg=(2*pv[0]-rd[0],2*pv[1]-rd[1])
        a=px(*rd); b=px(*pv); c=px(*tg); g=ease((lt-.3)/1.2)
        dashed(E,a,(a[0]+(b[0]-a[0])*min(1,2*g),a[1]+(b[1]-a[1])*min(1,2*g)),RED,4,int(lt*12))
        c=(min(max(c[0],X0),X0+NC*TS-4),min(max(c[1],Y0),Y0+NR*TS))
        if g>.5: dashed(E,b,(b[0]+(c[0]-b[0])*(2*g-1),b[1]+(c[1]-b[1])*(2*g-1)),CYA,4,int(lt*12))
        cv2.circle(E,(int(b[0]),int(b[1])),2,YEL,-1)
        if g>=1:
            cx,cy=min(max(c[0],X0),X0+NC*TS-4),min(max(c[1],Y0),Y0+NR*TS); cross(E,cx,cy,7+int(2*math.sin(lt*10)),YEL)
            dashed(E,px(*sim[fi]['C'][:2]),(cx,cy),CYA,4,int(lt*12))
    if i==5:
        rr=8*TS; on=math.hypot(sim[fi]['O'][0]-pt[0],sim[fi]['O'][1]-pt[1])<=8
        C=np.zeros_like(E); cv2.circle(C,(int(P[0]),int(P[1])),rr,ORG if on else dim(ORG,.6),1,cv2.LINE_4)
        C[:Y0-TS]=0; C[Y0+(NR+1)*TS:]=0; C[:,:X0-TS]=0; C[:,X0+(NC+1)*TS:]=0; E|=C
        if lt>sc.get('ent',9): dashed(E,px(*sim[fi]['O'][:2]),px(0,24),ORG,4,int(lt*12)); cross(E,*px(0,24),6,ORG)
        ent=sc['ent']
        if ent<=lt<ent+1.8: hud.append(('*MENOS DE 8 CASAS',W//2,1200,ORG))
    if i==6:
        g=ease(lt/3.)
        for k in 'RPCO':
            a=px(*sim[fi][k][:2]); dashed(E,a,P,dim(COL[k],.4+.4*g),4,int(lt*12))
        cv2.circle(E,(int(P[0]),int(P[1])),int(40-24*g),YEL,1,cv2.LINE_4)
    # formas
    for k in 'RPCO':
        on=k in focus; x,y=px(*sim[fi][k][:2]); s=7 if on else 5
        if i==1 and lt<QT: on=True; s=6
        if i==0: s=7+int(1.5*math.sin(t*8+'RPCO'.index(k)))
        shape(E,k,x,y,s,COL[k] if on else dim(COL[k],.35),ang=t*2)
    star(E,*P,8,PLY)
    if i==0 and lt<2.6: hud.append(('VOCÊ',int(P[0]*S),int(P[1]*S)-70,INK))
    if i==1 and lt<3.2: hud.append(('1980',W//2,110,YEL))
    if i==1 and QT<=lt: hud.append(('4 REGRAS',W//2,110,YEL))
    if i==5 and .3<lt<2.5: hud.append(('SUB',0,0,0))
    # brilho neon
    glow=cv2.GaussianBlur(E,(0,0),2.4).astype(np.float32)*1.1
    O=np.clip(L.astype(np.float32)+glow,0,255); m=E.max(2)>0; O[m]=E[m]; O=O.astype(np.uint8)
    O=np.maximum(O,np.array(BG,np.uint8))
    return O,hud
def frame(t):
    L,hud=scene(t)
    F=cv2.resize(L,(W,H),interpolation=cv2.INTER_NEAREST); F[::4]=(F[::4]*.9).astype(np.uint8)
    for s,x,y,c in hud:
        if s=='SUB':
            put(F,txt('Inscreva-se:',64,YEL,9,1),W//2,80); put(F,txt('um segredo dos games a cada 2 dias',54,INK,9,1),W//2,160); continue
        if s[0]=='*': put(F,txt(s[1:],76,c,9,1),x,y); continue
        put(F,txt(s,60 if len(s)<6 else 52,c,8,1 if s=='VOCÊ' else 0),x,y)
    caption(F,t)
    if t>TOT-.25:  # emenda do loop
        k=(t-(TOT-.25))/.25; F[:]=(F*(1-k)+frame0()*k).astype(np.uint8)
    return F
@lru_cache(None)
def _f0(): return frame(0)
def frame0(): return _f0()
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
    mix+=(sum(np.sin(2*np.pi*f*tt) for f in (110,164.8,220))*.011*(.6+.4*np.sin(2*np.pi*tt/3))).astype('f4')
    beat=(np.sin(2*np.pi*55*tt)*np.exp(-((tt%.5)/.08))*.05).astype('f4'); mix+=beat
    mix=mix[:int(TOT*SR)]; mix/=max(1,abs(mix).max()/.95); sf.write('mix.wav',mix,SR)
    subprocess.check_call(f'ffmpeg -v error -y -i v_tmp.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-15:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 192k -movflags +faststart -t {TOT} out.mp4',shell=True)
    print('ok',TOT)
