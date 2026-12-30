# Blender intro: ring -> cup -> sea -> moon -> grandpa (grey version, 2026-12-30)
Blender 5.1 runs without a window. About 0.5 to 1 second a frame at 1080x1920 with EEVEE, 24 samples. Nothing heavy is kept: everything is rebuilt from these files.
Rebuild (run from the studio folder, OUT = any empty temp folder with fa and fc in it):
`blender -b --factory-startup -P intro/part1.py -- frames 1-180 out OUT/fa scale 1 samples 24`
`blender -b --factory-startup -P intro/part2.py -- frames 171-282 out OUT/fc scale 1 samples 24`
`python intro/sound.py OUT/pre.wav` then `python intro/join.py OUT/fa OUT/fc OUT/pre.wav renders/NAME.mp4`
Quick look: `frames 1-180:9 scale .25 samples 8`.
Files: common.py (camera curves, materials, moon surface), part1.py, part2.py, sound.py, join.py, mind.wav (his line).

## How one thing becomes the next (use this in future videos)
1. Same outline, same place on the screen. The object that carries over never changes (the ring IS the rim of the cup).
2. Hide the change: turn everything except that outline black, or fill the whole picture with one surface (coffee, moon), change the world there, then come out.
3. While the picture is full, no edge of the old thing may still be visible. Check the frames one by one.
4. Keep one light alive across the change (the lamp in the coffee breaks into ripples on the sea).
5. Darken the materials, not the lamp, when only the gold should shine.
6. One camera, one smooth curve. Zoom by equal steps of size, not of distance.

## Traps
- Water: the engine only mirrors what is on screen, so the moon's reflection is computed per wave in part1.py.
- People: hair is cut at a height for a bald top; the neck under an open collar comes from the wardrobe file (Skin_Neck).
- Turning a sitting person: set the final head direction itself; adding up bone turns tilts the head sideways.
- Title is a placeholder: change the three `txt(...)` lines in part2.py; the ring stands in for an O.

## Style learned from a Blender title film (study only, nothing copied)
Dark scenes, one warm lamp, gold against cold blue, strong blur behind, smoke, dust and sparks; sound goes quiet right before the hit; the end returns to the start. Grey shapes and timing first, looks later.

## Owner's verdict on the test (2026-12-30)
The idea was understood, but it is not realistic or detailed enough. This kind of intro is **not for the funny stories**; next time it is made for a sad story.
To raise the realism next time (ideas, not tried yet):
- Render with Cycles instead of EEVEE. A simple gold bullet took about 2 seconds a frame at full size on an RTX 4060 Ti; big scenes will be slower.
- Real scanned materials: wood with scratches, worn gold with fingerprints, a chipped cup.
- Real blur behind the subject, motion blur, dust in the light, real steam and mist.
- A detailed sea with foam, and a moon with real craters.
- Keep people far, dark or from behind; close faces are the hardest part.
