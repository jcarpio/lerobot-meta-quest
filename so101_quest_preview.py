"""Observe TeleopXR joint targets. No hardware transport or physical control."""
from collections.abc import Mapping
from importlib.metadata import version
import inspect
import math
from pathlib import Path
import runpy
import threading
import time

# URDF values read from Jose's installed so101_new_calib.urdf on 2026-12-12.
LIMITS = {
    "shoulder_pan": (-1.91986, 1.91986),
    "shoulder_lift": (-1.74533, 1.74533),
    "elbow_flex": (-1.69, 1.69),
    "wrist_flex": (-1.65806, 1.65806),
    "wrist_roll": (-2.74385, 2.84121),
}
IDS = dict(shoulder_pan=1, shoulder_lift=2, elbow_flex=3, wrist_flex=4, wrist_roll=5)
MAX_STEP = math.radians(15)
STALE_SECONDS = 0.75


def assess(joints, previous=None):
    """Return virtual angles in degrees and preview warnings, never servo ticks."""
    if not isinstance(joints, Mapping):
        return {}, ["unexpected target format"]
    angles, warnings = {}, []
    if set(joints) != set(LIMITS):
        warnings.append("joint names differ from the expected five arm joints")
    for name, (low, high) in LIMITS.items():
        try:
            raw = joints[name]
            if isinstance(raw, (str, bytes, bool)):
                raise ValueError("not a numeric angle")
            value = float(raw)
            if not math.isfinite(value):
                raise ValueError("non-finite angle")
        except (KeyError, ValueError, TypeError, OverflowError):
            warnings.append(f"{name}: missing or invalid angle")
            continue
        angles[name] = math.degrees(value)
        if not low <= value <= high:
            warnings.append(f"{name}: outside virtual URDF limits")
        if previous is not None and name in previous:
            if abs(value - previous[name]) > MAX_STEP:
                warnings.append(f"{name}: target step exceeds 15 degrees")
    return angles, warnings


def main():
    if version("teleop-xr") != "1.3.5":
        raise SystemExit("Requires teleop-xr==1.3.5")
    scene = Path(__file__).resolve().parent.parent / "so101_cube.py"
    script = scene.with_name("so101_cube.js")
    if not scene.is_file() or not script.is_file():
        raise SystemExit("Place quest-preview inside the existing so101-cube-v2 folder.")

    from teleop_xr import Teleop
    original_publish = Teleop.publish_joint_state
    original_subscribe = Teleop.subscribe
    if not inspect.iscoroutinefunction(original_publish):
        raise SystemExit("Unexpected publish_joint_state API; nothing started.")

    lock = threading.Lock()
    state = {"last_xr": None, "last_print": 0.0, "previous": None, "status": None}
    stop = threading.Event()

    def monitored_subscribe(self, callback, *args, **kwargs):
        def observed_callback(pose, message):
            with lock:
                state["last_xr"] = time.monotonic()
            return callback(pose, message)
        return original_subscribe(self, observed_callback, *args, **kwargs)

    async def monitored_publish(self, joints, *args, **kwargs):
        now = time.monotonic()
        with lock:
            previous = state["previous"]
            last_xr = state["last_xr"]
            fresh = last_xr is not None and now - last_xr <= STALE_SECONDS
            angles, warnings = assess(joints, previous)
            if not fresh:
                warnings.append("no fresh XR input")
            state["previous"] = (
                {name: float(joints[name]) for name in LIMITS}
                if len(angles) == len(LIMITS) else None
            )
            if warnings or now - state["last_print"] >= 0.5:
                text = " | ".join(f"{name}[ID {IDS[name]}]={angle:+.1f}deg" for name, angle in angles.items())
                label = "REJECTED PREVIEW" if warnings else "VIRTUAL PREVIEW"
                print(f"{label}: {text}", flush=True)
                if warnings:
                    print("  " + "; ".join(warnings), flush=True)
                state["last_print"] = now
        # Preserve the simulation even when a preview is rejected.
        return await original_publish(self, joints, *args, **kwargs)

    def watch_input():
        while not stop.wait(0.25):
            with lock:
                last = state["last_xr"]
                status = "WAITING FOR XR" if last is None else (
                    "XR INPUT PRESENT" if time.monotonic() - last <= STALE_SECONDS else "XR INPUT STALE"
                )
                if status != state["status"]:
                    print(f"{status} — HARDWARE OUTPUT DISABLED", flush=True)
                    state["status"] = status
                    if status != "XR INPUT PRESENT":
                        state["previous"] = None

    Teleop.publish_joint_state = monitored_publish
    Teleop.subscribe = monitored_subscribe
    watcher = threading.Thread(target=watch_input, daemon=True)
    watcher.start()
    print("SIMULATION ONLY. No serial port is opened; no servo commands are sent.", flush=True)
    print("Angles use the virtual URDF reference. Physical signs and offsets are NOT validated.", flush=True)
    try:
        runpy.run_path(str(scene), run_name="__main__")
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        watcher.join(timeout=1)
        Teleop.publish_joint_state = original_publish
        Teleop.subscribe = original_subscribe
        print("Preview stopped. No hardware connection was created.", flush=True)


if __name__ == "__main__":
    main()
