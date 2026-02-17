import chess

from terminal_chess.config import Mode, RuntimeConfig
from terminal_chess.ui.render import ANSI_BLACK_FG, ANSI_WHITE_FG, render_board, render_status


def test_render_board_ascii_includes_coordinates():
    board = chess.Board()
    config = RuntimeConfig(mode=Mode.HVH, use_color=False, use_unicode=False)
    rendered = render_board(board, config)
    assert "8" in rendered
    assert "1" in rendered
    assert "a" in rendered
    assert "h" in rendered
    assert " r " in rendered.lower()


def test_render_board_files_row_aligned_with_grid():
    board = chess.Board()
    config = RuntimeConfig(mode=Mode.HVH, use_color=False, use_unicode=False)
    lines = render_board(board, config).splitlines()
    assert lines[-1].strip() == "a  b  c  d  e  f  g  h"
    assert len(lines[0]) == len(lines[-1])


def test_render_board_unicode_contains_symbols():
    board = chess.Board()
    config = RuntimeConfig(mode=Mode.HVH, use_color=False, use_unicode=True)
    rendered = render_board(board, config)
    assert "♔" in rendered
    assert "♚" in rendered


def test_render_board_color_uses_high_contrast_foreground():
    board = chess.Board()
    config = RuntimeConfig(mode=Mode.HVH, use_color=True, use_unicode=True)
    rendered = render_board(board, config)
    assert ANSI_BLACK_FG in rendered
    assert ANSI_WHITE_FG in rendered


def test_render_status_in_progress_and_checkmate():
    board = chess.Board()
    assert "In progress" in render_status(board)

    board.push_san("f3")
    board.push_san("e5")
    board.push_san("g4")
    board.push_san("Qh4#")

    status = render_status(board)
    assert "Checkmate" in status
