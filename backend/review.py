"""Conservative, local checks on Python source. Never run submitted code."""
import ast

MAX_SOURCE = 50000
MAX_FINDINGS = 75


def check_text(value, field, limit, *, strip=True):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Enter {field}.")
    if len(value) > limit:
        raise ValueError(f"Use at most {limit:,} characters for {field}.")
    if "\x00" in value:
        raise ValueError(f"Remove null bytes from {field}.")
    return value.strip() if strip else value


def mutable(node):
    return isinstance(node, (ast.List, ast.Dict, ast.Set, ast.ListComp,
                             ast.DictComp, ast.SetComp)) or (
        isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        and node.func.id in {"list", "dict", "set", "bytearray"})


def inspect_source(source):
    check_text(source, "Python code", MAX_SOURCE, strip=False)
    findings = []

    def add(node, rule, level, title, detail):
        findings.append(dict(line=node.lineno, rule=rule, level=level,
                             title=title, detail=detail))

    try:
        root = ast.parse(source)
    except SyntaxError as exc:
        return [dict(line=max(1, exc.lineno or 1), rule="PY001", level="error",
                     title="Syntax error", detail=exc.msg)]
    except (RecursionError, OverflowError) as exc:
        raise ValueError("This syntax is too deeply nested. Review a smaller function.") from exc

    # Parsing alone accepts a return in a module or class. Track the nearest
    # enclosing scope, including a class declared inside a function.
    stack = [(root, False)]
    while stack:
        node, in_function = stack.pop()
        if isinstance(node, ast.Return) and not in_function:
            add(node, "PY108", "error", "Return outside a function",
                "A return statement must be inside a function. Check the indentation or assign a value instead.")
        if isinstance(node, ast.ClassDef):
            in_function = False
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            in_function = True
        stack.extend((child, in_function) for child in reversed(list(ast.iter_child_nodes(node))))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            for default in node.args.defaults + node.args.kw_defaults:
                if mutable(default):
                    add(default, "PY101", "warning", "Shared mutable default",
                        "Calls can share the same object. Default to None and create a fresh value inside the function.")
        elif isinstance(node, ast.ExceptHandler) and node.type is None:
            add(node, "PY102", "warning", "Bare exception handler",
                "This catches interrupts too. Catch the specific exceptions you expect and let unexpected failures surface.")
        elif isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
            if isinstance(node.values[-1], ast.Constant) and node.values[-1].value is None:
                add(node, "PY103", "note", "Check how zero is handled",
                    "The expression also maps 0, False and empty values to None. If these are valid, use an explicit None check.")
        elif isinstance(node, ast.Dict):
            seen = {}
            for key in node.keys:
                if not isinstance(key, ast.Constant):
                    continue
                if key.value in seen:
                    add(key, "PY104", "error", "Duplicate dictionary key",
                        f"This key replaces the value from line {seen[key.value]}. Rename a key or combine the values.")
                seen[key.value] = key.lineno
        elif isinstance(node, ast.Compare):
            for left, op, right in zip([node.left] + node.comparators, node.ops, node.comparators):
                if isinstance(op, (ast.Is, ast.IsNot)) and any(
                        isinstance(side, ast.Constant) and type(side.value) in (int, float, str, bytes, complex)
                        for side in (left, right)):
                    add(node, "PY105", "warning", "Identity check on a literal",
                        "Identity can differ for equal values. Use == or != for value comparison.")
                    break
        elif isinstance(node, ast.Assert) and isinstance(node.test, ast.Tuple) and node.test.elts:
            add(node, "PY106", "error", "Assertion always succeeds",
                "A non-empty tuple is truthy. Use assert condition, message without wrapping both in a tuple.")
        elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)):
            if (isinstance(node.right, ast.Constant) and node.right.value == 0
                    and isinstance(node.left, ast.Constant) and isinstance(node.left.value, (int, float, complex))):
                add(node, "PY107", "error", "Division by zero",
                    "A zero divisor raises ZeroDivisionError. Handle the empty case before doing arithmetic.")

    return sorted(findings, key=lambda item: item["line"])
