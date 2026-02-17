# Terminal Chess V1 - Sprint Backlog

## Backlog Function
This backlog is the execution map for the project:
- turns the spec into prioritized, testable work items
- clarifies dependencies and order of implementation
- supports sprint planning, progress tracking, and risk control

## Team Assumptions
- 1 developer
- 1-week sprints
- Story points: 1 (tiny), 2 (small), 3 (medium), 5 (large), 8 (x-large)

## Sprint 0 - Setup and Architecture (Goal: runnable skeleton)
1. [P1] Create Python package skeleton + CLI entrypoint (`terminal-chess`) - 3
2. [P1] Add dependency management (`python-chess`, test tooling) - 2
3. [P1] Define module boundaries (`cli`, `game`, `ui`, `engine`, `commands`) - 2
4. [P2] Add baseline logging/config structure - 2
5. [P1] CI test workflow (lint/test command wiring) - 3

Definition of Done:
- `terminal-chess --help` works
- tests run in CI
- codebase structure matches architecture plan

## Sprint 1 - Core HvH Gameplay (Goal: playable local game)
1. [P1] Render board in terminal with Unicode pieces - 3
2. [P1] Add colorized squares/pieces with fallback toggle - 3
3. [P1] Parse UCI move input and validate syntax - 2
4. [P1] Enforce legal moves through `python-chess` - 3
5. [P1] Implement game loop and turn handling - 3
6. [P1] Detect and display check/checkmate/stalemate/draw outcomes - 3
7. [P2] Add `help`, `resign`, `new`, `undo` commands (HvH semantics) - 3

Definition of Done:
- full HvH game can be played to completion
- illegal moves rejected cleanly
- command flow stable under normal usage

## Sprint 2 - Engine Modes (Goal: HvE and EvE complete)
1. [P1] Implement UCI engine process adapter (start/stop/handshake) - 5
2. [P1] Add Stockfish path config and startup validation - 3
3. [P1] Request/parse engine `bestmove` and apply reliably - 3
4. [P1] Implement HvE loop integration - 3
5. [P1] Implement EvE loop integration - 2
6. [P1] Implement undo policy for HvE (two-ply default) - 2
7. [P2] Handle UCI errors/timeouts with graceful messages - 3

Definition of Done:
- HvE and EvE both playable
- engine handshake failures are user-friendly
- no orphan engine processes after exit

## Sprint 3 - Cross-Platform UX Hardening (Goal: production-ready terminal behavior)
1. [P1] Add Unicode fallback to ASCII piece set - 2
2. [P1] Add color fallback/no-color mode - 2
3. [P1] Verify behavior in Windows terminal environments - 3
4. [P2] Improve prompt text, status lines, and help docs - 2
5. [P2] Add robust interrupt handling (Ctrl+C clean shutdown) - 2

Definition of Done:
- app usable on Linux/macOS/Windows
- fallback modes selected automatically or via flags
- clean exits in all supported modes

## Sprint 4 - Quality and Release (Goal: confidence + installability)
1. [P1] Unit tests for parser, commands, mode transitions - 3
2. [P1] Rule-edge tests (promotion, en passant, castling rights, draw conditions) - 5
3. [P1] Integration tests with mocked UCI engine - 3
4. [P2] Optional real Stockfish integration smoke test - 2
5. [P1] Package metadata and install docs (`pip`/`pipx`) - 2
6. [P1] Release checklist and version tagging plan - 2

Definition of Done:
- high-coverage test suite passes
- install/run docs verified from clean environment
- release candidate ready

## Risk Register (Tracked each sprint)
1. Stockfish path and platform differences
   - Mitigation: startup validation + clear error messaging + docs
2. Terminal encoding/color variability
   - Mitigation: runtime detection + explicit fallback flags
3. Engine process deadlocks/timeouts
   - Mitigation: timeout guards + deterministic cleanup

## Prioritized V1.1 Parking Lot
1. PGN/FEN import/export
2. Time controls and increment
3. SAN input support
4. Optional built-in fallback engine
