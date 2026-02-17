import chess
import httpx
import pytest

from terminal_chess.engine.online import OnlineStockfishEngine
from terminal_chess.engine.uci import EngineError


class DummyResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


class Dummy429Response:
    status_code = 429

    def __init__(self, retry_after: str | None = None):
        self.headers = {}
        if retry_after is not None:
            self.headers["Retry-After"] = retry_after

    def raise_for_status(self):
        request = httpx.Request("GET", "https://stockfish.online/api/s/v2.php")
        raise httpx.HTTPStatusError("429", request=request, response=self)

    def json(self):
        return {"success": False}


def test_online_engine_choose_move_success(monkeypatch):
    def _fake_get(url, params, timeout):
        assert "fen" in params
        assert "depth" in params
        assert timeout == 1.5
        return DummyResponse({"success": True, "bestmove": "bestmove e2e4 ponder e7e5"})

    monkeypatch.setattr("terminal_chess.engine.online.httpx.get", _fake_get)

    engine = OnlineStockfishEngine(depth=8, timeout_s=1.5)
    move = engine.choose_move(chess.Board())

    assert move == chess.Move.from_uci("e2e4")


def test_online_engine_retries_then_fails(monkeypatch):
    calls = {"count": 0}

    def _always_fail(url, params, timeout):
        calls["count"] += 1
        raise httpx.TimeoutException("timed out")

    monkeypatch.setattr("terminal_chess.engine.online.httpx.get", _always_fail)

    engine = OnlineStockfishEngine(depth=8, timeout_s=0.1, retries=2)
    with pytest.raises(EngineError):
        engine.choose_move(chess.Board())

    assert calls["count"] == 3


def test_online_engine_depth_derived_from_movetime(monkeypatch):
    captured = {}

    def _fake_get(url, params, timeout):
        captured["depth"] = params["depth"]
        return DummyResponse({"success": True, "bestmove": "bestmove e2e4"})

    monkeypatch.setattr("terminal_chess.engine.online.httpx.get", _fake_get)

    engine = OnlineStockfishEngine(depth=None, movetime_ms=500, timeout_s=1.0)
    engine.choose_move(chess.Board())

    assert isinstance(captured["depth"], int)
    assert 1 <= captured["depth"] <= 15


def test_online_engine_uses_retry_after_and_eventual_success(monkeypatch):
    responses = iter(
        [
            Dummy429Response(retry_after="2"),
            DummyResponse({"success": True, "bestmove": "bestmove e2e4"}),
        ]
    )
    sleep_calls = []

    def _fake_get(url, params, timeout):
        return next(responses)

    def _fake_sleep(seconds):
        sleep_calls.append(seconds)

    monkeypatch.setattr("terminal_chess.engine.online.httpx.get", _fake_get)
    monkeypatch.setattr("terminal_chess.engine.online.time.sleep", _fake_sleep)

    engine = OnlineStockfishEngine(depth=8, timeout_s=1.0, retries=2)
    move = engine.choose_move(chess.Board())

    assert move == chess.Move.from_uci("e2e4")
    assert sleep_calls
    assert sleep_calls[0] >= 2.0
