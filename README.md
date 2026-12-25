# Blind Key-Maker

**Can Claude open a locked door it can't see, by feel alone?**

A simulated robot arm faces a locked door. Claude Opus 5.6 controls it with no camera and no description of the lock. The only thing it senses is the torque in the arm's seven joints. It has to feel out the lock, design a key, have it made, and turn it.

| Test | Lock | Opened |
|---|---|---|
| 1 | Simple 5-pin lock | 3 of 3 |
| 2 | Realistic lock: Schlage-pattern sizes, 5 or 6 pins, trick pins, zigzag keyhole | 1 of 3, on its third and last key |

Claude had at most 3 keys per lock and one attempt at each. Everything is simulated, at 3 times real size, and this is a small sample.

![The key and the lock](pictures/real_key_and_lock.png)

- **[EVERYTHING.md](EVERYTHING.md)**: the whole story, how it was built, what can and can't be claimed, and everything Claude thought and did
- [The winning attempt](results/blind2/thinking/lock_23b0c154.md), and [all](results/blind2/thinking) [six](results/blind1/thinking) logs

![The lock cut open with the right key in](pictures/real_inside_key_in.png)

<sub>Cut open for you to see. Claude never saw this.</sub>

The locks were held in a separate server process, and their secrets were sealed with a SHA-256 hash before the run. The player had no camera and no shell access to those secrets.

## Run it

```
python -m venv .venv && .venv/bin/pip install -r requirements.txt   # Python 3.12
./get_panda.sh                                  # the robot arm model
.venv/bin/python hardtest.py 0 44               # right keys open the realistic lock, wrong keys don't
.venv/bin/python checks/verify_blind2.py        # replay the winning key on the unsealed locks
```

Robot model: Franka Panda from Google DeepMind's MuJoCo Menagerie (Apache-2.0). Not connected to Schlage or any lock maker.
