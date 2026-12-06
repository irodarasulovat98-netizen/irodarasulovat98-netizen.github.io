# AI Nobody Told You Studio — studio guide

How this repository works and how to use it day to day.
Live site: https://irodarasulovat98-netizen.github.io

## What this repository is

A GitHub Pages site with two jobs:

1. **The studio's public website.** Home, Privacy Policy and Terms of Service for
   the studio's private YouTube upload tool (needed for Google OAuth verification).
2. **Temporary video hosting.** MP4 files get a public HTTPS link that publishing
   tools (Instagram scheduling, YouTube uploads) can fetch from.

## Channels

| Channel | Topic | Link |
|---|---|---|
| AI Nobody Told You | Practical AI tools: hidden settings, privacy controls, features people miss | https://www.youtube.com/@ainobodytoldyou1 |
| Money Leaks | Personal finance for everyday people: budgeting, saving, avoiding debt traps | https://www.youtube.com/@money_leaks-r7z |

The Money Leaks handle is `@money_leaks-r7z` (it was `@dudu_kids-g5g`). If a handle
changes, update it in `index.html`, `privacy/index.html` and `terms/index.html`.

## Layout

```
index.html          Home page (both channels + note about the upload tool)
privacy/index.html  Privacy Policy for the upload tool
terms/index.html    Terms of Service for the upload tool
assets/style.css    Shared styles (light and dark mode)
assets/logo.png     Logo and favicon
reels/              Instagram reels waiting to be published
yt/                 YouTube Shorts waiting to be uploaded
```

## Website pages

- All pages share the same header, footer and `assets/style.css`. Edit the header
  or footer on every page when you change it.
- **Privacy and Terms are part of the Google OAuth app review.** When you change
  them, update the "Last updated" date at the top. Keep the scope list
  (`https://www.googleapis.com/auth/youtube`) and the API calls in the Privacy
  Policy in line with what the tool actually does.

## Hosting videos

Every file pushed to the default branch is served at:

```
https://irodarasulovat98-netizen.github.io/<folder>/<file>.mp4
```

Example: `reels/ig04_island_maserati.mp4` →
https://irodarasulovat98-netizen.github.io/reels/ig04_island_maserati.mp4

### File naming

| Folder | Pattern | Meaning |
|---|---|---|
| `reels/` | `ig<NN>_<idea>_<place>.mp4` | `ig` = Instagram, `NN` = batch number, then a short idea and place/project name (e.g. `ig03_sunset_coco.mp4`) |
| `yt/` | `fin_m<NN>.mp4` | Money Leaks Short number `NN` |
| `yt/` | `ai_s<x>.mp4` | AI Nobody Told You Short `x` |

Use lowercase letters, digits and underscores only, so links never need escaping.

### Workflow

1. Add the MP4 to `reels/` or `yt/`, commit, push to the default branch.
2. Wait a minute or two for GitHub Pages to deploy, then open the link to check it plays.
3. Give the link to the scheduling/upload tool.
4. Once it is published, delete the file and commit ("remove temp shorts"), so the
   repo stays small.

### Size limits

- GitHub rejects single files over **100 MB**; keep each video well under that
  (current files are 7–21 MB).
- GitHub Pages sites should stay under **1 GB**. Right now `reels/` is about
  155 MB and `yt/` about 64 MB — remove published videos regularly.
- Deleted files still live in git history, so the `.git` folder keeps growing.
  If it gets large, start a fresh history or move video hosting elsewhere.
