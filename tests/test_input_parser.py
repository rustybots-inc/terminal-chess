from terminal_chess.commands.parser import Command, parse_user_input


def test_command_parsing():
    parsed = parse_user_input("help")
    assert parsed.command == Command.HELP
    assert parsed.move_uci is None


def test_move_parsing():
    parsed = parse_user_input("e2e4")
    assert parsed.command is None
    assert parsed.move_uci == "e2e4"


def test_empty_input():
    parsed = parse_user_input("   ")
    assert parsed.command is None
    assert parsed.move_uci is None


def test_command_parsing_is_case_insensitive_with_whitespace():
    parsed = parse_user_input("  ReSiGn  ")
    assert parsed.command == Command.RESIGN
    assert parsed.move_uci is None
