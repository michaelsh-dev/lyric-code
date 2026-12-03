import os
import numpy as np, cv2, subprocess, re, math, random, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lyrics
# Lokasi ffmpeg: otomatis pakai path di bawah kalau ada, kalau tidak pakai 'ffmpeg' dari PATH
FFMPEG = next((p for p in [r"C:\Users\Lenovo\Documents\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"] if os.path.exists(p)), "ffmpeg")
W,H,FPS = 1080,1920,60
SUB=1      # 1 = disarankan. (>1 = rata-rata sub-frame, lebih lambat dan bisa muncul bayangan ganda)
TICKS=4    # resolusi internal kamera per frame
CF=FPS*TICKS
DUR = float(sys.argv[1]); OUT = sys.argv[2]
CH0 = float(sys.argv[4]) if len(sys.argv)>4 else 0.0
CH1 = float(sys.argv[5]) if len(sys.argv)>5 else DUR
import os
_FONTS = ["font.ttf",
 "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
 "C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/courbd.ttf",
 "/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf",
 "/Library/Fonts/Courier New Bold.ttf"]
_fp = next((f for f in _FONTS if os.path.exists(f)), None)
if _fp is None: raise SystemExit("Font monospace tidak ketemu. Taruh file font monospace tebal bernama font.ttf di folder ini.")
FONT = ImageFont.truetype(_fp, 150)
CW = FONT.getlength("M"); LH = 250; LM = 3200; IMH = 200
PAL = [(167,112,255),(255,166,64),(70,200,255),(60,225,170),(255,92,120),(255,215,70),(120,170,255)]
DIM = (110,120,140)
def codify(t, seed):
    rnd = random.Random(seed); w = re.findall(r"[\w']+", t.lower())
    if not w: return t
    if len(w)==1: return w[0]+"()"
    head = "_".join(w[:2]) if rnd.random()<.5 else w[0]
    rest = w[1:] if head==w[0] else w[2:]
    s = head
    if rest:
        s += "(" + ".".join(rest[:3])
        if len(rest)>3: s += "::" + "_".join(rest[3:])
        s += ")"
    return s
def tokens(code, off=0):
    out=[]; ci=off
    for m in re.finditer(r"\w+|[^\w]+", code):
        s=m.group()
        if re.match(r"\w",s): col=PAL[ci%len(PAL)]; ci+=1
        else: col=DIM
        out.append((s,col))
    return out
L=[]
for i,(t0,txt) in enumerate(lyrics.LINES):
    code = txt if re.search(r"[().:_]",txt) else codify(txt,i)
    if i%3==2 and not code.endswith(";"): code+=";"
    L.append((t0,code,tokens(code,i*2)))
n=len(L)
for _i,(_t,_c,_k) in enumerate(L):
    if len(_c)>55: print(f'INFO: baris {_i+1} sangat panjang ({len(_c)} karakter). Tetap dirender, tapi kecil/susah dibaca; sebaiknya dipecah jadi 2 baris.')
indent=[(i%3)*2*CW for i in range(n)]
def lineimg(toks,nch,cursor,lm,bar,flash=False,rm=0):
    total=sum(len(s) for s,_ in toks); wpx=int(lm+total*CW+rm+60)
    im=np.zeros((IMH,wpx,3),np.uint8)
    if bar: im[:,:]=(26,18,10)  # BGR-ish placeholder (RGB used below via PIL)
    pim=Image.fromarray(im[...,::-1].copy()) if bar else Image.fromarray(im)
    d=ImageDraw.Draw(pim); x=lm; left=nch; last=None
    for s,c in toks:
        if left<=0: break
        seg=s[:left]
        for k,chh in enumerate(seg):
            col=c
            if flash and left-k==1 and s is not None and (len(seg)-k)==1 and nch==left: col=tuple(int(v*0.4+255*0.6) for v in c)
            d.text((x,12),chh,font=FONT,fill=col); x+=CW
        left-=len(seg)
    if cursor: d.rectangle([x+6,25,x+24,185],fill=(235,240,255))
    return np.asarray(pim), x
def typing_end(i):
    t0=L[i][0]; nxt=L[i+1][0] if i+1<n else t0+5
    return t0+min(0.7*(nxt-t0),0.065*len(L[i][1])+0.5)
def nchars(i,t):
    te=typing_end(i); k=(t-L[i][0])/max(te-L[i][0],0.1)
    return int(min(max(k,0),1)*len(L[i][1])+0.5)
# static images
def blur(img,s): return cv2.GaussianBlur(img,(0,0),s)
base=[lineimg(L[i][2],10**4,False,0,False)[0] for i in range(n)]
b1=[blur(b,5) for b in base]; b2=[blur(b,12) for b in base]
head_toks=tokens("desember.rs  >  fn desember() -> Pain {",3)
head=lineimg([(s,(70,80,100) if c==DIM else tuple(int(v*0.35) for v in c)) for s,c in head_toks],10**4,False,0,False)[0]
ease=lambda x:(lambda y:y*y*(3-2*y))(min(max(x,0),1))
# ---- camera path ----
N=int(DUR*CF)+TICKS; ANG=[-9,11,-13,8,-7,12,-10,9]
T_OUT=min(typing_end(n-1)+0.5, DUR-2.5)
def target(t):
    a=-1
    for i in range(n):
        if t>=L[i][0]-0.2: a=i
    outro = t>=T_OUT
    if a<0: a=0
    t0=L[a][0]; nxt=t0
    prog=ease((t-t0)/max(typing_end(a)-t0,0.1))
    lw=indent[a]+len(L[a][1])*CW+120
    fit=min(1.0,max(0.58,0.82*W/lw))
    sc=fit*(1.0+0.18*prog)
    dip=0.0
    for i in range(n):
        u=(t-(L[i][0]-0.4))/0.75
        if 0<u<1: dip=max(dip,math.sin(math.pi*u))
    sc*=(1-0.62*dip)
    ang=ANG[a%len(ANG)]*(1+0.8*dip)
    nc=nchars(a,t) if t>=L[a][0] else 0
    curx=indent[a]+nc*CW
    cx=curx-0.12*W/sc; cy=a*LH-0.07*H/sc
    px=0.00028*math.sin(a*1.7+t*0.8)+0.00018*dip*(1 if a%2 else -1)
    py=0.00040*math.cos(a*1.3+t*0.7)
    if outro:
        lw_=indent[n-1]+len(L[n-1][1])*CW
        sc=max(0.34,min(0.7,0.86*W/(lw_+200))); cx=lw_/2; cy=(n-1)*LH-LH*1.6; ang=0; px=py=0
    return cx,cy,math.log(sc),ang,px,py
tg=np.array([target(f/CF) for f in range(N)])
# spring follow
def spring(arr,w,z):
    out=np.zeros_like(arr); x=arr[0]; v=0.0; dt=1/CF; sub=2
    for f in range(len(arr)):
        for _ in range(sub):
            h=dt/sub; acc=w*w*(arr[f]-x)-2*z*w*v
            v+=acc*h; x+=v*h
        out[f]=x
    return out
cam=np.stack([spring(tg[:,0],11.0,0.9),spring(tg[:,1],12.0,0.85),spring(tg[:,2],10.0,0.7),
              spring(tg[:,3],6.0,0.7),spring(tg[:,4],5.0,0.9),spring(tg[:,5],5.0,0.9)],1)
cam[:,0]=tg[:,0]*0+cam[:,0]
def mat(f,ox,oy,flip=False):
    cx,cy,ls,ang,px,py=cam[f]; t=f/CF
    px=max(-0.00018,min(0.00018,px)); py=max(-0.00012,min(0.00012,py))
    cx+=40*math.sin(t*2.3)+18*math.sin(t*5.1); cy+=28*math.cos(t*1.9)
    s=math.exp(ls)
    for i in range(n):
        d=t-L[i][0]
        if 0<=d<1.2: s*=1+0.0+0.0
    punch=0
    for i in range(n):
        d=t-L[i][0]
        if d>=0: punch+=0.11*math.exp(-d*7)
    s*=1+punch
    r=math.radians(ang+0.4*math.sin(t*1.3))
    Tw=np.array([[1,0,ox-cx],[0,1,oy-cy],[0,0,1]],float)
    A=np.array([[s*math.cos(r),-s*math.sin(r),0],[s*math.sin(r),s*math.cos(r),0],[px,py,1]],float)
    Ts=np.array([[1,0,W/2],[0,1,H*0.5],[0,0,1]],float)
    return Ts@A@Tw
def visible(M,w,h):
    pts=np.array([[0,0,1],[w,0,1],[w,h,1],[0,h,1]],float).T
    q=M@pts
    if (q[2]<=0.02).any(): return False
    xs=q[0]/q[2]; ys=q[1]/q[2]
    return not (xs.max()<-50 or xs.min()>W+50 or ys.max()<-50 or ys.min()>H+50)
HALF=2600
def place(canvas,img,ox,oy,f,a,post=None):
    cxw=cam[f,0]
    x0=int(max(0,cxw-ox-HALF)); x1=int(min(img.shape[1],cxw-ox+HALF))
    if x1-x0<4: return
    sub=img[:,x0:x1]
    if post is not None: sub=post(sub)
    put(canvas,sub,mat(f,ox+x0,oy),a)
def put(canvas,img,M,a):
    if a<0.02 or not visible(M,img.shape[1],img.shape[0]): return
    wp=cv2.warpPerspective(img,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(0,0,0))
    cv2.addWeighted(canvas,1.0,wp,a,0,canvas)
proc=subprocess.Popen([FFMPEG,"-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
  "-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-crf","18",OUT],stdin=subprocess.PIPE)
def draw(f):
    t=f/CF
    canvas=np.zeros((H,W,3),np.uint8)
    a=-1
    for i in range(n):
        if t>=L[i][0]: a=i
    place(canvas,head,0,-LH*1.3,f,0.55)
    for i in range(max(0,a-6),a):
        d=a-i
        al=0.75 if d==1 else 0.5 if d==2 else 0.33 if d==3 else 0.2
        al=min(1.0,al+0.25*max(0,1-(t-L[a][0])/0.5)) if d==1 else al
        img=base[i] if d==1 else (b1[i] if d<4 else b2[i])
        place(canvas,img,indent[i],i*LH,f,al)
    if a>=0:
        nch=nchars(a,t); typing=nch<len(L[a][1])
        cur= typing or int(t*2.5)%2==0
        img,_=lineimg(L[a][2],nch,cur,LM,True,flash=typing and (t*FPS)%2<1,rm=3800)
        place(canvas,img,indent[a]-LM,a*LH,f,1.0)
        place(canvas,img,indent[a]-LM,a*LH+IMH+30,f,0.16,post=lambda z:cv2.GaussianBlur(z[::-1].copy(),(0,0),7))
    # motion blur from camera speed
    if SUB==1 and f>=TICKS:
        s=math.exp(cam[f,2]); dx=abs(cam[f,0]-cam[f-TICKS,0])*s; dy=abs(cam[f,1]-cam[f-TICKS,1])*s
        dz=abs(cam[f,2]-cam[f-TICKS,2])*400
        sx=min(0.26*dx+0.07*dz,9); sy=min(0.26*dy+0.07*dz,9)
        if sx>0.8 or sy>0.8: canvas=cv2.GaussianBlur(canvas,(0,0),sigmaX=max(sx,0.01),sigmaY=max(sy,0.01))
    sm=cv2.resize(canvas,(W//4,H//4),interpolation=cv2.INTER_AREA)
    sm=cv2.GaussianBlur(sm,(0,0),7); up=cv2.resize(sm,(W,H),interpolation=cv2.INTER_LINEAR)
    canvas=cv2.addWeighted(canvas,1.0,up,0.5,0)
    pu=sum(0.11*math.exp(-(t-L[i][0])*7) for i in range(n) if t>=L[i][0])
    sh=int(min(16,pu*110))
    if sh>1:
        canvas[...,0]=np.roll(canvas[...,0],sh,axis=1); canvas[...,2]=np.roll(canvas[...,2],-sh,axis=1)
        canvas=cv2.convertScaleAbs(canvas,alpha=1+pu*0.9,beta=0)
    fade=min(1,t/0.6)*min(1,(DUR-t)/1.2)
    if fade<1: canvas=(canvas*fade).astype(np.uint8)
    return canvas
OFFS=[int(round(k*TICKS*0.75/SUB)) for k in range(SUB)]
for f in range(int(CH0*FPS),int(CH1*FPS)):
    if SUB==1:
        out=draw(f*TICKS)
    else:
        acc=None
        for o in OFFS:
            c=draw(f*TICKS+o).astype(np.float32)
            acc=c if acc is None else acc+c
        out=(acc/SUB).astype(np.uint8)
    proc.stdin.write(out.tobytes())
proc.stdin.close(); proc.wait()