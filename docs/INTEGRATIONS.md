# Integration plan

All items below are proposals. The running prototype has local text assistance and a static reviewer. No connector is activated by this document.

| Capability | First increment | Required verification |
| --- | --- | --- |
| Gmail | Summarize a selected thread with explicit authorization. Generate an editable local draft | Denied access is safe, untrusted content cannot authorize a send, changed recipients require a new approval |
| Voice | Push-to-talk in Hindi and English, local transcription and spoken response | Interrupt playback, revoke microphone access, return to text and avoid retaining raw audio |
| Project tools | Select a project, review a diff, show a proposed patch and preview a build command | Reject paths outside the selected workspace. Prove the original files remain safe if a build fails |
| Remote work | Register an approved target and preview a scoped job with an expiry | Wrong device, offline target, duplicate request, cancellation, revocation and recovery |
| Cloud fallback | Only transfer a separately approved minimal payload | No silent uploads, upgrades, paid retries or cross-project context |

## Gmail sequencing

Use synthetic messages for development. For a real inbox, obtain approval for the selected account and minimum access. Gmail's read-only scope permits access to messages and settings. Its compose scope also permits sending. Keep early drafts local. Consult [Google's scope table](https://developers.google.com/workspace/gmail/api/auth/scopes) and [quota guidance](https://developers.google.com/workspace/gmail/api/guides/quotas) before activating an integration.

Later, show sender, recipients, subject, body and attachments immediately before sending. Any edit invalidates the approval. If the provider outcome is uncertain, reconcile the existing request before another send.

## Proposed job lifecycle

```mermaid
flowchart TD
  A["Preview action and target"] --> B{"Valid scoped approval?"}
  B -->|No| C["Wait or reject"]
  B -->|Yes| D["Queue once"]
  D --> E{"Device available?"}
  E -->|No| F["Wait and recheck expiry"]
  F --> B
  E -->|Yes| G["Run isolated job"]
  G --> H{"Confirmed result?"}
  H -->|Yes| I["Save evidence"]
  H -->|No| J["Reconcile job ID"]
```

A job stores its project, operation, target, arguments, time window, unique ID and approval state. Recheck at consumption. Make cancellation available before and during execution. A reconnect must retain the same job ID. Keep an unknown outcome pending until reconciled. Separate a cloud development environment from access to the user's laptop.
