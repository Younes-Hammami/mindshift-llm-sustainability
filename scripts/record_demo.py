"""Verify the real browser workflow and record a 75-second French narrated demonstration."""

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
import wave

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ecomind.storage import Store


def main():
    shots, videos = ROOT / "docs/screenshots", ROOT / "demo"
    shots.mkdir(parents=True, exist_ok=True)
    videos.mkdir(parents=True, exist_ok=True)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 8017))
    with tempfile.TemporaryDirectory(prefix="ecomind-advisor-", ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        password = secrets.token_urlsafe(24)
        db_path = tmp / "demo.sqlite3"
        Store(db_path).seed("MindShift Demo", "manager@demo.test", password, "employee@demo.test", password)
        subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-File",
                str(ROOT / "scripts/render_narration.ps1"),
                "-OutputDirectory",
                str(tmp / "audio"),
            ],
            check=True,
            capture_output=True,
        )
        stage_durations = [20, 15, 25, 15]
        audio_durations = []
        for i, limit in enumerate(stage_durations):
            with wave.open(str(tmp / "audio" / f"segment-{i}.wav")) as audio:
                duration = audio.getnframes() / audio.getframerate()
            assert duration <= limit, (i, duration, limit)
            audio_durations.append(round(duration, 2))
        env = {**os.environ, "ECOMIND_DB": str(db_path), "ECOMIND_COOKIE_SECURE": "false"}
        with open(tmp / "server.log", "w", encoding="utf8") as log:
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
                        raise RuntimeError("Demo server exited")
                    try:
                        urllib.request.urlopen("http://127.0.0.1:8017/health", timeout=1)
                        break
                    except OSError:
                        time.sleep(0.2)
                else:
                    raise RuntimeError("Demo server unavailable")
                with sync_playwright() as p:
                    browser = p.chromium.launch()
                    errors = []
                    base = "http://127.0.0.1:8017"

                    def sign_in(context, role):
                        response = context.request.post(
                            base + "/api/login", data={"email": role + "@demo.test", "password": password}
                        )
                        assert response.status == 200

                    def compare(page, status):
                        page.get_by_role("button", name="Compare", exact=True).click()
                        page.locator("#comparison-result .badge").get_by_text(status, exact=True).wait_for()
                        assert not page.locator("#global-error").inner_text()

                    # Separate verification before recording: failures, missing evidence, trade-offs and rebound.
                    checks = browser.new_context(viewport={"width": 1440, "height": 1000})
                    sign_in(checks, "manager")
                    page = checks.new_page()
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    page.goto(base + "/manager")
                    page.get_by_role("heading", name="AI Model Comparison", exact=True).wait_for()
                    compare(page, "Recommended")
                    page.get_by_label("Task type").select_option("coding")
                    compare(page, "Not Recommended")
                    page.get_by_text("Advanced comparison options", exact=False).first.click()
                    page.get_by_label("Answer length", exact=True).select_option("Extra Long")
                    compare(page, "Not Enough Data")
                    page.get_by_label("Answer length", exact=True).select_option("Long")
                    page.get_by_label("Current model", exact=True).select_option("GPT-5 (low)")
                    page.get_by_label("Candidate model", exact=True).select_option("Kimi K2 Thinking")
                    page.get_by_label("Task type").select_option("reasoning")
                    compare(page, "Recommended")
                    assert "water rises" in page.locator("#comparison-result").inner_text()
                    page.get_by_label("Current model", exact=True).select_option("GPT-5 (high)")
                    page.get_by_label("Candidate model", exact=True).select_option("GPT-5 (low)")
                    page.get_by_label("Task type").select_option("agentic")
                    compare(page, "Recommended")
                    page.locator("#usage-section summary").click()
                    page.get_by_role("button", name="Simulate usage", exact=True).click()
                    page.get_by_text("Savings disappear above 3.34", exact=False).wait_for()
                    page.locator("#data-section summary").click()
                    assert page.locator(".data-flow li").count() == 5
                    page.locator("#data-section").screenshot(path=str(shots / "data-method.png"))
                    checks.close()

                    context = browser.new_context(
                        viewport={"width": 1440, "height": 1000},
                        record_video_dir=str(tmp / "recording"),
                        record_video_size={"width": 1440, "height": 1000},
                    )
                    sign_in(context, "manager")
                    page = context.new_page()
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    start = time.monotonic()

                    def until(seconds):
                        remaining = seconds - (time.monotonic() - start)
                        assert remaining > 0, f"Stage overrun at {seconds}s"
                        page.wait_for_timeout(remaining * 1000)

                    page.goto(base + "/manager")
                    page.get_by_role("heading", name="AI Model Comparison", exact=True).wait_for()
                    compare(page, "Recommended")
                    page.locator("#comparison-result").scroll_into_view_if_needed()
                    page.screenshot(path=str(shots / "comparison.png"))
                    page.screenshot(path=str(shots / "manager.png"), full_page=True)
                    until(20)
                    page.locator("#policy-section summary").click()
                    page.locator("#policy-section").scroll_into_view_if_needed()
                    checked_ids = page.locator(".approval-option input:checked").evaluate_all(
                        "nodes => nodes.map(n => n.id)"
                    )
                    for element_id in checked_ids:
                        page.locator("#" + element_id).uncheck()
                    page.get_by_label("Find a configuration").fill("GPT-5 mini")
                    page.get_by_label("GPT-5 mini (minimal)", exact=True).check()
                    page.get_by_label("Quality tolerance (benchmark points)").fill("30")
                    page.get_by_label("Response-time limit (seconds)").fill("90")
                    page.get_by_role("button", name="Save policy", exact=True).click()
                    page.get_by_text("Saved. Your advisor", exact=False).wait_for()
                    page.locator("#policy-form button[type=submit]").scroll_into_view_if_needed()
                    until(35)
                    sign_in(context, "employee")
                    page.goto(base + "/employee")
                    page.get_by_role("heading", name="AI Model Advisor", exact=True).wait_for()
                    assert page.locator("select").count() == 0
                    page.get_by_label("Prompt to analyze").fill(
                        "Rédige un court email pour confirmer la réunion de demain."
                    )
                    page.wait_for_timeout(1800)
                    with page.expect_response("**/api/employee/analyze") as response:
                        page.get_by_role("button", name="Analyze Prompt", exact=True).click()
                    result = response.value.json()
                    assert (
                        result["status"] == "RECOMMENDED"
                        and result["configuration"] == "GPT-5 mini (minimal)"
                    )
                    assert result["llm_api_calls"] == 0 and "answer" not in result
                    page.locator("#advice h2").wait_for()
                    page.locator("#advice").scroll_into_view_if_needed()
                    assert page.locator(".impact-metric").count() == 3
                    page.screenshot(path=str(shots / "employee.png"), full_page=True)
                    until(60)
                    page.locator(".impact-report").scroll_into_view_if_needed()
                    page.screenshot(path=str(shots / "impact.png"))
                    until(75)
                    video = page.video
                    context.close()
                    source = Path(video.path())
                    # Also check genuine non-LLM advice, no-result behavior and responsive layouts.
                    verify = browser.new_context(viewport={"width": 390, "height": 844})
                    mobile = verify.new_page()
                    mobile.goto(base + "/login")
                    mobile.screenshot(path=str(shots / "login-mobile.png"), full_page=True)
                    for role in ["manager", "employee"]:
                        sign_in(verify, role)
                        mobile.goto(base + "/" + role)
                        mobile.get_by_role("heading", level=1).wait_for()
                        assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
                        mobile.screenshot(path=str(shots / (role + "-mobile.png")), full_page=True)
                    assert verify.request.get(base + "/manager").status == 403
                    csrf = verify.request.get(base + "/api/me").json()["csrf"]
                    for prompt, expected in [
                        ("125 x 8", "NO_LLM_NEEDED"),
                        ("Draft an exhaustive email of 2000 words", "NOT_ENOUGH_DATA"),
                    ]:
                        r = verify.request.post(
                            base + "/api/employee/analyze",
                            data={"prompt": prompt},
                            headers={"x-csrf-token": csrf},
                        ).json()
                        assert r["status"] == expected and r["estimate"] is None and "answer" not in r
                    mobile.goto(base + "/login")
                    mobile.screenshot(path=str(shots / "login.png"), full_page=True)
                    browser.close()
                    assert not errors, errors
                ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
                command = [ffmpeg, "-y", "-i", str(source)]
                for i in range(4):
                    command += ["-i", str(tmp / "audio" / f"segment-{i}.wav")]
                filters = [
                    f"[{i + 1}:a]apad,atrim=duration={d},asetpts=PTS-STARTPTS[a{i}]"
                    for i, d in enumerate(stage_durations)
                ]
                filters += [
                    "[a0][a1][a2][a3]concat=n=4:v=0:a=1[voice]",
                    "[0:v]fps=25,tpad=stop_mode=clone:stop_duration=2[screen]",
                ]
                command += [
                    "-filter_complex",
                    ";".join(filters),
                    "-map",
                    "[screen]",
                    "-map",
                    "[voice]",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "fast",
                    "-crf",
                    "23",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "128k",
                    "-t",
                    "75",
                    "-movflags",
                    "+faststart",
                    str(videos / "EcoMind_Demo_FR.mp4"),
                ]
                subprocess.run(command, check=True, capture_output=True)
                evidence = {
                    "result": "PASS",
                    "javascript_errors": errors,
                    "video": "demo/EcoMind_Demo_FR.mp4",
                    "duration_seconds": 75,
                    "narration": "French; Microsoft Hortense Desktop synthetic voice over real application recording",
                    "narration_segment_seconds": audio_durations,
                    "llm_api_calls": 0,
                    "advisor_example": result,
                }
                (videos / "verification.json").write_text(
                    json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
                )
                print(
                    json.dumps(
                        {k: v for k, v in evidence.items() if k != "advisor_example"}, ensure_ascii=False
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
