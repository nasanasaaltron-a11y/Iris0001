# Offline change review

`backend.changes.inspect_files` reviews up to 12 supplied files with at most 50,000 characters in total. It accepts portable relative paths for Python, JavaScript, TypeScript, HTML and CSS. It validates paths and source as data and never reads or executes the supplied files. A result contains normalized paths, up to 75 findings and the total count. Findings identify a line, evidence, severity, consequence, proposed correction and a suggested check. The JavaScript event rule can include a text-only patch preview.

Python checks use the built-in AST parser. Other language checks use conservative text heuristics, including a limited comparison of literal client requests and Python routes. Dynamic routing, control flow, framework differences, generated code, comments, strings and unusual syntax can prevent or confuse detection. A finding is a prompt for human review, and no findings do not establish correctness or security. The reviewer does not run user code or apply patches. Line excerpts and source may contain private data and should remain local.

Run `python -m unittest discover -s tests -p test_changes.py -v` for synthetic positive, counterexample, malformed input and limit cases. The local API exposes `previewChanges`. The browser interface does not yet expose multi-file review and no result is saved.
