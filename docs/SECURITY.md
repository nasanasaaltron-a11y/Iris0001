# Security, privacy and permissions

## Current boundary

This application is for a trusted single-user device. Python serves an explicit file list on IPv4 loopback. The server checks Host, Origin when supplied, browser fetch metadata, a custom header for JSON actions and input size. Those checks do not authenticate local software or separate OS accounts. The database is readable on disk. Treat saved code and conversations as sensitive.

Do not expose this service through a public port or reverse proxy. The [Python HTTP server guidance](https://docs.python.org/3/library/http.server.html) cautions against production use. A hosted version needs a separate design and security review.

## Approval rules

| Action | Default |
| --- | --- |
| Analyze a user-selected snippet | Parse without executing. Redact secrets first |
| Suggest a patch, architecture or draft | Display for review. No external action |
| Development push | Only authorized non-force updates to the designated development branch |
| Send email or messages | Require explicit approval of final content and recipient |
| Read or modify credentials, connect accounts, grant access | Ask before access. Never request secret values in public files |
| Run a remote job | Require approved device, project, command scope, expiry and stop control |
| Delete data, spend money, merge or publish | Separate explicit approval. Maintain zero additional spend |

## Risks and acceptance checks

- **Untrusted content.** Email, issue text, code comments, external pages and generated instructions cannot grant permissions. Test that action requests embedded in them are treated as content.
- **Project mix-up.** Recheck project ownership on the server and reject stale UI results. Test a failed switch and simultaneous edits.
- **Privacy leaks.** Use synthetic data in tests and screenshots. Inspect staged paths before pushing. Keep databases, credentials, raw mail and private feedback outside Git.
- **Duplicate effects.** Scope approvals to exact parameters, expire them, record a job ID, and query an uncertain outcome before retrying.
- **Resource pressure.** Bound input, model output, concurrent jobs and run time. Consider process isolation for untrusted parsing before broad distribution.

If a privacy issue occurs, pause the affected operation, preserve minimal non-sensitive evidence, notify the owner privately and verify containment before resuming. Do not post incident details publicly. Follow [OWASP's AI agent guidance](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) when adding tools.
