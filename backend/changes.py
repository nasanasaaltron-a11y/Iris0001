"""Bounded static analysis of explicitly supplied files. Never opens or executes them."""
import difflib
import re
import unicodedata
from collections import defaultdict
from pathlib import PurePosixPath
from html.parser import HTMLParser

from .review import MAX_FINDINGS, MAX_SOURCE, code_text, excerpt, finding, inspect_source

EXTENSIONS = {'.py', '.js', '.mjs', '.cjs', '.ts', '.jsx', '.tsx', '.html', '.htm', '.css'}
JS = {'.js', '.mjs', '.cjs', '.ts', '.jsx', '.tsx'}
RESERVED = re.compile(r'^(?:con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³])(?:\.|$)', re.I)


def portable_path(path):
    if not isinstance(path, str) or not path or len(path) > 100:
        raise ValueError('Use a relative file path up to 100 characters.')
    path = path.replace('\\', '/')
    if any(not c.isprintable() or unicodedata.category(c) in {'Cf', 'Cs', 'Zl', 'Zp'} for c in path):
        raise ValueError('Invalid file path characters.')
    parts = path.split('/')
    if any(not p or p in {'.', '..'} or p != p.strip() or p.endswith('.') or
           RESERVED.match(p) or RESERVED.match(p.split('.', 1)[0].rstrip() + '.') or any(c in p for c in '<>:"|?*%／') for p in parts):
        raise ValueError('Use a portable relative path without traversal.')
    suffix = PurePosixPath(path).suffix.lower()
    if suffix not in EXTENSIONS or parts[-1].lower() == suffix:
        raise ValueError('Unsupported file type.')
    return path


def masked(source, *, strings=True):
    """Mask comments and optionally strings while preserving offsets and line breaks."""
    out = list(source)
    i = 0
    while i < len(source):
        start = i
        if source.startswith('//', i):
            end = source.find('\n', i)
            end = len(source) if end < 0 else end
        elif source.startswith('/*', i):
            end = source.find('*/', i + 2)
            end = len(source) if end < 0 else end + 2
        elif source[i] in "'\"`":
            quote = source[i]
            i += 1
            while i < len(source):
                if source[i] == '\\':
                    i += 2
                elif source[i] == quote:
                    i += 1
                    break
                else:
                    i += 1
            end = min(i, len(source))
            if not strings:
                continue
        else:
            i += 1
            continue
        for j in range(start, end):
            if source[j] != '\n':
                out[j] = ' '
        i = end
    return ''.join(out)


def inspect_files(files):
    if not isinstance(files, list) or not 1 <= len(files) <= 12:
        raise ValueError('Select between 1 and 12 files.')
    normalized, seen = [], set()
    for item in files:
        if not isinstance(item, dict) or set(item) != {'path', 'source'}:
            raise ValueError('Each file needs a path and source.')
        path = portable_path(item['path'])
        key = unicodedata.normalize('NFC', path).casefold()
        if key in seen:
            raise ValueError('Duplicate file path.')
        seen.add(key)
        code_text(item['source'])
        normalized.append({'path': path, 'source': item['source']})
    if sum(len(f['source']) for f in normalized) > MAX_SOURCE:
        raise ValueError('Use at most 50,000 characters in total.')

    results, endpoints, calls = [], defaultdict(list), []
    for file in normalized:
        path, raw = file['path'], file['source']
        source = code_text(raw)
        lines = source.split('\n')
        ext = PurePosixPath(path).suffix.lower()
        local = []
        def add(pos, rule, title, detail, fix, test, level='warning'):
            line = source.count('\n', 0, pos) + 1
            local.append({'path': path, **finding(lines, line, rule, level, title, detail, fix, test)})
            return local[-1]
        if ext == '.py':
            routes = []
            for f in inspect_source(source, routes=routes):
                local.append({'path': path, **f})
            for url, methods, line in routes:
                endpoints[url].append((methods, path, line, excerpt(lines[line-1])))
        elif ext in JS:
            code = masked(source)
            comments = masked(source, strings=False)
            for m in re.finditer(r"\baddEventListener\s*\(\s*(['\"])onclick\1", comments):
                if not code[m.start():].startswith('addEventListener'):
                    continue
                f = add(m.start(), 'JS101', 'Invalid click event name', 'The click event is named click, so this handler does not run on a click.', 'Use click as the event name.', 'Click the control and assert the handler runs.')
                original = lines[f['line']-1]
                replacement = original.replace('onclick', 'click', 1)
                f['patch'] = '\n'.join(difflib.unified_diff([original], [replacement], fromfile=path, tofile=path, lineterm=''))
            pattern = r"(?<![\w.$])fetch\s*\(\s*(['\"])(/[^'\"\n]*)\1\s*(?:,\s*(\{[^{}]*\}|[^)]*))?\)"
            for m in re.finditer(pattern, comments):
                if not code[m.start():].startswith('fetch'):
                    continue
                options = m.group(3)
                if options is None:
                    method = 'GET'
                elif options.startswith('{') and '...' not in options:
                    v = re.search(r"\bmethod\s*:\s*(['\"])([A-Za-z]+)\1", options)
                    if 'method' in options and not v:
                        continue
                    method = v.group(2).upper() if v else 'GET'
                else:
                    continue
                calls.append((m.group(2).split('?', 1)[0], method, path, source.count('\n', 0, m.start()) + 1, lines))
            # Conservative heuristic scoped to animation callbacks with a literal increment.
            for m in re.finditer(r'\b(?:[\w.]+)\s*[+\-]=\s*\d+(?:\.\d+)?\s*;', code):
                prefix = code[max(0, m.start()-500):m.start()]
                suffix = code[m.end():min(len(code), m.end()+500)]
                # Only flag a directly identifiable callback that schedules itself.
                declaration = re.search(r'(?:function\s+(\w+)\s*\([^)]*\)|(?:const|let)\s+(\w+)\s*=\s*\([^)]*\)\s*=>)\s*\{[^{}]*$', prefix)
                name = (declaration.group(1) or declaration.group(2)) if declaration else None
                recursive = name and re.search(r'\brequestAnimationFrame\s*\(\s*' + re.escape(name) + r'\s*\)', suffix.split('}', 1)[0])
                if recursive and not re.search(r'\b(?:while|for)\s*\(', prefix[-100:]):
                    add(m.start(), 'GAME101', 'Frame-dependent movement', 'A fixed movement per animation frame changes speed with frame rate.', 'Scale movement by elapsed time or use a fixed time step.', 'Simulate equal elapsed time at two frame rates and compare positions.')
        elif ext == '.css':
            code = masked(source)
            for block in re.finditer(r'([^{}]{1,512})\{([^{}]{0,4096})\}', code):
                selector, body = block.group(1), block.group(2)
                if ':focus' not in selector.lower() or ':not(:focus-visible)' in selector.lower() or re.search(r'\bbox-shadow\s*:', body, re.I):
                    continue
                m = re.search(r'\boutline\s*:\s*(?:none|0)\s*(?:!important\s*)?;', body, re.I)
                if m:
                    add(block.start(2) + m.start(), 'CSS101', 'Focus outline removed', 'Keyboard focus may no longer be visible.', 'Provide a visible focus indicator.', 'Tab to the control and check its focus indicator.')
        elif ext in {'.html', '.htm'}:
            stripped = re.sub(r'<!--[\s\S]*?(?:-->|$)|<script\b[\s\S]*?(?:</script\s*>|$)', lambda m: ''.join('\n' if c == '\n' else ' ' for c in m.group()), source, flags=re.I)
            for m in re.finditer(r'<(div|span)\b[^>]{0,512}\bonclick\s*=\s*[^>]{0,512}>', stripped, re.I):
                class Attributes(HTMLParser):
                    def handle_starttag(self, tag, attrs):
                        self.names = {name for name, _ in attrs}
                parsed = Attributes()
                parsed.names = set()
                parsed.feed(m.group())
                if 'onclick' not in parsed.names or ('tabindex' in parsed.names and parsed.names.intersection({'onkeydown', 'onkeyup', 'onkeypress'})):
                    continue
                add(m.start(), 'HTML101', 'Click action lacks keyboard support', 'A generic element with only a click handler may be unreachable by keyboard.', 'Use a button with an accessible name.', 'Activate the control with keyboard and pointer.')
        local.sort(key=lambda x: x['line'])
        results.extend(local)

    for url, method, path, line, lines in calls:
        routes = endpoints.get(url)
        if not routes or any(methods is None for methods, *_ in routes):
            continue
        methods = set().union(*(r[0] for r in routes))
        if method in methods:
            continue
        _, related_path, related_line, related_evidence = routes[0]
        f = finding(lines, line, 'API102', 'warning', 'HTTP method mismatch',
                    f'The client uses {method} but the visible route declares {", ".join(sorted(methods))}.',
                    'Align the client method and server route.', 'Exercise this request against the service and assert its status and response.')
        f.update(path=path, related={'path': related_path, 'line': related_line, 'evidence': related_evidence})
        results.append(f)
    order = {f['path']: i for i, f in enumerate(normalized)}
    results.sort(key=lambda f: (order[f['path']], f['line']))
    return {'files': normalized, 'findings': results[:MAX_FINDINGS], 'total': len(results)}
