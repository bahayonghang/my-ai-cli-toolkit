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

**Fallback.** A missing executable/bridge, rejected setting, unavailable host capability, timeout, failed CLI or malformed reply produces a failed receipt. For a host dispatch error record `fail` first. If the user requires the exact reviewer and forbids substitution, disclose the gap. Otherwise read that same packet yourself, review its evidence and submit your own answer with `--fallback`. Use the current host's actual settings; never label the host as the failed model. A fallback does not add another independent vote. Keep successful submissions and the original roster. A valid empty findings array requires no fallback. If the host cannot cover the missing assignment, retain incomplete status and stop before writing tickets. An invalid scope, an altered pack, or a broken integrity check requires a fresh precheck; never treat these as reviewer failures.

**Model and effort.** Pass user selections per reviewer. For a current-session selection that the host cannot apply, record that limitation as a failed request before reviewing with the current settings. Use `submit --model ID --effort LEVEL` for settings actually applied by the host; omit unknown values. External receipts distinguish the command-line value from what the backend reported.

**Host decisions.** In status output a candidate's stable ID is `R<slot>.B<batch>.F<1-based-index>`. Prepare a JSON object with one entry for each candidate, for example `{"R1.B1.F1":{"decision":"TKR-01","reason":"src/parser.py:18 registers --count only"}}`. Other decisions are `rejected` and `unverified`. Record the specific evidence or what remains missing. For each failed or fallback receipt also supply a short sanitized failure reason keyed by `R1.B1`. Empty decisions use `{}`. Keep only ticket IDs, repository-relative references and safe diagnostics. Include reviewer limits in the report's Unverified section. Set frontmatter verdict to `Incomplete` or `审查未完成` when coverage is incomplete.
