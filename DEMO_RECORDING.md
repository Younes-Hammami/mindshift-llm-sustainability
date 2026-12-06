# Recorded demonstration

The actual application walkthrough is saved at `docs/demo/ecomind-walkthrough.webm`: approximately 66 seconds, VP9, 1440x960, 25 fps. It is a silent, automated browser recording of the running local application, not a mock-up. No real LLM call was made. The LLM routes visibly say SIMULATION. Browser assertions and screenshots accompany the recording; no JavaScript page errors were observed.

Open the WebM in Chrome, Edge or VLC, or download it from GitHub. If the competition upload portal requires MP4, convert this local file with an installed video editor and check the converted playback before submission. No narration or human stage presentation was recorded.

## Exact sequence in the recording

1. Login screen and Manager login using generated temporary credentials.
2. AI Model Comparison: GPT-5 (high) to GPT-5 (low), Long, agentic = PASS.
3. Same pair with coding = FAIL.
4. Extra Long at the latest snapshot = INSUFFICIENT DATA, with no bucket substitution.
5. Environmental Trade-offs: GPT-5 (low) to Kimi K2 Thinking, reasoning, Long. Inspect the water increase.
6. Usage Impact Simulator: GPT-5 high to low, energy, 1,000 baseline requests and 4x growth. Break-even is about 3.34x.
7. Logout and Employee login. `125 x 8` = LOCAL, answer `1000`. Repeat = CACHE from the real computed local answer.
8. Draft a short email = LLM / SIMULATION, no provider call. Inspect AI Usage Report and baseline/resource table. Repeat remains SIMULATION and never becomes a cached generated answer.
9. Python ISO-date function with edge cases = BLOCKED at the default 30-second SLA.
10. Personal history. The recording script also verifies direct Employee access to `/manager` returns HTTP 403.
11. Manager login, Company AI Policies, increase maximum first-token latency to 90 seconds and save v2.
12. Employee login, repeat the Python task = eligible GPT-5 mini (high), explicitly SIMULATION under policy v2.
13. Manager overview and Company Usage Analytics show actual persisted demo records.

## Re-record or present manually

Follow README setup, then run:

```powershell
.\.venv\Scripts\python -m playwright install chromium
.\.venv\Scripts\python scripts/record_demo.py
```

The script creates an isolated temporary company database, generates account passwords, launches a loopback server on port 8017, verifies the journey, records video and captures screenshots. It never enables live API execution and does not reuse your company database. It closes its server afterward. Stop any unrelated process on that port before recording; the script does not stop unrelated applications.

For a narrated 3-4 minute team demo, use the same sequence and explain: per-query means are modelled; a lower benchmark proxy is a quality trade-off; two evaluation requests are blocked; local/cache energy is unknown; a live API ID cannot prove environmental attribution. End with the limitations and the jury access requirement in SUBMISSION_CHECKLIST.md.
