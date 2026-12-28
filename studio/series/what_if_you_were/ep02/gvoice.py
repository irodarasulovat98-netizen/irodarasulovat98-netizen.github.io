import json,base64,subprocess,urllib.request,re,numpy as np,soundfile as sf,time
from robot import robot
sc=json.load(open('scenes.json'))
STYLE=("You are a tiny, cute, super curious cartoon robot seeing the world for the first time. Perform this with BIG emotions like an animated movie character: "
"gasp and sound truly amazed on 'Whoa', 'Wow' and 'Ooh', giggle with joy, panic a little on 'Uh oh', sound embarrassed on 'Oops', "
"go wide-eyed and breathless with excitement, quick bouncy pace, playful pitch jumps, but slow and warm on the facts. Do not read these instructions aloud. Script:")
# chunks of ~8 lines
chunks=[sc[i:i+8] for i in range(0,len(sc),8)]
parts=[]
for ci,ch in enumerate(chunks):
    txt='\n'.join(x[1] for x in ch)
    body=json.dumps({"contents":[{"parts":[{"text":STYLE+"\n"+txt}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Puck"}}}}}).encode()
    for a in range(3):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent",body,{"Content-Type":"application/json","x-goog-api-key":"proxy-injected"}),timeout=300)); break
        except Exception as e: print('retry',ci,e); time.sleep(20)
    pcm=np.frombuffer(base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]),dtype=np.int16).astype(np.float32)/32768
    parts+=[pcm,np.zeros(int(24000*0.5),np.float32)]; print('chunk',ci,len(pcm)/24000,flush=True)
sf.write('graw.wav',np.concatenate(parts),24000)
robot('graw.wav','vo_beep.wav')
