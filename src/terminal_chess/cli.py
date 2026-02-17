from __future__ import annotations

import argparse
from pathlib import Path

from terminal_chess.config import (
    EngineBackend,
    EngineConfig,
    Mode,
    RuntimeConfig,
    resolve_display_preferences,
)


def positive_int(value: str) -> int:
    parsed = int(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("value must be a positive integer")
    return parsed


def positive_float(value: str) -> float:
    parsed = float(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("value must be positive")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="terminal-chess", description="Play chess in the terminal.")
    parser.add_argument("--mode", choices=[mode.value for mode in Mode], default=Mode.HVH.value)
    parser.add_argument(
        "--engine-backend",
        choices=[backend.value for backend in EngineBackend],
        default=EngineBackend.LOCAL.value,
        help="engine provider to use for engine modes",
    )
    parser.add_argument("--engine-path", type=Path, default=None)
    parser.add_argument("--engine-depth", type=positive_int, default=None, help="engine search depth (plies)")
    parser.add_argument(
        "--engine-movetime",
        type=positive_int,
        default=None,
        help="engine thinking time per move (milliseconds)",
    )
    parser.add_argument(
        "--engine-timeout",
        type=positive_float,
        default=5.0,
        help="engine response timeout (seconds)",
    )
    parser.add_argument(
        "--online-min-interval",
        type=positive_float,
        default=0.75,
        help="minimum interval between online engine requests (seconds)",
    )
    parser.add_argument("--no-color", action="store_true", help="disable ANSI colors")
    parser.add_argument("--ascii", action="store_true", help="use ASCII board symbols")
    return parser


def parse_runtime_config(argv: list[str] | None = None) -> RuntimeConfig:
    args = build_parser().parse_args(argv)
    use_color, use_unicode = resolve_display_preferences(
        force_ascii=args.ascii,
        force_no_color=args.no_color,
    )
    return RuntimeConfig(
        mode=Mode(args.mode),
        use_color=use_color,
        use_unicode=use_unicode,
        engine=EngineConfig(
            backend=EngineBackend(args.engine_backend),
            path=args.engine_path,
            depth=args.engine_depth,
            movetime_ms=args.engine_movetime,
            timeout_s=args.engine_timeout,
            online_min_interval_s=args.online_min_interval,
        ),
    )


def main(argv: list[str] | None = None) -> int:
    config = parse_runtime_config(argv)
    from terminal_chess.game.session import GameSession

    session = GameSession(config)
    return session.run()


if __name__ == "__main__":
    raise SystemExit(main())
