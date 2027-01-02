"""Optional real-browser regression suite, isolated from the application dependencies."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.server import make_server
from backend.workspace import run


@contextmanager
def live(path, port=0):
    with make_server(path, port) as server:
        thread = Thread(target=server.serve_forever, args=(0.03,), daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()
            thread.join(timeout=5)


@contextmanager
def workspace(browser, url, width):
    page = browser.new_page(viewport={"width": width, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(4500)
    page.goto(url)
    expect(page.locator("#count")).to_have_text("3")
    try:
        yield page
        assert not errors, errors
    finally:
        page.close()


def project_switch(browser, root):
    path = root / "switch.db"
    with live(path) as url:
        for name in ["Second", "Third"]:
            run(path, {"action": "newProject", "name": name})
        for pid, title in enumerate(["Alpha only", "Beta only", "Gamma only"], 1):
            run(path, {"project": pid, "action": "task", "title": title})
        with workspace(browser, url, 1440) as page:
            page.on("dialog", lambda dialog: dialog.accept())
            page.locator("#source").fill("a_draft = 123")
            page.locator("#taskName").evaluate("el => {el.value = 'draft task'}")
            page.locator("#switch").click()
            held = []

            def intercept(route):
                data = route.request.post_data_json
                if data["action"] == "state" and data["project"] == 2:
                    held.append(route)
                else:
                    route.continue_()

            page.route("**/api", intercept)
            with page.expect_request("**/api"):
                page.get_by_role("button", name="Second", exact=True).click()
            page.wait_for_timeout(80)
            assert len(held) == 1
            stored = "() => localStorage.getItem('iris.project') || '1'"
            assert page.evaluate(stored) == "1", "Pending switch committed before state loaded"
            expect(page.locator("#projectName")).to_have_text("My workspace")
            expect(page.locator("#source")).to_have_value("a_draft = 123")
            held.pop().fulfill(status=503, json={"error": "Temporary test failure"})
            expect(page.locator("#projects")).to_be_visible()
            expect(page.locator("#projects")).to_contain_text("Temporary test failure")
            assert page.evaluate(stored) == "1"
            expect(page.locator("#source")).to_have_value("a_draft = 123")
            expect(page.locator("#taskName")).to_have_value("draft task")
            expect(page.locator("#taskList")).to_contain_text("Alpha only")
            page.unroute("**/api", intercept)
            page.get_by_role("button", name="Second", exact=True).click()
            expect(page.locator("#projectName")).to_have_text("Second")
            assert page.evaluate(stored) == "2"
            expect(page.locator("#source")).to_have_value("")
            expect(page.locator("#taskName")).to_have_value("")
            expect(page.locator("#taskList")).to_contain_text("Beta only")
            expect(page.locator("#taskList")).not_to_contain_text("Alpha only")

            # A late response from a previous choice must never replace a newer one.
            page.locator("#switch").click()
            page.get_by_role("button", name="My workspace", exact=True).click()
            expect(page.locator("#projectName")).to_have_text("My workspace")
            page.locator("#switch").click()
            page.route("**/api", intercept)
            with page.expect_request("**/api"):
                page.get_by_role("button", name="Second", exact=True).click()
            page.get_by_role("button", name="Third", exact=True).click()
            expect(page.locator("#projectName")).to_have_text("Third")
            with page.expect_response("**/api"):
                held.pop().continue_()
            page.wait_for_load_state("networkidle")
            assert page.evaluate(stored) == "3"
            expect(page.locator("#taskList")).to_contain_text("Gamma only")
            expect(page.locator("#taskList")).not_to_contain_text("Beta only")
            page.locator("#switch").click()
            with page.expect_request("**/api"):
                page.get_by_role("button", name="Second", exact=True).click()
            page.keyboard.press("Escape")
            expect(page.locator("#switch")).to_be_focused()
            with page.expect_response("**/api"):
                held.pop().continue_()
            page.wait_for_load_state("networkidle")
            assert page.evaluate(stored) == "3"
            expect(page.locator("#projectName")).to_have_text("Third")


def no_overflow(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (
        page.viewport_size, page.locator("#crumb").text_content())


def activate(page, selector):
    """Reach controls by tab order without programmatic focus."""
    target = page.locator(selector)
    for _ in range(90):
        if target.evaluate("el => el === document.activeElement"):
            page.keyboard.press("Enter")
            return
        page.keyboard.press("Tab")
    raise AssertionError(f"Cannot reach {selector} by keyboard")


def parking(browser, root):
    for width in (1440, 768, 360):
        path = root / f"parking-{width}.db"
        with live(path) as url, workspace(browser, url, width) as page:
            assert not run(path, {"action": "state", "project": 1})["reviews"]
            expect(page.locator("#findings .line")).to_have_text(["Line 1", "Line 7", "Line 8"])
            no_overflow(page)
            activate(page, "#modelButton")
            expect(page.locator("#models")).to_be_visible()
            page.keyboard.press("Escape")
            expect(page.locator("#modelButton")).to_be_focused()
            activate(page, "#run")
            expect(page.locator("#feedback")).to_be_visible()
            activate(page, "#findings .finding:nth-child(2) .line")
            expect(page.locator("#source")).to_be_focused()
            selected = page.locator("#source").evaluate("e => e.value.slice(e.selectionStart,e.selectionEnd)")
            assert selected.strip() == "return free or None", selected
            activate(page, "#findings .finding:nth-child(2) .make")
            expect(page.locator("#findings .finding:nth-child(2) .make")).to_have_text("View task")
            activate(page, "#feedback")
            expect(page.locator("#notes")).to_be_visible()
            page.keyboard.press("Tab")
            expect(page.locator("#note")).to_be_focused()
            page.keyboard.insert_text("Show zero when full")
            activate(page, "#saveFeedback button")
            expect(page.locator("#notes")).not_to_be_visible()
            expect(page.locator("#feedback")).to_be_focused()
            expect(page.locator("#feedback")).to_have_text("Edit feedback")
            no_overflow(page)
        with live(path) as url, workspace(browser, url, width) as page:
            activate(page, "[data-page=history]")
            expect(page.locator("#archive .row")).to_have_count(1)
            expect(page.locator("#archive")).to_contain_text("Show zero when full")
            activate(page, "#archive button")
            expect(page.locator("#feedback")).to_have_text("Edit feedback")
            activate(page, "[data-page=tasks]")
            expect(page.locator("#taskList .row")).to_have_count(1)
            expect(page.locator("#taskList")).to_contain_text("L7")
            no_overflow(page)
            activate(page, "[data-page=assistant]")
            expect(page.locator("#question")).to_be_editable()
            no_overflow(page)
            print("PASS parking, restart and keyboard at", width, flush=True)


def specialists(browser, root):
    with live(root / "specialists.db") as url, workspace(browser, url, 360) as page:
        page.locator("[data-page=assistant]").click()
        expect(page.locator("#specialist option")).to_have_count(15)
        page.locator("#question").fill("review this code diff")
        page.locator("#suggestSpecialist").click()
        expect(page.locator("#specialistInfo")).to_contain_text("Local trained category: review")
        expect(page.locator("#specialist")).to_have_value("")
        page.locator("#specialist").select_option("mail")
        expect(page.locator("#specialistInfo")).to_contain_text("Live Gmail")
        expect(page.locator("#mode")).to_have_value("Draft")
        assert page.locator("#mode").is_disabled()
        expect(page.locator("#question")).to_have_value("review this code diff")
        assert page.locator("#ask").is_disabled()
        no_overflow(page)
        page.on("dialog", lambda dialog: dialog.accept())
        page.locator("[data-page=review]").click()
        page.locator("#run").click()
        expect(page.locator("#discuss")).to_be_visible()
        page.locator("#discuss").click()
        expect(page.locator("#specialist")).to_have_value("")
        expect(page.locator("#mode")).to_have_value("Review")
        assert page.locator("#mode").is_enabled()


CHECKS = {"switch": project_switch, "parking": parking, "specialists": specialists}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=CHECKS)
    args = parser.parse_args()
    with TemporaryDirectory(prefix="IRIS browser ") as tmp, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"), headless=True)
        try:
            print("Chromium", browser.version, flush=True)
            for name, check in CHECKS.items():
                if args.only in (None, name):
                    check(browser, Path(tmp))
                    print("PASS", name, flush=True)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
