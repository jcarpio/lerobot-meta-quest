# From SO-101 servo setup to the first Quest 3 physical-base movement

Experiment dates: 11–12 December 2026, Europe/Madrid.
Operator: Jose, on his MacBook Pro.
Hardware: assembled SO-101 follower mounted on a tracked-robot base.
Outcome: the physical base joint was moved from Quest 3 input, with a reported encoder displacement of approximately 1.93 degrees and visual confirmation from Jose. A request outside the restricted envelope disarmed the bridge and torque-off was reported.

This report separates observed results, software inspection, interpretations and untested behavior. It documents an experimental prototype rather than a validated general-purpose robot controller. The shoulder fault is unresolved and the bridge deliberately excludes that joint.

## 1. Scope and provenance

The starting point was an existing cube-practice extension of TeleopXR 1.3.5. That earlier project rendered an SO-101 and a 56 mm practice cube in WebXR, solved inverse kinematics and animated grasp/release in simulation. It did not control physical servos.

During this session the physical follower's six motors were individually assigned IDs, the assembled chain was queried, calibration was recorded, small motor trials were performed, and a shoulder incident was investigated. A preview observer and then a separately armed base-only bridge were developed. The final bridge sent physical goals only to shoulder_pan, ID 1.

Source projects:

| Component | Origin | Role |
|---|---|---|
| LeRobot | https://github.com/huggingface/lerobot | Motor configuration, calibration and serial-bus API |
| TeleopXR | https://github.com/qrafty-ai/teleop_xr | Quest/WebXR input, server and IK demo |
| Robot design and URDF | https://github.com/TheRobotStudio/SO-ARM100 | SO-101 model and original robot project |
| pyroki | https://github.com/chungmin99/pyroki | IK calculations |
| ballpark | https://github.com/chungmin99/ballpark | Supporting dependency used by the prior demo |
| Waveshare adapter | https://www.waveshare.com/wiki/Bus_Servo_Adapter_(A) | USB/serial servo adapter documentation |

The parent scene files in this folder were recovered from the previously saved SO101-Cube-WebXR-v2.zip. Their sizes match the Mac listing and the Python launcher shown by Jose: 4345-byte so101_cube.py, 5106-byte so101_cube.js and a 3463-byte original README. ORIGINAL_CUBE_README.txt preserves that README separately. The saved source has not been byte-for-byte compared with a fresh export of the Mac files; no intervening parent-scene edits were reported.

The current bridge source includes the same functional owner-reference correction applied on the Mac. The packaged offline test file also includes the subsequent regression test. The Mac copy of that test file was not separately updated or run during the physical session.

## 2. Environment discovery: reuse before installation

The operator's technical map was read before choosing a location or installing packages:

```text
/Users/jose/Documents/ChatGPT/ENTORNO_TECNICO.md
```

Its displayed last-review date was 2026-11-16. The map listed existing home and Documents folders and required checking actual project locations rather than assuming a Projects directory. It also explained that local Mac files are not automatically accessible to the assistant.

Read-only searches located the map and the existing virtual demos:

```bash
find ~ -maxdepth 6 \( -name 'ENTORNO_TECNICO.md' -o -iname '*lerobot*' -o -iname '*teleop*xr*' \) 2>/dev/null
```

A second search looked for pyvenv.cfg, pyproject.toml and so101_cube.py while pruning Library, .cache and .Trash. Another looked for lerobot, teleop_xr and feetech distribution metadata outside those pruned directories. No corresponding installed metadata was found within that search scope. This did not prove that no installation existed elsewhere.

Verified locations and tools:

| Item | Observed location/value |
|---|---|
| Mac user home | /Users/jose |
| Existing cube scene | /Users/jose/Downloads/so101-cube-v2 |
| Older cube scene | /Users/jose/Downloads/so101-cube |
| uv | /opt/homebrew/bin/uv |
| Working Python | uv-managed CPython 3.12.11 |
| Python executable | /Users/jose/.local/share/uv/python/cpython-3.12-macos-aarch64-none/bin/python3.12 |
| USB serial port | /dev/cu.wchusbserial5C940866861 |
| Calibrated robot ID | jose_so101_follower |

`uv python list --only-installed` also listed managed 3.11.18, 3.13.11 and 3.14.9 and system Python 3.9.6. Several Homebrew interpreter inspections failed because platform.mac_ver() returned an empty value. No Homebrew Python repair was attempted. The experiment explicitly selected managed Python 3.12.

The original cube README showed its dependencies were provided through uv run --no-project rather than a dedicated persistent project virtual environment. This approach was reused. No new subscription, conda installation or global package installation was required. uv created/reused cached execution environments; package counts and cache directories varied between dependency combinations.

## 3. Hardware, wiring and limits of identification

The photographed servo label read Feetech STS3215-12V. The adapter was identified as Waveshare Bus Servo Adapter (A), V1.1. Jose reported a 12 V / 5 A source. These electrical ratings and connector polarity were not independently measured by the assistant. The exact servo firmware revision and gearing variants were not read from the hardware during this experiment.

Both yellow adapter jumpers were confirmed in B, the USB-to-servo mode. The USB-C cable connected the adapter to the Mac. The session used the adapter's white servo socket closest to USB-C, although either white socket shares the bus. Either of the servo's two daisy-chain connectors may be used for a single-motor connection; connector orientation follows the keyed housing, not a left/right verbal reference.

One servo at a time was connected for ID assignment. External power was removed before changing servo wiring. A later swap interrupted the active serial connection, so the procedure changed to separate processes per servo with USB reconnection after power restoration.

After assembly the six motors were daisy chained. The base of the assembled arm was firmly attached to the tracked-robot platform. Jose reported that the elevated links maintained their posture without motor force. That is a description of a particular posture, not proof that all configurations are self-supporting. Securing the base and supporting gravity-loaded links are separate issues.

## 4. Servo ID assignment and USB recovery

The initial tool check succeeded with:

```bash
uv run --no-project --managed-python --python 3.12 \
  --with 'lerobot[feetech]' \
  lerobot-setup-motors --help
```

At that stage the resolved LeRobot version was not captured. Later inspection identified LeRobot 0.7.1 and rustypot 1.16.0, which were then pinned for diagnostic and physical commands. feetech-servo-sdk was not installed in that resolved environment; serial access used rustypot.

The official setup command selected so101_follower and the observed Mac port. It prompted for gripper first and reported ID 6 set. On the next motor, wrist_roll, continuing after a power-down swap failed with RuntimeError: No such device or address. That exception concerned the now-unusable serial connection, not proof of a damaged motor. USB reconnection restored the same /dev/cu.* device.

Local API inspection initially guessed MotorsBus and then MotorsBusBase. The former did not exist and the latter did not define setup_motor. Introspection located SerialMotorsBus.setup_motor instead. The errors were read-only inspection errors and did not change motor configuration.

The successful individual-motor pattern created SO101Follower, retained only the intended motor in bus.motors, called setup_motor(name), and disconnected after that one motor. Source inspection showed that setup_motor finds the single attached device, writes the ID and default bus baud rate, then checks the target ID/model with a ping. The actual numerical baud rate was not printed in the session.

The first wrist_roll setup succeeded and printed ID 5 verified, but disconnect subsequently tried to disable torque on the absent five motors because the full bus definition was still present. Those missing-device timeouts occurred after ID verification and did not invalidate ID 5. Restricting bus.motors in subsequent individual commands fixed cleanup.

Final mapping:

| ID | Name | Physical function |
|---:|---|---|
| 1 | shoulder_pan | Base rotation |
| 2 | shoulder_lift | Shoulder elevation |
| 3 | elbow_flex | Elbow flexion |
| 4 | wrist_flex | Wrist flexion |
| 5 | wrist_roll | Wrist rotation |
| 6 | gripper | Gripper |

All six later answered ping with model 777 on the assembled chain. Model 777 alone does not establish a specific voltage/gearing/firmware variant; the 12 V label is separate evidence.

## 5. Calibration of the assembled follower

The calibration command was:

```bash
uv run --no-project --managed-python --python 3.12 \
  --with 'lerobot[feetech]' \
  lerobot-calibrate \
  --robot.type=so101_follower \
  --robot.port=/dev/cu.wchusbserial5C940866861 \
  --robot.id=jose_so101_follower
```

At the middle-of-motion prompt, the reference diagram showed the upper link upright, forearm horizontal and movable jaw above the fixed jaw. Manual movement, without forcing stops or cables, was used to record the available range. The terminal requested shoulder_pan, shoulder_lift, elbow_flex, wrist_flex and gripper. wrist_roll was assigned a full-turn range rather than swept in this stage.

The file saved successfully at:

```text
/Users/jose/.cache/huggingface/lerobot/calibration/robots/so_follower/jose_so101_follower.json
```

Its complete observed snapshot is included under evidence/calibration-session-snapshot.json. It is evidence for this arm, not a calibration file to apply to another assembly.

| Name | Homing offset | Recorded minimum | Recorded maximum |
|---|---:|---:|---:|
| shoulder_pan | 1912 | 729 | 3450 |
| shoulder_lift | -1379 | 841 | 3218 |
| elbow_flex | 1457 | 838 | 3030 |
| wrist_flex | -1824 | 879 | 3228 |
| wrist_roll | 1494 | 0 | 4095 |
| gripper | 1585 | 1906 | 3372 |

All drive_mode fields were 0. Saved calibration and valid-looking ranges did not establish safe position following: the subsequent shoulder incident demonstrated that distinction.

## 6. Initial motion tests and shoulder incident

Small gripper and base out-and-back commands succeeded, and Jose confirmed smooth movement. A larger base request of 170 ticks (about 15 degrees) went from initial 1956 to requested 2126/read 2116, then returned to requested 1956/read 1963.

The first shoulder request was nearby: initial 2049, target 1992. The motor instead moved abruptly backward and read 820; a return request of 2049 read 825. Jose reported an immediate strike, no contact with him and no apparent damage. External 12 V was disconnected.

The initial commands did not establish servo-side conservative speed/effort settings or abort on feedback divergence during their ramp. Sending small host goal increments was not an adequate protection. Those commands are not packaged as reusable motion tools. A diagnostic detour initially suggested that directly accessing the bus had omitted configure(). Further source inspection corrected that hypothesis: the calibration CLI calls device.connect(calibrate=False), which still runs configure(), before device.calibrate(). Missing configuration in the later test therefore did not establish that the servo had never been configured.

Observed configuration source put motors in position mode, set PID coefficients and made gripper-specific protection writes. configure_motors wrote recommended return delay/acceleration and cleared STS3215 Phase bit 4 if set. record_calibration disabled torque, selected position mode, established half-turn homings and recorded ranges. write_calibration wrote homing offsets and position limits into the motors.

The session did not establish the incident's root cause. Two upstream reports were investigated:

- https://github.com/huggingface/lerobot/issues/3585 — goal-range behavior and reports of wrong-way motion with calibrated limits.
- https://github.com/huggingface/lerobot/issues/5324 — retained internal turn count after calibration, despite plausible wrapped position readings.
- https://github.com/pollen-robotics/rustypot/blob/develop/Changelog.md — turn-count reset support introduced in 1.14.0.

The #5324 report was retrieved through a mirror when direct GitHub retrieval failed. Its measurements and proposed explanations are external reports, not measurements of Jose's motor. Removing calibrated limits, changing motor direction bits or upgrading firmware was not attempted. The local mode/offset/limits inspection and the absence of a reproduced internal-count measurement prevent identifying either report as the proven cause.

## 7. Post-incident diagnostics and guarded bench results

After a power cycle, torque remained off and the sampled shoulder values matched the calibration file. Phase read 12. This wrapped-position setting alone could not rule out an internal count. The installed rustypot Bus.reset_turn_count(ids, retries=0) API was discovered through read-only introspection. It documents retaining other registers and requiring torque off.

An explicit ID-2 reset completed without reported errors. The sampled position remained 2035 and mode, homing and limits were unchanged. Power cycling could already have cleared a retained counter; unchanged wrapped readings after reset did not prove the count had been wrong before the incident.

The shoulder's sampled original effort limit was 1000/1000, Goal_Velocity 0, Acceleration 0, Maximum_Acceleration 254, and PID 16/0/32. A guarded diagnostic set Torque_Limit=100 and Goal_Velocity=30 and read both back. A one-second hold at 2035 recorded zero deviation. A request for 2024 remained at 2035 and aborted for insufficient following. The shoulder was not retested at higher effort and remains excluded from the Quest bridge.

The physical base then received the same effort and speed limits. A one-degree (11-tick) test at 10% effort requested 2025 from 2014 and read 2016, nine ticks short. Repeating at 20% requested 2027 from 2016 and read 2018, again nine ticks short; the program restored 10% afterward. CW and CCW dead-zone registers read 1, with PID 16/0/32. The dead-zone value alone did not explain nine ticks of residual error.

The acceptance threshold of six ticks was too strict to evaluate a requested eleven-tick move in light of earlier residual errors. This was corrected rather than continuing to increase effort. At 10% effort, a gradual 34-tick request (about three degrees) from 2018 to 2052 read 2042, then a return to 2018 read 2024. The test passed its twelve-tick final tolerance, torque was disabled and Jose confirmed smooth movement. This demonstrated limited base following, not high-precision control or shoulder recovery.

The interpretation that the one-degree trials were dominated by residual tracking error is consistent with the three-degree result; friction and controller behavior were not independently characterized. Register effort percentages are not measured joint torque. Goal_Velocity raw value 30 is recorded without claiming a verified physical speed conversion.

## 8. Quest input, virtual IK and model inspection

The recovered parent launcher patches a temporary copy of TeleopXR's frontend, adds the cube helper and starts the demo with --mode ik --robot-class so101 --no-tui. The installed TeleopXR version is checked against 1.3.5. Original installed files are not patched on disk.

Inspection of the demo located Teleop.publish_joint_state as the publication point for named virtual joint configurations. An inline wrapper first printed those targets. Real Quest input entered immersive AR, both side grips engaged IK, and changing virtual joint values reached Python. Asset loading and the virtual robot were confirmed.

SO101Robot loads Simulation/SO101/so101_new_calib.urdf and fixes the gripper joint as passive. It uses five active revolute joints, mapped to the right controller. It starts with a zero configuration, which is not an instruction to set all physical servos to absolute zero. Names were discovered in the order wrist_roll, wrist_flex, elbow_flex, shoulder_lift, shoulder_pan: opposite to simply assuming ID order.

| Name | Virtual lower/upper (radians) | Approximate degrees |
|---|---|---|
| shoulder_pan | -1.91986 / 1.91986 | -110 / 110 |
| shoulder_lift | -1.74533 / 1.74533 | -100 / 100 |
| elbow_flex | -1.69 / 1.69 | -96.8 / 96.8 |
| wrist_flex | -1.65806 / 1.65806 | -95 / 95 |
| wrist_roll | -2.74385 / 2.84121 | -157.2 / 162.8 |

Each printed URDF axis was local 0 0 1. Different joint-origin rotations mean this is not evidence that all physical joints turn about the same world direction. The URDF effort/velocity values and IK limit_cost are model settings, not physical servo protections. The solver prioritizes position over full orientation because the arm has five rotational degrees of freedom rather than six independent end-effector pose dimensions.

The visual jaw responds to the scene's trigger logic but is not part of the five-joint Python IK publication stream. No physical gripper forwarding was implemented.

## 9. Diagnostic-only preview observer

quest-preview/so101_quest_preview.py reuses the parent scene, observes callbacks and publications and prints virtual degrees with name-based ID labels. It checks names, finite values, virtual URDF limits, virtual target steps over 15 degrees and XR message age. It never imports LeRobot or opens the motor port.

Local checks covered syntax, pure validation cases and a simulated Teleop API with method restoration. On the actual Mac/Quest run it displayed targets, emitted REJECTED PREVIEW for a base step over 15 degrees, and printed XR INPUT STALE after the session ended. Rejection deliberately did not change the virtual simulation, so it was an observer rather than an enabled hardware interlock.

This extension and its README remain in the package as part of the progression. Its all-five-joint display should not be confused with the physical base-only bridge. The earlier preview file's diagnostic checks are also not substitutes for the bridge's later explicit authorization and feedback constraints.

## 10. Base-only bridge and its activation model

quest-base/so101_quest_base.py defaults to dry run and does not open serial hardware unless --hardware is specified. The physical branch checks pinned software versions, reads all six torque states as off, and refuses startup if the base's mode, effort or speed settings differ from the expected values. It does not silently reconfigure all joints or call full-arm robot.connect()/configure().

Even in hardware mode, connection alone is not activation. Fresh controller poses, a released-control observation, manual ARM BASE in Terminal and then deliberate grip engagement are required. The installed controller's _check_deadman() is reused instead of guessing gamepad indexes. Missing poses or unsuitable state reject permission rather than falling back to an old pose. Reset, release and faults revoke authorization and do not automatically rearm on reconnect or regrip.

On engagement, virtual shoulder_pan is captured as a relative reference. The physical branch verifies settings, resets ID 1's internal count with torque off, captures the actual base position and preloads that position. A position write can itself enable torque on some firmware, so the code treats the first goal write as potentially active and immediately checks feedback. It then enables and monitors ID 1 only. Explicit cleanup uses base torque-off and disconnect(disable_torque=False), avoiding a blanket torque change to other joints.

Mapping:

```text
relative_ticks = (virtual_base_angle - captured_virtual_angle)
                 * 0.05 * 4096 / (2*pi)
physical_goal = captured_physical_position + slew_limited(relative_ticks)
```

The fixed positive sign was used in this restricted base trial. A general physical/virtual sign convention for all joints was not verified. No normalized LeRobot angle conversion or absolute URDF zero is sent by this base-only mapping.

| Constraint | Implemented value / behavior |
|---|---|
| Writable/resettable motor | ID 1, shoulder_pan only |
| Commanded span | +/-34 ticks from captured position, approximately +/-2.99 degrees |
| Relative scale | 0.05 |
| Host command slew | 34 ticks/s, with dt capped at 0.05 s |
| Servo settings required | Torque_Limit=100; Goal_Velocity=30; mode 0 |
| Physical limits required | 729..3450 with 100-tick command margin |
| Following-error monitor | Stop above 20 ticks |
| Actual-position envelope monitor | Stop beyond +/-46 ticks from initial |
| XR/IK target age | 0.30 seconds |
| Controller pose jump | Over 10 cm or 45 degrees between callbacks while permitted |
| Virtual base target jump | Over 15 degrees per processed command |
| Permission waiting period | 30 seconds |
| Active trial limit | 15 seconds |

The actual-position monitor includes tolerance outside the commanded +/-34-tick span. These are software monitoring thresholds, not guaranteed physical travel limits. Communication latency, thread scheduling, blocking calls and the operating system affect stop time. A live or plausible pose does not guarantee genuine tracking quality. An independent hardware emergency-stop/watchdog is not supplied.

## 11. Dry-run acceptance and diagnostic corrections

The first base launcher ran the virtual demo but rejected ARM BASE twice. Instead of weakening the gates, a revision added STATUS and ARM DIAGNOSTIC, including input age, pose validity, grip state, observed release and worker-stop state. It exposed frames=[] despite recent messages: network traffic was arriving but a usable right-controller grip pose was absent. Picking up/waking the controllers with the session active produced frames=['right'], valid=True, held=False and release_seen=True.

Some pasted STATUS commands fell through to help. Manually typing commands worked; the exact cause of the unexpected characters or input behavior was not established. Removing the headset to type could also interrupt controller poses; keeping the immersive session active and controls visible was important for reliable arming.

Real dry-run evidence established:

1. Explicit ARM BASE permission was required.
2. Relative requests began at zero rather than an absolute virtual angle.
3. Releasing the right grip disarmed.
4. A separate trial releasing only the left grip disarmed.
5. Regripping without renewed authorization did not produce bridge targets.
6. Holding controls still for more than 15 seconds produced the trial-complete disarm.
7. A double press reset the upstream controller and disarmed the bridge.
8. Opening the system menu during another attempt resulted in a controller-pose-jump disarm.

Attempts intended to isolate loss of tracking often ended by grip release or controller reset instead. A pure stale-input disarm in the armed base bridge was not independently isolated in the real session. Offline timeout tests passed, and the separate preview's stale observer was tested live; these are distinct pieces of evidence.

## 12. Hardware startup defect and owner-reference correction

After enabling hardware mode, the first startup printed SOFollower disconnected immediately before BASE CONNECTED, TORQUE OFF. This was treated as an anomaly, not accepted as a healthy connection.

The local bridge constructed a SO101Follower inside BaseHardware.__init__ and retained robot.bus but not robot itself. Destroying the owner could close its bus as the constructor returned. The correction retains self.robot for the hardware object's lifetime alongside self.bus. An offline regression test used a simulated owner destructor that closes the bus and verified that it remains alive through construction until explicit cleanup.

The Mac patch inserted that owner reference, created a backup of the preceding launcher and appended English notes to both local README formats. The assembled package includes the corrected source and the extra regression test. Fourteen offline tests passed after this change.

The new hardware startup was repeated. Later confirmation from Jose established BASE CONNECTED, TORQUE OFF without the earlier premature disconnection. The actual follow-up hardware engagement and position readings below demonstrate that the bus remained usable; this was stronger evidence than the startup banner alone.

## 13. Browser reconnection and input recovery

Following restart, stale Quest tabs repeatedly reported VideoClient WebSocket errors and closure code 1006. The code identifies an abnormal WebSocket closure but is not a diagnosis of a specific TLS/network cause. Closing the old tab and opening a fresh server URL restored mesh loading and the virtual robot. A local network address was used; this report deliberately uses <MAC_LAN_IP> in reusable commands rather than treating that session-specific address as permanent.

STATUS initially again showed frames=[] and valid=False. After the controller poses were restored, it read input age 0.002 seconds, valid=True, held=False, release_seen=True and permitted=False. The base-connection confirmation and valid input were both required before the physical trial.

Duplicate AVFFrameReceiver and AVFAudioReceiver warnings were printed because cv2 and av carried overlapping FFmpeg-related libraries. The session did not remove or rename any library. These warnings were not shown to cause the shoulder incident or the frame-availability issue.

## 14. First physical Quest trials and confirmed outcome

A preflight read showed all six motors at Torque_Enable=0. Only the base's Torque_Limit=100 and Goal_Velocity=30 were set and read back, with base torque still off. This was repeated after power cycling because these working settings could not be assumed persistent.

The first authorized Quest hardware trial engaged the base at 2024. Displayed goals stayed mostly between 2023 and 2030, while actual remained 2024. The 15-second timeout disarmed and printed Base torque OFF. This confirmed live hardware access and cleanup, but not a physical movement; the requested subdegree changes were small relative to observed residual errors.

The next trial retained the same settings, scaling and limits. Jose moved the right controller more, generating a larger virtual base rotation. The physical encoder progressed:

| Last section of trial | Goal | Actual |
|---|---:|---:|
| Initial engagement | 2024 | 2024 |
| Following | 2031 | 2025 |
| Following | 2041 | 2032 |
| Following | 2049 | 2040 |
| Following | 2052 | 2042 |
| Last displayed following sample | 2055 | 2046 |

A further relative request exceeded the restricted command envelope. The bridge printed DISARMED: relative request exceeds +/-3-degree trial envelope and Base torque OFF. No automatic return to initial was expected or commanded on disarm.

The encoder changed 22 ticks, equivalent to approximately 1.93 degrees. Jose explicitly confirmed seeing the small physical rotation and confirmed it was smooth. The last displayed goal/read difference was nine ticks, consistent with earlier base residual errors. No measured final position after power-off or torque release was supplied, and no assertion is made about settling after the last sample.

This is the experiment's achieved milestone: Quest input reached an explicitly armed, feedback-monitored, base-only physical control path. It is not evidence of full-arm teleoperation, arbitrary workspace following, gripper control, collision avoidance, load handling or resolution of the shoulder fault.

## 15. End state, shutdown and continuity

After the successful trial, torque-off was reported by the program. The operator was instructed to stop the server with Ctrl+C and disconnect external 12 V. A final shell/power-off confirmation was not supplied, so documentation does not assert those final physical actions were verified.

This folder packages the source, preview, offline tests, model-scene files, calibration snapshot and curated evidence. It does not contain passwords, tokens, full private shell history, cached environments, servo firmware, model mesh copies or original photographs. The calibration snapshot is specific to this arm and must not be blindly installed elsewhere.

The permanent repository URL/branch and publication state must be filled only after a verified GitHub operation. The original Mac work remains under Downloads/so101-cube-v2. No permanent repo checkout, map edit or GitHub push should be claimed merely because this package was created.

Next work should verify the packaged source on the chosen checkout, rerun offline tests, record dependency commits/full resolved versions and update the technical map. For hardware progression, first characterize base tracking and stop behavior within the existing envelope; investigate the shoulder independently before including it. Any expanded travel, higher effort, hand tracking, jaw control, camera feedback or mobile-track control is new work, not an already demonstrated capability.
