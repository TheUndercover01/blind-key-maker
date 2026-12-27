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
- With 10 depths on each of 5 pins, the lock rules allow {{K5}} different keys. With 6 pins, {{K6}}. Claude gets 3 tries, and is not told that the depths come in steps.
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
