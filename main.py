import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

def make_session():
    s = requests.Session() # reuses TCP connections: faster over many pages 
    retries = Retry(
        total = 3,
        backoff_factor = 0.5, # wait roughly 0.5s, 1s, 2s between tries
        status_forcelist = [429, 500, 502, 503, 504],
        allowed_methods={"GET"}
    )
    s.mount("https://", HTTPAdapter(max_retries=retries))
    return s


class ApiClient:

    def __init__(self, base_url, session=None, timeout=(3, 10)):
        self.base_url = base_url
        self.session = session or make_session()
        self.timeout = timeout


    def get(self, path, **params):
        resp = self.session.get(f"{self.base_url}{path}", params=params, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    def iter_all(self, path, **params):
        page, total_pages = 1, 1
        while page <= total_pages:
            body = self.get(path, page=page, **params)
            total_pages = body.get("total_pages", 0)
            yield from body.get("data", [])
            page +=1

    
api = ApiClient("https://jsonmock.hackerrank.com/api")
draws = api.iter_all("/football_matches", year=2011)


def draws_simple(year):
    return sum(1 for m in api.iter_all("/football_matches", year=year)
                if m["team1goals"] == m["team2goals"])
    # simplify the function


def draws_fast(year, max_goals = 10):
    # use a single API call to get the total number of draws for a given year
    # by iterating over all possible goal combinations up to max_goals
    # total_draws = 0
    # for goals in range(max_goals + 1):
    #     total_draws += len(list(api.iter_all("/football_matches", year=year, team1goals=goals, team2goals=goals)))
    # return total_draws

    return sum(
        api.get("/football_matches", year=year, team1goals=g, team2goals=g, page=1)["total"] for g in range(max_goals + 1)
        )


def winner_goals(competition, year):
    comps = api.get("/football_competitions", name=competition, year=year)
    if not comps["data"]:
        return 0
    winner = comps[0]["winner"]