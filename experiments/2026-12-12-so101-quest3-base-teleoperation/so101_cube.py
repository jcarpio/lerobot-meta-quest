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
