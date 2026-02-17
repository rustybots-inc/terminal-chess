from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Command(str, Enum):
    HELP = "help"
    UNDO = "undo"
    RESIGN = "resign"
    NEW = "new"


@dataclass(slots=True)
class ParsedInput:
    command: Command | None = None
    move_uci: str | None = None


def parse_user_input(raw: str) -> ParsedInput:
    token = raw.strip().lower()
    if not token:
        return ParsedInput()

    for command in Command:
        if token == command.value:
            return ParsedInput(command=command)

    return ParsedInput(move_uci=token)
