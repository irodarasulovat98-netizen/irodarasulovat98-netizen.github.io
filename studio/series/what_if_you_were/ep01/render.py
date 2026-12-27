import json,subprocess,numpy as np,math,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1920,1080,30
F='/tmp/claude-0/-home-user-irodarasulovat98-netizen-github-io/c1a26dd0-1056-5a4e-b646-5a80a928494f/scratchpad/film/race/fonts/'
fc=ImageFont.truetype(F+'anton.woff2',74); ft=ImageFont.truetype(F+'anton.woff2',64); fs=ImageFont.truetype(F+'mont.woff2',30)
sc=json.load(open('scenes.json')); st=json.load(open('starts.json')); ws=json.load(open('words.json'))['words']
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','vo.wav'],capture_output=True,text=True).stdout)+1.2
ends=st[1:]+[dur]
def wt(key,after):
    for x in ws:
        if x['start']>after and key in x['word'].lower(): return x['start']
    return None
T_GEM=wt('gemini',st[11]); T_LIKE=wt('like',st[11])
imgs=[Image.open(f'img/s{i+1:02d}.png').convert('RGB').resize((2112,1188),Image.LANCZOS) for i in range(12)]
# caption groups: chunks of <=4 words, break on punctuation
groups=[];cur=[]
for w in ws:
    cur.append(w)
    if len(cur)>=4 or w['word'].strip()[-1:] in '.,?!': groups.append(cur);cur=[]
if cur: groups.append(cur)
def kb(i,t,T):
    p=t/T; im=imgs[i]; z=[1.0+0.08*p,1.08-0.08*p][i%2]; px=[0.5,0.3+0.4*p,0.7-0.4*p,0.5][i%4]
    cw,ch=int(W*1.1/z),int(H*1.1/z); x=int((2112-cw)*px); y=int((1188-ch)*0.5)
    return im.crop((x,y,x+cw,y+ch)).resize((W,H),Image.BILINEAR)
def frame(t):
    i=max(k for k in range(12) if st[k]<=t+1e-6); T=ends[i]-st[i]; lt=t-st[i]
    fr=kb(i,lt,T)
    if i>0 and lt<0.45:
        a=lt/0.45; prev=kb(i-1,ends[i-1]-st[i-1]-0.01+lt,ends[i-1]-st[i-1]+0.5); fr=Image.blend(prev,fr,a)
    d=ImageDraw.Draw(fr,'RGBA')
    # callout
    txt=sc[i][2]
    if txt and 0.5<lt<5.5:
        a=min(1,(lt-0.5)/0.25,(5.5-lt)/0.3); s=1+0.15*max(0,1-(lt-0.5)/0.2)
        f=ImageFont.truetype(F+'anton.woff2',int(64*s)) if len(txt)<24 else ImageFont.truetype(F+'mont.woff2',int(40*s))
        bb=d.textbbox((0,0),txt,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]; x,y=70,60
        d.rounded_rectangle([x-24,y-18,x+tw+28,y+th+34],18,fill=(255,140,40,int(235*a)))
        d.text((x,y-bb[1]+4),txt,font=f,fill=(20,20,30,int(255*a)))
    # captions
    g=next((g for g in groups if g[0]['start']-0.05<=t<=g[-1]['end']+0.25),None)
    if g:
        parts=[w['word'].strip() for w in g]; sp=d.textlength(' ',font=fc)
        tot=sum(d.textlength(p.upper(),font=fc) for p in parts)+sp*(len(parts)-1); x=(W-tot)/2; y=H-190
        for w,p in zip(g,parts):
            on=w['start']<=t<=w['end']+0.05; col=(255,200,60) if on else (255,255,255)
            d.text((x,y),p.upper(),font=fc,fill=col,stroke_width=7,stroke_fill=(15,15,25))
            x+=d.textlength(p.upper(),font=fc)+sp
    def banner(txt,t0,y,col):
        if t0 is None or t<t0: return
        a=min(1,(t-t0)/0.25); s=1+0.2*max(0,1-(t-t0)/0.2); f=ImageFont.truetype(F+'anton.woff2',int(84*s))
        bb=d.textbbox((0,0),txt,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]; x=(W-tw)/2
        d.rounded_rectangle([x-36,y-24,x+tw+36,y+th+40],24,fill=col+(int(240*a),))
        d.text((x,y-bb[1]+6),txt,font=f,fill=(255,255,255,int(255*a)),stroke_width=3,stroke_fill=(20,20,30,int(255*a)))
    banner('NEXT: WHAT IF YOU WERE GEMINI?',T_GEM,70,(90,70,200))
    banner('LIKE  +  SUBSCRIBE',T_LIKE,250,(230,40,40))
    # end slate
    if t>dur-1.1: d.rectangle([0,0,W,H],fill=(0,0,0,int(255*min(1,(t-dur+1.1)/0.8))))
    return fr
if len(sys.argv)>1:
    for t in map(float,sys.argv[1:]): frame(t).save(f'f_{t}.jpg',quality=85)
    sys.exit()
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','video.mp4'],stdin=subprocess.PIPE)
N=int(dur*FPS)
for n in range(N):
    p.stdin.write(frame(n/FPS).tobytes())
    if n%600==0: print(n,N,flush=True)
p.stdin.close(); p.wait(); print('done',dur)
