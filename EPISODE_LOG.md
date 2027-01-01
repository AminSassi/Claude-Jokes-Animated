# EPISODE_LOG: Completed and WIP Stories (chronological)

Owner quotes are verbatim. Times are 2026, Europe/Tunis local.

---

## 2026-11-16: Kick-off
- First prompt: "Create a Three.js animation of a glowing 3D wireframe globe that morphs into a grid of floating glass cards, with a smooth camera zoom and a dark purple background." Done and published as an artifact.
- The idea: *"we can use three.js to make videos and animation movies and you make them animate them and follow script and make camera angles like a movie?"*
- Installed https://github.com/cloudai-x/threejs-skills into `~/.claude/skills` (13 threejs-* skills).
- Characters: code-built primitives were **rejected** ("nah this style better poly"). The reference is the three.js IK example's "Kira". Built the **29-model Quaternius library** from Poly Pizza (`CHARACTERS.md`), then polished it ("dont make super flat stuff make details like the women i sent").

## Episode 1: "The New Hires" (cannibals at the office). DONE
- **Joke:** cannibals hired at a company eat Team Leaders, Supervisors and Project Managers for four weeks unnoticed, then one eats the janitor and gets caught. "…and then you have to go and eat the fucking janitor!"
- **Page:** `studio/stories/new-hires/index.html`. **Set:** `engine/sets/office.js` (`setMood("day1"|"week4")`). **VO:** `audio/cannibelsVO.mp3` (narrator, boss, cannibal_leader).
- **Feedback rounds:**
  1. v1 (16:9, captions only): *"it looks so basic and bad some scenes were wrong stuff appearing from nowhere bad camera angles and the character reaction and everything sucks, overhaul it"*. Fixes: dressed and lit set, depth staging, body acting, nobody popping in.
  2. *"im posting this as reel style 9:16 not 16:9 and do better in captions and stuff they suck"*. Moved to vertical with big word-by-word captions.
  3. With VO: *"the intro from the ceiling camera was weird and at the end when one of the cannibals were talking his hand crossed his head thats weird and wrong so please focus on details even in environment make it flawless and funny"*. This led to `scan.mjs` (hand-in-head, camera checks). I also flagged that missing-manager posters contradicted the punchline, and proposed a janitor-only poster.
- **Output:** `renders/new-hires-final.mp4`, 53.3 s, 1080×1920.

## 2026-11-17: Format research
- The owner set graphify as a rule for all sessions: https://github.com/Graphify-Labs/graphify
- Analysed @nuri.sse ("NuRise"). See `STORY_FORMULAS.md` §8. *"we will not follow it blindly we will follow the style of visuals and funny side"*
- Story premises rejected: Kevin, Todd, darker Todd, ex/Chad ("not catchy and dark humor", "push harder and darker", "its not funny at all"). **Liked:** caveman "How Blocking Your Ex Was Invented" (written, **not produced**; `STORY_FORMULAS.md` §9).

## Episode 2: "The King's Fruit Test" ("tunjoke #1, king daughter"). DONE
- **Joke:** a king tests suitors. Bring a fruit he doesn't have, or it gets shoved up your ass one piece at a time. The American brings bananas; the Irishman brings grapes and laughs mid-punishment: *"I just saw what the Canadian brought!"* The Canadian brought pineapples.
- **Script:** ElevenLabs tagged version (`STORY_FORMULAS.md`), with a Canadian button: "…Sorry. I'll see myself out."
- **Page:** `studio/stories/king-fruit/index.html`. **Set:** `engine/sets/throne.js`. **VO:** `audio/kingjoke/vo.mp3` (+ `part2.mp3` for the punchline; the first MP3 ended at 40.12 s). **Mix:** synthetic pops per "piece" and a cricket after "Pineapples".
- The owner asked whether Premiere was needed. Answer: no, the pipeline does the VO, captions and mux.
- **Feedback** (round 1, verbatim): *"why you didnt finish it and why the guards holding like that their spears and why the mans holding weirdly the fruits and why the one that brought the watermelon why is it like that and bro they should go one by one not like that expose the joke from start and why doors are blacks and why you didnt show they shoving in a funny way the fruits in the ass and the irish didnt laugh and no laugh animation added"*
  - This led to `engine/hands.js` (real fist grips, props seated in the hand), one-by-one staging, the laugh animation (`set({laugh})`) and lit doors.
- Round 2: *"the guards and mens still holding the stuff wrong even the guards when shoving in ass they holding wrong, cant you make natural object holding and work on all animations better"* (reference: https://threejsresources.com/category/animation). Then *"just make sure the logic and frames are correct and focus on all details in each frame i want it all flawless"*.
- **Output:** `renders/king-fruit-final.mp4`, 62.1 s.

## Episode 3: "The Law Student and the Professor". DONE (patched in Premiere)
- **Joke:** a student bets the professor $20 that he can't answer three riddles. The professor pays up and asks the smartest student, whose answers reveal that the 80-year-old's 20-year-old wife sleeps with a 25-year-old boyfriend, and the professor just paid that boyfriend $20.
- **Script:** `STORY_FORMULAS.md` §1 (narrator / student / professor / smartstudent). **VO:** `Downloads\ProfessorVO.mp3`, copied to `audio/professor/vo.mp3`.
- **Owner's process asks:** *"audit yourself for errors while the frames are being made one by one with lots of subagents"*, *"split all the work on multiple subagents so it will be faster"*, *"make the video high quality … alive and good animations and camera angles and movement"*.
- **Build:** subagents built `engine/sets/campus.js` (office, corridor, exam hall, then the classroom), the grips (`pencil` / `pinch` / `palm`) and audits. Chunked rendering with peek frames, and auditors per chunk.
- **v1–v3 (office version, kept as `index.office-v3.html`).** Auditors flagged:
  - mirrored door text
  - an unreadable slap
  - bad close-up framing
  - an empty room at a shot start
  - a stretched arm
  - no chalk
  - the board text vanishing in the time-lapse
  - crossed laughing hands
  - a cigarette-style chalk grip
  - a head in the board
  - chalk duplicating
- **Owner review 1:** *"bro it was very good but … the whole event is in a classroom and when he said went to office it means went to professor desk … in front of everyone"*, plus 8 screenshots:
  - crossed laughing hands
  - head down while writing
  - chalk out of the fist
  - the 3 sentences not all visible
  - wallet thumb-up with a floating bill
  - handover interpenetration
  - the bill pressed on the door glass
  - the bill held like a phone at the reveal
  - *"how the fuck this passed your audit ???"*
  - Restaged everything in the classroom.
- **Owner review 2** (*"no need for audit i just audited it myself"*):
  - three fingers on "three"
  - the class standing and sitting glitch
  - chalk pickup
  - head too close to the board
  - the bill wrist twisting while taking and walking
  - *"why you didnt use the apis and pulled a real 20 bucks"*
  - the adventurer backpack
  - the crouched student holding the bill in the house
  - the same girl repeated in the class
  - hands through the face
  - *"at the end make the whole classroom laugh like in a comedy show laugh"*
  - All fixed: `hands.count`, `seatedLoop`, `extraColors`, real $20 Commons scans, `man-casual` smart student, pose resets, crowd laugh + lonemonk laugh track. Output: `renders/professor-classroom-final.mp4` (103.6 s, −15.3 LUFS, −2.1 dBTP).
- **Owner review 3:** *"look how he holding the paper at the start and walking with and placing it on the desk, and when he has that 20 dollar bill with the wife his hand keeps twisting"*. Then the owner's idea: *"you dont have to render the full video again just fix those frames … put the video on premiere pro … correct only them then place them on timeline"*.
  - Fixed the bill (fixed-direction reveal) and the paper (pinch prop).
  - Patches: `renders/patch_bill_92-94.5.mp4`, then `patch_paper_v3_0-10.6.mp4` after review 4 (*"he still holding paper wrong with his hand twisted and how he put it in desk wrong"*). That led to the forearm-aligned holds, bottom/top pinch swap on the cut, the flat-on-desk blend and the selfOrient override (`TECHNICAL_PATTERNS.md` §7).
  - **Premiere:** `C:\Users\ma267\Desktop\POLYMARKET\04_PREMIERE\professor law joke.prproj`, sequence `professor-classroom-final`: V1 + A1 = the full video, V2 = `patch_paper_v3_0-10.6.mp4` @ 0.00 and `patch_bill_92-94.5.mp4` @ 92.00. The owner exports.
- **Credits needed in the post:** `"approx-800-laughter-and-clapter-1" by lonemonk, CC BY 3.0`; `wedding bells` by mattew, CC BY 4.0.

## 2026-11-27: Process changes adopted
- **External asset-first rule** (verbatim in `AGENT_RULES.md` and `ASSET_FIRST_RULE.md`).
- **Ten-part Premiere strategy** for every new joke (`AGENT_RULES.md` §4b).
- This knowledge base was created.

## 2026-11-27: "Guest of the Tribe" (clean version), 97.3 s, 9:16
- **Joke:** a researcher visits a fictional tribe and learns their customs (eat grass, drink from the puddle). Then he asks about sex. At the river he finds a line of men and a mule at the front, and the chief says "You are our guest, you go first." He drops his pants (pink boxers) and creeps toward the mule, eyes closed. **The chief interrupts before anything happens:** "Boss? Why are you... we ride the mule across the river to the next village." The researcher: "Yeah. I knew that."
- **Content line:** no sex with the animal is shown or implied, even blurred. The owner asked for blur; it was declined. The joke works as a misunderstanding cut off in time.
- **Process:** VO script first (ElevenLabs v3, Liam narrator). Then 10 parts, each **built, audited, fixed, rendered and placed one at a time** (`AGENT_RULES.md` §0c). The owner approved P01-P04, then gave a green light for P05-P10.
- **Assets (all CC0, Poly Pizza / Quaternius + CircuitZ fire pit):** man-adventurer (researcher), man-king recoloured (chief: crown hidden, metal made dull), man-beach / man-farmer (10 tribesmen), mule, huts, trees, rocks, tallgrass, fire pit. Procedural: puddle disc, grass tufts, water blob, pants heap, sweat drops.
- **Tricks worth reusing:**
  - **Boxer swap:** rebind `Beach_Legs` from man-beach.glb to the hero's skeleton (`sm.bind(skel, bindMatrix)`), recolour it pink, then toggle it against the normal legs.
  - **Two props:** one hold = one object. A hold that is switched off hides its object even when another hold uses it.
  - **Censor in captions:** write `S#X`, because `*` is the caption emphasis marker.
  - **Never put an animal rear-on to the camera.** Face the mule's head toward the lens.
  - **Dawn grade:** switch the key light, sky and fog colours in `onStep` at the scene cut.
- **Audit fixes:**
  - Puddle: white blob -> rough brown mud.
  - Pants heap: torus ring -> two flat legs + waist + belt.
  - Researcher in profile during CUs -> cleared `lookAt` and moved the cameras.
  - Chief OTS framing; river wide reframed from across the water.
  - The men gasp and lean back in unison on "S#X?".
- **Premiere:** `C:\Users\ma267\Desktop\POLYMARKET\04_PREMIERE\joke tribe.prproj`. V1 = P01-P10 butt-joined (0-97.2 s, video-only renders), A1 = the VO. Rendering each part adds about 1 frame of rounding loss, so the last parts drift up to about 0.08 s early (not visible).

- **Owner review 1 (fixed):** grass went to the forehead; scoop hand didn't reach the mud; awkward drink; see-through mule muzzle; walked through the chief; weird dropped pants that followed him; odd end hands; wants tinier underwear and a meme shock sound.
  - New `eat` / `cup` / `drink` / `nape` / `reachDown` poses, fitted numerically (grip within about 2 cm of the target).
  - A **squat** for the chief: thigh -θ, shin +2θ, root dropped by legLen·(1-cos θ). This rig's foot bones hang off Root, so the feet are pinned in world space.
  - Mule materials forced to DoubleSide and opaque.
  - Two-leg walk around the chief.
  - Pants = his own trouser mesh frozen in bind pose plus a morph target that slides it into a heap. The noise comes from a position hash so split vertices stay welded. The heap stays where it fell.
  - Beach shorts reshaped into tiny briefs (thigh skin stretched up, shorts squeezed into a band).
  - Shock beat: snap push-in plus shake, then the mule glances over, with the CC0 sting "Dun-dun-duuuuun" by notKlaatu on A2 at 89.36 (https://freesound.org/people/notKlaatu/sounds/668130).
  - **Declined:** staging him behind the mule "in position", and full nudity with blur (both sexualise the animal gag).
  - Gotcha: re-laying P01 with `overwriteClip` put its embedded audio on A1 again. Re-lay the VO after placing.

## 2026-12-02: "The Magic Trick" (twix), P08–P10 + full HyperFrames assembly, 67.3 s, 9:16
- **Built unattended overnight** (the owner ordered non-stop execution, so §0c was overridden). P01–P07 were kept bit-identical: the bone/camera diff came back IDENTICAL, and pixel PSNR vs the old page was 50.9 dB against a 51.0 dB run-to-run GPU noise floor.
- **P08 [35.7–45.4]:** the American eats the three tray bars one by one. Each eat goes pre → grab → lift → far → near → out, then drops a crumpled gold wrapper ball. A chomp, cheeks and chew follow, then a belly rub on "Mmm-hmm". The Canadian gives a horrified lean-back, the Clerk a stare and a nod.
- **P09 [45.4–55.5]:** the Clerk shakes his head and leans in ("Where's the magic, buddy?"). The American raises the "Hold on" index, then holds up three fingers, and the Clerk nods ("Yeah, I saw you").
- **P10 [55.5–67.3]:** a deadpan point at the Canadian (a short 0.17 m reach, never into his body), then a whip pan of the Clerk's head. The reaction is a "...Sorry?" close-up with a sheepish arm, then a fade to black.
- **Gotchas worth remembering:**
  - **`want.max ?? 1.5` on a THREE.Vector3 returns `Vector3.prototype.max` (a function).** The clamp became NaN, which made NaN bones: stair-step holes in the hoodie and a missing arm. Never name a custom field after a Vector3 method; it is now `lim`, with NaN guards.
  - Any change to shared layers (thumb guard, lean key extensions) can shift earlier parts. Gate new behaviour by time (`t >= 35.7`), then confirm with a bone diff plus a bisect script against a pre-edit copy of the page.
  - The bar axis follows the fist frame: UP → hand lateral axis over grab→lift, then → −approach. The scan flags anything more than 0.6 rad off.
  - Thumb tuck on the CC rig: `TS: -1` (original fold direction) with T ≈ 1.2–1.3.
- **HyperFrames:**
  - Captions are now chunked reel-style (3 words / 16 chars for speech, 4 / 22 for narration) instead of whole sentences.
  - Captions are driven by GSAP visibility rather than `class="clip"`, and sit in the safe band: `left 150 / right 280 / bottom 790`, fonts 88/74. The TikTok right rail starts at x≈800 and the platforms' bottom limit is y≈1250.
  - Check result: 0 layout, contrast and motion warnings. The remaining `line_unread` comes from the VO: "Sorry?" is spoken at 66.1 s in a 67.3 s film.
- **Finishing:** the HyperFrames render came out at −20.6 LUFS. It was remuxed with `loudnorm=I=-15:TP=-1.5` (video stream copied) to −15.5 LUFS / −1.5 dBTP. The word aligner splits "Mmm-hmm." into `Mmm` + `-hmm.`; the builder now glues hyphen-led fragments back together and sets `.w` to nowrap.
- **Outputs:** `renders/twix_parts/P08–P10_plate.mp4`, `renders/twix_overnight_full.mp4`, `renders/twix_parts/twix_overnight_contact_sheet.png`.

## Pending / ideas
- Caveman "How Blocking Your Ex Was Invented" (script ready).
- A NuRise-style recurring nemesis series.
