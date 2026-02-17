from __future__ import annotations

import os
from pathlib import Path
import textwrap

import chess
import pytest

from terminal_chess.engine.uci import UciEngine


def _write_mock_uci_engine(path: Path) -> None:
    script = textwrap.dedent(
        """\
        #!/usr/bin/env python3
        import sys

        for raw in sys.stdin:
            line = raw.strip()
            if line == "uci":
                print("id name mock-engine", flush=True)
                print("uciok", flush=True)
            elif line == "isready":
                print("readyok", flush=True)
            elif line.startswith("position fen "):
                pass
            elif line.startswith("go "):
                print("bestmove e2e4", flush=True)
            elif line == "ucinewgame":
                pass
            elif line == "quit":
                break
        """
    )
    path.write_text(script, encoding="utf-8")
    path.chmod(0o755)


def test_uci_engine_start_new_game_choose_move_stop(tmp_path: Path):
    engine_path = tmp_path / "mock_uci_engine.py"
    _write_mock_uci_engine(engine_path)

    engine = UciEngine(path=engine_path, depth=4, timeout_s=1.0)
    engine.start()
    try:
        engine.new_game()
        move = engine.choose_move(chess.Board())
        assert move == chess.Move.from_uci("e2e4")
    finally:
        engine.stop()


def test_optional_real_stockfish_smoke():
    if os.environ.get("RUN_STOCKFISH_SMOKE") != "1":
        pytest.skip("Set RUN_STOCKFISH_SMOKE=1 to run real Stockfish smoke test")

    from shutil import which

    if which("stockfish") is None:
        pytest.skip("stockfish executable not available in PATH")

    engine = UciEngine(path=None, depth=1, timeout_s=2.0)
    engine.start()
    try:
        move = engine.choose_move(chess.Board())
        assert move is not None
    finally:
        engine.stop()
