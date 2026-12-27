import sys,numpy as np,soundfile as sf,subprocess
def robot(inp,out):
    subprocess.run(['ffmpeg','-y','-v','error','-i',inp,'-af','asetrate=24000*1.10,aresample=48000,atempo=0.93','-ac','1','_p.wav'],check=True)
    a,sr=sf.read('_p.wav'); t=np.arange(len(a))/sr
    ring=a*(0.72+0.28*np.sin(2*np.pi*55*t))              # metallic buzz
    d1,d2=int(0.0045*sr),int(0.009*sr); y=ring.copy()
    y[d1:]+=0.45*ring[:-d1]; y[d2:]+=0.3*ring[:-d2]       # tin-can comb
    sf.write('_r.wav',(y/np.max(np.abs(y))*0.9).astype(np.float32),sr)
    subprocess.run(['ffmpeg','-y','-v','error','-i','_r.wav','-af','highpass=f=120,equalizer=f=2500:t=q:w=1:g=3,chorus=0.7:0.8:18:0.3:0.25:2,loudnorm=I=-16:TP=-1.5','-ar','48000','-ac','1',out],check=True)
if __name__=='__main__': robot(sys.argv[1],sys.argv[2])
