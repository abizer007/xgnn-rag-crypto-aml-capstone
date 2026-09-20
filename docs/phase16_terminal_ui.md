# Phase 16 terminal controls

This is a presentation-only supplement to the frozen annotation guidelines.
The existing attestation, person code, locks, package verification and append-only
annotation format remain in effect. Run from `D:\Capstone`:

```powershell
.\.venv\Scripts\python.exe scripts\annotate_phase16.py --annotator ANN_A
```

Use `ANN_B` for the second independent human. Add `--status` for the unchanged
JSON status output without entering annotation.

After authentication the terminal shows one blinded item, its complete metadata,
separate QUERY and EVIDENCE blocks, and durable completion progress. Text wraps
to terminal width, retaining paragraphs and all content. Scroll normally for long
items. The console clears on advancing; the legend follows the full evidence.

Press 0, 1, 2 or 3 once to save that human judgment and advance immediately.
There is no default grade and Enter is unnecessary. X is also a single-key
command, but the frozen protocol requires a human-written rendering/context
failure reason before saving; enter that reason and press Enter. No reason is
generated. N optionally records a note before selecting a judgment. Empty X
reasons are rejected. Notes are reset for each item.

Press ? for the fixed rubric/help, P for progress, or Q to quit without judging
the current item. Invalid keys do not save anything. Submitted judgments cannot
be edited here. Each saved row is flushed and synced before the next item appears.
Resume with the same command at the first uncompleted item. A crash-damaged row
or stale lock still requires the existing documented evaluator repair procedure.

An interactive terminal is required for judgment entry. Windows uses
`msvcrt.getwch()`; no GUI framework or relevance assistance is involved.
