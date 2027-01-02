# Style guide: picture and movement

Rules marked **(owner)** come from the owner's notes. Sound is in `SOUND_GUIDE.md`, steps and tools in `WORKFLOW.md`, the numbers of the reference film in `REFERENCE.md`.

## 1. The look
- **Hand-drawn people in real 3D rooms.** Every frame is drawn in code on Canvas2D over a real 3D camera. People are cut-paper shapes with uneven ink outlines, big eyes, long arms.
- **Engraving:** flat tones plus thin parallel pencil lines, about 9 px apart on screen.
- **Ink** is `#1d0e1c`, never pure black. Shadow is pencil lines first, darker colour second. Draw a little too bright, then grade the shot. Cabin values: contrast 1.1, brightness .95, saturation .98. Outdoors is quieter: saturation about .75-.85. Dark wood `#8a5a3f` to `#5b3527`, walls warm grey `#a39bab`.
- **The hero is easy to find:** loud clothes nobody else wears. **Our hero has normal human skin (owner).**
- **Numbers and lists are things in the world:** price tags on strings, a filing cabinet of dates, handwriting on a ceiling. No logo, no title card.

## 2. Light
- **Light was why our first version felt boring, not movement.** Each room has one strong source and dark, coloured surroundings.
- Light tells time and mood: cream morning, orange evening, navy night with one warm lamp.
- Shadows fall towards us. A shadow is one solid shape: draw the whole figure on its own sheet and lay it down once.
- **Night must still be readable on a phone:** average brightness about 45 or more out of 255. Look at dark shots once brightened. Darkness has hidden a coat with no legs and a drip splashing in mid-air.

## 3. Rooms and places
- Real rooms: angled walls, floor and ceiling, something close to the lens. Never a flat side-on set with a sideways pan.
- Sets agree with each other: the shelf in the close-up is the shelf from the wide shot.
- Seen from below, a shelf has an underside. Seen from behind, text on a door is hidden or mirrored.
- Windows stay inside their building. Doors have normal sizes, and people fit them. **(owner)**
- An important object keeps its place in every shot of that set.
- Signs stay out of the top-left corner, where the counters hang.
- **A flight needs something to see every metre (owner, the city: "make it more detailed").** Never boxes with yellow squares. Layers, far to near: roofs (ledge, tank, smoke, dish, lit board), walls (sills, bars, flower boxes, coolers, fire escapes, balconies), lives in the windows, shops with names, awnings and people, pavement (trees, bins, benches, walkers, dogs), road (real cars, a bus, crossings, steam), and things across the street (lights, washing, pigeons that fly off). Draw the small things only when near. Fly low between the traffic, then climb along a wall. Long things like a bus are sorted by their near end, or a far lamp post is drawn over them.

## 4. Camera
- **It always moves, and it goes somewhere:** in through a dial, round a counter, up to the one thing that matters. One main move per place.
- Speed changes gradually, never on a straight line. Near, middle and far layers slide at different speeds.
- It does half of the acting: rises with a walking man, sinks while a door opens, drifts while someone stares.
- **Over the shoulder is real 3D (owner):** the object is in front of the face, and the camera moves until we see past the head.
- Put the next thing behind the current thing, so the camera has a reason to move.
- Solve cameras from points, do not guess. Include one vertical edge.

## 5. The whole scene is alive **(owner)**
It is not random shaking. Nothing ever fully stops:
1. The camera drifts.
2. Pencil lines crawl slowly (`lines()`, `LIVE.crawl`).
3. Ink edges breathe in one slow field (`sway()`, `LIVE.amp` about .5-.7 px). Never new random lines every frame.
4. Cloth swings more the lower it is.
5. Light creeps, steam curls, dust floats.
6. All on 24 drawings a second (`drawTime()`) inside a 30 fps file.

Share of the picture that changes per drawing: quiet shot 25-40 %, talking 40-55 %, outdoors 60-85 %. Under 20 % looks dead.

## 6. Acting
- **Poses, not waves:** wind up, snap, go past, settle, hold with a little drift. 3-8 poses per shot. Never both arms the same.
- No pose longer than about 3 seconds. A long line needs a second action or a cut.
- Give an action its time: four slaps of money need 2 seconds. Make the pause after the line longer, not the line.
- Leave 2 seconds for a face after a big moment.
- Never put a yes/no value inside smooth keys without `> .5`. Give an arm a middle pose when it goes from high to low, or it jumps.
- **Nobody changes place in one frame.** Hands on a piano lift, travel and land. Somebody who gets into a car runs to it, ducks in and comes up in the window. The way there is often the joke.
- **A shock has steps (owner, the coffee):** freeze, eyes search (thing, memory, thing), the body forgets what it holds, the consequence comes late, then the big reaction. One shot for each step, each from a new place, never one front view for all of it. Two to ten seconds, and the laugh is in the delay.

## 7. Faces never stand still **(owner)**
- Eyebrows, eyes and mouth always move, also when nobody speaks, and **one after another, not together**.
- A blink is a cut inside the face: use it for each change of mood.
- The two brows are not twins. A held face still lives: pupils hop, lids sag, the mouth corner creeps, the head tilts.
- Talking: a new mouth shape about every 3 drawings, closed between words. Eyes move between phrases.
- In a close-up, one change at least every 10 drawings. Never two frozen faces in one shot.
- Nothing covers the face by accident: put the object on his acting side.
- Use `kit/face.js`, `faceAt()`. Check with `tools/face_motion.py`.

## 8. Bodies and hands **(owner, corrected many times)**
1. **Whole bodies.** A head always has neck, shoulders and body, in every angle, upside down and from above too. When a chair moves, somebody sits on it. No half coats, no missing legs or shoes. People in the background and guests in one short shot too **(owner, several times)**.
2. **Look at real photos before drawing any grip.** A glass: one hand wrapped round it, four fingers across the front. A shoe: fingers hooked inside the opening. Paper: thumb in front, fingers behind. Phone: in front of the face.
3. **Nothing goes through anything.** Look close up at every contact: hand and shirt, hand and shoulder, ball and goalkeeper, lid and money, hand and notebook.
4. The hand and the object move on the same curve, or the hand slides.
5. Things come from hands and leave from fingers. Every event has a hand on it.
6. **Hands never come into the picture without their person (owner).** Two long arms from the top edge look like a tree. Show the whole person: to receive a child, kneel (one foot flat, one knee down), chest low, one arm each side. Cut arms are fine only from above, over a table, coming from the picture's edge.
6b. An arm stays joined to its shoulder after every small fix. Look again.
7. **Two hands per person, always (owner).** A body already draws its own hands. To draw a special grip, hide the body's arms first (`hide:1`) and draw sleeve, fingers, object, thumb. An action done twice is one arm on one path: reach, grip, lift, carry off, come back. Count the hands on a large crop of every shot.
8. Count what you draw. Our first "sixteen" showed twenty fingers and toes.
9. Close to the camera, people still have the right size: no giant radio between two people.

**Holds that work:**
- A cap is lifted by the **brim**: hand on the brim, arm from below and beside. Never let the arm cross the cap or the owner's face. Start the lifted cap exactly where it sat on the head.
- A bottle or a magnifying glass: draw the object, then the fingers over it, and move both together with the body.
- The fist must not hide the thing: grip at the base, so it sticks out of the hand.
- **Banknotes in two hands:** one hand at each side edge, fingers behind, thumbs on top, the portrait free.
- A hand always continues the line of the forearm. Turn it with the arm; a fist hanging back over the sleeve looks broken.
- A newspaper: arms behind the paper, only the fingers in front of its edge.
- **Anything in a fist (owner):** palm behind, then the thing, then four fingers **over** it, and the forearm in line. The thing comes out on both sides of the fist. Helper: `grip()` in the film's m15.js. A thing drawn beside a closed fist is floating.
- The thing must be recognisable alone: a flashlight has a barrel, a wide head, a lens and a **beam**.
- **Carried boxes:** arms and shoulders behind the stack, only the fingers in front, under the lowest box. **(owner)**
- **Blanket edge:** four fingers folded over the hem, thumb hidden, both hands apart. **(owner)**
- **Modern phone:** chest height, screen to the face, back to us, fingers wrapped across the back. Never a crowd holding nothing. **(owner)**
- **Receiver:** at the ear, four fingers round the front, thumb behind, the cord really joined to the wall phone.
- **Plate:** thumb on the rim, fingers under it.
- **Child on a lap:** small enough that the parent's face stays free, a hand at each hip.
- A tray: palms under, fingers over the front edge. A pencil: two fingers across it, the tip on the line. Scissors: dark outline, or they vanish on a mirror.
- **Shoes change with the camera (owner):** side, front (laces and toe cap) and sole are three drawings. A blank white shape with stripes is not a shoe.
- **No body part turned into an object (owner).** Springs for young knees read as weird shoes. Act it: he jumps, bends his knees twice, and listens.
- **Order of things:** furniture a person stands in front of is drawn before the legs (a toilet was in front of them). **(owner)**
- Nobody stands under a wall object: it grows out of the head.
- Keep the joke readable: no hand over a stamp, and no person in front of a sign until it has been read.
**Checklist from minute 10 (owner sent nine bad shots):**
- **Count the hands in every shot.** Two arms, two hands, each from its own shoulder. An arm with no hand, or a second arm drawn because the first was only "hidden", is a fault. Use `hide:1`, never `h:"none"` alone.
- **Sitting at a table:** forearms crossed flat on the table, one hand visible at the end of each sleeve. Under the table: lap, knees over the edge of the seat, shins, shoes. Never tubes hanging from the table.
- **Sitting on the floor:** whole body, knees up, arms round the shins, hands clasped in front, shoes flat. Nobody cut by the frame, and the adult beside them keeps their head in the picture.
- **Holding a paper:** hands at the two side edges, thumbs in front, fingers behind, elbows visible. The paper ends above the table.
- **Opening a letter:** one hand holds the envelope down, the other tears the end off and pulls the letter out. One letter at a time, drawn big. Never a row of fists.
- **Waving from a truck:** the face is in the side window, the elbow on the door, the hand outside the window. Nothing grows out of the roof.
- **Boots on somebody:** the trouser leg falls over the top of the boot. A dark opening means an empty boot.
- **Hand on a child's head:** one arm, from the near shoulder, fingers in the hair.
- **Hand on the heart:** one hand on the chest, the other arm resting on the table. Not two fists on top of each other.
- **Buttons, cords and badges never cross fingers.**

## 9. Props
- **Look up every real object people know, in the right year, then redraw it by hand (owner).** Money, newspapers, radios, machines. Then give it life: the face on the note looks around.
- **Nothing floats and nothing disappears (owner).** Things stand, hang or lie on something. Spilled money stays on the floor.
- **Things left behind mean something (owner).** For a death: his cardigan folded over the chair back, his ticket, the last piece not played.
- Props act: a page curls, bends and shows its back while a hand pulls it. A blank card sliding away looks like no effort. **(owner)**
- Pay a prop twice. Give objects a life: radios that follow him home like ducklings.
- When one prop is corrected, search the whole film for it.
- Falling or flying things (leaves, paper, bands) go **behind** faces and signs. A red leaf on a nose reads as a red nose.
- Dust and smoke: one shared ink outline round all puffs, curls inside.

## 10. Creative shots **(owner: always creative, redo what is boring)**
**Write one sentence per shot: "the picture that explains this line".** If it says "they talk", redo it. Two shots with the same sentence: redo one. A set may return, an idea may not.

Draw what the line **means**:
| The line | The picture |
|---|---|
| "I don't know" | A drawer in his memory opens and a moth comes out |
| He dies this winter | It snows on him in his own kitchen and he does not notice |
| A secret told by a child | His shadow on the wall is a grown man |
| A dry fact | A machine: buying coins is a gumball machine |
| Money that grows too slowly | The chart lines grow out of the newspaper, he measures them with a ruler, then pulls them out like carrots |
| One company beats the others | A race: a pizza slice outruns an apple, a magnifying glass and a parcel |
| A big number | A million windows go dark, and one small one at the end |
| Weeks pass | One shot, no cut: day and night change, he walks past with a new object each time |
| A memory with exact dates | A filing cabinet with one drawer per date |
| Time passes | The queue gets shorter, his hair turns white, the seasons change in the window |
| Two stories at once | One object, same pose: their paper comes up, his own paper is a shopping list |
| A place we must not show | The room plays it: shadows of the salt and pepper are the ball game |
| He searches | We look from inside the piano, inside the freezer |
| The story turns | The picture turns: the letter is upside down until the camera rolls |

Also: giant hero over a toy world, a cinema in his head, a map that becomes the sea, dashed outlines for what is missing. A joke gets its own cut: split a last shot longer than 3.5 s into the feeling (close), then the payoff (wide).

## 11. Transitions
1. **Fly through** something: a dial, a window, a keyhole.
2. **Object becomes object:** a red checker becomes a pizza, a dial becomes a stadium. In through one thing, out of another.
3. **Same pose or same place in the frame** on both sides of the cut.
4. **Follow the object.**
5. **Light changes without a cut:** day, sunset, night.
6. **Leave through a door:** the light on the floor gets narrow.
7. **Hard cut on the last word of a joke.** The normal one.

No wipes, flashes or zoom blur.

## 12. Same quality everywhere **(owner)**
Ten good seconds and then weak ones is a failure. Same light level, line weight and amount of movement in every shot. Put the reference sheet beside ours all the time.

## 13. Learned in minute 7
- **A giant beside a small hero:** put the hero at the side. In front of the giant's face he only looks like a mistake.
- **Any shot with a floor shows legs.** Cropping an adult at the waist is fine only when a table, counter or the frame edge hides the cut.
- **A word like "an app for photos" needs the result in the picture:** the phone, a push in, and the photo popping out of it.
- **A counting number must arrive.** Check the last frame: all the digits are there and nothing touches the tags.
- **A covered head** (towel, hood, helmet) is the real head drawn first with the cover on top and a hole cut in it, never a new shape.
- **After editing a shot, delete its old frames before looking.** A crash leaves the old picture there and it looks as if nothing changed.

## 14. Every object from a real photo **(owner, minute 7)**
"Each frame should you put max effort on each frame, so the viewer can see the efforts made." An audit that only checks that things touch is not enough. Crop each hand, garment and prop at full size, put the photo beside it, and ask: can a stranger name this in one second?

- **Before drawing a shot, list its objects, clothes and holds and look each one up**, in the right year. One second on screen is no excuse.
- **Paper, letter, phone:** palm and four fingers, then the object, then the thumb on top (`holdA`, object, `holdB` in m19.js). Never a fist in front.
- **Things inside a container are behind its front wall (owner, the flour tin).** Draw in three layers: back wall, the thing, front wall. A letter coming out of an envelope goes: open flap, letter, front pocket. Look at every "in", "into" and "out of" in the script and check the order in a large picture.
- **Umbrella:** the shaft goes through the fist at chest height, the hook comes out under it, the ribbed canopy is over the head.
- **Clothes are garments:** own collar, sleeves, seams, closing and shoes. Winter is a quilted coat, knitted hat, mittens and a scarf wound twice with a hanging end.
- **Money:** the real note of the year, redrawn by hand (`one` in m19.js, `twenty` in bill.js). Open close enough for the viewer to see the work. The portrait may move its eyes.
- **Work clothes:** a barber wears a white smock with a band collar, closed at the side. Draw the body and its hem as one shape, never a second piece glued on.
- **Hot towel:** round chin, mouth and cheeks, ends crossed on the chest; eyes, forehead and hair stay free. No lamp, hat or glasses left on.
- **A crowd is people:** heads, caps, raised arms, each on its own timing. Never dots.
- **No back view of a sad child.** Front view, hidden face, then the reveal.
- **Hands on a table are visible.** Arms that go behind the table edge look cut off.
- **An empty board or wall for a second is dead time.** Start close on the detail, then pull back.
- **Wall phone (2010):** the handset hangs down the side of the body on its hook. The curly cord leaves the bottom of the handset, makes one loop and goes back into the base. Off the hook, it runs from the base to the handset at the ear, touching both.
- **Age is drawn (owner, grandpa at 97).** Wisps of white hair, spots, bigger ears and nose, sunk cheeks, round glasses, stoop, smaller body. Compare both ages side by side.
- **People in a window keep their size.** When the camera pulls out of the house, heads stay at least a fifth of the window's height and the table sits at the sill. Never tiny figures on a far floor.
- **Follow every arm from shoulder to hand.** No empty sleeve, no arm that ends inside the picture, no lump where it joins the shoulder. A hand round a mug comes from the same side as its elbow. Arms reach out of the frame by a wide margin.
- **Heads and raised hands stay inside the frame,** unless it is a close-up on purpose. No window bar or lamp across a face.
- **Flashing changes:** three a second at most.

## 15. From the audits of minutes 1 to 3 (2027-01-02)
- **A hand moves every object.** Money, checkers, letters: fingers in front of the object, palm under it, released only when it touches. Never a pile that grows by itself.
- **A palm that receives is flat and turned up,** with the thumb over the edge of the pile.
- **The body leans when the arm is too short.** Never a longer arm.
- **From behind there is a neck.** Collar, neck, then hair.
- **From straight above, a person starts at the table's far edge:** head, shoulders, hands. No legs on the wood.
- **A reading or pointing hand comes from the side where its owner stands,** and only after the head has left the picture.
- **A kick or a throw is two drawings at least:** back, then through. The ball leaves the foot. Then arms up.
- **Teams are told apart by shorts, socks and a big sign on the shirt,** not by the shirt colour alone.
- **Doors, clocks, shelf props and seats are drawn once per film** and shared. A door keeps its colour, its glass and its knob side from both rooms.
- **No round thing behind a round thing:** a wall clock never stands behind a head or a head mirror.
- **The light and the clock follow the story:** evening window, evening hour.
- **Keep our side of the table in reverse shots,** with one prop on it, so a chair is never lost in an empty room.
- **No still last second.** After the action, the arm comes down, the eyes move, the weight shifts.

## 16. From the audits of minutes 4 and 5 (2027-01-02)
- **Imagined people are see-through** (about two thirds) and fade where they sit. They never walk off.
- **Somebody who runs faces the way he runs.** What he carries is in the front hand, ahead of his face, never across it.
- **An arm keeps its length.** When the hand can't reach, move the body or the object nearer.
- **Count the arms after every reach.** Two for each person, both starting at a shoulder.
- **Whoever opens a door is in the picture,** hand on the knob, and the knob sits on the edge that swings.
- **Looking into something: turn the body to it.** From behind, with one hand on the lid and the other clear of the head. A hand drawn over the hair reads as holding the head.
- **A screen seen from behind is turned 30 to 40 degrees,** with the keyboard and mouse in front of whoever uses it.
- **Printed lists never give away later events.** Show only the line the story is on.
- **The number tag is right on the first frame.**
- **Tally marks can be counted at phone size:** groups of five, wide apart, nothing in front.
- **Clothes follow the place.** School and street: the plain hoodie (`p.day=1`). Dinosaur pajamas only at home.
- **One kitchen in every kind of shot,** also the flat ones: green boards, big table, white pipe.
- **Every picture on a wall is different.**
- **Front rows have legs,** also when somebody is only in the background.
- **Small bright dots near a caption read as punctuation.** When print scrolls behind a caption, let the bottom of the page fall into shadow.

## 17. From the owner's screenshots of minutes 2 to 5 (2027-01-02)
- **Gate before every export:** redraw the whole minute, `stale.py N` says `old shots: 0`, then `check_corrections.py N` on the FINISHED video and look at every picture. Old versions go out of the working folder. A bad drawing never comes back.
- **Write the correction down first** (CORRECTIONS.json), then look for the same mistake in the whole film, then fix.
- **Closed solids.** A box has front, side and top. A house has walls, both roof slopes, gable, chimney, porch.
- **Paper faces whoever reads or writes it.** We read over his shoulder.
- **To show the face after a note, the camera moves:** round him and up. The note stays in his hands, seen from its back with the writing shining through.
- **Held food and boxes:** two hands at the sides, fingers behind, thumbs in front, the word free.
- **Thrown things start at somebody:** hand takes the hat off, bare head while it flies, hand catches it.
- **A prop close to the lens shows what it lies on too.**
- **Big events have depth:** near backs, curved stands, boards, flags, players who move.
- **No loose face parts, and count the hands** whenever a prop is moved.
- **Cut the voice only in silence.** Measure the level at the cut; a pause inside a word is always heard.
