SO-101 Cube Practice for TeleopXR
================================

Purpose and origin
------------------
This local extension adds a 56 mm practice cube and a table to TeleopXR's
SO-101 WebXR demo. It keeps the original five-joint inverse kinematics and
animates the gripper in the headset. It uses no physical robot.
Upstream: https://github.com/qrafty-ai/teleop_xr
Package: https://pypi.org/project/teleop-xr/1.3.5/
SO-101 model: https://github.com/TheRobotStudio/SO-ARM100

Location and requirements
-------------------------
Keep so101_cube.py and so101_cube.js together in the extracted folder.
Use the MacBook Pro and the uv-managed Python 3.12 that already ran the
original demo. The Quest 3 and the Mac must share a reachable local network.
The launcher uses the installed TeleopXR 1.3.5 wheel and reuses the existing
SO-101 model cache. It copies the WebXR frontend to a temporary directory
and leaves the original package untouched.

Installation, configuration and start
-------------------------------------
Extract the ZIP. Stop the original demo with Ctrl+C to free port 4443.
Open a terminal in the extracted so101-cube-v2 folder and run:

uv run --no-project --managed-python --python 3.12 \
  --with 'teleop-xr[ik]==1.3.5' \
  --with 'pyroki @ git+https://github.com/chungmin99/pyroki.git' \
  --with 'ballpark @ git+https://github.com/chungmin99/ballpark.git' \
  python ./so101_cube.py

Use the HTTPS URL printed by the server, port 4443, in Quest Browser.
If a tab was already open, close it and open the URL in a new tab.
Enter the immersive session.

Controls
--------
Hold both side grip buttons and move the right controller to move the arm.
Release either side grip to pause without opening the jaw.
Bring the gripper tip to the orange cube. Press the right index trigger
to close and pick up the cube when it is close to the tip. If you pressed
too far away, release the trigger, align the tip, then press again.
Hold the trigger to carry the cube. Release it to open the jaw and drop
the cube. Refresh the page to reset the scene. The robot ignores the
Distance Grab toggle in this variant, so the trigger only operates the
jaw. Use the original Reset Robot Position control to recenter the
robot and table together.

Stop
----
Press Ctrl+C in the Mac terminal. Start the upstream command again to
return to the standard demo.

Verification and current status
-------------------------------
Checked the launcher against the released TeleopXR 1.3.5 wheel. Verified
the page and loader references, and checked the patched JavaScript syntax.
Exercised the interaction logic with Three.js transforms, including picking
up a nearby cube, rejecting a distant grab, carrying, releasing, falling
and resting on the tabletop. An immersive run on the user's Quest 3 remains
to be verified for this revision. Grasp and release worked on the Quest 3
in the previous revision. This revision removes the robot grab binding
both on model load and on settings changes while retaining recentering.

The virtual grasp attaches the cube when the gripper tip is within 46 mm
of its center. Release uses gravity (9.81 m/s^2), capped release velocity,
bounce and sliding friction. Grasp contact, jaw forces, cube-to-arm
collisions and full rotational dynamics are outside this first version.

Next steps
----------
Verify visibility and grasp alignment in the headset. Record the chosen
folder and headset test result in ENTORNO_TECNICO.md once available.
