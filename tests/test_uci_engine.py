import pytest

from terminal_chess.engine.uci import EngineProtocolError, UciEngine


def test_parse_bestmove_normal():
    assert UciEngine._parse_bestmove("bestmove e2e4") == "e2e4"


def test_parse_bestmove_none():
    assert UciEngine._parse_bestmove("bestmove (none)") is None


def test_parse_bestmove_invalid_line():
    with pytest.raises(EngineProtocolError):
        UciEngine._parse_bestmove("info depth 1")


def test_go_command_prefers_movetime():
    engine = UciEngine(path=None, depth=8, movetime_ms=150)
    assert engine._go_command() == "go movetime 150"


def test_go_command_uses_depth_when_no_movetime():
    engine = UciEngine(path=None, depth=6, movetime_ms=None)
    assert engine._go_command() == "go depth 6"
