# Product requirements

## Outcome

A developer on a modest Windows laptop should be able to ask for help, inspect the evidence behind a recommendation, make an informed choice and resume a project later. The first version is for one person. A private local workspace is the default. No functionality may silently opt into a paid service.

## What a user should be able to do

| Workflow | Current evidence | Completion example | Board |
| --- | --- | --- | --- |
| Project organization | Separate records and tasks, one editable note per review | Switch projects during an interrupted request, recover safely and see only the correct history | I01, I05 |
| Architecture and decisions | Decision and Engineering chat modes | Compare two designs against cost, hardware, reversibility and risk. Revisit the chosen design and record the outcome | I06 |
| Personal planning | Tasks and review history | Open a project briefing containing unfinished work, latest verification and the next action, with source references | I06 |
| Frontend and design | Design mode and responsive application styles | Review a form at narrow and wide widths. Reproduce a keyboard failure and demonstrate the fix | I03, I07 |
| Backend and testing | Python checks and an internal application test suite | Inspect a changed API, report a contract regression and run an approved isolated test that reproduces it | I07, I08 |
| AI and ML | Local assistant adapter | Compare a model on a fixed evaluation set with a simple baseline. Record runtime, assumptions and failed examples | I04, I07 |
| Game development | Engineering mode guidance | Review an original game loop, explain a frame-rate issue and verify a fix with deterministic inputs | I07 |
| Build and code review | One Python snippet and related tasks | Show an accurate multi-file finding with evidence. Preview a patch, get approval for execution and report test exit status | I02, I07, I08 |
| Gmail | Local text drafting only | Summarize an authorized thread and prepare an editable reply. Nothing leaves the device without explicit approval | I09 |
| Voice | No live audio yet | Switch between Hindi and English, interrupt playback, recover from denied microphone access and use text instead | I10 |
| Cloud or remote jobs | Development runs can be performed externally by Codex | Choose a specific authorized worker and scope. Show job status, interrupt it and recover without repeating a side effect | I11 |

## Product decisions

- Keep chat explanations separate from actions. A suggested patch, a saved patch, a passing build and a deployed service are different outcomes.
- When no model is available, let the user review Python, manage tasks and browse history. Show a recovery action for chat.
- Preserve a usable local product before adding external execution. A public repository does not make personal records public.
- Keep a 3D avatar, gestures and richer voice presentation as design options after the core voice and work flows are reliable. Confirm release scope before committing these to a milestone.

## Example decision

A parking assistant must distinguish zero remaining spaces from missing data. Recommend returning zero for a full lot and an explicit unknown state for absent observations. Show both test cases. If the data provider treats a negative reading as missing, change the input contract and the tests together.
