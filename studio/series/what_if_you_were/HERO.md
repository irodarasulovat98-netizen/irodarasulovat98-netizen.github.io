# "What If You Were…" — main hero ("YOU")
Chosen by the owner: design 4 (2026-12-27). Reference: hero_sheet.png, hero_front.png.

Fixed look (never changes between episodes):
- big round white helmet head, black glass face screen
- face screen shows glowing eyes + small smile; expression changes per scene (joy, fear, surprise, sad)
- white body with soft orange accents (shoulders, knees, ear discs, helmet top)
- small dark-grey backpack power unit with glowing light
- heart-shaped glowing core on the chest
- flat 2D cartoon, bold outlines, soft cel shading

Per-episode change (only this): colour of the chest heart + backpack light
- ChatGPT = green · Gemini = blue-violet · Claude = warm orange · Grok = white-silver · Siri = pink-blue
No official logos are drawn on the hero.

## Character (owner, 2026-12-27)
- Always amazed ("Wow!", "Whoa!"), often confused ("Hmm? What is... rent?"), naive.
- Knows ONLY what people tell it; what nobody told it, it doesn't know.
- Speaks itself, first person, robot voice (Kokoro am_puck + robot.py effect), with "Beep/Boop/Error/Uh-oh".
- Slowly learns cunning/cleverness across the series (season arc). Early episodes: innocent; later: a bit smarter.
- Fun genre for young and old, not a serious lecture. Facts inside must still be real and sourced.

## Series rule: every episode = 1 thing it LEARNS + 1 BLUNDER it makes
- Ep1 ChatGPT: learns how it "thinks" (next-word guessing) and Memory; blunders: fake court cases, tells Sam's secrets to the cousin.
- Each episode adds one new real fact/lesson the viewer can use, and one new funny mistake. Never reuse a blunder.
- End line teases next episode + reminds that the robot is still learning.

## Recurring humor (owner, 2026-12-27)
- People write to the robot "I love you", "will you marry me?", "be my girlfriend". Robot is confused ("What is... marry?").
- Use in later episodes too (and a full episode later, e.g. why people fall for chatbots). Keep it family-friendly: no sexual content.

## Every ending (owner, 2026-12-27)
- Cliffhanger: robot teases tomorrow's adventure with a funny worry ("What could possibly go wrong?") + on-screen "NEXT: …".
- Then asks for LIKE + SUBSCRIBE in character (Beep/Boop). Viewer must want the next episode.
- Mood: uplifting, never boring; keep scenes short, a joke or surprise every ~15 s.

## Owner feedback after Ep1 (2026-12-27) — apply from Ep2
- Ending needs more emotion: "Ooh! Do you know what happens next time?..." — excited, curious, makes viewer wait.
- Not static pictures: make it MOVE like TOI (animated scenes: blinking/talking face screen, character motion, clips). More, faster scenes.
- Music and sound effects: keep as in Ep1 (owner liked them).
- Titles: surprising/amazing ("What If You Were ChatGPT… and Knew Every Secret?").
- Ep1 published: Cykt4TKOmLM (AI channel), files in ep01/.

## Voice v2 (owner: "endi juda idealniy", 2026-12-28) — use for every episode from Ep2
- Gemini TTS `gemini-2.5-flash-preview-tts`, voice **Puck**, acting prompt "tiny, cute, super curious cartoon robot… BIG emotions… amazed on Whoa/Wow/Ooh…" (ep02/gvoice.py),
  then robot.py effect, then atempo 1.12.
- "Beep/Boop" are NEVER spoken: replaced by robot signal tones (ep02/beepify.md).

## Script guide
Every episode script is written through `SCRIPT_GUIDE.md` (6 stages, from the owner's youtube-story-agent).
