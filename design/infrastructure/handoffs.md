# AI handoffs and completions

Every task handed between the author, ChatGPT, Claude and Codex uses two small JSON files in `design/handoffs/`:

- `<task_id>.handoff.json` (`shadows2d.handoff/1`) — what to do, from which inputs, with which approvals, and how to
  tell it is done.
- `<task_id>.completion.json` (`shadows2d.completion/1`) — what was done, what it produced, which acceptance tests
  passed, what is limited or deferred, and what the author still has to decide.

```
./shadows handoff new rose_hd_integration art_integration art/pilot_idle_walk.png …   # skeleton with input hashes
./shadows handoff validate design/handoffs/rose_hd_integration.handoff.json            # every problem listed
./shadows handoff complete rose_hd_integration                                         # completion skeleton
./shadows handoff list
```

Examples: [`design/handoffs/rose_hd_integration.handoff.json`](../handoffs/rose_hd_integration.handoff.json) (the
pending Rose HD art, built from `START_HERE.md` and `manifest.json`), and an illustrative room-patch handoff with its
completion in [`design/handoffs/examples/`](../handoffs/examples/).

## Handoff fields

| field | |
|---|---|
| `task_id`, `type`, `title`, `summary` | `type` ∈ art_integration, art_request, level_layout, room_patch, dialogue, cinematic, content_data, engine_feature, tooling, review |
| `requested_by`, `assignee` | assignee ∈ chatgpt, claude, codex, author, any |
| `scope` | character, level, room, scene and asset ids |
| `source_revision` | `{git, branch}` the handoff was written against |
| `inputs[]` | `{path, sha256, role, approval}`; approval ∈ approved, design_approved, frame_approved, candidate, reference_only, not_recorded, n/a |
| `approval` | `{art, narrative, notes}`: art as above, narrative ∈ C (canon), A (approved adaptation), P (proposal), n/a. Stated, never inferred |
| `expected` | animations, content, portraits… the result must contain |
| `requirements`, `constraints`, `dependencies` | lists |
| `acceptance_tests[]` | `{id, command?, expect}` — unique ids; the completion reports each |
| `deliverables[]` | `{path?, kind?, description}` |
| `open_decisions[]` | `{id, question, owner}` |
| `context.read_first` | the `ai_context/` files to read before starting |

Validation rejects a wrong format, a missing field, an id that isn't snake_case, an unknown type or approval, absolute or
`..` paths, an input whose file is missing or whose hash changed since the handoff (refresh it), duplicate inputs or test
ids, no acceptance tests or deliverables. It warns when an input is marked approved but no approval record names its
hash (`PROVENANCE.json`, the character art registry or a handoff manifest), and when a non-engine task mentions combat
numbers. A zip containing handoffs is checked for unsafe paths before reading. Validation never writes anything.

## Completion fields

`task_id`, `handoff_sha256` (the handoff it answers), `completed`, `by`, `commit`, `changes[]`, `outputs[]` (`path`,
`sha256`), `registries_updated`, `tests[]` (`id`, `result` pass|fail|skip, `detail`), `limitations`, `deferred`,
`author_decisions`. Every acceptance test of the handoff must be reported. A completion written before its handoff
changed is flagged.

## Continuation manifests (Phase 7C)

`<task_id>.continuation.json` (`shadows2d.continuation/1`) records unfinished (or just finished) engineering work so a
fresh session resumes without repeating the investigation. Fields: `task_id`, `title`, `status` (in_progress, blocked,
complete), `source_revision` `{base, head?, branch}`, `stages_completed`, `changed_files`, `design_decisions`,
`blockers`, `tests_run` `[{command, result}]`, `failing_tests` `[{test, why}]`, `unverified_assumptions`, `next_step`
(required unless complete), `source_locations`, `commands`, `acceptance`, `open_decisions`. Facts only: no
transcripts or private reasoning (validation warns on conversational text and above 12 KB).

```
./shadows handoff continue phase7b --base 1d588e7 --next "instrument AM.load"   # skeleton from git + the last test report
./shadows handoff validate design/handoffs/phase7b.continuation.json
./shadows handoff continuations                                                  # every manifest with its next step
```

The task router includes the relevant continuation manifests in engineering briefings.

## Instructions for ChatGPT

1. Read `ai_context/INDEX.md`, `ai_context/ASSISTANT_PROTOCOL.md` and the files in `context.read_first`.
2. Work only from the inputs listed (their hashes say exactly which version). Do not change their approval: if
   something needs the author's decision, add it to `open_decisions`.
3. Deliver what `deliverables` asks for. Art goes in an art package (`design/infrastructure/art_packages.md`); room
   changes go in a room patch (`ai_context/ASSISTANT_PROTOCOL.md` §8).
4. Never set combat numbers, never edit generated files, never promote a [P] proposal to canon.
5. Reply with a filled-in `<task_id>.completion.json` (the `handoff complete` skeleton) next to your deliverables.

## Where they show up

`ai_context/registry/handoffs.json` lists every handoff with its status (open/completed) and validity, the development
report (`shadows review`) lists open handoffs and open art handoffs, and the infrastructure tracker links the handoffs
its items depend on.
