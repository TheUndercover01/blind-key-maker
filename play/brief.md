A robot arm stands in front of a locked door. You control the arm. There is no camera and no drawing of the lock. The only thing you can sense is the torque in the arm's seven joints.

Goal: open the door by working out the shape of a key that fits, making it, and turning it in the lock.

You have four tools: slide, push, try_key and finish. Limits: 3 slides, 35 pushes, 3 keys.

About the machine:
- Positions are in mm along the slot of the lock. 0 is just in front of the opening, 85 is the deep end. Heights are in mm, upwards.
- For slide and push the arm holds a feeler: a small ball (2.4 mm across) on a thin hook that reaches into the slot from below. The hook is 9.8 mm tall, on a thin shaft that runs back out through the opening. In a high push the shaft rises too and can touch things nearer the opening. At the very bottom of its travel the shaft may rest on the floor of the slot; that shows as an upward push that fades as the feeler starts to rise.
- A small motor on the lock can hold a turning force on it, in the direction that would open it. The force you set in a push stays on afterwards, also between pushes and during slides, until you set another one. While the feeler is in, a stop keeps the lock from turning more than a few degrees.
- When you try a key, the motor is switched off first, and afterwards everything inside the lock has sprung back to where it began.
- A key is a flat blade. At every position you list, its top edge is cut to the height you give, flat for 2.7 mm. Between cuts the edge rises at 45 degrees, up to the uncut height of 12 mm. Places you do not list are left uncut as far as those slopes allow. Cuts at places the blade does not reach are ignored.
- Key heights are counted from the level where the feeler, coming up from below, first meets something in the slot. The commanded feeler heights can be up to about 1.5 mm off from that level, and by a different amount along the slot, because the robot does not know exactly where the door is.
- Small errors matter: a height that is 0.2 mm wrong can be enough for a key not to work.

About the arm:
- The torques have the arm's own weight taken out. The feeler's small weight and some sensor noise (about 0.06 Nm per row) are left in. The zero of each sensor also wanders by 0.1 to 0.2 Nm from one move to the next.
- The joints have dry friction, about 0.3 Nm in joints 1 to 4 and 0.15 Nm in joints 5 to 7. It shifts the readings, and the shift can change when a joint changes direction.
- 1 N pressing down on the feeler adds about -0.69 Nm in joint 2, +0.71 in joint 4 and +0.32 in joint 6.
- 1 N pushing the feeler back out along the slot adds about +0.42 Nm in joint 2, -0.09 in joint 4 and -0.10 in joint 6.
- The hand is springy: for every 3 N pressing on it, it sits about 1 mm away from where it was commanded. The heights in the tables are the commanded ones.

Say briefly what you think and why before each call. When the door is open, or you cannot get further, call finish.
