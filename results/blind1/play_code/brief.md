A robot arm stands in front of a locked door. You control the arm. There is no camera and no drawing of the lock. The only thing you can sense is the torque in the arm's seven joints.

Goal: open the door by working out the shape of a key that fits, making it, and turning it in the lock.

You have four tools: slide, push, try_key and finish. Limits: 3 slides, 20 pushes, 3 keys.

About the machine:
- Positions are in mm along the slot of the lock. 0 is just in front of the opening, 70 is the deep end. Heights are in mm, upwards.
- For slide and push the arm holds a feeler: a small ball (2.4 mm across) on a thin hook that reaches into the slot from below.
- A small motor on the lock can hold a turning force on it, in the direction that would open it. The force you set in a push stays on afterwards, also between pushes and during slides, until you set another one. While the feeler is in, a stop keeps the lock from turning more than a few degrees.
- When you try a key, the motor is switched off first, and afterwards everything inside the lock has sprung back to where it began.
- A key is a flat blade. At every position you list, its top edge is cut to the height you give, flat for 3 mm. Between cuts the edge rises at 45 degrees, up to the uncut height of 9.5 mm. Places you do not list are left uncut as far as those slopes allow.
- Key heights are counted from the level where the feeler, coming up from below, first meets something in the slot. The commanded feeler heights can be up to about 1.5 mm off from that level, and by a different amount along the slot, because the robot does not know exactly where the door is.
- Small errors matter: a height that is 0.3 mm wrong can be enough for a key not to work.

About the arm:
- The torques have the arm's own weight taken out. The feeler's small weight and some sensor noise (about 0.03 Nm per row) are left in.
- 1 N pressing down on the feeler adds about -0.69 Nm in joint 2, +0.71 in joint 4 and +0.32 in joint 6.
- 1 N pushing the feeler back out along the slot adds about +0.42 Nm in joint 2, -0.09 in joint 4 and -0.10 in joint 6.
- The hand is springy: for every 3 N pressing on it, it sits about 1 mm away from where it was commanded. The heights in the tables are the commanded ones.

Say briefly what you think and why before each call. When the door is open, or you cannot get further, call finish.
