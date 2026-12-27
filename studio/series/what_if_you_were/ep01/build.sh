set -e
python3 voice.py
ffmpeg -v error -y -i vo.wav -ac 1 -b:a 64k asr.mp3
curl -s https://api.groq.com/openai/v1/audio/transcriptions -H "Authorization: Bearer proxy-injected" -F file=@asr.mp3 -F model=whisper-large-v3-turbo -F response_format=verbose_json -F "timestamp_granularities[]=word" > asr.json
python3 -c "import json;d=json.load(open('asr.json'));json.dump({'text':d['text'],'words':d['words']},open('words.json','w'));print(d['text'][:700])"
python3 mix.py
python3 render.py
ffmpeg -v error -y -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest What_If_You_Were_ChatGPT_ep01.mp4
echo DONE
