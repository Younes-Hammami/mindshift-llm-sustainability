"""Create local demo accounts without embedding any credentials in the repository."""

import getpass
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ecomind.storage import Store


def setting(name, label, secret=False):
    return os.getenv(name) or (getpass.getpass(label + ": ") if secret else input(label + ": "))


if __name__ == "__main__":
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    company = setting("ECOMIND_COMPANY", "Company name")
    manager = setting("ECOMIND_MANAGER_EMAIL", "Manager email")
    mp = setting("ECOMIND_MANAGER_PASSWORD", "Manager password (12+ characters)", True)
    employee = setting("ECOMIND_EMPLOYEE_EMAIL", "Employee email")
    ep = setting("ECOMIND_EMPLOYEE_PASSWORD", "Employee password (12+ characters)", True)
    Store().seed(company, manager, mp, employee, ep)
    print("Company and accounts created. No credentials were written to source files.")
