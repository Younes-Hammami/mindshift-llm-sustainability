"""Record and verify a real, isolated app walkthrough. No real LLM call or persistent demo secret."""

import json
import os
from pathlib import Path
import secrets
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
    shots = ROOT / "docs/screenshots"
    videos = ROOT / "docs/demo"
    shots.mkdir(parents=True, exist_ok=True)
    videos.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ecomind-demo-", ignore_cleanup_errors=True) as tmp:
        db_path = Path(tmp) / "demo.sqlite3"
        password = secrets.token_urlsafe(24)
        Store(db_path).seed("MindShift Demo", "manager@demo.test", password, "employee@demo.test", password)
        env = {
            **os.environ,
            "ECOMIND_DB": str(db_path),
            "ECOMIND_ENABLE_LIVE": "false",
            "ECOMIND_COOKIE_SECURE": "false",
        }
        log = open(Path(tmp) / "server.log", "w", encoding="utf8")
        server = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "src.ecomind.web:app", "--host", "127.0.0.1", "--port", "8017"],
            cwd=ROOT,
            env=env,
            stdout=log,
            stderr=log,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        try:
            for _ in range(100):
                try:
                    urllib.request.urlopen("http://127.0.0.1:8017/health", timeout=1)
                    break
                except OSError:
                    time.sleep(0.2)
            else:
                raise RuntimeError("App did not start")
            with sync_playwright() as p:
                browser = p.chromium.launch()
                context = browser.new_context(
                    viewport={"width": 1440, "height": 960},
                    record_video_dir=str(videos),
                    record_video_size={"width": 1440, "height": 960},
                )
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))

                def pause(ms=2500):
                    page.wait_for_timeout(ms)

                def nav(label):
                    page.get_by_role("button", name=label, exact=True).click()
                    page.get_by_role("heading", name=label, exact=True).wait_for()
                    page.evaluate("scrollTo(0,0)")
                    pause(1000)

                def login(role):
                    page.goto("http://127.0.0.1:8017/login")
                    page.get_by_label("Work email").fill(role + "@demo.test")
                    page.get_by_label("Password", exact=True).fill(password)
                    page.get_by_role("button", name="Sign in").click()
                    page.wait_for_url("**/" + role)
                    page.locator("#nav button").first.wait_for()
                    pause(1500)

                def logout():
                    page.get_by_role("button", name="Sign out", exact=True).click()
                    page.wait_for_url("**/login")

                page.goto("http://127.0.0.1:8017/login")
                page.screenshot(path=str(shots / "login.png"), full_page=True)
                pause()
                login("manager")
                nav("AI Model Comparison")
                page.get_by_role("button", name="Compare configurations").click()
                page.locator("#comparison-result").get_by_text("PASS", exact=True).wait_for()
                pause()
                page.screenshot(path=str(shots / "comparison.png"), full_page=True)
                page.get_by_label("Task category").select_option("coding")
                page.get_by_role("button", name="Compare configurations").click()
                page.locator("#comparison-result").get_by_text("FAIL", exact=True).wait_for()
                pause()
                page.get_by_label("Output length", exact=True).select_option("Extra Long")
                page.get_by_role("button", name="Compare configurations").click()
                page.get_by_text("INSUFFICIENT DATA", exact=True).wait_for()
                pause()
                nav("Environmental Trade-offs")
                page.get_by_label("Current configuration", exact=True).select_option("GPT-5 (low)")
                page.get_by_label("Candidate configuration", exact=True).select_option("Kimi K2 Thinking")
                page.get_by_label("Task category").select_option("reasoning")
                page.get_by_role("button", name="Detect trade-offs").click()
                page.locator("#comparison-result").get_by_text("water rises", exact=False).last.wait_for()
                pause()
                nav("Usage Impact Simulator")
                page.get_by_role("button", name="Simulate usage").click()
                page.get_by_text("Break-even growth", exact=True).wait_for()
                pause()
                logout()
                login("employee")

                def ask(button, execution):
                    page.get_by_role("button", name=button, exact=True).click()
                    page.get_by_role("button", name="Send request").click()
                    page.locator("#receipt .badge").filter(has_text=execution).first.wait_for()
                    page.locator("#receipt").scroll_into_view_if_needed()
                    pause()

                ask("Calculate 125 × 8", "LOCAL")
                ask("Calculate 125 × 8", "CACHE")
                ask("Draft a short email", "SIMULATION")
                page.screenshot(path=str(shots / "employee.png"), full_page=True)
                ask("Draft a short email", "SIMULATION")
                ask("Write a Python function", "NOT EXECUTED")
                nav("Personal Usage History")
                pause()
                denied = page.request.get("http://127.0.0.1:8017/manager")
                assert denied.status == 403
                logout()
                login("manager")
                nav("Company AI Policies")
                page.get_by_label("Maximum time to first answer token (seconds)").fill("90")
                page.get_by_role("button", name="Save company policy").click()
                page.get_by_text("Saved v2.", exact=False).wait_for()
                pause()
                logout()
                login("employee")
                ask("Write a Python function", "SIMULATION")
                assert "GPT-5 mini (high)" in page.locator("#receipt").inner_text()
                logout()
                login("manager")
                page.screenshot(path=str(shots / "manager.png"), full_page=True)
                pause(4000)
                nav("Company Usage Analytics")
                pause(4000)
                assert not errors, errors
                assert not page.locator("#global-error").inner_text()
                video = page.video
                context.close()
                video.save_as(str(videos / "ecomind-walkthrough.webm"))
                original = Path(video.path())
                if original.name != "ecomind-walkthrough.webm":
                    original.unlink(missing_ok=True)
                # Verify a responsive real page, using a separate context without recording secrets.
                mobile = browser.new_page(viewport={"width": 390, "height": 844})
                mobile.goto("http://127.0.0.1:8017/login")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
                mobile.screenshot(path=str(shots / "login-mobile.png"), full_page=True)
                browser.close()
                print(
                    json.dumps(
                        {
                            "result": "PASS",
                            "javascript_errors": errors,
                            "video": "docs/demo/ecomind-walkthrough.webm",
                            "screenshots": str(shots),
                            "api_calls": 0,
                        }
                    )
                )
        finally:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(server.pid), "/T", "/F"], capture_output=True)
            else:
                server.terminate()
            server.wait(timeout=15)
            log.close()


if __name__ == "__main__":
    main()
