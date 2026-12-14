#!/usr/bin/env python3
"""Refresh the stats cards and the recent activity list. Standard library only.

Needs GITHUB_TOKEN. GITHUB_REPOSITORY_OWNER (set by Actions) picks the user.
"""
import json
import os
import re
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
README = ROOT / "README.md"
MAX_ITEMS = 5

THEMES = {
    "dark": dict(bg="#0D1117", edge="#30363D", text="#F0F6FC", muted="#8B949E", accent="#818CF8"),
    "light": dict(bg="#FFFFFF", edge="#D0D7DE", text="#1F2328", muted="#59636E", accent="#4F46E5"),
}

QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      contributionCalendar { totalContributions }
      totalPullRequestContributions
      totalIssueContributions
    }
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER,
                 isFork: false, privacy: PUBLIC) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def api(url: str, token: str, body: dict | None = None):
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode() if body else None,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "profile-readme",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def fetch_stats(login: str, token: str):
    cursor, stars, languages, user = None, 0, {}, None
    while True:
        result = api("https://api.github.com/graphql", token,
                     {"query": QUERY, "variables": {"login": login, "cursor": cursor}})
        if result.get("errors"):
            raise SystemExit(f"GraphQL error: {result['errors']}")
        user = result["data"]["user"]
        repos = user["repositories"]
        for repo in repos["nodes"]:
            stars += repo["stargazerCount"]
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                size, color = languages.get(name, (0, edge["node"]["color"]))
                languages[name] = (size + edge["size"], color)
        if not repos["pageInfo"]["hasNextPage"]:
            break
        cursor = repos["pageInfo"]["endCursor"]

    contributions = user["contributionsCollection"]
    stats = [
        ("Contributions (past year)", contributions["contributionCalendar"]["totalContributions"]),
        ("Pull requests (past year)", contributions["totalPullRequestContributions"]),
        ("Issues (past year)", contributions["totalIssueContributions"]),
        ("Public repositories", user["repositories"]["totalCount"]),
        ("Stars earned", stars),
        ("Followers", user["followers"]["totalCount"]),
    ]
    return stats, languages


def card(title: str, body: str, t: dict) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 240" role="img" '
        f'aria-label="{escape(title)}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif">'
        f'<rect x="1" y="1" width="478" height="238" rx="14" fill="{t["bg"]}" stroke="{t["edge"]}"/>'
        f'<text x="28" y="42" font-size="19" font-weight="700" fill="{t["accent"]}">{escape(title)}</text>'
        f"{body}</svg>\n"
    )


def stats_body(stats, t: dict) -> str:
    rows = []
    for i, (label, value) in enumerate(stats):
        y = 78 + i * 28
        rows.append(
            f'<text x="28" y="{y}" font-size="15" fill="{t["muted"]}">{label}</text>'
            f'<text x="452" y="{y}" font-size="15" font-weight="700" text-anchor="end" '
            f'fill="{t["text"]}">{value:,}</text>'
        )
    return "".join(rows)


def languages_body(languages: dict, t: dict) -> str:
    top = sorted(languages.items(), key=lambda item: item[1][0], reverse=True)
    if len(top) > 6:  # group the tail so percentages stay shares of all code
        top = top[:5] + [("Other", (sum(size for _, (size, _) in top[5:]), "#8B949E"))]
    total = sum(size for _, (size, _) in top)
    if not total:
        return f'<text x="28" y="90" font-size="15" fill="{t["muted"]}">No public code yet</text>'
    parts = ['<clipPath id="bar"><rect x="28" y="62" width="424" height="12" rx="6"/></clipPath><g clip-path="url(#bar)">']
    x = 28.0
    for _, (size, color) in top:
        width = 424 * size / total
        parts.append(f'<rect x="{x:.2f}" y="62" width="{width:.2f}" height="12" fill="{color or "#8B949E"}"/>')
        x += width
    parts.append("</g>")
    for i, (name, (size, color)) in enumerate(top):
        cx, y = 28 + (i % 2) * 220, 112 + (i // 2) * 38
        parts.append(
            f'<circle cx="{cx + 6}" cy="{y - 5}" r="6" fill="{color or "#8B949E"}"/>'
            f'<text x="{cx + 20}" y="{y}" font-size="15" fill="{t["text"]}">{escape(name)} '
            f'<tspan fill="{t["muted"]}">{100 * size / total:.1f}%</tspan></text>'
        )
    return "".join(parts)


def write_cards(stats, languages) -> None:
    ASSETS.mkdir(exist_ok=True)
    for theme, t in THEMES.items():
        (ASSETS / f"stats-{theme}.svg").write_text(
            card("GitHub activity", stats_body(stats, t), t), encoding="utf-8")
        (ASSETS / f"languages-{theme}.svg").write_text(
            card("Most used languages", languages_body(languages, t), t), encoding="utf-8")


def describe(event: dict) -> str | None:
    """Turn one public event into a Markdown line, or None to skip it."""
    repo = event["repo"]["name"]
    link = f"[{repo}](https://github.com/{repo})"
    kind, payload = event["type"], event.get("payload", {})
    if kind == "PushEvent":
        return f"🔨 Pushed to {link}"
    if kind == "PullRequestEvent":
        pr = payload.get("pull_request", {})
        number = payload.get("number") or pr.get("number")
        action = payload.get("action")
        if action == "closed" and pr.get("merged"):
            action = "merged"
        verb = {"opened": "🔀 Opened", "merged": "🎉 Merged"}.get(action)
        if verb:
            return f"{verb} [PR #{number}](https://github.com/{repo}/pull/{number}) in {link}"
    if kind == "IssuesEvent" and payload.get("action") == "opened":
        number = payload["issue"]["number"]
        return f"🐛 Opened [issue #{number}](https://github.com/{repo}/issues/{number}) in {link}"
    if kind == "ReleaseEvent":
        return f"🚀 Published a release in {link}"
    if kind == "CreateEvent" and payload.get("ref_type") == "repository":
        return f"✨ Created {link}"
    return None


def activity_lines(events: list, login: str) -> list[str]:
    lines, seen = [], set()
    for event in events:
        if event["repo"]["name"].lower() == f"{login}/{login}".lower():
            continue  # skip this profile repo
        text = describe(event)
        if text and text not in seen:
            seen.add(text)
            lines.append(f"- {text} <sub>{event['created_at'][:10]}</sub>")
        if len(lines) == MAX_ITEMS:
            break
    return lines


def update_readme(lines: list[str]) -> None:
    content = README.read_text(encoding="utf-8")
    block = "\n".join(lines) or "_No recent public activity._"
    pattern = r"(<!--START_SECTION:activity-->\n).*?(\n<!--END_SECTION:activity-->)"
    updated, count = re.subn(pattern, lambda m: m[1] + block + m[2], content, flags=re.S)
    if not count:
        raise SystemExit("Activity markers are missing from README.md")
    README.write_text(updated, encoding="utf-8")


def main() -> None:
    token = os.environ["GITHUB_TOKEN"]
    login = os.environ["GITHUB_REPOSITORY_OWNER"]
    write_cards(*fetch_stats(login, token))
    events = api(f"https://api.github.com/users/{login}/events/public?per_page=100", token)
    update_readme(activity_lines(events, login))


if __name__ == "__main__":
    main()
