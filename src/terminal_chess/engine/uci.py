from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import queue
import shutil
import subprocess
import threading
import time
from typing import Callable

import chess


class EngineError(RuntimeError):
    pass


class EngineStartError(EngineError):
    pass


class EngineProtocolError(EngineError):
    pass


class EngineTimeoutError(EngineError):
    pass


@dataclass(slots=True)
class UciEngine:
    path: Path | None = None
    depth: int | None = None
    movetime_ms: int | None = None
    timeout_s: float = 5.0
    _process: subprocess.Popen[str] | None = field(init=False, default=None, repr=False)
    _stdout_queue: queue.Queue[str] = field(init=False, default_factory=queue.Queue, repr=False)
    _reader_thread: threading.Thread | None = field(init=False, default=None, repr=False)

    def start(self) -> None:
        executable = self._resolve_executable()
        try:
            self._process = subprocess.Popen(
                [executable],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )
        except OSError as exc:
            raise EngineStartError(f"Failed to start engine: {exc}") from exc

        if self._process.stdout is None or self._process.stdin is None:
            raise EngineStartError("Engine process has no usable stdio pipes.")

        self._reader_thread = threading.Thread(target=self._reader_loop, daemon=True)
        self._reader_thread.start()

        try:
            self._send("uci")
            self._wait_for(lambda line: line == "uciok", self.timeout_s)
            self._send("isready")
            self._wait_for(lambda line: line == "readyok", self.timeout_s)
        except EngineError:
            self.stop()
            raise

    def stop(self) -> None:
        process = self._process
        if process is None:
            return

        if process.poll() is None:
            try:
                self._send("quit")
            except EngineError:
                pass

            try:
                process.wait(timeout=1.0)
            except subprocess.TimeoutExpired:
                process.terminate()
                try:
                    process.wait(timeout=1.0)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=1.0)

        self._process = None

    def new_game(self) -> None:
        self._send("ucinewgame")
        self._send("isready")
        self._wait_for(lambda line: line == "readyok", self.timeout_s)

    def choose_move(self, board: chess.Board) -> chess.Move | None:
        self._send(f"position fen {board.fen()}")
        self._send(self._go_command())

        bestmove_line = self._wait_for(lambda line: line.startswith("bestmove "), self.timeout_s)
        bestmove = self._parse_bestmove(bestmove_line)
        if bestmove is None:
            return None

        try:
            return chess.Move.from_uci(bestmove)
        except ValueError as exc:
            raise EngineProtocolError(f"Engine returned invalid bestmove: {bestmove}") from exc

    def _resolve_executable(self) -> str:
        if self.path is not None:
            if not self.path.exists():
                raise EngineStartError(f"Engine path does not exist: {self.path}")
            return str(self.path)

        found = shutil.which("stockfish")
        if found is None:
            raise EngineStartError(
                "Stockfish not found in PATH. Pass --engine-path /path/to/stockfish."
            )
        return found

    def _go_command(self) -> str:
        if self.movetime_ms is not None:
            return f"go movetime {self.movetime_ms}"
        if self.depth is not None:
            return f"go depth {self.depth}"
        return "go depth 10"

    def _send(self, command: str) -> None:
        process = self._process
        if process is None or process.stdin is None:
            raise EngineProtocolError("Engine process is not running.")
        if process.poll() is not None:
            raise EngineProtocolError("Engine process exited unexpectedly.")

        try:
            process.stdin.write(command + "\n")
            process.stdin.flush()
        except OSError as exc:
            raise EngineProtocolError(f"Failed to send UCI command: {command}") from exc

    def _reader_loop(self) -> None:
        process = self._process
        if process is None or process.stdout is None:
            return

        while True:
            line = process.stdout.readline()
            if line == "":
                return
            self._stdout_queue.put(line.strip())

    def _wait_for(self, predicate: Callable[[str], bool], timeout_s: float) -> str:
        deadline = time.monotonic() + timeout_s
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise EngineTimeoutError("Timed out waiting for engine response.")

            try:
                line = self._stdout_queue.get(timeout=remaining)
            except queue.Empty as exc:
                raise EngineTimeoutError("Timed out waiting for engine response.") from exc

            if predicate(line):
                return line

    @staticmethod
    def _parse_bestmove(line: str) -> str | None:
        parts = line.split()
        if len(parts) < 2 or parts[0] != "bestmove":
            raise EngineProtocolError(f"Unexpected bestmove line: {line}")
        token = parts[1]
        if token == "(none)":
            return None
        return token
