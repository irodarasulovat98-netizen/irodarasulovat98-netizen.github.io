import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from robot import robot
K='/tmp/claude-0/-home-user-irodarasulovat98-netizen-github-io/c1a26dd0-1056-5a4e-b646-5a80a928494f/scratchpad/kokoro/'
k=Kokoro(K+'kokoro-v1.0.onnx',K+'voices-v1.0.bin')
SP={"hook":1.05,"q":1.04,"reveal":0.97,"nope":1.04,"hype":1.12,"calm":0.98}
parts=[];st=[];t=0
for m,txt,_ in json.load(open('scenes.json')):
    a,sr=k.create(txt.replace('ChatGPT','Chat G P T'),voice='am_puck',speed=SP[m],lang='en-us')
    g=np.zeros(int(sr*0.6),dtype=a.dtype); parts+=[a,g]; st.append(t); t+=(len(a)+len(g))/sr
sf.write('raw_p.wav',np.concatenate(parts),sr); robot('raw_p.wav','vo.wav')
json.dump([round(x/1.10/0.93,3) for x in st],open('starts.json','w'))
