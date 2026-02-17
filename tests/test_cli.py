from terminal_chess.cli import build_parser, parse_runtime_config
from terminal_chess.config import EngineBackend, Mode


def test_help_includes_mode_option(capsys):
    parser = build_parser()
    try:
        parser.parse_args(["--help"])
    except SystemExit as exc:
        assert exc.code == 0
    out = capsys.readouterr().out
    assert "--mode" in out
    assert "--engine-backend" in out
    assert "engine response timeout (seconds)" in out
    assert "online engine requests" in out
    assert "(seconds)" in out


def test_runtime_config_defaults(monkeypatch):
    monkeypatch.setattr("terminal_chess.cli.resolve_display_preferences", lambda **_: (True, True))
    config = parse_runtime_config([])
    assert config.mode == Mode.HVH
    assert config.engine.backend == EngineBackend.LOCAL
    assert config.use_color is True
    assert config.use_unicode is True
    assert config.engine.timeout_s == 5.0
    assert config.engine.online_min_interval_s == 0.75


def test_runtime_config_flags(monkeypatch):
    monkeypatch.setattr("terminal_chess.cli.resolve_display_preferences", lambda **_: (False, False))
    config = parse_runtime_config(
        ["--mode", "eve", "--no-color", "--ascii", "--engine-timeout", "2.5"]
    )
    assert config.mode == Mode.EVE
    assert config.engine.backend == EngineBackend.LOCAL
    assert config.use_color is False
    assert config.use_unicode is False
    assert config.engine.timeout_s == 2.5


def test_runtime_config_online_engine_backend(monkeypatch):
    monkeypatch.setattr("terminal_chess.cli.resolve_display_preferences", lambda **_: (True, True))
    config = parse_runtime_config(
        ["--mode", "hve", "--engine-backend", "online", "--online-min-interval", "1.2"]
    )
    assert config.mode == Mode.HVE
    assert config.engine.backend == EngineBackend.ONLINE
    assert config.engine.online_min_interval_s == 1.2
