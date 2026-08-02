"""Typed Phase 1 interfaces for all later CETRA-AML components.

The protocols intentionally contain no production dataset, model, retrieval,
generation, or dashboard implementation.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Protocol

Record = Mapping[str, object]


class DatasetAdapter(Protocol):
    """Expose the complete Phase 2 lifecycle for one declared dataset source."""

    @property
    def dataset_name(self) -> str: ...

    @property
    def dataset_version(self) -> str: ...

    def describe(self) -> Record: ...

    def source_manifest(self) -> Record: ...

    def required_raw_files(self) -> Sequence[str]: ...

    def detect_local_files(self) -> Record: ...

    def acquire(self, *, offline: bool = False, dry_run: bool = False) -> Record: ...

    def verify_checksums(self) -> Record: ...

    def extract(self, *, force: bool = False) -> Record: ...

    def validate_raw(self) -> Record: ...

    def prepare(self, *, fixture: bool = False, force: bool = False) -> Record: ...

    def validate_prepared(self) -> Record: ...

    def load_metadata(self) -> Record: ...

    def load_nodes(self) -> object: ...

    def load_edges(self) -> object: ...

    def load_labels(self) -> object: ...

    def load_subgraphs(self) -> object: ...

    def load_typologies(self) -> object: ...

    def statistics(self) -> Record: ...

    def status(self) -> Record: ...

    def clean_interim(self) -> Record: ...

    def fingerprint(self) -> Record: ...

    def adapt(self, source: Path, config: Record) -> Record: ...


class DatasetValidator(Protocol):
    """Validate dataset structure, labels, timestamps, edges and provenance."""

    def validate(self, dataset: Record) -> Sequence[Record]: ...


class SplitProvider(Protocol):
    """Create or load an immutable, leakage-safe split manifest."""

    def provide(self, dataset: Record, protocol: str, config: Record) -> Record: ...


class GraphBuilder(Protocol):
    """Build a directed temporal attributed or heterogeneous graph record."""

    def build(self, dataset: Record, split_manifest: Record, config: Record) -> Record: ...


class FeatureBuilder(Protocol):
    """Fit training-only feature transformations and emit a manifest."""

    def fit(self, training_data: Record, config: Record) -> Record: ...

    def transform(self, data: Record, fitted_state: Record) -> Record: ...


class MotifDetector(Protocol):
    """Identify laundering-motif candidates and supporting graph elements."""

    def detect(self, graph: Record, targets: Sequence[str]) -> Sequence[Record]: ...


class AMLModel(Protocol):
    """Common auditable lifecycle for an AML risk model."""

    def fit(self, training_data: Record, validation_data: Record, config: Record) -> Record: ...

    def predict(self, data: Record) -> Sequence[Record]: ...


class NodeRiskModel(AMLModel, Protocol):
    """Predict transaction- or entity-level illicit risk."""


class SubgraphRiskModel(AMLModel, Protocol):
    """Predict suspicious-subgraph or laundering-path risk."""


class TypologyModel(AMLModel, Protocol):
    """Predict laundering typology only where labels are declared."""


class ImbalanceStrategy(Protocol):
    """Apply a declared training-only imbalance intervention."""

    def apply(self, training_data: Record, config: Record) -> Record: ...


class GraphAugmentor(Protocol):
    """Create post-split training augmentations from permitted anchors."""

    def augment(self, training_graph: Record, config: Record) -> Record: ...


class Explainer(Protocol):
    """Generate node, edge, feature and/or subgraph masks."""

    def explain(self, model: AMLModel, graph: Record, target_id: str, config: Record) -> Record: ...


class ExplanationEvaluator(Protocol):
    """Evaluate explanation fidelity, stability, compactness and motif agreement."""

    def evaluate(self, explanation: Record, context: Record) -> Record: ...


class ProbabilityCalibrator(Protocol):
    """Fit calibration on validation predictions only."""

    def fit(self, predictions: Sequence[Record], labels: Sequence[int]) -> Record: ...

    def calibrate(self, predictions: Sequence[Record], state: Record) -> Sequence[Record]: ...


class AbstentionPolicy(Protocol):
    """Map calibrated predictions to select/review/abstain decisions."""

    def decide(self, calibrated_prediction: Record, config: Record) -> Record: ...


class CorpusLoader(Protocol):
    """Load versioned documents with provenance and permitted-use status."""

    def load(self, manifest: Record) -> Iterable[Record]: ...


class DocumentParser(Protocol):
    """Parse one document without losing page/section provenance."""

    def parse(self, document: Record) -> Sequence[Record]: ...


class Chunker(Protocol):
    """Create provenance-preserving retrieval passages."""

    def chunk(self, parsed_document: Sequence[Record], config: Record) -> Sequence[Record]: ...


class Embedder(Protocol):
    """Create versioned vector representations."""

    def embed(self, passages: Sequence[Record], config: Record) -> Sequence[Record]: ...


class Retriever(Protocol):
    """Retrieve candidate passages under a declared track and budget."""

    def retrieve(self, query: Record, top_k: int, config: Record) -> Sequence[Record]: ...


class Reranker(Protocol):
    """Rerank retrieved candidates without changing source records."""

    def rerank(
        self, query: Record, passages: Sequence[Record], config: Record
    ) -> Sequence[Record]: ...


class RetrievalEvaluator(Protocol):
    """Evaluate results against held-out passage judgments."""

    def evaluate(self, results: Sequence[Record], judgments: Sequence[Record]) -> Record: ...


class InvestigationContextBuilder(Protocol):
    """Assemble only validated detector, explanation, motif and evidence records."""

    def build(self, inputs: Sequence[Record]) -> Record: ...


class GroundedReportGenerator(Protocol):
    """Generate a schema-constrained report without altering detector output."""

    def generate(self, context: Record, config: Record) -> Record: ...


class CitationVerifier(Protocol):
    """Verify citations against retrieved passages and source metadata."""

    def verify(self, report: Record, passages: Sequence[Record]) -> Sequence[Record]: ...


class UnsupportedClaimDetector(Protocol):
    """Identify report claims lacking cited passage support."""

    def detect(self, report: Record, passages: Sequence[Record]) -> Sequence[Record]: ...


class DashboardDataProvider(Protocol):
    """Provide read-only access to frozen investigation packages."""

    def get_case(self, case_id: str) -> Record: ...


class ExperimentRunner(Protocol):
    """Run a preregistered experiment and return a schema-valid result."""

    def run(self, experiment: Record) -> Record: ...


class ArtifactRegistry(Protocol):
    """Register checksummed artifacts and provenance."""

    def register(self, artifact: Path, metadata: Record) -> Record: ...

    def resolve(self, artifact_id: str) -> Record: ...
