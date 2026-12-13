# Repository integration and publication state

## Current state

Prepared folder: experiments/2026-12-12-so101-quest3-base-teleoperation/.
Destination repository: not yet confirmed.
Remote commit: not yet created or verified.

The assistant's execution environment has gh installed but no authenticated GitHub session. No token is requested in chat and none is included in this package. This limitation does not establish whether Jose's MacBook has a working gh/Git session; that must be checked on that actual machine if used for upload.

The user requested uploading the experiment to GitHub. Once the repository is identified, review its organization and root documentation before choosing the final folder and publishing. Do not invent a repository, make an existing repository public, force-push, or include unrelated local changes.

## Intended contents

Commit the source files, markdown/text documentation, input requirements, offline tests and curated evidence. Exclude __pycache__, .venv, .DS_Store, caches, personal full terminal history, credentials, screenshots not explicitly requested, model binary assets and old ZIPs. The snapshot JSON is specific to this arm and is evidence, not an installer.

Retain the upstream scene README as ORIGINAL_CUBE_README.txt and preserve the selected repository's root README. Add a short link from that root README to the new experiment folder after reading its existing organization. If the repository already has a root README.txt, update it consistently; if not, follow Jose's root README.txt convention without duplicating or contradicting the original project documentation.

No new license file has been added. Confirm repository and upstream licensing before granting permissions beyond existing licenses. The dependency URLs provide provenance; this archive does not bundle upstream robot meshes or third-party packages.

## Suggested commit description

Title: Document SO-101 Quest 3 base-only teleoperation experiment

Body:
Add the cube scene, diagnostic preview, explicitly armed base-only bridge and
offline tests under a dated experiment folder. Record servo setup, calibration,
the unresolved shoulder incident and corrections, and the first visually
confirmed physical base movement from Quest input (about 1.93 degrees).

Validation: 14 offline guard/contract tests; Python and JavaScript syntax checks;
curated Mac/Quest runtime evidence. Default remains dry run. The live base trial
reported envelope disarm and torque-off. Full-arm control is not implemented.

Do not use this text to claim a push happened; fill repository and commit above after verifying them.

## Mac technical-map entry to apply after confirming a checkout

```text
SO-101 Quest 3 base experiment
Repository: <confirmed URL>
Checkout: <verified Mac path>
Experiment folder: experiments/2026-12-12-so101-quest3-base-teleoperation
Existing session folder retained: /Users/jose/Downloads/so101-cube-v2
Purpose: Quest input to a deliberately armed physical base joint only.
Runtime: uv-managed Python 3.12.11; TeleopXR 1.3.5;
LeRobot 0.7.1 and rustypot 1.16.0 for hardware mode.
Start: commands in experiment README.txt, default dry run with 12 V off.
Stop: release grip or STOP; Ctrl+C; confirm base torque off; disconnect 12 V.
Verified: encoder changed 2024 to 2046, visual movement confirmed;
command-envelope disarm and torque-off reported.
Unresolved: shoulder incident; no full-arm forwarding.
```

This entry has not been written to /Users/jose/Documents/ChatGPT/ENTORNO_TECNICO.md. Preserve other map entries and update its review date only when the actual edit is made.
