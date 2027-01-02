"""Conservative, local checks on Python source. Never run submitted code."""
import ast
import io
import tokenize

MAX_SOURCE = 50000
MAX_FINDINGS = 75
HTTP_METHODS = frozenset({"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"})
HELD_OUT = {"x_test", "y_test", "x_val", "y_val", "x_valid", "y_valid",
            "test_x", "test_y", "test_features", "test_labels"}


def check_text(value, field, limit, *, strip=True):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Enter {field}.")
    if len(value) > limit:
        raise ValueError(f"Use at most {limit:,} characters for {field}.")
    if "\x00" in value:
        raise ValueError(f"Remove null bytes from {field}.")
    return value.strip() if strip else value


def code_text(value):
    """Validate pasted text and use the editor's newline convention for line numbers."""
    check_text(value, "source code", MAX_SOURCE, strip=False)
    for char in value:
        n = ord(char)
        if ((n < 32 and char not in "\t\r\n") or 127 <= n <= 159 or 0xD800 <= n <= 0xDFFF
                or 0x2028 <= n <= 0x202E or 0x2066 <= n <= 0x2069 or n in {0x61C, 0x200E, 0x200F}):
            raise ValueError("Remove control characters or directional overrides from the source.")
    return value.replace("\r\n", "\n").replace("\r", "\n")


def excerpt(text):
    short = text.strip()
    if len(short) > 160:
        short = short[:159] + "…"
    return "".join(c if c.isprintable() else " " for c in short) or "(empty line)"


def finding(lines, line, rule, level, title, detail, fix, test):
    line = min(max(line, 1), len(lines))
    return dict(line=line, rule=rule, level=level, title=title, detail=detail,
                evidence=excerpt(lines[line - 1]), fix=fix, test=test)


def mutable(node):
    return isinstance(node, (ast.List, ast.Dict, ast.Set, ast.ListComp,
                             ast.DictComp, ast.SetComp)) or (
        isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        and node.func.id in {"list", "dict", "set", "bytearray"})


def _check_complexity(source):
    # Long unary or arithmetic chains can exhaust the parser stack before a tree exists.
    if len(source) < 1024:
        return
    operators = 0
    try:
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type == tokenize.NEWLINE or token.string == ";":
                operators = 0
            elif (token.type == tokenize.OP and token.string not in ",:()[]{}"
                  or token.string in {"not", "lambda", "await", "if", "else"}):
                operators += 1
                if operators > 512:
                    raise ValueError("This statement is too complex. Review a smaller expression.")
    except (tokenize.TokenError, SyntaxError):
        pass  # ast.parse supplies the actual syntax diagnostic.


def _route(call):
    """Extract literal app routes. An unknown method set disables comparison for that URL."""
    if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
            and isinstance(call.func.value, ast.Name) and call.func.value.id == "app"
            and call.args and isinstance(call.args[0], ast.Constant)):
        return
    url = call.args[0].value
    if not isinstance(url, str) or not url.startswith("/"):
        return
    verb = call.func.attr
    if verb in ("route", "api_route"):
        methods = {"GET"}
        for option in call.keywords:
            if option.arg is None:
                methods = None
                break
            if option.arg == "methods":
                value = option.value
                if not (isinstance(value, (ast.List, ast.Tuple, ast.Set)) and value.elts
                        and all(isinstance(m, ast.Constant) and isinstance(m.value, str)
                                for m in value.elts)):
                    methods = None
                    break
                methods = {m.value.upper() for m in value.elts} & HTTP_METHODS
    elif verb.upper() in HTTP_METHODS:
        methods = {verb.upper()}
    else:
        return
    return url, methods, call.lineno


def _body_with_204(node):
    if not isinstance(node, ast.Tuple) or len(node.elts) not in (2, 3):
        return False
    body, status = node.elts[:2]
    if not isinstance(status, ast.Constant) or status.value != 204:
        return False
    return ((isinstance(body, ast.Dict) and bool(body.keys))
            or (isinstance(body, ast.List) and bool(body.elts))
            or (isinstance(body, ast.Constant) and isinstance(body.value, (str, bytes)) and bool(body.value)))


def inspect_source(source, *, routes=None):
    """Return Python findings and optionally collect literal HTTP declarations in the same pass."""
    check_text(source, "Python code", MAX_SOURCE, strip=False)
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    lines = source.split("\n")
    findings = []

    def add(node, *fields):
        findings.append(finding(lines, node.lineno, *fields))

    try:
        _check_complexity(source)
        root = ast.parse(source)
    except SyntaxError as exc:
        return [finding(lines, exc.lineno or 1, "PY001", "error", "Syntax error",
                        excerpt(exc.msg), "Correct the indicated syntax and the preceding statement.",
                        "Review the corrected file again and confirm it parses.")]
    except (RecursionError, OverflowError, MemoryError) as exc:
        raise ValueError("This syntax is too deeply nested. Review a smaller function.") from exc

    # Track the nearest scope, including classes or nested functions inside a route.
    stack = [(root, False, False)]
    while stack:
        node, in_function, flask_route = stack.pop()
        if isinstance(node, ast.Return):
            if not in_function:
                add(node, "PY108", "error", "Return outside a function",
                    "Python rejects return at module or class scope.",
                    "Check the indentation or assign the value instead.",
                    "Review the module again with the return inside its intended function.")
            elif flask_route and _body_with_204(node.value):
                add(node, "API101", "error", "Body returned with HTTP 204",
                    "A 204 response discards its body. Clients expecting JSON will receive no data.",
                    "Send a body with 200 or return an empty body with 204.",
                    "Assert the status and response bytes for a successful request.")
        if isinstance(node, ast.ClassDef):
            in_function = flask_route = False
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            in_function, flask_route = True, False
            for decorator in node.decorator_list:
                route = _route(decorator)
                if route:
                    flask_route |= decorator.func.attr == "route"
                    if routes is not None:
                        routes.append(route)
        stack.extend((child, in_function, flask_route) for child in ast.iter_child_nodes(node))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            for default in node.args.defaults + node.args.kw_defaults:
                if mutable(default):
                    add(default, "PY101", "warning", "Shared mutable default",
                        "Calls can share the same object and inherit earlier changes.",
                        "Default to None and create a fresh value inside the function.",
                        "Call twice without the argument and check that changes from the first call stay isolated.")
        elif isinstance(node, ast.ExceptHandler) and node.type is None:
            add(node, "PY102", "warning", "Bare exception handler",
                "This catches interrupts and unexpected failures too.",
                "Catch only the specific exceptions you expect.",
                "Check recovery for the expected failure and propagation of an unrelated exception.")
        elif isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
            if isinstance(node.values[-1], ast.Constant) and node.values[-1].value is None:
                add(node, "PY103", "note", "Check how zero is handled",
                    "The expression also maps 0, False and empty values to None.",
                    "If these are valid, use an explicit None check.",
                    "Compare a valid zero with a missing value and assert the expected result for each.")
        elif isinstance(node, ast.Dict):
            seen = {}
            for key in node.keys:
                if not isinstance(key, ast.Constant):
                    continue
                if key.value in seen:
                    add(key, "PY104", "error", "Duplicate dictionary key",
                        f"This key replaces the value from line {seen[key.value]}.",
                        "Rename a key or combine both values under one key.",
                        "Assert the expected keys and verify that both intended values survive.")
                seen[key.value] = key.lineno
        elif isinstance(node, ast.Compare):
            for left, op, right in zip([node.left] + node.comparators, node.ops, node.comparators):
                if isinstance(op, (ast.Is, ast.IsNot)) and any(
                        isinstance(side, ast.Constant) and type(side.value) in (int, float, str, bytes, complex)
                        for side in (left, right)):
                    add(node, "PY105", "warning", "Identity check on a literal",
                        "Identity can differ for equal values.", "Use == or != for value comparison.",
                        "Compare an independently constructed equal value and a different one.")
                    break
        elif isinstance(node, ast.Assert) and isinstance(node.test, ast.Tuple) and node.test.elts:
            add(node, "PY106", "error", "Assertion always succeeds",
                "A non-empty tuple is truthy even when its first item is false.",
                "Use assert condition, message without wrapping both in a tuple.",
                "Verify that a false condition raises AssertionError with the intended message.")
        elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)):
            if (isinstance(node.right, ast.Constant) and node.right.value == 0
                    and isinstance(node.left, ast.Constant) and isinstance(node.left.value, (int, float, complex))):
                add(node, "PY107", "error", "Division by zero",
                    "A zero divisor prevents this arithmetic from producing a result.",
                    "Handle the empty case before dividing or taking the remainder.",
                    "Check the zero case and verify a nonzero divisor still gives the intended value.")
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
              and node.func.attr in {"fit", "fit_transform"}):
            data = node.args[:2] + [p.value for p in node.keywords if p.arg in {"X", "x", "y"}]
            if any(isinstance(arg, ast.Name) and arg.id.casefold() in HELD_OUT for arg in data):
                add(node, "ML101", "warning", "Possible training on held-out data",
                    "Fitting on a test or validation split can bias the reported score.",
                    "Fit on training rows only. Transform or score the held-out rows separately.",
                    "Track row IDs and assert the fitting and evaluation sets are disjoint.")

    return sorted(findings, key=lambda item: item["line"])
