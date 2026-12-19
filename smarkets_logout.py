#!/usr/bin/env python3
"""
Does a Smarkets session token keep working after logout?

Logs in once, checks the token works, logs out, then tries the token
(header only, no cookies) every 20 seconds for about 10 minutes.
Read-only: only GET /v3/accounts/activity/?limit=1. Never prints the token
or account data.

Usage (same environment variables as before):
    python smarkets_logout_poll.py
Writes logout_poll.csv alongside the terminal output.
"""
import csv
import os
import time
from datetime import datetime, timezone

import requests

BASE = "https://api.smarkets.com"
INTERVAL, DURATION = 20, 600
user, pw = os.environ["SMARKETS_USERNAME"], os.environ["SMARKETS_PASSWORD"]

login = requests.post(BASE + "/v3/sessions/", json={"username": user, "password": pw}, timeout=20)
print(f"login: {login.status_code}")
login.raise_for_status()
auth = {"Authorization": f"Session-Token {login.json()['token']}", "Accept": "application/json"}


def probe():
    r = requests.get(BASE + "/v3/accounts/activity/", headers=auth, params={"limit": 1}, timeout=20)
    # Headers that might show which server answered; none contain account data.
    ids = {k: v for k, v in r.headers.items()
           if k.lower() in ("cf-ray", "server", "x-request-id", "x-amzn-trace-id", "via")}
    error = ""
    if not r.ok:
        try:
            error = r.json().get("error_type", "")
        except ValueError:
            error = r.text[:40]
    return r.status_code, error, ids


print(f"before logout: {probe()[0]}")
time.sleep(2)
out = requests.delete(BASE + "/v3/sessions/", headers=auth, timeout=20)
print(f"logout: {out.status_code} {out.text[:60]}")
t0 = time.time()

rows = []
while time.time() - t0 <= DURATION:
    status, error, ids = probe()
    elapsed = round(time.time() - t0)
    now = datetime.now(timezone.utc).strftime("%H:%M:%S")
    flag = "  <-- still works" if status == 200 else ""
    print(f"{now} +{elapsed:>3}s  {status} {error}{flag}")
    rows.append({"utc_time": now, "seconds_after_logout": elapsed, "status": status,
                 "error_type": error, **ids})
    time.sleep(INTERVAL)

with open("logout_poll.csv", "w", newline="") as f:
    fields = sorted({k for row in rows for k in row}, key=lambda k: (k not in ("utc_time", "seconds_after_logout", "status", "error_type"), k))
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)

ok = sum(r["status"] == 200 for r in rows)
print(f"\n{ok} of {len(rows)} checks after logout returned 200. Saved logout_poll.csv")