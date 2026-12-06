"""Real local HTTP/browser flow with an explicitly fake provider, never a paid call."""

from pathlib import Path
import socket
import threading
import time

import pytest
from playwright.sync_api import sync_playwright
import uvicorn


def test_mocked_live_and_api_error_browser_states(system, provider):
    app, _, password = system
    state, key = provider
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        url = "http://127.0.0.1:" + str(listener.getsockname()[1])
        server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        thread = threading.Thread(target=lambda: server.run(sockets=[listener]), daemon=True)
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.02)
            assert server.started
            with sync_playwright() as p:
                if not Path(p.chromium.executable_path).exists():
                    pytest.skip("Browser not installed: python -m playwright install chromium")
                browser = p.chromium.launch()
                page = browser.new_page()
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))

                def login(role):
                    page.goto(url + "/login")
                    page.get_by_label("Work email").fill(role + "@a.test")
                    page.get_by_label("Password", exact=True).fill(password)
                    page.get_by_role("button", name="Sign in").click()
                    page.wait_for_url("**/" + role)
                    page.get_by_role("heading", level=1).wait_for()

                login("manager")
                page.locator("#policy-section summary").click()
                page.get_by_label("Quality tolerance (benchmark points)").fill("30")
                page.get_by_label("Response-time limit (seconds)").fill("90")
                page.get_by_label("Allow live AI answers", exact=True).check()
                page.get_by_role("button", name="Save policy", exact=True).click()
                page.get_by_text("Saved. Your assistant", exact=False).wait_for()
                page.get_by_role("button", name="Sign out", exact=True).click()
                page.wait_for_url("**/login")
                login("employee")
                assert page.locator("input[type=date]").count() == 0
                assert page.request.get(url + "/api/manager/live-status").status == 403

                def ask(prompt, label):
                    page.get_by_label("Your prompt").fill(prompt)
                    page.get_by_role("button", name="Send", exact=True).click()
                    page.locator("#receipt .badge").get_by_text(label, exact=True).wait_for()
                    assert key not in page.content()

                ask("Draft a short email", "LIVE")
                assert page.locator(".answer").inner_text() == "Explicitly mocked provider answer."
                assert "footprint is unknown" in page.locator("#receipt").inner_text()
                assert page.locator(".impact-metric strong").filter(has_text="Unknown").count() == 3
                state["generation_error"] = True
                ask("Draft a short email about tomorrow", "API ERROR")
                assert page.locator(".answer").count() == 0
                assert not errors, errors
                browser.close()
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            assert not thread.is_alive()
