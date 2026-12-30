# Short 08: Street Fighter II, o combo que ninguem planejou.
# Lutadores originais em silhueta com contorno de luz (vetor suave em 1080x1920, sem pixel art),
# linha do tempo de quadros mostrando a janela do comando.
# Rodar na pasta com m_0..m_6.wav (say8.py). Uso: python3 v8.py [still t1 t2 ...]
import numpy as np, cv2, math, sys, subprocess, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
W,H,FPS=1080,1920,30; SR=24000
INK=(255,255,255); YEL=(255,214,64); RED=(240,70,80); GRN=(90,230,140); ORA=(255,138,60); TEAL=(60,206,214)
FP='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
voz=[sf.read(f'm_{i}.wav')[0].astype('f4') for i in range(7)]
T=[];t=.05
for i,v in enumerate(voz): T.append((t,t+len(v)/SR)); t=T[-1][1]+(.24 if i in(0,2,4) else .16)
TOT=round((T[6][1]+.12)*FPS)/FPS; N=round(TOT*FPS); B=[0]+[T[i][0]-.07 for i in range(1,7)]+[TOT]
CAP=["O *combo|de Street|Fighter II|nasceu de|um *efeito|que *ninguém|*planejou",
"Em *1991,|a equipe|queria *facilitar|os golpes|*especiais",
"Se o jogador|apertasse|o botão|*rápido demais,|o especial|*não saía",
"Então eles|deram uma|*folga|no tempo|do comando",
"Só que|surgiu um|*efeito colateral.|Dava para|*emendar|um especial|logo depois|de um *golpe comum",
"O designer|*Akira Nishitani|contou que|*ninguém esperava|por isso",
"Como não|quebrava o jogo,|eles decidiram|*manter.|E foi|assim que..."]
caps=[]
for i,((a,b),c) in enumerate(zip(T,CAP)):
    p=c.split('|'); w=[len(x.strip('*'))+3+(3 if x[-1] in ',.:' else 0) for x in p]; s=a
    for x,k in zip(p,w): e=s+(b-a)*k/sum(w); caps.append((s,e,x)); s=e
@lru_cache(None)
def txt(s,size,c,stroke=8):
    f=ImageFont.truetype(FP,size); b=f.getbbox(s,stroke_width=stroke)
    im=Image.new('RGBA',(int(b[2]-b[0])+4,int(b[3]-b[1])+4)); ImageDraw.Draw(im).text((-b[0]+2,-b[1]+2),s,font=f,fill=c,stroke_width=stroke,stroke_fill=(14,8,20)); return np.array(im)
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
def put(F,im,cx,cy,k=1,rot=0):
    if k!=1: im=cv2.resize(im,None,fx=k,fy=k)
    if rot:
        h,w=im.shape[:2]; d=int(math.hypot(h,w))+4; c=np.zeros((d,d,4),np.uint8); c[(d-h)//2:(d-h)//2+h,(d-w)//2:(d-w)//2+w]=im
        im=cv2.warpAffine(c,cv2.getRotationMatrix2D((d/2,d/2),rot,1),(d,d))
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
# ---------- fundo: ceu de fim de tarde, sol grande atras, chao refletindo
GY=1060
BG=np.zeros((H,W,3),np.float32)
yy=np.arange(H)[:,None]; xx=np.arange(W)[None,:]
top=np.array([22,10,40]); mid=np.array([150,46,78]); hor=np.array([255,150,70])
k=np.clip(yy/GY,0,1)
sky=np.where(k[...,None]<.6, top+(mid-top)*(k[...,None]/.6), mid+(hor-mid)*((k[...,None]-.6)/.4))
BG[:]=sky*np.ones((1,W,1))
r=np.hypot(xx-W/2,yy-(GY-120)); sun=np.clip(1-(r-300)/6,0,1)[...,None]
BG=BG*(1-sun*.85)+np.array([255,204,120])*sun*.85
glow=np.exp(-(r/520)**2)[...,None]*.35; BG=BG+(np.array([255,170,90])-BG)*glow
fl=np.clip((yy-GY)/(H-GY),0,1)[...,None]; flc=np.array([40,16,36])+(np.array([12,6,16])-np.array([40,16,36]))*fl
BG=np.where(yy[...,None]>=GY,flc*np.ones((1,W,1)),BG)
for x0 in range(-2000,3000,140): cv2.line(BG,(x0,H),(int(W/2+(x0-W/2)*.08),GY),(70,30,52),2,cv2.LINE_AA)
cv2.line(BG,(0,GY),(W,GY),(255,190,110),3,cv2.LINE_AA)
BG=np.clip(BG,0,255).astype(np.uint8)
# ---------- lutadores: bonecos geometricos originais (cabeca redonda, membros em capsula)
LEN=dict(ua=105,fa=100,th=130,sh=128,to=200)
def pz(lean,fu,ff,bu,bf,ft,fs,bt,bs,wide=0): return dict(lean=lean,fu=fu,ff=ff,bu=bu,bf=bf,ft=ft,fs=fs,bt=bt,bs=bs,wide=wide)
GUARD=pz(6,55,-75,85,-95,70,95,112,98)
PUNCH=pz(14,0,0,95,-110,64,95,120,100,10)
PREP=pz(-4,120,-60,140,-80,74,100,108,100)
SPEC=pz(18,2,-2,12,4,58,92,126,102,30)
HIT=pz(-24,150,200,165,210,80,100,115,95)
FREEZE=GUARD
def mix(a,b,k): return {x:a[x]+(b[x]-a[x])*k for x in a}
def joints(x,face,p,bob=0):
    d=lambda ang,l:(math.cos(math.radians(ang))*l*face,math.sin(math.radians(ang))*l)
    hip=(x,GY-250+bob); L=math.radians(p['lean'])
    neck=(hip[0]+math.sin(L)*LEN['to']*face,hip[1]-math.cos(L)*LEN['to']); head=(neck[0]+math.sin(L)*58*face,neck[1]-58)
    sh=(neck[0]-4*face,neck[1]+18)
    J={'hip':hip,'neck':neck,'head':head}
    for s,u,f in (('f','fu','ff'),('b','bu','bf')):
        e=(sh[0]+d(p[u],LEN['ua'])[0],sh[1]+d(p[u],LEN['ua'])[1]); h=(e[0]+d(p[f],LEN['fa'])[0],e[1]+d(p[f],LEN['fa'])[1]); J[s+'arm']=(sh,e,h)
    for s,u,f,o in (('f','ft','fs',1),('b','bt','bs',-1)):
        hp=(hip[0]+o*face*(8+p['wide']*.3),hip[1]); kn=(hp[0]+d(p[u],LEN['th'])[0],hp[1]+d(p[u],LEN['th'])[1])
        an=(kn[0]+d(p[f],LEN['sh'])[0],kn[1]+d(p[f],LEN['sh'])[1]); dy=GY-an[1]
        kn=(kn[0],kn[1]+dy*.5); an=(an[0],GY-6); J[s+'leg']=(hp,kn,an)
    return J
def body(img,J,c,thick):
    I=lambda p:(int(p[0]*4),int(p[1]*4))
    def seg(a,b,w): cv2.line(img,I(a),I(b),c,int(w+thick),cv2.LINE_AA,2)
    for s in ('b','f'):
        a,b2,c2=J[s+'leg']; seg(a,b2,38); seg(b2,c2,34)
    seg(J['hip'],J['neck'],62)
    for s in ('b','f'):
        a,b2,c2=J[s+'arm']; seg(a,b2,30); seg(b2,c2,28); cv2.circle(img,I(c2),int((22+thick/2)*4),c,-1,cv2.LINE_AA,2)
    cv2.circle(img,I(J['head']),int((46+thick/2)*4),c,-1,cv2.LINE_AA,2)
def fighter(F,J,rim,hitflash=0):
    x0=int(min(p[0] for v in J.values() for p in (v if isinstance(v[0],tuple) else [v])))-120
    x1=int(max(p[0] for v in J.values() for p in (v if isinstance(v[0],tuple) else [v])))+120
    x0,x1=max(0,x0),min(W,x1); y0,y1=max(0,int(J['head'][1])-140),GY+40
    sub=F[y0:y1,x0:x1]
    g=np.zeros_like(sub); Jl={k:(tuple((p[0]-x0,p[1]-y0) for p in v) if isinstance(v[0],tuple) else (v[0]-x0,v[1]-y0)) for k,v in J.items()}
    body(g,Jl,rim,22); g=cv2.GaussianBlur(g,(0,0),9)
    sub[:]=np.clip(sub.astype(np.int16)+g.astype(np.int16)*.9,0,255).astype(np.uint8)
    body(sub,Jl,rim,8)
    body(sub,Jl,(255,255,255) if hitflash else (18,10,24),0)
    # reflexo no chao
    rf=F[GY:min(H,GY+260),x0:x1]; src=F[max(0,GY-260):GY,x0:x1][::-1]
    n=min(len(rf),len(src)); m=np.linspace(.32,0,n)[:,None,None]; rf[:n]=(rf[:n]*(1-m)+src[:n]*m).astype(np.uint8)
def shock(F,x,y,face,k,c=YEL):
    for j in range(4):
        q=k-j*.12
        if 0<q<1:
            rx=int(40+q*300); a=int(255*(1-q))
            ov=F.copy(); cv2.ellipse(ov,(int(x+face*q*260),int(y)),(int(rx*.35),rx),0,-70 if face>0 else 110,70 if face>0 else 250,c,int(14*(1-q))+3,cv2.LINE_AA)
            cv2.addWeighted(ov,a/255,F,1-a/255,0,F)
def spark(F,x,y,k,c=INK):
    if not 0<=k<1: return
    for j in range(8):
        an=j*math.pi/4+.3; r0=20+k*60; r1=r0+70*(1-k)
        cv2.line(F,(int(x+math.cos(an)*r0),int(y+math.sin(an)*r0)),(int(x+math.cos(an)*r1),int(y+math.sin(an)*r1)),c,max(2,int(12*(1-k))),cv2.LINE_AA)
# ---------- linha do tempo de quadros
NC=14; CW=56; CG=6; TX=(W-(NC*CW+(NC-1)*CG))//2-20; TY=390
def strip(F,cells,win=None,mark=None,head=None):
    for i in range(NC):
        x=TX+i*(CW+CG); c=cells[i] if cells and i<len(cells) and cells[i] else (60,40,70)
        cv2.rectangle(F,(x,TY),(x+CW,TY+70),c,-1,cv2.LINE_AA); cv2.rectangle(F,(x,TY),(x+CW,TY+70),(16,8,20),3,cv2.LINE_AA)
    if win:
        a,b=win; xa=TX+a*(CW+CG)-6; xb=TX+b*(CW+CG)-CG+6
        cv2.rectangle(F,(int(xa),TY-10),(int(xb),TY+80),GRN,6,cv2.LINE_AA)
    if head is not None:
        x=int(TX+head*(CW+CG)); cv2.line(F,(x,TY-24),(x,TY+94),INK,4,cv2.LINE_AA)
    if mark:
        p,c=mark; x=int(TX+p*(CW+CG)+CW/2); tri=np.array([[x-24,TY-58],[x+24,TY-58],[x,TY-18]],np.int32); cv2.fillPoly(F,[tri],c,cv2.LINE_AA); cv2.polylines(F,[tri],True,(16,8,20),4,cv2.LINE_AA)
# ---------- setas do comando (desenho proprio: quarto de circulo + botao)
def inputs(F,cy,lit,bad=-1):
    xs=[300,430,560,720]; angs=[90,45,0]
    for i,x in enumerate(xs):
        on=i<lit; c=YEL if on else (90,70,100)
        if i==bad: c=RED
        cv2.circle(F,(x,cy),54,(20,10,28),-1,cv2.LINE_AA); cv2.circle(F,(x,cy),54,c,5,cv2.LINE_AA)
        if i<3:
            a=math.radians(angs[i]); dx,dy=math.cos(a)*30,math.sin(a)*30
            cv2.arrowedLine(F,(int(x-dx),int(cy-dy)),(int(x+dx),int(cy+dy)),c,9,cv2.LINE_AA,tipLength=.45)
        else: cv2.circle(F,(x,cy),24,c,-1,cv2.LINE_AA)
    cv2.putText  # (nada)
    put(F,txt('+',70,INK,6),640,cy)
AX,BX=330,770
def state(t):
    """retorna poses, efeitos e hud por cena"""
    i=max(j for j in range(7) if B[j]<=t); lt=t-B[i]; d=B[i+1]-B[i]
    pa,pb=GUARD,mix(GUARD,GUARD,0); fx=[]; hud=[]; bob=math.sin(t*5)*4
    if i==0:
        # soco + especial ja no quadro 1
        if lt<.25: pa=mix(GUARD,PUNCH,ease(lt/.12))
        elif lt<.55: pa=mix(PUNCH,PREP,ease((lt-.25)/.25))
        elif lt<.75: pa=mix(PREP,SPEC,ease((lt-.55)/.12))
        else: pa=mix(SPEC,GUARD,ease((lt-1.6)/.5))
        if .1<lt<.5: pb=mix(GUARD,HIT,ease((lt-.1)/.1)*(1-ease((lt-.32)/.18)))
        if lt>.75: pb=mix(HIT,GUARD,ease((lt-1.7)/.6))
        fx=[('spark',BX-70,GY-440,(lt-.1)/.35),('shock',AX+120,GY-430,1,(lt-.6)/.7),('spark',BX-60,GY-430,(lt-.85)/.4)]
        if lt>.15: hud.append(('cnt','1 GOLPE' if lt<.8 else '2 GOLPES',lt-(.15 if lt<.8 else .8)))
    elif i==1:
        hud.append(('big','1991',lt)); lit=int(min(4,max(0,(lt-.8)/.35)))
        fx=[('inp',lit,-1)]
        if lt>2.6: pa=mix(GUARD,SPEC,ease((lt-2.6)/.15)); fx.append(('shock',AX+120,GY-430,1,(lt-2.7)/.8))
        if lt>2.8: pb=mix(GUARD,HIT,ease((lt-2.8)/.1)*(1-ease((lt-3.6)/.5)))
    elif i==2:
        # aperta o botao cedo demais: especial nao sai
        lit=int(min(3,max(0,(lt-.3)/.4))); badt=.55
        fx=[]
        pa=GUARD; bob+=math.sin(lt*30)*6*(1 if 1.2<lt<1.6 else 0)
        cells=[(110,90,120)]*NC
        fx.append(('strip',cells,(6,8),(3,RED) if lt>badt else None,min(13,lt*5)))
        if lt>1.3: hud.append(('x','NÃO SAIU',lt-1.3))
    elif i==3:
        g=ease((lt-.3)/1.2); a=6-4*g; b=8+3*g
        cells=[(110,90,120)]*NC
        fx=[('strip',cells,(a,b),(3,GRN if g>.9 else RED),None)]
        if g>.95: hud.append(('ok','FOLGA',lt-1.5))
        pa=GUARD
    elif i==4:
        # soco comum, e o especial entra durante o soco
        k=lt
        if k<.4: pa=mix(GUARD,PUNCH,ease(k/.15))
        elif k<1.4: pa=PUNCH if k<1.0 else mix(PUNCH,PREP,ease((k-1.0)/.3))
        elif k<1.6: pa=mix(PREP,SPEC,ease((k-1.4)/.12))
        else: pa=mix(SPEC,GUARD,ease((k-4.6)/.6))
        if .15<k: pb=mix(GUARD,HIT,ease((k-.15)/.1)*(1-ease((k-4.6)/.6)))
        fx=[('spark',BX-70,GY-440,(k-.15)/.35),('shock',AX+120,GY-430,1,(k-1.5)/.7),('spark',BX-60,GY-430,(k-1.75)/.4)]
        n=int(min(NC,max(0,k*6))); cells=[ORA if j<6 else YEL if j<12 else None for j in range(n)]+[None]*(NC-n)
        fx.append(('strip',cells,None,None,min(13,k*6)))
        if k>1.6: hud.append(('cnt','SOCO + ESPECIAL',k-1.6))
    elif i==5:
        pa=SPEC; pb=HIT; bob=0
        fx=[('freeze',)]
        hud.append(('q','?!',lt))
        if .4<lt<2.6: hud.append(('sub',))
    else:
        n=3; per=.55
        if lt<n*per+.3:
            k=int(min(n-1,lt/per)); f=(lt-k*per)/per
            pa=mix(GUARD,PUNCH if k%2==0 else SPEC,ease(f/.25)*(1-ease((f-.6)/.4)))
            pb=mix(GUARD,HIT,ease((f-.1)/.1)*(1-ease((f-.6)/.4)))
            fx=[('spark',BX-70,GY-440,(f-.15)/.6)]
            hud.append(('cnt',f'{k+2} GOLPES' if k<2 else '4 GOLPES',f))
        if lt>.2: hud.append(('stamp','MANTIDO',lt-.2))
        # volta suave para a guarda (emenda no quadro 1)
        if lt>n*per+.3: pa=GUARD; pb=GUARD
    return i,lt,pa,pb,bob,fx,hud
def frame(t):
    i,lt,pa,pb,bob,fx,hud=state(t)
    F=BG.copy()
    frz=any(f[0]=='freeze' for f in fx)
    fighter(F,joints(AX,1,pa,bob),ORA)
    fighter(F,joints(BX,-1,pb,-bob),TEAL)
    for f in fx:
        if f[0]=='spark': spark(F,f[1],f[2],f[3])
        elif f[0]=='shock': shock(F,f[1],f[2],f[3],f[4])
        elif f[0]=='inp': inputs(F,420,f[1],f[2])
        elif f[0]=='strip': strip(F,f[1],f[2],f[3],f[4])
    if i==4:  # strip e inputs juntos: inputs acima, strip abaixo ja posicionado
        pass
    if frz:
        g=F.mean(2,keepdims=True); F=(F*.35+g*.65).astype(np.uint8)
        cv2.rectangle(F,(0,0),(W-1,H-1),INK,14)
    for h in hud:
        k=h[0]
        if k=='cnt': put(F,txt(h[1],84 if len(h[1])<10 else 70,YEL,10),W//2-20,230,pop(h[2]))
        elif k=='big': put(F,txt(h[1],230,YEL,14),W//2-20,230,pop(h[2]))
        elif k=='x':
            put(F,txt(h[1],84,RED,10),W//2-20,230,pop(h[2]))
        elif k=='ok': put(F,txt(h[1],96,GRN,10),W//2-20,230,pop(h[2]))
        elif k=='q': put(F,txt(h[1],200,YEL,14),W//2-20,370,pop(h[2]))
        elif k=='lab': put(F,txt(h[1],76,INK,10),W//2-20,1170,pop(h[2]))
        elif k=='stamp':
            g=ease(h[2]/.18); put(F,txt(h[1],110,GRN,12),W//2-20,400,1.6-.6*g,rot=8)
        elif k=='sub':
            put(F,txt('Inscreva-se:',64,YEL,9),W//2-20,130); put(F,txt('um segredo dos games a cada 2 dias',50,INK,9),W//2-20,210)
    caption(F,t); return F
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='still':
        for a in sys.argv[2:]: cv2.imwrite(f'st_{a}.png',cv2.cvtColor(frame(float(a)),cv2.COLOR_RGB2BGR))
        print('TOT',TOT,'B',[round(b,2) for b in B]); sys.exit()
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p v_tmp.mp4',shell=True,stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(frame(f/FPS).tobytes())
    p.stdin.close(); p.wait()
    mx=np.zeros(int(TOT*SR)+SR,'f4')
    for (a,b),v in zip(T,voz): s=int(a*SR); mx[s:s+len(v)]+=v
    tt=np.arange(len(mx))/SR
    mx+=(sum(np.sin(2*np.pi*f*tt) for f in (98,146.8,196))*.010*(.6+.4*np.sin(2*np.pi*tt/4))).astype('f4')
    rng=np.random.default_rng(8)
    def hit(t0,a=.09):
        s=int(t0*SR); n=int(.12*SR); e=np.exp(-np.arange(n)/(n/6)); seg=mx[s:s+n]
        seg+=(a*e*(rng.standard_normal(n)*.6+np.sin(2*np.pi*90*np.arange(n)/SR)))[:len(seg)]
    for t0 in (.12,.88,B[4]+.18,B[4]+1.78,B[1]+2.85): hit(t0)
    for k in range(3): hit(B[6]+.12+k*.55,.07)
    mx=mx[:int(TOT*SR)]; mx/=max(1,abs(mx).max()/.95); sf.write('mix.wav',mx,SR)
    subprocess.check_call(f'ffmpeg -v error -y -i v_tmp.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-15:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 192k -movflags +faststart -t {TOT} out.mp4',shell=True)
    print('ok',TOT)
