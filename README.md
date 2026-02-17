# Terminal Chess

Terminal Chess is a Python CLI app for playing chess in your terminal, with human and engine game modes.

This README covers features implemented through **Sprint 4**.

## Implemented Features (Through Sprint 4)

- Installable Python package with CLI entrypoint: `terminal-chess`
- Game modes:
  - `hvh` (Human vs Human)
  - `hve` (Human vs Engine; human plays White)
  - `eve` (Engine vs Engine)
- Full move legality enforcement through `python-chess`
- UCI move input (examples: `e2e4`, `g1f3`, `e7e8q`)
- In-game commands:
  - `help`
  - `undo`
  - `resign`
  - `new`
- HvE undo semantics: undoes two ply by default
- Terminal board rendering:
  - Unicode pieces with automatic ASCII fallback when Unicode is not supported
  - ANSI colors with automatic no-color fallback in unsupported terminals
  - explicit display overrides: `--ascii`, `--no-color`
  - rank/file coordinates
  - turn-aware prompt (`white>`, `black>`)
- UCI engine integration (Stockfish compatible):
  - process start/stop
  - UCI handshake (`uci`, `isready`)
  - move requests via `bestmove`
  - timeout and protocol error handling
- Online Stockfish API backend via `https://stockfish.online/`
  - select with `--engine-backend online`
  - retries on API failure before ending the game
- Test suite coverage for parser, CLI config, position logic, rendering, session flow, and core engine parsing
 - Test suite coverage for parser, CLI config, command behavior by mode, rule-edge cases, rendering, session flow, and UCI integration

## Requirements

- Python 3.10+
- `stockfish` available in PATH for engine modes, or provide explicit path with `--engine-path`

## Installation

### Option A: pip (system/user install)

```bash
python -m pip install terminal-chess
terminal-chess --help
```

### Option B: pipx (isolated app install)

```bash
pipx install terminal-chess
terminal-chess --help
```

### Option C: Local editable development install

```bash
python -m venv .venv
.venv/bin/python -m pip install -e .
```

### Option D: Using `uv` (recommended for local dev)

```bash
uv venv
./.venv/bin/uv pip install -e .
```

## CLI Usage

```bash
terminal-chess --help
```

Or, without installing the script globally:

```bash
PYTHONPATH=src python -m terminal_chess.cli --help
```

### Important options

- `--mode {hvh,hve,eve}`: select game mode
- `--engine-path PATH`: path to Stockfish executable
- `--engine-backend {local,online}`: choose local UCI binary or online API backend
- `--engine-depth N`: fixed search depth
- `--engine-movetime MS`: fixed thinking time per move in milliseconds
- `--engine-timeout SECONDS`: engine response timeout
- `--online-min-interval SECONDS`: minimum delay between online API move requests
- `--ascii`: render board with ASCII characters
- `--no-color`: disable ANSI color rendering

## Examples

Human vs Human:

```bash
terminal-chess --mode hvh
```

Human vs Engine using Stockfish in PATH:

```bash
terminal-chess --mode hve --engine-depth 8
```

Human vs Engine using online Stockfish API:

```bash
terminal-chess --mode hve --engine-backend online --engine-depth 12
```

Engine vs Engine with explicit binary path and movetime:

```bash
terminal-chess --mode eve --engine-path /usr/bin/stockfish --engine-movetime 200
```

## In-Game Commands

At the `>` prompt, enter either a UCI move or a command:

- `help`: show command/move guidance
- `undo`: undo last move(s)
- `resign`: resign current game
- `new`: reset to a fresh game

## Running Tests

Install dev dependencies and run tests:

```bash
./.venv/bin/uv pip install -e .[dev]
./.venv/bin/python -m pytest
```

Current status: run `python -m pytest` to verify the latest local pass count.

## Optional Stockfish Smoke Test

Run a real engine smoke test when Stockfish is available:

```bash
RUN_STOCKFISH_SMOKE=1 ./.venv/bin/python -m pytest tests/test_uci_integration.py
```

## Privacy Note

When using `--engine-backend online`, the app sends the current board FEN to `stockfish.online` over HTTPS to request moves.

## Release Readiness

See `RELEASE_CHECKLIST.md` for the release checklist and version tagging workflow.
