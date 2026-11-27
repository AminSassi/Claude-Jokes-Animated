# STORY_FORMULAS: Comedy and Narrative Patterns

These are the patterns that worked across "The New Hires" (53.3 s), "The King's Fruit Test" (62.1 s) and "The Law Student and the Professor" (103.6 s). All three are vertical Reels.

---

## 1. Script pipeline: joke to ElevenLabs tagged dialogue

The owner pastes a classic joke. You convert it into tagged multi-speaker dialogue they can paste straight into ElevenLabs:

```
<narrator>A law student was furious. His professor had just given him a zero on his law exam.</narrator>
<narrator>So he marched straight into the professor's office.</narrator>
<student>[angry] Professor! [pause] I bet I can ask you three questions about the law… that you won't be able to answer. [smug] And if you can't answer them… you owe me twenty bucks!</student>
<professor>[laughing] Ha! Deal! [confident] Ask me anything.</professor>
…
<professor>[shocked gasp] …</professor>
<smartstudent>[laughing] Now THAT makes absolutely no sense… and it's definitely not legal!</smartstudent>
```

Rules that made the scripts work:
- **Split lists into separate lines** (one, two, three), so each gets its own caption beat and reaction shot.
- **Give characters short spoken lines** instead of narration ("Fine. You win. Here's your twenty bucks."), so they act on screen.
- **Add a reaction sound right before the punchline** (`[shocked gasp]`), which is where the camera snaps to the victim's face.
- Sharpen callbacks: "you actually give" became "you actually **just gave** her boyfriend twenty bucks", pointing back at the earlier scene.
- Add a spoken **button** after the punchline when the shot needs one (the Canadian: "…Sorry. I'll see myself out.").
- Swearing stays uncensored in the audio and is censored only in captions (`a$$`).
- After the script, list a voice for each speaker: narrator warm/deadpan, villain/victim distinct, and accents named (Irish).
- The owner writes jokes "funny as hell in a human funny way, not AI silly jokes". Dark humour is welcome. They rejected safe, generic premises ("its not catchy and dark humor", "push harder and darker", "its not funny at all").

## 2. Structure that lands

1. **Hook in the first 2 s.** Open on the conflict, not on setup. In the professor episode the first frame is an extreme close-up of the exam with the red **0/100**, then the furious face.
2. **Expose the joke's mechanics clearly and in order.** *"they should go one by one not like that, expose the joke from start"* (King): each suitor gets his own entrance, fruit reveal, the king's "already have it", and the punishment.
3. **Escalation beats** get a new visual each time: bananas, then grapes, then the covered crate.
4. **The setup must be readable when it matters.** After the student writes the three riddles, hold a wide where **all three lines** are readable, because the viewer needs them for the payoff.
5. **The reveal** (the twist) gets its own cutaway location: the wedding (80-year-old marries a 20-year-old), then the house at night (the wife's boyfriend = the same student, smugly waving the $20).
6. **The victim's reaction close-up**, then a **group reaction**: the professor faints, and the **whole class laughs like a comedy-show audience** with a real laugh track. The owner asked for that and it landed.
7. Fade to black about 0.15 s before the end.

## 3. Pacing numbers

- About 2.3–2.6 words per second of VO. Shots last 0.8–3.5 s and are cut on the line or on the beat.
- Time **every cue to `words.json`** (word start times), never by ear. A cue like "finger count 3" goes on the word "three".
- Reaction shots: 0.6–1.2 s. Reveal holds: 1.5–2.5 s. The final laugh plus wide: 3–4 s.
- Time-lapse ("thinking… and thinking…"): a spinning wall clock insert, then a wide with the dusk light shift (the exposure drops about 40% and the light turns cool blue by the end).

## 4. Camera grammar for 9:16

- **Horizontal FOV ≈ 0.53 × vertical FOV** at 9:16 (vfov 30 means hfov about 17°). Two-shots need **vfov 45–50+** or more distance.
- **Stage along the room's depth** so groups stack in a tall frame. Use singles and tight groups, not wide profile two-shots.
- Shots are `[x, y, z, lookX, lookY, lookZ, vfov]`, `from` and `to` with ease. The **slow push** (fov 46 → 42) on emotional beats is the default "alive" move. The owner loved **orbit cameras and match cuts** (from the documentary work).
- **Never put a third actor's back between the camera and the subject.** Every over-the-shoulder "blob" got rejected.
- Don't start a shot on an empty room waiting for the actor. Start it with him already moving in frame.
- Start a close-up only after the actor has stopped walking into the lens.
- Aim close-ups from **measured head positions** in test stills. Render-time lean and bend can move a head 0.5 m.
- Inserts that work:
  - The exam paper extreme close-up
  - The palm slapping the desk, side view at hip height
  - Hands with finger counts
  - The tray and chalk pickup
  - The bill handover with both pinches visible
  - Writing from behind-left across the fresh text
  - The clock spinning
- Captions sit about 70% down, so keep faces in the upper 60% of the frame and clear of the caption block.
- No cameras above the ceiling (y = 3.9 in the office/classroom sets) or inside walls. `scan.mjs` checks both.

## 5. Acting triggers (what to cue on each beat)

| Beat | Cue |
|---|---|
| Anger | `set({ lean: 0.3, lookPitch: 0, gasp: 0.2 })` + `gesture("pointOut", {side:"L"})`, stomp/march (`moveTo` speed 1.5) |
| Confident bet | slap the desk (spine bend 0.62 + reach to the desk), then `smile: 1, tilt: -0.15` |
| Counting | `gesture("halfRaise", {side:"L"})` + `hands.count(actor, "L", n)` on the number word, cleared after the item |
| Laugh | `set({ laugh: 1 })` + `gesture("belly", {side:"R"})` + `gesture("spread", {side:"L", wobble: 0.4})` (never both on one side, never across the body) |
| Thinking | hand to chin / `facepalm`, `lookPitch` down, time-lapse |
| Giving up | `shrug`, `set({ gasp: 0, tilt })` |
| Smug reveal | the bill raised beside his own face toward the camera, `smile: 1` |
| Horror | `gasp: 1`, `lean: -0.2`, `spread` both (not `clutch`, which put hands through the face) |
| Faint | clip `Death`, hiding mid-air poses with a reaction cut; body_fall SFX |
| Crowd laugh | every extra: `lookAt(victim)`, alternate `belly` / `pointOut`, sine lean, tilt and pitch bounce in `onStep` |

## 6. Sound design triggers (professor `build-mix.mjs`)

SFX levels are relative (`rel` dB below the VO). Each cue sits on a measured word time (`T.bet`, `T.heres`, …):
- paper grab when the exam is snatched; chair scrape when he stands; **aisle footsteps** every 0.47 s while he marches
- **palm on the table + desk thump** on "bet" (`rel` −9 / −15)
- **chalk writing** loops for each board line (−17)
- whoosh into the time-lapse, clock ticks
- wallet open, crisp banknote snap, paper flick for the handover
- church bell for the wedding cutaway, party popper + confetti rustle on "twenty"
- night crickets under the house scene, door creak and latch
- **record scratch** on "boyfriend", **dun-DUN sting** after "bucks"
- **rimshot** after the final "legal", **studio audience laugh** at the faint (−9, 5.6 s), body fall thud
- King episode: a synthetic **pop on each "piece"** and a **cricket** in the awkward silence after "Pineapples"

## 7. Captions

- Word-by-word: 2–4 words on screen, uppercase, heavy font with a dark outline. The spoken word is highlighted in the speaker's colour.
- Emphasis words get a scale pop: `LINES = [speaker, from, to, ["emphasis","words"]]`, with words taken from `words.json`.
- A speaker tag pill sits above the line ("THE STUDENT"), in the speaker's colour. Narration is white with no tag.
- Censor in captions with a **function replacer**, `.replace(/ass/g, () => "a$$")`, because a `"$$"` replacement string collapses to `$`. Asterisks get eaten by the `*emphasis*` markup.

## 8. Reference: @nuri.sse ("NuRise") formula (analysed 2026-11-17)

The account had 6 reels in 4 days, 10.8K followers and about 7.4M views. The top reel ("I just want to sleep Dale…🙄") got 5.7M views and 413K likes.
1. A **"what if" invention-escalation story, 45–53 s.** A basic need gets a fix, the nemesis beats it, the fix gets bigger, then a punchline. Scale jumps (fence, castle, boiling oil) beat lists (lock-history reels flopped at 68K).
2. **A recurring nemesis ("Dale")** is the engine. Comments turn into memes ("Dale needs to be studied").
3. The **VO talks to "you"**, so the viewer is the victim.
4. Cheap looks are fine. The craft is in the writing and pacing.
5. Small white centred word-by-word captions, plus a **red censored swear pop** as the visual punchline. The description is a passive-aggressive one-liner plus 🙄.
6. The camera mixes POV hands, big reaction close-ups and top-down wides for absurd scale.
- Its casting always makes the intruder the Black character, and commenters noticed. **Don't copy that.**
- The owner wants to follow the visual style and funny side, not copy it blindly.

## 9. Unproduced script ideas

- **"How Blocking Your Ex Was Invented"** (caveman, about 48 s, deadpan): she leaves you for Grug ("Grug had a bigger club"), you check her cave painting every night (checking her stories), roll a boulder over her cave (block), roll it back "just to check" (unblock), she paints a baby, you get a red-pop "…F*** GRUG.", you walk away and accidentally discover a continent, and 40,000 years later you still visit her painting in a museum every Sunday. Description: "Bro walked 3 days to check her cave 💀". The owner liked this concept.
- A recurring nemesis series in the NuRise style (pending).
