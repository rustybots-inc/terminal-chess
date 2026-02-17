from __future__ import annotations

from collections.abc import Callable
from typing import Protocol

import chess

from terminal_chess.commands.parser import Command, parse_user_input
from terminal_chess.config import EngineBackend, Mode, RuntimeConfig
from terminal_chess.domain.position import Position
from terminal_chess.engine.online import OnlineStockfishEngine
from terminal_chess.engine.uci import EngineError, UciEngine
from terminal_chess.ui.render import render_board, render_status


class EngineLike(Protocol):
    def start(self) -> None: ...
    def stop(self) -> None: ...
    def new_game(self) -> None: ...
    def choose_move(self, board: chess.Board) -> chess.Move | None: ...


class GameSession:
    def __init__(
        self,
        config: RuntimeConfig,
        input_func: Callable[[str], str] = input,
        output_func: Callable[[str], None] = print,
        engine_factory: Callable[..., EngineLike] = UciEngine,
    ) -> None:
        self.config = config
        self.position = Position()
        self._input = input_func
        self._output = output_func
        self._engine_factory = engine_factory

    def run(self) -> int:
        try:
            if self.config.mode is Mode.HVH:
                return self._run_hvh()
            if self.config.mode is Mode.HVE:
                return self._run_hve()
            return self._run_eve()
        except KeyboardInterrupt:
            self._output("Interrupted. Exiting game.")
            return 0

    def _run_hvh(self) -> int:
        self._output("Terminal Chess | Mode: Human vs Human")
        self._output("Enter UCI moves like e2e4, or type help for commands.")
        while not self.position.is_game_over():
            self._print_position()
            raw = self._read_input(self._prompt())
            if raw is None:
                return 0
            if self._handle_human_turn(raw, undo_plies=1):
                return 0

        self._print_position()
        return 0

    def _run_hve(self) -> int:
        self._output("Terminal Chess | Mode: Human vs Engine")
        self._output("You are White. Enter UCI moves or type help.")
        engine = self._build_engine()
        if engine is None:
            return 1

        try:
            engine.new_game()
            while not self.position.is_game_over():
                self._print_position()
                if self.position.board.turn == chess.WHITE:
                    raw = self._read_input(self._prompt())
                    if raw is None:
                        return 0
                    if self._handle_human_turn(raw, undo_plies=2):
                        return 0
                    continue

                if self._play_engine_turn(engine):
                    return 1

            self._print_position()
            return 0
        finally:
            engine.stop()

    def _run_eve(self) -> int:
        self._output("Terminal Chess | Mode: Engine vs Engine")
        self._output("Engine controls both sides. Press Ctrl+C to stop.")
        engine = self._build_engine()
        if engine is None:
            return 1

        try:
            engine.new_game()
            while not self.position.is_game_over():
                self._print_position()
                if self._play_engine_turn(engine):
                    return 1

            self._print_position()
            return 0
        except KeyboardInterrupt:
            self._output("Interrupted. Exiting engine-vs-engine game.")
            return 0
        finally:
            engine.stop()

    def _build_engine(self) -> EngineLike | None:
        if self._engine_factory is not UciEngine:
            engine = self._engine_factory(
                path=self.config.engine.path,
                depth=self.config.engine.depth,
                movetime_ms=self.config.engine.movetime_ms,
                timeout_s=self.config.engine.timeout_s,
            )
        elif self.config.engine.backend is EngineBackend.ONLINE:
            engine = OnlineStockfishEngine(
                depth=self.config.engine.depth,
                movetime_ms=self.config.engine.movetime_ms,
                timeout_s=self.config.engine.timeout_s,
                min_interval_s=self.config.engine.online_min_interval_s,
            )
        else:
            engine = UciEngine(
                path=self.config.engine.path,
                depth=self.config.engine.depth,
                movetime_ms=self.config.engine.movetime_ms,
                timeout_s=self.config.engine.timeout_s,
            )
        try:
            engine.start()
        except EngineError as exc:
            self._output(f"Engine startup failed: {exc}")
            return None
        return engine

    def _play_engine_turn(self, engine: EngineLike) -> bool:
        side = "White" if self.position.board.turn == chess.WHITE else "Black"
        self._output(f"Engine ({side}) thinking...")
        try:
            move = engine.choose_move(self.position.board)
        except EngineError as exc:
            self._output(f"Engine move failed: {exc}")
            return True

        if move is None:
            self._output("Engine returned no legal move.")
            return True

        if not self.position.is_legal(move):
            self._output(f"Engine returned illegal move: {move.uci()}")
            return True

        self.position.push(move)
        self._output(f"Engine played: {move.uci()}")
        return False

    def _handle_human_turn(self, raw: str, undo_plies: int) -> bool:
        parsed = parse_user_input(raw)

        if parsed.command is not None:
            return self._handle_command(parsed.command, undo_plies=undo_plies)

        if parsed.move_uci is None:
            self._output("Enter a UCI move or a command. Type help for options.")
            return False

        move = self.position.parse_uci(parsed.move_uci)
        if move is None:
            self._output("Invalid UCI format. Example: e2e4 or e7e8q")
            return False

        if not self.position.is_legal(move):
            self._output("Illegal move for the current position.")
            return False

        self.position.push(move)
        return False

    def _handle_command(self, command: Command, undo_plies: int) -> bool:
        if command is Command.HELP:
            self._output("Commands:")
            self._output("  help   Show this help text")
            self._output(f"  undo   Undo last {undo_plies} ply in this mode")
            self._output("  resign End the current game")
            self._output("  new    Start a fresh game")
            self._output("Moves: UCI format, e.g. e2e4, g1f3, e7e8q")
            return False

        if command is Command.NEW:
            self.position.reset()
            self._output("Started a new game.")
            return False

        if command is Command.RESIGN:
            winner = "Black" if self.position.board.turn == chess.WHITE else "White"
            self._output(f"Game over: resignation. {winner} wins.")
            return True

        if command is Command.UNDO:
            undone = 0
            while self.position.board.move_stack and undone < undo_plies:
                self.position.pop()
                undone += 1
            if undone == 0:
                self._output("No moves to undo.")
            else:
                self._output(f"Undid {undone} ply.")
            return False

        return False

    def _print_position(self) -> None:
        self._output(render_board(self.position.board, self.config))
        self._output(render_status(self.position.board))

    def _prompt(self) -> str:
        side = "white" if self.position.board.turn == chess.WHITE else "black"
        return f"{side}> "

    def _read_input(self, prompt: str) -> str | None:
        try:
            return self._input(prompt)
        except EOFError:
            self._output("Input closed. Exiting game.")
            return None
        except KeyboardInterrupt:
            self._output("Interrupted. Exiting game.")
            return None
