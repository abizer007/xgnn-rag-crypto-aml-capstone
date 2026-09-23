"""Presentation content and demo instructions bound to the frozen claim scope."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .contracts import read, require_writing, sha, write
from .deliverables import claim_text


def slides(root: Path) -> list[dict[str, Any]]:
    """Prepare a fifteen-minute core narrative with two supporting appendix slides."""
    require_writing(root)
    content = [
        (
            "CETRA-AML",
            "Temporal evaluation, graph utility and evidence boundaries",
            [],
            None,
            "Introduce the project as research and investigation support. Explain that final delivery preserves incomplete science.",
            "Do not call this a production AML system.",
            35,
        ),
        (
            "The investigation problem",
            "A prediction ranks a dataset target.\nAn investigation needs provenance and human judgment.\nA score does not establish criminality.",
            [],
            None,
            "Explain the difference between a transaction label, an account label and a legal finding. This difference governs every comparison.",
            "Do not equate a dataset label with guilt.",
            45,
        ),
        (
            "What the project built",
            "Dataset-specific prediction pipelines\nTemporal and topology controls\nGovernance and model-appropriate context\nA local evidence-inspection prototype",
            [],
            None,
            "Separate software implementation from scientific evaluation. The interfaces connect frozen artifacts and show unavailable states.",
            "Do not claim that integration validates the downstream science.",
            55,
        ),
        (
            "Three evidence classes",
            "REAL_BITCOIN: transaction and component tasks\nREAL_ETHEREUM: account features\nCONTROLLED_SYNTHETIC: AMLSim transactions",
            [],
            None,
            "Targets differ. Ethereum has no source graph/timeline for the same graph claims. AMLSim supports controlled methodology evidence. Never pool a global AP across these tasks.",
            "Synthetic evidence does not establish real-world performance.",
            50,
        ),
        (
            "Temporal evaluation and leakage",
            "Use the declared target unit and frozen split.\nRestrict feature and graph visibility.\nHistorical test exposure remains disclosed.\nFull derivation-audit coverage is incomplete.",
            [],
            None,
            "Mention that the final audit inspected actual split arrays and saved prediction parity. Split disjointness alone does not prove every feature or graph transform safe.",
            "Do not say pristine holdout or complete leakage elimination.",
            60,
        ),
        (
            "Average precision",
            "AP measures how positives concentrate near the top of a ranking.\nThresholded decisions answer a different question.\nAccuracy can conceal rare-positive failure.",
            [],
            None,
            "Explain precision and recall in plain terms. A ranking can contain useful information while a fixed threshold selects no useful candidates. No new policy tuning occurred in the final phase.",
            "Do not compare AP across incompatible prevalence and targets.",
            45,
        ),
        (
            "Temporal Elliptic comparison",
            "The registered feature baseline exceeds the registered GCN in mean AP.",
            ["C21-1", "C21-2"],
            "fig_five_seed_elliptic",
            "Point to the feature baseline and GCN. Error bars are descriptive seed dispersion, not confidence intervals. Neural seed and CPU/CUDA history are partly confounded.",
            "This does not rank all possible graph models.",
            80,
        ),
        (
            "Graph utility remains conditional",
            "Matched controls do not establish universal topology value.\nThe evidence is historical and setting-specific.",
            ["C21-3"],
            None,
            "Explain why no-edge and shuffled-edge controls ask different questions. A model-family comparison alone cannot isolate topology. Keep the inconclusive status visible.",
            "Do not say graphs always help or graphs are useless.",
            55,
        ),
        (
            "Imbalance intervention in AMLSim",
            "A positive weighted BCE component effect is descriptive synthetic evidence.",
            ["C22-P173-weighted_bce"],
            "fig_imbalance",
            "The comparison uses a frozen historical backbone. Fine-tuning seeds do not represent independently pretrained backbones. The claim remains DESCRIPTIVE_ONLY.",
            "Do not claim weighted BCE solves AML imbalance.",
            70,
        ),
        (
            "What the evidence changed",
            "Contrastive initialization remains inconclusive.\nSophisticated components were not consistently helpful.\nDirect temporal-channel removal retains other history.",
            ["C22-P171-pretrained", "C22-P170-no_temporal_channel"],
            None,
            "Explain that keeping negative and inconclusive findings is part of the capstone. P174 masks relation values; P175 removes one loss coefficient. Neither is a broader removal experiment.",
            "Do not advertise unproven architectural benefits.",
            65,
        ),
        (
            "Explanation and review governance",
            "Ethereum: TreeSHAP interface\nElliptic2: component context\nAMLSim: motif and structural context\nHuman review remains required",
            [],
            None,
            "Describe the available interfaces without introducing a new explanation-quality claim. Calibration has a separate validation policy. Intrinsic explanation remains incomplete.",
            "SHAP is not causality; motif is not proof.",
            55,
        ),
        (
            "The investigator-support prototype",
            "Frozen cases and source provenance\nExplicit prediction/report unavailable states\nLocal dashboard with no live generation",
            ["C21-4"],
            None,
            "Transition to the demo. Show how the system distinguishes absent science from a negative measured outcome. Runtime validation is not a usability study.",
            "Do not claim improved investigation time or trust.",
            45,
        ),
        (
            "Unresolved scientific work",
            "Human relevance judgments incomplete\nReal report generation blocked\nCross-chain transfer not evaluated\nIntrinsic explanation incomplete",
            ["C21-4", "C21-5", "C22-P176"],
            None,
            "Read these limitations directly. There are no real report-quality measurements or canonical selected retriever. These were not manufactured to complete a checklist.",
            "Do not describe missing experiments as zero performance.",
            60,
        ),
        (
            "Demonstration",
            "Ethereum: score, governance, TreeSHAP, source evidence\nElliptic2: component context and explanation limits\nAMLSim: synthetic banner and unavailable states\nFallback: frozen figures and runbook",
            [],
            None,
            "Use the prepared localhost runbook. Allow a short view of each case type. If the server fails, use the appendix and frozen figures immediately. Never invoke a report provider.",
            "Keep private identifiers out of audience-visible exports.",
            80,
        ),
        (
            "Reproducibility and responsible use",
            "Reviewed worktree overlay required\nClean environment blocked by offline dependencies\nRisk score is not guilt; retrieved evidence is not a legal conclusion\nNo autonomous adverse action",
            [],
            None,
            "Distinguish copied hash parity from regenerated output parity. Python 3.11 is not verified. Dataset rights remain source-specific and some unresolved.",
            "Do not claim a Git clone alone reproduces the project.",
            55,
        ),
        (
            "Contributions and conclusion",
            "A supported task-specific comparison\nDescriptive and inconclusive findings retained\nTraceable publication and investigation artifacts\nFinal delivery over partial scientific evidence",
            ["C21-1", "C21-3", "C22-P173-weighted_bce"],
            None,
            "Close with the evidence that survived rather than the architecture originally hoped for. The project is not fully scientifically complete.",
            "Do not claim all planned scientific work succeeded.",
            45,
        ),
        (
            "Appendix: intervention boundaries",
            "P170: direct temporal fusion removed, other history retained\nP174: relation values masked, raw edges retained\nP175: subgraph BCE removed, other supervision retained",
            [
                "C22-P170-no_temporal_channel",
                "C22-P174-causal_augmentation",
                "C22-P175-no_subgraph_bce",
            ],
            None,
            "Use this if asked exactly what an ablation removed. Refer to the frozen comparison records.",
            "Do not broaden the interventions.",
            0,
        ),
        (
            "Appendix: offline fallback",
            "Open the frozen Elliptic and imbalance figures.\nExplain unavailable reports and human evaluation.\nShow artifact provenance and the task ledger.\nNo internet, inference or provider is needed.",
            ["C21-1", "C21-4"],
            None,
            "This is the fallback if the dashboard is unavailable. State clearly that it is a static evidence walkthrough, not a live investigation.",
            "Do not claim a live demonstration succeeded if only fallback was used.",
            0,
        ),
    ]
    return [
        {
            "number": i + 1,
            "title": title,
            "body": body,
            "claims": claims,
            "figure": figure,
            "goal": title,
            "say": say,
            "do_not_overclaim": caution,
            "transition": content[i + 1][0] if i + 1 < len(content) else "Questions",
            "seconds": seconds,
            "appendix": i >= 16,
        }
        for i, (title, body, claims, figure, say, caution, seconds) in enumerate(content)
    ]


def generate(root: Path) -> None:
    """Write every slide, speaker note, claim binding and offline demo instruction."""
    records = slides(root)
    audited = {
        c["id"]: c for c in read(root, "publication_registry/phase24_audited_claims.yaml")["claims"]
    }
    lines = [
        "# CETRA-AML Final Presentation",
        "",
        "Core presentation with appendix. All scientific limitations are part of the visible content.",
        "",
    ]
    notes = ["# Speaker notes", ""]
    ledger = []
    for slide in records:
        lines += [f"## Slide {slide['number']}: {slide['title']}", "", slide["body"], ""]
        for identifier in slide["claims"]:
            lines += [claim_text(audited[identifier]), ""]
            ledger.append(
                {
                    "slide": slide["number"],
                    "id": identifier,
                    "status": audited[identifier]["claim"]["status"],
                    "artifacts": audited[identifier]["artifacts"],
                    "source": audited[identifier]["source"],
                    "limitations": audited[identifier]["claim"].get("limitations", []),
                }
            )
        if slide["figure"]:
            lines += [f"![{slide['figure']}](../publication/figures/{slide['figure']}.png)", ""]
        notes += [
            f"## Slide {slide['number']}: {slide['title']}",
            "",
            f"Goal: {slide['goal']}",
            f"Say: {slide['say']}",
            f"Do not overclaim: {slide['do_not_overclaim']}",
            f"Transition: {slide['transition']}",
            f"Approximate seconds: {slide['seconds']}",
            "Sources: " + "; ".join(audited[c]["source"] for c in slide["claims"]),
            "",
        ]
    write(
        root,
        "presentation/slides.json",
        {
            "schema_version": "1.0.0",
            "core_slides": 16,
            "appendix_slides": 2,
            "planned_seconds": sum(s["seconds"] for s in records),
            "slides": records,
        },
    )
    write(root, "presentation/final_presentation.md", "\n".join(lines))
    write(root, "presentation/speaker_notes.md", "\n".join(notes))
    write(root, "presentation/claim_ledger.json", {"schema_version": "1.0.0", "claims": ledger})
    write(
        root,
        "presentation/asset_map.yaml",
        {
            "schema_version": "1.0.0",
            "figures": {
                f"publication/figures/{s['figure']}.png": sha(
                    root / f"publication/figures/{s['figure']}.png"
                )
                for s in records
                if s["figure"]
            },
        },
    )
    write(
        root,
        "presentation/demo_runbook.md",
        """# Frozen local demonstration

Run from the reviewed D:\\Capstone worktree with the existing isolated dashboard environment.

```powershell
.\\.venv-dashboard\\Scripts\\python.exe scripts/run_phase20_dashboard.py --real-local --validate
.\\.venv-dashboard\\Scripts\\python.exe scripts/run_phase20_dashboard.py --real-local --smoke --port 8524
.\\.venv-dashboard\\Scripts\\python.exe scripts/run_phase20_dashboard.py --real-local --headless --port 8524
```

The launch binds to 127.0.0.1. Open http://127.0.0.1:8524 locally. Stop the interactive server with Ctrl+C after the demonstration. The bounded smoke command records startup, health and shutdown and stops its own server.

1. Show the case queue and the frozen-package scope.
2. Open an Ethereum case: model score, governance, TreeSHAP, saved evidence and report-unavailable state. SHAP is not causality.
3. Open an Elliptic2 case: component context and explicit intrinsic-explanation limitation.
4. Open an AMLSim case: keep CONTROLLED_SYNTHETIC visible and explain prediction-unavailable handling.
5. Show provenance and package hash without exporting private identifiers.
6. Show the report-provider blocked state. Real-report quality remains BLOCKED_UPSTREAM [C21-4].

No live training, inference, retrieval, provider call, internet or external API is part of this demonstration. Runtime validation is not investigator usability evidence. Human review is required; score is not guilt and retrieved evidence is not a legal conclusion.

## Offline fallback

If startup or a case fails, stop the server and use final_presentation.pptx (or final_presentation.md), the saved Elliptic/imbalance figures and appendix. Explain the package fields and unavailable state from the runbook. Label this a static evidence walkthrough. Do not claim live execution succeeded. Never open raw datasets or partial annotations to improvise a case.
""",
    )
    write(
        root,
        "presentation/demo_checklist.md",
        """# Demonstration checklist

- Validate the frozen local packages in .venv-dashboard.
- Confirm localhost binding, no active provider, and no inference/training action.
- Keep synthetic and unavailable-state labels visible.
- Keep the static figures, deck and runbook open for fallback.
- Do not expose raw addresses, secrets or private annotation files.
- Use the bounded smoke receipt for startup/health/shutdown evidence.
- Stop the server after use and verify the port is closed.
- State that human relevance, real reports and usability remain unvalidated.
""",
    )
