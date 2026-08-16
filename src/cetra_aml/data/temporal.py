"""Causal temporal feature and transaction-window engineering."""

from __future__ import annotations

import math
from collections import defaultdict, deque
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any, cast

from cetra_aml.data.models import JsonRecord


def parse_timestamp(value: object, *, wall_clock: bool) -> float:
    """Parse numeric/native time or a documented wall-clock timestamp."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    if not isinstance(value, str) or not value.strip():
        raise ValueError("missing timestamp")
    if not wall_clock:
        try:
            return float(value)
        except ValueError as exc:
            raise ValueError("non-numeric native timestamp") from exc
    normalized = value.strip().replace("Z", "+00:00")
    parsed: datetime | None = None
    for pattern in (None, "%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M:%S%z"):
        try:
            parsed = (
                datetime.fromisoformat(normalized)
                if pattern is None
                else datetime.strptime(normalized, pattern)
            )
            break
        except ValueError:
            continue
    if parsed is None:
        raise ValueError(f"invalid wall-clock timestamp: {value}")
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.timestamp()


def _summary(history: deque[tuple[float, float, str]]) -> JsonRecord:
    amounts = [item[1] for item in history]
    if not amounts:
        return {
            "count": 0,
            "amount": 0.0,
            "mean": 0.0,
            "standard_deviation": 0.0,
            "minimum": None,
            "maximum": None,
        }
    mean = sum(amounts) / len(amounts)
    variance = sum((value - mean) ** 2 for value in amounts) / len(amounts)
    return {
        "count": len(amounts),
        "amount": sum(amounts),
        "mean": mean,
        "standard_deviation": math.sqrt(variance),
        "minimum": min(amounts),
        "maximum": max(amounts),
    }


def causal_transaction_features(
    transactions: Sequence[dict[str, Any]],
    *,
    windows: Sequence[float],
    event_count_windows: Sequence[int] = (),
    wall_clock: bool,
    timezone: str | None = None,
) -> JsonRecord:
    """Compute previous-event-only fixed-width and event-count rolling features."""
    if wall_clock and not timezone:
        raise ValueError("wall-clock features require an explicit timezone")
    if not windows or any(window <= 0 for window in windows):
        raise ValueError("temporal windows must be positive")
    if any(window <= 0 for window in event_count_windows):
        raise ValueError("event-count windows must be positive")
    normalized: list[dict[str, Any]] = []
    for row in transactions:
        normalized.append(
            {**row, "_time": parse_timestamp(row.get("timestamp"), wall_clock=wall_clock)}
        )
    normalized.sort(key=lambda row: (row["_time"], str(row["id"])))
    incoming: dict[str, dict[float, deque[tuple[float, float, str]]]] = defaultdict(
        lambda: {window: deque() for window in windows}
    )
    outgoing: dict[str, dict[float, deque[tuple[float, float, str]]]] = defaultdict(
        lambda: {window: deque() for window in windows}
    )
    first_activity: dict[str, float] = {}
    last_incoming: dict[str, float] = {}
    last_outgoing: dict[str, float] = {}
    incoming_events: dict[str, deque[tuple[float, float, str]]] = defaultdict(deque)
    outgoing_events: dict[str, deque[tuple[float, float, str]]] = defaultdict(deque)
    rows: list[JsonRecord] = []
    dataset_start = normalized[0]["_time"] if normalized else 0.0
    for row in normalized:
        identifier = str(row["id"])
        source, target = str(row["source"]), str(row["target"])
        current = float(row["_time"])
        try:
            amount = float(row.get("amount", 0.0))
        except (TypeError, ValueError):
            raise ValueError(f"invalid amount for {identifier}") from None
        first_activity.setdefault(source, current)
        first_activity.setdefault(target, current)
        features: JsonRecord = {
            "record_id": identifier,
            "raw_timestamp": row.get("timestamp"),
            "normalized_timestamp": current,
            "relative_time_since_dataset_start": current - dataset_start,
            "source_time_since_first_activity": current - first_activity[source],
            "target_time_since_first_activity": current - first_activity[target],
            "time_since_previous_outgoing": current - last_outgoing[source]
            if source in last_outgoing
            else None,
            "time_since_previous_incoming": current - last_incoming[target]
            if target in last_incoming
            else None,
        }
        for window in sorted(windows):
            for direction, history in (
                ("outgoing", outgoing[source][window]),
                ("incoming", incoming[target][window]),
            ):
                while history and history[0][0] < current - window:
                    history.popleft()
                summary = _summary(history)
                prefix = f"window_{window:g}_{direction}"
                for key, value in summary.items():
                    features[f"{prefix}_{key}"] = value
                features[f"{prefix}_unique_counterparties"] = len({item[2] for item in history})
                features[f"{prefix}_velocity"] = len(history) / window
        for window in sorted(event_count_windows):
            for direction, history in (
                ("outgoing", outgoing_events[source]),
                ("incoming", incoming_events[target]),
            ):
                selected = list(history)[-window:]
                prefix = f"last_{window}_events_{direction}"
                features[f"{prefix}_count"] = len(selected)
                features[f"{prefix}_amount"] = sum(value for _, value, _ in selected)
                features[f"{prefix}_unique_counterparties"] = len(
                    {counterparty for _, _, counterparty in selected}
                )
        if wall_clock:
            moment = datetime.fromtimestamp(current, tz=UTC)
            features["time_of_day_hour_utc"] = moment.hour
            features["day_of_week_utc"] = moment.weekday()
        rows.append(features)
        for window in windows:
            outgoing[source][window].append((current, amount, target))
            incoming[target][window].append((current, amount, source))
        outgoing_events[source].append((current, amount, target))
        incoming_events[target].append((current, amount, source))
        last_outgoing[source] = current
        last_incoming[target] = current
    return {
        "schema_version": "1.0.0",
        "causal": True,
        "tie_policy": "timestamp_then_stable_identifier",
        "window_boundary": "inclusive_left_previous_records_only",
        "wall_clock": wall_clock,
        "timezone": timezone if wall_clock else "NOT_APPLICABLE",
        "windows": sorted(windows),
        "event_count_windows": sorted(event_count_windows),
        "features": rows,
    }


def validate_causality(
    original: Sequence[dict[str, Any]],
    future_augmented: Sequence[dict[str, Any]],
    *,
    windows: Sequence[float],
    wall_clock: bool,
    timezone: str | None = None,
) -> JsonRecord:
    """Adversarially verify that inserted future rows cannot alter past features."""
    baseline = causal_transaction_features(
        original, windows=windows, wall_clock=wall_clock, timezone=timezone
    )
    augmented = causal_transaction_features(
        future_augmented, windows=windows, wall_clock=wall_clock, timezone=timezone
    )
    baseline_rows = {
        str(row["record_id"]): row for row in cast(list[dict[str, Any]], baseline["features"])
    }
    augmented_rows = {
        str(row["record_id"]): row for row in cast(list[dict[str, Any]], augmented["features"])
    }
    changed = [
        identifier
        for identifier, row in baseline_rows.items()
        if augmented_rows.get(identifier) != row
    ]
    return {"valid": not changed, "changed_past_records": changed}
