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
| Browser state | [app.js](../frontend/app.js) | Displays request errors. Atomic project switching remains an open check |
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
