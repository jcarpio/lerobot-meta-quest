# Local package validation

Date: 2026-12-12. Environment: assistant execution workspace, not Jose's MacBook.

## Offline tests

Command: python -m unittest discover -s <experiment>/quest-base -p test_guard.py
Result: 14 tests passed, zero failures/errors.
The simulated robot-owner regression confirms retaining the owner avoids premature bus closure.

## Syntax and artifact checks

- Every packaged Python file parsed successfully with ast.parse.
- node --check so101_cube.js exited 0.
- Calibration snapshot parsed as JSON.
- Relative Markdown file links were checked against actual package files.
- Original scene Python and JavaScript matched the recovered saved ZIP byte for byte.
- ZIP contents were checked for integrity and excluded bytecode caches and virtual environments.

These checks do not claim a fresh Mac/Quest run of the packaged folder or certify motor behavior.
Actual session evidence is recorded separately in confirmed-results.md.
