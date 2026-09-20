"""Presentation and literal keyboard input only; no relevance decision assistance."""

from __future__ import annotations

import os
import shutil
import sys
import textwrap
from typing import Any

LEGEND = (
    "0 = NOT_RELEVANT   1 = RELATED_CONTEXT   2 = RELEVANT\n"
    "3 = HIGHLY_RELEVANT   X = CANNOT_JUDGE   Q = save and quit\n"
    "? = rubric/help   P = progress   N = optional note (before judgment)"
)
RUBRIC = """Would this evidence be useful for investigating the AML concern expressed in
the query, including regulation, official guidance, typologies, indicators or red flags?

0 | NOT_RELEVANT: does not materially address the request
1 | RELATED_CONTEXT: topical background with weak investigative support
2 | RELEVANT: directly useful authoritative information for the request
3 | HIGHLY_RELEVANT: direct, specific, particularly useful supporting information
X | CANNOT_JUDGE: genuine rendering, corruption or missing-context failure

Use 0–3 for uncertainty about relevance; X is not an uncertainty label. For X, record
what content or context failed. Do not repair text yourself.

N adds a human-written note to the current unsaved item. No grade is selected.
Saved judgments cannot be changed here. Q leaves the current item unjudged.
"""  # noqa: RUF001 -- Preserve the frozen rubric's wording and punctuation.


def read_key() -> str:
    """Read one literal key without Enter; consume extended keys as invalid input."""
    if not sys.stdin.isatty():
        raise RuntimeError("Annotation requires an interactive terminal; use --status for status.")
    if sys.platform == "win32":
        import msvcrt

        key = msvcrt.getwch()
        if key in ("\x00", "\xe0"):
            msvcrt.getwch()
            return ""
    else:
        import termios
        import tty

        descriptor = sys.stdin.fileno()
        previous = termios.tcgetattr(descriptor)
        try:
            tty.setraw(descriptor)
            key = sys.stdin.read(1)
            if key == "\x1b":
                # Discard escape-sequence tails, including numeric function keys.
                import select

                while select.select([descriptor], [], [], 0.03)[0]:
                    os.read(descriptor, 1)
                return ""
        finally:
            termios.tcsetattr(descriptor, termios.TCSADRAIN, previous)
    if key in ("\x03", "\x04", "\x1a"):
        raise KeyboardInterrupt
    return key.upper()


def clear_screen() -> None:
    """Clear interactive consoles between items, retaining normal terminal scrolling."""
    if sys.stdout.isatty():
        if os.name == "nt":
            os.system("cls")
        else:
            print("\033[2J\033[H", end="", flush=True)


def wrap_text(text: str, width: int) -> str:
    """Insert display line breaks without removing characters or paragraph breaks."""
    return "\n".join(
        textwrap.fill(
            line,
            width=max(20, width),
            expand_tabs=False,
            replace_whitespace=False,
            drop_whitespace=False,
            break_on_hyphens=False,
        )
        for line in text.split("\n")
    )


def progress(saved: int, total: int) -> str:
    """Report durable completion, with no information about grades."""
    percent = 100 * saved / total if total else 100.0
    return f"Item {min(saved + 1, total)} / {total}\n{percent:.1f}% complete\n{saved} saved"


def show_item(item: dict[str, Any], saved: int, total: int) -> None:
    """Render every blinded field verbatim, with separate query and evidence blocks."""
    clear_screen()
    width = shutil.get_terminal_size(fallback=(80, 24)).columns
    divider = "=" * min(width, 80)
    print(progress(saved, total))
    print(divider)
    for key, value in item.items():
        if key not in ("query_text", "evidence_text"):
            print(wrap_text(f"{key}: {value}", width))
    print(f"\n{divider}\nQUERY\n{divider}")
    print(wrap_text(str(item["query_text"]), width))
    print(f"\n{divider}\nEVIDENCE\n{divider}")
    print(wrap_text(str(item["evidence_text"]), width))
    print(f"\n{divider}\n{LEGEND}", flush=True)
