"""Record the simplified two-page app and verify the complete policy-to-impact journey."""

import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ecomind.storage import Store


def main():
    shots, videos = ROOT / "docs/screenshots", ROOT / "docs/demo"
    shots.mkdir(parents=True, exist_ok=True)
    videos.mkdir(parents=True, exist_ok=True)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 8017))  # Refuse to interact with an unrelated occupied port.
    with tempfile.TemporaryDirectory(prefix="ecomind-demo-", ignore_cleanup_errors=True) as tmp:
        password = secrets.token_urlsafe(24)
        db_path = Path(tmp) / "demo.sqlite3"
        Store(db_path).seed("MindShift Demo", "manager@demo.test", password, "employee@demo.test", password)
        env = {
            **os.environ,
            "ECOMIND_DB": str(db_path),
            "ECOMIND_ENABLE_LIVE": "false",
            "ECOMIND_COOKIE_SECURE": "false",
        }
        with open(Path(tmp) / "server.log", "w", encoding="utf8") as log:
            server = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "src.ecomind.web:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    "8017",
                ],
                cwd=ROOT,
                env=env,
                stdout=log,
                stderr=log,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            try:
                for _ in range(100):
                    if server.poll() is not None:
                        raise RuntimeError("Demo server exited before it was ready")
                    try:
                        urllib.request.urlopen("http://127.0.0.1:8017/health", timeout=1)
                        break
                    except OSError:
                        time.sleep(0.2)
                else:
                    raise RuntimeError("Demo server did not start")
                with sync_playwright() as p:
                    browser = p.chromium.launch()
                    context = browser.new_context(
                        viewport={"width": 1440, "height": 1000},
                        record_video_dir=str(Path(tmp) / "recording"),
                        record_video_size={"width": 1440, "height": 1000},
                    )
                    page = context.new_page()
                    errors = []
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    start = time.monotonic()

                    def pause(ms=2000):
                        page.wait_for_timeout(ms)

                    def login(role):
                        page.goto("http://127.0.0.1:8017/login")
                        page.get_by_label("Work email").fill(role + "@demo.test")
                        page.get_by_label("Password", exact=True).fill(password)
                        page.get_by_role("button", name="Sign in").click()
                        page.wait_for_url("**/" + role)
                        page.get_by_role(
                            "heading",
                            name="AI Model Comparison" if role == "manager" else "Smart AI Assistant",
                            exact=True,
                        ).wait_for()
                        assert page.locator("nav").count() == 0

                    def logout():
                        page.get_by_role("button", name="Sign out", exact=True).click()
                        page.wait_for_url("**/login")

                    def compare(status):
                        page.get_by_role("button", name="Compare", exact=True).click()
                        page.locator("#comparison-result .badge").get_by_text(status, exact=True).wait_for()
                        assert not page.locator("#global-error").inner_text()
                        page.locator("#comparison-result").scroll_into_view_if_needed()
                        pause()

                    def ask(prompt, execution):
                        page.get_by_label("Your prompt").fill(prompt)
                        page.get_by_role("button", name="Send", exact=True).click()
                        page.locator("#receipt .badge").get_by_text(execution, exact=True).wait_for()
                        page.get_by_role("heading", name="Environmental Impact", exact=True).wait_for()
                        page.locator("#receipt").scroll_into_view_if_needed()
                        assert not page.locator("#global-error").inner_text()
                        pause()

                    page.goto("http://127.0.0.1:8017/login")
                    page.screenshot(path=str(shots / "login.png"), full_page=True)
                    login("manager")
                    assert page.locator("select:visible").count() == 3
                    compare("Recommended")
                    assert page.locator(".comparison-table tbody tr").count() == 5
                    page.screenshot(path=str(shots / "manager.png"), full_page=True)
                    page.screenshot(path=str(shots / "comparison.png"), full_page=True)
                    page.get_by_label("Task type").select_option("coding")
                    assert page.locator("#comparison-result .badge").count() == 0
                    compare("Not Recommended")
                    page.get_by_text("Advanced comparison options", exact=False).first.click()
                    page.get_by_label("Answer length", exact=True).select_option("Extra Long")
                    compare("Not Enough Data")
                    assert "Unavailable" in page.locator("#comparison-result").inner_text()
                    page.get_by_label("Answer length", exact=True).select_option("Long")
                    page.get_by_label("Current model", exact=True).select_option("GPT-5 (low)")
                    page.get_by_label("Candidate model", exact=True).select_option("Kimi K2 Thinking")
                    page.get_by_label("Task type").select_option("reasoning")
                    compare("Recommended")
                    assert "water rises" in page.locator("#comparison-result .notice").inner_text()
                    page.get_by_label("Current model", exact=True).select_option("GPT-5 (high)")
                    page.get_by_label("Candidate model", exact=True).select_option("GPT-5 (low)")
                    page.get_by_label("Task type").select_option("agentic")
                    compare("Recommended")
                    page.locator("#usage-section summary").click()
                    page.get_by_role("button", name="Simulate usage", exact=True).click()
                    page.get_by_text("Savings disappear above 3.34", exact=False).wait_for()
                    pause()
                    page.locator("#data-section summary").click()
                    assert page.locator(".data-flow li").count() == 5
                    assert "Tool-use benchmark" in page.locator("#data-context").inner_text()
                    page.locator("#data-section").scroll_into_view_if_needed()
                    page.screenshot(path=str(shots / "data-method.png"), full_page=True)
                    pause()
                    page.locator("#policy-section summary").click()
                    # Only a real approved list, one quality tolerance and one latency field.
                    checked_ids = page.locator(".approval-option input:checked").evaluate_all(
                        "nodes => nodes.map(n => n.id)"
                    )
                    for checkbox_id in checked_ids:
                        page.locator("#" + checkbox_id).uncheck()
                    page.get_by_label("Find a configuration").fill("GPT-5 mini")
                    page.get_by_label("GPT-5 mini (minimal)", exact=True).check()
                    page.get_by_label("Quality tolerance (benchmark points)").fill("30")
                    page.get_by_label("Response-time limit (seconds)").fill("90")
                    page.get_by_role("button", name="Save policy", exact=True).click()
                    page.get_by_text("Saved. Your assistant", exact=False).wait_for()
                    assert page.locator("#comparison-result .badge").count() == 0
                    pause()
                    logout()
                    login("employee")
                    ask("125 x 8", "LOCAL")
                    assert page.locator(".answer").inner_text() == "1000"
                    ask("125 x 8", "CACHE")
                    ask("Draft a short email confirming Tuesday's meeting", "SIMULATION")
                    assert page.get_by_role("heading", name="Your answer", exact=True).count() == 0
                    assert page.get_by_role("heading", name="Routing decision", exact=True).count() == 1
                    assert "GPT-5 mini (minimal)" in page.locator("#receipt").inner_text()
                    assert page.locator(".impact-metric").count() == 3
                    page.screenshot(path=str(shots / "employee.png"), full_page=True)
                    ask("Draft a short email confirming Tuesday's meeting", "SIMULATION")
                    assert page.request.get("http://127.0.0.1:8017/manager").status == 403
                    logout()
                    login("manager")
                    page.locator("#policy-section summary").click()
                    checked_ids = page.locator(".approval-option input:checked").evaluate_all(
                        "nodes => nodes.map(n => n.id)"
                    )
                    for checkbox_id in checked_ids:
                        page.locator("#" + checkbox_id).uncheck()
                    page.get_by_role("button", name="Save policy", exact=True).click()
                    page.get_by_text("Saved. Your assistant", exact=False).wait_for()
                    logout()
                    login("employee")
                    ask("Draft a short email", "Not run")
                    assert "No approved configuration meets" in page.locator("#receipt").inner_text()
                    duration = time.monotonic() - start
                    assert duration < 180, f"Walkthrough took {duration:.1f}s"
                    assert not errors, errors
                    video = page.video
                    context.close()
                    video.save_as(str(videos / "ecomind-walkthrough.webm"))
                    original = Path(video.path())
                    if original.name != "ecomind-walkthrough.webm":
                        original.unlink(missing_ok=True)
                    mobile = browser.new_page(viewport={"width": 390, "height": 844})
                    mobile.goto("http://127.0.0.1:8017/login")
                    mobile.screenshot(path=str(shots / "login-mobile.png"), full_page=True)
                    for role in ["manager", "employee"]:
                        mobile.get_by_label("Work email").fill(role + "@demo.test")
                        mobile.get_by_label("Password", exact=True).fill(password)
                        mobile.get_by_role("button", name="Sign in").click()
                        mobile.wait_for_url("**/" + role)
                        mobile.get_by_role("heading", level=1).wait_for()
                        assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
                        mobile.screenshot(path=str(shots / (role + "-mobile.png")), full_page=True)
                        mobile.get_by_role("button", name="Sign out", exact=True).click()
                        mobile.wait_for_url("**/login")
                    browser.close()
                    print(
                        json.dumps(
                            {
                                "result": "PASS",
                                "javascript_errors": errors,
                                "walkthrough_seconds": round(duration, 1),
                                "video": "docs/demo/ecomind-walkthrough.webm",
                                "provider_calls": 0,
                            }
                        )
                    )
            finally:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/PID", str(server.pid), "/T", "/F"], capture_output=True)
                else:
                    server.terminate()
                server.wait(timeout=15)


if __name__ == "__main__":
    main()
