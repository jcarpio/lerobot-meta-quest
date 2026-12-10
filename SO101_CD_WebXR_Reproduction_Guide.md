# SO-101 CD Loading and Stacking in WebXR

**Reproduction guide and experiment record · 10 December 2026**  
**Release:** SO101-CD-WebXR v2 · **Upstream:** TeleopXR 1.3.5

## 1. Scope and result

This experiment uses a Meta Quest 3 to teleoperate a virtual SO-101 at a workbench. The operator removes the top audio CD from a blue input tower, presents it to a simulated Mac mini drive, collects it after ejection and drops it onto a green output tower. Three discs are available per run. The same scene offers three fixture layouts.

This is a manual training exercise for the operator and a test bed for the task sequence. The Mac mini geometry is illustrative. The reading step uses a timer, and the launcher does not operate a physical robot, a real optical drive or iTunes. The exercise does not record synchronized observations and actions for robot training.

| Milestone | Evidence |
|---|---|
| Original WebXR integration | The cube exercise established Quest input, SO-101 IK and right-trigger jaw control. |
| CD scene v1 | The arm could pick up a disc and the scene had an insertion zone. The drive accepted a disc on trigger release. Output placement required releasing close to the top of the tower. |
| Problems observed in the headset | The user wanted the drive to take the disc while it was presented. Discs released from above the output tower could miss the placement zone and fall to the table. |
| CD scene v2 | Automatic intake with animated loading, timed ejection and landing detection on the appropriate tower. The user launched and tried this revision on the Quest 3. |
| Regression check | Two sequential cycles, single-disc pickup, input-gated ejection, elevated output drops, recovery from the table and layout reset were checked with scripted Three.js transforms. |
| Physical system | Fit, grip, contact, drive hand-off, real ripping and automated operation are unverified. |

## 2. Source, equipment and files

- [TeleopXR upstream](https://github.com/qrafty-ai/teleop_xr) and [TeleopXR 1.3.5 on PyPI](https://pypi.org/project/teleop-xr/1.3.5/).
- [SO-101 model upstream](https://github.com/TheRobotStudio/SO-ARM100). TeleopXR resolves its model assets on startup if they are missing from the local cache.
- Custom starting point: the SO101-Cube-WebXR v2 launcher, which already disabled robot-entity Distance Grab so the right trigger could close the jaw without moving the base.
- Host used in this experiment: Jose's MacBook Pro, macOS 26.2, with `uv` and managed Python 3.12. The previous cube experiment identified a Homebrew Python 3.13 environment issue, so the CD scene reused the already working interpreter.
- Client: Meta Quest 3, Quest Browser, both Touch controllers and a network path to the Mac. The browser uses the HTTPS address printed by TeleopXR. A Meta Casting session is unnecessary for operating this scene.
- Installed location on the Mac: `$HOME/Downloads/so101-cd-webxr-v2/`. The prior CD release used `$HOME/Downloads/so101-cd-webxr/`.
- Archive contents: `README.txt`, `so101_cds.py` and `so101_cds.js`. Keep the Python and JavaScript files in the same folder. The exact source is embedded in Appendix A.
- [SO101-CD-WebXR-v2.zip](https://chatgpt.com/library?file_id=libfile_134dde8a908881918507723db4bc88e0&account_id=personal)

## 3. Install and start

Run the following on the **MacBook Pro**. The steps assume `uv` is already available, as in the tested setup. On a different Mac, confirm the tool and network access to the package and Git sources before launching.

### Step 1. Extract the archive

Download the v2 ZIP into Downloads and extract it:

```bash
unzip -n "$HOME/Downloads/SO101-CD-WebXR-v2.zip" -d "$HOME/Downloads"
```

The `-n` flag preserves any files already present. If a folder from an earlier extraction is present, check that it contains the intended revision before using it. In this experiment a first paste produced `zsh: bad pattern: ^[[200~unzip`; re-entering the clean command worked.

A source-only installation is also possible. Save the two complete source listings in Appendix A as `so101_cds.py` and `so101_cds.js` in the same folder and substitute that folder in the launch command. The appendix provides the custom source; `uv` supplies the upstream package and its dependencies.

### Step 2. Launch on the Mac

If another TeleopXR demo is running, stop it with **Ctrl+C** first. Then run:

```bash
uv run --no-project --managed-python --python 3.12 \
  --with 'teleop-xr[ik]==1.3.5' \
  --with 'pyroki @ git+https://github.com/chungmin99/pyroki.git' \
  --with 'ballpark @ git+https://github.com/chungmin99/ballpark.git' \
  python "$HOME/Downloads/so101-cd-webxr-v2/so101_cds.py"
```

`uv` prepares an isolated environment. The two Git dependencies supply Pyroki and Ballpark, and Pyroki pulls in JAXLS. The TeleopXR wheel is explicitly pinned because the launcher modifies its bundled frontend. The Git URLs in the working command point to repository heads, so this is a functional reproduction command rather than a lock of every dependency.

The launcher starts TeleopXR in `ik` mode with the `so101` robot class and `--no-tui` for line-based logs. Wait for **Server started** and the printed HTTPS address. On the first run, asset retrieval can delay that message.

### Step 3. Enter WebXR on the Quest

1. Keep the headset and the Mac on the same local network.
2. Open the **printed** HTTPS URL in a fresh Quest Browser tab. The default port is 4443. Use the current Mac LAN address from the startup output.
3. Enter the immersive session. Look for the yellow arm, the blue tower with discs, the silver drive and the green output tower.
4. To stop the demo, press **Ctrl+C** in the Mac terminal. Reopen the stock or cube launcher independently if desired.

## 4. Operate the scene

| Action | Control and indication |
|---|---|
| Move the arm | Hold **both side grips** with your middle fingers and move the right controller. The left controller can stay still. |
| Pause or reposition your hands | Release either side grip. Re-engage both grips to start a new relative movement. |
| Pick up the disc | Bring the gripper tip to the orange mark on the top disc. Press and hold the right index trigger. |
| Give the disc to the drive | Present it level with the dark slot while holding the trigger. Within the acceptance zone, the jaw opens, the drive draws the disc in and the light changes from green to amber. |
| Rearm the jaw | Release the right trigger after the drive accepts the disc. |
| Collect the ejected disc | Once the light is blue, bring the gripper to the disc's orange mark and press the right trigger. |
| Stack the disc | Center it over the green tower and release the right trigger. The disc drops onto the stack. |
| Try a different arrangement | With both grips and the right trigger released and no disc held, tap the left trigger. The next layout starts with three fresh discs. |

For a full acceptance run, move **two consecutive discs** through the same layout without resetting. On the second disc, release noticeably above the green tower and verify that it lands at the next stack level. A missed drop onto the table is recoverable if the tip can reach its orange mark. The normal **Reset Robot Position** control moves the workspace with the robot. Reloading the scene restores the first layout and its initial disc supply.

## 5. Video evidence

![Quest 3 capture showing the SO-101 above a disc on the green output tower, with the blue input tower and simulated Mac mini behind it](SO101_CD_Quest3_Frame_00m16s.png)

*Figure 1. Cropped frame from the Quest 3 recording at approximately 00:16.4. The SO-101 is poised over the disc on the green output tower. The blue input tower and the Mac mini's slot are visible.*

[Headset execution recording](https://chatgpt.com/library?file_id=libfile_24fa0ccf38548191b3c108833c3c2b2a&account_id=personal) · 51.15 seconds · 848 × 480 · H.264 video with an AAC audio stream.

I inspected sampled frames from the user-supplied recording. The scene and controller-driven arm movement are visible throughout. The following windows are approximate.

| Time | Visible evidence |
|---|---|
| 00:00–00:07 | The yellow SO-101 approaches the blue tower and a disc moves toward the drive. The green tower starts empty. |
| 00:08–00:17 | The arm moves around the slot and then to the green tower. A disc becomes visible on that tower. |
| 00:18–00:36 | The arm returns to the blue tower, approaches the drive again and moves back toward the output. |
| 00:37–00:51 | The input tower is visibly depleted and the arm again moves between the drive and output tower. The green tower remains topped by discs. |

The recording supports an actual headset run and visible transfer to the output tower. Its view does not reliably distinguish every individual disc in the final stack or every intermediate drive state. Exact state transitions and the count of two completed cycles were checked separately with the regression test.

## 6. Implementation and changes

### 6.1 Reuse the cube launcher and upstream IK

The Python launcher leaves the installed TeleopXR package intact. It copies the wheel's frontend into a temporary directory, validates the expected WebXR bundle and loader anchors, and inserts one hook into the controller update loop. The hook passes the current robot entity, input state, frame time and the already-loaded Three.js classes into the CD simulator.

The launcher also removes the upstream robot-entity grab components at model load and on settings changes, following the cube v2 fix. The base can still be recentered explicitly. The dynamic chunk and its loader have v2-specific names, and the scene script URL carries a revision parameter to avoid reusing v1 browser assets. The front-end resolver is temporarily redirected to the modified copy. The normal TeleopXR entry point runs the solver and HTTP/HTTPS integration.

### 6.2 Build the workbench in the robot base frame

The browser builds the tabletop, simplified drive body and riser, dark slot and status light, two colored stands, and three annular disc meshes. The simulated scene is a child of the robot base entity. The gripper tip comes from the URDF's `gripper_frame_link`. Its world position is transformed into robot-local coordinates so the workbench remains consistent when the entire model is repositioned.

The stock IK calculates the arm's five joint values on the Mac. The browser controls the visual `gripper` joint and the disc interaction independently. The simulation treats the disc as level and offsets its center from the tip. It uses proximity to the orange marker as the grasp test.

### 6.3 Change v1 release zones into v2 intake and landing

| Behavior | v1 | v2 |
|---|---|---|
| Drive hand-off | Tested once when the operator released the CD inside the insertion zone. | Tests alignment continuously while the CD is held. When accepted, the CD leaves the hand and slides into the drive. |
| Trigger during hand-off | Releasing the trigger was part of insertion. | The virtual jaw opens automatically and requires a trigger release before the next pickup. |
| Drive cycle | Simulated reading followed by animated ejection. | Adds an animated loading state before the reading timer. Retains animated ejection and only permits collection when ready. |
| Tower drop | Tested release position against a bounded zone near the stand top. | Integrates the fall and checks whether the disc crosses the top of the appropriate stack within its horizontal capture radius. |
| Missed drop | Falls to the tabletop. | Falls to the tabletop and remains available to pick up again. |

### 6.4 Drive state transitions

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Loading: Held disc aligned
    Loading --> Reading: Intake complete
    Reading --> Ejecting: Read timer elapsed
    Ejecting --> Ready: Ejection complete
    Ready --> Idle: Disc picked up
```

During loading, the disc is interpolated from its position at capture into the reader. During the three-second reading interval it is hidden. At the start of ejection it becomes visible and is marked processed. A processed disc goes to the output tower. An unprocessed disc released over its matching input tower can be returned to the supply.

### 6.5 Parameters and layouts

All coordinates are in metres relative to the robot base. Negative Z is forward in the scene. The `layouts` array uses `[x, z]` pairs.

| Layout | Blue input tower | Drive | Green output tower |
|---|---|---|---|
| 1 | [-0.13, -0.13] | [0, -0.30] | [0.13, -0.13] |
| 2 | [0.13, -0.14] | [0.01, -0.29] | [-0.13, -0.14] |
| 3 | [-0.15, -0.14] | [0.045, -0.31] | [0.12, -0.105] |

| Quantity | Value |
|---|---|
| Disc diameter / nominal thickness | 120 mm / 1.2 mm |
| Visual spacing between discs | 3 mm |
| Table surface / stand surface / slot height | 15 / 80 / 130 mm above base origin |
| Grasp radius around marked point | 33 mm |
| Intake alignment | ±34 mm lateral, ±30 mm vertical, disc center 0–72 mm in front of slot face |
| Stack capture radius | 67 mm around stand center |
| Loading / reading / ejection | 0.45 / 3.00 / 0.35 seconds in the frame update logic |
| Drop acceleration | 9.81 m/s² downward |
| Maximum drop integration step | 0.05 seconds per update |

Edit `layouts` to try different horizontal positions. Modify the named height constants for vertical changes. Stop and restart the launcher after a source edit and reopen the page. Consider reachability and clearances when moving the fixtures.

## 7. Troubleshooting

| Symptom | Action |
|---|---|
| `AVFFrameReceiver` or `AVFAudioReceiver` appears twice | The OpenCV and PyAV packages emitted these duplicate-library warnings in this setup. Wait for the subsequent logs before treating startup as failed. |
| Startup stays at SO-101 initialization | An uncached model can take time to download. Check for Git activity before aborting. |
| Site unreachable | Confirm **Server started**, use the printed address, and check both devices are on the same network. On the Mac, `lsof -nP -iTCP:4443 -sTCP:LISTEN` shows whether the local port is listening. |
| Jaw moves but arm stays still | Hold both side grips, then move the right controller. The right index trigger only operates the gripper. |
| Drive never takes a held CD | Begin with the drive light green. Approach the slot head-on and keep the trigger held until the amber light appears. |
| Disc drops beside or below the tower | Release it directly over the green stand from above the stack. A miss can be recovered from the table. |
| Behavior looks like v1 | Confirm the terminal command uses `so101-cd-webxr-v2/so101_cds.py` and open a fresh Quest Browser tab. |
| Launcher rejects the WebXR layout | Confirm the pinned TeleopXR 1.3.5 wheel. Other releases can change the bundled identifiers and require new integration anchors. |

## 8. What would be needed for physical transfer

The current exercise teaches sequencing, controller coordination and a repeatable hand-off gesture. The disc is held by a proximity rule and stays horizontal. There are no deformable contacts, jaw-force measurements, modeled slot rollers, disc tilt or collision constraints with the furniture. The capture tolerances are for playability and do not represent the clearance of a real optical drive.

A next physical prototype would measure the real slot height, insertion pose and ejection projection, test a guide and edge-grip jaw with an expendable disc, then confirm an actual import/eject cycle on the Mac mini. A learning experiment would additionally record timestamped camera observations, measured and commanded joints, gripper commands and episode outcomes. If the experiment gets a permanent project location, record it and the outcomes in `ENTORNO_TECNICO.md`. This guide leaves that map unchanged.

## Appendix A. Complete custom source

The listings are the exact v2 release files. TeleopXR and the robot assets are fetched from the upstream locations above.

### `so101_cds.py`

SHA-256 `acba5502e5c1ebb9a6607b598d21df199b669c60bf449ca68892f7fa8bb42ad5`

```python
"""Launch TeleopXR 1.3.5 with a temporary SO-101 CD-loading practice scene."""

from importlib.metadata import version
from pathlib import Path
import shutil
import sys
import tempfile


EXPECTED_VERSION = "1.3.5"
CHUNK = Path("_next/static/chunks/6adf30beea23f5e4.js")
ENTRY = Path("_next/static/chunks/fe7193ed53599187.js")
UPDATE = "update(e,t){if(0===this.lastFpsTime"
HOOK = """update(e,t){
    const model = this.world.getSystem(CV);
    if (model) {
        globalThis.updateSO101CDScene(
            model, this.input ?? this.world.input, t,
            {Mesh: aw, BoxGeometry: aS, Material: r9, Vector: tC, Group: az, RingGeometry: sq, CylinderGeometry: sa}
        );
    }
    if(0===this.lastFpsTime"""


ROBOT_GRAB_ON_LOAD = (
    "_i.useAppStore.getState().robotSettings.distanceGrabEnabled&&"
    "(this.robotEntity.addComponent(y5),this.robotEntity.addComponent(Ed,"
    "{movementMode:En.MoveFromTarget})),"
)
ROBOT_GRAB_ON_SETTINGS_CHANGE = (
    ",i.robotSettings.distanceGrabEnabled!==a&&"
    "(a=i.robotSettings.distanceGrabEnabled,this.robotEntity))"
    "{let e=this.robotEntity.hasComponent(Ed);a&&!e?"
    "(this.robotEntity.hasComponent(y5)||this.robotEntity.addComponent(y5),"
    "this.robotEntity.addComponent(Ed,{movementMode:En.MoveFromTarget})):"
    "!a&&e&&(this.robotEntity.removeComponent(Ed),"
    "this.robotEntity.hasComponent(y5)&&this.robotEntity.removeComponent(y5))}"
)


def prepare_frontend(source, destination, script):
    shutil.copytree(source, destination)
    index = destination / "index.html"
    html = index.read_text(encoding="utf-8")
    bundle = destination / CHUNK
    javascript = bundle.read_text(encoding="utf-8")
    if javascript.count(UPDATE) != 1 or html.count("<head>") != 1:
        raise RuntimeError("The installed WebXR frontend does not match TeleopXR 1.3.5.")
    # Reserve the trigger for the jaw. Disable grabbing on the robot entity
    # at load time and when the shared Distance Grab setting changes.
    for binding in (ROBOT_GRAB_ON_LOAD, ROBOT_GRAB_ON_SETTINGS_CHANGE):
        if javascript.count(binding) != 1:
            raise RuntimeError("The SO-101 grab controls do not match TeleopXR 1.3.5.")
        javascript = javascript.replace(
            binding, "){}" if binding == ROBOT_GRAB_ON_SETTINGS_CHANGE else "", 1
        )

    # Rename both the dynamic bundle and its loader to bypass browser caches.
    entry = destination / ENTRY
    loader = entry.read_text(encoding="utf-8")
    if loader.count(CHUNK.name) != 1 or ENTRY.name not in html:
        raise RuntimeError("The expected WebXR loader does not match TeleopXR 1.3.5.")
    patched_bundle = bundle.with_name("so101-cds-v2-" + bundle.name)
    patched_entry = entry.with_name("so101-cds-v2-" + entry.name)
    patched_bundle.write_text(javascript.replace(UPDATE, HOOK), encoding="utf-8")
    patched_entry.write_text(loader.replace(bundle.name, patched_bundle.name), encoding="utf-8")
    for route in [index, *destination.glob("*.txt")]:
        content = route.read_text(encoding="utf-8")
        content = content.replace(entry.name, patched_entry.name)
        if route == index:
            content = content.replace("<head>", '<head><script src="/so101_cds.js?v=2"></script>', 1)
        route.write_text(content, encoding="utf-8")
    shutil.copyfile(script, destination / "so101_cds.js")


def main():
    if version("teleop-xr") != EXPECTED_VERSION:
        raise SystemExit(f"This demo requires teleop-xr=={EXPECTED_VERSION}.")
    import teleop_xr
    from teleop_xr.demo.__main__ import main as run_teleop

    script = Path(__file__).with_name("so101_cds.js")
    upstream = Path(teleop_xr.__file__).parent / "dist"
    with tempfile.TemporaryDirectory(prefix="so101-cds-") as directory:
        frontend = Path(directory) / "dist"
        prepare_frontend(upstream, frontend, script)
        resolve_frontend = teleop_xr._resolve_frontend_paths
        previous_argv = sys.argv
        try:
            teleop_xr._resolve_frontend_paths = lambda _: (
                str(frontend), str(frontend / "index.html"), "/", "webxr"
            )
            sys.argv = [previous_argv[0], "--mode", "ik", "--robot-class", "so101", "--no-tui"]
            run_teleop()
        finally:
            sys.argv = previous_argv
            teleop_xr._resolve_frontend_paths = resolve_frontend


if __name__ == "__main__":
    main()
```

### `so101_cds.js`

SHA-256 `511b3ed9ef040fc8ab42ff09d80119c220567696f6f1261a35ad941a02d1f36c`

```javascript
"use strict";

(() => {
    // All coordinates are meters in the robot base frame. Negative Z is forward.
    const layouts = [
        { input: [-0.13, -0.13], drive: [0, -0.30], output: [0.13, -0.13] },
        { input: [0.13, -0.14], drive: [0.01, -0.29], output: [-0.13, -0.14] },
        { input: [-0.15, -0.14], drive: [0.045, -0.31], output: [0.12, -0.105] },
    ];
    const tableHeight = 0.015;
    const tableRadius = 0.38;
    const stackHeight = 0.08;
    const radius = 0.06;
    const thickness = 0.0012;
    const displaySpacing = 0.003;
    const holdOffset = 0.046;
    const gripRadius = 0.033;
    const loadSeconds = 0.45;
    const readSeconds = 3;
    const ejectSeconds = 0.35;
    const depth = 0.13;
    const slotHeight = 0.13;
    const inputColor = 0x287bbb;
    const outputColor = 0x4ab797;
    const lights = { idle: 0x48df8f, loading: 0xf3a122, reading: 0xf3a122, ejecting: 0xf3a122, ready: 0x56b8ff };
    const scenes = new WeakMap();

    function box(types, size, color) {
        return new types.Mesh(new types.BoxGeometry(...size), new types.Material({ color }));
    }

    function cylinder(types, width, height, color) {
        return new types.Mesh(
            new types.CylinderGeometry(width, width, height, 48),
            new types.Material({ color })
        );
    }

    function discMesh(types) {
        const disc = new types.Group();
        const face = new types.Mesh(
            new types.RingGeometry(0.0075, radius, 64),
            new types.Material({ color: 0xdcdff2, side: 2 })
        );
        face.rotation.x = -Math.PI / 2;
        const band = new types.Mesh(
            new types.RingGeometry(0.0075, 0.019, 48),
            new types.Material({ color: 0x8994a9, side: 2 })
        );
        band.rotation.x = -Math.PI / 2;
        band.position.y = thickness / 2 + 0.0001;
        const rimMarker = cylinder(types, 0.007, 0.001, 0xe9a332);
        rimMarker.position.set(0, thickness, holdOffset);
        disc.add(face, band, rimMarker);
        return disc;
    }

    function buildScene(root, types, layoutIndex) {
        const layout = layouts[layoutIndex];
        const fixture = new types.Group();
        const tabletop = box(types, [2 * tableRadius, 0.03, 2 * tableRadius], 0x33465a);
        const drive = box(types, [0.15, 0.048, depth], 0xb5bfcb);
        const slot = box(types, [0.124, 0.004, 0.0015], 0x0b111a);
        const lamp = box(types, [0.008, 0.006, 0.002], lights.idle);
        const [driveX, driveZ] = layout.drive;
        const front = driveZ + depth / 2;
        drive.position.set(driveX, slotHeight - 0.008, driveZ);
        slot.position.set(driveX, slotHeight, front + 0.001);
        lamp.position.set(driveX + 0.052, slotHeight - 0.014, front + 0.002);
        const riserHeight = drive.position.y - 0.024 - tableHeight;
        const riser = box(types, [0.13, riserHeight, 0.11], 0x8190a3);
        riser.position.set(driveX, tableHeight + riserHeight / 2, driveZ);
        fixture.add(tabletop, riser, drive, slot, lamp);

        for (const [position, color] of [[layout.input, inputColor], [layout.output, outputColor]]) {
            const stand = cylinder(types, radius + 0.009, stackHeight - tableHeight, color);
            stand.position.set(position[0], (stackHeight + tableHeight) / 2, position[1]);
            fixture.add(stand);
        }
        const supply = [0, 1, 2].map((index) => {
            const mesh = discMesh(types);
            mesh.position.set(layout.input[0], stackHeight + thickness / 2 + index * displaySpacing, layout.input[1]);
            fixture.add(mesh);
            return { mesh, processed: false, falling: false, verticalSpeed: 0 };
        });
        root.add(fixture);

        return {
            fixture, root, layoutIndex, layout, lamp, supply, output: [], loose: [],
            held: null, driveDisc: null, mode: "idle", modeStart: 0, time: null,
            driveX, front, tip: new types.Vector(), target: new types.Vector(),
            loadStart: new types.Vector(), releaseTrigger: false,
        };
    }

    function setDriveMode(state, mode, time) {
        state.mode = mode;
        state.modeStart = time;
        state.lamp.material.color.setHex(lights[mode]);
    }

    function tryLoad(state, time) {
        const disc = state.held;
        if (disc.processed || state.mode !== "idle") return;
        const center = disc.mesh.position;
        const gap = center.z - state.front;
        if (Math.abs(center.x - state.driveX) > 0.034
            || Math.abs(center.y - slotHeight) > 0.03 || gap < 0 || gap > 0.072) return;

        state.loadStart.copy(center);
        state.held = null;
        state.driveDisc = disc;
        state.releaseTrigger = true;
        setDriveMode(state, "loading", time);
    }

    function advanceDrive(state, time) {
        if (state.mode === "loading") {
            const progress = Math.min(1, (time - state.modeStart) / loadSeconds);
            const center = state.driveDisc.mesh.position;
            const start = state.loadStart;
            center.set(
                start.x + (state.driveX - start.x) * progress,
                start.y + (slotHeight - start.y) * progress,
                start.z + (state.front - radius - start.z) * progress
            );
            if (progress === 1) {
                state.driveDisc.mesh.visible = false;
                setDriveMode(state, "reading", time);
            }
        }
        if (state.mode === "reading" && time - state.modeStart >= readSeconds) {
            state.driveDisc.processed = true;
            setDriveMode(state, "ejecting", time);
            state.driveDisc.mesh.visible = true;
        }
        if (state.mode === "ejecting") {
            const progress = Math.min(1, (time - state.modeStart) / ejectSeconds);
            state.driveDisc.mesh.position.z = state.front - radius + 0.105 * progress;
            if (progress === 1) setDriveMode(state, "ready", time);
        }
    }

    function tryPickUp(state, time) {
        const top = state.supply.at(-1);
        const ejected = state.mode === "ready" ? state.driveDisc : null;
        const candidates = [top, ejected, ...state.loose];
        let bestDistance = gripRadius;
        let selected = null;
        for (const disc of candidates) {
            if (!disc || disc.falling) continue;
            const rim = state.target.copy(disc.mesh.position);
            rim.z += holdOffset;
            const distance = state.tip.distanceTo(rim);
            if (distance < bestDistance) {
                bestDistance = distance;
                selected = disc;
            }
        }
        if (!selected) return;

        if (selected === top) {
            state.supply.pop();
        } else if (selected === ejected) {
            state.driveDisc = null;
            setDriveMode(state, "idle", time);
        } else {
            state.loose.splice(state.loose.indexOf(selected), 1);
        }
        state.held = selected;
    }

    function stackTop(stack) {
        return stackHeight + thickness / 2 + stack.length * displaySpacing;
    }

    function release(state) {
        const disc = state.held;
        state.held = null;
        disc.falling = true;
        disc.verticalSpeed = 0;
        state.loose.push(disc);
    }

    function advanceDroppedDiscs(state, dt) {
        for (let index = state.loose.length - 1; index >= 0; index -= 1) {
            const disc = state.loose[index];
            if (!disc.falling) continue;
            const center = disc.mesh.position;
            const previousHeight = center.y;
            disc.verticalSpeed -= 9.81 * dt;
            center.y += disc.verticalSpeed * dt;

            const stack = disc.processed ? state.output : state.supply;
            const position = disc.processed ? state.layout.output : state.layout.input;
            const top = stackTop(stack);
            const aboveStand = Math.hypot(center.x - position[0], center.z - position[1]) <= 0.067;
            if (aboveStand && previousHeight >= top - 0.015 && center.y <= top) {
                center.set(position[0], top, position[1]);
                disc.falling = false;
                disc.verticalSpeed = 0;
                stack.push(disc);
                state.loose.splice(index, 1);
            } else if (center.y <= tableHeight + thickness / 2) {
                disc.falling = false;
                disc.verticalSpeed = 0;
                center.x = Math.max(-tableRadius + radius, Math.min(tableRadius - radius, center.x));
                center.z = Math.max(-tableRadius + radius, Math.min(tableRadius - radius, center.z));
                center.y = tableHeight + thickness / 2;
            }
        }
    }

    function resetScene(root, types, layoutIndex, previous) {
        if (previous) {
            previous.fixture.removeFromParent();
            previous.fixture.traverse((object) => {
                object.geometry?.dispose();
                object.material?.dispose();
            });
        }
        return buildScene(root, types, layoutIndex);
    }

    globalThis.updateSO101CDScene = (model, input, time, types) => {
        const root = model.robotEntity?.object3D;
        const tip = model.robotModel?.links?.gripper_frame_link;
        const jaw = model.robotModel?.joints?.gripper;
        if (!root || !tip || !jaw) return;
        const left = input?.gamepads?.left?.gamepad?.buttons;
        const right = input?.gamepads?.right?.gamepad?.buttons;
        const leftTrigger = Boolean(left?.[0]?.pressed);
        const rightTrigger = Boolean(right?.[0]?.pressed);
        const anyGrip = left?.[1]?.pressed || right?.[1]?.pressed;
        let state = scenes.get(model);
        if (state?.root !== root) {
            state = resetScene(root, types, state?.layoutIndex ?? 0, state);
            scenes.set(model, state);
        }
        if (leftTrigger && !state.leftWasDown && !anyGrip && !rightTrigger && !state.held) {
            state = resetScene(root, types, (state.layoutIndex + 1) % layouts.length, state);
            scenes.set(model, state);
        }
        const dt = state.time === null ? 0 : Math.min(0.05, Math.max(0, time - state.time));
        state.time = time;
        root.worldToLocal(tip.getWorldPosition(state.tip));
        advanceDrive(state, time);

        if (!rightTrigger) state.releaseTrigger = false;
        if (rightTrigger && !state.rightWasDown && !state.held && !state.releaseTrigger) {
            tryPickUp(state, time);
        }
        if (state.held) {
            if (rightTrigger) {
                state.held.mesh.position.copy(state.tip);
                state.held.mesh.position.z -= holdOffset;
                tryLoad(state, time);
            } else {
                release(state);
            }
        }
        advanceDroppedDiscs(state, dt);
        jaw.setJointValue(rightTrigger && !state.releaseTrigger ? (state.held ? 0.25 : 0) : 1.40);
        state.leftWasDown = leftTrigger;
        state.rightWasDown = rightTrigger;
    };
})();
```


## Appendix B. Repeat the regression test

This optional test uses Node.js and Three.js 0.179.1. It supplies simulated controller buttons and tip positions to the same scene hook used in the headset. It tests the browser-side interaction logic independently of the robot IK and WebXR runtime.

In a temporary test directory, save the listing below as `test-v2.mjs`, then run:

```bash
curl -fsSL https://registry.npmjs.org/three/-/three-0.179.1.tgz -o three.tgz
tar -xzf three.tgz package/build/three.module.js package/build/three.core.js package/package.json
node ./test-v2.mjs "file://$HOME/Downloads/so101-cd-webxr-v2/so101_cds.js"
```

The path argument is a file URL. Adjust it if you extracted the package outside Downloads.

```javascript
import assert from "node:assert/strict";
import * as T from "./package/build/three.module.js";
await import(process.argv[2]);
const root = new T.Group();
root.position.set(1, 0.6, -0.8);
root.rotation.y = Math.PI / 3;
const tip = new T.Group();
root.add(tip);
const jaw = { setJointValue(value) { this.value = value; } };
const model = { robotModel: { links: { gripper_frame_link: tip }, joints: { gripper: jaw } },
    robotEntity: { object3D: root } };
const left = [{ pressed: false }, { pressed: false }];
const right = [{ pressed: false }, { pressed: false }];
const input = { gamepads: { left: { gamepad: { buttons: left } }, right: { gamepad: { buttons: right } } } };
const types = { Mesh: T.Mesh, BoxGeometry: T.BoxGeometry, Material: T.MeshBasicMaterial,
    Vector: T.Vector3, Group: T.Group, RingGeometry: T.RingGeometry, CylinderGeometry: T.CylinderGeometry };
let time = 0;
function tick(dt = 0.02) {
    time += dt;
    globalThis.updateSO101CDScene(model, input, time, types);
}
function move(x, y, z) { tip.position.set(x, y, z); tick(); }
function trigger(down) { right[0].pressed = down; tick(); }
const close = (actual, expected) => assert.ok(Math.abs(actual - expected) < 1e-8);
const original = root.position.clone();
tick();
const fixture = root.children.at(-1);
const [lamp, discs] = [fixture.children[4], fixture.children.slice(-3)];
assert.equal(discs.length, 3);

for (let cycle = 0; cycle < 2; cycle += 1) {
    const disc = discs[2 - cycle];
    const nextDisc = discs[1 - cycle];
    move(-0.13, disc.position.y, -0.13 + 0.046);
    trigger(true);
    move(0, 0.13, -0.205 + 0.046);
    assert.equal(jaw.value, 1.4);
    close(disc.position.x, 0);
    close(nextDisc.position.x, -0.13);
    assert.equal(disc.visible, true);
    assert.equal(lamp.material.color.getHex(), 0xf3a122);
    move(0.1, 0.25, 0.1);
    assert.ok(disc.position.z < -0.205);
    close(disc.position.y, 0.13);
    tick(0.5);
    assert.equal(disc.visible, false);
    tick(2.8);
    assert.equal(disc.visible, false);
    trigger(false);
    tick(0.3);
    assert.equal(disc.visible, true);
    trigger(true);
    assert.equal(jaw.value, 0);
    trigger(false);
    tick(0.36);
    assert.equal(lamp.material.color.getHex(), 0x56b8ff);
    move(0, 0.13, -0.235 + 0.045 + 0.046);
    trigger(true);
    assert.equal(lamp.material.color.getHex(), 0x48df8f);
    move(0.177, 0.24, -0.13 + 0.046);
    trigger(false);
    assert.ok(disc.position.y > 0.2);
    for (let frame = 0; frame < 60; frame += 1) tick();
    close(disc.position.x, 0.13);
    close(disc.position.y, 0.0806 + cycle * 0.003);
    assert.deepEqual(root.position, original);
}

const remaining = discs[0];
move(-0.13, remaining.position.y, -0.13 + 0.046);
trigger(true);
move(0.12, 0.21, 0.10);
trigger(false);
for (let i = 0; i < 80; i++) tick();
close(remaining.position.y, 0.0156);
move(remaining.position.x, remaining.position.y, remaining.position.z + 0.046);
trigger(true);
assert.equal(jaw.value, 0.25);
left[0].pressed = true;
tick();
assert.equal(root.children.at(-1), fixture);
left[0].pressed = false;
tick();
trigger(false);
left[0].pressed = true;
tick();
assert.notEqual(root.children.at(-1), fixture);
close(root.children.at(-1).children.at(-1).position.x, 0.13);
tick();
assert.equal(root.children.at(-1).children.at(-1).position.x, 0.13);
console.log("Passed: two consecutive cycles, single-disc pickup, read/eject timing, output, recoverable drop, layout reset.");
```
