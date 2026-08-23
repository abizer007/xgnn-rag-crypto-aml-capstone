"""Provider-agnostic, schema-first illicit-subgraph synthesis for Phase 8."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from typing import Any, Protocol, cast

import numpy as np
from numpy.typing import NDArray

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.schema_validation import validate_record

VERIFIED_SYNTHESIS_TYPOLOGIES = ("cycle", "fan_in")


@dataclass(frozen=True, slots=True)
class ScenarioEdge:
    """One directed, relatively ordered semantic transaction edge."""

    source_role: str
    destination_role: str
    relative_step: int


@dataclass(frozen=True, slots=True)
class LaunderingScenario:
    """Strict semantic structure returned by an LLM provider or deterministic fixture."""

    scenario_id: str
    intended_source_typology: str
    number_of_accounts: int
    number_of_transactions: int
    directed_edge_pattern: tuple[ScenarioEdge, ...]
    split_merge_structure: str
    role_assignments: dict[str, str]
    constraints: tuple[str, ...]

    def to_record(self) -> dict[str, Any]:
        """Return and validate the schema-ready scenario representation."""
        record = cast(dict[str, Any], json.loads(json.dumps(asdict(self))))
        record["schema_version"] = "1.0.0"
        validate_record(record, "synthetic_scenario")
        return record


@dataclass(frozen=True, slots=True)
class CompiledSyntheticSubgraph:
    """Deterministically compiled graph with training-conditioned numeric attributes."""

    scenario_id: str
    typology: str
    account_ids: tuple[str, ...]
    transaction_ids: tuple[str, ...]
    source_accounts: tuple[str, ...]
    destination_accounts: tuple[str, ...]
    relative_steps: tuple[int, ...]
    amounts: tuple[float, ...]
    transaction_types: tuple[int, ...]
    provenance: dict[str, Any]

    @property
    def fingerprint(self) -> str:
        """Hash graph structure and numeric values without treating IDs as raw transactions."""
        return stable_sha256(cast(Any, asdict(self)))


class ScenarioProvider(Protocol):
    """Minimal provider interface; credentials remain outside repository artifacts."""

    @property
    def model_name(self) -> str:
        """Return the provider model identifier."""

    def generate(self, prompt: str, *, seed: int) -> str:
        """Return strict JSON text for one constrained scenario."""


class ProviderUnavailableError(RuntimeError):
    """Raised when no configured real LLM provider can execute generation."""


class UnavailableScenarioProvider:
    """Explicit offline provider used to verify honest blocked behavior."""

    @property
    def model_name(self) -> str:
        """Return the non-provider marker."""
        return "UNAVAILABLE"

    def generate(self, prompt: str, *, seed: int) -> str:
        """Fail without attempting network access or reading credentials."""
        del prompt, seed
        raise ProviderUnavailableError("no usable LLM provider is configured")


def synthesis_prompt(schema_text: str) -> str:
    """Build the bounded semantic-only prompt; numeric feature invention is prohibited."""
    return (
        "Return one JSON object that validates against the supplied schema. "
        "Use only the verified typology labels cycle or fan_in. Specify accounts, directed edges, "
        "relative ordering, roles, and constraints. Do not invent amounts, account identifiers, "
        "real transaction identifiers, or free-form prose. Schema: " + schema_text
    )


def scenario_from_json(payload: str) -> LaunderingScenario:
    """Parse strict provider JSON and reject prose, malformed, or unsupported scenarios."""
    try:
        record = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise ValueError("provider output is not strict JSON") from exc
    if not isinstance(record, dict):
        raise ValueError("provider output must be one JSON object")
    validate_record(record, "synthetic_scenario")
    typology = str(record["intended_source_typology"])
    if typology not in VERIFIED_SYNTHESIS_TYPOLOGIES:
        raise ValueError("unsupported or source-unverified synthesis typology")
    edges = tuple(ScenarioEdge(**edge) for edge in record["directed_edge_pattern"])
    scenario = LaunderingScenario(
        scenario_id=str(record["scenario_id"]),
        intended_source_typology=typology,
        number_of_accounts=int(record["number_of_accounts"]),
        number_of_transactions=int(record["number_of_transactions"]),
        directed_edge_pattern=edges,
        split_merge_structure=str(record["split_merge_structure"]),
        role_assignments={
            str(key): str(value) for key, value in record["role_assignments"].items()
        },
        constraints=tuple(str(value) for value in record["constraints"]),
    )
    validate_scenario_semantics(scenario)
    return scenario


def validate_scenario_semantics(scenario: LaunderingScenario) -> None:
    """Enforce typology, cardinality, role, and ordering semantics before compilation."""
    if scenario.intended_source_typology not in VERIFIED_SYNTHESIS_TYPOLOGIES:
        raise ValueError("only source-verified cycle and fan_in typologies are allowed")
    if len(scenario.directed_edge_pattern) != scenario.number_of_transactions:
        raise ValueError("scenario edge and transaction counts differ")
    roles = set(scenario.role_assignments)
    referenced = {
        role
        for edge in scenario.directed_edge_pattern
        for role in (edge.source_role, edge.destination_role)
    }
    if referenced != roles or len(roles) != scenario.number_of_accounts:
        raise ValueError("scenario roles do not exactly cover the declared accounts")
    steps = [edge.relative_step for edge in scenario.directed_edge_pattern]
    if any(step < 0 for step in steps) or steps != sorted(steps):
        raise ValueError("scenario relative steps must be non-negative and ordered")
    if scenario.intended_source_typology == "cycle":
        directed = {
            (edge.source_role, edge.destination_role) for edge in scenario.directed_edge_pattern
        }
        if not any((right, left) in directed for left, right in directed) and len(roles) > 2:
            first = scenario.directed_edge_pattern[0].source_role
            last = scenario.directed_edge_pattern[-1].destination_role
            if first != last:
                raise ValueError("cycle scenario does not close its directed path")
    if scenario.intended_source_typology == "fan_in":
        destinations = [edge.destination_role for edge in scenario.directed_edge_pattern]
        if max(destinations.count(value) for value in set(destinations)) < 2:
            raise ValueError("fan_in scenario lacks a shared collector")


def compile_scenario(
    scenario: LaunderingScenario,
    *,
    training_amounts: NDArray[np.float64],
    training_step_gaps: NDArray[np.int64],
    training_transaction_types: NDArray[np.int64],
    split: str,
    seed: int,
    provider_metadata: dict[str, Any],
) -> CompiledSyntheticSubgraph:
    """Compile semantics and sample numeric attributes only from training empirical arrays."""
    validate_scenario_semantics(scenario)
    if split != "train":
        raise PermissionError("synthetic numeric features may be assigned from training data only")
    arrays = (training_amounts, training_step_gaps, training_transaction_types)
    if any(values.ndim != 1 or len(values) == 0 for values in arrays):
        raise ValueError("training empirical arrays must be non-empty vectors")
    if not np.all(np.isfinite(training_amounts)) or np.any(training_amounts <= 0):
        raise ValueError("training amount distribution must be finite and positive")
    rng = np.random.default_rng(seed)
    count = scenario.number_of_transactions
    amount_indices = rng.integers(0, len(training_amounts), size=count)
    type_indices = rng.integers(0, len(training_transaction_types), size=count)
    gap_indices = rng.integers(0, len(training_step_gaps), size=max(count - 1, 1))
    sampled_gaps = np.maximum(training_step_gaps[gap_indices].astype(np.int64), 1)
    base_steps = np.asarray(
        [edge.relative_step for edge in scenario.directed_edge_pattern], dtype=np.int64
    )
    if count > 1:
        empirical_steps = np.concatenate(([0], np.cumsum(sampled_gaps[: count - 1])))
        steps = np.maximum.accumulate(base_steps + empirical_steps)
    else:
        steps = base_steps
    role_order = tuple(sorted(scenario.role_assignments))
    namespace = f"synthetic:llm_guided:{scenario.scenario_id}:s{seed}"
    role_to_account = {
        role: f"{namespace}:account:{offset:03d}" for offset, role in enumerate(role_order)
    }
    edges = scenario.directed_edge_pattern
    prompt_fingerprint = str(provider_metadata.get("prompt_fingerprint", "UNAVAILABLE"))
    provenance = {
        "semantic_source": str(provider_metadata.get("semantic_source", "UNKNOWN")),
        "provider_model": str(provider_metadata.get("provider_model", "UNAVAILABLE")),
        "generation_settings": provider_metadata.get("generation_settings", {}),
        "prompt_fingerprint": prompt_fingerprint,
        "response_checksum": str(provider_metadata.get("response_checksum", "UNAVAILABLE")),
        "generated_at": str(provider_metadata.get("generated_at", "UNAVAILABLE")),
        "generation_seed": seed,
        "numeric_source_partition": "train",
        "numeric_distribution_fingerprint": stable_sha256(
            {
                "amounts": training_amounts.tolist(),
                "step_gaps": training_step_gaps.tolist(),
                "transaction_types": training_transaction_types.tolist(),
            }
        ),
        "llm_numeric_values_used": False,
        "credentials_recorded": False,
    }
    return CompiledSyntheticSubgraph(
        scenario_id=scenario.scenario_id,
        typology=scenario.intended_source_typology,
        account_ids=tuple(role_to_account[role] for role in role_order),
        transaction_ids=tuple(f"{namespace}:transaction:{offset:03d}" for offset in range(count)),
        source_accounts=tuple(role_to_account[edge.source_role] for edge in edges),
        destination_accounts=tuple(role_to_account[edge.destination_role] for edge in edges),
        relative_steps=tuple(int(value) for value in steps),
        amounts=tuple(float(value) for value in training_amounts[amount_indices]),
        transaction_types=tuple(int(value) for value in training_transaction_types[type_indices]),
        provenance=provenance,
    )


def execute_provider_generation(
    provider: ScenarioProvider,
    *,
    schema_text: str,
    seed: int,
) -> tuple[LaunderingScenario | None, dict[str, Any]]:
    """Execute one provider call or return an honest blocked execution record."""
    prompt = synthesis_prompt(schema_text)
    prompt_fingerprint = stable_sha256(prompt)
    try:
        response = provider.generate(prompt, seed=seed)
    except ProviderUnavailableError as exc:
        return None, {
            "implementation_status": "COMPLETE",
            "real_llm_execution_status": "EXECUTION_BLOCKED_NO_PROVIDER",
            "provider_model": provider.model_name,
            "prompt_fingerprint": prompt_fingerprint,
            "error": str(exc),
            "credentials_recorded": False,
        }
    scenario = scenario_from_json(response)
    return scenario, {
        "implementation_status": "COMPLETE",
        "real_llm_execution_status": "EXECUTED",
        "provider_model": provider.model_name,
        "generation_settings": {"structured_json": True, "seed": seed},
        "prompt_fingerprint": prompt_fingerprint,
        "response_checksum": stable_sha256(response),
        "generated_at": datetime.now(UTC).isoformat(),
        "credentials_recorded": False,
    }


def deterministic_fixture_scenarios() -> tuple[LaunderingScenario, ...]:
    """Return schema-valid CI fixtures that are never represented as real LLM output."""
    cycle = LaunderingScenario(
        scenario_id="fixture-cycle-001",
        intended_source_typology="cycle",
        number_of_accounts=3,
        number_of_transactions=3,
        directed_edge_pattern=(
            ScenarioEdge("origin", "relay", 0),
            ScenarioEdge("relay", "return", 1),
            ScenarioEdge("return", "origin", 2),
        ),
        split_merge_structure="single directed cycle",
        role_assignments={"origin": "source", "relay": "intermediary", "return": "return"},
        constraints=("directed cycle closes", "relative ordering is monotone"),
    )
    fan_in = LaunderingScenario(
        scenario_id="fixture-fan-in-001",
        intended_source_typology="fan_in",
        number_of_accounts=4,
        number_of_transactions=3,
        directed_edge_pattern=(
            ScenarioEdge("source_a", "collector", 0),
            ScenarioEdge("source_b", "collector", 1),
            ScenarioEdge("source_c", "collector", 2),
        ),
        split_merge_structure="three sources merge at one collector",
        role_assignments={
            "source_a": "source",
            "source_b": "source",
            "source_c": "source",
            "collector": "collector",
        },
        constraints=("collector has at least two incoming transfers",),
    )
    for scenario in (cycle, fan_in):
        scenario.to_record()
        validate_scenario_semantics(scenario)
    return cycle, fan_in
