# Sound guide: voices, music, effects, captions

Sound matters as much as the picture. Rules marked **(owner)** come from the owner's notes.

## 1. Real sound only **(owner)**
- **Never synthesize or AI-generate an effect or a melody.** Effects are real recordings, music is played by people. Code only cuts, places, filters, reverses, layers and levels.
- Every file needs a licence for monetized videos. Keep source and licence next to it. **Never push recordings or music to this repo.**
- `kit/soundkit.py` makes artificial sound. Do not use it in our films. Use `tools/mix_real.py`.

## 2. Voices
- **Natural first.** Never tell a voice to hurry. Set the pace with pauses.
- **Let sentences end (owner).** Keep the breath before the first word and the fade after the last one, with quiet room sound in every gap.
- **Balance (owner):** match loudness, then narrator x1.27 and characters x1.08. Voices at least 12 dB over all other sounds, checked line by line while words are spoken. Whole film -15 LUFS, peak about -1.5 dB.
- One invented voice per character, described in words. Never copy a real person, and never the voice of the channel we learned from. Commercial-use voices only.
- Make one good reference line per character, then build all their lines from it.
- Check age by pitch: about 280 Hz sounds like a ten-year-old girl, 180 Hz like a grown woman.
- Very short lines come out wrong. Record a longer sentence and cut the words out.
- Record 3-4 takes, read each one back as text, pick the one with every word right.
- After a picture change, read the script and the sound list again. The voice must describe this picture.
- **If the speech reader hears a wrong or doubled word, the voice says it (owner heard "radio" twice).** Never fix only the caption. Reword the line, record again, and listen to the reader once more.
- No boring silences. A pause needs a reason.
- **A word must never be heard twice (owner, minute 10: "it repeated twice and it got cut in the middle").** Cause: one long recording was cut into phrases, and the end of one phrase and the start of the next were found separately, so both kept the same half word. Rule: one cut point per joint, used by both phrases, in a real silence. If there is no silence, record the two sentences separately.
- **Run `tools/joint_check.py SEGDIR times.js` before every mix.** It compares the sound of neighbouring phrases. A speech reader does not notice a repeated half word, so it is not enough alone.

## 3. The steady sound
Choose one before writing: a fridge, rails, a radio hum. It is there from the first scene. When it stops, something has happened, and nobody has to say so.

## 4. Music
- One tune can carry a film: as the score, from a small radio (only 380-2900 Hz), backwards, and in full. The owner picks it by ear.
- **One long take per minute** that steps back and returns. Do not chop it at every scene.
- **It stops for a reason:** a door shuts, the wrong paper, everybody holds their breath. It returns on the good news or the kind gesture.
- **Never an empty moment (owner).** A quiet real piece lies under the whole part, about 17 dB below the voice, 3 dB higher where nobody talks. It gives way while the main tune plays. Even a dramatic silence keeps a trace of it. Tool: `tools/quiet_music.py`.
- Change the quiet piece with the feeling: a waltz for home, a slow piano for the sad part, a hopeful one when somebody wins.
- Compare its level with the last approved part, under words and in the gaps.

- **The big tune is earned.** Before the emotional peak, thin it out (one instrument, filtered, with wrong notes), then silence, then the full piece with no voice over it. Measure: the peak must be at least as loud as the talking before it.

## 5. Effects
- **They belong to actions, not to cuts.** No whoosh on a cut.
- **Few, and on the exact frame.** Keep the big moments, drop cloth rustles first.
- Two or three real sounds together make a big hit.
- Every action has its own material: pour, latch, tissue paper, one thread. Never the same cloth sound for everything.
- Effects need detail: our first mix was about 6 dB duller than the reference between 2 and 6 kHz. Lift the effects there, not the music.

## 6. Silence
- A beat of silence after a joke, and before a turn.
- When everything depends on a look, take the main music away and leave the room, with the quiet piece barely there.
- A sudden turn: a small sound that is wrong, the tune, one heavy hit, true silence, then the tune backwards.

## 6b. Cutting voices **(owner: twice, "the same old mistake")**
- Word times from a speech reader are wrong by up to 0.3 s. Never cut on them alone.
- If a line has no clear silence before and after it, record it again alone and use the whole file (`tools/voice_alone_check.py` picks the good takes).
- Keep the natural tail, about 0.2 s, then a soft fade. Never stop on the last sound.
- Start a character's line at the first real sound: breath or hiss before it makes the voice late against the mouth.
- `tools/voice_ends.py` lists every phrase that is still loud just before its fade, or that stops hard.

## 7. Captions **(owner: on everything)**
- One short line at a time, on the word. Simple, good looking, moderate size.
- Narrator white, characters warm yellow, dark outline.
- Never over text in the picture. Fix the spelling of names and numbers by hand.
- `tools/captions.py` makes them from the word times.

## 8. Order of work
Voice, steady sound, room, actions, music, silences. Measure. Then a person listens once with the picture off: numbers do not show whether a sound is good.

## Every word, not only every line (owner, 2027-01-02)

- After the mix, run `tools/voice_lift.py`. It raises quiet words (sentence ends, a first "And", whispers, the radio voice) and lowers the music only under them.
- Check: no word more than 7 dB under the film's middle, and the voice at least about 11 dB over everything else.
- Run it again after any new mix of a minute, because a new mix brings the quiet words back.
