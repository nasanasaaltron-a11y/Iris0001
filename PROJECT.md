# IRIS release checklist

## Initial implementation

- [x] Local Python review with line-specific findings, saved feedback and related tasks.
- [x] Project-specific SQLite state and recovery across restart.
- [x] Local model adapter with offline handling and isolated chat modes. Adapter tests use a simulated service.

## Next work

- [ ] Verify the Windows launcher, fresh installation, browser flow, keyboard use and narrow-screen layout. Check a real local model for latency, context isolation and useful responses.
- [ ] Improve project memory, decision history and review coverage for frontend, backend, ML and game projects. Reproduce user-reported defects and add regression tests.
- [ ] Add scoped workspace access and approved isolated build and test commands with timeouts, cancellation and evidence.
- [ ] Add authorized Gmail summaries and drafts, explicit send approval and Hindi/English voice conversation.
- [ ] Add scoped remote or cloud execution with approvals, revocation, resumable jobs, duplicate prevention and an audit trail.
- [ ] Verify security, privacy, backup restoration, rollback, failure paths, real integrations and the complete user journey. Clear severe defects and request release approval.
