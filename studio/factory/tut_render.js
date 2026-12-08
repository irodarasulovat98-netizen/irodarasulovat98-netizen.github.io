// Render one weekly tutorial (tutorials.json) in the screen-recording style: 1920x1080.
//   node tut_render.js ID AUDIO_DIR BROLL_DIR OUT.mp4                 full video
//   node tut_render.js ID AUDIO_DIR BROLL_DIR OUT_DIR --stills 5,60   PNG stills at those seconds (for checks)
//   node tut_render.js ID AUDIO_DIR BROLL_DIR OUT.mp4 --range 0 40    only that part (for checks)
// Scene timings come from the Whisper word timestamps; b-roll scenes are cut from Mixkit clips
// (BROLL_DIR/<clip>.mp4) into JPEG frames; every frame of tut.html is drawn with Playwright and piped to ffmpeg.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');

const [id, audioDir, brollDir, out, mode, a1, a2] = process.argv.slice(2);
const FPS = 30, W = 1920, H = 1080;
const video = JSON.parse(fs.readFileSync(path.join(__dirname, 'tutorials.json'), 'utf8')).find(v => v.id === id);
if (!video) throw new Error('unknown tutorial ' + id);
const wav = path.join(audioDir, id + '.wav');
const words = JSON.parse(fs.readFileSync(path.join(audioDir, id + '.words.json'), 'utf8')).words;
const adur = parseFloat(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav]).toString());
const dur = adur + 0.3;

// scene start = first word whose character position reaches the scene's share of the script
const norm = s => s.replace(/[^a-z0-9]/gi, '');
const total = video.scenes.reduce((a, s) => a + norm(s.say).length, 0);
const wtot = words.reduce((a, w) => a + norm(w.word).length, 0) || 1;
let acc = 0; const starts = [];
video.scenes.forEach(s => { starts.push(acc / total); acc += norm(s.say).length; });
let wc = 0; const wfrac = words.map(w => { const f = wc / wtot; wc += norm(w.word).length; return f; });
const scenes = video.scenes.map((s, i) => {
  let j = wfrac.findIndex(f => f >= starts[i] - 0.002); if (j < 0) j = words.length - 1;
  return { shot: s.shot, t0: i === 0 ? 0 : Math.max(0, words[j].start - 0.08) };
});
const sj = path.join(audioDir, id + '.scenes.json');  // exact timings from align.py when available
if (fs.existsSync(sj)) JSON.parse(fs.readFileSync(sj, 'utf8')).forEach((t, i) => { if (scenes[i]) scenes[i].t0 = i ? Math.max(0, t - 0.08) : 0; });
scenes.forEach((s, i) => { s.t1 = i < scenes.length - 1 ? scenes[i + 1].t0 : dur; });

// b-roll frames
const fdir = path.join(path.dirname(path.resolve(out)), `frames_${id}`);
fs.mkdirSync(fdir, { recursive: true });
scenes.forEach((s, i) => {
  if (s.shot.k !== 'broll') return;
  const d = s.t1 - s.t0 + 0.2; s.nframes = Math.ceil(d * FPS);
  if (fs.existsSync(path.join(fdir, `s${i}_${String(s.nframes).padStart(5, '0')}.jpg`))) return;
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-stream_loop', '-1', '-ss', '0.4', '-i', path.join(brollDir, s.shot.clip + '.mp4'), '-t', d.toFixed(2),
    '-vf', `scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},fps=${FPS}`, '-q:v', '3', path.join(fdir, `s${i}_%05d.jpg`)]);
  s.nframes = fs.readdirSync(fdir).filter(f => f.startsWith(`s${i}_`)).length;
});

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  p.on('pageerror', e => { console.error('PAGE ERROR', e.message); });
  await p.goto('file://' + path.join(__dirname, 'tut.html'));
  await p.evaluate(spec => setup(spec), { video, scenes, words, dur, brollDir: fdir });
  await p.waitForTimeout(500);
  if (mode === '--stills') {
    fs.mkdirSync(out, { recursive: true });
    for (const t of a1.split(',').map(Number)) {
      await p.evaluate(t => draw(t), t);
      await p.screenshot({ path: path.join(out, `${id}_${String(t).padStart(5, '0')}.png`) });
    }
    await b.close(); console.log('stills', out); return;
  }
  // --part K N: frames of the K-th of N equal parts, video only (tut_build.sh joins the parts and adds the audio)
  const NF = Math.ceil(dur * FPS);
  let f0 = 0, f1 = NF, videoOnly = false;
  if (mode === '--range') { f0 = Math.round(+a1 * FPS); f1 = Math.round(+a2 * FPS); }
  if (mode === '--part') { f0 = Math.floor(NF * (+a1) / (+a2)); f1 = Math.floor(NF * (+a1 + 1) / (+a2)); videoOnly = true; }
  const from = f0 / FPS, to = f1 / FPS;
  const args = ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-'];
  if (videoOnly) args.push('-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out);
  else args.push('-ss', String(from), '-t', String(to - from), '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', '-movflags', '+faststart', out);
  const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = f1 - f0; let last = '', buf = null, shots = 0;
  for (let i = 0; i < n; i++) {
    const sig = await p.evaluate(t => draw(t), (f0 + i) / FPS);
    if (sig !== last || !buf) { buf = await p.screenshot({ type: 'jpeg', quality: 90 }); last = sig; shots++; }
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 1800 === 0) console.log(id, 'frame', i, '/', n, 'screenshots', shots);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await b.close();
  console.log('done', id, (to - from).toFixed(1) + 's', 'screenshots', shots, 'of', n);
})();
