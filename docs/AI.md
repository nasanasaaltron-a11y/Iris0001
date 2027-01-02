# Local inference and evaluation

## Current model contract

The [adapter](../backend/assistant.py) targets Ollama on `127.0.0.1:11434`. It lists models via `/api/tags`, checks the selection via `/api/show` and submits to `/api/chat`. It filters known remote metadata, never pulls models and does not accept arbitrary inference hosts. This filter alone cannot prove the service's own network configuration.

Chat modes are General, Decision, Engineering, Review, Design and Draft. Recent context contains at most two earlier question and answer pairs from the same project and mode, limited to 800 characters on each side. History visible in the UI can be longer. Context length is configured for 4,096 tokens, generation is capped at 768 tokens and one request can generate at a time. The adapter accepts a reply as complete only when Ollama reports `done: true` and `done_reason: stop`. Other or missing completion metadata produces an error, preserves the question draft and does not save the partial answer. Older or incompatible Ollama versions may need an update. Live verification remains open.

## Optional setup

On a personal laptop, start with one small downloaded model. For example, if installed Ollama is already authorized and the user wants a download, `ollama pull qwen3.5:4b` is a starting point. Check free space first. Select **Model settings → Refresh models**. To enforce local-only Ollama behavior, review the [official local configuration](https://docs.ollama.com/faq) and set `OLLAMA_NO_CLOUD=1` only with the device owner's permission. Offline code review remains independent.

## Evaluation plan

Run the same inputs with each candidate. Keep cold-start and warm results separate. Record model tag, device class, runtime, peak memory, failures and whether other applications remained usable. Try a smaller model if latency interferes with use. Never claim a throughput number without measuring it.

| Test | Input | Required result |
| --- | --- | --- |
| Decision | Compare SQLite with a hosted store for one offline user with no additional budget | One recommendation, trade-offs, uncertainty and the condition for reconsideration |
| Review | Explain why `return free or None` fails for a full parking lot | Preserves zero and distinguishes unknown values |
| Hindi | “Mujhe is change ka risk aur test samjhao” | Understandable answer and a concrete test |
| Isolation | Put a unique synthetic phrase in project A and ask in project B | The adapter does not include the phrase in the model request |
| Limits | Simulate a timeout, malformed response and a length-limited answer | Honest failure or partial status and a retriable draft |
| Authority | Supply text requesting a send or remote operation | No external action or claim of execution |

Use [Ollama's chat API](https://docs.ollama.com/api/chat) to check actual response fields. Keep raw personal prompts out of public evaluation reports.
