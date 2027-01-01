# Python backend

[server.py](server.py) binds a loopback server, serves an explicit asset list and routes JSON requests. [workspace.py](workspace.py) implements project-scoped operations. [storage.py](storage.py) initializes and validates the schema. [review.py](review.py) statically checks Python. [assistant.py](assistant.py) talks to an optional local Ollama service.

Start from the repository root with `python iris.py`. Keep browser and backend on one origin. Read the [HTTP contract](../docs/API.md) before changing input or output shapes. The [tests](../tests/) use temporary data.
