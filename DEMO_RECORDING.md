# Real French demo — 75 seconds

Windows reproduction: install requirements-lock.txt, install Playwright Chromium, prepare the supplied official CSV, run `python scripts/record_demo.py`. Requires French Microsoft Hortense Desktop.

The script uses a temporary isolated company/database and random credentials. It verifies comparison pass/fail/missing data, WaterTrap, ReboundGuard, policy save, Advisor recommendation/tool/missing-data states, mobile layout and role denial. Real Chromium recording: 1440×1000, 25 fps. Synthetic French narration is added using Windows speech; imageio-ffmpeg produces H.264/AAC MP4. No LLM is contacted.

| Time | Genuine application view |
|---|---|
| 00:00–00:20 | Dataset Manager comparison |
| 00:20–00:35 | Approvals and policy save |
| 00:35–01:00 | Employee local classification and recommendation |
| 01:00–01:15 | Energy/carbon/water, baseline/date, advice-only limit |

Output: demo/EcoMind_Demo_FR.mp4. Evidence: demo/verification.json. Frame holds retain actual results; no fabricated pixels. Earlier silent walkthrough is superseded.
