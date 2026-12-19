"""
orders = [
    {
        "order_id": 1,
        "user_id": 101,
        "market_id": 500,
        "stake": 50,
        "status": "matched"
    },
    {
        "order_id": 2,
        "user_id": 102,
        "market_id": 501,
        "stake": 30,
        "status": "pending"
    },
    {
        "order_id": 3,
        "user_id": 101,
        "market_id": 500,
        "stake": 100,
        "status": "matched"
    },
    {
        "order_id": 4,
        "user_id": 101,
        "market_id": 502,
        "stake": 75,
        "status": "cancelled"
    },
    {
        "order_id": 5,
        "user_id": 101,
        "market_id": 501,
        "stake": 25,
        "status": "pending"
    }
]


response = market_data = {
        500: {"name": "Arsenal vs Chelsea"},
        501: {"name": "Liverpool vs City"},
        502: {"name": "Tottenham vs Newcastle"}
    }


and status should be "matched" or "pending" if exists in condition
call fetch_market -> fetch_market() returns the market with the id
calculate the total stake -> prob. map with user_id
return a new collection
it should return orders with user_id -> filter -> list comprehension
"""

VALID_STATUS = {"matched", "pending"}


def fetch_market(market_id):
    """Simulates an external REST API call."""
    market_data = {
        500: {"name": "Arsenal vs Chelsea"},
        501: {"name": "Liverpool vs City"},
        502: {"name": "Tottenham vs Newcastle"}
    }

    return market_data.get(market_id)


def parse_order(order, user_id):
    if not isinstance(order, dict):
        return None

    try:
        data_user_id = order["user_id"]
        market_id = order["market_id"]
        stake = order["stake"]
        status = order["status"]
    except KeyError:
        return None

    if data_user_id != user_id or status not in VALID_STATUS:
        return None

    if (
        not isinstance(stake, (int, float))
        or isinstance(stake, bool)
        or stake <= 0
    ):
        return None

    return order


def get_user_orders(orders, user_id):
    market_cache = {}
    enriched_orders = []
    total_stake = 0

    for order in orders:
        parsed = parse_order(order, user_id)

        if parsed is None:
            continue

        market_id = parsed["market_id"]

        # Fetch each unique market only once.
        if market_id not in market_cache:
            market_cache[market_id] = fetch_market(market_id)

        market = market_cache[market_id]

        # Skip orders whose market information is unavailable.
        if market is None:
            continue

        # Create a copy to avoid modifying the original order.
        enriched_order = parsed.copy()
        enriched_order["market_name"] = market["name"]

        enriched_orders.append(enriched_order)
        total_stake += parsed["stake"]

    return {
        "orders": enriched_orders,
        "total_stake": total_stake
    }
