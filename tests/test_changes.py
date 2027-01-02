"""Synthetic fixtures for static checks. The contents are never executed."""
import unittest

from backend.review import inspect_source


class LegacySourceCompatibility(unittest.TestCase):
    def test_valid_unicode_and_control_in_string(self):
        self.assertEqual(inspect_source('value = "\u2028"'), [])
        self.assertEqual(inspect_source('value = "\x1b"'), [])

from backend.storage import initialize
from backend.workspace import run
from pathlib import Path
from tempfile import TemporaryDirectory


class PythonFindings(unittest.TestCase):
    def test_rule_evidence_and_clean_counterexamples(self):
        examples = {
            "PY001": ("if x\n    pass", "if x:\n    pass"),
            "PY101": ("def f(items=[]): pass", "def f(items=None): pass"),
            "PY102": ("try: f()\nexcept: pass", "try: f()\nexcept KeyError: pass"),
            "PY103": ("free = count or None", "free = count if count is not None else None"),
            "PY104": ("d = {1: 1, 1: 2}", "d = {1: 1, 2: 2}"),
            "PY105": ("x is 42", "x == 42"),
            "PY106": ("assert (x, 'empty')", "assert x, 'empty'"),
            "PY107": ("2 // 0", "2 // 1"),
            "PY108": ("return value", "def result(): return value"),
            "API101": ('@app.route("/item")\ndef item(): return {"saved": True}, 204',
                       '@app.route("/item")\ndef item(): return "", 204'),
            "ML101": ("model.fit(X_test, y_test)", "model.fit(X_train, y_train)"),
        }
        for rule, (bad, good) in examples.items():
            with self.subTest(rule=rule):
                finding, = inspect_source(bad)
                self.assertEqual(finding["rule"], rule)
                self.assertEqual(finding["evidence"], bad.splitlines()[finding["line"] - 1].strip())
                for field in ("title", "detail", "fix", "test"):
                    self.assertTrue(finding[field].strip())
                self.assertEqual(inspect_source(good), [])

    def test_leakage_and_contract_scope(self):
        self.assertEqual(inspect_source("scaler.fit_transform(X_test)")[0]["rule"], "ML101")
        self.assertEqual(inspect_source("model.fit(X_train, y=y_test)")[0]["rule"], "ML101")
        for source in ("score = model.score(X_test, y_test)", "scaler.transform(X_test)",
                       "model.fit(X_train, validation_data=(X_test, y_test))",
                       "model.fit(latest, train_labels)", "def data(): return {'x': 1}, 204",
                       '@app.route("/x")\ndef x(): return {"ok": True}, 200',
                       '@app.route("/x")\ndef x():\n    def nested(): return "x", 204'):
            with self.subTest(source=source):
                self.assertEqual(inspect_source(source), [])


def file(path, source):
    return {"path": path, "source": source}


class ChangePreviewAPI(unittest.TestCase):
    def test_preview_is_scoped_and_does_not_save(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.db"
            initialize(path)
            result = run(path, {"project": 1, "action": "previewChanges", "files": [
                file("client.js", "button.addEventListener('onclick', handler);"),
                file("server.py", "result = 1 / 0"),
            ]})
            self.assertEqual({f["path"] for f in result["findings"]}, {"client.js", "server.py"})
            self.assertEqual(run(path, {"project": 1, "action": "state"})["reviews"], [])
            with self.assertRaises(ValueError):
                run(path, {"project": 2, "action": "previewChanges", "files": [file("x.py", "pass")]})


class ChangeReview(unittest.TestCase):
    def setUp(self):
        from backend.changes import inspect_files
        self.review = inspect_files

    def test_cross_file_method_and_linked_evidence(self):
        data = [file("app.ts", "// submit\nfetch('/api/items', {method: 'POST'});"),
                file("api/items.py", '# handler\n@app.get("/api/items")\ndef items(): return []')]
        for files in (data, data[::-1]):
            result = self.review(files)
            self.assertEqual(result["files"], files)
            self.assertEqual(result["total"], 1)
            finding, = result["findings"]
            self.assertEqual((finding["rule"], finding["path"], finding["line"]), ("API102", "app.ts", 2))
            self.assertEqual(finding["related"], {
                "path": "api/items.py", "line": 2, "evidence": '@app.get("/api/items")'})
            self.assertIn("POST", finding["detail"])
            self.assertIn("GET", finding["detail"])
            self.assertIn("fetch", finding["evidence"])
            self.assertIn(finding["level"], ("note", "warning", "error"))
            for field in ("title", "fix", "test"):
                self.assertTrue(finding[field].strip())

    def test_route_methods_and_ambiguous_inputs(self):
        server = file("app.py", '@app.route("/items", methods=["POST", "PUT"])\ndef items(): pass')
        mismatch = self.review([server, file("view.js", "fetch('/items?page=1')")])
        self.assertEqual(mismatch["findings"][0]["rule"], "API102")
        for source in ("fetch('/items', {method:'POST'})", "fetch('/other')",
                       "fetch('/items', options)", "fetch('/items', {method: verb})",
                       "fetch('/items', {...options})", "fetch(url)", "mock.fetch('/items')",
                       "// fetch('/items')", "const example = \"fetch('/items')\"",
                       "fetch('/items', {method:'GET', ...overrides})"):
            with self.subTest(source=source):
                self.assertEqual(self.review([server, file("view.js", source)])["total"], 0)
        both = [server, file("more.py", '@app.get("/items")\ndef items(): pass')]
        self.assertEqual(self.review([*both, file("list.js", "fetch('/items')")])["total"], 0)

    def test_web_rules(self):
        cases = [
            ("JS101", "main.ts", "btn.addEventListener('onclick', save);",
             "btn.addEventListener('click', save);"),
            ("HTML101", "form.html", '<div onclick="save()">Save</div>',
             '<button type="button" onclick="save()">Save</button>'),
            ("CSS101", "style.css", "button:focus { outline: none; }",
             "button:focus-visible { outline: 2px solid blue; }"),
            ("GAME101", "loop.js", "function frame(t){ player.x += 2; requestAnimationFrame(frame); }",
             "function frame(t){ player.x += 2 * dt; requestAnimationFrame(frame); }"),
        ]
        files = [file(path, "\r\n" + bad) for _, path, bad, _ in cases]
        result = self.review(files)
        self.assertEqual(result["total"], len(cases))
        for (rule, path, bad, _), finding in zip(cases, result["findings"]):
            self.assertEqual((finding["rule"], finding["path"], finding["line"]), (rule, path, 2))
            self.assertEqual(finding["evidence"], bad)
            for field in ("title", "detail", "fix", "test"):
                self.assertTrue(finding[field].strip())
            self.assertIn(finding["level"], ("error", "warning", "note"))
        patch = result["findings"][0]["patch"]
        self.assertIn("-" + cases[0][2], patch)
        self.assertIn("+" + cases[0][3], patch)
        self.assertEqual(result["files"], files)
        self.assertEqual(self.review([file(p, good) for _, p, _, good in cases])["findings"], [])

    def test_context_and_clean_web_counterexamples(self):
        examples = {
            "text.js": """// btn.addEventListener('onclick', save)
                const s = "btn.addEventListener('onclick', save)";
                /* requestAnimationFrame(t => { x += 1; }); */
                btn.addEventListener('online', report);""",
            "layout.css": """/* a:focus { outline: none; } */
                a:focus:not(:focus-visible) { outline: none; }
                a:focus { outline: 0; box-shadow: 0 0 0 3px red; }
                .example { content: 'a:focus { outline: none; }'; }""",
            "links.htm": """<!-- <span onclick='follow()'> -->
                <script>const s = "<span onclick='follow()'>";</script>
                <span onclick="go()" tabindex="0" onkeydown="key(event)">Go</span>""",
            "fixed.ts": """function frame() {
                while (accumulator >= step) { x += 2; accumulator -= step; }
                hero.x += speed * dt;
                requestAnimationFrame(frame);
            }
            function move() { x += 1; }""",
        }
        self.assertEqual(self.review([file(p, s) for p, s in examples.items()])["findings"], [])

    def test_non_executing_examples_are_not_reported(self):
        cases = [file("page.html", '<div title="onclick=\'example\'">Example</div>'),
                 file("setup.js", 'function initialize(){ x += 1; requestAnimationFrame(update); }')]
        self.assertEqual(self.review(cases)["findings"], [])

    def test_frame_and_focus_variants(self):
        sources = [
            ("one.js", "function frame() {\n y -= 3;\n requestAnimationFrame(frame); }") ,
            ("two.ts", "const tick = (time: number) => {\n hero.x += 1.5; requestAnimationFrame(tick); };") ,
            ("three.css", "a:focus-visible {\n OUTLINE: 0 !important; }"),
        ]
        result = self.review([file(p, s) for p, s in sources])
        self.assertEqual([(f["rule"], f["line"]) for f in result["findings"]],
                         [("GAME101", 2), ("GAME101", 2), ("CSS101", 2)])

    def test_file_shape_names_and_source(self):
        bad_paths = (
            "", None, 4, ".", "file.py.", ".py", "bad.py ", " dir/a.py", "../x.py", "./x.py",
            "root/../a.py", "dir/./x.py", "dir//x.py", "/tmp/file.py", r"..\x.py", r"C:\x.py",
            "C:x.py", r"\\share\file.py", "bad:stream.py", "con.py", "PrN/a.py", "NUL.txt/a.py",
            "COM1.py", "lpt².py", "CON .py", "aux.js", "bad?.py", "x*.py", "a\n.py",
            "a\x7f.py", "abc\u202e.py", "a\u200b.py", "abc\u2028.py", "x\udfff.py", "lib／x.py",
            "%2E%2E/test.py", "a" * 98 + ".py", "lib.xyz", "script.py.exe",
        )
        for path in bad_paths:
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.review([file(path, "pass")])
        for bad in (None, False, {}, [], "x", [None], [{}], [["foo", "bar"]],
                    [{"path": "a.py"}], [{"source": "pass"}], [dict(file("a.py", "pass"), cmd="extra")]):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                self.review(bad)
        for source in ("", "\t\n", False, 5, [], "a\0b", "x\udfff", "x\u202e", "\x1b[2J"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                self.review([file("a.js", source)])

    def test_portable_paths_and_limits(self):
        source = "# " + "x" * 49998
        path = r"src\फ़ाइल.PY"
        result = self.review([file(path, source)])
        self.assertEqual(result["files"], [file("src/फ़ाइल.PY", source)])
        self.assertEqual(self.review([file(f"{i}.py", "pass") for i in range(12)])["total"], 0)
        for files in ([file(f"{i}.py", "pass") for i in range(13)],
                      [file("a.py", source), file("b.py", "pass")],
                      [file("a.py", "pass"), file("a.py", "pass")],
                      [file("Dir/X.py", "pass"), file(r"dir\x.PY", "pass")],
                      [file("café.py", "pass"), file("cafe\u0301.py", "pass")]):
            with self.assertRaises(ValueError):
                self.review(files)

    def test_result_limits_order_and_no_execution(self):
        files = [file("s.py", 'raise SystemExit(10)\n' + "1 / 0\n" * 70),
                 file("a.js", "el.addEventListener('onclick', run);\n" * 12)]
        result = self.review(files)
        self.assertEqual(result["total"], 82)
        self.assertEqual(len(result["findings"]), 75)
        self.assertEqual(result["findings"][0]["path"], "s.py")
        self.assertEqual(result["findings"][-1]["line"], 5)
        source = "\t1 / 0  #" + "a" * 1000
        excerpt = self.review([file("a.py", "if True:\n" + source)])["findings"][0]["evidence"]
        self.assertLessEqual(len(excerpt), 160)
        self.assertTrue(excerpt.isprintable())
        self.assertIn("1 / 0", excerpt)

    def test_bounded_malformed_source(self):
        for name, raw in [("x.js", "/*" + "x" * 49998), ("x.css", "a" * 50000),
                          ("x.html", "<div " + " " * 49990), ("x.py", "if 1:\n")]:
            with self.subTest(name=name):
                self.assertIsInstance(self.review([file(name, raw)])["findings"], list)
        with self.assertRaises(ValueError):
            self.review([file("too-deep.py", "1+" * 20000 + "1")])


if __name__ == "__main__":
    unittest.main()
