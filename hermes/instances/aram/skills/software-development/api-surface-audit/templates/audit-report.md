# <System> API Coverage Audit

**Repository:** `<canonical repo>` (base branch `<branch>`)
**Audited checkout:** `<fork>`, branch `<branch>` @ `<sha>` (`<date>`)
**Audit type:** read-only, static (no code, routes, schema, permissions or issues modified)
**Inputs:** `routes/*.php`, `route:list --json`, controllers, UI components, services, models, tests, ADRs, agent docs

---

## A. Executive summary

- **Verdict:** <COMPLETE | PARTIAL | NOT READY> — one paragraph on what the API already covers.
- **What works** (bulleted, each with a citation).
- **Top blockers** (numbered; the first one is usually scope/context resolution).
- Risk table: `# | Risk | Evidence | Impact`.
- Coverage table: `Surface | Count in repo | Reviewed`, plus confidence statement and what was NOT audited.

## B. Module coverage matrix

Status vocabulary: COMPLETE / PARTIAL / MISSING / INTENTIONALLY WEB-ONLY / DEFERRED / SERVICE-BOUNDARY.

| # | Module | Web functionality (source) | Existing API | Missing operations | Authorization | Recommendation | Priority | Status |
|---|---|---|---|---|---|---|---|---|

## C. Missing API backlog

Priority legend: P0 = blocks any client parity, P1 = first web/mobile release, P2 = parity/admin, P3 = low value.
Each item:

#### API-NN — <capability name>
**Workflow.** who does what, where the web does it today (path:line).
**Endpoints (candidates).** methods + paths.
**Request/response considerations.** validation, envelope, side effects, compatibility with the shipped client.
**Permissions.** token ability **and** Spatie permission.
**Org scope.** which resolver, fail-closed behaviour.
**Dependencies.** other items / decisions.
**Priority.** P0–P3. **Client.** Web / Mobile / Both / Neither.

## D. Architectural decisions required before implementation

### DN — <decision>
**Question.** … **Constraint from the code.** … **Recommendation.** … **Blocks.** …

## E. Contract assessment (OpenAPI / quality)

Existence table (committed spec? generator? CI? prose reference? tests?), prose-reference drift, verified-vs-assumed quality table, recommendation.

## F. Migration roadmap

F.0 dependency-ordered sketch · F.1 blocking · F.2 before web · F.3 before mobile · F.4 later · F.5 intentionally excluded (with reasons) · F.6 compatibility rule for the existing client.

## G. Verified facts, assumptions, documentation drift

G.1 verified (with counts recomputed at the end) · G.2 assumptions flagged · G.3 doc drift table (`File | Claim | Reality`) · G.4 what a follow-up audit should cover.

## H. Evidence index

Table of area → files/lines, so an implementing agent can start from any row.
