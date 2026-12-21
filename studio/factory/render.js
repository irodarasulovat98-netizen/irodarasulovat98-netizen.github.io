// Render one video: node render.js VIDEO_ID AUDIO_DIR OUT_MP4 [WxH]
// Builds scene timings from the Whisper word timestamps, draws every frame of
// template.html with Playwright and pipes JPEG frames + the voiceover into ffmpeg.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');

const [id, audioDir, outMp4, size = '1080x1920'] = process.argv.slice(2);
const [W, H] = size.split('x').map(Number);
const FPS = 30;
const videos = JSON.parse(fs.readFileSync(path.join(__dirname, 'videos.json'), 'utf8'));
const video = videos.find(v => v.id === id);
if (!video) throw new Error('unknown video ' + id);
const icons = {};  // line drawings for whiteboard scenes (Lucide, ISC licence)
video.scenes.forEach(s => (s.v.draw || []).forEach(n => { const f = '/home/user/irodarasulovat98-netizen.github.io/studio/factory/icons/' + n + '.svg';
  if (fs.existsSync(f)) icons[n] = fs.readFileSync(f, 'utf8').replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>[\s\S]*$/, ''); }));

const wav = path.join(audioDir, id + '.wav');
const words = JSON.parse(fs.readFileSync(path.join(audioDir, id + '.words.json'), 'utf8')).words;
const adur = parseFloat(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav]).toString());
const dur = adur + 0.2;

// scene start = first word whose character position reaches the scene's share of the script
const norm = s => s.replace(/[^a-z0-9]/gi, '');
const total = video.scenes.reduce((a, s) => a + norm(s.say).length, 0);
const wtot = words.reduce((a, w) => a + norm(w.word).length, 0) || 1;
let acc = 0; const starts = [];
video.scenes.forEach(s => { starts.push(acc / total); acc += norm(s.say).length; });
let wc = 0; const wfrac = words.map(w => { const f = wc / wtot; wc += norm(w.word).length; return f; });
const scenes = video.scenes.map((s, i) => {
  let j = wfrac.findIndex(f => f >= starts[i] - 0.004); if (j < 0) j = words.length - 1;
  return { v: s.v, t0: i === 0 ? 0 : Math.max(0, words[j].start - 0.05) };
});
const sj = path.join(audioDir, id + '.scenes.json');  // exact timings from align.py when available
if (fs.existsSync(sj)) { const st = JSON.parse(fs.readFileSync(sj, 'utf8')); if (st.length === scenes.length) scenes.forEach((s, i) => { s.t0 = st[i]; }); }
scenes.forEach((s, i) => { s.t1 = i < scenes.length - 1 ? scenes[i + 1].t0 : dur; });

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.goto('file://' + path.join(__dirname, 'template.html'));
  await p.evaluate(spec => setup(spec), { w: W, h: H, video, scenes, words, dur, icons });
  await p.evaluate(() => fit());
  await p.waitForTimeout(400);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '160k', '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', '-movflags', '+faststart', outMp4],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.ceil(dur * FPS);
  for (let i = 0; i < n; i++) {
    await p.evaluate(t => draw(t), i / FPS);
    const buf = await p.screenshot({ type: 'jpeg', quality: 90 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await b.close();
  console.log('done', id, size, dur.toFixed(1) + 's');
})();
