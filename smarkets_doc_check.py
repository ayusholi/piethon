#!/usr/bin/env python3
"""
Follow-up read-only checks for the Smarkets Trading API.

1. Does a session token still work after DELETE /v3/sessions/ (logout)?
   Tests the token header on its own, with no cookies, at several delays.
2. Retries the events and quotes checks while logged in (the first run
   got a Cloudflare 403 on those without a session).

Logs in once. Never touches orders. Prints only status codes, never the
token or account data.

Usage (same environment variables as before):
    python smarkets_followup_check.py
"""
import os
import time

import requests

BASE = "https://api.smarkets.com"
user, pw = os.environ["SMARKETS_USERNAME"], os.environ["SMARKETS_PASSWORD"]


def get(path, headers=None, cookies=None, params=None):
    time.sleep(1.5)
    # A fresh request each time, so nothing carries over except what we pass in.
    return requests.get(BASE + path, headers=headers or {}, cookies=cookies or {},
                        params=params, timeout=20)


# Log in once.
login = requests.post(BASE + "/v3/sessions/", json={"username": user, "password": pw}, timeout=20)
print(f"login: {login.status_code}")
login.raise_for_status()
token = login.json()["token"]
auth = {"Authorization": f"Session-Token {token}", "Accept": "application/json"}
login_cookies = login.cookies.get_dict()
print(f"cookies set at login: {sorted(login_cookies) or 'none'}")

# ---- events and quotes while logged in
r = get("/v3/events/", auth, params={"limit": 1001})
n = len(r.json().get("events", [])) if r.ok else "-"
print(f"events limit=1001 (logged in): {r.status_code}, events returned: {n}"
      + ("" if r.ok else f", body starts: {r.text[:80]!r}"))

r = get("/v3/events/", auth, params={"state": "upcoming", "limit": 5})
market_id = None
if r.ok and r.json().get("events"):
    event_id = r.json()["events"][0]["id"]
    m = get(f"/v3/events/{event_id}/markets/", auth)
    if m.ok and m.json().get("markets"):
        market_id = m.json()["markets"][0]["id"]
if market_id:
    print(f"quotes WITH token: {get(f'/v3/markets/{market_id}/quotes/', auth).status_code}")
    plain = {"Accept": "application/json"}
    print(f"quotes WITHOUT token: {get(f'/v3/markets/{market_id}/quotes/', plain).status_code}")
else:
    print("could not find a market for the quotes check")

# ---- logout, then see whether the same token still works
print(f"activity before logout (header only): {get('/v3/accounts/activity/', auth, params={'limit': 1}).status_code}")

out = requests.delete(BASE + "/v3/sessions/", headers=auth, timeout=20)
print(f"logout: {out.status_code} {out.text[:60]}")

start = time.time()
for wait in (0, 10, 60, 300):
    time.sleep(max(0, start + wait - time.time()))
    h = get("/v3/accounts/activity/", auth, params={"limit": 1}).status_code
    c = get("/v3/accounts/activity/", {"Accept": "application/json"},
            cookies=login_cookies, params={"limit": 1}).status_code if login_cookies else "-"
    print(f"~{wait:>3}s after logout -> token header only: {h} | login cookies only: {c}")

print("\n200 after logout = the old session still works. 401 = it was revoked.")