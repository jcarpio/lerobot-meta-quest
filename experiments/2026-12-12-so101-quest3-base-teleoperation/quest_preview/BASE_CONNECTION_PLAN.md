# Base-only Quest connection: design and acceptance criteria

Date: 2026-12-12. State: design only. No hardware connection has been implemented or authorized to auto-start by this document.

## Existing evidence

The physical base (shoulder_pan, ID 1) completed separate approximately 5-degree and 15-degree out-and-back commands. The physical shoulder (ID 2) struck backward on an earlier command and has not passed the later protected one-degree following test. A turn-counter reset and a reduced-effort hold succeeded, but neither proves the initial fault is fixed.

The Quest-to-Python preview and named virtual targets work. The packaged monitor flagged a target step and loss of XR messages. It intentionally never connects to serial hardware.

## Scope for a future implementation

Only shoulder_pan, ID 1, may receive goals. No goals or torque activation for IDs 2–6. Never call the full-arm robot.connect() or configure() implicitly: those may change all joints. The known port is /dev/cu.wchusbserial5C940866861, but it must be confirmed again.

Use a separate, explicit hardware program with simulation as its default and deliberate arming. Connection, reconnection, receipt of a first sample and tracker reset must not arm it. A preview message that looks valid is not authorization to move.

## Mapping and motion constraints

Associate the base by name. At a deliberate arming event, capture the physical base position and the current virtual shoulder_pan angle. Derive future physical targets from small relative virtual changes, not from the virtual absolute angle. Verify the physical sign in a separate restricted test before headset control. No guessed correspondence of URDF zero, calibrated zero or encoder ticks.

A proposed first envelope is no more than plus/minus 5 physical degrees from the captured position, intersected with verified motor limits and a margin. This is an initial design limit, not a tested setting. Reject inputs outside that envelope; avoid silently reinterpreting a rejected pose.

Use both a verified servo speed setting and a time-based host slew-rate bound; step size alone is insufficient. Verify the effort limit and units on the base itself. The shoulder's temporary effort/speed values are not automatically appropriate for ID 1. Read all settings back before arming. Do not remove calibrated limits or reuse unprotected trial commands.

## Input and stop behavior

Require explicitly verified controller engagement and tracking validity. Releasing either required control, stale input, disconnect, pose reset, out-of-bounds target, non-finite value, feedback mismatch or read/write error must disarm and prevent automatic reactivation. Continued XR messages alone are not proof of valid tracking. Investigate upstream pose-reset events instead of relying on the present preview observer to catch all of them.

Feedback must be monitored at the actual control rate, with explicit timeout and deviation limits. A software stop is not instantaneous or a substitute for an accessible physical power cut. For base-only stop, turn off torque on ID 1 while leaving other joints untouched. Mechanical stability and cable clearance must be checked before activation; securing the base is distinct from supporting elevated links.

## Required validation before hardware use

1. Offline tests of named mapping, deliberate arming, relative capture, physical bounds, time-based rate limits, stale tracking, release, reset, reconnect, failed reads/writes and cleanup.
2. A serial-output substitute that proves IDs 2–6 receive no writes and invalid inputs produce no position writes.
3. Preview-only exercise using real Quest input, including release and disconnect.
4. A separate limited physical base check with effort/speed settings verified and cutoff available, without the headset obscuring the robot.
5. Only after those pass, a deliberately armed single-axis Quest trial; no full-arm forwarding.

Do not treat these criteria as already implemented. Future work must update both README formats, preserve the original cube demo and record actual checks. The technical map and parent README updates are proposed and have not yet been applied on the Mac.
