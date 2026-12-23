# Short 05: controle original de botoes redondos gigantes, formas planas com sombra dura.
# Rodar na pasta com m_0..m_6.wav (say5.py) e ps.ttf (short_01). Uso: python3 v5.py [still t1 t2 ...]
import numpy as np, cv2, math, random, sys, subprocess, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
W,H,FPS,S=1080,1920,30,4; LW,LH=270,480; SR=24000
BG=(30,26,58); BG2=(40,35,76); INK=(255,255,255); YEL=(255,214,64); DARK=(16,14,32)
MAG=(232,74,128); MAG2=(168,44,96); CY=(72,206,222); CY2=(36,132,156); ORG=(252,146,52); ORG2=(184,92,28)
LIL=(150,120,230); GRY=(120,112,160); RED=(248,84,84); GRN=(110,236,150)
FP='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
voz=[sf.read(f'm_{i}.wav')[0].astype('f4') for i in range(7)]
T=[];t=.05
for i,v in enumerate(voz): T.append((t,t+len(v)/SR)); t=T[-1][1]+(.22 if i in(0,3) else .14)
TOT=round((T[6][1]+.12)*FPS)/FPS; N=round(TOT*FPS); B=[0]+[T[i][0]-.07 for i in range(1,7)]+[TOT]
SEQ=['U','U','D','D','L','R','L','R','B','A']
ON=[T[3][0]+o for o in (2.22,2.62,2.85,3.29,3.55,3.82,4.26,4.55,5.2,5.32)]
CAP=["Um dos códigos|*mais famosos|dos games|nasceu porque|o programador|*não conseguia|terminar o jogo",
"*Em 1986,|*Kazuhisa Hashimoto,|da Konami,|levava Gradius|do fliperama|para o console|da Nintendo",
"Só que o jogo|era *difícil demais.|Ele mesmo contou|que *não conseguia|*zerar",
"Então criou|um atalho|*só para ele:",
"*Fácil de lembrar,|*de propósito",
"O atalho|*ficou no jogo.|Mais tarde,|em Contra,|ele dava|*30 vidas",
"Um desespero|de programador|*virou lenda.|E é por isso que..."]
caps=[]
for i,((a,b),c) in enumerate(zip(T,CAP)):
    p=c.split('|')
    if i==3: b=ON[0]-.05
    w=[len(x.strip('*'))+3+(3 if x[-1] in ',.:' else 0) for x in p]; s=a
    for x,k in zip(p,w): e=s+(b-a)*k/sum(w); caps.append((s,e,x)); s=e
NAMES={'U':'cima','D':'baixo','L':'esquerda','R':'direita','B':'B','A':'A'}
for j,(o,k) in enumerate(zip(ON,SEQ)):
    e=ON[j+1] if j<9 else T[3][1]
    caps.append((o,e,('*' if k in 'BA' else '')+NAMES[k]+(',' if j<9 else '')))
caps.sort()
@lru_cache(None)
def txt(s,size,c,stroke=0,cap=0):
    f=ImageFont.truetype(FP if cap else 'ps.ttf',size); b=f.getbbox(s,stroke_width=stroke)
    im=Image.new('RGBA',(int(b[2]-b[0])+2,int(b[3]-b[1])+2)); ImageDraw.Draw(im).text((-b[0]+1,-b[1]+1),s,font=f,fill=c,stroke_width=stroke,stroke_fill=(20,16,30)); return np.array(im)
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
        ww=w+(' ' if i<len(parts)-1 else ''); d.text((x,-b[1]+4),ww,font=f,fill=YEL if h else INK,stroke_width=12,stroke_fill=(20,16,30)); x+=f.getlength(ww)+22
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
# ---------- primitivas em baixa resolucao (sem suavizacao)
def circ(L,x,y,r,c,sh=3):
    if sh: cv2.circle(L,(int(x+sh),int(y+sh)),int(r),DARK,-1,cv2.LINE_4)
    cv2.circle(L,(int(x),int(y)),int(r),c,-1,cv2.LINE_4)
def rect(L,x,y,w,h,c,sh=3,rad=0):
    for (dx,col) in ((sh,DARK),(0,c)) if sh else ((0,c),):
        x0,y0,x1,y1=int(x+dx),int(y+dx),int(x+w+dx),int(y+h+dx)
        if rad:
            cv2.rectangle(L,(x0+rad,y0),(x1-rad,y1),col,-1); cv2.rectangle(L,(x0,y0+rad),(x1,y1-rad),col,-1)
            for cx,cy in ((x0+rad,y0+rad),(x1-rad,y0+rad),(x0+rad,y1-rad),(x1-rad,y1-rad)): cv2.circle(L,(cx,cy),rad,col,-1,cv2.LINE_4)
        else: cv2.rectangle(L,(x0,y0),(x1,y1),col,-1)
def arrow(L,x,y,s,d,c):  # seta triangular gorda
    ang={'U':-90,'D':90,'L':180,'R':0}[d]*math.pi/180
    P=[(1,0),(-.6,-.8),(-.6,.8)]
    pts=np.array([[x+s*(px*math.cos(ang)-py*math.sin(ang)),y+s*(px*math.sin(ang)+py*math.cos(ang))] for px,py in P],np.int32)
    cv2.fillPoly(L,[pts],c,cv2.LINE_4)
def letter(L,x,y,ch,c,sz=1):  # letra em blocos 3x5 propria
    G={'B':["11.","1.1","11.","1.1","11."],'A':[".1.","1.1","111","1.1","1.1"]}[ch]
    for r,row in enumerate(G):
        for k,v in enumerate(row):
            if v=='1': cv2.rectangle(L,(int(x+(k-1.5)*sz*2),int(y+(r-2.5)*sz*2)),(int(x+(k-1.5)*sz*2+sz*2-1),int(y+(r-2.5)*sz*2+sz*2-1)),c,-1)
def bg(L,t,col=BG):
    L[:]=col
    for k in range(-2,12):  # faixas diagonais lentas
        x0=int(k*34+(t*12)%34)
        cv2.fillPoly(L,[np.array([[x0,0],[x0+14,0],[x0+14-120,LH],[x0-120,LH]],np.int32)],BG2)
BTN={'U':(-30,-30),'D':(-30,30),'L':(-60,0),'R':(0,0)}
def pad(L,cx,cy,lit=None,g=0.,press=0.):
    rect(L,cx-118,cy-62,236,124,LIL,4,40)
    rect(L,cx-110,cy-56,220,112,(122,96,206),0,34)
    for k,(dx,dy) in BTN.items():
        x,y=cx-40+dx+15,cy+dy; on=(lit==k); p=press if on else 0
        circ(L,x+p,y+p,17,CY2 if not on else YEL,0 if on else 3)
        circ(L,x+p,y+p-2,15,CY if not on else (255,236,140),0)
        arrow(L,x+p,y+p-2,9,k,DARK)
    for k,x,c,c2 in (('B',cx+48,ORG,ORG2),('A',cx+88,MAG,MAG2)):
        on=(lit==k); p=press if on else 0
        circ(L,x+p,cy+12+p,19,c2 if not on else YEL,0 if on else 3); circ(L,x+p,cy+10+p,17,c if not on else (255,236,140),0)
        letter(L,x+p,cy+10+p,k,DARK,2)
def token(L,x,y,k,s=11,col=None):
    if k in 'BA': circ(L,x,y,s,col or (ORG if k=='B' else MAG),2); letter(L,x,y,k,DARK,1 if s<10 else 2)
    else: circ(L,x,y,s,col or CY,2); arrow(L,x,y,s*.6,k,DARK)
def rowpos(j,y0=78):  # fileira 5+5
    return 27+(j%5)*54, y0+(j//5)*34
def monitor(L,cx,cy,t,tries,boom):
    rect(L,cx-96,cy-80,192,150,GRY,4,10); rect(L,cx-86,cy-70,172,120,(10,12,26),0,4)
    rect(L,cx-22,cy+72,44,10,GRY,3); rect(L,cx-44,cy+82,88,8,GRY,3)
    # corredor com blocos que passam
    for k in range(6):
        x=cx-86+((k*40-t*90)%200)-10; h=20+(k*37%3)*14
        cv2.rectangle(L,(int(x),int(cy+50-h)),(int(x+12),int(cy+50)),RED,-1)
        cv2.rectangle(L,(int(x),int(cy-70)),(int(x+12),int(cy-70+h*.6)),RED,-1)
    if boom<0:
        cv2.circle(L,(cx-50,int(cy-6+math.sin(t*9)*12)),5,GRN,-1,cv2.LINE_4)
    else:
        rnd=random.Random(int(tries))
        for q in range(14):
            a=rnd.random()*6.3; r=boom*60
            cv2.rectangle(L,(int(cx-50+math.cos(a)*r),int(cy-6+math.sin(a)*r)),(int(cx-47+math.cos(a)*r),int(cy-3+math.sin(a)*r)),YEL if q%2 else GRN,-1)
def scene(t):
    i=max(j for j in range(7) if B[j]<=t); lt=t-B[i]; L=np.empty((LH,LW,3),np.uint8); hud=[]
    if i in(0,6):
        bg(L,t)
        cyc=.9; ph=(t%cyc)/cyc; tries=int(t/cyc)+37 if i==0 else int(lt/cyc)+33
        boom=-1 if ph<.6 else (ph-.6)/.4
        monitor(L,135,150,t,tries,boom)
        hud=[('TENTATIVA',W//2,1060,INK),(f'{tries:03d}',W//2,1150,YEL)]
        if boom>=0: hud.append(('FIM',W//2,600,RED))
    elif i==1:
        bg(L,t); g=ease((lt-1.6)/2.4)
        # fliperama generico (caixa alta) encolhe e vira caixinha ao lado da TV
        cx=135-60*g; cy=170; sc=1-.55*g
        rect(L,cx-40*sc,cy-90*sc,80*sc,180*sc,MAG,4,int(6*sc)+1); rect(L,cx-30*sc,cy-70*sc,60*sc,50*sc,(10,12,26),0)
        rect(L,cx-34*sc,cy-6*sc,68*sc,18*sc,MAG2,0)
        for q in range(3): circ(L,cx-18*sc+q*18*sc,cy+3*sc,4*sc,YEL,0)
        if g>.05:
            a=ease((lt-1.6)/1.2); rect(L,175-40,140,80+0,66,GRY,4,8); rect(L,141,146,68,48,(10,12,26),0,3)
            rect(L,150,214,52,18,(200,196,226),3,4); cv2.line(L,(176,232),(150,252),DARK,2)
        hud=[('1986',W//2,240,YEL)]
    elif i==2:
        bg(L,t,(46,22,46))
        # corredor dificil: muitos obstaculos, o ponto bate e reaparece
        for k in range(14):
            x=((k*24-t*120)%300)-15; h=40+(k*53%5)*22
            h=h*.8; rect(L,x,84,12,h,RED,2); rect(L,x,290-h*.8,12,h*.8,RED,2)
        cyc=.55; ph=(lt%cyc)/cyc; y=180+math.sin(lt*11)*30
        if ph<.7: circ(L,60,y,7,GRN,2)
        else:
            for q in range(10):
                a=q*.63; r=(ph-.7)/.3*30; cv2.rectangle(L,(int(60+math.cos(a)*r),int(y+math.sin(a)*r)),(int(62+math.cos(a)*r),int(y+2+math.sin(a)*r)),YEL,-1)
        n=int(lt/cyc)
        for q in range(min(n,11)): 
            x0=27+q*20; y0=70; cv2.line(L,(x0-6,y0-6),(x0+6,y0+6),RED,3); cv2.line(L,(x0+6,y0-6),(x0-6,y0+6),RED,3)
        hud=[('*DIFÍCIL',W//2,150,INK)]
    elif i==3:
        bg(L,t); j=max([q for q,o in enumerate(ON) if o<=t],default=-1)
        lit=SEQ[j] if j>=0 and t-ON[j]<.22 else None; press=2 if lit else 0
        pad(L,135,236,lit,press=press)
        for q in range(j+1):
            x,y=rowpos(q); k=min(1,(t-ON[q])/.15); token(L,x,y,SEQ[q],int(6+5*k))
        if j<0:  # antes da sequencia: dedo-cursor original circulando
            a=lt*3; cv2.circle(L,(int(135+math.cos(a)*60),int(236+math.sin(a)*30)),6,YEL,2,cv2.LINE_4)
    elif i==4:
        bg(L,t); pad(L,135,236)
        grp=[(0,1),(2,3),(4,7),(8,9)]; cur=int(lt/.42)%4
        for q in range(10):
            x,y=rowpos(q); g=[n for n,(a,b) in enumerate(grp) if a<=q<=b][0]
            token(L,x,y+(-4 if g==cur else 0),SEQ[q],11 if g!=cur else 12)
        for n,(a,b) in enumerate(grp):
            for r0 in set([a//5,b//5]):
                xa=rowpos(max(a,r0*5))[0]-12; xb=rowpos(min(b,r0*5+4))[0]+12; y=rowpos(r0*5)[1]+18
                cv2.rectangle(L,(xa,y),(xb,y+2),YEL if n==cur else GRY,-1)
        hud=[('2 + 2 + 4 + 2',W//2,640,YEL)]
    elif i==5:
        bg(L,t); g=ease(lt/1.0)
        # cartucho generico: caixa com etiqueta lisa
        rect(L,95,110,80,88,GRY,4,6); rect(L,104,122,62,46,(250,240,220),0,3); rect(L,104,178,62,10,(96,90,130),0)
        for q in range(10):
            x0,y0=rowpos(q); x=x0+(135-x0)*g; y=y0+(145-y0)*g; s=int(11-7*g)
            if g<.98: token(L,x,y,SEQ[q],max(3,s))
        if g>=.98:
            for q in range(10): x,y=111+(q%5)*12,138+(q//5)*14; token(L,x,y,SEQ[q],4)
        h=ease((lt-1.9)/1.6); n=int(30*h)
        if lt>1.9:
            for q in range(n):
                x=31+(q%10)*23; y=222+(q//10)*20
                cv2.circle(L,(x-3,y),4,RED,-1,cv2.LINE_4); cv2.circle(L,(x+3,y),4,RED,-1,cv2.LINE_4)
                cv2.fillPoly(L,[np.array([[x-7,y+1],[x+7,y+1],[x,y+9]],np.int32)],RED,cv2.LINE_4)
            hud=[(f'{n} VIDAS',W//2,1150,YEL)] if n else []
        if 0.9<lt<2.9: hud.append(('SUB',0,0,0))
    return L,hud
def frame(t):
    L,hud=scene(t)
    F=cv2.resize(L,(W,H),interpolation=cv2.INTER_NEAREST); F[::4]=(F[::4]*.93).astype(np.uint8)
    for s,x,y,c in hud:
        if s=='SUB':
            put(F,txt('Inscreva-se:',64,YEL,9,1),W//2,150); put(F,txt('um segredo dos games a cada 2 dias',54,INK,9,1),W//2,235); continue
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
    mix+=(sum(np.sin(2*np.pi*f*tt) for f in (98,146.8,196))*.012*(.6+.4*np.sin(2*np.pi*tt/4))).astype('f4')
    def tick(t0,f,d,a):
        s=int(t0*SR); n=int(d*SR); e=np.exp(-np.arange(n)/(n/5)); seg=mix[s:s+n]; seg+=(a*e*np.sign(np.sin(2*np.pi*f*np.arange(n)/SR))*.5)[:len(seg)]
    for j,o in enumerate(ON): tick(o,520+j*40,.06,.06)
    for q in range(30): tick(B[5]+1.9+1.6*((q/30)**.5),1200,.025,.035)
    mix=mix[:int(TOT*SR)]; mix/=max(1,abs(mix).max()/.95); sf.write('mix.wav',mix,SR)
    subprocess.check_call(f'ffmpeg -v error -y -i v_tmp.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-15:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 192k -movflags +faststart -t {TOT} out.mp4',shell=True)
    print('ok',TOT)
