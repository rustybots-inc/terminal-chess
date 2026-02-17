from __future__ import annotations

import chess

from terminal_chess.config import RuntimeConfig


ANSI_RESET = "\x1b[0m"
ANSI_LIGHT_BG = "\x1b[48;5;230m"
ANSI_DARK_BG = "\x1b[48;5;137m"
ANSI_WHITE_FG = "\x1b[97m"
ANSI_BLACK_FG = "\x1b[30m"

UNICODE_EMPTY = "·"
ASCII_EMPTY = "."


def _piece_char(piece: chess.Piece | None, use_unicode: bool) -> str:
    if piece is None:
        return UNICODE_EMPTY if use_unicode else ASCII_EMPTY

    symbol = piece.symbol()
    if use_unicode:
        white_map = {
            "P": "♙",
            "N": "♘",
            "B": "♗",
            "R": "♖",
            "Q": "♕",
            "K": "♔",
        }
        black_map = {
            "p": "♟",
            "n": "♞",
            "b": "♝",
            "r": "♜",
            "q": "♛",
            "k": "♚",
        }
        return white_map.get(symbol, black_map.get(symbol, symbol))

    return symbol


def _render_cell(piece: chess.Piece | None, is_light_square: bool, config: RuntimeConfig) -> str:
    char = _piece_char(piece, config.use_unicode)
    if not config.use_color:
        return f" {char} "

    bg = ANSI_LIGHT_BG if is_light_square else ANSI_DARK_BG
    fg = ANSI_BLACK_FG if is_light_square else ANSI_WHITE_FG
    return f"{bg}{fg} {char} {ANSI_RESET}"


def render_board(board: chess.Board, config: RuntimeConfig) -> str:
    lines: list[str] = []
    for rank in range(7, -1, -1):
        cells: list[str] = []
        for file_idx in range(8):
            square = chess.square(file_idx, rank)
            piece = board.piece_at(square)
            is_light_square = (rank + file_idx) % 2 == 1
            cells.append(_render_cell(piece, is_light_square, config))
        lines.append(f"{rank + 1} {''.join(cells)}")

    files_row = "  " + "".join([f" {file_name} " for file_name in "abcdefgh"])
    lines.append(files_row)
    return "\n".join(lines)


def _human_outcome(outcome: chess.Outcome) -> str:
    winner = "draw"
    if outcome.winner is chess.WHITE:
        winner = "1-0"
    elif outcome.winner is chess.BLACK:
        winner = "0-1"
    return f"{outcome.termination.name.replace('_', ' ').title()} ({winner})"


def render_status(board: chess.Board) -> str:
    move_number = board.fullmove_number
    side_to_move = "White" if board.turn == chess.WHITE else "Black"

    if board.is_game_over(claim_draw=True):
        outcome = board.outcome(claim_draw=True)
        if outcome is None:
            return f"Move {move_number} | {side_to_move} to move | Game over"
        return f"Move {move_number} | {side_to_move} to move | {_human_outcome(outcome)}"

    if board.is_check():
        return f"Move {move_number} | {side_to_move} to move | {side_to_move} is in check"

    return f"Move {move_number} | {side_to_move} to move | In progress"
