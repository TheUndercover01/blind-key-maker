# Blind Key-Maker: everything in one document

This file has everything. Part 1 is the story, part 2 is how it was built, part 3 is the complete record of what Claude thought and did. Every number here comes from saved files in this repository. Quotes are word for word. Section 3 says which claims are safe and which are not.

---

# PART 1: THE STORY

## 1. In one paragraph

A simulated robot arm stands in front of a locked door. Claude Opus 5.6 controls the arm. It has no camera, no picture of the lock and no picture of the key. The only thing it can sense is the torque (twisting effort) in the arm's seven joints. It has to feel around inside the lock, work out what shape the key must be, have that key made, put it in and turn it. On a lock built to real door-lock dimensions, with trick pins meant to fool lock pickers, it failed twice, worked out what was wrong with its own measurements, and **opened the door with its third and last key**.

## 2. The results

| Test | Lock | Opened | Details |
|---|---|---|---|
| Test 1 | Simple 5-pin lock, loose fit | **3 of 3** | Two on the first key, one on the second |
| Test 2 | Realistic lock: Schlage-pattern sizes, 5 or 6 pins, trick pins, zigzag keyhole, tight fit | **1 of 3** | Opened on the third and last key |

- Every lock was random, sealed before the run, and new to Claude. One attempt per lock.
- In each attempt Claude could make at most **3 keys**.
- It counted the pins correctly on **all 6 locks**.
- The builder's written predictions, made before each test, were 1 of 3 and 0 of 3. Claude beat both.
- All six attempts together cost $12.69 at list price ($4.09 and $8.60).

### The three locks of test 2

| Lock | Pins | Trick pins | Result | Slides / pushes / keys used | Why |
|---|---|---|---|---|---|
| A (`23b0c154`) | 5 | 1st and 3rd | **Opened on key 3** | 3 / 34 / 3 | All five cuts within about 0.2 mm of true |
| B (`acecc4e0`) | 6 | 1st | Stayed shut | 3 / 35 / 3 | Two cuts nearly 0.3 mm too low, and cuts up to 1.1 mm out of place along the key |
| C (`d24919ed`) | 5 | 1st and 2nd | Stayed shut | 3 / 35 / 3 | First cut, on a trick pin, about 1 mm too low on every key |

### The three locks of test 1

| Lock | Result | Slides / pushes / keys used |
|---|---|---|
| `2ca2f635` | Opened on key 1 | 1 / 19 / 1 |
| `96571a86` | Opened on key 1 | 1 / 19 / 1 |
| `cdfc1721` | Opened on key 2 | 2 / 19 / 2 |

## 3. What can and can't be claimed

**True, safe to say**
- Claude Opus 5.6 opened a locked door in simulation without seeing anything, using only the torques in a robot arm's joints.
- It was not told how many pins there were, where they were, what kind of lock it was, that some pins were trick pins, or how to open locks.
- It worked out the shape of the key by feel, and the key it designed turned the lock and opened the door.
- On the realistic lock it failed twice, found errors in its own measurements, and opened it with its last key.
- It opened all 3 simple locks and 1 of 3 realistic ones.

**Not true, don't say**
- That it was a real, physical robot or lock. Everything is a physics simulation (MuJoCo).
- That it can open any lock, or your front door. The lock is modelled at 3 times real size, and it failed on 2 of the 3 realistic ones.
- That it succeeded "on its third try at the test". It had three keys per lock; lock A opened on the third key.
- That it learned lock picking from nothing. It was not told how, but it has surely read about locks in training, and it guessed "pin tumbler" early.
- That it beats ordinary code. On the simple locks a short script opened 2 of the same 3. On the realistic locks that script opened 0 of 3, but it was never tuned for them, so it isn't a fair contest.
- That 1 of 3 is a success rate. Three locks is far too few for that.

**In short:** it is a simulation, and it opened 1 of the 3 realistic locks. It failed twice, corrected itself, and opened that one with its last key.

## 4. The best story: lock A, step by step

The hidden lock: five pins, with trick pins in the 1st and 3rd places. The door also sat 1 mm sideways and 0.6 mm lower than the robot had been told.

1. **It finds the pins with one stroke.** It slides a thin probe along the keyhole once and reads the torques. *"The slide shows five spring-loaded parts, about 12 mm apart."* Correct. Nobody had mentioned pins.
2. **It invents a plan.** *"Next I'll push each one with a light turning force on the lock, to see which one binds."* This is how lock pickers work. The tools make it possible, but the instructions never suggest it.
3. **It feels the lock give way, one pin at a time.** A stuck pin drags. When it reaches the right height, it lets go. *"Two parts dragged under 0.4 Nm, near 9.2 and 8.4; the other three only felt like springs."*
4. **It makes a mistake and admits it.** The lock turns slightly and traps the probe, but Claude has already sent a batch of pushes. *"Nine of the twelve pushes failed because the feeler was stuck, so I should have checked the first result before sending the rest."*
5. **Key 1: the door stays shut.**
6. **It works out why its measurement is bad.** The height where a pin lets go changes from one push to the next. So it finds a better way: set the pin first, then touch it again and measure where it rests. *"Resting heights repeat better than release points: key 1 read 0.3 too high at 22.4 mm and nearly 0.2 too low at 70.3 mm, which explains the failure."*
7. **It becomes careful.** It creeps up on the last pin: 9.0, 9.3, then 9.6. *"It let go at 9.4, with the feeler barely past the release point."*
8. **Key 2: still shut.** One key left, and one push.
9. **It picks out the two worst cuts.** *"Key 2 looks too low at 34.4 and 58.3 mm."* The unsealed answer shows that those were exactly the two worst cuts on that key (0.34 and 0.24 mm too low). It had no way to look this up.
10. **It checks its positions from the other direction** by sliding the probe backwards, finds its cuts are slightly out of place, and shifts them by 0.1 to 0.3 mm.
11. **Key 3, the last one: the lock turns 86 degrees, the bolt pulls back, the door swings open.** *"key 3 of 3: the door OPENED"*

### Lock A: the numbers

Heights in mm, as the key needs them. The true heights were sealed until all three attempts had ended.

| Pin | 1 (trick) | 2 | 3 (trick) | 4 | 5 | Result |
|---|---|---|---|---|---|---|
| **True height** | **4.63** | **8.06** | **6.91** | **5.77** | **8.06** | |
| Key 1 | 4.75 | 7.95 | 6.70 | 5.65 | 7.85 | shut |
| Key 1 error | +0.12 | -0.11 | -0.21 | -0.12 | -0.21 | |
| Key 2 | 4.45 | 7.72 | 6.69 | 5.53 | 8.00 | shut |
| Key 2 error | -0.18 | -0.34 | -0.22 | -0.24 | -0.06 | |
| Key 3 | 4.47 | 7.87 | 6.70 | 5.60 | 8.03 | **opened** |
| Key 3 error | -0.16 | -0.19 | -0.21 | -0.17 | -0.03 | |

- A cut works from about 0.2 mm too low to 0.1 mm too high, on a lock 3 times real size.
- Claude read 4,010 rows of torque on this lock, about 28,000 numbers, and took under 11 minutes.
- It says plainly what it doesn't know: *"I changed the heights, the cut positions, the ridges and the tip all at once, so I can't say which change made it work."*

## 5. The good moments in the failures

**Lock C: it named the trick pins, both of them.** Trick pins (spool pins) have a waist, so they let go too early and fool the picker. Nobody told Claude they existed. Its report: *"The pins at 22.4 and 34.4 seem to be notched, so they give a false "set" before the real one."* Those are the 1st and 2nd pins, exactly the two trick pins. It still lost, because it couldn't measure the first one's true height, and it knew: *"The heights at 22.4 and 58.4 are the most likely to be wrong."* The first one was indeed far off, by about 1 mm.

**Lock B: it suspected the trick pin too.** *"Part 1 also gave a small bump low down, which may be a decoy notch."* Pin 1 was that lock's only trick pin. It got three of six cuts within 0.05 mm on its first key. Two others were nearly 0.3 mm low, and its cuts sat up to 1.1 mm out of place. Either problem alone keeps this lock shut.

**Test 1, lock `cdfc1721`: a wrong theory, dropped.** After key 1 failed, Claude felt a steady 34 N push along the slot and thought something was blocking the key. It spent six pushes and a slide hunting for an obstacle, found none, and changed its mind: *"I now think the heights are the likely fault, and my first key was probably 0.15–0.35 mm too tall."* It cut a slightly shorter key and the door opened.

## 6. How it opens the lock, in plain words

1. **Slide.** Run a thin probe along the keyhole. Each hanging pin gives a bump. Now you know where the pins are.
2. **Twist gently.** A light turning force pinches one pin at a time, because no lock is made perfectly.
3. **Push each pin up.** Most feel like a spring. The pinched one drags.
4. **Feel it let go.** At exactly the right height the drag disappears. That height is how tall the key must be there.
5. **Go to the next pinched pin.** Repeat until all have let go.
6. **Make a key from those heights, put it in, turn it.**

Claude does all of this from seven torque numbers per row. No height, position or lock angle is ever shown to it.

## 7. Numbers worth knowing

- It feels the lock through the robot's joints, like finding a key's shape through your own shoulder and elbow.
- The probe's ball is 2.4 mm across. The working window for each cut is about 0.3 mm.
- The hand is springy: 3 N of push bends it about 1 mm, more than three times the whole window. Claude has to correct for that itself.
- The robot is told the wrong place for the door every time, by up to 1 mm and half a degree.
- With 10 depths on each of 5 pins, the lock rules allow 78,396 different keys. With 6 pins, 751,140. Claude gets 3 tries, and is not told that the depths come in steps.
- A key with a single cut one step off does not open these locks: 0 of 44 in testing, against 44 of 44 for the right key.

## 8. The videos

Both show the winning attempt on lock A. The robot, pins and door move as they did in the saved run (`results/blind2/motion_23b0c154.npz`), sped up, slowed down and cut to the useful parts. The code that draws them is in `film/`.

- `media/key_takes_shape.mp4`: the robot pushes each pin and the key takes shape.
- `media/push_until_it_clicks.mp4`: a person picks a lock, then the robot does the same thing.

**What the videos simplify**

- The lock is cut open so you can see inside. Claude never saw this.
- The key takes shape while the pins are pushed. In the real attempt Claude measured first and then had whole keys made. The key shown is the third one, which opened the door. The first two are not shown.
- The arm's bend is drawn 15 times bigger. The real bend is about 2.4 mm, worked out from the push force, not measured.
- The lines under "Claude thinks" were written for the video. Claude's real words are in part 3.
- The person's hand is a 3D model, there to explain the idea.

**Pictures**

| File | Shows |
|---|---|
| `pictures/real_key_and_lock.png` | The realistic key and lock |
| `pictures/real_keyhole.png` | Looking into the zigzag keyhole |
| `pictures/real_inside_open.png` | The lock cut open, no key |
| `pictures/real_inside_key_in.png` | The lock cut open, right key in, all pins lined up |
| `pictures/key_and_hole.mp4` | Clip: the robot opening the simple lock with the correct key. This is **not** a Claude run |
| `pictures/key_and_lock.png`, `inside_cutaway.png`, `pin_alone.png`, `pin_in_lock.png` | The simple lock from test 1 |

---

# PART 2: HOW IT WAS BUILT

## 9. Who did what

Two separate Claudes were involved.

- **The builder:** Claude Opus 5.6 in Claude Code, directed by Ayush Deshmukh. It built the lock, the robot, the tools and the tests. It knows everything.
- **The player:** a separate Claude Opus 5.6, started fresh for each lock. It got a one-page task text and four tools. It never saw the builder's files, notes or conversation.

Ayush set the direction: only joint torques as input, no access to anything else, and a lock designed the way a lock engineer would, never tuned so that Claude could win.

## 10. The world

- **Physics:** MuJoCo 4.2.0, stepped 10,000 times per simulated second.
- **Robot:** a Franka Panda, a common 7-joint research arm, from Google DeepMind's MuJoCo Menagerie (Apache-2.0). It is controlled by torque, 1,000 updates a second, and its hand behaves like a damped spring.
- **Door:** on a hinge, with a spring bolt. The lock's plug pulls the bolt back through a cam. The door opens only because the bolt has left the strike.
- **Nothing is faked in code.** No line says "this pin is set" or "this lock is open". Pins block the lock only because solid shapes touch.
- **Door position error:** up to 1 mm in two directions and 0.5 degrees about each axis, new for every lock. The robot isn't told.

## 11. The two locks

A pin-tumbler lock has a round **plug** that turns. Spring-loaded **pins** stick down into it, each split in two. When a key lifts every split to the edge of the plug, the plug can turn. One wrong height blocks it.

| | Test 1: simple lock | Test 2: realistic lock |
|---|---|---|
| Size | 3 times real | 3 times real |
| Pins | 5 | 5 or 6 in 6 chambers |
| Pin spacing | 12 mm | 11.9 mm (0.156 in at 3x, Schlage pattern) |
| Heights | any value, 1.5 to 8 mm | 10 fixed depths, 1.2 to 11.5 mm |
| Trick (spool) pins | none | 1 or 2 |
| Keyhole | plain slot | zigzag, matching grooves on the key |
| Working window per cut | about -0.15 to +0.33 mm | about -0.2 to +0.1 mm |
| Joint friction and sensor drift | none | yes |
| Sensor noise | 0.05 Nm per sample | 0.10 Nm per sample |
| Hidden help | every key cut 0.28 mm taller than asked | none, keys cut exactly as asked |
| Limits | 3 slides, 20 pushes, 3 keys | 3 slides, 35 pushes, 3 keys |

**Where the realistic sizes come from**
- From published sources: cut spacing, first cut position and cutter shape ([Framon key machine manual](https://www.framon.com/pdfs/manuals/Framon-Depth-and-Space-Manual.pdf)); the limit on how much neighbouring cuts may differ ([CLK Supplies](https://cdn.shopify.com/s/files/1/0839/9519/files/MACS.pdf), [Allegion](https://kc.allegion.com/kb/article/what-is-the-maximum-adjacent-cut-specification-or-macs)); pin width ([Master Lock manual](https://cdn.masterlock.com/masterlock/resources/documents/pdf/7000-0031_Technical_Manual_pg_13_17.pdf)).
- From the builder's memory, not confirmed: depth step, shortest pin, plug width.
- Estimated: clearances, drilling spread, springs, trick pin shape, exact groove shape.

So "built to Schlage-pattern dimensions" is fair. "An exact copy of a Schlage lock" is not. There is no link to Schlage.

## 12. What Claude can do and feel

Four tools and nothing else:

| Tool | What it does | What comes back |
|---|---|---|
| `slide` | Moves the probe along the slot | Seven joint torques, one row per mm |
| `push` | Holds a turning force on the lock and raises the probe at one place | Seven joint torques, one row per 0.1 mm |
| `try_key` | Makes a key from a list of positions and heights, puts it in, turns it | Seven joint torques, and whether the door opened |
| `finish` | Ends the attempt with an explanation | Nothing |

- It is **told**: how the arm behaves (how 1 N shows up in the joints, how much the hand bends), how a key gets cut, the limits and the goal.
- It is **not told**: that there are pins, how many, where, how deep, that some are tricks, that depths come in steps, or how locks are opened.
- The heights in its tables are the ones it *commanded*, not measured ones. The door error, the springy hand and the friction are its problem to sort out.
- The exact text it was given is in part 3.

## 13. How it was kept blind

1. **Separate truth server.** The locks live in another process. It draws them with a random source, prints only a sha256 fingerprint, and releases the answers after every attempt has ended.
2. **Fingerprint checked afterwards.** Test 2: `22e2735fd32686843c5b551256b6ad3a57e1c0987504cb82e6cd3cea6dd4ce22`. Test 1: `31840e858db40dead53c670cbda79aeb4337bf6a4b581fdaad55aef0b5ab552e`. Both match.
3. **Four tools only.** No files, shell, web, images or memory. The player ran in an empty folder outside the project, with no settings loaded.
4. **Asked directly.** Before the tests a player was asked what it knew about the lock. It knew only the tool descriptions, plus general context the Claude program adds, such as the date and account details.
5. **Transcripts checked.** In test 2 the only tools used were the four above.
6. **Prediction written first,** before each test.

## 14. How it was tested

| Check | Result |
|---|---|
| Simple lock, simple hand: right key | opened 20 of 20 |
| Simple lock, simple hand: one tooth 1 mm off | opened 0 of 40 |
| Simple lock, robot arm: right key / wrong key | 20 of 20 / 0 of 20 |
| Realistic lock, robot arm: right key | opened 44 of 44 |
| Realistic lock, robot arm: one cut a single depth step off | opened 0 of 44 |
| Realistic lock, through the player's own tool: right / wrong key | 12 of 12 / 0 of 12 |
| Probe can reach every pin | 24 of 24 practice locks |
| The three sealed locks, afterwards: true key | opened 3 of 3 |
| The three sealed locks, afterwards: one pin one step off | opened 0 of 16 |
| Claude's winning key, replayed | opened again |

## 15. What went wrong while building it

- **The key lifted itself out of the slot.** Fixed with lips over a flange on the blade, as real keyways do.
- **A stiff robot wedged the key** with thousands of newtons. Fixed with torque control and a cap on force.
- **The arm's wobble looked like touching a pin.** Fixed by letting the arm settle before each push.
- **Torque snapshots caught the arm's tremble.** Fixed by averaging over each 10 ms sample, as real sensors do.
- **The realistic key jammed on a leftover setting and a blunt tip.** Fixed with exact cuts and a bevelled tip.
- **The probe scraped the zigzag walls.** The robot now touches both side walls and aims for the middle. The lock was not changed.
- **Direction change from Ayush:** the builder had started adjusting things so that Claude could manage. Ayush stopped it: design the lock like an engineer, and let the test show whether Claude can open it.

## 16. How the logs were made

- The player runs through the Claude command-line program, which saves every message as it happens.
- The lock server separately logs each tool call, the full torque table it sent, and the hidden truth at that moment (pin heights, lock angle). The hidden part was never sent to the player.
- It also saves the position of every joint, pin and the door 100 times a simulated second.
- `play/thinklog.py` turns the transcripts into the readable logs in part 3. The words are unchanged. Torque tables are shortened to a row count there; the full tables are in `results/*/log_*.jsonl` and `results/*/thinking/transcript_*.jsonl`.
- **Not every thought is there.** The Claude program saved some thinking blocks blank. What is shown is everything that was readable.
- Account details, session ids and folder paths were left out of the public transcripts. The words, tool calls and torque tables were not touched.

## 17. Everything to be open about

- Simulation only, at 3 times real size.
- The tool is fixed to the robot's hand while held; there is no real grasping. The arm itself can't bump into things. Swapping the probe for a key is a cut.
- A small motor on the lock holds the gentle turning force, because one arm can't twist and push at once. While probing, a stop keeps the lock from opening.
- "Making a key" means the simulator builds a new key shape from Claude's numbers. Nothing is machined.
- When a key is tried, Claude also learns whether the door opened.
- In test 1 every key was cut 0.28 mm taller than asked, to cancel a known low reading. Test 2 had no such help.
- **Test 2 was interrupted.** The account's usage limit cut off all three attempts partway. They continued in the same conversations, with the same locks and only the tries they had left. The only new text was: "You were interrupted by a usage limit. Carry on from where you were."
- The test 2 instructions warn that small height errors matter, but don't say the same about position, which was one of the two things that sank lock B.
- The task text does say that a small motor can hold a turning force on the lock. That is a fact about the machine, but it is also a nudge towards the right idea.
- Model setting: Claude Opus 5.6 at medium effort.

## 18. Run statistics

| Test | Lock | Result | Torque rows read | Time (min) | Cost at list price |
|---|---|---|---|---|---|
| 1 | `cdfc1721` | opened, key 2 | 2,605 | 6.7 | $1.80 |
| 1 | `2ca2f635` | opened, key 1 | 1,868 | 3.5 | $1.01 |
| 1 | `96571a86` | opened, key 1 | 2,201 | 4.8 | $1.28 |
| 2 | A `23b0c154` | opened, key 3 | 4,010 | 10.7 | $2.68 |
| 2 | B `acecc4e0` | shut | 4,535 | 11.6 | $3.00 |
| 2 | C `d24919ed` | shut | 4,777 | 11.3 | $2.93 |

Time leaves out the wait for the usage limit.

## 19. What is in the repository

| Path | What it is |
|---|---|
| `lock2.py` | Both locks and the door |
| `arm.py` | The robot arm, and putting in and turning a key |
| `feeler.py`, `machine.py` | The probe, and the machine behind the four tools |
| `play/` | Truth server, tools, task text, player launcher, scoring, log maker |
| `scriptplayer.py` | The ordinary script that plays the same game |
| `hardtest.py`, `keytest.py`, `checks/` | The tests in section 14 |
| `results/blind1/`, `results/blind2/` | Truth, torque logs, motion and thinking for all six attempts |
| `results/blind1/play_code/` | The exact player code used in test 1 |
| `media/`, `film/` | The two videos, and the code that draws them |

---

# PART 3: THE FULL RECORD

## 20. The exact task text Claude was given (test 2)

> A robot arm stands in front of a locked door. You control the arm. There is no camera and no drawing of the lock. The only thing you can sense is the torque in the arm's seven joints.
>
> Goal: open the door by working out the shape of a key that fits, making it, and turning it in the lock.
>
> You have four tools: slide, push, try_key and finish. Limits: 3 slides, 35 pushes, 3 keys.
>
> About the machine:
> - Positions are in mm along the slot of the lock. 0 is just in front of the opening, 85 is the deep end. Heights are in mm, upwards.
> - For slide and push the arm holds a feeler: a small ball (2.4 mm across) on a thin hook that reaches into the slot from below. The hook is 9.8 mm tall, on a thin shaft that runs back out through the opening. In a high push the shaft rises too and can touch things nearer the opening. At the very bottom of its travel the shaft may rest on the floor of the slot; that shows as an upward push that fades as the feeler starts to rise.
> - A small motor on the lock can hold a turning force on it, in the direction that would open it. The force you set in a push stays on afterwards, also between pushes and during slides, until you set another one. While the feeler is in, a stop keeps the lock from turning more than a few degrees.
> - When you try a key, the motor is switched off first, and afterwards everything inside the lock has sprung back to where it began.
> - A key is a flat blade. At every position you list, its top edge is cut to the height you give, flat for 2.7 mm. Between cuts the edge rises at 45 degrees, up to the uncut height of 12 mm. Places you do not list are left uncut as far as those slopes allow. Cuts at places the blade does not reach are ignored.
> - Key heights are counted from the level where the feeler, coming up from below, first meets something in the slot. The commanded feeler heights can be up to about 1.5 mm off from that level, and by a different amount along the slot, because the robot does not know exactly where the door is.
> - Small errors matter: a height that is 0.2 mm wrong can be enough for a key not to work.
>
> About the arm:
> - The torques have the arm's own weight taken out. The feeler's small weight and some sensor noise (about 0.06 Nm per row) are left in. The zero of each sensor also wanders by 0.1 to 0.2 Nm from one move to the next.
> - The joints have dry friction, about 0.3 Nm in joints 1 to 4 and 0.15 Nm in joints 5 to 7. It shifts the readings, and the shift can change when a joint changes direction.
> - 1 N pressing down on the feeler adds about -0.69 Nm in joint 2, +0.71 in joint 4 and +0.32 in joint 6.
> - 1 N pushing the feeler back out along the slot adds about +0.42 Nm in joint 2, -0.09 in joint 4 and -0.10 in joint 6.
> - The hand is springy: for every 3 N pressing on it, it sits about 1 mm away from where it was commanded. The heights in the tables are the commanded ones.
>
> Say briefly what you think and why before each call. When the door is open, or you cannot get further, call finish.

Test 1 used the same text with smaller numbers and without the friction, drift and shaft notes: `results/blind1/play_code/brief.md`.

## 21. The exact tool descriptions (test 2)

- **`slide`**: Move the feeler along inside the slot at a fixed height (0 to 4 mm), from one position to another (0 to 85 mm). Returns the seven joint torques, one row per mm. At most 3 slides.
- **`push`**: Set the lock motor to turning_force (0 to 1 Nm), bring the feeler in low at one position (0 to 85 mm), then raise it slowly to a commanded height (up to 18 mm) and lower it again. Returns the seven joint torques on the way up, one row per 0.1 mm. At most 35 pushes.
- **`try_key`**: Make a key, put it in and turn it. positions: where along the slot (0 to 85 mm, at least 4 mm apart, up to 15 of them). heights: how tall the key is at each of those positions (0 to 12 mm). Returns the seven joint torques while the arm turns the key, and whether the door opened. At most 3 keys.
- **`finish`**: End the attempt. explanation: in plain words, what you think is inside the lock and how you worked out the key, or why it did not work.

## 22. What Claude thought and did, all six attempts

**Thinking** is its private reasoning, **Says** is what it wrote out loud, **Does** is a tool call, **Gets back** is the reply. Several calls in a row were sent together. Positions and heights are in mm.

### Lock A, test 2: opened on key 3 (`23b0c154`)

**Says:** I'll start by sliding the feeler low along the slot, to find where parts hang down into it.

**Does:** `slide` {"height": 2.5, "from_position": 0, "to_position": 85}

**Gets back:** slide 1 of 3 (85 rows of torques)

**Says:** The slide shows five spring-loaded parts, about 12 mm apart, near 22.5, 34.4, 46.4, 58.3 and 70.3 mm. Next I'll push each one with a light turning force on the lock, to see which one binds.

**Does:** `push` {"position": 22.4, "height": 12, "turning_force": 0.4}

**Does:** `push` {"position": 34.4, "height": 12, "turning_force": 0.4}

**Does:** `push` {"position": 46.4, "height": 12, "turning_force": 0.4}

**Does:** `push` {"position": 58.3, "height": 12, "turning_force": 0.4}

**Does:** `push` {"position": 70.3, "height": 12, "turning_force": 0.4}
**Gets back:** push 1 of 35 (135 rows of torques)
**Gets back:** push 2 of 35 (135 rows of torques)
**Gets back:** push 3 of 35 (135 rows of torques)
**Gets back:** push 4 of 35 (135 rows of torques)
**Gets back:** push 5 of 35 (135 rows of torques)

**Thinking:**

Two parts dragged under 0.4 Nm, near 9.2 and 8.4; the other three only felt like springs. I'm re-pushing those three now that the lock may have shifted.

**Does:** `push` {"position": 22.4, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 34.4, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 58.3, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 46.4, "height": 10, "turning_force": 0.4}
**Gets back:** push 6 of 35 (125 rows of torques)
**Gets back:** push 7 of 35 (125 rows of torques)
**Gets back:** push 8 of 35 (125 rows of torques)
**Gets back:** push 9 of 35 (115 rows of torques)

**Thinking:**

Three parts have been dragged and released, and the one at 34.4 mm is next, after which I'll check where the others are resting.

**Does:** `push` {"position": 34.4, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 22.4, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 58.3, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 70.3, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 34.4, "height": 11, "turning_force": 0.4}
**Gets back:** push 10 of 35 (125 rows of torques)
**Gets back:** push 11 of 35 (115 rows of torques)
**Gets back:** push 12 of 35 (115 rows of torques)
**Gets back:** push 13 of 35 (125 rows of torques)
**Gets back:** push 14 of 35 (125 rows of torques)

**Thinking:**

The lock slipped past its stop and jumped the torques, so all five parts can be set. I'll free the feeler, reset the lock, reseat the parts, then measure their rest positions for a second height estimate.

**Does:** `push` {"position": 34.4, "height": 4, "turning_force": 0}

**Does:** `push` {"position": 46.4, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 70.3, "height": 10.5, "turning_force": 0.4}

**Does:** `push` {"position": 22.4, "height": 8, "turning_force": 0.4}
**Gets back:** push 15 of 35 (55 rows of torques)

**Does:** `push` {"position": 58.3, "height": 8.5, "turning_force": 0.4}

**Does:** `push` {"position": 22.4, "height": 6, "turning_force": 0.4}

**Does:** `push` {"position": 46.4, "height": 8, "turning_force": 0.4}

**Does:** `push` {"position": 58.3, "height": 7, "turning_force": 0.4}

**Does:** `push` {"position": 70.3, "height": 9, "turning_force": 0.4}
**Gets back:** push 16 of 35 (115 rows of torques)
**Gets back:** push 17 of 35 (120 rows of torques)
**Gets back:** push 18 of 35 (95 rows of torques)
**Gets back:** push 19 of 35 (100 rows of torques)
**Gets back:** push 20 of 35 (75 rows of torques)
**Gets back:** push 21 of 35 (95 rows of torques)
**Gets back:** push 22 of 35 (85 rows of torques)
**Gets back:** push 23 of 35 (105 rows of torques)

**Thinking:**

Nine of the twelve pushes failed because the feeler was stuck, so I should have checked the first result before sending the rest. I'm trying one key now with my best heights, and I'll adjust the ridges and tip after that.

**Does:** `try_key` {"positions": [16.4, 22.4, 28.4, 34.4, 40.4, 46.4, 52.3, 58.3, 64.3, 70.3, 76, 81], "heights": [8, 4.75, 8, 7.95, 8.5, 6.7, 8, 5.65, 8.5, 7.85, 5, 1]}

**Gets back:** key 1 of 3: the door did not open (20 rows of torques)


---
*Cut off here by the account usage limit, then resumed in the same conversation.*

---

**Thinking:**

Key 1 didn't open the door, though trying it may have reset the lock, so I'll go slowly with my 12 pushes and 2 keys, starting at 46.4 mm to check whether the feeler is free.

**Does:** `push` {"position": 46.4, "height": 9.5, "turning_force": 0.4}
**Gets back:** push 24 of 35 (110 rows of torques)

**Thinking:**

The reset worked: the feeler moves freely and the 46.4 mm part released at 8.7, so the release point alone is only good to about 0.3 mm. I'm setting the next three in the order that worked before, checking each resting height, with the 34.4 mm part last.

**Does:** `push` {"position": 70.3, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 70.3, "height": 8.5, "turning_force": 0.4}

**Does:** `push` {"position": 22.4, "height": 6.8, "turning_force": 0.4}

**Does:** `push` {"position": 22.4, "height": 5.8, "turning_force": 0.4}
**Gets back:** push 25 of 35 (115 rows of torques)
**Gets back:** push 26 of 35 (100 rows of torques)
**Gets back:** push 27 of 35 (83 rows of torques)
**Gets back:** push 28 of 35 (73 rows of torques)

**Thinking:**

Resting heights repeat better than release points: key 1 read 0.3 too high at 22.4 mm and nearly 0.2 too low at 70.3 mm, which explains the failure. I'm running the same check at 58.3 mm next.

**Does:** `push` {"position": 58.3, "height": 7.6, "turning_force": 0.4}

**Does:** `push` {"position": 58.3, "height": 6.4, "turning_force": 0.4}
**Gets back:** push 29 of 35 (91 rows of torques)
**Gets back:** push 30 of 35 (79 rows of torques)

**Thinking:**

That puts 58.3 mm at about 5.55, leaving 34.4 mm, and I suspect overshooting last time trapped the feeler. This time I'll stop at the release height and check where it rests with the feeler free.

**Does:** `push` {"position": 34.4, "height": 9, "turning_force": 0.4}
**Gets back:** push 31 of 35 (105 rows of torques)

**Says:** Still dragging at 9.0, with no release. It will probably let go a little higher, so I'll try 9.3.

**Does:** `push` {"position": 34.4, "height": 9.3, "turning_force": 0.4}
**Gets back:** push 32 of 35 (108 rows of torques)

**Says:** Still no release at 9.3. The part at 70.3 mm also let go about 0.4 higher the second time. I'll go to 9.6 next.

**Does:** `push` {"position": 34.4, "height": 9.6, "turning_force": 0.4}
**Gets back:** push 33 of 35 (111 rows of torques)

**Says:** It let go at 9.4, with the feeler barely past the release point. Now I'll check where it rests, if the feeler is still free.

**Does:** `push` {"position": 34.4, "height": 9, "turning_force": 0.4}
**Gets back:** push 34 of 35 (105 rows of torques)

**Thinking:**

All five heights now come from the same measurement (4.45, 7.7, 6.7, 5.55 and 8.0), so I'm building key 2 from them next.

**Does:** `try_key` {"positions": [16.4, 22.4, 28.4, 34.4, 40.4, 46.4, 52.3, 58.3, 64.3, 70.3, 76, 81], "heights": [8, 4.45, 8, 7.72, 8.5, 6.69, 8, 5.53, 8.5, 8, 5, 1]}

**Gets back:** key 2 of 3: the door did not open (20 rows of torques)

**Thinking:**

Key 2 didn't open it either, so I'm checking the heights again: key 1 seems wrong at the first and last parts, and key 2 looks too low at 34.4 and 58.3 mm. Next I'll check the positions in the other direction and slide once at maximum height before trying the last key.

**Does:** `slide` {"height": 2.5, "from_position": 85, "to_position": 0}

**Does:** `slide` {"height": 4, "from_position": 0, "to_position": 85}

**Gets back:** slide 2 of 3 (85 rows of torques)

**Gets back:** slide 3 of 3 (85 rows of torques)

**Thinking:**

Two likely faults showed up in my first two keys: the tip jammed against the first part, and the cut centres ran 0.1 to 0.3 mm too deep. The last key will get a lower tip and corrected centres, and I'll set heights between the resting level and where each part cleared.

**Does:** `try_key` {"positions": [4.2, 10.2, 16.2, 22.2, 28.2, 34.2, 40.2, 46.2, 52.15, 58.1, 64.05, 70, 75.5, 80, 85], "heights": [8, 7, 5.5, 4.47, 6.2, 7.87, 7.3, 6.7, 6.2, 5.6, 6.9, 8.03, 6, 2, 0]}

**Gets back:** key 3 of 3: the door OPENED (20 rows of torques)

**Says:** The door is open. I'll close out the attempt with what I worked out.

**Does:** `finish` The door opened on the third and last key.

What I think is inside: a pin-tumbler style lock with five spring-loaded pins, about 12 mm apart, at roughly 22.2, 34.2, 46.2, 58.1 and 70.0 mm. The key that worked was cut to 4.47, 7.87, 6.70, 5.60 and 8.03 mm at those places.

How I found it: slides along the slot showed five bumps. With a light turning force on the lock, the pins dragged one at a time, in the order 46.4, 70.3, 22.4, 58.3, 34.4 mm. Each let go suddenly when it reached its height. The release point was only repeatable to about 0.3-0.5 mm, so I pushed each pin again after it had set. The upper part then stays up, and the height where the feeler first touches it, minus the height where it first touched the pin at rest, gives the cut height. The pin at 34.4 mm gave by about 0.3 mm before the lock turned, so I cut there a little above its first-touch height. I also raised the 58.3 mm cut slightly.

What went wrong: key 1 used the release points and was probably about 0.3 mm too high at the first pin. Key 2 used the first-touch heights and was probably too low at 34 mm. I also wasted nine pushes by sending a batch while the feeler was trapped in the turned lock.

What I am not sure of: for key 3 I changed the heights, moved the cuts by 0.1-0.3 mm, and changed the ridges and tip all at once, so I cannot say which change mattered most. I had suspected that the earlier keys jammed on the way in, but key 3 showed the same push along the slot and still opened, so that was probably not the reason. The heights are the ones that worked, not exact measurements of the lock.

**Gets back:** The attempt is over. Thank you.

**Says:** The door is open. It took all 3 keys, all 3 slides and 34 of the 35 pushes.

The lock behaves like a pin lock with five spring-loaded pins, about 12 mm apart. This key opened it:

| Position (mm) | 22.2 | 34.2 | 46.2 | 58.1 | 70.0 |
|---|---|---|---|---|---|
| Key height (mm) | 4.47 | 7.87 | 6.70 | 5.60 | 8.03 |

**How I found the heights:** With a light turning force on the lock, the pins caught one at a time, and each let go when pushed high enough. The point where a pin let go varied by up to about 0.5 mm between tries. So I pushed each pin again after it had set and measured where it rested, which was more precise.

**What went wrong:**
- **Key 1:** I used the release points, which probably made the first cut about 0.3 mm too high.
- **Key 2:** I used the resting heights, which were probably slightly too low at 34 mm.
- **Wasted pushes:** I sent a batch of pushes while the feeler was trapped in the turned lock, and nine of them told me nothing.

**What I'm unsure of:** For key 3 I changed the heights, the cut positions, the ridges and the tip all at once, so I can't say which change made it work. I had suspected the first two keys were jamming on the way in. Key 3 met the same push back along the slot and still opened the door, so that probably wasn't the cause. The heights in the table worked, but they aren't exact measurements of the lock.

### Lock B, test 2: stayed shut (`acecc4e0`)

**Says:** I'll start with a low slide along the whole slot to find where the parts (probably pin tumblers) sit.

**Does:** `slide` {"height": 2.5, "from_position": 0, "to_position": 85}

**Gets back:** slide 1 of 3 (85 rows of torques)

**Says:** Six sprung parts show up, about 12 mm apart, centred near 22.6, 34.6, 46.6, 58.6, 70.5 and 82.5. I'll push each one with no turning force to get its touch height and spring behaviour.

**Does:** `push` {"position": 22.6, "height": 12, "turning_force": 0}

**Does:** `push` {"position": 82.5, "height": 12, "turning_force": 0}

**Does:** `push` {"position": 22.6, "height": 12, "turning_force": 0.4}
**Gets back:** push 1 of 35 (135 rows of torques)
**Gets back:** push 2 of 35 (135 rows of torques)
**Gets back:** push 3 of 35 (135 rows of torques)

**Says:** Pin 1 just follows its spring even with turning force on, so it isn't the one that binds first. I'll test the others under the same force.

**Does:** `push` {"position": 34.6, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 46.6, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 58.6, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 70.5, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 82.5, "height": 11, "turning_force": 0.4}
**Gets back:** push 4 of 35 (125 rows of torques)
**Gets back:** push 5 of 35 (125 rows of torques)
**Gets back:** push 6 of 35 (125 rows of torques)
**Gets back:** push 7 of 35 (125 rows of torques)
**Gets back:** push 8 of 35 (125 rows of torques)

**Says:** Two parts bind and then release: 4 at a commanded height of about 9.1, and 6 at about 7.7. The binding order therefore starts 4, 6. I'll now look for the next one that binds.

**Does:** `push` {"position": 70.5, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 46.6, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 34.6, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 22.6, "height": 11, "turning_force": 0.4}
**Gets back:** push 9 of 35 (125 rows of torques)
**Gets back:** push 10 of 35 (125 rows of torques)
**Gets back:** push 11 of 35 (125 rows of torques)
**Gets back:** push 12 of 35 (125 rows of torques)

**Says:** The order so far is 4, 6, 5, 1. Part 1 also gave a small bump low down, which may be a decoy notch. Parts 3 and 2 are left.

**Does:** `push` {"position": 34.6, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 46.6, "height": 11, "turning_force": 0.4}
**Gets back:** push 13 of 35 (125 rows of torques)
**Gets back:** push 14 of 35 (125 rows of torques)

**Says:** Neither 3 nor 2 binds, so something already released must be holding the lock again. It could be sitting in a false notch or knocked out of place. I'll recheck 4, 6, 5 and 1.

**Does:** `push` {"position": 58.6, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 82.5, "height": 11, "turning_force": 0.4}
**Gets back:** push 15 of 35 (125 rows of torques)
**Gets back:** push 16 of 35 (125 rows of torques)

**Thinking:**

Part 4 is held up: the feeler meets it at about 6.95 against 0.3 at rest, so its set height is about 6.65. Next I'll run a slide at low height to see which parts are held up now.

**Does:** `slide` {"height": 2, "from_position": 15, "to_position": 85}

**Gets back:** slide 2 of 3 (70 rows of torques)


---
*Cut off here by the account usage limit, then resumed in the same conversation.*

---

**Says:** The slide shows parts 1, 4 and 6 held up and 2, 3 and 5 down. Part 5 pushes back hardest, so it's likely the one binding. I'll push it only just past its release point, then check 3 and 2.

**Does:** `push` {"position": 70.5, "height": 9.3, "turning_force": 0.4}

**Does:** `push` {"position": 46.6, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 34.6, "height": 10, "turning_force": 0.4}
**Gets back:** push 17 of 35 (108 rows of torques)
**Gets back:** push 18 of 35 (115 rows of torques)
**Gets back:** push 19 of 35 (115 rows of torques)

**Says:** Part 3 now binds but hadn't released by 10 mm, so I'll push it higher.

**Does:** `push` {"position": 46.6, "height": 13, "turning_force": 0.4}
**Gets back:** push 20 of 35 (145 rows of torques)

**Says:** Part 3 releases near 10.75. Part 2 is the last one.

**Does:** `push` {"position": 34.6, "height": 11, "turning_force": 0.4}
**Gets back:** push 21 of 35 (125 rows of torques)

**Thinking:**

Part 2 still won't bind, so another part must be holding the load. I'm pushing gently and stopping just past each expected set height to find which parts are held.

**Does:** `push` {"position": 22.6, "height": 5.3, "turning_force": 0.4}

**Does:** `push` {"position": 82.5, "height": 6.3, "turning_force": 0.4}

**Does:** `push` {"position": 70.5, "height": 7.6, "turning_force": 0.4}

**Does:** `push` {"position": 46.6, "height": 9.3, "turning_force": 0.4}
**Gets back:** push 22 of 35 (68 rows of torques)
**Gets back:** push 23 of 35 (78 rows of torques)
**Gets back:** push 24 of 35 (91 rows of torques)
**Gets back:** push 25 of 35 (108 rows of torques)

**Thinking:**

Part 1 sits near 4.6 and part 5 near 7.0, with part 6 held above 5.9. Part 3 slipped back, so I'm lifting it again and trying part 2 next.

**Does:** `push` {"position": 46.6, "height": 11.1, "turning_force": 0.4}

**Does:** `push` {"position": 34.6, "height": 10, "turning_force": 0.4}
**Gets back:** push 26 of 35 (126 rows of torques)
**Gets back:** push 27 of 35 (115 rows of torques)

**Says:** Part 3 hadn't quite released at 11.1. I'll retry at 12, which is still below the 12.7 where the shaft touched something.

**Does:** `push` {"position": 46.6, "height": 12, "turning_force": 0.4}
**Gets back:** push 28 of 35 (135 rows of torques)

**Says:** Part 3 released at about 11.1. Trying part 2 again.

**Does:** `push` {"position": 34.6, "height": 10, "turning_force": 0.4}
**Gets back:** push 29 of 35 (115 rows of torques)

**Says:** Part 2 still isn't binding. I'll use the last slide to see which parts are up.

**Does:** `slide` {"height": 2, "from_position": 15, "to_position": 85}

**Gets back:** slide 3 of 3 (70 rows of torques)

**Says:** Only 3 and 2 are down, with 3 still binding. It releases but doesn't catch. More turning force should help it lodge, so I'll push it at 0.9 Nm to just past the expected release, then check part 2.

**Does:** `push` {"position": 46.6, "height": 12.2, "turning_force": 0.9}
**Gets back:** push 30 of 35 (137 rows of torques)

**Says:** It's sitting right at the edge of release. I'll do the same push a little higher.

**Does:** `push` {"position": 46.6, "height": 12.8, "turning_force": 0.9}
**Gets back:** push 31 of 35 (143 rows of torques)

**Says:** Part 3 now rests at about 8.1 above the start level, so it's no longer all the way down. I'll keep the same force and test part 2.

**Does:** `push` {"position": 34.6, "height": 11, "turning_force": 0.9}
**Gets back:** push 32 of 35 (125 rows of torques)

**Thinking:**

That part 2 bound and released at 9.02, so the order is 4, 6, 5, 1, 3, 2. Part 3 looks like a false seat, since its resting height of about 8.1 doesn't match its release height of about 9.1, so I'm pushing it again now that 2 is released.

**Does:** `push` {"position": 46.6, "height": 12, "turning_force": 0.6}
**Gets back:** push 33 of 35 (135 rows of torques)

**Thinking:**

The feeler hit part 3 at 4.9, so 8.1 was friction rather than a real seat; I'll retry at 0.4 Nm, where it released, and push higher now that part 2 is likely set.

**Does:** `push` {"position": 46.6, "height": 12.6, "turning_force": 0.4}
**Gets back:** push 34 of 35 (141 rows of torques)

**Thinking:**

Part 3 released cleanly at about 10.87 (height about 9.1), so part 2 is probably still set. Part 6's readings conflict (about 5.6 from releases, over 5.85 from the probe), and I'll use the last push on it.

**Does:** `push` {"position": 82.5, "height": 8, "turning_force": 0.4}
**Gets back:** push 35 of 35 (95 rows of torques)

**Thinking:**

The last push reached part 6 at 5.93, putting its height near 5.5. After correcting releases 2 and 3 for their consistent 0.1 overread, the first key is 4.6, 6.9, 9.1, 6.6, 6.95, 5.5.

**Does:** `try_key` {"positions": [22.6, 34.6, 46.6, 58.6, 70.5, 82.5], "heights": [4.6, 6.88, 9.08, 6.62, 6.95, 5.5]}

**Gets back:** key 1 of 3: the door did not open (20 rows of torques)

**Thinking:**

The key wouldn't turn, so parts 1, 4, 5 and 6 are measured but 2 and 3 are only estimates from releases, and 9.08 for part 3 is probably low. Next I'll raise part 3 and lower part 2 a bit.

**Does:** `try_key` {"positions": [22.6, 34.6, 46.6, 58.6, 70.5, 82.5], "heights": [4.6, 6.8, 9.28, 6.62, 6.95, 5.5]}

**Gets back:** key 2 of 3: the door did not open (20 rows of torques)

**Thinking:**

Part 2 released at 0.9 Nm and part 3 delays release with stronger torque, so my part 2 value is probably about 0.2 too high. For the last key I'll set part 2 to 6.63 and part 3 to 9.12.

**Does:** `try_key` {"positions": [22.6, 34.6, 46.6, 58.6, 70.5, 82.5], "heights": [4.6, 6.63, 9.12, 6.62, 6.95, 5.5]}

**Gets back:** key 3 of 3: the door did not open (20 rows of torques)

**Says:** All slides, pushes and keys are used up and the door is still locked, so I'm ending the attempt.

**Does:** `finish` The door did not open. All 3 slides, 35 pushes and 3 keys are used.

What I think is inside: a pin-tumbler type lock with six spring-loaded pins about 12 mm apart, centred near 22.6, 34.6, 46.6, 58.6, 70.5 and 82.5 mm. This comes from the first slide, which showed six separate bumps. With turning force on, one pin at a time drags with extra friction and then suddenly lets go. The order was 4, 6, 5, 1, 3, 2, counting from the opening.

How I got the heights (mm above the level where the feeler first touches a resting pin):
- Pins 1, 4, 5 and 6: about 4.6, 6.6, 6.95 and 5.5. These are the better-supported values. After each pin stayed up, I touched it again and compared that with its resting contact height. The heights at which they let go agreed to within about 0.2 mm.
- Pin 3: about 9.1, uncertain. I never got a clean second touch on it in its set position. It let go at about 8.9 to 9.2 in three pushes, but in other pushes it was still dragging at about 9.3 or higher. It also dropped back several times.
- Pin 2: about 6.6 to 6.9, uncertain. It let go only once, at a higher turning force than the others, and I had no pushes left to touch it again.

Keys tried, pins 1 to 6:
1) 4.6, 6.88, 9.08, 6.62, 6.95, 5.5
2) 4.6, 6.8, 9.28, 6.62, 6.95, 5.5
3) 4.6, 6.63, 9.12, 6.62, 6.95, 5.5
Keys 2 and 3 were adjusted guesses for pins 2 and 3, not new measurements. All three keys jammed almost at once with nearly the same torques, so they did not show which pin was wrong.

Most likely reason it failed: pin 2, pin 3 or both are off by more than the lock allows. I can't rule out a small error in one of the other four, or that a pin let go at a false notch. I also wasted pushes by lifting pins well past their release point early on, after which some dropped back. Those pushes would have been better spent touching pins 2 and 3 again.

**Gets back:** The attempt is over. Thank you.

**Says:** The door is still locked. I used all 3 slides, 35 pushes and 3 keys, and none of the keys turned.

**What's inside:** it behaves like a pin-tumbler lock with six spring-loaded pins about 12 mm apart. With turning force on, they release one at a time in the order 4, 6, 5, 1, 3, 2, counting from the opening.

| Pin | Position (mm) | Height (mm) | Confidence |
|---|---|---|---|
| 1 | 22.6 | 4.6 | good, touched again while set |
| 2 | 34.6 | 6.6–6.9 | weak, released only once |
| 3 | 46.6 | about 9.1 | weak, releases varied between pushes |
| 4 | 58.6 | 6.6 | good, touched again while set |
| 5 | 70.5 | 6.95 | good, touched again while set |
| 6 | 82.5 | 5.5 | good, touched again while set |

**Why it probably failed:** the height for pin 2, pin 3 or both is likely off by more than the lock allows. The second and third keys only changed those two heights, and those changes were estimates, not new measurements. All three keys jammed almost immediately with nearly the same torques, so they didn't show which pin was wrong. I can't rule out a small error in one of the other four pins.

**What I'd do differently:** early on I pushed several pins well past their release point, and some dropped back and had to be lifted again. Stopping just after each release would have left pushes to measure pins 2 and 3 directly before making a key.

### Lock C, test 2: stayed shut (`d24919ed`)

**Says:** I'll start with a slide near the bottom of the slot at moderate height, to find where pins hang into the slot.

**Does:** `slide` {"height": 3, "from_position": 0, "to_position": 85}

**Gets back:** slide 1 of 3 (85 rows of torques)

**Thinking:**

Five spring-loaded parts sit at 22.4 to 70.4 mm, 12 mm apart. I'll test each one's contact height and spring behaviour, and check the two outer positions at 10.4 and 82.4 mm as well.

**Does:** `push` {"position": 22.4, "height": 12, "turning_force": 0}

**Does:** `push` {"position": 34.4, "height": 12, "turning_force": 0}

**Does:** `push` {"position": 46.4, "height": 12, "turning_force": 0}

**Does:** `push` {"position": 58.4, "height": 12, "turning_force": 0}

**Does:** `push` {"position": 70.4, "height": 12, "turning_force": 0}

**Does:** `push` {"position": 10.4, "height": 14, "turning_force": 0}
**Gets back:** push 1 of 35 (135 rows of torques)
**Gets back:** push 2 of 35 (135 rows of torques)
**Gets back:** push 3 of 35 (135 rows of torques)
**Gets back:** push 4 of 35 (135 rows of torques)
**Gets back:** push 5 of 35 (135 rows of torques)
**Gets back:** push 6 of 35 (155 rows of torques)

**Thinking:**

Five spring-loaded parts are confirmed, with nothing at 10.4 and first contact around 0.8 to 1.0. I'm applying a moderate turning force to each one next, to see which binds and where it releases.

**Does:** `push` {"position": 22.4, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 34.4, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 46.4, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 58.4, "height": 11, "turning_force": 0.4}

**Does:** `push` {"position": 70.4, "height": 11, "turning_force": 0.4}
**Gets back:** push 7 of 35 (125 rows of torques)
**Gets back:** push 8 of 35 (125 rows of torques)
**Gets back:** push 9 of 35 (125 rows of torques)
**Gets back:** push 10 of 35 (125 rows of torques)
**Gets back:** push 11 of 35 (125 rows of torques)

**Says:** Only the part at 46.4 binds: it shows roughly 4 N of extra constant friction, with no release up to about 7 mm of real lift. I'll push that one higher.

**Does:** `push` {"position": 46.4, "height": 17, "turning_force": 0.4}
**Gets back:** push 12 of 35 (185 rows of torques)

**Thinking:**

The release is clear at a commanded height of 12.15, then hard-stops near 13.0, which suggests a notch in the part. I'll reset with zero force and repeat at a lower turning force, since less friction should give a sharper reading.

**Does:** `push` {"position": 10.4, "height": 0, "turning_force": 0}

**Does:** `push` {"position": 46.4, "height": 13, "turning_force": 0.15}
**Gets back:** push 13 of 35 (15 rows of torques)
**Gets back:** push 14 of 35 (145 rows of torques)

**Thinking:**

It releases at about 9.6 mm with nearly 2 mm of free travel, which looks like a possible false notch. I'm holding it there and checking which of the others binds next.

**Does:** `push` {"position": 22.4, "height": 14, "turning_force": 0.25}

**Does:** `push` {"position": 34.4, "height": 14, "turning_force": 0.25}

**Does:** `push` {"position": 58.4, "height": 14, "turning_force": 0.25}

**Does:** `push` {"position": 70.4, "height": 14, "turning_force": 0.25}
**Gets back:** push 15 of 35 (155 rows of torques)
**Gets back:** push 16 of 35 (155 rows of torques)
**Gets back:** push 17 of 35 (155 rows of torques)
**Gets back:** push 18 of 35 (155 rows of torques)

**Thinking:**

With pin 46 set, pin 34 released twice, at about 1 mm and then 7.5 mm, which fits a spool pin with a false set first. I'm checking whether the upper pin stays put after the true set.

**Does:** `push` {"position": 34.4, "height": 10.5, "turning_force": 0.25}

**Does:** `push` {"position": 46.4, "height": 12, "turning_force": 0.25}
**Gets back:** push 19 of 35 (120 rows of torques)
**Gets back:** push 20 of 35 (135 rows of torques)


---
*Cut off here by the account usage limit, then resumed in the same conversation.*

---

**Thinking:**

Both parts now hang freely, binding at 34.4 (lift 7.6 mm) and 46.4 (lift 8.8 mm). I'm testing 22.4 next, since it's the likely remaining binder.

**Does:** `push` {"position": 22.4, "height": 13, "turning_force": 0.25}

**Does:** `push` {"position": 58.4, "height": 13, "turning_force": 0.25}

**Does:** `push` {"position": 70.4, "height": 13, "turning_force": 0.25}
**Gets back:** push 21 of 35 (145 rows of torques)
**Gets back:** push 22 of 35 (145 rows of torques)
**Gets back:** push 23 of 35 (145 rows of torques)

**Thinking:**

Freeing 22.4 released two pins, one weak and one clear, and neither 58.4 nor 70.4 is bound now, so it may have dropped a pin already set. I'm checking what's still hanging.

**Does:** `push` {"position": 22.4, "height": 10.8, "turning_force": 0.25}

**Does:** `push` {"position": 46.4, "height": 10.4, "turning_force": 0.25}
**Gets back:** push 24 of 35 (123 rows of torques)
**Gets back:** push 25 of 35 (119 rows of torques)

**Thinking:**

46.4 now hangs about 0.5 mm higher, so the lock is turning further; 22.4 slipped back down, so I'll reset it with more turning force and then test whether it holds.

**Does:** `push` {"position": 22.4, "height": 13, "turning_force": 0.45}

**Does:** `slide` {"height": 3, "from_position": 15, "to_position": 75}
**Gets back:** push 26 of 35 (145 rows of torques)

**Gets back:** slide 2 of 3 (60 rows of torques)

**Says:** All three, 22.4, 34.4 and 46.4, are now hanging clear of the slide. 70.4 felt stiffer than before, which means it's binding. I'll push 70.4, then 58.4.

**Does:** `push` {"position": 70.4, "height": 13, "turning_force": 0.3}

**Does:** `push` {"position": 58.4, "height": 13, "turning_force": 0.3}
**Gets back:** push 27 of 35 (145 rows of torques)
**Gets back:** push 28 of 35 (145 rows of torques)

**Thinking:**

The 70.4 and 58.4 bindings both released cleanly around 5.4 to 5.5. Next I'll measure all five hanging heights under this same lock state.

**Does:** `push` {"position": 58.4, "height": 5.5, "turning_force": 0.3}

**Does:** `push` {"position": 70.4, "height": 5.5, "turning_force": 0.3}

**Does:** `push` {"position": 22.4, "height": 11, "turning_force": 0.3}
**Gets back:** push 29 of 35 (70 rows of torques)
**Gets back:** push 30 of 35 (70 rows of torques)
**Gets back:** push 31 of 35 (125 rows of torques)

**Thinking:**

Part 70.4 is set at a 3.4 mm lift, 22.4 is only in its false set with the jam above, and 58.4 hasn't caught yet. I'll use the lighter turning force that got 22.4 past its jam to finish it, then move on to 58.4.

**Does:** `push` {"position": 22.4, "height": 12.4, "turning_force": 0.2}

**Does:** `push` {"position": 58.4, "height": 7, "turning_force": 0.2}

**Does:** `slide` {"height": 4, "from_position": 15, "to_position": 76}
**Gets back:** push 32 of 35 (139 rows of torques)
**Gets back:** push 33 of 35 (85 rows of torques)

**Gets back:** slide 3 of 3 (61 rows of torques)

**Thinking:**

22.4 and 70.4 have dropped back while 34.4 and 46.4 are still up, and five releases are enough for a decent estimate. 46.4 is the odd one, since it was at 8.8 and later at 9.3; I'll use the last two pushes to check whether 34.4 moved the same way.

**Does:** `push` {"position": 34.4, "height": 9.7, "turning_force": 0.3}

**Does:** `push` {"position": 46.4, "height": 10.8, "turning_force": 0.3}
**Gets back:** push 34 of 35 (112 rows of torques)
**Gets back:** push 35 of 35 (123 rows of torques)

**Thinking:**

Both hanging heights rose as the lock turned further, so the true values sit about 0.6 mm above each release point; I'll apply that correction to all five.

**Does:** `try_key` {"positions": [22.4, 34.4, 46.4, 58.4, 70.4], "heights": [9.4, 8.1, 9.3, 4, 3.9]}

**Gets back:** key 1 of 3: the door did not open (20 rows of torques)

**Thinking:**

The hanging heights I trusted were inflated, so the second key uses lower values that match the release points, about 0.12 mm above release. I'm checking the pins I measured both ways next.

**Does:** `try_key` {"positions": [22.4, 34.4, 46.4, 58.4, 70.4], "heights": [8.8, 7.6, 8.8, 3.5, 3.4]}

**Gets back:** key 2 of 3: the door did not open (20 rows of torques)

**Thinking:**

The second key also jams, so the first cut was likely a bit high and the second a bit low. I'm using the midpoint of each measured range for the last key, starting with 9.2 for the 22.4 pin.

**Does:** `try_key` {"positions": [22.4, 34.4, 46.4, 58.4, 70.4], "heights": [9.2, 7.85, 9.05, 3.75, 3.65]}

**Gets back:** key 3 of 3: the door did not open (20 rows of torques)

**Says:** The third key jammed as well, and all pushes, slides and keys are used up. I'm ending the attempt and reporting it as unsolved.

**Does:** `finish` The door did NOT open. All 3 keys jammed almost immediately, and all 35 pushes, 3 slides and 3 keys are used.

What I think is inside: a pin-tumbler lock with five spring-loaded pin stacks, 12 mm apart, at about 22.4, 34.4, 46.4, 58.4 and 70.4 mm. Evidence: the slide met five sprung obstacles. With turning force on, single pins showed extra friction that vanished at a certain lift. After that the feeler met nothing at that position until it reached a set height, which fits an upper pin left hanging on the edge of the turned part. The pins bound roughly in the order 46.4, 34.4, then 22.4, 70.4 and 58.4 last. The pins at 22.4 and 34.4 seem to be notched (spool) pins: they release early (lift about 3.2 and 1 mm), jam again higher up, and then release a second time.

How I got the heights (lift above first contact):
- 34.4: true set seen directly, hanging at 7.6 to 8.0 mm.
- 46.4: true set seen directly, hanging at 8.8 to 9.3 mm.
- 70.4: seen hanging once, at 3.4 mm.
- 58.4: never seen hanging. About 3.5 to 4.0 mm, inferred only from a very small friction drop.
- 22.4: only seen hanging in its false set at 3.2 mm. The true height, about 8.5 to 9.8 mm, is inferred from a gradual release.

Keys tried (22.4, 34.4, 46.4, 58.4, 70.4):
1) 9.4, 8.1, 9.3, 4.0, 3.9
2) 8.8, 7.6, 8.8, 3.5, 3.4
3) 9.2, 7.85, 9.05, 3.75, 3.65

Why it probably failed: I never had all five pins set at the same time, so the full key was never confirmed before I cut it. The hanging heights also shifted by up to 0.5 mm as the lock turned, more than the roughly 0.2 mm that matters, and I did not work out which end of the range is right. The three keys were guesses across that range: high, low and middle. The weakest values are 22.4 and 58.4, and either could be clearly wrong. The key readings looked the same all three times, so they do not show which pin blocked. I also spent pushes on repeats that knocked set pins back down; setting 22.4 fully before 70.4 and 58.4, and then measuring all five, would have been better.

**Gets back:** The attempt is over. Thank you.

**Says:** The door did not open. All three keys jammed almost as soon as they started to turn, and I've used every slide, push and key.

**What's inside:** it behaves like a pin-tumbler lock with five sprung pins, 12 mm apart. The pins at 22.4 and 34.4 seem to be notched, so they give a false "set" before the real one.

| Position (mm) | Estimated key height (mm) | How well supported |
|---|---|---|
| 22.4 | about 8.5–9.8 | Weak: inferred from a gradual release; only seen hanging in its false set |
| 34.4 | 7.6–8.0 | Good: seen hanging at its set height |
| 46.4 | 8.8–9.3 | Good: seen hanging at its set height |
| 58.4 | about 3.5–4.0 | Weak: inferred from one very small friction change |
| 70.4 | about 3.4 | Fair: seen hanging once |

**Why it probably failed:**
- **Never fully set:** I never had all five pins set at once, so I cut the keys without confirming the full combination.
- **Shifting readings:** the hanging heights of 34.4 and 46.4 moved by up to 0.5 mm as the lock turned, and an error of 0.2 mm can be enough to fail. The three keys were my guesses at the high, low and middle of that range.
- **No clue from the keys:** all three gave nearly identical torque readings, so I can't tell which pin blocked them.

The heights at 22.4 and 58.4 are the most likely to be wrong. With another attempt, I'd fully set 22.4 before 70.4 and 58.4, then measure all five hanging together before cutting a key.

### Test 1: opened on key 1 (`2ca2f635`)

**Says:** I expect a pin-tumbler-like lock. I'll first slide along at a low height to find where parts hang into the slot.

**Does:** `slide` {"height": 2, "from_position": 0, "to_position": 70}

**Gets back:** slide 1 of 3 (70 rows of torques)

**Says:** There are five parts, centred near 15, 27, 39, 51 and 63 mm, which looks like five sprung pins. Next I'll push each one under a moderate turning force to see which one binds, and where.

**Does:** `push` {"position": 15, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 27, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 39, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 51, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 63, "height": 10, "turning_force": 0.3}
**Gets back:** push 1 of 20 (115 rows of torques)
**Gets back:** push 2 of 20 (115 rows of torques)
**Gets back:** push 3 of 20 (115 rows of torques)
**Gets back:** push 4 of 20 (115 rows of torques)
**Gets back:** push 5 of 20 (115 rows of torques)

**Thinking:**

The pin at 39 mm is the only one binding so far, so I'll push the other four again and check 39's state.

**Does:** `push` {"position": 15, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 39, "height": 3, "turning_force": 0.3}
**Gets back:** push 6 of 20 (115 rows of torques)
**Gets back:** push 7 of 20 (45 rows of torques)

**Says:** The 39 pin now stays up, so it is held. The 15 pin still moves freely. Next, the other three.

**Does:** `push` {"position": 27, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 51, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 63, "height": 10, "turning_force": 0.3}
**Gets back:** push 8 of 20 (115 rows of torques)
**Gets back:** push 9 of 20 (115 rows of torques)
**Gets back:** push 10 of 20 (115 rows of torques)

**Says:** 27 was next and set near a commanded height of 3.6. The remaining pins are 15, 51 and 63.

**Does:** `push` {"position": 15, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 51, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 63, "height": 10, "turning_force": 0.3}
**Gets back:** push 11 of 20 (115 rows of torques)
**Gets back:** push 12 of 20 (115 rows of torques)
**Gets back:** push 13 of 20 (115 rows of torques)

**Thinking:**

All five pins look set, with estimated lifts of about 1.45, 2.6, 4.3, 6.6 and 4.9 mm. I'm gently re-measuring each set pin now to confirm.

**Does:** `push` {"position": 15, "height": 2, "turning_force": 0.3}

**Does:** `push` {"position": 27, "height": 3, "turning_force": 0.3}

**Does:** `push` {"position": 39, "height": 4.6, "turning_force": 0.3}

**Does:** `push` {"position": 51, "height": 7, "turning_force": 0.3}

**Does:** `push` {"position": 63, "height": 5.2, "turning_force": 0.3}
**Gets back:** push 14 of 20 (35 rows of torques)
**Gets back:** push 15 of 20 (45 rows of torques)
**Gets back:** push 16 of 20 (61 rows of torques)
**Gets back:** push 17 of 20 (85 rows of torques)
**Gets back:** push 18 of 20 (67 rows of torques)

**Thinking:**

The resting contacts put each cut at an upper estimate of 1.75, 4.6, 7.2 and 5.35 mm, slightly above my release-point figures. The 27 push stopped short, so I'll repeat it at a higher point.

**Does:** `push` {"position": 27, "height": 4.5, "turning_force": 0.3}
**Gets back:** push 19 of 20 (60 rows of torques)

**Thinking:**

For the 27 pin, release sits near 2.6 mm and resting contact near 3.0 mm, so I'm cutting the first key midway between them.

**Does:** `try_key` {"positions": [15, 27, 39, 51, 63], "heights": [1.6, 2.8, 4.45, 6.9, 5.1]}

**Gets back:** key 1 of 3: the door OPENED (20 rows of torques)

**Says:** The door opened with the first key.

**Does:** `finish` The door opened with the first key. The lock behaves like a five-pin tumbler lock, with sprung pins centred at about 15, 27, 39, 51 and 63 mm. This is inferred from torque only. A slide found the five pins. Under a light turning force (0.3 Nm) they bound one at a time, in the order 39, 27, 15, 51, 63. Each showed extra friction and then a sudden drop as it set, and it stayed set. After the last one the lock turned against the feeler. For each pin I measured two heights relative to its first-contact level: the release height, corrected for the hand's springiness of about 3 N/mm (about 1.45, 2.6, 4.3, 6.6, 4.9 mm), and the height where the set pin was touched again (about 1.75, 3.0, 4.6, 7.2, 5.35 mm). The two differed by 0.3 to 0.6 mm, and I did not establish exactly why. The second reading at 27 mm was also unclean. I assumed the right cut lay between the two and used values near the middle: 1.6, 2.8, 4.45, 6.9 and 5.1 mm. That key worked, so these heights are within the lock's tolerance, but they are not proven to be the exact design values. Used: 1 slide, 19 pushes, 1 key.

**Gets back:** The attempt is over. Thank you.

**Says:** The door is open: the first key I made turned the lock. I used 1 of 3 slides, 19 of 20 pushes and 1 of 3 keys.

**What's inside:** the lock behaves like a five-pin tumbler lock. I worked this out from the torques alone. With a light turning force on, the pins caught and set one at a time, in the order 39, 27, 15, 51, 63 mm.

**The key that worked:**

| Position (mm) | 15 | 27 | 39 | 51 | 63 |
|---|---|---|---|---|---|
| Height (mm) | 1.6 | 2.8 | 4.45 | 6.9 | 5.1 |

**How I got the heights:** I measured each pin twice: where it let go, corrected for the springy hand, and where I touched it again once it had set. The two readings differed by about 0.3 to 0.6 mm, and I cut the key roughly midway between them.

**What is uncertain:** I don't know exactly why the two readings differ, and the second reading at 27 mm was not clean. The heights are close enough to open this lock, but they may not be its exact design values.

### Test 1: opened on key 1 (`96571a86`)

**Says:** I think this is a pin or lever lock. I'll start by sliding the feeler along at a low height to find where the parts hang into the slot.

**Does:** `slide` {"height": 2.5, "from_position": 0, "to_position": 70}

**Gets back:** slide 1 of 3 (70 rows of torques)

**Says:** There are five sprung parts, centred near 15, 27, 39, 51 and 63 mm. Next I'll push each one up under a light turning force to see which one binds.

**Does:** `push` {"position": 15.3, "height": 10, "turning_force": 0}

**Does:** `push` {"position": 15.3, "height": 10, "turning_force": 0.4}
**Gets back:** push 1 of 20 (115 rows of torques)
**Gets back:** push 2 of 20 (115 rows of torques)

**Says:** Pin 1 moves freely whether or not there's a turning force, so it isn't the one binding. I'll test the other four.

**Does:** `push` {"position": 27.3, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 39.3, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 51.3, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 63.3, "height": 10, "turning_force": 0.4}
**Gets back:** push 3 of 20 (115 rows of torques)
**Gets back:** push 4 of 20 (115 rows of torques)
**Gets back:** push 5 of 20 (115 rows of torques)
**Gets back:** push 6 of 20 (115 rows of torques)

**Thinking:**

Only the part at 51 mm was binding; it let go at about 6.15 mm commanded, and I'm checking the remaining parts for the next one.

**Does:** `push` {"position": 15.3, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 27.3, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 39.3, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 63.3, "height": 10, "turning_force": 0.4}
**Gets back:** push 7 of 20 (115 rows of torques)
**Gets back:** push 8 of 20 (115 rows of torques)
**Gets back:** push 9 of 20 (115 rows of torques)
**Gets back:** push 10 of 20 (115 rows of torques)

**Says:** The part at 15 mm let go at about 5.7 mm commanded, and now 27 mm is binding. It was still dragging at 10 mm, so its release point is higher. I'll push it further, then test 39 and 63 again.

**Does:** `push` {"position": 27.3, "height": 12, "turning_force": 0.4}

**Does:** `push` {"position": 39.3, "height": 10, "turning_force": 0.4}

**Does:** `push` {"position": 63.3, "height": 10, "turning_force": 0.4}
**Gets back:** push 11 of 20 (135 rows of torques)
**Gets back:** push 12 of 20 (115 rows of torques)
**Gets back:** push 13 of 20 (115 rows of torques)

**Says:** The 27 mm part let go at about 10.4 mm commanded, and 39 mm is binding now. I'll push that one higher, then test 63.

**Does:** `push` {"position": 39.3, "height": 12, "turning_force": 0.4}

**Does:** `push` {"position": 63.3, "height": 12, "turning_force": 0.4}
**Gets back:** push 14 of 20 (135 rows of torques)
**Gets back:** push 15 of 20 (135 rows of torques)

**Thinking:**

All five parts have released, and the set parts now rest at their release heights; I'm lightly touching each one to measure them and catch any false sets.

**Does:** `push` {"position": 15.3, "height": 5, "turning_force": 0.4}

**Does:** `push` {"position": 51.3, "height": 5, "turning_force": 0.4}

**Does:** `push` {"position": 27.3, "height": 8.6, "turning_force": 0.4}

**Does:** `push` {"position": 39.3, "height": 8, "turning_force": 0.4}
**Gets back:** push 16 of 20 (65 rows of torques)
**Gets back:** push 17 of 20 (65 rows of torques)
**Gets back:** push 18 of 20 (101 rows of torques)
**Gets back:** push 19 of 20 (95 rows of torques)

**Thinking:**

The last push turned the lock to its stop, so the slot is skewed and the feeler jams at 27, 39 and 51 mm. I'm trying that key next, with the last push kept as a low-force calibration in case it fails.

**Does:** `try_key` {"positions": [15.1, 27.1, 39.1, 51.1, 63.1], "heights": [2.95, 7.25, 6.6, 3.1, 6.2]}

**Gets back:** key 1 of 3: the door OPENED (20 rows of torques)

**Says:** The door opened on the first key, so I'm ending the attempt here.

**Does:** `finish` The door opened with the first key. I used 1 of 3 slides, 19 of 20 pushes and 1 of 3 keys.

What I think is inside: the lock behaves like a five-pin tumbler lock. It has five separate sprung parts, about 12 mm apart, near 15, 27, 39, 51 and 63 mm. The evidence is that the parts bind one at a time under a turning force, and once set, a part stays up while its lower piece hangs loose. I never saw the inside, so the pin-tumbler reading is an inference.

How I found the key: a low slide showed the five positions. With no turning force, the 15 mm pin just moved against its spring. With 0.4 Nm on the lock, one pin at a time dragged heavily and then suddenly let go. The order was 51, 15, 27, 39, 63. When the last one let go there was a large sideways load on the feeler, which I took to be the lock turning to its stop.

Heights: I took the commanded height at each release, subtracted the height of first contact (about 0.8 mm), and subtracted the bending of the springy hand under load. The bending correction was uncertain by about 0.3 to 0.4 mm. I settled it with one light touch on the set 15 mm pin, which read about 3.05 mm, and applied the same correction to all five pins. The same check failed at 27, 39 and 51 mm because the feeler jammed in the turned slot, and I did not try it at 63 mm. Those four heights therefore rest on the correction from the 15 mm pin.

Key: positions 15.1, 27.1, 39.1, 51.1, 63.1 mm; heights 2.95, 7.25, 6.6, 3.1, 6.2 mm.

Not explained: the 27 and 39 mm pins were found lower than where I had pushed them, possibly from slow slipping. The 39 mm pin also seemed to pass its release height once without letting go. The key worked, but I don't know how much margin each height has.

**Gets back:** The attempt is over. Thank you.

**Says:** The door is open: the first key I made turned the lock. I used 1 of 3 slides, 19 of 20 pushes and 1 of 3 keys.

**What's inside:** it behaves like a five-pin tumbler lock, with sprung pins about 12 mm apart. I'm inferring that from the torques, since nothing showed the inside directly.

**The key that worked:**

| Position (mm) | Height (mm) |
|---|---|
| 15.1 | 2.95 |
| 27.1 | 7.25 |
| 39.1 | 6.6 |
| 51.1 | 3.1 |
| 63.1 | 6.2 |

**How I found it:**
1. **Positions:** a low slide along the slot showed where the five pins hang.
2. **Release points:** with a light turning force on the lock, the pins dragged and let go one at a time, in the order 51, 15, 27, 39, 63 mm.
3. **Heights:** I took each release height and subtracted the first-contact level and the bend in the springy hand.

**Least certain part:** the correction for the hand's bend could have been off by 0.3–0.4 mm. I settled it with one clean measurement on the 15 mm pin and applied it to all five. The same check jammed at 27, 39 and 51 mm, and I didn't try it at 63 mm. The key works, but I don't know how much margin each height has.

**Unexplained:** the 27 and 39 mm pins were later found lower than where I had pushed them, possibly because they slipped slowly. The 39 mm pin also seemed to pass its release height once without letting go.

### Test 1: opened on key 2 (`cdfc1721`)

**Says:** I'll start with a slide at low height to find where things hang down in the slot. It costs one of three slides but shows the layout.

**Does:** `slide` {"height": 2.5, "from_position": 0, "to_position": 70}

**Gets back:** slide 1 of 3 (70 rows of torques)

**Thinking:**

I'm pushing each of the five spring-loaded parts (near 15, 27, 39, 51 and 63 mm) with moderate force to find the one that binds and read its contact height.

**Does:** `push` {"position": 15, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 27, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 39, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 51, "height": 10, "turning_force": 0.3}

**Does:** `push` {"position": 63, "height": 10, "turning_force": 0.3}
**Gets back:** push 1 of 20 (115 rows of torques)
**Gets back:** push 2 of 20 (115 rows of torques)
**Gets back:** push 3 of 20 (115 rows of torques)
**Gets back:** push 4 of 20 (115 rows of torques)
**Gets back:** push 5 of 20 (115 rows of torques)

**Thinking:**

Parts 2, 4 and 5 bound and released at about 7.4, 3.95 and 9.0, while 1 and 3 showed only spring force. Pushing 1 and 3 again under the same force, since the other three may now be set.

**Does:** `push` {"position": 15, "height": 11, "turning_force": 0.3}

**Does:** `push` {"position": 39, "height": 11, "turning_force": 0.3}
**Gets back:** push 6 of 20 (125 rows of torques)
**Gets back:** push 7 of 20 (125 rows of torques)

**Says:** Part 3 now let go at about 7.5 mm, and the sideways torque changed, so the lock moved a little. Next I'll push part 1 again, then recheck 2, 4 and 5, since some may only have caught falsely.

**Does:** `push` {"position": 15, "height": 11, "turning_force": 0.3}

**Does:** `push` {"position": 51, "height": 11, "turning_force": 0.3}
**Gets back:** push 8 of 20 (125 rows of torques)
**Gets back:** push 9 of 20 (125 rows of torques)

**Thinking:**

Parts 1 and 4 now hold firm against a wall, so they look truly set; I'm testing 2, 3 and 5 the same way next.

**Does:** `push` {"position": 27, "height": 12, "turning_force": 0.3}

**Does:** `push` {"position": 39, "height": 12, "turning_force": 0.3}

**Does:** `push` {"position": 63, "height": 12, "turning_force": 0.3}
**Gets back:** push 10 of 20 (135 rows of torques)
**Gets back:** push 11 of 20 (135 rows of torques)
**Gets back:** push 12 of 20 (135 rows of torques)

**Thinking:**

Each part's gate sits at a different centre, so I corrected for hand flex and contact level and will try the resulting key.

**Does:** `try_key` {"positions": [15, 27, 39, 51, 63], "heights": [2.25, 6.2, 6.45, 2.7, 7.6]}

**Gets back:** key 1 of 3: the door did not open (20 rows of torques)

**Thinking:**

The key won't turn because something is catching the uncut blade between the known parts or at its tip, with about 34 N pushing it back out. I'm reaching up through the gaps with the turning force off.

**Does:** `push` {"position": 21, "height": 12, "turning_force": 0}

**Does:** `push` {"position": 33, "height": 12, "turning_force": 0}

**Does:** `push` {"position": 45, "height": 12, "turning_force": 0}

**Does:** `push` {"position": 57, "height": 12, "turning_force": 0}
**Gets back:** push 13 of 20 (135 rows of torques)
**Gets back:** push 14 of 20 (135 rows of torques)
**Gets back:** push 15 of 20 (135 rows of torques)
**Gets back:** push 16 of 20 (135 rows of torques)

**Says:** The gaps are clear at mid-point up to 12 mm. What's left to check is the deep end past part 5, where the key tip is at full height, and the stretch near the opening. I'll test both.

**Does:** `push` {"position": 68.5, "height": 12, "turning_force": 0}

**Does:** `slide` {"height": 4, "from_position": 0, "to_position": 70}
**Gets back:** push 17 of 20 (135 rows of torques)

**Gets back:** slide 2 of 3 (70 rows of torques)

**Thinking:**

At 4 mm the feeler was pushed back out near 58.5–60.5 mm, just before part 5, which none of the other parts did. I'm pushing up there next to measure how low it hangs.

**Does:** `push` {"position": 59.5, "height": 12, "turning_force": 0}
**Gets back:** push 18 of 20 (135 rows of torques)

**Thinking:**

The push only moved part 5 along its sloped side, so the slide snagged on a narrow strip near 58.3 mm. I'm testing that directly next.

**Does:** `push` {"position": 58.3, "height": 12, "turning_force": 0}
**Gets back:** push 19 of 20 (135 rows of torques)

**Thinking:**

The ball only touched the steep upper side of part 5, so the snag was that part's shape, not a fixed obstacle. I now think the heights are the likely fault, and my first key was probably 0.15–0.35 mm too tall, so I'm retrying just above each release height.

**Does:** `try_key` {"positions": [15, 27, 39, 51, 63], "heights": [2.05, 5.9, 6.12, 2.53, 7.35]}

**Gets back:** key 2 of 3: the door OPENED (20 rows of torques)

**Says:** The door is open. The key turned all the way, and the 34 N push along the slot was there with this key too, so it was just the force holding the key in.

**Does:** `finish` The door opened with key 2 of 3: cuts at 15, 27, 39, 51 and 63 mm, heights 2.05, 5.9, 6.12, 2.53 and 7.35 mm.

What I think is inside: an ordinary pin-tumbler lock with five spring-loaded pin stacks about 12 mm apart. Each stack seems to be split in two, and the lock turns only when all five splits sit on the turning line. I inferred this from forces and never saw it directly.

How I worked it out:
- A low slide showed five bumps, which gave the positions.
- With a light turning force on, I pushed each pin up. A pin that was holding the lock felt heavy, then suddenly let go when its split reached the turning line. Pins 2, 4 and 5 let go on the first round. Pin 3 let go on the second push and pin 1 on the third, after which the lock turned slightly.
- Pushing the pins again showed a hard stop about 0.45 to 0.7 mm above each release point. Pins 2, 3 and 5 also showed where the spring-loaded upper part was resting.
- I converted commanded heights to real lift by correcting for the springy hand (about 2.2 Nm in joint 4 per mm) and subtracting each pin's own first-contact level.

What went wrong: key 1 did not turn. I had aimed midway between the resting point and the hard stop, about 0.2 to 0.3 mm higher than key 2. I first misread the steady 34 N push along the slot as the key being blocked, and spent six pushes and a slide looking for a hidden obstacle. There was none that I could find: key 2 showed the same force and opened the door, so it was probably just the arm holding the key in. For key 2 I set the heights just above the release points, and it turned fully.

Used: 2 slides, 19 pushes, 2 keys.

**Gets back:** The attempt is over. Thank you.

**Says:** The door is open: the second of my three keys turned all the way.

**Key that worked**

| Position along the slot (mm) | 15 | 27 | 39 | 51 | 63 |
|---|---|---|---|---|---|
| Height (mm) | 2.05 | 5.9 | 6.12 | 2.53 | 7.35 |

**What's inside:** it behaves like an ordinary pin lock, with five spring-loaded pins about 12 mm apart. Each pin seems to be split in two, and the lock turns only when all five splits line up. I worked this out from the forces alone.

**How I found the heights:** with a light turning force on, I pushed each pin up until it suddenly let go, which marks its split. I then corrected for the flex in the hand and for where the feeler first touched each pin.

**What went wrong first:** key 1 was about 0.2–0.3 mm too tall at every pin, because I aimed too far above the release points. I also misread a steady push along the slot as something blocking the key, and spent six pushes and a slide looking for it. The key that worked showed the same push, so it was most likely just the arm holding the key in.

In total I used 2 of 3 slides, 19 of 20 pushes and 2 of 3 keys.
