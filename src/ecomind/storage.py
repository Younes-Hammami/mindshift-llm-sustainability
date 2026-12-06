"""SQLite tenants, opaque expiring sessions and private per-user caches."""

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path

from .policy import Policy
from .router import Cache


def password_hash(password):
    if not 12 <= len(password) <= 256:
        raise ValueError("Use a password of 12 to 256 characters")
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password, encoded):
    try:
        _, salt, digest = encoded.split("$")
        actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
        return hmac.compare_digest(actual.hex(), digest)
    except (ValueError, TypeError):
        return False


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


class Store:
    def __init__(self, path=None):
        self.path = Path(path or os.getenv("ECOMIND_DB", "data/ecomind.sqlite3"))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS companies(id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
            CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, company_id INTEGER NOT NULL REFERENCES companies(id),
                email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('MANAGER','EMPLOYEE')));
            CREATE TABLE IF NOT EXISTS policies(company_id INTEGER PRIMARY KEY REFERENCES companies(id), body TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
                csrf TEXT NOT NULL, expires REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS usage(id INTEGER PRIMARY KEY, company_id INTEGER NOT NULL REFERENCES companies(id),
                user_id INTEGER NOT NULL REFERENCES users(id), created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                policy_version INTEGER NOT NULL, receipt TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS cache(company_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
                key TEXT NOT NULL, body TEXT NOT NULL, PRIMARY KEY(company_id,user_id,key));
            CREATE TABLE IF NOT EXISTS login_attempts(key TEXT NOT NULL, created REAL NOT NULL);
            """)

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def seed(self, company, manager_email, manager_password, employee_email, employee_password):
        # Atomic, deliberately refuses to replace existing accounts or change their tenant.
        manager, employee = password_hash(manager_password), password_hash(employee_password)
        with self.connection() as db:
            cid = db.execute("INSERT INTO companies(name) VALUES(?) RETURNING id", (company,)).fetchone()[0]
            for email, hashed, role in [
                (manager_email, manager, "MANAGER"),
                (employee_email, employee, "EMPLOYEE"),
            ]:
                db.execute(
                    "INSERT INTO users(company_id,email,password_hash,role) VALUES(?,?,?,?)",
                    (cid, email.strip().lower(), hashed, role),
                )
            db.execute("INSERT INTO policies VALUES(?,?)", (cid, json.dumps(asdict(Policy()))))
        return cid

    def login(self, email, password, ip):
        key = token_hash(ip + "|" + email.lower())
        now = time.time()
        with self.connection() as db:
            db.execute("DELETE FROM login_attempts WHERE created < ?", (now - 900,))
            count = db.execute("SELECT count(*) FROM login_attempts WHERE key=?", (key,)).fetchone()[0]
            if count >= 10:
                return None
            db.execute("INSERT INTO login_attempts VALUES(?,?)", (key, now))
            user = db.execute("SELECT * FROM users WHERE email=?", (email.strip().lower(),)).fetchone()
            dummy = "scrypt$" + "00" * 16 + "$" + "00" * 64
            valid = verify_password(password, user["password_hash"] if user else dummy)
            if not user or not valid:
                return None
            token, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
            db.execute("DELETE FROM sessions WHERE expires < ?", (now,))
            db.execute(
                "INSERT INTO sessions VALUES(?,?,?,?)", (token_hash(token), user["id"], csrf, now + 28800)
            )
            db.execute("DELETE FROM login_attempts WHERE key=?", (key,))
        return token

    def principal(self, token):
        with self.connection() as db:
            r = db.execute(
                """SELECT u.id,u.company_id,u.email,u.role,c.name company,s.csrf
                FROM sessions s JOIN users u ON u.id=s.user_id JOIN companies c ON c.id=u.company_id
                WHERE s.token_hash=? AND s.expires>?""",
                (token_hash(token), time.time()),
            ).fetchone()
            return dict(r) if r else None

    def logout(self, token):
        with self.connection() as db:
            db.execute("DELETE FROM sessions WHERE token_hash=?", (token_hash(token),))

    def policy(self, cid):
        with self.connection() as db:
            return Policy(
                **json.loads(db.execute("SELECT body FROM policies WHERE company_id=?", (cid,)).fetchone()[0])
            )

    def save_policy(self, cid, policy):
        with self.connection() as db:
            old = json.loads(db.execute("SELECT body FROM policies WHERE company_id=?", (cid,)).fetchone()[0])
            policy.version = old["version"] + 1
            db.execute("UPDATE policies SET body=? WHERE company_id=?", (json.dumps(asdict(policy)), cid))
            db.execute("DELETE FROM cache WHERE company_id=?", (cid,))
        return policy

    def record(self, user, policy, receipt):
        body = receipt.to_dict()
        # Persist metrics and answer for personal history, never the raw prompt.
        with self.connection() as db:
            db.execute(
                "INSERT INTO usage(company_id,user_id,policy_version,receipt) VALUES(?,?,?,?)",
                (user["company_id"], user["id"], policy.version, json.dumps(body, allow_nan=False)),
            )

    def history(self, user, company=False):
        query = "SELECT id,created,policy_version,receipt FROM usage WHERE company_id=?"
        params = [user["company_id"]]
        if not company:
            query += " AND user_id=?"
            params.append(user["id"])
        with self.connection() as db:
            return [
                {
                    "id": r["id"],
                    "created": r["created"],
                    "policy_version": r["policy_version"],
                    **json.loads(r["receipt"]),
                }
                for r in db.execute(query + " ORDER BY id DESC", params)
            ]


class PrivateCache(Cache):
    def __init__(self, store, user):
        self.store, self.user = store, user

    def get(self, prompt, policy):
        with self.store.connection() as db:
            r = db.execute(
                "SELECT body FROM cache WHERE company_id=? AND user_id=? AND key=?",
                (self.user["company_id"], self.user["id"], self.key(prompt, policy)),
            ).fetchone()
        if r:
            hit = json.loads(r[0])
            if time.time() - hit["t"] < policy.cache_ttl_hours * 3600:
                return hit
        return None

    def put(self, prompt, policy, answer, config, execution):
        if execution not in ("LOCAL", "LIVE"):
            return
        body = json.dumps({"t": time.time(), "answer": answer, "config": config, "execution": execution})
        with self.store.connection() as db:
            db.execute(
                "INSERT OR REPLACE INTO cache VALUES(?,?,?,?)",
                (self.user["company_id"], self.user["id"], self.key(prompt, policy), body),
            )
