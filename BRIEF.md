# Blind Key-Maker: brief for Claude Code

You are building this on Ayush's computer. Read all of this before you write code. Ayush makes the decisions marked **ASK AYUSH**. Decide the small things yourself.

## 1. The idea

A robot arm faces a locked door. The robot has no camera. A Claude model controls the robot and can only feel: push something inside the lock, get back force, height and a tiny turn of the lock. It has to work out the shape of the key, make it, put it in, and open the door.

Goal: a short video for X that anyone can follow, plus an honest result.

**What we can claim:** "Nobody told Claude how to do it. It worked it out by feel." Only if that is what happens.
**What we can't claim:** that Claude beats normal code. A short script already opens this lock (section 4).

Two different Claudes are involved. Don't mix them up:
- **You, the builder.** You know everything in this folder.
- **The player.** A separate model that gets a short task text and a few tools. It must never see this folder, the script, or the word "binding".

## 2. What already works

Checked on 25 Dec 2026 in MuJoCo 4.2.0 on Linux, on a normal processor. Not yet run on Windows.

| Check | Result |
|---|---|
| Correct key | opened 20 of 20 random locks |
| Key with one tooth 1 mm off, up to 10 Nm | opened 0 of 240 |
| Script, told where the pins are | opened 20 of 20 new locks, 6 to 14 lifts each |
| Script, finding the pins itself | opened 17 of 20; the 3 misses counted 4 pins, not 5 |
| Script with one trick (spool) pin, told where the pins are | opened 8 of 10 |

**Not built yet:** the robot arm, a key that isn't on a rail, the door, the player's tools, the video.

**Two shortcuts in the current code that you have to remove:**
1. The key slides in on a perfect rail.
2. A motor turns the lock's plug directly. The key only sets the pin heights. In the real version the key itself has to push the plug round.

### Files
- `lock.py`: builds the lock. `rnd(seed)` draws a random lock, `try_key(...)` tests a key.
- `script.py`: the scripted opener. Run `python script.py 10 15`, then add `--blind`.
- `check_physics.py`: 15-second to one-minute check. Run it first, and after every change to the lock.
- `results/physics-check.md`: the full first check.
- `reference/`: files from our last project (hidden object in a sealed box). Patterns to copy, not code to run. They have old paths and need files that aren't here.

Start: `pip install -r requirements.txt`, then `python check_physics.py`. It must print PASS.

## 3. How the lock works

- The **plug** is the part that turns. Five **pin stacks** sit above it. Each has a **key pin** (hidden length) with a **driver pin** on top, pushed down by a spring.
- With no key, the drivers stick down into the plug and block it.
- Lift a stack to exactly the right height and the gap between its two pins lines up with the edge of the plug. That pin stops blocking. When all five line up, the plug turns.
- Every key pin hangs at the same height at rest, so touching them shows nothing about their length.

The code never says "this pin is set" or "unlocked". Blocking comes only from shapes touching. Keep it that way.

Sizes (3 times a real lock): plug radius 18 mm, pin radius 4 mm, pins 12 mm apart, correct lift 1.5 to 8 mm. A key works if every tooth is within about 0.2 mm.

## 4. How I made the script

The trick is that no lock is perfect. Each pin has a slightly different gap around it, here 0.10 to 0.70 mm. So when you turn the plug gently, one pin gets pinched before the others.

1. **Turn the plug gently and hold it** (0.3 Nm). The pin with the smallest gap gets pinched and holds everything.
2. **Push each pin up slowly.** With most pins nothing happens. With the pinched one, the plug jumps about 0.5 degrees when the pin reaches the right height. That jump is the "tick".
3. **Write down the height at the tick.** That is how tall the key has to be there. The set pin's driver now rests on the edge of the plug and stays up.
4. **Another pin is pinched now.** Go round the unset pins again until all five have ticked.
5. **Cut the key** from the five heights, put it in, turn.

Finding the pins (`--blind`): before any of that, slide the probe along just above the resting pin tips. Every pin pushes down on it once.

In the code: `Rig.go` moves things and returns noisy readings. `tick` finds the jump by comparing the median angle just before and just after each moment. `decode` is the loop above. `find_pins` is the slide.

### What went wrong, so you don't repeat it
- **Pins fell below their rest position.** MuJoCo's joint limits are soft by default and the springs pushed through them, which blocked the key. Fix: stiff `solreflimit` on the key pins.
- **Only 1 or 2 of 5 pins ticked.** The driver edges were too rounded (0.35 mm) for the small gaps, so set drivers slid back in. Fix: sharp drivers (0.10 mm) and bigger differences between gaps. The rounding must be smaller than the step between gaps. This makes it a loose lock by real standards. Say so if anyone asks.
- **The probe didn't lift far enough.** It bends about 2 mm under load, so tall pins never reached their height. Use the measured height, not the commanded one.
- **Feeling all the pins opened the lock with no key.** That is how lock picking works. I added a stop at 5.7 degrees while probing (`stop=True`).
- **The tick reads low.** At the script's speed (0.8 s per lift) the height comes out about 0.35 mm too low. At 4 s per lift it is about 0.2 mm too low (3 locks). The script adds a fixed 0.34 mm, learned on locks 0 to 9.
- **Too little turning force** (0.1 Nm) lost set pins on one lock. 0.2 to 0.3 Nm works.

## 5. The rules for working with Ayush

1. **Storyboard first, then stop and wait.** No video rendering before Ayush says yes.
2. One thing at a time. Show it, then go on.
3. No player attempts until Ayush says yes. They use Ayush's Claude plan.
4. Short, plain messages. Answer first. No jargon on screen, few words, no measurements.
5. Watch every clip all the way through before you send it. Fix shaking and glitches first.
6. If the goal has to shrink, say so and ask.
7. Ayush makes the final post. Don't publish anything.

## 6. Build steps

Stop at the first step that fails its pass mark. Tell Ayush what happened and what you suggest.

### Step 1: a real key in a real slot
Work on a copy of `lock.py`.
- Give the plug a proper key slot with walls, open at the front, with a small funnel at the mouth. Today the gap between the plug halves is about 8 mm wide and the key blade is 3.6 mm.
- Make the key a free body with a handle that the gripper can hold. Remove the rail.
- Remove the motor from the plug for this test. The key's blade must turn it.
- Keep the probing motor separate. One arm can't hold the turning force and push pins at once, so a small motor on the lock does the holding. We say that openly.

**Pass:** held by a simple hand that can move in all directions, the correct key goes in and turns 90 degrees on 20 of 20 locks. One tooth 1 mm off opens 0 of 40.

### Step 2: the arm and the door
- Franka Panda from `google-deepmind/mujoco_menagerie`, folder `franka_emika_panda` (I looked at commit `0b8773ab17a2472e819ac366cd9f73d4df352435`). Check its licence file and credit it.
- Lock fixed in a door on a hinge, with a latch that the plug pulls back. The door opens because the latch lets go, not because code says so.
- The arm holds the feeler for probing and the key for opening. Changing tools can be a cut. Don't build a tool changer.
- Pushing the key in took 10 to 14 N on the rail and turning took under 0.35 Nm, so the arm is strong enough. Lining up is the risk. With default settings the arm sags about 0.6 mm under a 4.5 N load.
- If small contacts and the whole arm together get slow or shaky, lower the timestep before you soften the contacts. The lock gave the same result at 0.05, 0.1 and 0.2 ms.

**Pass:** the arm puts the correct key in, turns it, and the door swings open on 10 of 10 locks. A wrong key opens 0 of 10. The script, using the arm's feeler, opens at least 8 of 10.

Then show Ayush one short, rough clip of the correct key opening the door, and the storyboard from section 8. **ASK AYUSH** for the storyboard yes.

### Step 3: the player's tools
Four tools and nothing else:

| Tool | What it does | What it returns |
|---|---|---|
| `slide(height, from, to)` | moves the feeler along inside the lock | force along the way |
| `push(position, height, turning_force)` | pushes up slowly at one place while the lock is held with that turning force | force, height and lock angle along the way |
| `try_key(positions, heights)` | makes a key, puts it in, turns it | how far it turned, and whether the door opened |
| `finish(explanation)` | ends the attempt | nothing |

- Limits: 3 slides, 20 pushes, 3 keys. The script needs 6 to 14 pushes.
- The turning force stays on between pushes, or set pins drop. Say this in the tool text as a plain fact about the machine.
- Return numbers as a table of about 40 rows. No hints such as "tick found".
- Push slowly (about 4 s) so the reading is close to true. Then cut every key a fixed 0.35 mm higher than the player asks: 0.2 for the low reading and 0.15 to land mid-window. Measure these again with the arm. It is the same for everyone and goes in the report. Without it a player who does everything right still gets a jammed key.
- Random springs, always. With identical springs the resting force could give the pin length away.
- Noise: 0.05 N, 0.05 mm, 0.02 degrees. At 0.1 degrees the script found every pin on only 3 of 5 locks, so don't raise the angle noise without testing.

**What the player is told:** there is a lock it can't see, a key is a row of heights at positions along the slot, what the four tools do, the limits, and the goal of opening the door.
**What it is not told:** how many pins there are, where they are, how locks are picked, that pins are pinched one at a time, or the script's result. A model may know about lock picking from its training. That is fine, but say it in the report.

**Pass:** the script plays through these exact tools and limits, finding the pins itself, and opens at least 8 of 10 locks. If it can't, the tools are unfair to the player. Fix them first. `find_pins` probably misses pins with weak springs, because it only counts pushes over 1 N. Improve it on locks 100 and up, not on the test locks.

### Step 4: keep the player blind
Copy the pattern in `reference/`:
- `truthd.py`: a separate process holds the hidden lock. It prints only a sha256 of the sealed file before the first attempt, and shows the answer after the last one.
- `blindmcp.py`: the tools, as an MCP server. It never holds the answer.
- `agent.py`: starts a player with `claude -p`, built-in tools off, only our MCP server, no settings files, streaming log saved.

Run the player in an empty folder outside this project. Otherwise it may load `CLAUDE.md` and read the method. Before any real attempt, start one player, list its tools and check it has exactly four, with no shell, files or web. Ask what it was told about the lock. If anything from this folder shows up, stop and fix it. This check uses a little of Ayush's plan, so include it when you ask.

### Step 5: the small test
**ASK AYUSH** before this step. Give the expected cost.
- 3 new locks, Opus 5.6 and Sonnet 5.6, one attempt each: 6 attempts. The script plays the same 3 locks.
- Our last project cost at least $1.22 per Opus 5.6 attempt and $0.50 per Sonnet 5.6 attempt at list price, so about $5. Allow $4 to $12 and stop at $15.
- Before you start, write down a prediction and the sha256.
- Run one first, look at the cost, then the rest.

Score, fixed now:
1. Door opened, yes or no, and on which key.
2. Pins counted right.
3. Height error per pin.
4. Pushes used.
5. Did it find the tick by itself? Quote the line where it says so.

Six attempts is an early signal. Give counts ("2 of 3"), never rank the models on it.

## 7. Save everything

For each attempt: joint and pin positions 100 times a second, every reading the player saw, every key it made in order, the full transcript, the cost, and the hidden lock after the end. Render from these files later. Never re-run an attempt to get a nicer picture.

Keep a `STATE.md` with what is done, what is running and what is next, so a new session can pick up.

## 8. Storyboard to show Ayush (a proposal, not agreed)

The one new thing this video teaches: you can open a lock by feeling which pin is stuck.

1. **0 to 2 s:** the inside of a lock, cut open, pins jumping as a key slides in. The door swings open.
2. **Rewind.** The lock closes up. Big word: "BLIND". The robot can't see in.
3. **Feeling.** Split screen: the robot outside, the cut-open lock below. Claude's thoughts in a few plain words.
4. **The tick.** One pin clicks into place, the lock turns a hair. Make this moment big, with sound.
5. **The wrong key,** if there was one. It jams.
6. **The right key** goes in, turns, the door opens. If no attempt opened it, end on the best failure and say so.

Label the cut-open view so nobody thinks Claude can see it. 16:9, 1080p.

## 9. Your first message to Ayush

After step 1, send three lines: did it pass (with counts), what you changed, what you do next. Don't start with questions.
