SO-101 Quest base-only trial
============================

Date: 2026-12-12. Machine: Jose's MacBook Pro.
Status: restricted physical base following from Quest input confirmed on 2026-12-12 after the owner-lifetime correction. Current scope and verified versus pending checks are summarized in the parent README.md and EXPERIMENT_REPORT.md. Earlier dated notes below preserve the implementation history.

Purpose, origin and location
============================

This separate launcher prepares a deliberately armed single-axis Quest trial for shoulder_pan (ID 1). The shoulder, elbow, wrist and gripper are excluded from hardware output. Original cube-demo files and the existing quest-preview extension are retained.

Upstream: https://github.com/qrafty-ai/teleop_xr (teleop-xr 1.3.5).
Model: https://github.com/TheRobotStudio/SO-ARM100 (Simulation/SO101/so101_new_calib.urdf).
Physical API: https://github.com/huggingface/lerobot (0.7.1) and https://github.com/pollen-robotics/rustypot (1.16.0).
IK dependencies: https://github.com/chungmin99/pyroki and https://github.com/chungmin99/ballpark.
This launcher is a local extension, not a fork or a certified safety controller.

Existing Mac parent: /Users/jose/Downloads/so101-cube-v2.
New extension root: /Users/jose/Downloads/so101-cube-v2/quest-base.
Launcher: so101_quest_base.py. Offline tests: test_guard.py.
The parent must retain so101_cube.py and so101_cube.js. Both README formats in this extension describe the same revision. Preserve all original project documentation.

The technical map /Users/jose/Documents/ChatGPT/ENTORNO_TECNICO.md was reviewed earlier. This extension reuses the already verified demo folder and uv-managed Python 3.12. The map and parent README have not been edited on the Mac by the assistant.

Installation and dry-run start
==============================

Extract the quest-base directory from SO101_Quest_Base_Trial.zip into the existing parent folder. This adds a sibling to quest-preview, without overwriting it or the original scene. Inspect existing files before extracting future revisions.

Keep the arm's 12 V supply disconnected for the initial dry run. Stop any previous server with Ctrl+C and wait for the shell prompt to free port 4443.

Run on Jose's MacBook:

uv run --no-project --managed-python --python 3.12 \
  --with 'teleop-xr[ik]==1.3.5' \
  --with 'pyroki @ git+https://github.com/chungmin99/pyroki.git' \
  --with 'ballpark @ git+https://github.com/chungmin99/ballpark.git' \
  python /Users/jose/Downloads/so101-cube-v2/quest-base/so101_quest_base.py

Expected startup includes DRY RUN: NO SERIAL CONNECTION. Open the network HTTPS URL printed by the server in Quest Browser and enter the immersive session with both grips released. With fresh controller poses arriving and both grips released, type ARM BASE followed by Enter in the Mac terminal. Then deliberately hold both side grips and move the right controller gently. A dry-run message reports a relative encoder-tick request only; it is not sent to hardware.

The permitted virtual base change is about +/-60 degrees at scale 0.05, corresponding to at most +/-34 physical ticks (about +/-3 degrees). Move slowly: a single virtual base-angle step over 15 degrees disarms the trial. A relative request outside the permitted envelope is rejected, not clamped.

Release either grip to disarm. Regripping does not automatically rearm: release controls and type ARM BASE again. Each active trial lasts at most 15 seconds. The permission expires after 30 seconds if not used. STOP followed by Enter disarms; Ctrl+C exits. A controller reset also disarms.

Implementation and limits
=========================

The launcher temporarily observes Teleop.subscribe and IKController.step/reset in this process only. It delegates engagement detection to the installed controller's _check_deadman() rather than guessing gamepad indexes. It uses the right-controller pose returned by _get_device_poses(). The source and runtime must be validated on the actual Quest: pose presence and fresh packets cannot guarantee that the headset's tracking is truly valid.

The physical reference, if hardware mode is later enabled, is captured from the encoder on engagement. The virtual reference is captured from shoulder_pan by name, not solver-list order. Mapping is relative with a fixed factor of 0.05. Physical direction remains to be checked visually in a restricted trial; virtual zeros are never sent as absolute motor goals.

The application revokes permission for missing/invalid poses, gaps over 0.30 seconds in XR data or IK targets, a right-controller translation jump over 10 cm or rotation jump over 45 degrees between callbacks while permitted, a virtual base target step over 15 degrees, reset, grip release, out-of-envelope requests, worker errors or trial timeout. No reconnection is an arming command. This is host-side detection, not a hardware safety circuit; fast reconnects or tracking failures that leave plausible poses may escape detection.

The IK solver and other software can block or delay execution. The serial worker uses a single bus owner; communication latency and operating-system scheduling affect stopping time. Only the physical cutoff can remove power independently. Do not rely on this prototype for operation where unexpected motion could hurt someone.

Hardware mode: implemented prototype, NOT yet approved by testing
=================================================================

The --hardware flag is the only path that imports LeRobot and opens the serial bus. It is intentionally absent from the initial command above. Merely adding the flag still does not arm movement; a fresh released-control state and ARM BASE are required. Do not use the flag before completing the dry-run acceptance checks and reviewing the actual hardware state with the assistant.

Hardware startup requires exactly LeRobot 0.7.1 and rustypot 1.16.0, all six torques read as off, and the base in mode 0 with Torque_Limit=100 and Goal_Velocity=30. It refuses to configure mismatched settings automatically. It does not call full-arm robot.connect() or configure().

On deliberate engagement it rechecks the base, resets ID 1's internal turn count with torque off, verifies recorded limits 729..3450 and a 100-tick margin, captures present position, preloads that position and checks feedback, then enables torque on ID 1 only. A Goal_Position write can itself enable torque on some firmware; the first write is treated as potentially active. No write, torque-enable or reset targets IDs 2–6. Reading their torque state at startup does not activate them.

Commanded envelope: +/-34 ticks from the captured physical base position. Host slew limit: 34 ticks/s, with elapsed-time capping after delays. This is in addition to the preverified servo Goal_Velocity=30 setting; no unverified physical speed unit is claimed. The motor's effort register must be 100/1000 (10%); that register is not a calibrated measurement of actual mechanical force.

Feedback stop thresholds: position beyond +/-46 ticks from initial (command envelope plus 12-tick monitoring tolerance), or following error over 20 ticks. These monitoring thresholds are not mechanical limits. Calibration margins are checked before each goal. Hardware stop disables torque on the base, leaving other motors untouched. Failure to confirm torque-off/worker shutdown prints CUT 12 V NOW. There is no independent hardware watchdog in this package.

The original physical shoulder fault remains unresolved. Full-arm Quest control is not provided. Base-only validation cannot establish shoulder safety.

Stop
====

Release a grip or type STOP to disarm. Press Ctrl+C and wait for launcher/server exit. If using a future hardware test, confirm Base torque OFF and then disconnect 12 V. If shutdown or serial communication fails, cut the physical 12 V supply immediately. Default dry run does not require motor power.

Verification performed
======================

14 offline unittest cases passed using standard Python and a simulated bus:
- Fresh released input and explicit permission are required.
- Relative capture is used instead of absolute virtual zero.
- Release, stale input, stale target, invalid pose, pose jump and timeout revoke permission.
- NaN/infinity, virtual limits, target jumps and relative bounds are rejected.
- Host slew and feedback/envelope guards work on synthetic values.
- Simulated hardware writes, torque activation/deactivation and turn reset target ID 1 only.
- Bad base settings cause rejection before any position write.
- Cleanup uses disconnect(disable_torque=False), not a full-arm torque action.

Run tests without hardware:

uv run --no-project --managed-python --python 3.12 \
  python -m unittest discover \
  -s /Users/jose/Downloads/so101-cube-v2/quest-base -p test_guard.py

These tests do not establish firmware behavior or guarantee stopping latency. The first combined TeleopXR launcher run remains pending. In particular, verify real controller detection, released-control arming, release of each grip, reset behavior, disconnect detection and lack of automatic rearming before hardware use. No real servo was connected to the assistant's execution workspace.

Confirmed session evidence
==========================

The preceding quest-preview launcher ran on Jose's Mac/Quest, displayed the five named joint angles, flagged a virtual target jump and detected XR INPUT STALE after session end. Its simulation forwarding was intentionally unaffected by preview rejection.

The physical base completed this latest guarded 3-degree test at 10% effort and Goal_Velocity=30:
- Start 2018; requested 2052; read 2042.
- Return requested 2018; read 2024.
- Torque disabled cleanly; Jose confirmed smooth movement.

Earlier 1-degree base tests retained about nine ticks of residual error at both 10% and 20% effort. Their six-tick acceptance threshold was stricter than the observed behavior; this was not by itself evidence that more effort was needed. The later 3-degree test used a 12-tick final tolerance and passed. Hardware settings may reset when power is removed; do not assume they persist.

The shoulder earlier moved from about 2049 toward 820 despite a nearby requested goal. Subsequent low-effort maintenance passed, but a one-degree following test did not move detectably. The original cause is still unconfirmed. That motor stays outside this hardware trial.

Next steps and documentation
============================

1. Extract and run this new launcher in default dry-run mode with 12 V disconnected.
2. Verify ARM BASE with released controls, both-grip engagement, release of each grip, timeout and restart/reset/disconnect behavior. Save actual terminal evidence.
3. Fix any discrepancies and rerun relevant tests.
4. Review the base's fresh hardware settings and physical cutoff, then consider one explicitly armed base-only hardware trial.
5. Resolve the shoulder separately before any wider teleoperation.

After actual installation, append to the existing parent README.txt, preserving its original contents:

Quest base trial extension (2026-12-12): see quest-base/README.txt.
Default is dry run; physical ID-1-only mode is a prototype pending acceptance tests.
The shoulder incident remains unresolved; no full-arm forwarding.

Proposed technical-map addition (not applied):
/Users/jose/Downloads/so101-cube-v2/quest-base — single-axis Quest trial prototype.
uv-managed Python 3.12; teleop-xr[ik]==1.3.5; default dry run with 12 V off.
Start/stop and status in README.txt. No changes to the original demo.

Keep both README formats updated with tested versus pending status. No credentials are included.

Diagnostic revision (2026-12-12)
================================

Jose extracted the original package and started its default dry run. The original IK simulation received grip and trigger events, but ARM BASE returned NOT ARMED twice, including after instructions to keep the headset worn and grips released. The cause is not yet established. No hardware-mode run is confirmed.

This revision prints ARM DIAGNOSTIC with input age, pose validity, grip status, release observation and worker-stop state. INPUT DETAIL reports frames and mode, or the exception previously hidden in the observational callback. STATUS prints diagnostics without requesting permission. Activation checks are unchanged; no timeout or tracking condition has been relaxed.

Stop the old server before replacing the launcher. Initially keep 12 V off and run the same default command. Enter the immersive session with grips released, type ARM BASE once and retain diagnostic output if rejected. Do not enable hardware until real dry-run arming, release and disconnection checks pass.

Hardware-startup owner-lifetime correction (2026-12-12)
=======================================================

The first real hardware-mode startup printed SOFollower disconnected immediately before BASE CONNECTED, TORQUE OFF. This must not be interpreted as a verified persistent serial connection. No successful hardware arming or Quest-driven physical movement is recorded from that run.

Inspection identified a lifetime defect in the local bridge: BaseHardware kept robot.bus but not the owning SO101Follower object. The owner could be destroyed when the constructor returned and close the shared bus. BaseHardware now retains self.robot for the same lifetime as self.bus. An offline regression test with a destructor that closes its bus verifies that the owner survives construction and the bus remains open until explicit close. Fourteen tests now pass. This does not substitute for repeating the actual hardware startup after stopping the old process.

Stop the old server with Ctrl+C before applying the one-line owner-reference correction. The Mac copy of each README should receive this correction note. No speed, torque, arming or motion guard is changed.

Confirmed end-of-session result (2026-12-12)
============================================

After the owner correction, deliberate physical arming succeeded. A first run stayed at 2024 with goals up to 2030, then timed out and reported torque off. A second run showed actual values progressing from 2024 to 2046 as goals increased up to the last displayed 2055. A further request exceeded the +/-34-tick command envelope, disarmed and reported Base torque OFF. Jose confirmed a visible, smooth physical base rotation. The reported displacement is about 1.93 degrees. The shoulder remains excluded and unresolved.

Dry-run checks confirmed right-grip release, isolated left-grip release, no automatic rearm, 15-second timeout, controller-reset disarm and controller-pose-jump disarm. A real armed stale-input-only test was not isolated from those other events; it remains pending despite offline coverage. Do not interpret earlier then-pending notes as the current summary. See the parent EXPERIMENT_REPORT.md for evidence and provenance.
