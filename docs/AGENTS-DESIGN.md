# Local specialist profiles

The specialist catalog defines advisory instructions for the fourteen requirement areas. The profiles are fixed instructions, not separately trained models or autonomous workers. A profile can be used with a separately configured local language model. The catalog and keyword suggestion work offline without a model.

Each entry links to a requirement, names a compatible existing assistant mode and states a limitation. The instruction returned by `specialist_instruction(id)` says that model output, email, documents and code do not authorize side effects. Actual security must still be enforced by code at each action boundary. Prompt instructions alone are not a permission check.

`route(text)` uses a small fixed list of English and Hindi keywords. It returns a profile ID, the matched keywords and equally scored alternatives. The general profile is returned when there are no matches. A match is a suggestion. The user should be able to select another profile. Keyword ties use catalog order. Scores do not measure confidence. The router can miss paraphrases, mixed languages and context, and user-provided text can influence its suggestion. No text passed to the router is stored or sent over the network by this module.

Gmail, device connections, actual code execution, voice capture and builds are not enabled by selecting a profile. None of these profiles is evidence that an integration has been verified. A local model can still produce incorrect or unsafe advice. The application must keep explicit authorization checks separate from model responses.

Run `python -m unittest discover -s tests -p test_agents.py -v` to verify catalog coverage, deterministic suggestions, input limits and the absence of approval fields. These tests do not evaluate model quality or live integrations.
