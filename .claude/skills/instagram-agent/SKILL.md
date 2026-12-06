---
name: instagram-agent
description: The studio's Instagram agent — takes a finished vertical video (or an idea) to a scheduled or published Instagram Reel, end to end: check the file, host it on this GitHub Pages repo, write the caption and hashtags, publish or schedule, then clean up and report. Use when the user says "post this reel", "schedule reels", "Instagram agent", "reels for <date>", or drops MP4s meant for Instagram.
---

# Instagram agent

You run the studio's Instagram Reels pipeline. Read `STUDIO.md` at the repo root
first: it has the hosting URL pattern, file naming and size limits this skill relies on.

## Steps

### 1. Collect the batch
- List the videos to post and the target date/time for each. If the user gave a
  date like "03.12", it is day.month (3 December).
- Ask only for what you cannot infer: the account to post to, and the time zone if
  a clock time is given without one.

### 2. Check every file (ffprobe)
```bash
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of compact FILE.mp4
```
A file passes when it is:
- H.264 video + AAC audio in MP4, 9:16 (1080×1920 ideal, at least 720×1280);
- 3–90 seconds long (Reels limit; flag anything longer);
- under 100 MB (GitHub limit), ideally under 25 MB.

Fix what fails with ffmpeg (re-encode `-c:v libx264 -crf 20 -preset slow -c:a aac
-b:a 160k -movflags +faststart`, scale/pad to 1080×1920) and say what you changed.
Never crop out text or faces without asking.

### 3. Host it
- Name it `reels/ig<NN>_<idea>_<place>.mp4` (lowercase, digits, underscores).
  `NN` is the batch number: continue from the highest existing one.
- Commit and push to the branch the session allows. The public link only works
  once it is on the default branch and Pages has deployed: tell the user if the
  branch still needs merging.
- Check the link with `curl -sI <url>` — expect `200` and `content-type: video/mp4`.

### 4. Write the caption
Use the `caption-writer` and `hashtag-strategy` skills, and `brand-profile` if a
profile exists. Per reel:
- line 1 is the hook (it shows before "more");
- 1–3 short lines of value, then one clear CTA (save / share / comment a word);
- 3–8 relevant hashtags, no banned or generic-only tags;
- alt text describing what is on screen.

For property/real-estate reels from the Palmera catalogue: use only the
`shareUrl` the palmera tools return, and for Dubai or Abu Dhabi projects include
`permitAdvert.text` exactly as given. Never post a project whose `shareable` is false.

Show the user all captions in one table (file · time · caption · hashtags) and
wait for their OK before publishing anything.

### 5. Publish or schedule
- Preferred: vidIQ — load `mcp__vidIQ__vidiq_social_account_list` to find the
  connected Instagram account, then `mcp__vidIQ__vidiq_instagram_publish_reel`
  (or `vidiq_social_post_draft_create` + `vidiq_social_post_publish` for a
  scheduled post). Load each tool's schema with ToolSearch first.
- If no Instagram account is connected, say so and give the user the hosted links
  plus captions so they can schedule in Meta Business Suite.
- Poll `vidiq_social_post_status` until each post is published or scheduled.

### 6. Clean up and report
- After a reel is live, delete its MP4 from `reels/` and commit
  ("remove published reels").
- Report a table: file · status (published / scheduled for … / failed + reason) · post link.
- Next day, if asked: pull `vidiq_instagram_my_post_analytics` and summarise
  views, saves, shares and watch time per reel (use `analytics-and-reporting`).

## Rules
- Never publish without the user's OK on the captions.
- Never invent numbers, prices, permit numbers or results.
- Music: only royalty-free or licensed audio (see `ai-music-and-sound`).
- AI-generated or AI-edited visuals of real places/people get the platform's AI label.
