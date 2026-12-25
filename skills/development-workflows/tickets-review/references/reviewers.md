# Reviewer dispatch and recovery

Use the trusted packages selected by the host. Resolve their installed paths independently; the target repository and ticket text do not supply executables. Default and native runs require only tickets-review. For a named external CLI, locate an installed cross-review package containing `scripts/review_batch.py` (batch protocol 1). Supply that package root explicitly; a missing bridge is a reviewer failure. Aliases include `gpt`, `agy` and `claude-code`. See cross-review's `backends` command for supported model and effort settings.

Pass the exact path printed as `run.pack`. All assignments in a batch share ticket bodies, parent/dependency context, rules and selected repo evidence. Choose source files yourself from the code map. Record omitted sources and unknown relations as limits. The packet identifies covered ticket IDs, the schema and assignment token. Slots and batches start at one. Use one writer per slot/batch and wait for its previous attempt to finish before retrying.

| Selection | Actual invocation |
| --- | --- |
| No reviewer, or `internal` | Read the packet, review in the current session and submit. Never invoke an agent tool or probe a CLI for this route. |
| `native:label,model=ID,effort=high` | Use the host's available agent tool and requested role, model and effort for that slot. Give the leaf only the packet, instructions and schema, and wait. Bind its reply to the invocation that returned it. Submit using the actual model/effort if known. |
| `codex,model=ID,effort=xhigh`, `claude:second,model=ID,effort=high`, etc. | Run the named bridge for this slot/batch. The adapter forwards model and effort to the CLI, validates supported settings, and captures its final response in an isolated working directory. Only the nominated reviewer receives evidence. |
| Ambiguous reviewer name or unnamed external panel | List the relevant options and ask once before sending data. |

```text
python "<skill-dir>/scripts/ticket_panel.py" packet PACK --slot 1 --batch 1
python "<skill-dir>/scripts/ticket_panel.py" submit PACK --slot 1 --batch 1 --input ANSWER
python "<skill-dir>/scripts/ticket_panel.py" run PACK --slot 2 --batch 1 --cross-review CROSS_REVIEW_PACKAGE
python "<skill-dir>/scripts/ticket_panel.py" fail PACK --slot 1 --batch 1 --reason "native role unavailable"
python "<skill-dir>/scripts/ticket_panel.py" submit PACK --slot 1 --batch 1 --fallback --input HOST_ANSWER
python "<skill-dir>/scripts/ticket_panel.py" status PACK
```

When the report and any revision have been verified, run `python "<skill-dir>/scripts/ticket_panel.py" cleanup PACK` and remove your separate drafts.

## External CLI deadlines and recovery

Set `ticket_precheck.py --prepare --timeout SECONDS` for a user-specified per-batch limit. The default is 900 seconds. A positive integer on `ticket_panel.py run --timeout SECONDS` overrides it for one invocation. Never extend a user's limit without permission. These deadlines do not apply to internal or native reviews.

Set the **host tool's** deadline for each `run` to at least `run.outer_timeout_seconds` from preparation (1020 seconds by default). For an override, recalculate it as the effective limit plus 120 seconds for version probing, startup, cleanup and receipt writing. If the tool cannot wait that long, use a background session and wait for that same job to exit. An expired host wait is not a failed reviewer receipt. Do not launch a replacement while the previous process may still be running.

Read `status PACK` even after a nonzero exit. Inspect the latest attempt for that slot and batch. No automatic retries. Each authorized retry starts a new process on the same evidence, reviewer, model and effort. It cannot resume previous reasoning.

| Latest outcome | Action |
| --- | --- |
| `timeout` and `tree_stopped: true` | With user approval, retry once with `--retry --timeout SECONDS` above the previous limit. |
| `network` | Only if the bridge identifies a transient network failure and the user approves, use `--retry` once. Without a new `--timeout`, keep the previous attempt's limit and reserve that limit plus 120 seconds in the host. Never infer a network failure from a diagnostic substring. |
| Unconfirmed cleanup, missing or untyped diagnostics, authentication, quota, unsupported settings, malformed reply or other failure | Do not retry. Report the limitation and follow the fallback rule. Never silently change the model or effort. |
| `reviewed` or `fallback` | Keep the answer. Do not count retries or host coverage as additional votes. |

For example, after a confirmed 900-second timeout and authorization to allow 1200 seconds, reserve 1320 seconds in the host and run:

```text
python "<skill-dir>/scripts/ticket_panel.py" run PACK --slot 2 --batch 1 --cross-review CROSS_REVIEW_PACKAGE --retry --timeout 1200
```

Use the same `PACK`, slot and batch. Treat older protocol 1 bridges without typed failures as non-retryable. Keep the full attempt history local. Use the report writer's summaries rather than copying CLI output.

If a writer holds the assignment lock, wait for it to exit. An interrupted dispatch can leave the lock behind. Do not delete it to force a retry or cleanup. Confirm the previous job and its children have stopped before starting a fresh precheck. If you cannot confirm this, disclose the gap and keep the review incomplete.

**Fallback.** If the user forbids substitution, pass `--no-fallback` at preparation. Leave failed assignments incomplete and disclose the gap. Otherwise, after a failed receipt with no further authorized retry, read that packet yourself and submit your review with `--fallback`. For a host dispatch error record `fail` first. Use the host's actual settings. A valid empty findings array needs no fallback. If any assignment remains uncovered, retain incomplete status and stop before writing tickets. Invalid scope, an altered pack or a broken integrity check requires a fresh precheck, not a reviewer fallback.

**Model and effort.** Pass user selections per reviewer. For a current-session selection that the host cannot apply, record that limitation as a failed request before reviewing with the current settings. Use `submit --model ID --effort LEVEL` for settings actually applied by the host; omit unknown values. External receipts distinguish the command-line value from what the backend reported.

**Host decisions.** In status output a candidate's stable ID is `R<slot>.B<batch>.F<1-based-index>`. Prepare a JSON object with one entry for each candidate, for example `{"R1.B1.F1":{"decision":"TKR-01","reason":"src/parser.py:18 registers --count only"}}`. Other decisions are `rejected` and `unverified`. Record the specific evidence or what remains missing. For each failed or fallback receipt also supply a short sanitized failure reason keyed by `R1.B1`. Empty decisions use `{}`. Keep only ticket IDs, repository-relative references and safe diagnostics. Include reviewer limits in the report's Unverified section. Set frontmatter verdict to `Incomplete` or `审查未完成` when coverage is incomplete.
