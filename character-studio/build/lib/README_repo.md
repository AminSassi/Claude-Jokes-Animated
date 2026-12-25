# Character Studio: people, clothes, places and objects for every story

Open `serve.mjs` with Node (`node serve.mjs`) and go to http://localhost:5190. Buttons at the top: Woman, Man, Old man, Old woman, Closet, People, Places, Objects.

| Folder | What is in it |
|---|---|
| `library/places` | 38 rooms and outdoor sets from the 15 Weird Stories videos, as `.glb` |
| `library/objects` | 105 pieces of furniture and props, at the size they had in the videos |
| `library/people.json`, `library/people` | 143 people of the Weird Stories, and a picture of each. **Inside one story nobody shares a face**: `faces.js` has 16 men's and 8 women's faces, `build/lib/castlist.mjs` hands them out |
| `library/shared` | Pictures and big meshes that several files use. **Keep it next to the other two folders**: the `.glb` files point at it |
| `library/library.json` | The list the page reads: name, group, light, size |
| `library/CREDITS.md` | Who made each model. CC-BY makers must be named in the video description |
| `models/closet_*.glb` | The clothes, on the characters' bones |
| `build/`, `man/`, `woman/`, `old/`, `oldw/` | The scripts that made and check all of it |
| `story-cast/` | 148 looks for the story characters |
| `weird-stories/` | Code of the video engine and the 15 stories |

## Not in this repository

This repository is public, so these stay on the owner's PC:

- `models/man.glb`, `models/woman.glb` and `models/oldman.glb`. They still contain parts of a bought CGTrader character. Without them the page cannot show a person.
- 10 places, 5 vehicles and 4 animals that contain CGTrader models.
- Sound, finished videos and the original downloads.

## Use a room in a new video

```js
const { scene: room } = await new GLTFLoader().loadAsync("library/places/kitchen.glb");
```

- 1 unit is 1 metre, and the floor is at 0. The front of a room faces +Z.
- `userData.wall` holds a wall's direction and position (`[nx, ny, nz, x, y, z]`). Hide the wall when the camera is behind it. `userData.ceil` marks the ceiling.
- Before a move, check that there is room for it: `NEED` in `world.js` has the floor space of all 32 moves.
- Nothing may go through anything: run `build/contact_audit.py` before showing a shot.

## Make the library again

1. `node build/lib/server.mjs`, then open http://localhost:5191/lib/export.html
2. In the page: `await import("/lib/run.js"); await objects(); await places()`
3. `python build/lib/finish.py` packs the files and writes the list and the credits.
4. `python build/lib/share.py <this repository>` copies what may be shared. It replaces everything in `character-studio/`; this README comes from `build/lib/README_repo.md`.
