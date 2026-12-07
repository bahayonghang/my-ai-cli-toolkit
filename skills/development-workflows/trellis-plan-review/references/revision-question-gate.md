# Reviser confirmation gate

This gate binds the **handoff reviser**, the agent that consumes the
copyable prompt in `handoff-prompt.md`. It does not bind the reviewer
who loaded this skill. The reviewer still does not ask, edit planning
artifacts, or run `task.py start`.

## Verify findings before classifying

Before splitting blockers into three classes or editing any planning artifact,
the handoff reviser must independently analyze and verify every `TPR-NN` finding
against the live planning artifacts (`task.json`, `prd.md`, `design.md`,
`implement.md`, `*.jsonl`), real repository code, tests, git state, AC-clause
traceability, and math/unit recomputations. Treat each finding as an unverified
hypothesis, never as a blind directive.

Assign one of five verdicts per `TPR-NN` (without modifying the review report):

- **Confirmed**: claim, evidence, and impact all hold -> enters three-class
  triage, confirmation gate, and plan revision.
- **Partially Confirmed**: core defect holds, but scope, location, severity, or
  `Route` is inaccurate -> only the evidence-backed verified core enters triage
  and revision; explicitly exclude the inaccurate part.
- **Rejected**: false positive, misread plan/code, arithmetic error, or
  contradicts a settled decision -> hard stop on editing planning artifacts;
  do not escalate as a class-3 question; report firsthand counter-evidence.
- **Stale**: already resolved or superseded since the review -> hard stop on
  editing; record current live state.
- **Unverified**: missing runtime surface/environment -> verify locally when
  feasible; if still unverified, hard stop on speculative edits.

Only `Confirmed` items (and the verified core of `Partially Confirmed` items)
may proceed to classification, structured confirmation, and write-back.

## Classify before writing

Split verified-pass remaining blockers into three classes:

1. Facts the repository can answer. Inspect the code, tests, configs, and
   artifacts. Do not ask.
2. Implementation choices inside already approved contracts and authority.
   Decide. Do not ask.
3. User-owned decisions that change scope, product semantics, risk, cost, or
   authorization. This includes mutually exclusive product options in a TPR
   `Route`, and start-front items the revision itself just introduced.

Only class 3 may use a structured question tool.

## Positive duty

When any class-3 item remains, call the host structured question tool **before**
continuing to write planning artifacts. One batch, at most four questions.
Each question has a recommended option and mutually exclusive choices.

Name the tool that actually exists on the host:

| Host | Tool in the handoff text |
| --- | --- |
| Claude Code | `AskUserQuestion` |
| Antigravity | `ask_question` |
| Oh My Pi | `ask` |
| Codex | `request_user_input` if that is the live tool, else the current equivalent; never invent a name |
| Other / none | the actual available equivalent; if none, one concise numbered question |

Confirm the live tool name first. Do not write a Claude-only tool name as a
callable API on another host.

## Dump-and-wait is forbidden

Do not list confirmation options as chat prose and wait for the user to type
“请使用 AskUserQuestion” or any reminder. That extra round is a defect.

If no class-3 item remains, do not ask ceremonially.

## Write back in the same turn

After answers arrive, write only the decided clauses into the named members'
`prd.md`, `design.md`, `implement.md`, and jsonl manifests. Apply every
blocking and should-fix TPR in the same session. Unique routes need no
question; take them.

If the write-back creates new class-3 items, run one more structured batch
(still ≤4). Never fall back to a dumped list.

## Still not start

Do not run `task.py start`, `finish`, or `archive`. Do not claim the plan is
approved. When the session ends, the plan must be ready for a later
implementation request without another reminder planning round.

## Negative exclusions

Do not ask about:

- repository-answerable facts
- ordinary implementation details
- whether to fix a TPR whose Route is unique
- ceremonial confirmation when class 3 is empty
