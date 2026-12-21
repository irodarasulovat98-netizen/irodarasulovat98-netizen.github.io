#!/usr/bin/env python3
"""Pick 1-2 line drawings (Lucide icons in ./icons) for every scene of a video.

Usage: python3 -I pick_icons.py VIDEO_ID [--force]
Writes scene.v.draw = ["icon-name", ...] into videos.json. The whiteboard
template then draws them stroke by stroke with a hand before the text appears.
Uses Groq (key injected by the environment proxy; never stored here).
"""
import json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
VJ = os.path.join(HERE, 'videos.json')
NAMES = sorted(f[:-4] for f in os.listdir(os.path.join(HERE, 'icons')) if f.endswith('.svg'))


def ask(scenes):
    prompt = ("You choose simple line-drawing icons for a whiteboard explainer video. For each scene, "
              "pick 1 or 2 icon names that show what is being SAID (concrete objects, people, actions). "
              "Use ONLY names from this list:\n" + ' '.join(NAMES) +
              "\n\nScenes (index: narration):\n" + '\n'.join(f"{i}: {s['say']}" for i, s in scenes) +
              '\n\nAnswer with JSON only: {"<index>": ["name", "name"], ...}')
    body = json.dumps({'model': 'llama-3.3-70b-versatile', 'temperature': 0.2,
                       'response_format': {'type': 'json_object'},
                       'messages': [{'role': 'user', 'content': prompt}]}).encode()
    for attempt in range(6):
        req = urllib.request.Request('https://api.groq.com/openai/v1/chat/completions', body,
                                     {'Content-Type': 'application/json', 'Authorization': 'Bearer proxy-injected'})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=120))
            return json.loads(r['choices'][0]['message']['content'])
        except Exception as e:  # rate limit: wait and retry
            print('retry', attempt, str(e)[:80], flush=True); time.sleep(20 * (attempt + 1))
    raise SystemExit('Groq failed')


def main():
    vid, force = sys.argv[1], '--force' in sys.argv
    data = json.load(open(VJ))
    v = next(x for x in data if x['id'] == vid)
    todo = [(i, s) for i, s in enumerate(v['scenes']) if force or not s['v'].get('draw')]
    ok = set(NAMES)
    for k in range(0, len(todo), 30):
        got = ask(todo[k:k + 30])
        for i, s in todo[k:k + 30]:
            names = [n for n in got.get(str(i), []) if n in ok][:2]
            if names: s['v']['draw'] = names
            print(i, names, '|', s['say'][:60])
    json.dump(data, open(VJ, 'w'), ensure_ascii=False, indent=1); open(VJ, 'a').write('\n')


if __name__ == '__main__':
    main()
