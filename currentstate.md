# Terminal Chess - Current State

Date: 2026-02-17

## Completed
- Sprint 0 foundation is in place:
  - installable package scaffold via `pyproject.toml`
  - CLI entrypoint `terminal-chess` wired to `terminal_chess.cli:main`
  - module boundaries created for `cli`, `game`, `ui`, `engine`, `commands`, `domain`
  - baseline runtime config and mode flags (`hvh`, `hve`, `eve`)
  - CI workflow added at `.github/workflows/ci.yml`
- Initial gameplay scaffold exists for HvH:
  - turn loop with UCI input
  - command handling for `help`, `undo`, `resign`, `new`
  - legal move gate via `python-chess`
  - board/status rendering baseline
- Sprint 1 completed (Core HvH Gameplay):
  - board rendering supports coordinates, Unicode/ASCII pieces, and color/no-color output
  - UCI input validation and legal move enforcement integrated into game loop
  - game status display covers in-progress, check, and end-of-game outcomes
  - command flow hardened with clearer help text and robust interrupt/input-close handling
- Sprint 2 completed (Engine Modes):
  - UCI engine adapter implemented with process start/stop, handshake, readiness checks
  - Stockfish path resolution and startup validation added (`--engine-path` optional, PATH fallback)
  - engine move request/parse pipeline implemented via `position fen ...` and `bestmove`
  - HvE mode integrated (human as White), including two-ply undo policy
  - EvE mode integrated with continuous engine turns and graceful interruption
  - timeout/protocol/startup failures produce deterministic user-facing error messages
- Documentation and packaging metadata updated:
  - `README.md` added for implemented features through Sprint 2
  - package metadata now points `readme` to `README.md` in `pyproject.toml`
- Sprint 3 completed (Cross-Platform UX Hardening):
  - runtime display auto-detection added for Unicode and ANSI color fallback
  - explicit fallback flags preserved (`--ascii`, `--no-color`)
  - Windows-aware color capability checks implemented (`WT_SESSION`, `ANSICON`, `ConEmuANSI`, TERM hints)
  - prompt/help/status text improved for readability and mode-awareness
  - interrupt handling hardened for clean exits in all modes
- Sprint 4 completed (Quality and Release):
  - parser, configuration, session command/mode behavior tests expanded
  - rule-edge tests added for promotion, en passant, castling rights, and draw outcomes
  - mocked UCI engine integration test added for engine lifecycle and `bestmove` flow
  - optional real Stockfish smoke test added (guarded by `RUN_STOCKFISH_SMOKE=1`)
  - packaging metadata expanded (license/authors/classifiers/keywords)
  - install docs updated for `pip`/`pipx` and release checklist added (`RELEASE_CHECKLIST.md`)
- Post-sprint enhancement completed:
  - optional online Stockfish backend added via `--engine-backend online`
  - online engine uses `https://stockfish.online/api/s/v2.php` with throttling, 429-aware backoff, and retry-on-failure behavior
  - online request pacing is configurable with `--online-min-interval` (seconds)
  - CLI help text now includes units for depth/movetime/timeout/interval options
  - docs and tests updated for online backend and privacy note

## In Progress
- None

## Remaining vs V1 Plan
- No known Sprint 0-4 gaps remain versus the V1 plan
- Optional release execution tasks remain operational (version bump/tag/release publication)

## Validation Snapshot
- `terminal-chess --help` equivalent verified via module execution
- Source compilation checks pass
- Test modules expanded to cover renderer/session/position, config detection, and UCI integration paths
- Local virtualenv created at `.venv`; dependencies installed with `uv` (`pytest`, project editable install)
- UI rendering fix applied for bottom coordinate alignment and piece contrast on light squares
- `pytest` executed: 36 collected, 35 passed, 1 skipped (optional Stockfish smoke)
- `pytest` executed after online backend addition: 42 collected, 41 passed, 1 skipped
