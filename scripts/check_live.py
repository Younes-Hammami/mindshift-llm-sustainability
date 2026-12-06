"""Optional, explicitly authorized real-provider smoke check. Never prints credentials."""

import json
from pathlib import Path
import sys

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ecomind.data import load_profiles
from ecomind.llm import live_status
from ecomind.policy import Policy
from ecomind.router import Cache, route_request


if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    status = live_status()
    if not status["ready"]:
        print(json.dumps({"result": "SKIPPED", "reason": status["message"], "generation_attempts": 0}))
        sys.exit(0)
    receipt = route_request(
        "Draft a short greeting email in one sentence.", Policy(live_mode=True), load_profiles(), Cache()
    )
    print(
        json.dumps(
            {
                "result": "PASS" if receipt.execution == "LIVE" else receipt.execution,
                "selected_configuration": receipt.config,
                "generation_attempts": receipt.llm_calls,
                "actual_answer_received": receipt.execution == "LIVE" and bool(receipt.answer.strip()),
                "footprint_attributed": receipt.estimate is not None and receipt.execution == "LIVE",
            }
        )
    )
    if receipt.execution == "ERROR":
        sys.exit(1)
