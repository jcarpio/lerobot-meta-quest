# Confirmed observations from Jose's pasted Terminal output

Dates: 2026-12-11 and 2026-12-12, Europe/Madrid. These are curated excerpts, not a complete raw transcript. No video, current trace or independent physical-angle measurement was recorded here. Numeric degrees below use 360/4096 per encoder tick.

## Serial discovery and setup

Observed port: /dev/cu.wchusbserial5C940866861.
Motor mapping: 1 shoulder_pan, 2 shoulder_lift, 3 elbow_flex, 4 wrist_flex, 5 wrist_roll, 6 gripper.
All six answered ping with model=777 after assembly.

## Small bench movements

| Test | Initial | Requested outbound | Read outbound | Requested return | Read return |
|---|---:|---:|---:|---:|---:|
| Gripper, first small test | 2282 | 2342 | 2327 | 2282 | 2293 |
| Base, first small test | 1952 | 2012 | 2002 | 1952 | 1958 |
| Base, approximately 15 degrees | 1956 | 2126 | 2116 | 1956 | 1963 |
| Shoulder incident | 2049 | 1992 | 820 | 2049 | 825 |
| Protected shoulder, 10% effort | 2035 | 2024 | 2035 | not executed | not executed |
| Base, 10% effort, one-degree trial | 2014 | 2025 | 2016 | not executed | not executed |
| Base, 20% effort, one-degree trial | 2016 | 2027 | 2018 | not executed | not executed |
| Base, 10% effort, three-degree trial | 2018 | 2052 | 2042 | 2018 | 2024 |

The gripper/base initial small movements were visually confirmed smooth. The initial unprotected approach is superseded and is not supplied as a reusable motion script.

## Shoulder inspection after power cycling

Torque_Enable=0, Operating_Mode=0, Present_Position=2034, Goal_Position=0,
Homing_Offset=-1379, Min_Position_Limit=841, Max_Position_Limit=3218, Phase=12.
An explicit ID-2 turn-count reset later read position 2035 both before and after,
with the other sampled values unchanged. A one-second hold at effort=100/1000
and Goal_Velocity=30 reported maximum deviation=0 ticks. A following target of
2024 remained at 2035 and aborted. The incident cause remains unconfirmed.

## Virtual preview

The Quest entered immersive AR. Both grips engaged the SO-101 IK. The monitor
printed five named targets, flagged a shoulder_pan step over 15 degrees, and
printed XR INPUT STALE after the session ended. Fresh video/WebSocket
connections alone were not treated as proof of tracking.

## Base-bridge dry runs

Observed: explicit ARM BASE permission, named relative requests, disarming when
the right grip was released, disarming when only the left grip was released,
no rearming on regrip without a fresh ARM BASE, 15-second trial timeout,
controller-reset disarm after a double press, and controller-pose-jump disarm.
A real armed data-staleness-only test was not isolated from release/reset/pose
jumps. Timeout handling also has offline coverage; do not mark the missing
live stale-only test as completed.

Initial rejections were explained by diagnostics such as:

```text
STATUS: age=0.002s valid=False held=False release_seen=False permitted=False
INPUT DETAIL: frames=[], mode=<ControlMode.TELEOP: 'teleop'>, deadman=False, finite_pose=False
```

A usable state later read valid=True, held=False, release_seen=True,
frames=['right']. Some typed/pasted STATUS text fell through to command help;
typing commands manually worked. Its exact input-character cause was not proven.

## First hardware engagement, no measurable displacement

```text
BASE ENGAGED at 2024; commanded span +/-34 ticks
BASE ONLY: goal=2024, actual=2024
BASE ONLY: goal=2030, actual=2024
DISARMED: 15-second trial complete. Type ARM BASE again after releasing both grips.
Base torque OFF
```

Goals in this run were too small relative to the observed residual tracking
error to establish movement. This run proved engagement and timeout cleanup,
not physical following.

## First visually confirmed Quest-driven physical movement

```text
BASE ENGAGED at 2024; commanded span +/-34 ticks
BASE ONLY: goal=2031, actual=2025
BASE ONLY: goal=2033, actual=2027
BASE ONLY: goal=2040, actual=2029
BASE ONLY: goal=2041, actual=2032
BASE ONLY: goal=2046, actual=2036
BASE ONLY: goal=2049, actual=2040
BASE ONLY: goal=2052, actual=2042
BASE ONLY: goal=2055, actual=2046
DISARMED: relative request exceeds +/-3-degree trial envelope. Type ARM BASE again after releasing both grips.
Base torque OFF
```

Reported encoder displacement: 22 ticks, approximately 1.93 degrees. The last
displayed goal was 31 ticks above initial, approximately 2.72 degrees. A later
relative request beyond the command envelope caused disarming. Final settling
position after torque-off was not recorded. Jose explicitly confirmed seeing
the movement and answered yes when asked whether it was small and smooth.
No physical movement of other joints was commanded by this bridge.
