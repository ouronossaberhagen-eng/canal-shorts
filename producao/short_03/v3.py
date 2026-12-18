# Short 03: grade de pixels sendo pintada em papel quadriculado. Personagem original (mergulhadora).
# Rodar na pasta com m_0..m_6.wav (say3.py) e ps.ttf (short_01). Uso: python3 v3.py [still t1 t2 ...]
import numpy as np, cv2, math, random, sys, subprocess, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
random.seed(3)
W,H,FPS,S=1080,1920,30,4; LW,LH=270,480; SR=24000
PAPER=(240,231,208); LINE=(214,202,176); LINE2=(190,176,148); INK=(255,255,255); YEL=(255,214,64); DARK=(34,30,46)
RED=(226,72,72); TEAL=(28,140,150); GLASS=(150,214,236); SKIN=(236,184,140); ORG=(242,128,40); WHT=(252,252,250); BOOT=(60,52,70); HAIR=(120,76,44)
PAL={'T':TEAL,'G':GLASS,'S':SKIN,'K':DARK,'O':ORG,'W':WHT,'B':BOOT,'E':DARK,'Y':(255,190,40),'R':(128,136,150)}
SPR=["....TTTTTTTT....",
     "...TTTTTTTTTT...",
     "..TTTTTTTTTTTT..",
     "..TTGGGGGGGGTT..",
     "..TGGEGGGGEGGT..",
     "..TGGGGGGGGGGT..",
     "..TTSSSSSSSSTT..",
     "...TSSRRRRSST...",
     "....TSSSSSST....",
     "..OOOOOYYOOOOO..",
     ".WOOOOOYYOOOOOW.",
     ".WW.OOOOOOOO.WW.",
     "....OOOOOOOO....",
     "....OOO..OOO....",
     "...BBBB..BBBB...",
     "..BBBBB..BBBBB.."]
assert all(len(r)==16 for r in SPR) and len(SPR)==16
CELLS=[(r,c,SPR[r][c]) for r in range(16) for c in (range(16) if r%2==0 else range(15,-1,-1)) if SPR[r][c]!='.']
NC=len(CELLS)
# ---------- voz e tempos
voz=[sf.read(f'm_{i}.wav')[0].astype('f4') for i in range(7)]
T=[];t=0.05
for i,v in enumerate(voz): T.append((t,t+len(v)/SR)); t=T[-1][1]+(.24 if i==0 else .14)
TOT=round((T[6][1]+.25)*FPS)/FPS; N=round(TOT*FPS)
B=[0]+[T[i][0]-.07 for i in range(1,7)]+[TOT]
CAP=["O bigode|do Mário|foi um jeito de|*economizar pixels",
"*Em 1981,|no fliperama de|Donkey Kong,|ele tinha só|*16 por 16 pixels",
"Nesse tamanho,|não sobrava espaço|para desenhar|*uma boca",
"Então|*Shigeru Miyamoto|desenhou|*um bigode.|Ele faz o papel|da boca e gasta|*menos pixels",
"Cabelo também|*não cabia.|A solução|foi *um boné",
"E as|*luvas brancas|deixavam ver|os braços|no meio do pulo",
"Um dos visuais|mais famosos|dos games|saiu de uma|*conta de pixels.|E, no fim|das contas,"]
caps=[]
for (a,b),c in zip(T,CAP):
    p=c.split('|'); w=[len(x.replace('*',''))+3+(3 if x[-1] in ',.' else 0) for x in p]; s=a
    for x,k in zip(p,w):
        e=s+(b-a)*k/sum(w); caps.append((s,e,x)); s=e
# ---------- texto
@lru_cache(None)
def txt(s,size,c,stroke=0,cap=1):
    f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf' if cap else 'ps.ttf',size); b=f.getbbox(s,stroke_width=stroke)
    im=Image.new('RGBA',(b[2]-b[0]+2,b[3]-b[1]+2)); ImageDraw.Draw(im).text((-b[0]+1,-b[1]+1),s,font=f,fill=c,stroke_width=stroke,stroke_fill=(20,16,30))
    return np.array(im)
@lru_cache(None)
def ctxt(s):  # legenda com destaque: palavras apos * em amarelo
    f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',104)
    parts=[];hl=False
    for w in s.split(' '):
        if w.startswith('*'): hl=True; w=w[1:]
        parts.append((w,hl))
    if s.startswith('*'): parts=[(w,True) for w,_ in parts]
    size=104
    while True:
        f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',size); full=' '.join(w for w,_ in parts)
        b=f.getbbox(full,stroke_width=12); wd=b[2]-b[0]+22*(len(parts)-1)
        if wd<=880: break
        size-=4
    im=Image.new('RGBA',(wd+4,b[3]-b[1]+4)); d=ImageDraw.Draw(im); x=-b[0]+2
    for i,(w,h) in enumerate(parts):
        ww=w+(' ' if i<len(parts)-1 else '')
        d.text((x,-b[1]+2),ww,font=f,fill=YEL if h else INK,stroke_width=12,stroke_fill=(20,16,30)); x+=f.getlength(ww)+22
    return np.array(im)
def put(F,im,cx,cy,k=1,anchor='c'):
    if k!=1: im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR)
    h,w=im.shape[:2]; x=int({'c':cx-w/2,'l':cx,'r':cx-w}[anchor]); y=int(cy-h/2)
    x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0:return
    s=im[y0-y:y1-y,x0-x:x1-x]; a=s[...,3:].astype(np.uint16); d=F[y0:y1,x0:x1]
    d[:]=((s[...,:3]*a+d*(255-a))//255).astype(np.uint8)
def pop(t): return 1 if t>.14 else .78+.3*(t/.09) if t<.09 else 1.08-.08*(t-.09)/.05
def caption(F,t):
    cur=[c for c in caps if c[0]<=t]
    if not cur: return
    a,b,s=cur[-1]
    if t>b+.35: return
    put(F,ctxt(s),W//2,1320,pop(t-a))
# ---------- desenho em baixa resolucao
def R(L,x,y,w,h,c):
    x0,y0=max(0,int(round(x))),max(0,int(round(y))); x1,y1=min(LW,int(round(x+w))),min(LH,int(round(y+h)))
    if x1>x0 and y1>y0: L[y0:y1,x0:x1]=c
def paper(L,ox=0,oy=0,cs=13):
    L[:]=PAPER
    for x in range(int(ox)%cs-cs,LW,cs): R(L,x,0,1,LH,LINE)
    for y in range(int(oy)%cs-cs,LH,cs): R(L,0,y,LW,1,LINE)
def cell(L,x,y,cs,c,g=1.):  # celula pintada, cresce do centro
    if g<=0: return
    s=(cs-1)*min(1,g); R(L,x+1+(cs-1-s)/2,y+1+(cs-1-s)/2,s,s,c)
def grid(L,gx,gy,cs,n=16,col=LINE2):
    for i in range(n+1): R(L,gx+i*cs,gy,1,n*cs+1,col); R(L,gx,gy+i*cs,n*cs+1,1,col)
def sprite(L,gx,gy,cs,rows=SPR,skip=(),over={}):
    for r,row in enumerate(rows):
        for c,ch in enumerate(row):
            ch=over.get((r,c),ch)
            if ch!='.' and (r,c) not in skip: cell(L,gx+c*cs,gy+r*cs,cs,PAL[ch])
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
GX,GY,CS=31,92,13
SND=[]
def painted(L,k,gx=GX,gy=GY,cs=CS,fr=2.5):
    k0=int(k)
    for i,(r,c,ch) in enumerate(CELLS[:min(NC,k0+3)]):
        cell(L,gx+c*cs,gy+r*cs,cs,PAL[ch],(k-i)/fr+.34)
    return CELLS[min(NC-1,k0)]
def pencil(L,x,y):  # cursor de pincel original
    for i in range(10): R(L,x+2+i,y-3-i,3,3,DARK if i<2 else YEL if i<8 else RED)
LOOP0=int(NC*.15)
def scene(t):
    i=max(j for j in range(7) if B[j]<=t); u=(t-B[i])/(B[i+1]-B[i]); lt=t-B[i]
    L=np.empty((LH,LW,3),np.uint8); hud=[]
    if i==0:
        paper(L,0,t*20); grid(L,GX,GY,CS)
        k=LOOP0+(NC-LOOP0)*ease(lt/2.7)**.8
        r,c,_=painted(L,k); pencil(L,GX+c*CS+CS/2,GY+r*CS+CS/2) if k<NC else None
        hud=[('16 x 16',W//2,250,DARK)]
    elif i==1:
        z=1-.5*ease((lt-1.2)/1.2); cs=CS*z; gx=135-8*cs; gy=195-8*cs
        paper(L,0,t*20); grid(L,gx,gy,cs); sprite(L,gx,gy,cs)
        n=min(256,int(256*ease(lt/2.2)))
        hud=[('1981',W//2,180,RED),(f'{n} px',W//2,290,DARK)]
        if lt>2.6:  # tamanho real ao lado
            g=ease((lt-2.6)/.4); x0=212; y0=170
            for r,row in enumerate(SPR):
                for c,ch in enumerate(row):
                    if ch!='.' and g>.5: L[y0+r,x0+c]=PAL[ch]
            R(L,x0-3,y0+19,22,1,DARK); hud.append(('real',(x0+8)*S,(y0+28)*S,DARK))
    elif i in(2,3):
        cs=22; gx=135-8*cs; gy=40  # zoom no rosto (linhas 0-9)
        paper(L,0,t*20,cs);
        rows=[r for r in SPR]
        mouth=[(7,c) for c in range(6,10)]
        if i==2:
            over={p:'S' for p in mouth}; sprite(L,gx,gy,cs,rows[:10],over=over)
            bl=(int(lt*4)%2==0)
            for (r,c) in mouth:
                if bl:
                    x,y=gx+c*cs,gy+r*cs; R(L,x,y,cs+1,2,RED);R(L,x,y+cs-1,cs+1,2,RED);R(L,x,y,2,cs+1,RED);R(L,x+cs-1,y,2,cs+1,RED)
            hud=[('boca?',W//2,(gy+10*cs+18)*S,RED)]
        else:
            k=ease((lt-.4)/1.4)*6
            over={(7,c):'S' for c in range(6,10)}
            band=[(7,c) for c in range(6,10)]+[(6,7),(6,8)]
            for j,p in enumerate(band):
                if k>j: over[p]='R'
                if j<int(k)+1 and abs(k-j)<.2 and lt<2: SND.append((t,'p'))
            sprite(L,gx,gy,cs,rows[:10],over=over)
            if k>=6:
                hud=[('1 bloco: nariz + boca',W//2,(gy+10*cs+18)*S,DARK)]
                if lt>2.6: hud.append(('menos px',W//2,(gy+10*cs+40)*S,TEAL))
        grid(L,gx,gy,cs,16,LINE2) if False else None
    elif i==4:
        cs=22; gx=135-8*cs; gy=40
        paper(L,0,t*20,cs)
        g=ease((lt-1.3)/1.0)
        skip=[(r,c) for r in range(0,3) for c in range(16) if SPR[r][c]=='T']
        sprite(L,gx,gy,cs,[r for r in SPR[:10]],skip=skip,over={(6,7):'R',(6,8):'R'})
        rnd=random.Random(int(t*12))
        for (r,c) in skip:  # fios soltos x bloco
            if (c+r*3)/40<g: cell(L,gx+c*cs,gy+r*cs,cs,TEAL)
            else:
                for q in range(3):
                    x=gx+c*cs+rnd.randrange(cs); y=gy+r*cs-rnd.randrange(cs)
                    for h in range(rnd.randrange(3,8)): R(L,x+math.sin(h+t*6)*2,y+h*2,2,2,HAIR)
        hud=[('cabelo' if g<.5 else 'um bloco',W//2,(gy+10*cs+18)*S,HAIR if g<.5 else TEAL)]
    elif i==5:
        cs=11; ph=(lt*1.25)%1; jy=-math.sin(ph*math.pi)*70; gx=135-8*cs; gy=110+jy
        paper(L,lt*-40,0,cs)
        for q in (3,2,1):  # rastro das luvas
            pq=(ph-q*.05)%1; y=110-math.sin(pq*math.pi)*70
            for (r,c) in [(10,1),(11,1),(11,2),(10,14),(11,13),(11,14)]:
                R(L,gx+c*cs+3+q*5,y+r*cs+3,cs-6,cs-6,(250,196,90))
        sprite(L,gx,gy,cs)
        R(L,gx+cs*2,288,cs*12,3,LINE2)
        if ph<.04 and lt>.1: SND.append((t,'j'))
    else:
        cs=CS; paper(L,0,t*20); grid(L,GX,GY,CS)
        end=TOT-1.1
        if t<end: sprite(L,GX,GY,CS)
        else: painted(L,NC-(NC-LOOP0)*ease((t-end)/1.0),fr=1)
        hud=[('SUB',0,0,0)] if 2.0<lt<4.4 else [('16 x 16 = 256',W//2,250,DARK)]
    return L,hud
def frame(t):
    L,hud=scene(t)
    F=np.kron(L,np.ones((S,S,1),np.uint8)) if False else cv2.resize(L,(W,H),interpolation=cv2.INTER_NEAREST)
    F[::4]=(F[::4]*.93).astype(np.uint8)
    for s,x,y,c in hud:
        if s=='SUB':
            im=txt('Inscreva-se:',64,YEL,9); put(F,im,W//2,150)
            put(F,txt('um segredo dos games a cada 2 dias',54,INK,9),W//2,235); continue
        put(F,txt(s,64 if len(s)<10 else 56 if len(s)<15 else 40,c,0,0),x,y)
    caption(F,t)
    return F
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='still':
        for a in sys.argv[2:]: cv2.imwrite(f'st_{a}.png',cv2.cvtColor(frame(float(a)),cv2.COLOR_RGB2BGR))
        print('TOT',TOT,'B',[round(b,2) for b in B]); sys.exit()
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p v_tmp.mp4',shell=True,stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(frame(f/FPS).tobytes())
    p.stdin.close(); p.wait()
    # audio: voz + tique de pincel + base suave
    mix=np.zeros(int(TOT*SR)+SR,'f4')
    for (a,b),v in zip(T,voz): s=int(a*SR); mix[s:s+len(v)]+=v
    tt=np.arange(len(mix))/SR
    pad=sum(np.sin(2*np.pi*f*tt) for f in (110,164.8,220))*.012*(.6+.4*np.sin(2*np.pi*tt/4))
    mix+=pad.astype('f4')
    def tick(t0,f,d,a):
        s=int(t0*SR); n=int(d*SR); e=np.exp(-np.arange(n)/(n/5)); seg=mix[s:s+n]; seg+=(a*e*np.sin(2*np.pi*f*np.arange(n)/SR))[:len(seg)]
    for k in range(LOOP0,NC,3):  # pinceladas da cena 1
        tk=2.7*(((k-LOOP0)/(NC-LOOP0))**(1/.8)); tick(.05+tk*.95,900+(k%5)*80,.03,.05)
    last=-1
    for t0,kind in sorted(SND):
        if t0-last<.12: continue
        last=t0; tick(t0,700 if kind=='p' else 320,.05 if kind=='p' else .12,.08)
    mix=mix[:int(TOT*SR)]; mix/=max(1,abs(mix).max()/.95)
    sf.write('mix.wav',mix,SR)
    subprocess.check_call(f'ffmpeg -v error -y -i v_tmp.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-15:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 192k -movflags +faststart -t {TOT} out.mp4',shell=True)
    print('ok',TOT)
