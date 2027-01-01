# Architecture and decisions

## Current runtime

A single Python process serves static assets and a JSON endpoint on IPv4 loopback. A browser on that device drives the app. SQLite persists durable state. Only the optional model path needs a second process.

```mermaid
flowchart TD
  UI["Browser workspace"] -->|Same origin| S["Python HTTP server"]
  S -->|GET| F["Static assets"]
  S -->|POST /api| W["Project operations"]
  S -->|Readiness| H["Storage and asset checks"]
  W -->|Review source| R["Python AST checks"]
  W -->|Project state| DB[("SQLite")]
  W -->|Optional chat| A["Model adapter"]
  A -->|Loopback| O["Ollama"]
```

| Responsibility | Source | Failure behavior |
| --- | --- | --- |
| Launch and binding | [iris.py](../iris.py), [server.py](../backend/server.py) | Stops when storage cannot initialize or the port is unavailable |
| Browser state | [app.js](../frontend/app.js) | Commits a loaded snapshot as one operation. Failed and superseded switches retain the original workspace |
| Business rules | [workspace.py](../backend/workspace.py) | Validates project IDs, scopes operations and commits one request at a time |
| Storage lifecycle | [storage.py](../backend/storage.py) | Validates known columns and handles the initial upgrade |
| Review | [review.py](../backend/review.py) | Returns line-based findings, including syntax errors, without running submitted code |
| Generative answers | [assistant.py](../backend/assistant.py) | Uses a local model if available. Fails independently of static review |

## Save a review

The editor asks for a preview without persistence. **Review & save** sends the current name and source to the review action. The handler checks project ownership, computes findings, stores their snapshot and returns a review ID. A task references that ID. Updating feedback replaces the existing note. Older reviews retain the findings produced at save time.

## Architectural decisions

| Decision | Reason | Reconsider when |
| --- | --- | --- |
| One process and SQLite | No paid infrastructure or separate DB install | Multiple authenticated users need simultaneous remote writes |
| Same-origin browser UI | No build step or separate frontend service | A supported native client needs a versioned public protocol |
| One inference at a time | Bound memory use on a laptop | Measured concurrent runs are safe on the target device |
| Keep execution separate from advice | A model reply must not grant access | Keep this separation even if new providers are introduced |

## Future service boundary

A hosted product would require an authenticated gateway, per-user authorization, isolated workers, rate limits, encrypted transport and a separate deployment review. Do not expose the prototype server by changing its bind address. A cloud development workspace builds the code and runs tests. It does not provide verified access to the user's private computer.

For future execution use a typed job, an independent authorization decision and a constrained worker. See [integrations](INTEGRATIONS.md) and [permissions](SECURITY.md).

## Delivery design

Expand the existing same-origin application. This avoids a second development server, paid infrastructure and a mandatory GPU. A hosted multi-user service would add authentication, synchronized state and remote operations before the offline workflows are safe. A generic shell tool would give pasted material too much authority. A narrower first step is to generate known, auditable sample projects from bounded settings.

1. **Browser.** Fetch a candidate snapshot before replacing the active project. Invalidate stale asynchronous work. Render untrusted content as text with explicit pending, retry, empty and result states. Keep the current review, feedback and task journey.
2. **Durable memory.** Advance schemas transactionally. Keep immutable review snapshots, scoped task progress, evidence and decisions. Use stable keys for history. Compute briefings from indexed project records and cite their origin. Keep backup restoration separate from live records.
3. **Local intelligence.** Route deterministic checks and briefings locally. Bound inference to one user-selected local model and expose resource measurements with unknown values labeled. Partial replies cannot become trusted context. Compare lightweight ML against a simple held-out baseline.
4. **Controlled execution.** Separate proposals, authorization and consumption. Bind the owner-visible payload, target, time window and ID. Run only trusted templates with validated options in isolated directories. Preserve diagnostic evidence and package only confirmed outputs. Never treat code under review as a job.
5. **Integrations.** Use distinct, disabled-by-default adapters for authorized mail and workers. Provide local text and draft paths without setup. Give speech explicit start and stop controls. Validate each action on the server. Reconcile interrupted work with the same ID. Never retry an unknown external effect automatically.
6. **Recovery.** Stop writes for a version change, preserve old software and a checked backup, rehearse on a copy, and reopen the matching backup in a new directory for rollback. Report the gap between backup time and current work.

Each subsystem has its own tests, with integration through the existing `POST /api` dispatcher. [Release](RELEASE.md) governs readiness even after local scenarios pass.
