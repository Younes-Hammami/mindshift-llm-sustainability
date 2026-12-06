"""Print the timed HTML pitch to PDF and verify slide geometry/timing."""

from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.clock.install()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((ROOT / "presentation/EcoMind_Pitch_FR.html").as_uri())
        assert page.locator(".slide").count() == 9
        assert page.locator(".slide").evaluate_all("slides=>slides.map(s=>Number(s.dataset.seconds))") == [
            40,
            40,
            40,
            50,
            45,
            55,
            45,
            75,
            30,
        ]
        assert page.locator(".slide").evaluate_all(
            "slides=>slides.every(s=>s.scrollHeight<=s.clientHeight && s.scrollWidth<=s.clientWidth)"
        )
        assert page.locator("img").evaluate_all("nodes=>nodes.every(n=>n.complete&&n.naturalWidth>0)")
        page.locator("#demo").evaluate(
            "video=>new Promise((resolve,reject)=>{if(video.readyState>=1)resolve();else{video.onloadedmetadata=resolve;video.onerror=reject}})"
        )
        duration = page.locator("#demo").evaluate("video=>video.duration")
        assert 74.9 <= duration <= 75.0, duration
        page.pdf(
            path=str(ROOT / "presentation/EcoMind_Pitch_FR.pdf"),
            prefer_css_page_size=True,
            print_background=True,
        )
        # Exercise the actual automatic timeline using the browser test clock.
        page.get_by_role("button", name="Démarrer · 7 min").click()
        page.clock.fast_forward(315000)
        assert page.locator(".slide.current #demo").count() == 1
        page.locator("#demo").evaluate("video=>video.play()")
        assert not page.locator("#demo").evaluate("video=>video.paused")
        page.clock.fast_forward(75000)
        assert "CONCLUSION" in page.locator(".slide.current").inner_text()
        page.clock.fast_forward(30000)
        assert "finished" in page.locator("body").get_attribute("class")
        assert not errors, errors
        browser.close()
        print(
            f"PASS: 9 slides, 315+75+30=420 seconds; MP4 {duration:.3f}s; PDF generated; automatic timeline verified"
        )


if __name__ == "__main__":
    main()
