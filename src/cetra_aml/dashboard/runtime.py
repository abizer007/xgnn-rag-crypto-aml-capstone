"""Loopback-only network boundary for the optional dashboard server process."""

from __future__ import annotations

import importlib
import ipaddress
import os
import signal
import sys
import threading
from typing import Any


def install_network_guard() -> None:
    """Deny remote socket connections and DNS before Streamlit starts (process lifetime)."""

    def audit(event: str, args: tuple[Any, ...]) -> None:
        if event not in ("socket.connect", "socket.sendto", "socket.getaddrinfo"):
            return
        address = args[0] if event == "socket.getaddrinfo" else args[-1]
        host = address[0] if isinstance(address, tuple) else address
        if host in ("localhost", "127.0.0.1", "::1", None):
            return
        try:
            local = ipaddress.ip_address(host).is_loopback
        except ValueError:
            local = False
        if not local:
            print("DASHBOARD_REMOTE_NETWORK_BLOCKED", file=sys.stderr, flush=True)
            raise PermissionError("DASHBOARD_REMOTE_NETWORK_BLOCKED")

    sys.addaudithook(audit)


def run_server(*, smoke: bool = False) -> None:
    """Run Streamlit with guarded networking and an optional parent shutdown pipe."""
    install_network_guard()
    if smoke:

        def stop() -> None:
            sys.stdin.read(1)
            # Signal the actual interpreter, including behind Windows venv launchers.
            os.kill(os.getpid(), signal.SIGTERM)

        threading.Thread(target=stop, daemon=True).start()
    cli = importlib.import_module("streamlit.web.cli")
    cli.main()
