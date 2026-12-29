# Series intro sting (3 s): robot drops in with a bounce, blinks, title pops, beep.
import numpy as np,subprocess,sys,soundfile as sf
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
R='/home/user/irodarasulovat98-netizen.github.io/studio/series/what_if_you_were/'
F='/tmp/claude-0/-home-user-irodarasulovat98-netizen-github-io/c1a26dd0-1056-5a4e-b646-5a80a928494f/scratchpad/film/race/fonts/'
SUB=sys.argv[1] if len(sys.argv)>1 else ''
W,H,FPS,DUR=1920,1080,30,3.0
im=Image.open(R+'hero_front.png').convert('RGB'); a=np.asarray(im).astype(int)
bg=a[5,5]; d=np.abs(a-bg).sum(2)<38
# keep only background connected to the border
from scipy import ndimage
lab,_=ndimage.label(d); edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
m=np.isin(lab,list(edge)); alpha=Image.fromarray(((~m)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
rob=im.convert('RGBA'); rob.putalpha(alpha); rob=rob.resize((int(512*1.05),int(864*1.05)),Image.LANCZOS)
blink=rob.copy(); bd=ImageDraw.Draw(blink)
sx=1.05
for cx,cy in [(229,310),(379,310)]:
    bd.ellipse([ (cx-34)*sx,(cy-40)*sx,(cx+34)*sx,(cy+40)*sx],fill=(8,10,14,255)); bd.line([(cx-26)*sx,cy*sx,(cx+26)*sx,cy*sx],fill=(90,240,140,255),width=8)
# background
yy,xx=np.mgrid[0:H,0:W]; g=np.clip(1-np.hypot(xx-W*0.62,yy-H*0.5)/1300,0,1)
base=np.stack([20+40*g,18+30*g,60+90*g],2).astype(np.uint8); BG=Image.fromarray(base)
rng=np.random.default_rng(7); stars=rng.uniform([0,0],[W,H],(90,2)); ss=rng.uniform(1,4,90)
ft=ImageFont.truetype(F+'anton.woff2',150); fs=ImageFont.truetype(F+'anton.woff2',70)
words=['WHAT','IF','YOU','WERE…']
def ease(t): return 1-(1-t)**3
def frame(t):
    fr=BG.copy(); d=ImageDraw.Draw(fr,'RGBA')
    for (x,y),s in zip(stars,ss):
        a=int(120+120*np.sin(t*6+x)); d.ellipse([x-s,y-s,x+s,y+s],fill=(255,240,200,max(0,a)))
    # robot drop + bounce (0..0.9s)
    if t<0.55: y=-900+ (1050)*ease(t/0.55); sq=1.0
    elif t<0.8: p=(t-0.55)/0.25; y=150-40*np.sin(np.pi*p); sq=1-0.08*np.sin(np.pi*p)
    else: y=150+6*np.sin((t-0.8)*5); sq=1
    r=blink if 1.6<t<1.75 else rob
    rr=r.resize((r.width,int(r.height*sq)))
    fr.paste(rr,(1150,int(y+ (r.height-rr.height))),rr)
    # title words pop
    x=150
    for i,wd in enumerate(words):
        t0=0.75+i*0.22
        if t<t0: break
        p=min(1,(t-t0)/0.18); sc=0.4+0.6*ease(p)+0.12*np.sin(np.pi*p)
        f=ImageFont.truetype(F+'anton.woff2',int(150*sc))
        col=(255,200,60) if i==3 else (255,255,255)
        yy=330+(i//2)*170
        if i%2==0: x=150
        d.text((x,yy+ (150-f.size)/2),wd,font=f,fill=col,stroke_width=8,stroke_fill=(20,15,40))
        x+=d.textlength(wd,font=ft)+40
    if SUB and t>1.9:
        p=min(1,(t-1.9)/0.25); tw=d.textlength(SUB,font=fs)
        d.rounded_rectangle([150,700,150+tw+60,800],24,fill=(255,140,40,int(240*p))); d.text((180,708),SUB,font=fs,fill=(20,20,30,int(255*p)))
    if t>DUR-0.25: fr=Image.blend(fr,Image.new('RGB',(W,H)),(t-(DUR-0.25))/0.25*0.0)
    return fr
# audio: whoosh down, thump, word pops, beep-beep
sr=48000; n=int(DUR*sr); au=np.zeros(n)
tt=np.arange(int(0.55*sr))/sr; au[:len(tt)]+=0.25*np.random.default_rng(1).normal(0,1,len(tt))*np.sin(np.pi*tt/0.55)*np.exp(-0*tt)
au[:len(tt)]=np.convolve(au[:len(tt)],np.ones(30)/30,'same')
s=int(0.55*sr); L=int(0.25*sr); k=np.arange(L)/sr; au[s:s+L]+=0.8*np.sin(2*np.pi*(90-40*k/0.25)*k)*np.exp(-k*14)
for i in range(4):
    s=int((0.75+i*0.22)*sr); L=int(0.08*sr); k=np.arange(L)/sr; au[s:s+L]+=0.25*np.sin(2*np.pi*(600+i*150)*k)*np.exp(-k*40)
def blip(f,s,L=0.09):
    k=np.arange(int(L*sr))/sr; e=np.minimum(1,np.minimum(k/0.006,(L-k)/0.02)); au[int(s*sr):int(s*sr)+len(k)]+=(0.18*np.sign(np.sin(2*np.pi*f*k))+0.2*np.sin(2*np.pi*f*k))*e
blip(1320,1.62); blip(1760,1.74)
sf.write('intro.wav',np.stack([au,au],1).astype(np.float32)*0.9,sr)
out=sys.argv[2] if len(sys.argv)>2 else 'intro.mp4'
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','intro.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-shortest',out],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close(); p.wait(); frame(2.6).save('intro_chk.jpg',quality=85); frame(0.5).save('intro_chk0.jpg',quality=70)
