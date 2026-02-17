# Terminal Chess V1 - Project Specification and Implementation Plan

## 1) Product Goal
Build an installable Python terminal chess application with robust rule correctness, command-driven interaction, and optional engine play via external Stockfish.

## 2) Scope (V1)

### Included
- Python CLI app (installable package)
- Game modes:
  - Human vs Human
  - Human vs Engine
  - Engine vs Engine
- Full official chess rule enforcement (via chess library)
- Unicode + color board rendering with fallbacks
- Move input format: UCI (`e2e4`, `e7e8q`)
- Commands:
  - `help`
  - `undo`
  - `resign`
  - `new`
- External UCI engine integration (Stockfish)
- Cross-platform support (Linux/macOS/Windows)
- High test coverage (unit + integration + edge cases)

### Excluded (for V1)
- Time controls/chess clocks
- Save/load persistence (PGN/FEN/autosave)

## 3) Technical Decisions
- Language/runtime: Python
- Rules/board state library: `python-chess`
- Engine protocol: UCI
- Engine backend: external Stockfish executable
- Packaging: installable package (pip/pipx entrypoint)

## 4) Functional Requirements
1. CLI startup supports mode selection (`hvh`, `hve`, `eve`).
2. Board is rendered each turn with side-to-move, move number, and game status.
3. User move entry accepts UCI and rejects illegal syntax/illegal moves with clear feedback.
4. All legal chess rules are enforced (castling, en passant, promotion, checks, mate/stalemate, draw outcomes).
5. Engine can be configured (path + depth or movetime).
6. Undo semantics:
   - HvH: undo one ply
   - HvE: undo two plies by default
7. `resign`, `new`, and `help` are available during gameplay.
8. Graceful handling for missing engine, bad UCI responses, or process timeouts.

## 5) Non-Functional Requirements
- Reliable cross-platform terminal behavior
- Unicode/color fallback to ASCII/no-color when unsupported
- Deterministic error handling and clean exits
- Good testability via separable modules
- Install and run from command line entrypoint (`terminal-chess`)

## 6) Proposed Architecture
- `cli.py`: argument parsing and app bootstrap
- `game/session.py`: game loop and turn orchestration
- `domain/position.py`: wrapper around `python-chess` state/move operations
- `engine/uci.py`: engine process lifecycle + UCI messaging
- `ui/render.py`: board/status rendering and fallback logic
- `commands/parser.py`: parse move input vs command tokens
- `config.py`: runtime configuration and defaults
- `tests/`: unit and integration suites

## 7) Implementation Plan (Phases)

### Phase 1: Foundation
- Initialize package structure and entrypoint
- Add dependencies and test framework
- Define config model and mode flags
- Add basic CLI command skeleton

### Phase 2: Core Gameplay (HvH)
- Implement board rendering
- Implement UCI move parsing + legality gate
- Add turn loop and game-end detection
- Add `help`, `new`, `resign`, `undo`

### Phase 3: Engine Integration (HvE/EvE)
- Implement UCI adapter with process management
- Add engine move requests and move application
- Add failure handling (timeouts, invalid responses)
- Add engine configuration options

### Phase 4: UX + Compatibility
- Unicode/color detection and fallback behavior
- Improve prompt/error/status wording
- Validate Windows terminal behavior and ANSI fallback

### Phase 5: Testing + Release Readiness
- Expand edge-case tests for rules and commands
- Integration tests with mock engine and optional real Stockfish
- Packaging validation (`pip install`, `pipx install`)
- Final documentation and usage examples

## 8) Testing Strategy
- Unit tests:
  - command parser
  - move-validation wrappers
  - undo logic by mode
  - config validation
- Integration tests:
  - complete HvH games from scripted moves
  - HvE and EvE with mocked engine responses
- Contract tests:
  - UCI handshake and `bestmove` parse correctness
- Compatibility tests:
  - color/unicode fallback behavior across platforms

## 9) Acceptance Criteria
- CLI installs and launches cleanly
- All three modes are playable end-to-end
- Illegal inputs never mutate state
- Full chess legality is enforced
- Engine integration works with Stockfish or fails gracefully
- Core commands function correctly
- High-confidence test suite passes
