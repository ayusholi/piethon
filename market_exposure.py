""" 
- we have an API and we have a response example
- function top_exposed_users - arg: market_id (str), k: int) -> returns a list
 -MO: return the k with highest exposure on the market_id

 back bet
 if you back Liverpool by $100 at odds of 4.
when liverpool wins, I get $300 as profit plus 1 as $400
if liverpool loses I lose $100

lay bet
if Liverpool loses, you keep the $100 at odds 2.00


if k is bigger than number of users -> return all

call the smarkets-mock api
GET https://api.smarkets-mock.com/api/bets?market_id=<id>&page=<n>


{
  "page": 1,
  "per_page": 3,
  "total": 7,
  "total_pages": 3,
  "data": [
    {"bet_id": "b1", "user_id": "u1", "market_id": "m42", "side": "back",
     "stake": "10.00", "odds": "2.50", "status": "matched"},
    {"bet_id": "b2", "user_id": "u2", "market_id": "m42", "side": "lay",
     "stake": "20.00", "odds": "3.00", "status": "matched"},
    {"bet_id": "b3", "user_id": "u1", "market_id": "m42", "side": "back",
     "stake": "5.00", "odds": "4.00", "status": "cancelled"}
  ]
}

Add the processing: for each bet, skip it if it's not matched or it's invalid, work out the exposure with Decimal, and add it to a defaultdict(Decimal) keyed by user_id.
Rank and return the top k, ordered by highest exposure, with ties broken by user_id.

BASE_URL = "https://api.smarkets-mock.com/api/bets"

backers winnings  = 10 X (3 - 1) = 20 


"""
from collections import defaultdict

import requests
BASE_URL = "https://api.smarkets-mock.com/api/bets"

from decimal import Decimal, InvalidOperation

def parse_bet(bet):
    """Return (user_id, side, stake, odds), or None if the bet should be skipped."""
    if bet["status"] != "matched":
        return None
    try:
        stake = Decimal(bet["stake"])
        odds = Decimal(bet["odds"])
        user_id = bet["user_id"]
        side = bet["side"]
    except (KeyError, InvalidOperation):   # missing field, or "abc" instead of a number
        return None
    # ... your checks: stake > 0, odds > 1, side is back or lay
    if not isinstance(stake, int) and stake <= 0:
        return None

    if not isinstance(odds, int) and odds < 1:
        return None

    if side != "back" or side != "lay":
        return None
    
    return user_id, side, stake, odds


def top_exposed_users(market_id: str, k: int) -> list:
    try:
        # Call the API for the first time
        # Put timeout
        resp = requests.get(BASE_URL, params={"market_id": market_id, "page": 1}, timeout=5)
        resp.raise_for_status()
        body = resp.json()

        # Get total Pages
        total_pages = int(body["total_pages"])
        # Create a new list for storing all the data
        market_data = []
        market_data.extend(body["data"])

        # Loop through the rest of the pages to get the data after the first page has been called (loop -> Second - (n))
        for i in range(2, total_pages + 1):
            next_response = requests.get(BASE_URL, params={"market_id": market_id, "page": i}, timeout=5)
            next_response.raise_for_status()
            next_response_body = next_response.json()
            market_data.extend(next_response_body["data"])

        # all users with higest exposure
        totals = defaultdict(Decimal)

        for bet in market_data:
            parsed = parse_bet(bet)
            if parsed is None:
                continue
            user_id, side, stake, odds = parsed
            # check the exposure with the side if side is back exposure is stake and if side is lay exposure is stake * (oods - 1)
            exposure = stake if side == "back" else stake * (odds - 1)
            totals[user_id] += exposure
    
            


    except TimeoutError:
        # If there was a logger I would keep it in a logger like this Logger.error(f"Timeout error on API {BASE_URL}") better would be moving the whole url and using that instead of BASE_URL
        print("Timeout Error on API")

    

    


    

    