import numpy as np, cv2, math, sys, base64, subprocess, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from playwright.sync_api import sync_playwright
W,H,FPS=1080,1920,30; SR=48000
INK=(236,240,255);YEL=(255,214,64);RED=(255,77,94);GRN=(76,232,146)
voz=[sf.read(f'../tts/fog_{i}.wav')[0] for i in range(8)]
T=[];t=.05
for i,v in enumerate(voz): T.append((t,t+len(v)/24000)); t=T[-1][1]+(.26 if i in(0,4) else .16)
TOT=round((T[7][1]+.08)*FPS)/FPS;N=round(TOT*FPS);B=[0]+[T[i][0]-.07 for i in range(1,8)]+[TOT]
CAP=["A névoa|*mais famosa|dos games|nasceu para|esconder um|*problema","*Em 1999,|o PlayStation|*não conseguia|desenhar uma|cidade inteira","Os prédios|*surgiam do nada,|bem na sua|frente","A solução do|time de|*Silent Hill|foi cobrir tudo|com névoa|*e escuridão","Só que|*não enxergar|dava muito|*mais medo!","*Em 2012,|*a versão HD|de Silent Hill 2|tirou boa parte|*da névoa","E apareceu o que|ela escondia:|*cenário inacabado|e até o|*fim do mapa","Os fãs|sentiram falta|da névoa,|mesmo|sabendo que..."]
EX={'Em 1999,':20,'Em 2012,':8,'a versão HD':3,'fim do mapa':0,'cenário inacabado':2,'ela escondia:':3,'da névoa,':4}
caps=[]
for (a,b),c in zip(T,CAP):
    p=c.split('|');w=[len(x.strip('*'))+2+EX.get(x.strip('*'),0) for x in p];s=a
    for x,k in zip(p,w): e=s+(b-a)*k/sum(w);caps.append((s,e,x.strip('*'),x[0]=='*'));s=e
at=lambda s:next(a for a,b,x,h in caps if s==x)
A={'prob':at('problema')-.15-B[0],'pop':27.0,'esc':at('com névoa')+.3-B[3],'hd':at('tirou boa parte')-.1-B[5],'fim':at('e até o')-B[6]}
@lru_cache(None)
def txt(s,size,c,stroke=0,cap=0):
    f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf' if cap else 'ps.ttf',size)
    b=f.getbbox(s,stroke_width=stroke);im=Image.new('RGBA',(int(b[2]-b[0])+2,int(b[3]-b[1])+2));ImageDraw.Draw(im).text((-b[0]+1,-b[1]+1),s,font=f,fill=c,stroke_width=stroke,stroke_fill=(8,8,14));return np.array(im)
def put(F,im,cx,cy,k=1):
    if k!=1: im=cv2.resize(im,None,fx=k,fy=k)
    h,w=im.shape[:2];x=int(cx-w/2);y=int(cy-h/2);x0=max(x,0);x1=min(x+w,W);s=im[:,x0-x:x1-x];a=s[...,3:].astype(np.uint16);d=F[y:y+h,x0:x1];d[:]=((s[...,:3]*a+d*(255-a))//255).astype(np.uint8)
pop=lambda t:1 if t>.14 else .75+.35*(t/.09) if t<.09 else 1.1-.1*(t-.09)/.05
bay=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])-7.5)/2
D=np.tile(bay,(120,68))[:480,:270,None]
def comp(L,i,t):
    u=t-B[i];L=np.clip((L+D)//8*8+4,0,255).astype(np.uint8)
    if u<.1 and i not in(0,7): k=(10,5,3)[min(2,int(u*FPS+.01))];L=cv2.resize(L[k//2::k,k//2::k],(270,480),interpolation=0)
    F=cv2.resize(L,(W,H),interpolation=0);F[3::4]=(F[3::4]*.9).astype(np.uint8)
    if i==0 and u>A['prob']+.1: put(F,txt('PROBLEMA',96,RED,14),W//2,520,pop(u-A['prob']-.1))
    if i==1:
        q=min(1,u/((B[2]-B[1])*.62));c=RED if q>.8 else YEL if q>.45 else GRN
        put(F,txt('POLÍGONOS',60,INK,8,1),W//2,270);x,y,w=220,330,640;F[y-8:y+56,x-8:x+w+8]=(88,86,150);F[y-4:y+52,x-4:x+w+4]=(13,12,34)
        for k in range(int(20*q)): F[y:y+48,x+k*32:x+k*32+26]=c
        if q>=1 and int(u*6)%3: put(F,txt('LIMITE!',72,RED,10),W//2,470)
    if i==5 and u>A['hd']+.2:
        q=min(1,max(0,(u-A['hd'])/.7));q=q*q*(3-2*q);x=int((1.02+(.5-1.02)*q)*270)*4;F[:,max(0,x-5):x+5]=INK
        put(F,txt('ANTES',48,INK,8),270,300);
        if q>.85: put(F,txt('HD 2012',48,YEL,8),810,300)
    if i==6 and t>at('fim do mapa'): put(F,txt('FIM DO MAPA',80,RED,14),W//2,430,pop(t-at('fim do mapa')))
    for a,b,s,hl in caps:
        if a<=t<b+.12 and not any(a2<=t and a2>a for a2,*_ in caps) and s not in('problema','fim do mapa'):
            z=160 if s in('Em 1999,','Em 2012,') else 112
            while txt(s,z,INK,12,1).shape[1]>900: z-=4
            put(F,txt(s,z,YEL if hl else INK,12,1),W//2,1330,pop(t-a))
    return F
still=sys.argv[1:];fr=[round(float(x)*FPS) for x in still] or range(N)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--allow-file-access-from-files']);p=b.new_page()
    p.on('console',lambda m:print(m.text[:300]) if m.type=='error' else None);p.on('pageerror',lambda e:print('ERR',e))
    p.goto('file:///home/claude/short2/p.html');p.wait_for_function('window.ready==1',timeout=60000)
    if not still: ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p v_tmp.mp4',shell=True,stdin=subprocess.PIPE)
    ims=[]
    for f in fr:
        t=f/FPS;i=max(k for k in range(8) if B[k]<=t+1e-6)
        L=cv2.imdecode(np.frombuffer(base64.b64decode(p.evaluate('a=>shot(...a)',[i,t-B[i],B[i+1]-B[i],A])),np.uint8),1)[...,::-1]
        F=comp(L.astype(np.float32),i,t)
        if still: ims.append(cv2.resize(F,(360,640),interpolation=cv2.INTER_AREA))
        else: ff.stdin.write(F.tobytes())
    b.close()
if still:
    while len(ims)%6: ims.append(ims[0]*0)
    Image.fromarray(np.vstack([np.hstack(ims[k:k+6]) for k in range(0,len(ims),6)])).save('st.png');print(TOT,[round(x,2) for x in B],A);sys.exit()
ff.stdin.close();assert ff.wait()==0
# ---------- audio
M=np.zeros(N*SR//FPS+SR*2);V=M.copy();rg=np.random.default_rng(3)
def add(t,x,g,b=M):
    k=int(t*SR);b[k:k+len(x)]+=x[:len(b)-k]*g
def lp(x,a):
    n=max(1,int(SR/a));return np.convolve(x,np.ones(n)/n,'same')
n=N*SR//FPS;tt=np.arange(n)/SR
L_=lambda f:round(f*TOT)/TOT
dr=sum(np.sin(2*np.pi*L_(f)*tt+p)*(.6+.4*np.sin(2*np.pi*L_(m)*tt+p)) for f,m,p in((55,.1,0),(58.3,.13,1),(82.4,.07,2),(110.6,.17,3)))
M[:n]+=dr*.045
w=lp(rg.uniform(-1,1,n),700);w=np.where(tt>TOT-.5,w*(TOT-tt)/.5+w[::-1]*0,w);M[:n]+=w*(.5+.5*np.sin(2*np.pi*L_(.2)*tt))*.35*np.minimum(1,tt/.5)
def step(t,g=.5): m=int(.07*SR);add(t,lp(rg.uniform(-1,1,m),1500)*np.exp(-np.arange(m)/SR*55),g)
def tone(f,d,f2=None):
    m=int(d*SR);x=np.sign(np.sin(2*np.pi*np.cumsum(np.linspace(f,f2 or f,m))/SR));return lp(x,6000)*np.exp(-np.arange(m)/SR*4/d)
for i,sp in((0,5.2),(2,11),(3,5.2),(5,5.2),(7,5.2)):
    k=1
    while k*math.pi/sp<B[i+1]-B[i]: step(B[i]+k*math.pi/sp);k+=1
def boom(t,f=48,g=.5,d=.5): m=int(d*SR);add(t,np.sin(2*np.pi*np.cumsum(np.linspace(f*2,f,m))/SR)*np.exp(-np.arange(m)/SR*7),g)
boom(A['prob']+.1,45,.6,.8)
for k in range(14): add(B[1]+k*.22,tone(220+k*30,.06),.05)
for k in range(4): add(B[1]+(B[2]-B[1])*.62+k*.3,tone(150,.12),.09)
zs=sorted({14-i*9-(3 if s else 0) for i in range(34) for s in(0,1)},reverse=True)
for z in zs:
    u=(-8-A['pop']-z)/8
    if 0<u<B[3]-B[2]: add(B[2]+u,tone(520,.07,190),.11);boom(B[2]+u,70,.25,.2)
for k in range(5):
    q=B[4]+.1+k*.55
    if q<B[5]: boom(q,42,.6,.25);boom(q+.16,38,.45,.25)
add(B[5]+A['hd'],lp(rg.uniform(-1,1,SR*7//10),3000)*np.hanning(SR*7//10),.5)
boom(at('fim do mapa'),45,.6,.8)
for (a,b_),v in zip(T,voz):
    m=len(v)*2;add(a,np.interp(np.arange(m)/2,np.arange(len(v)),v),.8/np.abs(v).max(),V)
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same');M*=1-.4*np.minimum(1,env/.06)
sf.write('mix.wav',np.clip((V+M)[:n]*.85,-1,1),SR)
subprocess.check_call('ffmpeg -v error -y -i v_tmp.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 192k -movflags +faststart out.mp4',shell=True)
