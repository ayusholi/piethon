from decimal import Decimal, InvalidOperation
from collections import defaultdict
import heapq

import requests

BASE_URL = "https://api.smarkets-mock.com/api/bets"
VALID_SIDES = {"back", "lay"}
CENTS = Decimal("0.01")


def fetch_page(market_id, page):
    resp = requests.get(BASE_URL, params={"market_id": market_id, "page": page}, timeout=5)
    resp.raise_for_status()
    return resp.json()

def iter_bets(market_id):

    # Create default page and total_pages as 1 and change total_pages as soon as you get the response from the first api call
    page, total_pages = 1, 1
    while page <= total_pages:
        body = fetch_page(market_id, page)
        total_pages = body.get("total_pages", 0)
        yield from body.get("data", [])
        page += 1

def parse_bet(bet):
    if bet.get("status") != "matched":
        return None

    try:
        user_id = bet["user_id"]
        side = bet["side"]
        stake = bet["stake"]
        odds = bet["odds"]
    except (KeyError, TypeError, InvalidOperation):
        return None
    
    if not user_id or side not in VALID_SIDES:
        return None
    if not(stake.is_finite() and odds.is_finite()) or stake <= 0 or odds <= 1:
        return None

    return user_id, side, stake, odds

def exposure(side, stake, odds):
    return stake if side == "back" else stake * (odds - 1)

def top_exposed_users(market_id: str, k:int) -> list:
    if k < 0:
        return []

    # Create a default dictionary for totals
    totals = defaultdict(Decimal)
    for bet in iter_bets(market_id):
        parsed = parse_bet(bet)
        if parsed is None:
            continue

        user_id, side, stake, odds = parsed
        totals[user_id] += exposure(side, stake, odds)
    
    top = heapq.nsmallest(k, totals.items(), key=lambda kv: (-kv[1], kv[0]))
    return [(user_id, total.quantize(CENTS)) for user_id, total in top]

    
