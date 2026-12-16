import numpy as np, math, random, re
from PIL import Image, ImageDraw, ImageFont
random.seed(4); W,H=640,360
src=open('v.py').read(); ns={'np':np}; exec(src[src.index('SP=[['):src.index('COL=[')],ns); A=ns['A']
GOLD=(255,200,72);DG=(176,112,32);CY=(72,206,240);INK=(240,232,255);PUR=(178,120,255)
st=[(10,8,28),(22,14,52),(44,22,88),(84,36,128),(124,52,140)]
bay=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
yy,xx=np.mgrid[0:H,0:W]; v=np.clip(yy/H*1.05,0,.999)*(len(st)-1); i=np.minimum((v+(bay[yy%4,xx%4]-.5)*.9).round().astype(int),len(st)-1)
L=np.array(st,np.uint8)[np.maximum(i,0)]
for _ in range(260):
    x,y=random.randrange(W),random.randrange(250)
    if 244<x<500 and 135<y<222: continue
    L[y,x]=random.choice([(120,100,170),(190,170,230),INK])
im=Image.fromarray(L); d=ImageDraw.Draw(im)
# lua, montanhas e ruinas
m1=Image.new('L',(W,H)); q=ImageDraw.Draw(m1); q.ellipse([532,36,588,92],fill=255); q.ellipse([520,30,574,84],fill=0); im.paste((206,170,255),(0,0),m1)
def ridge(y,a,c,s):
    random.seed(s); p=[(0,H)]; x=0
    while x<=W+30: p.append((x,y+random.randint(-a,a))); x+=random.randint(18,40)
    d.polygon(p+[(W,H)],fill=c)
ridge(268,16,(46,22,84),1); ridge(300,12,(28,14,56),2)
random.seed(9)
for x in list(range(14,120,26))+list(range(530,640,26)):
    h=random.randint(40,100); c=(18,10,40); d.rectangle([x,318-h,x+11,330],fill=c); d.rectangle([x-3,315-h,x+14,319-h],fill=c)
    d.rectangle([x+3,322-h,x+3,330],fill=(38,22,74))
ridge(328,5,(12,7,28),3)
L=np.array(im)
def blit(m,x,y,c,z=1):
    m=np.kron(m,np.ones((z,z),bool)); h,w=m.shape; L[y:y+h,x:x+w][m]=c
for r,(k,c) in enumerate([(1,PUR),(0,CY),(2,(232,90,150))]):
    for q in range(4):
        blit(A[k][q%2],18+q*24,120+r*22,c); blit(A[k][q%2],530+q*24,120+r*22,c)
# ouroboros: serpente mordendo o rabo
cx,cy,R=186,180,40; yy,xx=np.mgrid[0:H,0:W]; dx,dy=xx-cx,yy-cy; rr=np.hypot(dx,dy); an=(np.arctan2(dy,dx)+math.pi/2)%(2*math.pi)/(2*math.pi)
th=2+6*np.minimum(1,an*2.2); body=(abs(rr-R)<th)&(an<.965); out=(abs(rr-R)<th+2)&(an<.97)
L[out]=(30,12,40); L[body]=GOLD; L[body&(rr>R+th*.35)]=DG; L[body&((an*44).astype(int)%2==0)&(rr<R-th*.1)]=(255,232,150)
im=Image.fromarray(L); d=ImageDraw.Draw(im)
hx,hy=cx-9,cy-R
d.polygon([(hx-13,hy-8),(hx+2,hy-10),(hx+15,hy-4),(hx+15,hy-1),(hx+3,hy),(hx+15,hy+2),(hx+13,hy+6),(hx+2,hy+10),(hx-13,hy+8)],fill=GOLD,outline=(30,12,40))
d.rectangle([hx+1,hy-6,hx+4,hy-4],fill=(190,40,230)); L=np.array(im)
blit(A[0][0],cx-16,cy-10,CY,3)
im=Image.fromarray(L); d=ImageDraw.Draw(im); d.fontmode='1'
F=lambda s:ImageFont.truetype('ps.ttf',s)
for o,c in((3,(30,12,40)),(0,GOLD)): d.text((248+o,146+o),'OURONOS',font=F(32),fill=c)
t=np.array(im); hi=(t==np.array(GOLD)).all(2); hi[:,:246]=False; hi[:163]=False; t[hi]=(232,140,48); im=Image.fromarray(t); d=ImageDraw.Draw(im); d.fontmode='1'
d.text((250,192),'CURIOSIDADES DE VIDEOGAME',font=F(8),fill=INK); d.text((250,206),'POR QUEM FAZ VIDEOGAME',font=F(8),fill=CY)
b=im.resize((2560,1440),0); b.save('/home/claude/out/ouronos_banner_v1.0.png')
p=b.copy(); ImageDraw.Draw(p).rectangle([507,508,2053,931],outline='red',width=4)
s=Image.new('RGB',(1280,1080)); s.paste(p.resize((1280,720)),(0,0)); s.paste(b.crop((507,508,2053,931)).resize((1280,350)),(0,725)); s.save('b_prev.png')
