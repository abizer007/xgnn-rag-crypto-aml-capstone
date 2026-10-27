"""Productization regressions: persistence, isolation, and honest presentation."""

import os
from pathlib import Path
from typing import Any

import pytest

from cetra_aml.dashboard.feedback import append_event, history
from cetra_aml.dashboard.fixtures import fixture_package
from cetra_aml.dashboard.view_models import build_view


def test_windows_does_not_require_hard_links(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def unsupported(*args: Any, **kwargs: Any) -> None:
        raise OSError(1, "Incorrect function (Windows hard links unavailable)")

    monkeypatch.setattr(os, "link", unsupported)
    view = build_view(fixture_package())
    append_event(tmp_path, view, "CASE_OPENED")
    assert len(history(tmp_path, view)) == 1
    assert not list(tmp_path.rglob("*.tmp"))
