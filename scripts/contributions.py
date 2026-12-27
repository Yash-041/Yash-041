"""Daily contribution counts from the GitHub API, with the last saved numbers as a fallback."""
import json
import os
import urllib.request

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  weeks { contributionDays { date contributionCount } } } } } }"""


def load(login, cache):
    """Daily counts as [[date, count], ...]. Falls back to the last saved numbers."""
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        try:
            body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
            req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
                "Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-readme"})
            with urllib.request.urlopen(req, timeout=60) as res:
                data = json.load(res)
            weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
            days = [[d["date"], d["contributionCount"]] for w in weeks for d in w["contributionDays"]]
            cache.write_text(json.dumps(days, separators=(",", ":")) + "\n", newline="\n")
            return days
        except (OSError, KeyError, TypeError, ValueError) as error:
            print("Could not refresh contributions, using saved numbers:", error)
    return json.loads(cache.read_text())


def streaks(days):
    """(current, best). Today does not break a streak until it is over."""
    best = run = 0
    for _, count in days:
        run = run + 1 if count else 0
        best = max(best, run)
    current = 0
    for _, count in reversed(days[:-1] if days and not days[-1][1] else days):
        if not count:
            break
        current += 1
    return current, best
