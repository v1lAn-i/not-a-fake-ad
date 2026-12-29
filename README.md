# Not a fake ad

**[Play it in your browser](https://v1lan-i.github.io/not-a-fake-ad/)** (phone or computer, nothing to install)

A mobile game that plays the way those "bridge and gates" ads look. One soldier, blue gates that grow when you shoot them, red gates that shrink you, tyre stacks with a prize on top, a red horde, and a giant who punches the road.

Level 1 follows the ad beat by beat. Level 2 is the desert fork from the same video. After that the levels are generated, with four settings (bay, desert, sunset, frost), and get harder until about level 20.

## Play

```bash
python3 tools/serve.py 8130
```

Then open http://localhost:8130. Drag left and right, or use the arrow keys or A and D. Space starts, Esc pauses.

The live copy is served by GitHub Pages from this repository. The `web` folder also works on any other static host. There is no build step and nothing to install.

## How it is made

| Part | Where |
|---|---|
| Characters, vehicles, bridges | Modelled, rigged and animated by Python scripts in Blender: `tools/models` |
| Engine (WebGL 2, no libraries) | `web/js/render.js`, `web/js/shaders.js` |
| Rules and balance | `web/js/game.js`; weapons and vehicles are the `TIER` and `MATE` tables at the top |
| Levels | `web/js/levels.js` |
| Light and colours per setting | `web/js/themes.js` |
| Effects | `web/js/fx.js`, painted by `tools/models/atlas.py` |
| Sound and music | Computed in `web/js/audio.js`, no recordings |

Rebuild the models after changing a script (needs Blender 5.2; the first folder is for temporary files):

```bash
bash tools/models/build.sh /tmp/nafa-models
```

`python3 tools/share.py` writes `share/`, a version for hosts that wrap the page themselves.

## Testing

`?dev` exposes the game in the console, `?dev&hold` stops the clock so a script can step it, `?level=5` opens a level, `?all` unlocks them all, `?q=0` to `?q=2` sets the picture quality. `?dev&bot` lets a bot play (it lives in `/dev/test.js`), `/dev/view.html` shows single models, `/dev/gpu.html` reports what the graphics chip supports.

## Credits

All models, animations, effects, sounds and code were made for this game. It imitates the style of an ad and uses no files, names or logos from it. The Inter typeface is by The Inter Project Authors, under the SIL Open Font License 1.1 (`web/css/Inter-LICENSE.txt`).
