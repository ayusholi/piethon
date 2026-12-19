import heapq
# How to sort
totals = {};
sorted_totals = sorted(
        totals.items(),
        key=lambda item: (-item[1], item[0])
)
events = markets = [
    {"id": 1, "event_id": 10},
    {"id": 2, "event_id": 10},
    {"id": 3, "event_id": 20},
    {"id": 4, "event_id": 20}
]
# how to filter
event_with_id_filter = [event for event in events if event["id"] == 100]

k = 2
top = heapq.nsmallest(k, totals.items(), key=lambda kv: (-kv[1], kv[0]))