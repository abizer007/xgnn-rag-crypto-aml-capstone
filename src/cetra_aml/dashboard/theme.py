"""Central presentation tokens and escaped components; no scientific interpretation."""

from __future__ import annotations

import html
import logging
from typing import Any

THEME_VERSION = "console-1"
CSS = """
<style>
:root { --console-border: #8192a340; --console-accent: #397ca8; }
.block-container { padding-top: 4rem; padding-bottom: 2rem; padding-inline: 2rem; max-width: 1540px; }
h1 { font-size: 1.65rem !important; letter-spacing: -.025em; }
h2 { font-size: 1.3rem !important; } h3 { font-size: 1.08rem !important; }
.console-header { display:flex; align-items:center; gap:1rem; margin-bottom:.7rem; }
.console-brand { font-weight:800; font-size:1.4rem; letter-spacing:.04em; }
.console-subtitle { border-left:2px solid var(--console-accent); padding-left:1rem; }
.console-strip { padding:.65rem 0; border-block:1px solid var(--console-border); margin: .8rem 0 1rem; }
.console-badge { display:inline-block; padding:.2rem .6rem; margin:.1rem .25rem .1rem 0;
 border:1px solid var(--console-border); border-radius:100px; font-size:.78rem; font-weight:600; }
.console-card { border:1px solid var(--console-border); border-radius:10px; padding:1rem;
 box-shadow:0 2px 8px #00000006; margin-bottom:.7rem; background:var(--secondary-background-color); }
.console-label { font-size:.76rem; font-weight:650; text-transform:uppercase; letter-spacing:.06em; }
.console-value { font-size:1.35rem; font-weight:700; margin:.4rem 0; overflow-wrap:anywhere; }
.console-detail { font-size:.88rem; line-height:1.45; }
.console-empty { border-left:3px solid var(--console-accent); }
.console-flow { display:flex; flex-wrap:wrap; gap:.5rem; margin:.6rem 0; }
.console-step { padding:.65rem; border:1px solid var(--console-border); border-radius:8px; flex:1; min-width:110px; }
.console-step small { display:block; margin-top:.4rem; }
@media(max-width:760px) { .block-container { padding:1rem; } .console-header { flex-wrap:wrap; } }
</style>
"""

LABELS = {
    "PROVISIONAL_PENDING_PHASE16": "Provisional retrieval · human evaluation pending",
    "PARTIAL_PROVIDER_BLOCKED": "Valid package · report blocked",
    "COMPLETE_WITH_UNAVAILABLE_OPTIONAL_CAPABILITIES": "Valid package · limited capabilities",
    "TIER_A_PRIORITY_REVIEW": "Priority review",
    "TIER_B_STANDARD_REVIEW": "Standard review",
    "TIER_B_REVIEW": "Review required",
    "UNREVIEWED": "Unreviewed",
    "REVIEWED": "Reviewed",
    "UNAVAILABLE": "Unavailable",
    "TIER_C_LOW_CONFIDENCE_REVIEW": "Low confidence · review required",
    "TIER_D_DEPRIORITIZED": "Deprioritized · not cleared",
    "UNAVAILABLE_IN_PACKAGE": "Unavailable in package",
    "SUPPORTED": "Available",
    "UNAVAILABLE_ARTIFACT_NOT_PERSISTED": "Unavailable",
    "UNAVAILABLE_PROVIDER_RESOURCE_BLOCKED": "Provider unavailable",
    "account_address": "Account-level investigation",
    "connected_component_subgraph": "Component-level investigation",
    "synthetic_source_subgraph": "Synthetic structural investigation",
}


def friendly(value: Any) -> str:
    """Format saved values without converting absence into a scientific assertion."""
    if value is None:
        return "Unavailable"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, float):
        return f"{value:.4g}"
    text = str(value)
    return LABELS.get(text, text.replace("_", " ").capitalize() if "_" in text else text)


def escape(value: Any) -> str:
    """Escape every dynamic value inserted into our own HTML wrappers."""
    return html.escape(str(value), quote=True)


def apply_theme(st: Any, presentation: bool = False) -> None:
    """Apply central CSS using only own classes and Streamlit's content container."""
    st.markdown(CSS, unsafe_allow_html=True)
    if presentation:
        st.markdown(
            "<style>.console-value{font-size:1.7rem}.console-detail{font-size:1rem}</style>",
            unsafe_allow_html=True,
        )


def badges(st: Any, values: list[str]) -> None:
    """Render readable, text-based badges, without color-only meaning."""
    st.markdown(
        "".join(f'<span class="console-badge">{escape(v)}</span>' for v in values),
        unsafe_allow_html=True,
    )


def card(st: Any, title: str, value: Any, detail: str = "") -> None:
    """Render an escaped compact summary card."""
    st.markdown(
        f'<div class="console-card"><div class="console-label">{escape(title)}</div><div class="console-value">{escape(friendly(value))}</div><div class="console-detail">{escape(detail)}</div></div>',
        unsafe_allow_html=True,
    )


def empty(st: Any, title: str, description: str) -> None:
    """Explain unavailable capabilities and the useful next step."""
    st.markdown(
        f'<div class="console-card console-empty"><strong>{escape(title)}</strong><p>{escape(description)}</p></div>',
        unsafe_allow_html=True,
    )


def error_state(st: Any, title: str, impact: str, exc: Exception, *, debug: bool = False) -> None:
    """Keep failures visible; diagnostics are opt-in and never expose absolute paths."""
    logging.getLogger(__name__).warning(title, extra={"error_type": type(exc).__name__})
    st.error(title + " " + impact)
    if debug:
        from cetra_aml.dashboard.view_models import public_content

        with st.expander("Debug / Diagnostics"):
            st.code(public_content(type(exc).__name__ + ": " + str(exc)), language="text")
