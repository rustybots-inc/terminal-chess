from terminal_chess.config import EngineBackend, EngineConfig, Mode, RuntimeConfig
from terminal_chess.game.session import GameSession


class FakeEngine:
    def __init__(self, path=None, depth=None, movetime_ms=None, timeout_s=5.0):
        self.path = path
        self.depth = depth
        self.movetime_ms = movetime_ms
        self.timeout_s = timeout_s
        self.started = False
        self.stopped = False

    def start(self):
        self.started = True

    def stop(self):
        self.stopped = True

    def new_game(self):
        return None

    def choose_move(self, board):
        legal = list(board.legal_moves)
        if not legal:
            return None
        return legal[0]


class ScriptedEngine(FakeEngine):
    def __init__(self, path=None, depth=None, movetime_ms=None, timeout_s=5.0):
        super().__init__(path=path, depth=depth, movetime_ms=movetime_ms, timeout_s=timeout_s)
        self.moves = iter(["g2g1"])

    def choose_move(self, board):
        try:
            return board.parse_uci(next(self.moves))
        except StopIteration:
            return super().choose_move(board)


def test_session_rejects_illegal_and_allows_undo():
    config = RuntimeConfig(mode=Mode.HVH, use_color=False, use_unicode=False)
    outputs = []
    inputs = iter(["e2e5", "e2e4", "undo", "resign"])
    session = GameSession(
        config,
        input_func=lambda _: next(inputs),
        output_func=outputs.append,
    )

    exit_code = session.run()
    out = "\n".join(outputs)

    assert exit_code == 0
    assert "Illegal move" in out
    assert len(session.position.board.move_stack) == 0


def test_session_new_resets_board():
    config = RuntimeConfig(mode=Mode.HVH, use_color=False, use_unicode=False)
    inputs = iter(["e2e4", "new", "resign"])
    session = GameSession(
        config,
        input_func=lambda _: next(inputs),
        output_func=lambda _: None,
    )

    session.run()
    assert len(session.position.board.move_stack) == 0


def test_hve_undo_reverts_two_ply():
    config = RuntimeConfig(mode=Mode.HVE, use_color=False, use_unicode=False)
    inputs = iter(["e2e4", "undo", "resign"])
    session = GameSession(
        config,
        input_func=lambda _: next(inputs),
        output_func=lambda _: None,
        engine_factory=FakeEngine,
    )

    session.run()
    assert len(session.position.board.move_stack) == 0


def test_eve_runs_until_checkmate_with_fake_engine():
    config = RuntimeConfig(mode=Mode.EVE, use_color=False, use_unicode=False)
    outputs = []
    session = GameSession(
        config,
        input_func=lambda _: "",
        output_func=outputs.append,
        engine_factory=ScriptedEngine,
    )

    session.position.board.set_fen("k7/8/8/8/8/8/6q1/7K b - - 0 1")
    exit_code = session.run()

    assert exit_code == 0
    assert any("Engine played" in line for line in outputs)


def test_hvh_help_shows_mode_specific_undo_hint():
    config = RuntimeConfig(mode=Mode.HVH, use_color=False, use_unicode=False)
    outputs = []
    inputs = iter(["help", "resign"])
    session = GameSession(config, input_func=lambda _: next(inputs), output_func=outputs.append)

    session.run()
    out = "\n".join(outputs)
    assert "Undo last 1 ply" in out


def test_hve_help_shows_mode_specific_undo_hint():
    config = RuntimeConfig(mode=Mode.HVE, use_color=False, use_unicode=False)
    outputs = []
    inputs = iter(["help", "resign"])
    session = GameSession(
        config,
        input_func=lambda _: next(inputs),
        output_func=outputs.append,
        engine_factory=FakeEngine,
    )

    session.run()
    out = "\n".join(outputs)
    assert "Undo last 2 ply" in out


def test_hvh_interrupt_exits_cleanly():
    config = RuntimeConfig(mode=Mode.HVH, use_color=False, use_unicode=False)
    outputs = []

    def _raise_interrupt(_prompt):
        raise KeyboardInterrupt

    session = GameSession(config, input_func=_raise_interrupt, output_func=outputs.append)

    exit_code = session.run()
    assert exit_code == 0
    assert any("Interrupted" in line for line in outputs)


def test_hve_online_backend_uses_http_engine(monkeypatch):
    class _Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {"success": True, "bestmove": "bestmove e7e5"}

    def _fake_get(url, params, timeout):
        return _Response()

    monkeypatch.setattr("terminal_chess.engine.online.httpx.get", _fake_get)

    config = RuntimeConfig(
        mode=Mode.HVE,
        use_color=False,
        use_unicode=False,
        engine=EngineConfig(backend=EngineBackend.ONLINE),
    )
    inputs = iter(["e2e4", "resign"])
    session = GameSession(
        config,
        input_func=lambda _: next(inputs),
        output_func=lambda _: None,
    )

    exit_code = session.run()
    assert exit_code == 0
