import json,subprocess,numpy as np,soundfile as sf
w=json.load(open('words.json'))['words']; st=json.load(open('starts.json'))
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','vo.wav'],capture_output=True,text=True).stdout)+1.2
sr=48000; n=int(dur*sr); bp=np.zeros(n)
def tone(t0,f,L=0.12,a=0.25):
    s=max(0,int(t0*sr)); m=min(int(L*sr),n-s)
    if m<=0: return
    tt=np.arange(m)/sr; bp[s:s+m]+=a*np.sign(np.sin(2*np.pi*f*tt))*np.minimum(1,(L-tt)/0.03)*np.minimum(1,tt/0.005)
for x in w:
    k=''.join(c for c in x['word'].lower() if c.isalpha())
    if k=='beep': tone(x['start']-0.02,1320)
    if k=='boop': tone(x['start']-0.02,660)
    if k=='error': tone(x['start'],220,0.2,0.18)
    if k=='saved': tone(x['end'],1760,0.08); tone(x['end']+0.1,2350,0.1)
    if k in('wow','whoa'): tone(x['start'],880,0.06,0.12); tone(x['start']+0.07,1320,0.08,0.12)
sf.write('beeps.wav',(bp*0.5).astype(np.float32),sr)
hit=[x['start'] for x in w if '5,000' in x['word'] or 'hacked' in x['word']]
t=np.arange(n)/sr; out=np.zeros(n)
ch=[[261.63,329.63,392],[220,261.63,329.63],[174.61,220,261.63],[196,246.94,293.66]]
for k in range(int(dur//8)+1):
    a=int(k*8*sr); b=min(n,int((k*8+8.6)*sr))
    if a>=n: break
    tt=t[a:b]-k*8; env=np.minimum(1,tt/1.5)*np.minimum(1,np.maximum(0,(8.6-tt)/1.5))
    for f in ch[k%4]: out[a:b]+=0.045*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt+0.5))
    for j in range(32):
        s=int((k*8+j*0.25)*sr)
        if s>=n: break
        f=ch[k%4][[0,1,2,1][j%4]]*2; L=min(int(0.3*sr),n-s); out[s:s+L]+=0.015*np.exp(-np.arange(L)/sr*10)*np.sign(np.sin(2*np.pi*f*np.arange(L)/sr))
sf.write('music.wav',(np.tanh(out*1.5)*0.6).astype(np.float32),sr)
D='../../film/race/sfx/'
ins=['-i','vo.wav','-i','music.wav','-i','beeps.wav']; fl=['[1:a]volume=0.45[m]','[2:a]volume=0.8[b]']; k=3
for i,s in enumerate(st[1:],1):
    ins+=['-i',D+('wh1.wav' if i%2 else 'wh2.wav')]; ms=int(max(0,s-0.25)*1000); fl.append(f'[{k}:a]volume=0.35,adelay={ms}|{ms}[s{k}]'); k+=1
for s in hit:
    ins+=['-i',D+'impact.wav']; ms=int(s*1000); fl.append(f'[{k}:a]volume=0.4,adelay={ms}|{ms}[s{k}]'); k+=1
mix='[0:a][m][b]'+''.join(f'[s{j}]' for j in range(3,k))+f'amix=inputs={k}:normalize=0:duration=longest,loudnorm=I=-15:TP=-1.5[a]'
subprocess.run(['ffmpeg','-y','-v','error']+ins+['-filter_complex',';'.join(fl+[mix]),'-map','[a]','-ar','48000','-ac','2','mix.wav'],check=True)
