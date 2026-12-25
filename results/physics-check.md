# Blind Key-Maker: physics check (25 Dec 2026)

Verdict: SHRINK. The lock physics works. The claim that Claude beats a script does not: a short script opened 20 of 20 fresh locks.
**Added later on 25 Dec:** the script results in section 3 had the pin positions given to it. Finding the pins itself, it opened 17 of 20 (3 misses counted 4 pins). In the key tests a motor turned the plug and the key only set the pin heights, so a key turning the lock is untested.

Pure MuJoCo 4.2.0 on CPU, no model tokens. Lock is 3x real size, 5 pins, random pin lengths, clearances and springs.

## 1. Does the right key turn and the wrong key jam? Yes
| Key | Opened |
|---|---|
| Correct, 1 Nm | 20 of 20, needs under 0.35 Nm |
| One tooth 1 mm wrong, 1 Nm | 0 of 120 (max 3.2 degrees) |
| One tooth 1 mm wrong, 10 Nm | 0 of 120 (max 3.2 degrees) |
| All five teeth randomly off by up to 0.2 mm | 20 of 20 |
| up to 0.3 mm | 11 of 20 |
| up to 0.4 mm | 1 of 20 |
| up to 0.5 mm | 0 of 20 |
Same outcome with the timestep halved or doubled (true 16 of 16, wrong 0 of 32) and friction 0.05 or 0.4 (true 20 of 20, wrong 0 of 40).
1 mm here is 0.33 mm on a real lock. Peak insertion force 10 to 14 N (6 locks).

## 2. Is the binding signal real? Yes, in the plug angle
Lifting the binding pin to its shear height turns the plug about 0.5 degrees, then the next-tightest pin binds. No code sets a pin or adds a click; it comes from the contact shapes and different clearances.
- Read it from the plug angle. At the constant tension used here, wrist torque carries no tick.
- Needs about 0.2 Nm of tension. At 0.1 Nm one traced lock lost its set pins.
- With angle noise of 0.02 degrees the script found all pins on 10 of 10 locks. At 0.1 degrees, 3 of 5.
- My first lock design failed: only 1 or 2 of 5 pins ever ticked. I sharpened the driver pin edges (0.35 to 0.10 mm) and widened the clearances (0.08-0.32 to 0.10-0.70 mm). That is a sloppy lock by real standards. lock_v1.py is the failed one.

## 3. Script against model
Script: hold tension, lift each pin in turn, note the height when the plug ticks, repeat until all five have ticked. One constant offset (0.34 mm), set on locks 0-9.
| Test | Result |
|---|---|
| Fresh locks 10-29, decode, cut key, turn | 20 of 20 open, 6 to 14 lifts |
| With one spool pin, locks 30-39 | 8 of 10 open |
| One pass, no repeats | 0 of 6 decoded |
| Count pins by sliding the probe along | 3 of 4 right, spacing within about 1 mm; the miss split one bump in two |
A model can tie this, not beat it. A tight lift budget does not help much, since the script needs 6 to 14 and any method needs at least 5.

## 4. Design problems
- One arm can't hold tension and lift pins at once. Use a small motor on the plug and say so, or two arms.
- Finding all the pins opens the lock before any key is made. I added a stop at 5.7 degrees during probing. The video has to explain it.
- Use random springs. With identical springs and drivers, resting force would give away pin length (calculated, not run).
- A Panda with default gains moves 0.6 mm under a 4.5 N load, so read measured height, not commanded height.

## 5. Not tested
The arm holding the probe or key, lining the key up with the slot, the door, rendering, and any model. Pins ran on sliding joints, and the key on a rail inside the plug.

## 6. Smoke test, if Ayush says go
3 locks x Opus 5.6 and Sonnet 5.6 = 6 attempts, plus the script on the same locks. About $5 at B09 rates, allow $4 to $12, stop at $15. B09 cost at least $1.22 an attempt on Opus 5.6 and $0.50 on Sonnet 5.6; lock attempts could be longer.
Before it: build the arm version and show the correct key goes in on 10 of 10 tries. If it can't, stop.
Log per attempt: full joint and pin states at 100 Hz, every probe reading, every key XML in order, transcript, and the lock's hash posted first.

Panda model: google-deepmind/mujoco_menagerie at 0b8773ab17a2472e819ac366cd9f73d4df352435.
