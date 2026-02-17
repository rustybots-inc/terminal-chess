from terminal_chess.config import (
    detect_color_support,
    detect_unicode_support,
    resolve_display_preferences,
)


def test_detect_unicode_support():
    assert detect_unicode_support("UTF-8") is True
    assert detect_unicode_support("ascii") is False
    assert detect_unicode_support(None) is False


def test_detect_color_support_non_windows_tty():
    assert detect_color_support({}, is_tty=True, platform="linux") is True
    assert detect_color_support({"TERM": "dumb"}, is_tty=True, platform="linux") is False
    assert detect_color_support({}, is_tty=False, platform="linux") is False


def test_detect_color_support_windows_signals():
    assert detect_color_support({"WT_SESSION": "1"}, is_tty=True, platform="win32") is True
    assert detect_color_support({"TERM": "xterm-256color"}, is_tty=True, platform="win32") is True
    assert detect_color_support({}, is_tty=True, platform="win32") is False


def test_resolve_display_preferences_respects_force_flags():
    use_color, use_unicode = resolve_display_preferences(
        force_ascii=True,
        force_no_color=True,
        env={"WT_SESSION": "1"},
        platform="win32",
        is_tty=True,
        encoding="UTF-8",
    )
    assert use_color is False
    assert use_unicode is False
