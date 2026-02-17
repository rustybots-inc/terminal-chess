import chess

from terminal_chess.domain.position import Position


def test_parse_uci_valid_and_invalid():
    position = Position()
    assert position.parse_uci("e2e4") == chess.Move.from_uci("e2e4")
    assert position.parse_uci("badmove") is None


def test_legal_move_gate():
    position = Position()
    legal = chess.Move.from_uci("e2e4")
    illegal = chess.Move.from_uci("e2e5")
    assert position.is_legal(legal) is True
    assert position.is_legal(illegal) is False


def test_promotion_move_is_legal_when_piece_specified():
    position = Position()
    position.board.set_fen("k7/4P3/8/8/8/8/8/4K3 w - - 0 1")

    assert position.is_legal(chess.Move.from_uci("e7e8q")) is True
    assert position.is_legal(chess.Move.from_uci("e7e8")) is False


def test_en_passant_is_legal_in_window_only():
    position = Position()
    for uci in ["e2e4", "a7a6", "e4e5", "d7d5"]:
        position.push(chess.Move.from_uci(uci))

    assert position.is_legal(chess.Move.from_uci("e5d6")) is True

    position.push(chess.Move.from_uci("a2a3"))
    assert position.is_legal(chess.Move.from_uci("e5d6")) is False


def test_castling_rights_removed_after_king_move():
    position = Position()
    position.board.set_fen("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")

    assert position.is_legal(chess.Move.from_uci("e1g1")) is True
    position.push(chess.Move.from_uci("e1f1"))
    assert position.board.has_kingside_castling_rights(chess.WHITE) is False
    assert position.board.has_queenside_castling_rights(chess.WHITE) is False


def test_draw_conditions_detected_by_outcome():
    position = Position()
    position.board.set_fen("7k/5Q2/7K/8/8/8/8/8 b - - 0 1")
    assert position.is_game_over() is True
    assert position.outcome() is not None

    position.board.set_fen("8/8/8/8/8/8/2k5/3K4 w - - 0 1")
    assert position.is_game_over() is True
    assert position.outcome() is not None
