from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from collections.abc import Mapping
import locale
import os
from pathlib import Path
import sys


class Mode(str, Enum):
    HVH = "hvh"
    HVE = "hve"
    EVE = "eve"


class EngineBackend(str, Enum):
    LOCAL = "local"
    ONLINE = "online"


@dataclass(slots=True)
class EngineConfig:
    backend: EngineBackend = EngineBackend.LOCAL
    path: Path | None = None
    depth: int | None = None
    movetime_ms: int | None = None
    timeout_s: float = 5.0
    online_min_interval_s: float = 0.75


@dataclass(slots=True)
class RuntimeConfig:
    mode: Mode
    use_color: bool = True
    use_unicode: bool = True
    engine: EngineConfig = field(default_factory=EngineConfig)


def detect_unicode_support(encoding: str | None) -> bool:
    if encoding is None:
        return False
    return encoding.lower().startswith("utf")


def detect_color_support(
    env: Mapping[str, str],
    *,
    is_tty: bool,
    platform: str,
) -> bool:
    if env.get("NO_COLOR") is not None:
        return False

    if env.get("CLICOLOR") == "0":
        return False

    if env.get("CLICOLOR_FORCE", "0") != "0":
        return True

    if not is_tty:
        return False

    term = env.get("TERM", "").lower()
    if term == "dumb":
        return False

    if platform != "win32":
        return True

    if env.get("WT_SESSION"):
        return True
    if env.get("ANSICON"):
        return True
    if env.get("ConEmuANSI", "").upper() == "ON":
        return True
    if env.get("TERM_PROGRAM", "").lower() == "vscode":
        return True
    return "xterm" in term


def resolve_display_preferences(
    *,
    force_ascii: bool,
    force_no_color: bool,
    env: Mapping[str, str] | None = None,
    platform: str | None = None,
    is_tty: bool | None = None,
    encoding: str | None = None,
) -> tuple[bool, bool]:
    resolved_env: Mapping[str, str] = os.environ if env is None else env
    resolved_platform = sys.platform if platform is None else platform
    resolved_is_tty = sys.stdout.isatty() if is_tty is None else is_tty
    resolved_encoding = locale.getpreferredencoding(False) if encoding is None else encoding

    use_unicode = detect_unicode_support(resolved_encoding) and not force_ascii
    use_color = (
        detect_color_support(resolved_env, is_tty=resolved_is_tty, platform=resolved_platform)
        and not force_no_color
    )
    return use_color, use_unicode
