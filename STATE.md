# State (25 Dec 2026)

Use `.venv/bin/python` (Python 3.12, MuJoCo 4.2.0 needs 3.11 or newer, and `mcp<2`).

## Ayush decided
- Keep the current key design. Ideas for a fancier key are for later (below).
- Run Opus blind on the Franka. **Its only sensor input is the 7 joint torques** (stricter than BRIEF step 3: no height or lock-angle readout).
- It must have no access to files, and no idea what the lock or key looks like.

## Done
- `check_physics.py`: PASS (10 of 10, 0 of 40).
- Step 1, real key in a real slot (`lock2.py`, `keytest.py`): PASS, 20 of 20 right, 0 of 40 wrong.
- Step 2, arm and door (`arm.py`): PASS, 20 of 20 right, 0 of 20 wrong. Script through the arm's feeler (`feeler.py`): PASS, 9 of 10 (locks 10-19).
- Step 3, player's tools, torques only (`machine.py`, `scriptplayer.py`): PASS, script opened 9 of 10 (locks 10-19).
  This was the second go on those locks: the first gave 7 of 10. The fixes were tuned on locks 100 and up, where it now opens 25 of 30.
- Step 4, blinding (`play/`): checked. Player has exactly 4 tools, no files, shell or web, empty folder. It does see the account email, added by the Claude program.

## Result: `results/blind1` (25 Dec 2026)
Opus 5.6 blind, joint torques only: **opened 3 of 3** sealed random locks (one on key 2, two on key 1). 19 of 20 pushes each time. All 5 pins found every time.
Finished teeth of the winning keys were -0.15 to +0.31 mm from true. Cost 1.80 + 1.01 + 1.28 = 4.09 dollars at list price. My prediction was 1 of 3.
The script on the same locks: 2 of 3, with fewer pushes (8 to 12). Scores in `results/blind1-score.txt`, sha256 matches. Transcripts, readings and motion are saved per attempt: render from those.

## Engineered lock (`LOCKSPEC=real`, `rnd_real` in `lock2.py`)
Ayush, 25 Dec: design the lock as a lock engineer would, NOT so that Opus can open it. Whether Opus can is the experiment.
- Schlage-pattern numbers at 3 times size: cuts .156 in apart, first cut .231 in from the shoulder, .035 in flat with 45 degree sides (Framon manual), neighbour limit 7, depths 0-9.
- From memory, not confirmed in a source: .015 in depth step, .165 in shortest pin, .500 in plug. Assumed: plug gap, drilling spread, springs, blade thickness, spool shape, exact groove shape.
- 6 chambers, 5 or 6 pins, 1 or 2 spool pins, zigzag keyway. Keys are cut to code, no hidden height correction.
- `hardtest.py 0 44`: right key 44 of 44, one cut a single depth step off 0 of 44 (`results/real-lock-keytest.txt`). A cut works from about -0.2 to +0.1 mm.
- Arm for this lock: dry joint friction, firmer hold, push limit 60 N.
- Player tools now fit this lock (`machine.py`, `feeler.py`, `play/`); lock2.py and arm.py unchanged. Arm feels both side walls to centre the probe. Reaches every pin on 24 of 24 practice locks. Right key through the player's tool 12 of 12, wrong 0 of 12. First test's player code kept in `results/blind1/play_code/`.
- `results/blind2`: Opus 5.6 on 3 sealed locks, started 04:26 on 25 Dec, cut off by the account's 5-hour usage limit. `play/resume.py` continues the same conversations after 05:20 (same locks, same counts; the lock server must stay up, pid from `pgrep -f "lockd.py results/blind2"`). Prediction in `results/blind2-prediction.md`: 0 of 3. After all three have finished: reveal, then `play/score.py results/blind2`.

## Result: `results/blind2` (25 Dec 2026), engineered lock
Opus 5.6 blind, joint torques only: **opened 1 of 3** sealed locks (23b0c154, on its third and last key). Prediction was 0 of 3. sha256 matches. The untuned script opened 0 of 3.
It counted the pins right on all three. True key opens all 3 locks; keys one step off on any one pin open none (16 tried); the winning key opens again on replay (`results/blind2-verify.txt`).
Failure on acecc4e0: two cuts 0.27 to 0.29 mm too low AND cuts placed 0.6 to 1.1 mm too deep; either error alone keeps it shut (`results/blind2-why-lock2.txt`). The brief warns about height errors but not position errors. Total cost 8.60 dollars at list price. On d24919ed: pin 1, a trick pin, was about 1 mm too low.
All three runs were interrupted by the account usage limit and resumed in the same conversation (`play/resume.py`). Say so when reporting. One attempt per lock, 3 locks: a small sample.

Readable logs of what Opus thought, did and got back: `results/blind1/thinking/`, `results/blind2/thinking/` (made by `play/thinklog.py`). Some thinking blocks are blank in the transcripts.

## Public write-up
`EVERYTHING.md` is the one document for writing the thread (story, build, claims, all logs). Built by `play/makedoc.py` from `play/doc_head.md`; it stops if a quote isn't in the logs. This folder is its own git repository, meant for github.com/TheUndercover01/blind-key-maker. Raw transcripts stay local (account details); cleaned ones are in `results/*/thinking/`.

## Next
- Sonnet 5.6 on the same kind of test: not started, ask first.
- Key-and-hole clip `pictures/key_and_hole.mp4`: done and checked, correct key on lock 0 (not an Opus run). The door post in it is for looks. Storyboard for the X video still needs a yes.

## Fancier key, for later
Side grooves with a matching zigzag keyhole (real contacts, so rerun steps 1 and 2), a lock with clear high and low teeth for pictures, a less perfect head, softer edges, duller brushed metal. Keep 5 pins.

## Things to be open about
- The tool is welded to the hand while held. Arm collisions are off. The outer steel ring is for looks.
- Joint torques are the ones the arm's motors apply, minus the arm's weight, plus noise. Joint friction is not simulated.
- The player is told the machine's facts: how 1 N shows up in the joints, that the hand gives 1 mm per 3 N, and what key height zero means.
- Every key is cut 0.28 mm higher than asked, for everyone, because the click reads low through the arm.
- A tooth works from about 0.15 mm too short to 0.33 mm too tall. This is a loose, 3x size lock.
- A torque-only player also learns whether the door opened.

## Learned
- An open slot lets the key lift. Lips over a flange on the blade fix it.
- Stiff position servos wedge the key with thousands of N. Torque control with a force cap fixed it.
- The click is easy to feel in the joints: a stuck pin pushes back with 5 to 7 N at 0.3 Nm, and drops to 3 to 4 N when it clicks.
- Let the arm settle before each push, or its wobble looks like a touch.
