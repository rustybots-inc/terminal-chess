from __future__ import annotations

import chess


class Position:
    def __init__(self) -> None:
        self.board = chess.Board()

    def reset(self) -> None:
        self.board.reset()

    def parse_uci(self, move_uci: str) -> chess.Move | None:
        try:
            return chess.Move.from_uci(move_uci)
        except ValueError:
            return None

    def is_valid_uci_syntax(self, move_uci: str) -> bool:
        return self.parse_uci(move_uci) is not None

    def is_legal(self, move: chess.Move) -> bool:
        return move in self.board.legal_moves

    def push(self, move: chess.Move) -> None:
        self.board.push(move)

    def pop(self) -> chess.Move:
        return self.board.pop()

    def is_game_over(self) -> bool:
        return self.board.is_game_over(claim_draw=True)

    def outcome(self) -> chess.Outcome | None:
        return self.board.outcome(claim_draw=True)
