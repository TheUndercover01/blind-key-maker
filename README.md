# Blind Key-Maker

**Can Claude open a locked door it can't see?**

A simulated robot arm stands in front of a locked door. Claude Opus 5.6 controls it with no camera and no description of the lock. All it senses is the torque in the arm's seven joints. It has to feel out the lock, design a key, have it made, and turn it.

[![The robot pushes each pin and the key takes shape](media/key_takes_shape.jpg)](media/key_takes_shape.mp4)

<sub>Click to watch (27 s). The lock is cut open for you. Claude never saw this.</sub>

## Results

| Test | Lock | Opened |
|---|---|---|
| 1 | Simple 5-pin lock | 3 of 3 |
| 2 | Realistic lock: Schlage-pattern sizes, 5 or 6 pins, trick pins, zigzag keyhole | 1 of 3, on its third and last key |

Claude had at most 3 keys per lock and one attempt at each lock. The realistic lock it opened has 78,396 possible keys. Everything is simulated, at 3 times real size, and this is a small sample.

## How it does it

People pick a lock by pushing each pin until it clicks. Claude does the same through the robot's joints, then turns what it felt into the shape of a key.

[![A person picks a lock](media/push_until_it_clicks.jpg)](media/push_until_it_clicks.mp4)

<sub>Click to watch (34 s). The arm's bend is drawn 15 times bigger. The hand is a 3D model.</sub>

- **[EVERYTHING.md](EVERYTHING.md)**: the whole story, how it was built, what can and can't be claimed, and everything Claude thought and did
- **[The winning attempt](results/blind2/thinking/lock_23b0c154.md)**: Claude's own words, step by step. Logs of the other attempts: [test 1](results/blind1/thinking), [test 2](results/blind2/thinking)

## How it was kept blind

The locks were held in a separate server process, and their secrets were sealed with a SHA-256 hash before the run. The player had four tools (`slide`, `push`, `try_key`, `finish`) and no camera, files, shell or web. It was not told that the lock had pins, or how locks are opened.

## Run it

You need Python 3.12 and git.

```
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
./get_panda.sh                                  # the robot arm model
.venv/bin/python check_physics.py               # quick check, must print PASS
.venv/bin/python hardtest.py 0 44               # right keys open the realistic lock, wrong keys don't
.venv/bin/python checks/verify_blind2.py        # replay the winning key on the unsealed locks
```

To let Claude try new hidden locks, you also need Claude Code. `play/agent.py` looks for the copy that comes with the VS Code extension on a remote Linux machine, so change the path at the top if yours is somewhere else. Each attempt cost $1 to $3 at list price.

```
.venv/bin/python play/lockd.py results/mine 8765 3 &                       # hides 3 new locks and names them in results/mine/public.json
.venv/bin/python play/agent.py results/mine 8765 LOCK_NAME claude-opus-5-6
```

## What is here

| Path | What it is |
|---|---|
| `lock2.py`, `arm.py`, `feeler.py`, `machine.py` | The locks and door, the robot arm, the probe, and the machine behind the four tools |
| `play/` | The lock server, the tools, the task text, the launcher and the scoring |
| `checks/`, `hardtest.py`, `keytest.py` | Tests |
| `results/` | Hidden answers, torque logs, motion and thinking logs of all six attempts |
| `media/`, `film/` | The two videos, and [the code that makes them](film/README.md) |

The files listed in `results/blind2-code-sha.txt` are exactly as they were when test 2 ran.

## Credits and license

Code: [MIT](LICENSE). Robot model: Franka Panda from Google DeepMind's MuJoCo Menagerie (Apache-2.0), downloaded separately. Hand model and font: see [film/README.md](film/README.md#credits). Not connected to Schlage or any lock maker.
