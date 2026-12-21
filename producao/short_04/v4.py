# Short 04: bicho original em voxels finos. Rodar na pasta com m_0..m_6.wav (say4.py), ps.ttf (short_01), p4.html e three.min.js (three@0.160.0).
# Uso: python3 v4.py [still t1 t2 ...]
import numpy as np, cv2, math, sys, os, base64, subprocess, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from playwright.sync_api import sync_playwright
W,H,FPS=1080,1920,30; SR=48000
INK=(255,255,255);YEL=(255,214,64);RED=(255,92,92);GRN=(110,240,160);BLU=(120,214,255);GRY=(150,150,185)
FP='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
voz=[sf.read(f'm_{i}.wav')[0].astype('f4') for i in range(7)]
T=[];t=.05
for i,v in enumerate(voz): T.append((t,t+len(v)/24000)); t=T[-1][1]+(.24 if i in(0,4) else .16)
TOT=round((T[6][1]+.12)*FPS)/FPS; N=round(TOT*FPS); B=[0]+[T[i][0]-.07 for i in range(1,7)]+[TOT]
CAP=["*O Creeper,|de Minecraft,|era para ser|*um porco",
"*Em 2009,|Notch,|o criador do jogo,|não usava|programa de|modelagem.|Ele montava|os bichos|*direto no código",
"Na hora de|fazer o porco,|*ele trocou|a altura pelo|*comprimento",
"Em vez de|deitado,|o corpo saiu|*em pé,|alto e esquisito",
"Ele podia|apagar o erro.|Mas achou o bicho|*assustador,|*e guardou",
"O porco errado|*virou inimigo:|chega quieto,|*e explode|perto do jogador",
"Dois números|*trocados|criaram um dos|monstros|*mais famosos|dos games.|E pensar que..."]
EX={'Em 2009,':14,'o criador do jogo,':-4,'não usava':-2,'modelagem.':-5}
caps=[]
for (a,b),c in zip(T,CAP):
    p=c.split('|'); w=[len(x.strip('*'))+3+(3 if x[-1] in ',.:' else 0)+EX.get(x.strip('*'),0) for x in p]; s=a
    for x,k in zip(p,w): e=s+(b-a)*k/sum(w); caps.append((s,e,x.strip('*'),x[0]=='*')); s=e
at=lambda s:next(a for a,b,x,h in caps if x==s)
A={'era':at('era para ser')-.05,'troca':at('ele trocou')-B[2],'assus':at('assustador,')-.08-B[4],'bum':at('e explode')+.12-B[5]}
GU=at('e guardou')-B[4]
@lru_cache(None)
def txt(s,size,c,stroke=0,cap=0):
    f=ImageFont.truetype(FP if cap else 'ps.ttf',size); b=f.getbbox(s,stroke_width=stroke)
    im=Image.new('RGBA',(int(b[2]-b[0])+2,int(b[3]-b[1])+2)); ImageDraw.Draw(im).text((-b[0]+1,-b[1]+1),s,font=f,fill=c,stroke_width=stroke,stroke_fill=(20,16,30)); return np.array(im)
def put(F,im,cx,cy,k=1,anc='c',al=1):
    if k!=1: im=cv2.resize(im,None,fx=k,fy=k)
    h,w=im.shape[:2]; x=int(cx-w/2) if anc=='c' else int(cx); y=int(cy-h/2); x0=max(x,0);x1=min(x+w,W)
    s=im[:,x0-x:x1-x]; a=(s[...,3:]*al).astype(np.uint16); d=F[y:y+h,x0:x1]; d[:]=((s[...,:3]*a+d*(255-a))//255).astype(np.uint8)
pop=lambda t:1 if t>.14 else .78+.3*(t/.09) if t<.09 else 1.08-.08*(t-.09)/.05
ease=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def panel(F,x,y,w,h,title='bicho.txt'):
    F[y-8:y+h+8,x-8:x+w+8]=(20,16,34); F[y:y+h,x:x+w]=(38,34,62); F[y:y+44,x:x+w]=(74,64,120)
    for k,c in enumerate((RED,YEL,GRN)): F[y+14:y+30,x+18+k*30:x+34+k*30]=c
    put(F,txt(title,22,INK),x+w-200,y+23)
def row(F,x,y,key,val,c,hl=None): put(F,txt(key,32,hl or INK),x,y,anc='l'); 
def numbers(F,va,vb,off=0,flash=False,c=YEL):
    X,Y=150,190; panel(F,X,Y,740,250)
    y1,y2=Y+105,Y+190
    put(F,txt('altura',36,BLU),X+40,y1,anc='l'); put(F,txt('comprimento',36,BLU),X+40,y2,anc='l')
    for y in(y1,y2): put(F,txt('=',36,GRY),X+500,y)
    bx=math.sin(off*math.pi)*70
    put(F,txt(str(va),48,c),X+620+bx,y1+(y2-y1)*off); put(F,txt(str(vb),48,c),X+620-bx,y2+(y1-y2)*off)
CODE=[('corpo',INK),('  altura = 6',BLU),('  comprimento = 16',BLU),('patas = 6',GRN),('chifres = 2',GRN),('cauda = sim',GRN)]
def button(F,x,y,w,s,c,on):
    F[y-8:y+118,x-8:x+w+8]=INK if on else (20,16,34); F[y:y+110,x:x+w]=c; F[y+96:y+110,x:x+w]=tuple(int(v*.7) for v in c)
    put(F,txt(s,40,INK),x+w//2,y+48)
CUR=["X..........","XX.........","XWX........","XWWX.......","XWWWX......","XWWWWX.....","XWWWWWX....","XWWWWWWX...","XWWWWXXXX..","XWXWWX.....","XX.XWWX....","X...XXX...."]
def cursor(F,x,y,k=7):
    for r,l in enumerate(CUR):
        for c,ch in enumerate(l):
            if ch!='.': F[int(y)+r*k:int(y)+r*k+k,int(x)+c*k:int(x)+c*k+k]=(20,16,34) if ch=='X' else INK
def comp(L,i,t):
    u=t-B[i]; F=cv2.resize(L,(W,H),interpolation=cv2.INTER_NEAREST); F[3::4]=(F[3::4]*.94).astype(np.uint8)
    if i==0:
        put(F,txt('ERRO DE',56,INK,10),W//2,240); put(F,txt('MEDIDA',84,YEL,12),W//2,335)
    if i==1:
        X,Y=150,150; panel(F,X,Y,740,340); n=int(max(0,u-.2)*17); y=Y+82
        for s,c in CODE:
            if n<=0: break
            q=s[:n]; n-=len(s)
            if q.strip(): put(F,txt(q.strip(),32,c),X+36+32*(len(q)-len(q.lstrip())),y+(4 if q.strip() else 0),anc='l')
            if n<=0 and int(t*5)%2: F[y-16:y+18,X+44+32*len(q):X+66+32*len(q)]=INK
            y+=46
        if u<2.2: put(F,txt('2009',84,YEL,12),W//2,590)
    if i==2:
        o=ease((u-A['troca'])/.7); numbers(F,6,16,o,c=YEL if u<A['troca'] else RED)
        if o>=1 : put(F,txt('TROCADO!',64,RED,10),W//2,520,pop(u-A['troca']-.7))
    if i==3: numbers(F,16,6,0,c=RED)
    if i==4:
        x1,x2,y=130,560,260; g=GU+.12
        button(F,x1,y,390,'APAGAR',(206,64,74),1.0<u<A['assus']); button(F,x2,y,390,'GUARDAR',(48,150,96),u>g-.2)
        q=ease(u/.9); q2=ease((u-A['assus']-.1)/(g-A['assus']-.25)); cx=(900+(300-900)*q)+(730-300)*q2; cy=560+(330-560)*q+math.sin(u*9)*6*(q2<=0)
        cursor(F,cx,cy+(10 if g<u<g+.12 else 0))
    if i==5:
        if u<A['bum']-.15:
            put(F,txt('shh...',60,INK,10),W//2,300)
        elif u>A['bum']:
            e=u-A['bum']
            if e<.07: F[:]=(255,240,200)
            put(F,txt('BUM!',150,YEL,18),W//2,330,pop(e))
    if i==6:
        a,b=1.55,TOT-B[6]-1.05
        if u<a: numbers(F,16,6,0)
        elif u<b: put(F,txt('Inscreva-se:',68,YEL,10,1),W//2,250); put(F,txt('um segredo dos games a cada 2 dias',50,INK,9,1),W//2,340)
        else: put(F,txt('ERRO DE',56,INK,10),W//2,240); put(F,txt('MEDIDA',84,YEL,12),W//2,335)
    cur=[c for c in caps if c[0]<=max(t,.06)]
    if cur:
        a,b,s,h=cur[-1]
        if t<b+.3:
            z=108
            while txt(s,z,INK,12,1).shape[1]>880: z-=4
            put(F,txt(s,z,YEL if h else INK,12,1),W//2,1320,pop(t-a) if a>.1 else 1)
    return F
still=sys.argv[2:]; fr=[round(float(x)*FPS) for x in still] or range(N)
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']); p=b.new_page()
    p.on('pageerror',lambda e:print('ERR',e)); p.on('console',lambda m:print(m.text[:300]) if m.type=='error' else None)
    p.goto('file://'+os.path.abspath('p4.html')); p.wait_for_function('window.ready==1',timeout=60000)
    if not still: ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p v_tmp.mp4',shell=True,stdin=subprocess.PIPE)
    ims=[]
    for f in fr:
        t=f/FPS; i=max(k for k in range(7) if B[k]<=t+1e-6)
        L=cv2.imdecode(np.frombuffer(base64.b64decode(p.evaluate('a=>shot(...a)',[i,t-B[i],B[i+1]-B[i],A])),np.uint8),1)[...,::-1]
        F=comp(np.ascontiguousarray(L),i,t)
        if still: ims.append(cv2.resize(F,(360,640),interpolation=cv2.INTER_AREA))
        else: ff.stdin.write(F.tobytes())
    b.close()
print('TOT',TOT,'B',[round(x,2) for x in B],{k:round(v,2) for k,v in A.items()})
if still:
    while len(ims)%6: ims.append(ims[0]*0)
    Image.fromarray(np.vstack([np.hstack(ims[k:k+6]) for k in range(0,len(ims),6)])).save('st.png'); sys.exit()
ff.stdin.close(); assert ff.wait()==0
# ---------- audio: base original + efeitos sintetizados
n=N*SR//FPS; M=np.zeros(n+SR*2); V=M.copy(); rg=np.random.default_rng(4)
def add(t,x,g,b=M): k=max(0,int(t*SR)); b[k:k+len(x)]+=x[:len(b)-k]*g
def pluck(f,d=.35): m=int(d*SR); q=np.arange(m)/SR; return (np.sin(2*np.pi*f*q)+.3*np.sin(4*np.pi*f*q))*np.exp(-q*9)
def click(f,d=.03): m=int(d*SR); q=np.arange(m)/SR; return np.sin(2*np.pi*f*q)*np.exp(-q*110)
def boom(f,d=.8): m=int(d*SR); q=np.arange(m)/SR; return np.sin(2*np.pi*np.cumsum(np.linspace(f*2.5,f,m))/SR)*np.exp(-q*5)
nb=round(TOT/.25); st=TOT/nb; dayn=[220,277.2,329.6,277.2,246.9,293.7,370,293.7]; ngt=[110,0,130.8,0,103.8,0,123.5,0]
for k in range(nb):
    tk=k*st; nite=B[4]+A['assus']<=tk<B[6]
    if B[5]+A['bum']-.45<tk<B[5]+A['bum']+.8: continue
    f=(ngt if nite else dayn)[k%8]
    if f: add(tk,pluck(f*(1 if nite else 1),.5 if nite else .3),.05 if nite else .035)
    if k%4==0: add(tk,pluck(55 if nite else 110,.5),.05)
add(at('era para ser')+.35,boom(60,.3),.25)
for k in range(38): add(B[1]+.35+k*.125,click(600+(k%7)*90),.06)
for k in range(6): add(B[2]+A['troca']+k*.11,click(400+k*120,.05),.12)
add(B[2]+A['troca']+.7,pluck(150,.3),.15)
add(B[3]+.15,np.sin(2*np.pi*np.cumsum(np.linspace(180,620,int(.7*SR)))/SR)*np.hanning(int(.7*SR)),.07)
add(B[4]+.95,click(500,.05),.12); add(B[4]+A['assus'],boom(48,1.),.3); add(B[4]+GU+.12,click(900,.05),.2); add(B[4]+GU+.18,pluck(660),.09)
tb=B[5]+A['bum']; m=int(1.1*SR); nz=np.convolve(rg.uniform(-1,1,m),np.ones(24)/24,'same')*np.exp(-np.arange(m)/SR*5)
add(tb,nz,.9); add(tb,boom(42,1.),.55)
add(B[6],np.convolve(rg.uniform(-1,1,SR),np.ones(12)/12,'same')*np.linspace(0,1,SR)**2,.1); add(B[6]+.95,boom(70,.3),.25)
for (a,b_),v in zip(T,voz): m=len(v)*2; add(a,np.interp(np.arange(m)/2,np.arange(len(v)),v),.8/np.abs(v).max(),V)
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); M*=1-.4*np.minimum(1,env/.06)
sf.write('mix.wav',np.clip((V+M)[:n]*.85,-1,1),SR)
subprocess.check_call('ffmpeg -v error -y -i v_tmp.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-15:TP=-1.2:LRA=9,aresample=48000,volume=1.8dB,alimiter=limit=0.86:level=0 -ar 48000 -c:a aac -b:a 192k -movflags +faststart out.mp4',shell=True)
