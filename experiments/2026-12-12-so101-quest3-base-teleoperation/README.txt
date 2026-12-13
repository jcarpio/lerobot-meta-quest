SO-101 Quest 3 base teleoperation experiment
============================================

**Milestone achieved on 12 December 2026:** Jose moved the SO-101 follower's physical base from Meta Quest 3 input, observed about **1.93 degrees** of reported encoder displacement and visually confirmed a small, smooth rotation. A subsequent out-of-envelope request disarmed the bridge and reported torque off.

**Scope:** shoulder_pan, ID 1 only. The shoulder incident remains unresolved. Full-arm control and physical gripper forwarding are not implemented. Default launch is simulation-only.

Purpose and project origin
==========================

This experiment extends Jose's existing SO-101 cube-practice scene for TeleopXR. It records the progression from servo ID setup and calibration through diagnostic preview to one deliberately armed physical axis. It preserves the original scene and documentation instead of replacing their history.

- TeleopXR: https://github.com/qrafty-ai/teleop_xr
- LeRobot: https://github.com/huggingface/lerobot
- SO-101 design/URDF: https://github.com/TheRobotStudio/SO-ARM100
- pyroki: https://github.com/chungmin99/pyroki
- ballpark: https://github.com/chungmin99/ballpark

Local implementation, verification and incident history are detailed in [EXPERIMENT_REPORT.md](EXPERIMENT_REPORT.md). Curated terminal evidence is in [evidence/confirmed-results.md](evidence/confirmed-results.md). [ORIGINAL_CUBE_README.txt](ORIGINAL_CUBE_README.txt) is the retained original scene guide. Upstream software licensing still applies; no new license grant is inferred for upstream code, meshes or dependencies.

Locations
=========

Verified working environment: Jose's MacBook Pro, not the assistant's execution machine.

Original Mac working folder:

/Users/jose/Downloads/so101-cube-v2

This repository-ready folder is intended to live at:

experiments/2026-12-12-so101-quest3-base-teleoperation/

That repository-relative destination is a packaging proposal until the target repository and commit are confirmed. No local Mac checkout path or successful GitHub upload is implied by these files. Existing original repository documentation must be reviewed and preserved when integrating the folder.

The technical map was read at /Users/jose/Documents/ChatGPT/ENTORNO_TECNICO.md. Its actual update on the Mac remains pending.

Contents
========

| Path | Purpose |
|---|---|
| README.md / README.txt | Current purpose, setup, operation, status and next steps |
| EXPERIMENT_REPORT.md | Complete experiment narrative, errors, corrections, evidence and limitations |
| so101_cube.py / so101_cube.js | Recovered original cube-scene extension required by both launchers |
| ORIGINAL_CUBE_README.txt | Preserved original virtual-demo documentation |
| quest-preview/ | Five-joint diagnostic preview; no serial hardware output |
| quest-base/so101_quest_base.py | Default dry run plus explicitly enabled ID-1-only physical prototype |
| quest-base/test_guard.py | Fourteen offline guard and hardware-contract tests |
| requirements-preview.in | Preview/IK input dependencies, including unpinned Git revisions |
| requirements-hardware.in | Additional pinned LeRobot/rustypot requirements |
| evidence/calibration-session-snapshot.json | Evidence snapshot for Jose's arm, not a generic calibration |
| evidence/confirmed-results.md | Curated readings and scope of observed checks |
| PUBLICATION.md | Integration, provenance and publication checklist/status |

Requirements and installation
=============================

Observed working versions:

| Item | Observed value |
|---|---|
| Python | uv-managed CPython 3.12.11 on macOS |
| uv executable | /opt/homebrew/bin/uv |
| TeleopXR | 1.3.5 |
| LeRobot | 0.7.1 |
| rustypot | 1.16.0 |
| Servos | Label STS3215-12V; six model-number replies 777 |
| Adapter | Waveshare Bus Servo Adapter (A), V1.1; both jumpers B |
| Supply | Operator-reported 12 V / 5 A |

The complete transitive dependency lock and actual Git commit IDs for pyroki/ballpark were not captured. The .in files describe input requirements rather than a fully reproducible lock. Servo firmware and exact motor gearing variants were not read in this session.

Reuse existing uv and managed Python. Extract or check out this experiment folder without moving the existing project. Do not repair Homebrew interpreters, install another manager, or copy cached environments just to run these commands. uv resolves a separate cached environment; the first invocation may require network access.

The parent-scene files must stay adjacent to quest-base/ and quest-preview/. Both launchers locate their parent scene relative to their own file. Do not run these launchers from a relocated subfolder lacking those files.

Offline verification
====================

From this experiment folder, run without motor power or serial hardware:

uv run --no-project --managed-python --python 3.12 \
  python -m unittest discover -s quest-base -p test_guard.py

Fourteen tests passed locally after the owner-lifetime correction. They cover arming prerequisites, relative capture, release/rearm behavior, stale data and targets, nonfinite/bounds/jump rejection, timeout, slew and feedback guards, ID-1-only writes, rejected bad settings, cleanup and retaining the robot owner. Tests use synthetic inputs and a fake bus. They are not real-hardware safety certification. A run of the packaged test suite on Jose's Mac remains to be recorded.

Start a dry run first
=====================

Keep the physical 12 V supply disconnected. Stop another TeleopXR process with Ctrl+C and wait for its shell prompt so port 4443 is free. From this experiment folder:

uv run --no-project --managed-python --python 3.12 \
  --with-requirements requirements-preview.in \
  python quest-base/so101_quest_base.py

This requirements-file form packages the same dependency inputs used by the session's explicit --with invocations. The exact abbreviated form has not yet been executed on the Mac; the explicit commands in the extension README match the tested invocation style.

Expected startup: DRY RUN: NO SERIAL CONNECTION. Open the printed HTTPS network URL in Quest Browser, enter the immersive session and use tracked controllers. The bridge expects controllers, not hand tracking. If old tabs repeatedly fail their WebSocket video connection, close the old tab and open a fresh one. Do not interpret loaded meshes alone as valid controller tracking.

With the session active and both side grips released, type STATUS in the Mac terminal. A usable state showed valid=True, held=False, release_seen=True and frames=['right']. Incoming packets with frames=[] are insufficient even when their timestamp is recent.

Type ARM BASE manually in that same terminal. Wait for PERMISSION SET, then hold both side grips. Move the right controller gently. DRY RUN BASE reports relative tick requests without serial output. Release either grip to disarm. Regripping does not rearm; a new explicit permission is required. STOP disarms and Ctrl+C exits. Each active trial lasts at most 15 seconds.

Physical mode: limited prototype
================================

The physical experiment has been demonstrated, but a general safe operating envelope has not been established. Review the unresolved incident in EXPERIMENT_REPORT.md and verify mechanical stability and an accessible 12 V cutoff before any repeat. Securing the arm base does not support every possible elevated-link configuration.

Hardware startup requires all six torques off and the base set to mode 0, Torque_Limit=100, Goal_Velocity=30, limits 729..3450. Those settings were read back in the session. Power cycling can reset runtime settings; startup rejects mismatches rather than silently changing the whole arm. Never activate a stale Goal_Position=0 merely because the port is present. Do not copy the incident's early unprotected motion commands.

Once preflight and the dry run pass, the hardware invocation from this folder is:

uv run --no-project --managed-python --python 3.12 \
  --with-requirements requirements-hardware.in \
  python quest-base/so101_quest_base.py --hardware

The session used the equivalent explicit --with form. Read BASE CONNECTED, TORQUE OFF and check for no TRIAL STOPPED or premature disconnection. Connection is not activation: leave grips released, inspect STATUS and use deliberate ARM BASE as in the dry run.

Physical writes are scoped to shoulder_pan, ID 1. The bridge retains the owning SO101Follower object so its destructor cannot prematurely close the bus. At engagement it rechecks the base, resets ID 1's turn count with torque off, captures the actual position and uses relative virtual-base changes. No joint-list order is assumed. The first goal is treated as potentially torque-activating because some firmware enables torque on position writes.

| Constraint | Value |
|---|---|
| Commanded base displacement | +/-34 ticks, approximately +/-3 degrees |
| Relative virtual-to-physical scale | 0.05 |
| Effort setting | 100/1000, 10% register limit |
| Servo Goal_Velocity | 30 raw; no measured physical speed unit claimed |
| Host slew limit | 34 ticks/s |
| Active period | At most 15 seconds |
| Feedback following-error stop | Over 20 ticks |
| Measured displacement stop | Beyond +/-46 ticks from initial |
| Input/target timeout | 0.30 seconds |

These are software monitoring limits, not guaranteed hard physical stops. Commanded limits and measured-position stop tolerances are different. Communication failures, processor delays or valid-looking stale tracking may impair protection. There is no independent hardware watchdog. The shoulder, elbow, wrist, gripper and tracks must not be added to forwarding based on this base-only result.

Stop and power down
===================

Release a side grip or type STOP. Confirm Base torque OFF when a physical trial was engaged. Press Ctrl+C and wait for shutdown, then disconnect external 12 V. If torque-off cannot be confirmed, communication fails or motion is unexpected, cut the physical 12 V immediately. No automatic return to the initial position is performed on disarm.

After the final successful trial the program reported Base torque OFF. A final shell and source-power-off confirmation was requested but not provided, so the final physical power state is not asserted here.

Verified versus pending
=======================

Verified from operator terminal output and confirmations:

- Six IDs assigned, all six queried as model 777 after assembly; calibration saved.
- Small gripper/base and 15-degree base bench trials; later protected three-degree base trial at 10% effort.
- Preview on Mac/Quest, including virtual target-step warning and preview stale-input indication.
- Base-bridge dry-run arming, release of either grip, no automatic rearm, 15-second timeout, reset and pose-jump disarm.
- Hardware owner-lifetime defect corrected; later physical connection stayed usable.
- Physical Quest-driven base following from reported 2024 to 2046; visual confirmation; envelope rejection and torque-off.

Pending or unresolved:

- Shoulder incident cause and reliable following; all other physical joints under Quest control.
- A pure live armed stale-data-only disarm in the base bridge, isolated from grip release/reset/jump.
- Calibrated mechanical force, stopping latency, comprehensive tracking validity and hardware emergency-stop integration.
- Full dependency lock, exact Git dependency commits and actual servo firmware.
- GitHub repository/commit confirmation, Mac map update and permanent checkout choice.

Next steps
==========

1. Review and integrate this dedicated folder into the confirmed repository without overwriting existing project documentation.
2. Record repository URL, branch and commit only after a successful push and remote verification.
3. Run offline tests on the Mac and keep dry run as the default.
4. Capture resolved dependency versions and upstream Git commits for a reproducible environment.
5. Characterize and resolve the shoulder independently before expanding physical control.
6. Update /Users/jose/Documents/ChatGPT/ENTORNO_TECNICO.md with the verified checkout path and tested commands. A suggested entry is supplied in PUBLICATION.md; it is not yet applied.

Keep this README and README.txt synchronized with the current state and preserve the original scene guide. No credentials belong in this experiment folder.
