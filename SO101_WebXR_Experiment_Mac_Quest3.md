# SO-101 WebXR Teleoperation on MacBook Pro and Meta Quest 3

**Experiment record, 5–6 December 2026 (Europe/Madrid)**  
**Software baseline:** TeleopXR 1.3.5 and a uv-managed Python 3.12.11  
**Custom release:** SO101-Cube-WebXR v2

## 1. What we built and verified

The Quest 3 sends controller poses to TeleopXR on the MacBook Pro. TeleopXR calculates the five arm joint angles for an SO-101 and sends the results back to the headset for rendering. The extension adds a virtual jaw, tabletop and 56 mm practice cube. The right index trigger closes the jaw and can pick up a nearby cube. Releasing it opens the jaw and drops the cube with gravity, bounce and sliding friction.

| Milestone | Evidence or status |
|---|---|
| WebXR input on the Quest 3 | The server received headset and right-controller poses, trigger down/up events and primary-button events. |
| Virtual SO-101 with inverse kinematics | The first model load completed and the arm was visible. The working activation gesture requires both side grips. |
| v1 cube scene | The user reported picking up and dropping the cube in the headset. The trigger could also move or scale the entire model. |
| v2 trigger conflict fix | The v2 archive was extracted successfully on the Mac. The patched frontend, retained recenter handler and cube logic were checked outside the headset. An explicit headset retest of the v2 trigger fix is still pending. |
| Headset recording | The user reported recording a video. |
| Web casting to the Mac | Meta documents the feature. Casting this session has not yet been tested. |
| Physical arm and training | This was a virtual experiment. Physical control, dataset recording and transfer to the real SO-101 are future work. |

## 2. Environment, source and file layout

- **Host:** Jose's MacBook Pro, macOS 26.2, build 25C56.
- **Headset:** Meta Quest 3, Quest Browser and both Touch controllers.
- **Tools already present:** Homebrew Python 3.13 at `/opt/homebrew/bin/python3.13`, `uv` at `/opt/homebrew/bin/uv`, and Git from Xcode Command Line Tools.
- **Working interpreter:** Python 3.12.11 managed by `uv`. The Homebrew interpreter was neither reinstalled nor repaired.
- **Network:** The laptop and headset need to reach each other on the local network. The server bound to `0.0.0.0:4443` and printed `https://192.168.1.109:4443` during this session. Use the current printed address when the LAN IP changes.
- **Upstream:** [TeleopXR](https://github.com/qrafty-ai/teleop_xr), [pinned PyPI wheel](https://pypi.org/project/teleop-xr/1.3.5/) and [SO-ARM100/SO-101 robot assets](https://github.com/TheRobotStudio/SO-ARM100).
- **Custom launchers on the Mac:** `$HOME/Downloads/so101-cube/` for v1 and `$HOME/Downloads/so101-cube-v2/` for v2. Both folders contain `README.txt`, `so101_cube.py` and `so101_cube.js`.
- **Observed model cache:** `$HOME/.cache/ram/repos/SO-ARM100_d243ed9d30a5`. This is a cache path reported by this run. The launcher does not hard-code it.
- **Runtime files:** `uv` manages Python and dependencies outside the project. The launcher copies the installed frontend to a temporary directory for each run. Its changes stay out of the installed TeleopXR wheel.
- **Environment map:** Record the experiment location and latest verified status in `ENTORNO_TECNICO.md` when available. The map was not edited.

## 3. Reproduce the setup on the Mac

### 3.1 Check Python and reproduce the original diagnosis

Run these in macOS Terminal.

```bash
python3 --version
command -v python3.12 python3.13 python3.14 uv
/usr/bin/sw_vers
```

The first attempt used `python -m pip install teleop-xr`. The shell returned `zsh: command not found: python`. On this Mac `python3` existed and reported **3.15.2**, while `python3.13` and `uv` were available under `/opt/homebrew/bin`.

The following check reproduced the Homebrew Python issue in isolation.

```bash
/opt/homebrew/bin/python3.13 -I -c 'import sys, platform; print(sys.version); print(platform.mac_ver())'
```

Python 3.13.18 executed the code, but `platform.mac_ver()` returned `('', ('', '', ''), '')`. The system's `sw_vers` still reported macOS 26.2. The exact reason for the discrepancy was not established. `uv` rejected that interpreter while inspecting it. Selecting a managed Python 3.12 resolved the demo launch.

### 3.2 Verify WebXR input before loading a model

```bash
uv run --no-project --managed-python --python 3.12 \
  --with 'teleop-xr==1.3.5' \
  python -m teleop_xr.demo --mode teleop
```

`uv run` prepares an isolated execution environment. `--no-project` avoids using a surrounding project environment. Open the printed HTTPS address in Quest Browser, enter the immersive session and move the headset and controllers. Press the right index trigger and verify that the terminal shows pose values and down/up events. This stage reports `"robot_vis": null`; controller data alone does not display an arm. Stop the process with **Ctrl+C**.

The Immersive Web working group's public [controller test](https://immersive-web.github.io/webxr-samples/controller-state.html) is another way to check browser input independently of the Mac server.

### 3.3 Verify the upstream virtual SO-101

```bash
uv run --no-project --managed-python --python 3.12 \
  --with 'teleop-xr[ik]==1.3.5' \
  --with 'pyroki @ git+https://github.com/chungmin99/pyroki.git' \
  --with 'ballpark @ git+https://github.com/chungmin99/ballpark.git' \
  python -m teleop_xr.demo --mode ik --robot-class so101 --no-tui
```

`--mode ik` enables inverse kinematics. `--robot-class so101` selects the robot; the default IK robot in this release is Unitree H1. The direct Git requirements supply Pyroki and Ballpark, and Pyroki resolves JAXLS transitively. The first run reported the following Git revisions. The commands shown here match the working procedure; their unpinned Git references may resolve differently on a fresh machine.

| Package | Revision observed |
|---|---|
| Pyroki | `388e43e1fc0d0ee382968d3dd72970fd62a0450c` |
| Ballpark | `0069623c5201c5caecb231c35bec7771249ee786` |
| JAXLS | `50a58be88c5ef74532f09e3f55268b4f02c490e3` |

`--no-tui` prints sequential logs. This made the initial model loading stage visible. The line `Starting TeleopXR Demo in IK mode` announces initialization; wait for `Server started` before connecting the headset. Model loading fetches the robot repository, including `Simulation/SO101/so101_new_calib.urdf` and its meshes. The first clone ran without showing progress in the demo terminal. A separate terminal confirmed that `git clone` and `git index-pack` were active and that the cache grew from 128.4 to 144.4 MiB in ten seconds.

Reopen the HTTPS address in Quest Browser. Squeeze **both side grips** with your middle fingers and move the right controller to move the arm. Release either grip to pause. The pose is relative to the instant both grips engage, so you can reposition your hands before re-engaging. The stock SO-101 demo keeps the jaw fixed in its IK model.

### 3.4 Launch the v2 cube extension

Stop the previous server with **Ctrl+C**. With the v2 ZIP in Downloads, run:

```bash
unzip -n "$HOME/Downloads/SO101-Cube-WebXR-v2.zip" -d "$HOME/Downloads"
```

The command creates or populates `so101-cube-v2` and skips files already present. The original v1 archive extracted into `so101-cube`; v2 stays in its own folder.

```bash
uv run --no-project --managed-python --python 3.12 \
  --with 'teleop-xr[ik]==1.3.5' \
  --with 'pyroki @ git+https://github.com/chungmin99/pyroki.git' \
  --with 'ballpark @ git+https://github.com/chungmin99/ballpark.git' \
  python "$HOME/Downloads/so101-cube-v2/so101_cube.py"
```

Wait for `Server started`. Close the previous Quest Browser tab, open the printed URL in a new tab and enter the immersive session. The tabletop and orange cube appear next to the virtual arm when the robot model is loaded. On the Mac, **Ctrl+C** stops the experiment. To return to the stock demo, run the command in §3.3.

## 4. Controls and acceptance test

| Input | Result |
|---|---|
| Hold both side grips and move the right controller | Move the SO-101 end effector through inverse kinematics. |
| Release either side grip | Pause arm movement. Re-engage from a comfortable controller pose. |
| Press the right index trigger | Close the virtual jaw. A new press acquires the cube when its center is within 46 mm of the URDF gripper frame. |
| Keep the right index trigger pressed | Keep holding the cube while moving the arm. |
| Release the right index trigger | Open the jaw, release the cube and start free motion. |
| **Reset Robot Position** | Recenter the model and tabletop together. |
| Reload the page | Recreate the local cube scene. |

To verify v2, aim at the robot and squeeze the right index trigger. Confirm that the jaw closes while the tabletop and robot base stay in place. Bring the end effector near the cube, release the trigger if needed and press again. Lift the cube, release the trigger and watch it fall and settle. Repeating the test with the headset's `Distance Grab` preference enabled checks the settings-change path as well.

## 5. What the extension changes

### 5.1 Data path and ownership

```mermaid
flowchart LR
    Quest["Quest poses and buttons"] --> Mac["TeleopXR IK on the Mac"]
    Mac --> Joints["Arm joint states"]
    Joints --> Scene["Quest robot renderer"]
    Quest --> Cube["Browser jaw and cube simulation"]
    Cube --> Scene
```

The Mac calculates the arm joint configuration. The browser animates the jaw and simulates the cube. Cube state is per browser session and does not travel through the arm joint stream. The browser uses the stock `gripper_frame_link` as its grasp reference and the original URDF's `gripper` joint as the visual actuator. The visual jaw angle leaves the five-axis IK model unchanged.

### 5.2 Python launcher and frontend integration

`so101_cube.py` requires exactly TeleopXR 1.3.5. It handles the frontend adaptation before running the normal `teleop_xr.demo` entry point:

1. Copy the installed wheel's `dist` directory to a temporary directory.
2. Check release-specific identifiers in the bundled JavaScript and HTML, failing with an explicit error if the layout changed.
3. Insert a call in the WebXR controller update loop. It passes the existing robot model, controller input, frame time and Three.js classes to the extension.
4. Insert an extension script tag before the bundled application starts.
5. Rename the modified dynamic bundle and its loader. Update their references in the page and route payloads so the headset can fetch the revised files instead of reusing the v1 URLs.
6. Redirect TeleopXR's frontend resolver to the staged directory and start the upstream demo in `ik` mode for `so101`. Restore the resolver and arguments when the launcher exits.

This approach uses the frontend already shipped in the pinned wheel. The launcher depends on the exact build because the hook references minified class names. A new TeleopXR wheel needs the anchor strings, the URDF names and the controller loop checked again.

### 5.3 v2 trigger routing

The v1 scene worked, but the upstream `Distance Grab` feature could register a draggable robot entity. When enabled, the same right trigger used by our jaw logic could move or scale the whole model. The immediate workaround in v1 is to turn off **Distance Grab** in the robot settings.

Version 2 removes the two places where the upstream frontend attaches those interaction components to the **robot entity**: initial load and subsequent settings changes. It retains the recentering action, visibility, axes settings and the original arm control gesture. The jaw still reads the right controller's index-trigger button directly. Since the cube and table are attached to the robot's scene root, an intentional recenter moves all three together.

### 5.4 Cube physics

| Parameter | Value or behavior |
|---|---|
| Cube edge | 0.056 m |
| Table dimensions | 0.68 × 0.03 × 0.68 m |
| Tabletop height relative to the scene root | 0.015 m |
| Grasp threshold | 0.046 m from cube center to gripper frame |
| Visual jaw targets | 1.40 rad open, 0 rad closed, 0.52 rad when holding |
| Gravity | 9.81 m/s² downward |
| Release velocity | Estimated from successive held poses, capped at 1.7 m/s |
| Normal restitution | 0.26 for impacts above the low-speed cutoff |
| Sliding resistance | Exponential damping applied on contact |
| Frame integration | Clamp elapsed time to 0.05 s and subdivide free-body motion to at most 1/120 s per step |

Pickup attaches the cube to the gripper pose and preserves a relative orientation offset. Free motion integrates gravity and tests the tabletop or lower support level. Near rest, the cube returns to an upright pose. The browser simulation supports a simple pick–lift–drop exercise. Jaw forces, frictional grasp closure, arm collisions, and full rotational and edge-contact dynamics would need a rigid-body simulator.

## 6. Troubleshooting from the actual session

| Symptom | Check or action |
|---|---|
| `zsh: command not found: python` | Check `python3 --version`; use the `uv` command with the managed interpreter. |
| `platform.mac_ver() returned an empty value` | Confirm with the isolated interpreter check in §3.1. Use managed Python 3.12 rather than replacing Homebrew Python. |
| `>>>` after launching the script | Python started interactively because the script path was missing. Press **Ctrl+D** and run the complete v2 command. |
| Duplicate `AVFFrameReceiver` / `AVFAudioReceiver` | Both `cv2` and `av` bundled an FFmpeg device library. The warnings appeared even during the verified working input demo. Continue reading the logs for an actual exit or startup failure. |
| Only `Initializing SO101Robot` appears | First run may still be fetching assets. Check Git activity and the cache size before interrupting. |
| Quest Browser says the site is unreachable | Confirm `Server started`, use the current printed address and check the LAN. Probe the port on the Mac with `lsof`. |
| Only controller state appears | The input-only mode has no robot visualization. Start the SO-101 IK demo or the cube launcher. |
| Arm visible but joints appear frozen | Hold **both** side grips and move the right controller. Pulling only the index trigger operates the custom jaw. |
| Trigger moves the robot base | Disable **Distance Grab** in v1 or use the v2 launcher and reopen the page in a fresh tab. |
| `KeyboardInterrupt` after Ctrl+C | This records a manual stop. Check the preceding lines if diagnosing why the process had not become ready. |

Useful checks in a second Mac terminal:

```bash
lsof -nP -iTCP:4443 -sTCP:LISTEN
ps -axo pid,ppid,etime,%cpu,command | grep -E '[t]eleop_xr.demo|[s]o101_cube.py|[g]it.*(clone|fetch|remote-https|index-pack)'
du -sk "$HOME/.cache/ram/repos/SO-ARM100_d243ed9d30a5"
```

A listening socket shows the host opened the port. It does not confirm that Quest Browser can reach it. A growing cache shows progress even if the demo terminal is quiet.

## 7. Record or watch the headset on the Mac

### Record inside the Quest

With the immersive demo open, briefly press the Meta button on the right controller. Use the video capture control in the system menu, start recording, and return to the demo. Stop recording from the same system controls. The clip is available in the Quest Gallery. The capture indicator shows when recording is active. The controller shortcut also uses the right index trigger, so the system menu is simpler with this gripper control scheme.

### Cast the live view to the Mac

1. On the Mac, open [Meta's casting page](https://horizon.meta.com/casting) and sign in with the same Meta account used on the headset. Keep both devices on the same Wi-Fi network.
2. On the Quest, press the Meta button. Select the status bar at the top of the Navigator to open Quick Controls.
3. Choose **Cast**, then **Web** and **Next**. Select **Computer** and confirm if that prompt appears.
4. Return to the immersive robot demo. The Mac browser tab is the spectator view. Start or stop the robot server from the Mac terminal independently of the cast.
5. To stop the cast, open Quest Quick Controls again and use **Stop casting**.

The casting page receives the headset's view. The local TeleopXR page serves the experiment to the headset. If casting fails, first check the Meta account and Wi-Fi network on both devices. In passthrough mode the cast can include the room. A short test will show how the current headset software captures this specific WebXR session.

References: [Meta casting guide](https://www.meta.com/help/quest/192719842695017/), [casting troubleshooting](https://www.meta.com/help/quest/214966974548157/), [mixed reality capture](https://www.meta.com/help/quest/882356143198485/) and [Meta developer recording instructions](https://developers.meta.com/vr/resources/playtest-feedback-best-practices/).

## 8. Next experiment with the physical SO-101

The recorded headset video is useful for reviewing the task. A training run based on [LeRobot and ACT](https://huggingface.co/docs/lerobot/en/act) would need synchronized observations and actions. A practical first dataset would use one physical arm, a fixed camera and the same 56 mm cube. Record the camera frames, measured joint positions, commanded joint targets and gripper value with timestamps and episode boundaries. Vary the starting cube pose and evaluate on positions held out of training. The proximity-based simulated grasp can help rehearse the operator workflow. Real demonstrations would capture the contact and alignment that the virtual model simplifies. See [LeRobot's real-world imitation learning workflow](https://huggingface.co/docs/lerobot/en/il_robots).

## 9. Complete custom source

The listings below are the exact files included in the v2 archive. Save them side by side to use §3.4 without the ZIP. Upstream files and robot assets are fetched through their original distribution paths.

### `so101_cube.py`

```python
"""Launch TeleopXR 1.3.5 with a temporary SO-101 cube practice scene."""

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
        globalThis.updateSO101Cube(
            model, this.input ?? this.world.input, t,
            {Mesh: aw, BoxGeometry: aS, Material: r9, Vector: tC, Quaternion: t_}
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
    patched_bundle = bundle.with_name("so101-cube-v2-" + bundle.name)
    patched_entry = entry.with_name("so101-cube-v2-" + entry.name)
    patched_bundle.write_text(javascript.replace(UPDATE, HOOK), encoding="utf-8")
    patched_entry.write_text(loader.replace(bundle.name, patched_bundle.name), encoding="utf-8")
    for route in [index, *destination.glob("*.txt")]:
        content = route.read_text(encoding="utf-8")
        content = content.replace(entry.name, patched_entry.name)
        if route == index:
            content = content.replace("<head>", '<head><script src="/so101_cube.js"></script>', 1)
        route.write_text(content, encoding="utf-8")
    shutil.copyfile(script, destination / "so101_cube.js")


def main():
    if version("teleop-xr") != EXPECTED_VERSION:
        raise SystemExit(f"This demo requires teleop-xr=={EXPECTED_VERSION}.")
    import teleop_xr
    from teleop_xr.demo.__main__ import main as run_teleop

    script = Path(__file__).with_name("so101_cube.js")
    upstream = Path(teleop_xr.__file__).parent / "dist"
    with tempfile.TemporaryDirectory(prefix="so101-cube-") as directory:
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

### `so101_cube.js`

```javascript
"use strict";

(() => {
    const cubeSize = 0.056;
    const halfSize = cubeSize / 2;
    const tabletop = 0.015;
    const tableRadius = 0.34;
    const gravity = 9.81;
    const restitution = 0.26;
    const states = new WeakMap();

    function box(types, size, color) {
        const { Mesh, BoxGeometry, Material } = types;
        return new Mesh(new BoxGeometry(...size), new Material({ color }));
    }

    function createState(root, tip, types, time) {
        const { Vector, Quaternion } = types;
        const table = box(types, [2 * tableRadius, 0.03, 2 * tableRadius], 0x426078);
        const cube = box(types, [cubeSize, cubeSize, cubeSize], 0xf6a623);
        // Dark inset makes wrist rotation and the cube's orientation visible.
        const marker = box(types, [0.031, 0.001, 0.031], 0x472908);
        marker.position.y = halfSize + 0.0005;
        cube.add(marker);
        const position = root.worldToLocal(tip.getWorldPosition(new Vector()));
        position.y = tabletop + halfSize;
        const distance = Math.hypot(position.x, position.z);
        if (distance < 0.08) {
            position.set(0.16, position.y, 0);
        } else {
            const scale = Math.min(0.22, Math.max(0.13, distance)) / distance;
            position.x *= scale;
            position.z *= scale;
        }
        cube.position.copy(position);
        root.add(table, cube);
        return {
            table, cube, time, held: false, triggerWasDown: false,
            velocity: new Vector(), previous: new Vector(), target: new Vector(),
            orientation: new Quaternion(), inverse: new Quaternion(),
            gripOffset: new Quaternion(), axes: new Vector(), upright: new Quaternion(),
        };
    }

    // One free cube. The table and ground provide vertical contact and friction.
    function stepFreeBody(state, dt) {
        const { cube, velocity, axes, upright } = state;
        const count = Math.max(1, Math.ceil(dt * 120));
        const step = dt / count;
        for (let index = 0; index < count; index += 1) {
            velocity.y -= gravity * step;
            cube.position.addScaledVector(velocity, step);
            // The projected half-height keeps a tilted cube above the support.
            axes.set(0, 1, 0).applyQuaternion(upright.copy(cube.quaternion).invert());
            const height = halfSize * (Math.abs(axes.x) + Math.abs(axes.y) + Math.abs(axes.z));
            const overTable = Math.max(Math.abs(cube.position.x), Math.abs(cube.position.z))
                <= tableRadius + halfSize;
            const onTable = overTable && cube.position.y + height >= tabletop;
            const surface = onTable ? tabletop : -0.65;
            if (velocity.y <= 0 && cube.position.y - height <= surface) {
                cube.position.y = surface + height;
                velocity.y = velocity.y < -0.3 ? -velocity.y * restitution : 0;
                const drag = Math.exp(-13 * step);
                velocity.x *= drag;
                velocity.z *= drag;
                if (velocity.y === 0) {
                    cube.quaternion.identity();
                    cube.position.y = surface + halfSize;
                }
            }
        }
    }

    globalThis.updateSO101Cube = (model, input, time, types) => {
        const robot = model.robotModel;
        const root = model.robotEntity?.object3D;
        const tip = robot?.links?.gripper_frame_link;
        const jaw = robot?.joints?.gripper;
        if (!root || !tip || !jaw) return;
        let state = states.get(model);
        if (state?.root !== root) {
            state?.table.removeFromParent();
            state?.cube.removeFromParent();
            state = createState(root, tip, types, time);
            state.root = root;
            states.set(model, state);
        }
        const { cube, target, previous, velocity, orientation, inverse, gripOffset } = state;
        const dt = Math.min(0.05, Math.max(0, time - state.time));
        state.time = time;
        const triggerDown = Boolean(input?.gamepads?.right?.gamepad?.buttons?.[0]?.pressed);
        root.worldToLocal(tip.getWorldPosition(target));
        root.getWorldQuaternion(inverse).invert();
        tip.getWorldQuaternion(orientation).premultiply(inverse);

        if (triggerDown && !state.triggerWasDown && cube.position.distanceTo(target) <= 0.046) {
            state.held = true;
            previous.copy(cube.position);
            velocity.set(0, 0, 0);
            gripOffset.copy(orientation).invert().multiply(cube.quaternion);
        }
        if (!triggerDown) state.held = false;
        state.triggerWasDown = triggerDown;
        jaw.setJointValue(triggerDown ? (state.held ? 0.52 : 0) : 1.40);

        if (state.held) {
            cube.position.copy(target);
            cube.quaternion.copy(orientation).multiply(gripOffset);
            if (dt > 0) velocity.subVectors(cube.position, previous).multiplyScalar(1 / dt).clampLength(0, 1.7);
            previous.copy(cube.position);
        } else if (dt > 0) {
            stepFreeBody(state, dt);
        }
    };
})();
```

## Appendix A. Changes from v1 to v2

The JavaScript simulation file is identical in both releases. The launcher diff below shows the trigger routing correction and the revised frontend URLs.

```diff
--- v1/so101_cube.py
+++ v2/so101_cube.py
@@ -22,6 +22,22 @@
     if(0===this.lastFpsTime"""
 
 
+ROBOT_GRAB_ON_LOAD = (
+    "_i.useAppStore.getState().robotSettings.distanceGrabEnabled&&"
+    "(this.robotEntity.addComponent(y5),this.robotEntity.addComponent(Ed,"
+    "{movementMode:En.MoveFromTarget})),"
+)
+ROBOT_GRAB_ON_SETTINGS_CHANGE = (
+    ",i.robotSettings.distanceGrabEnabled!==a&&"
+    "(a=i.robotSettings.distanceGrabEnabled,this.robotEntity))"
+    "{let e=this.robotEntity.hasComponent(Ed);a&&!e?"
+    "(this.robotEntity.hasComponent(y5)||this.robotEntity.addComponent(y5),"
+    "this.robotEntity.addComponent(Ed,{movementMode:En.MoveFromTarget})):"
+    "!a&&e&&(this.robotEntity.removeComponent(Ed),"
+    "this.robotEntity.hasComponent(y5)&&this.robotEntity.removeComponent(y5))}"
+)
+
+
 def prepare_frontend(source, destination, script):
     shutil.copytree(source, destination)
     index = destination / "index.html"
@@ -30,13 +46,22 @@
     javascript = bundle.read_text(encoding="utf-8")
     if javascript.count(UPDATE) != 1 or html.count("<head>") != 1:
         raise RuntimeError("The installed WebXR frontend does not match TeleopXR 1.3.5.")
+    # Reserve the trigger for the jaw. Disable grabbing on the robot entity
+    # at load time and when the shared Distance Grab setting changes.
+    for binding in (ROBOT_GRAB_ON_LOAD, ROBOT_GRAB_ON_SETTINGS_CHANGE):
+        if javascript.count(binding) != 1:
+            raise RuntimeError("The SO-101 grab controls do not match TeleopXR 1.3.5.")
+        javascript = javascript.replace(
+            binding, "){}" if binding == ROBOT_GRAB_ON_SETTINGS_CHANGE else "", 1
+        )
+
     # Rename both the dynamic bundle and its loader to bypass browser caches.
     entry = destination / ENTRY
     loader = entry.read_text(encoding="utf-8")
     if loader.count(CHUNK.name) != 1 or ENTRY.name not in html:
         raise RuntimeError("The expected WebXR loader does not match TeleopXR 1.3.5.")
-    patched_bundle = bundle.with_name("so101-cube-" + bundle.name)
-    patched_entry = entry.with_name("so101-cube-" + entry.name)
+    patched_bundle = bundle.with_name("so101-cube-v2-" + bundle.name)
+    patched_entry = entry.with_name("so101-cube-v2-" + entry.name)
     patched_bundle.write_text(javascript.replace(UPDATE, HOOK), encoding="utf-8")
     patched_entry.write_text(loader.replace(bundle.name, patched_bundle.name), encoding="utf-8")
     for route in [index, *destination.glob("*.txt")]:
```
