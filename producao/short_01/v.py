import numpy as np, cv2, math, random, sys, subprocess, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
random.seed(7)
W,H,FPS,S=1080,1920,30,4; LW,LH=270,480; SR=48000
BG=(13,12,34); INK=(236,240,255); YEL=(255,214,64); RED=(255,77,94); GRN=(76,232,146); CY=(82,196,255); PUR=(178,120,255); DIM=(48,46,92); MID=(88,86,150)
# ---------- voz e tempos
voz=[sf.read(f'../tts/alex_{i}.wav')[0] for i in range(8)]
T=[];t=0.05
for i,v in enumerate(voz): T.append((t,t+len(v)/24000)); t=T[-1][1]+(.24 if i in(0,5) else .14)
TOT=round((T[7][1]+.1)*FPS)/FPS; N=round(TOT*FPS)
B=[0]+[T[i][0]-.07 for i in range(1,8)]+[TOT]   # inicio das cenas
CAP=["A mecânica|*mais famosa|de Space Invaders|nasceu de uma|*limitação","*Em 1978,|o processador|do fliperama|*sofria|para desenhar|*55 alienígenas|na tela","Com a tropa|inteira viva,|tudo andava|*devagar","Só que, a cada|inimigo destruído,|*sobrava menos|coisa para|desenhar","E o resto da tropa|*acelerava!","O criador,|*Tomohiro Nishikado,|percebeu que isso|deixava o jogo|*mais tenso|E manteve|*assim","Sem querer,|o jogo ganhou|uma curva de|*dificuldade","E foi|assim que..."]
caps=[]
for (a,b),c in zip(T,CAP):
    p=c.split('|'); w=[len(x.strip('*'))+2+(9 if '1978' in x else 6 if '55' in x else 0)+(3 if x[-1]==',' else 0) for x in p]; s=a
    for x,k in zip(p,w): e=s+(b-a)*k/sum(w); caps.append((s,e,x.strip('*'),x[0]=='*')); s=e
# ---------- sprites originais
SP=[["..#.....#..","...#...#...",".#########.","##..###..##","###########",".#.#####.#.","#..#...#..#","..##...##.."],
["....###....","..#######..",".####.####.",".##..#..##.",".#########.","...#.#.#...","..#.#.#.#..",".#.......#."],
[".#.......#.","..#######..",".##.###.##.","###########","#.#######.#","#.#.....#.#","..##...##..",".##.....##."]]
def mask(r): return np.array([[c=='#' for c in l] for l in r])
A=[]
for r in SP:
    m=mask(r); n=m.copy(); n[6:]=np.roll(m[6:],1,1)|np.roll(m[6:],-1,1); n[6:]&=~m[6:]; A.append((m,n))
SHIP=mask(["......#......","......#......",".....###.....",".###########.","#############","#############","##.#######.##"])
BOOM=mask(["#...#...#..",".#..#..#...","...........","##.......##","...........",".#..#..#...","#...#...#.."])
COL=[PUR,CY,CY,GRN,GRN]; KIND=[1,0,0,2,2]
def blit(L,m,x,y,c,z=1):
    if z>1: m=np.kron(m,np.ones((z,z),bool))
    x=int(round(x));y=int(round(y));h,w=m.shape
    x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,LW),min(y+h,LH)
    if x1>x0 and y1>y0: L[y0:y1,x0:x1][m[y0-y:y1-y,x0-x:x1-x]]=c
def R(L,x,y,w,h,c): L[max(0,int(y)):max(0,int(y+h)),max(0,int(x)):max(0,int(x+w))]=c
stars=[(random.randrange(LW),random.randrange(LH),random.choice([.15,.3,.5]),random.random()*6) for _ in range(90)]
def base(t,tint=0):
    L=np.empty((LH,LW,3),np.uint8); L[:]=tuple(int(a+(b-a)*tint) for a,b in zip(BG,(58,10,34)))
    for x,y,s,p in stars:
        ph=2*math.pi*t/TOT*round(3+p)+p
        v=.55+.45*math.sin(ph); L[y,x]=[int(BG[i]+(INK[i]-BG[i])*s*v) for i in range(3)]
    return L
SND=[]  # (t,tipo,param)
class Sim:
    """Como no arcade: um alien se move por quadro de 60 Hz; menos aliens, volta mais rapida."""
    def __init__(s,t0,y=86):
        s.al=[[27+c*18.5,y+r*17,r,0] for r in range(4,-1,-1) for c in range(11)]
        s.cur=0;s.d=2;s.drop=0;s.ship=128;s.boom=[];s.beam=[];s.t=t0;s.nt=0;s.ls=-9;s.target=None
    def step(s,t):
        s.t=t
        for _ in range(2):
            if not s.al: return
            if s.cur>=len(s.al):
                s.cur=0; xs=[a[0] for a in s.al]
                if s.drop: s.drop=0
                elif max(xs)>LW-24 and s.d>0 or min(xs)<12 and s.d<0: s.d=-s.d; s.drop=5
                if t-s.ls>.13: SND.append((t,'m',s.nt%4)); s.nt+=1; s.ls=t
            a=s.al[s.cur]; a[0]+=0 if s.drop else s.d; a[1]+=s.drop if a[1]<225 else 0; a[3]^=1; s.cur+=1
        s.boom=[b for b in s.boom if t-b[2]<.2]; s.beam=[b for b in s.beam if t-b[2]<.07]
        tx=(s.target or 128)
        s.ship+=(tx-s.ship)*.45
    def kill(s,t):
        if not s.al: return
        # alien mais baixo da coluna sorteada
        a=random.choice(s.al); c=[b for b in s.al if abs(b[0]-a[0])<9]; a=max(c,key=lambda b:b[1])
        i=s.al.index(a); s.al.pop(i); s.cur-= i<s.cur
        s.target=s.ship=a[0]-1; s.boom.append((a[0],a[1],t,COL[a[2]])); s.beam.append((a[0]+5,a[1]+8,t)); SND.append((t,'k',len(s.al)))
    def draw(s,L,ship=True):
        for x,y,r,f in s.al: blit(L,A[KIND[r]][f],x,y,COL[r])
        for x,y,t,c in s.boom: blit(L,BOOM,x,y,INK if s.t-t<.07 else c)
        for x,y,t in s.beam: R(L,x,y,1,385-y,YEL)
        if ship: blit(L,SHIP,s.ship,386,INK); R(L,18,398,LW-36,1,MID)
# ---------- texto
@lru_cache(None)
def txt(s,size,c,stroke=0,cap=0):
    f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf' if cap else 'ps.ttf',size if cap else int(size*.62)//8*8); b=f.getbbox(s,stroke_width=stroke)
    im=Image.new('RGBA',(b[2]-b[0]+2,b[3]-b[1]+2)); ImageDraw.Draw(im).text((-b[0]+1,-b[1]+1),s,font=f,fill=c,stroke_width=stroke,stroke_fill=(8,7,22))
    return np.array(im)
def put(F,im,cx,cy,k=1,anchor='c'):
    if k!=1: im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR)
    h,w=im.shape[:2]; x=int({'c':cx-w/2,'l':cx,'r':cx-w}[anchor]); y=int(cy-h/2)
    x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0:return
    s=im[y0-y:y1-y,x0-x:x1-x]; a=s[...,3:].astype(np.uint16); d=F[y0:y1,x0:x1]
    d[:]=((s[...,:3]*a+d*(255-a))//255).astype(np.uint8)
def pop(t): return 1 if t>.14 else .75+.35*(t/.09) if t<.09 else 1.1-.1*(t-.09)/.05
def caption(F,t):
    for a,b,s,hl in caps:
        if a<=t<b+.12 and not any(a2<=t and a2>a for a2,*_ in caps):
            if s=='limitação': return
            size=170 if '1978' in s else 112
            while txt(s,size,INK,12,1).shape[1]>900: size-=4
            put(F,txt(s,size,YEL if hl else INK,12,1),W//2,1310,pop(t-a))
def bar(L,x,y,w,v,c):
    R(L,x-2,y-2,w+4,12,MID);R(L,x-1,y-1,w+2,10,BG); n=int(w/5); 
    for i in range(round(n*v)): R(L,x+i*5,y,4,8,c)
def hud(L,n): 
    v=n/55; c=RED if v>.7 else YEL if v>.3 else GRN
    bar(L,150,62,80,max(.06,v),c); return c
def hudt(F,n,c): put(F,txt(f'ALIENS {n:02d}',52,INK),80,262,1,'l'); put(F,txt('CPU',52,c),572,262,1,'r')
# ---------- cenarios
def cabinet():
    L=np.zeros((LH,LW,3),np.uint8); M=np.zeros((LH,LW),bool); P=Image.fromarray(L); d=ImageDraw.Draw(P)
    d.polygon([(78,70),(192,70),(198,100),(190,112),(190,200),(206,222),(206,244),(196,252),(196,392),(74,392),(74,252),(64,244),(64,222),(80,200),(80,112),(72,100)],fill=(44,40,104))
    d.rectangle([80,76,190,98],fill=YEL); d.rectangle([84,80,186,94],fill=(200,60,90))
    d.rectangle([86,112,184,200],fill=(20,18,50)); d.rectangle([92,118,178,194],fill=(4,6,16))
    d.polygon([(80,204),(190,204),(204,224),(66,224)],fill=(70,64,150)); d.rectangle([66,225,204,232],fill=(30,27,74))
    d.rectangle([96,206,98,214],fill=INK); d.rectangle([94,203,100,207],fill=RED)
    for x,c in((140,RED),(154,YEL),(168,CY)): d.ellipse([x,210,x+8,217],fill=c)
    d.rectangle([112,270,158,330],fill=(30,27,74)); 
    for x in(120,142): d.rectangle([x,284,x+8,300],fill=(10,9,28)); d.rectangle([x+3,287,x+4,296],fill=YEL)
    d.rectangle([74,384,196,392],fill=(24,22,60)); return np.array(P)
CAB=cabinet(); CM=CAB.any(2)
sA=Sim(0); sB=Sim(0,y=92)
def chip(L,t,heat):
    x,y,w=85,163,100; c=tuple(int(a+(b-a)*heat) for a,b in zip((60,58,120),(176,40,62))); j=random.choice([-1,0,1]) if heat>.6 else 0; x+=j
    for i in range(9):
        for q in((x-10,y+6+i*10,10,4),(x+w,y+6+i*10,10,4),(x+6+i*10,y-10,4,10),(x+6+i*10,y+w,4,10)): R(L,*q,MID)
    R(L,x,y,w,w,c);R(L,x+5,y+5,w-10,w-10,tuple(int(v*.55) for v in c)); R(L,x+9,y+9,5,5,INK)
    # olhos cansados
    for ex in(x+28,x+60): R(L,ex,y+42,14,12,INK); R(L,ex+5,y+47,5,7,BG); R(L,ex,y+42,14,int(5*heat)+1,c)
    R(L,x+40,y+72,22,3,INK); R(L,x+37,y+75,4,3,INK);R(L,x+61,y+75,4,3,INK)
    if heat>.5:
        for k in range(3):
            p=(t*1.3+k/3)%1; R(L,x+18+k*32,y-14-p*34,4,4,(150,140,180)); R(L,x+w+3+k*3,y+20+p*40,3,5,CY)
def scene(i,t,F0=None):
    u=t-B[i]; d=B[i+1]-B[i]; tx=[]
    if i in(0,7):
        L=base(t); sA.step(t)
        if i==0 and u>.5 and int(t*FPS)%11==0 and t<3: sA.kill(t)
        sA.draw(L)
        if i==0 and u>T[0][1]-.85-B[0]:
            q=t-(T[0][1]-.85)
            if q<.18: L=np.roll(L,random.choice([-5,4,7]),1)
            L[:]=(L*.4).astype(np.uint8); tx.append((txt('LIMITAÇÃO',150,RED,14),W//2,640,pop(q)))
        return L,tx
    if i==1:
        a=1.95
        if u<a:
            L=base(t); sB.step(t); L[CM]=CAB[CM]; tiny=base(t); sB.draw(tiny,False)
            s=tiny[80:206,14:246][::3,::3][:,:86]; L[126:126+s.shape[0],93:93+s.shape[1]]=s
            z=1+.10*u/a; m=cv2.getRotationMatrix2D((135,160),0,z); L=cv2.warpAffine(L,m,(LW,LH),flags=cv2.INTER_NEAREST)
            return L,[]
        q=(u-a)/(d-a); L=base(t,.35*q); chip(L,t,min(1,q*1.4)); n=min(55,int(q*75))
        for k in range(n):
            r,c=divmod(k,11); blit(L,A[KIND[r]][int(t*4+k)%2],27+c*20,86+r*14,COL[r])
        bar(L,85,281,100,min(1,q*1.35),RED if q>.45 else YEL)
        if n and n%6==0: SND.append((t,'b',n))
        return L,[(txt(f'{n:02d}/55',84,INK,8),W//2,232,1)]
    if i==2: L=base(t); sB.step(t); sB.draw(L); n=55
    if i in(3,4):
        sB.step(t); s=T[3][0]+.7; e=T[4][1]-.5
        p=min(1,max(0,(t-s)/(e-s))); want=55-int(51*p**.85)
        while len(sB.al)>want: sB.kill(t)
        n=len(sB.al); L=base(t,.8*(i==4)*min(1,u*3)); sB.draw(L)
        if i==4: L=np.roll(L,(random.choice([-1,0,1]),random.choice([-1,0,1])),(0,1))
    if i in(2,3,4):
        c=hud(L,n); return L,[('hud',n,c)]+([(txt('LENTO',130,RED,12),W//2,960,pop(t-caps_at('devagar')))] if i==2 and t>caps_at('devagar') else [])
    if i==5:
        L=base(t); k=caps_at('mais tenso'); g=caps_at('E manteve')
        # mesa, monitor com o jogo, caneca
        R(L,45,96,180,132,(60,56,124));R(L,53,104,164,112,(4,6,16));R(L,118,228,34,14,(44,40,104));R(L,92,242,86,6,(44,40,104));R(L,24,248,222,8,(120,78,70))
        R(L,206,234,12,14,RED);R(L,218,237,4,7,RED)
        if u<g-B[5]:
            sp=40+130*min(1,u/(k-B[5])); ph=sp*u/2
            for q in range(3): 
                x=abs((ph+q*26)%196-98); blit(L,A[q%3][int(ph/5)%2],58+x*1.35 if q<3 else 0,118+q*22,COL[(0,1,3)[q]])
            blit(L,SHIP,128,202,INK)
            v=min(1,.12+.88*(max(0,t-T[5][0]-1.6)/(k+.4-T[5][0]-1.6))); bar(L,75,274,120,v,RED if v>.66 else YEL if v>.33 else GRN)
            tx.append((txt('TENSÃO',72,INK,8),W//2,344,1))
        else:
            tx+= [(txt('CORRIGIR?',92,INK),W//2,530,1),(txt('DEIXA ASSIM',70,GRN),W//2,700,pop(max(0,t-g-.25)))] if t>g+.25 else [(txt('CORRIGIR?',92,INK),W//2,530,1)]
            if abs(t-g-.25)<.017: SND.append((t,'ok',0))
        return L,tx
    if i==6:
        L=base(t); x0,y0,w,h=40,262,190,160; R(L,x0,y0-h,2,h,MID);R(L,x0,y0,w,2,MID)
        for k in range(1,5): R(L,x0+2,y0-k*36,w-2,1,DIM)
        p=min(1,u/(d*.82)); f=lambda q:y0-6-(h-24)*q**2.6
        for x in range(int((w-14)*p)): 
            q=x/(w-14); y=f(q); c=GRN if q<.45 else YEL if q<.75 else RED; y2=f(min(1,(x+1)/(w-14))); R(L,x0+3+x,min(y,y2),3,abs(y-y2)+3,c)
        blit(L,A[0][int(t*8)%2],x0+(w-14)*p-6,f(p)-20,INK,1 if p<1 else 1)
        if int(p*14)!=int(max(0,(u-1/FPS))/(d*.82)*14) and p<1: SND.append((t,'c',int(p*14)))
        return L,[(txt('DIFICULDADE',76,INK,8),W//2,300,1)]
def caps_at(s): return next(a for a,b,x,h in caps if s in x)
def frame(i,t):
    L,tx=scene(i,t)
    q=t-B[i]
    if q<.1 and i not in(0,3,4):
        k=(12,6,3)[min(2,int(q*FPS+.01))]; L=cv2.resize(L[k//2::k,k//2::k],(LW,LH),interpolation=cv2.INTER_NEAREST)
    F=cv2.resize(L,(W,H),interpolation=cv2.INTER_NEAREST); F[3::4]=(F[3::4]*.86).astype(np.uint8)
    for x in tx:
        if isinstance(x[0],str): hudt(F,x[1],x[2])
        else: put(F,x[0],x[1],x[2],x[3])
    caption(F,t); return F
# pre-roll: a cena 7 roda antes da cena 0, para o loop fechar
n7=[f for f in range(N) if f/FPS>=B[7]]; pre=[]
for f in n7: pre.append(frame(7,f/FPS))
still='still' in sys.argv; want=[float(x) for x in sys.argv[2:]] if still else []
if not still: p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -colorspace bt709 v_tmp.mp4',shell=True,stdin=subprocess.PIPE)
ims=[]
real=frame
for f in range(N):
    t=f/FPS; i=max(k for k in range(8) if B[k]<=t+1e-6)
    if still and f not in [round(x*FPS) for x in want]:
        if i!=7: scene(i,t)
        continue
    F=pre[f-n7[0]] if i==7 else frame(i,t)
    if still: ims.append(cv2.resize(F,(360,640),interpolation=cv2.INTER_AREA))
    else: p.stdin.write(F.tobytes())
if still:
    while len(ims)%5: ims.append(ims[0]*0)
    Image.fromarray(np.vstack([np.hstack(ims[k:k+5]) for k in range(0,len(ims),5)])).save('st.png'); print([round(b,2) for b in B],[ (round(a,2),s) for a,_,s,_ in caps]); sys.exit()
p.stdin.close(); assert p.wait()==0
# ---------- audio
M=np.zeros(N*SR//FPS+SR); V=M.copy(); rg=np.random.default_rng(1)
def add(t,x,g,b=M):
    k=int(t*SR); b[k:k+len(x)]+=x[:len(b)-k]*g
def tone(f,d,f2=None,sq=True):
    n=int(d*SR); ph=2*np.pi*np.cumsum(np.linspace(f,f2 or f,n))/SR; x=np.sign(np.sin(ph)) if sq else np.sin(ph)
    return np.convolve(x,np.ones(8)/8,'same')*np.exp(-np.arange(n)/SR*4/d)*np.minimum(1,np.arange(n)/60)
for t,k,v in SND:
    if k=='m': add(t,tone([82,98,73,110][v],.13),.30)
    if k=='k': n=int(.1*SR); add(t,np.repeat(rg.uniform(-1,1,n//10+1),10)[:n]*np.exp(-np.arange(n)/SR*35),.11); add(t,tone(1200,.07,260),.05)
    if k=='b': add(t,tone(300+v*9,.05),.06)
    if k=='c': add(t,tone(330*2**(v/12),.07),.07)
    if k=='ok': add(t,tone(523,.09),.1); add(t+.09,tone(784,.22),.1)
add(T[0][1]-.85,tone(220,.45,50),.16); add(B[1],tone(440,.1,880),.08)
for i in(1,2,5,6): add(B[i],np.convolve(rg.uniform(-1,1,SR//8),np.ones(20)/20,'same')*np.hanning(SR//8),.25)
bass=[55,55,65.4,55,73.4,55,65.4,49]; k=0; st=TOT/round(TOT/.25)
while k*st<TOT-.01: add(k*st,tone(bass[k//2%8]*(2 if k%2 else 1),.2),.055); k+=1
for (a,b),v in zip(T,voz):
    n=int(len(v)*2); add(a,np.interp(np.arange(n)/2,np.arange(len(v)),v),1/np.abs(v).max()*.8,V)
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); M*=1-.45*np.minimum(1,env/.06)
X=(V+M)[:N*SR//FPS]; sf.write('mix.wav',np.clip(X*.9,-1,1),SR)
subprocess.check_call('ffmpeg -v error -y -i v_tmp.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 192k -movflags +faststart out.mp4',shell=True)
