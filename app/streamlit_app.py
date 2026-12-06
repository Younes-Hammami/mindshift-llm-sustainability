"""Retired unauthenticated prototype entry point."""

raise SystemExit(
    "EcoMind now requires authenticated access. Run: python -m uvicorn src.ecomind.web:app --host 127.0.0.1 --port 8000"
)
