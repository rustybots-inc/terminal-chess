from __future__ import annotations

from dataclasses import dataclass, field
import time

import chess
import httpx

from terminal_chess.engine.uci import EngineError, EngineProtocolError


@dataclass(slots=True)
class OnlineStockfishEngine:
    depth: int | None = None
    movetime_ms: int | None = None
    timeout_s: float = 5.0
    retries: int = 2
    min_interval_s: float = 0.75
    base_url: str = "https://stockfish.online/api/s/v2.php"
    _next_request_at: float = field(init=False, default=0.0, repr=False)

    def start(self) -> None:
        return None

    def stop(self) -> None:
        return None

    def new_game(self) -> None:
        return None

    def choose_move(self, board: chess.Board) -> chess.Move | None:
        if board.is_game_over(claim_draw=True):
            return None

        depth = self._resolve_depth()
        params = {"fen": board.fen(), "depth": depth}

        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            self._wait_for_rate_limit_window()
            try:
                response = httpx.get(self.base_url, params=params, timeout=self.timeout_s)
                response.raise_for_status()
                payload = response.json()
                bestmove_line = self._extract_bestmove(payload)
                bestmove = self._parse_bestmove(bestmove_line)
                self._next_request_at = time.monotonic() + self._effective_min_interval()
                if bestmove is None:
                    return None
                return chess.Move.from_uci(bestmove)
            except (httpx.HTTPError, ValueError, EngineProtocolError) as exc:
                last_error = exc
                if attempt < self.retries:
                    time.sleep(self._retry_delay(exc, attempt))
                    continue
                break

        raise EngineError(f"Online engine request failed after {self.retries + 1} attempts: {last_error}")

    def _resolve_depth(self) -> int:
        if self.depth is not None:
            return max(1, min(self.depth, 15))

        if self.movetime_ms is None:
            return 10

        estimated_depth = 4 + (self.movetime_ms // 250)
        return max(1, min(estimated_depth, 15))

    def _effective_min_interval(self) -> float:
        if self.movetime_ms is None:
            return self.min_interval_s
        return max(self.min_interval_s, self.movetime_ms / 1000.0)

    def _wait_for_rate_limit_window(self) -> None:
        remaining = self._next_request_at - time.monotonic()
        if remaining > 0:
            time.sleep(remaining)

    def _retry_delay(self, exc: Exception, attempt: int) -> float:
        base_backoff = 0.4 * (2**attempt)
        if isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code == 429:
            retry_after = self._parse_retry_after(exc.response.headers.get("Retry-After"))
            return max(base_backoff, retry_after)
        return base_backoff

    @staticmethod
    def _parse_retry_after(raw: str | None) -> float:
        if raw is None:
            return 1.5
        try:
            return max(0.0, float(raw))
        except ValueError:
            return 1.5

    @staticmethod
    def _extract_bestmove(payload: object) -> str:
        if not isinstance(payload, dict):
            raise EngineProtocolError("Online engine returned non-JSON object.")

        if not payload.get("success"):
            details = payload.get("data") or payload.get("error") or "unknown error"
            raise EngineProtocolError(f"Online engine returned error: {details}")

        bestmove = payload.get("bestmove")
        if not isinstance(bestmove, str):
            raise EngineProtocolError("Online engine response missing bestmove.")
        return bestmove

    @staticmethod
    def _parse_bestmove(line: str) -> str | None:
        parts = line.split()
        if len(parts) < 2 or parts[0] != "bestmove":
            raise EngineProtocolError(f"Unexpected bestmove line: {line}")
        token = parts[1]
        if token == "(none)":
            return None
        return token
