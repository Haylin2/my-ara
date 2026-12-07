---
name: api-surface-audit
description: "Audit an app's API surface vs its UI; plan clients."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [API, Audit, Laravel, Livewire, OpenAPI, Frontend-Separation]
    related_skills: [codebase-inspection, dogfood, grounded-citations]
---

# API surface audit (UI ↔ API parity, before a frontend split)

## When to Use

- The user asks what the API lacks, or wants a coverage matrix / audit of an existing app's API.
- A monolith is being split into web / mobile / independent API repositories and someone must decide what is blocking.
- A backend is about to be reimplemented in another language and the current behaviour must be captured first.
- Output is a report, never a code change.

## Standing rules

- **Read-only.** No edits to app code, routes, schema, permissions, issues or discussions. Write the report *outside* the working tree (`~/<name>.md`, scratch dir) unless the user names a repo path. If `git status` is dirty, report that the changes predate you — do not revert them.
- **A route is not a capability.** Every row in the matrix is backed by the handler/component that implements it, cited as `path:line` or `Class::method`. Route names, controller names and comments are not evidence.
- **Separate verified from assumed.** Keep an explicit appendix: facts read from source, assumptions that need a product/client answer, and what was *not* audited (JS internals, live infra, clients not in the repo).
- **Deliberate exclusions are a classification, not a gap.** If an ADR says "no write API for X", record INTENTIONALLY WEB-ONLY with the ADR citation — do not put it in the backlog.
- **Deliverable is one Markdown file** (send it as a file, not pasted into chat). Report body in the language of the task spec / repo docs (usually English for `docs/agents/*`); the chat reply stays short and in the user's language.

## Procedure

1. **Orient before reading code.** `git remote -v`, `git branch --show-current`, `git rev-parse HEAD`; read `AGENTS.md`, `docs/adr/*`, `docs/agents/*`. These carry the decisions that would otherwise read as bugs.
2. **Route inventory.** `php artisan route:list --json > <scratch>/routes.json` (works without a DB) then `scripts/inventory.py routes <scratch>/routes.json --filter api`. It prints method/uri/name/action plus any-of abilities, all-of abilities and permission gates per route.
3. **Endpoint capability table.** `scripts/inventory.py controllers app/Http/Controllers/Api` prints, per method, the `$request->…` parameters read, `validate()` keys, `paginate()` arguments, `authorize()`/`abort()` calls and cache/resource markers. Then read the 5–10 handlers the matrix actually depends on — the extractor finds shape, not semantics.
4. **UI inventory.** `scripts/inventory.py livewire resources/views/livewire` (Livewire 4 single-file components: class lives in the Blade file, there is no `app/Livewire/`). Elsewhere: view/controller scan by directory. This is where web-only operations hide (trait methods, `wire:click` handlers with no route).
5. **Scope-resolution diff (do this early — it is usually the top finding).** Find the one resolver that turns a user into a data scope, then read what it reads. If it resolves from session/cookie state, a Bearer-token request has none, so it silently falls back to a wider default (union of memberships). That is a behavioural divergence masquerading as "the API works": web and API return different row sets for the same user. Check for a context/selection endpoint or header; its absence is P0.
6. **Contract assessment.** Check in this order, recording yes/no with evidence: committed spec file (`docs/api/openapi.json`), generator in `composer.json`/`package.json`, CI generation step, versioning prefix, response-envelope shapes, pagination style per group, error body + machine-readable codes, token lifecycle (expiry/refresh/revocation), ability scoping, idempotency keys, incremental sync (`updated_since`), rate-limit headers, CORS allowlist, cache-control on API responses.
7. **Classify each module**: COMPLETE / PARTIAL / MISSING / INTENTIONALLY WEB-ONLY / DEFERRED / SERVICE-BOUNDARY (maps, search, mail, etc.). Build the matrix with a Status column, not only a priority.
8. **Write the backlog as capability items**, each starting with the user workflow (who does what, where the web does it today) before any endpoint. Then: candidate endpoints, request/response considerations, permissions (ability *and* permission), org scope, dependencies, P0–P3, and which client needs it (Web / Mobile / Both / Neither). An endpoint with no workflow is invented — cut it.
9. **Roadmap in four buckets**: blocking, required before web, required before mobile, later; plus an "intentionally excluded" table with reasons. Put decisions that must exist first in their own section with recommendation + what they block.
10. **Write in parts if long** (see pitfalls), reconcile all counts, then deliver.

## Report shape

`templates/audit-report.md` is the skeleton: metadata block, executive summary (readiness verdict, risk table, coverage table), module matrix, backlog, decisions, contract/OpenAPI assessment, roadmap, verified-vs-assumed appendix, evidence index.

## Pitfalls

- **Counts drift between the command and the prose.** Recount everything once at the end from a single command and fix the report. A number taken from a filtered list (e.g. "65 web non-Livewire" when the list still contained Livewire page routes) survives into the deliverable and is wrong. Route listings also include framework routes (`livewire/*`, `sanctum/csrf-cookie`, `_boost/*`) — exclude them before counting.
- **`ability:a,b` means ANY; `abilities:a,b` means ALL.** Keep the two columns distinct when flattening middleware — merging them misstates authorization and produces a wrong security finding.
- **Do not infer missing operations from the absence of a route in a group.** Web-only writes live in Livewire traits/components (forward, reject, bulk actions, imports, boundary save). Search the trait for mutation methods, and grep comments for phrases like `no API counterpart` — maintainers often record the gap in place.
- **Check what the response actually is.** One app can mix Laravel resource pagination, hand-built `{data,meta}`, bare objects and `{success,data}`. Record the shape per endpoint; "has an endpoint" and "is a usable contract" differ.
- **A partial endpoint is PARTIAL, not COMPLETE.** Read the write path for the fields it silently drops (e.g. a completion endpoint that accepts no note/attachments while the UI collects them).
- **Very large inline shell payloads get rejected by the command guard** (giant heredocs/one-liners). Write the report in 2–4 part files with `write_file`, then concatenate: `cat part1.md part2.md part3.md > final.md`. Same for any >30 KB generated text.
- **Doc drift is a finding.** ADRs and agent docs pin `routes/api.php:NNN` line numbers that move; when a doc's citation does not match, record it (doc, claim, reality) instead of silently trusting it — it also proves the audit is current.
- **Do not audit the frontend framework's presentation layer.** Theme/CSP/Blade-macro concerns are not API gaps; say so once and move on.

## Deliverable checklist

- [ ] Every matrix row cites a file/class
- [ ] Every backlog item starts with a workflow and carries priority + client
- [ ] Exclusions cite the ADR/decision
- [ ] Counts reconciled against final command output
- [ ] Verified / assumed / not-audited appendix present
- [ ] Report written outside the repo; repo left byte-identical
