# The videos

This draws the two videos in [`media/`](../media) from the saved winning attempt. The robot, pins and door follow the saved joint angles. The camera, the light, the words and the person's hand are added on top. [EVERYTHING.md, section 8](../EVERYTHING.md#8-the-videos) lists what the videos simplify.

## Make them

You need Linux, an NVIDIA graphics card, `ffmpeg`, Python 3.11 for Blender, and the main setup from the [front page](../README.md#run-it).

```
cd film
python3.11 -m venv .blender
.blender/bin/pip install bpy==4.5.18 numpy==1.26.4 pillow --extra-index-url https://download.blender.org/pypi/

./make.sh video1 4 .25      # quick look: 640x360, grainy
./make.sh video1            # full quality: 2560x1440, about an hour on an RTX-class card
./make.sh video2
```

The result is `film/build/video1.mp4`. If it stops, run it again and it carries on. Use `WORKERS=2` if the graphics card runs out of memory.

## What is here

| File | What it does |
|---|---|
| `timeline/video1.py`, `timeline/video2.py` | Words, camera moves and pacing of the two videos. Start here to change something |
| `timeline/` (the rest) | Earlier versions that the final two build on |
| `saved_run.py`, `prep.py` | Turn the saved attempt into positions for every video frame |
| `render.py` | Draws the frames with Blender |
| `hand.py` | The person's hand: skin, hairs, sleeve and grip |
| `words.py` | Background and words |

## Credits

- Hand: based on Blender Studio's Human Base Meshes 1.4.1 (CC0)
- Font: Inter Tight (SIL Open Font License, see `assets/InterTight-LICENSE.txt`)
- Robot: Franka Panda from MuJoCo Menagerie (Apache-2.0)
