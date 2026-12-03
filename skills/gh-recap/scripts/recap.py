#!/usr/bin/env python3
"""gh recap: your GitHub year as a card, built on your machine.

Collects a year of contribution stats through the GitHub CLI (`gh`, using its
existing login) and writes a self-contained HTML card. Python standard library
only. Nothing is sent anywhere except GitHub's own API, through gh.

    python3 recap.py [--year 2026] [--private] [--lang en|tr] [--out FILE] [--json] [--no-open]

Public repositories only by default. With --private, private repositories are
counted too, as numbers only: their names and owners are never written out.
"""
import argparse
import base64
import json
import mimetypes
import os
import pathlib
import re
import subprocess
import sys
import urllib.request
import webbrowser
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"


def log(msg, end="\n"):
    print(msg, end=end, file=sys.stderr, flush=True)


# ---------- GitHub GraphQL through gh (it already holds the user's auth) ----------

def gql(query, **vars):
    args = ["gh", "api", "graphql", "-f", "query=" + query]
    for k, v in vars.items():
        if v:
            args += ["-f", f"{k}={v}"]
    p = subprocess.run(args, capture_output=True, text=True)
    try:
        data = json.loads(p.stdout).get("data")
    except ValueError:
        data = None
    if not data:
        raise RuntimeError(f"gh api graphql failed: {p.stderr.strip() or 'empty response'}")
    return data


VIEWER_Q = """query($from:DateTime!,$to:DateTime!){viewer{id login name avatarUrl
  contributionsCollection(from:$from,to:$to){restrictedContributionsCount
    totalPullRequestContributions totalIssueContributions totalPullRequestReviewContributions
    contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""

REPOS_Q = """query($c:String){viewer{repositories(first:100,after:$c,affiliations:[OWNER,COLLABORATOR,ORGANIZATION_MEMBER]){
  pageInfo{hasNextPage endCursor}
  nodes{nameWithOwner isPrivate stargazerCount pushedAt owner{login}
    languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""

HISTORY_Q = """query($o:String!,$n:String!,$since:GitTimestamp!,$until:GitTimestamp!,$id:ID!,$c:String){
  repository(owner:$o,name:$n){defaultBranchRef{target{... on Commit{
    history(first:100,after:$c,since:$since,until:$until,author:{id:$id}){
      pageInfo{hasNextPage endCursor} nodes{committedDate additions deletions}}}}}}}"""


def fetch_repos():
    out, cur = [], ""
    while True:
        r = gql(REPOS_Q, c=cur)["viewer"]["repositories"]
        out += r["nodes"]
        if not r["pageInfo"]["hasNextPage"]:
            return out
        cur = r["pageInfo"]["endCursor"]


def fetch_history(repo, uid, since, until):
    owner, name = repo["nameWithOwner"].split("/", 1)
    commits, cur = [], ""
    while True:
        try:
            r = gql(HISTORY_Q, o=owner, n=name, since=since, until=until, id=uid, c=cur)
            h = r["repository"]["defaultBranchRef"]["target"]["history"]
        except (RuntimeError, KeyError, TypeError):
            return commits  # empty repo, no access to history, etc.
        commits += h["nodes"]
        if not h["pageInfo"]["hasNextPage"]:
            return commits
        cur = h["pageInfo"]["endCursor"]


def local(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone()


# ---------- stats (the shape the card renders) ----------

def pct(a, b):
    return int(round(a / b * 100)) if b else 0


def argmax(xs):
    return max(range(len(xs)), key=lambda i: (xs[i], -i))


def compute(year, me, repos, public_only):
    cc = me["contributionsCollection"]
    restricted = cc["restrictedContributionsCount"]
    today = date.today().isoformat()
    s = dict(v=1, year=year, asof=today, login=me["login"], name=me["name"] or me["login"], avatar="",
             total=0, commits=0, private_commits=0, private_pct=0,
             prs=cc["totalPullRequestContributions"], issues=cc["totalIssueContributions"],
             reviews=cc["totalPullRequestReviewContributions"], repos=0, private_repos=0,
             best_streak=0, cur_streak=0, best_month=0, best_weekday=0, best_day={"date": "", "n": 0},
             active_days=0, peak_hour=0, night_pct=0, hours=[0] * 24, adds=0, dels=0, stars=0,
             langs=[], top_repos=[], months=[0] * 12, cal=[])
    if public_only:
        s["pub"] = True

    active, hidden = [], []
    for r in repos:
        if r.get("commits"):
            (hidden if public_only and r["isPrivate"] else active).append(r)
        if r["owner"]["login"] == me["login"]:
            s["stars"] += r["stargazerCount"]

    # If the profile hides private contributions, the calendar leaves them out
    # (restricted == 0): add walked private commits back. Public only, it is the
    # other way round: when the calendar holds private work, take it out.
    extra = defaultdict(int)
    if public_only and restricted > 0:
        for r in hidden:
            for c in r["commits"]:
                extra[local(c["committedDate"]).date().isoformat()] -= 1
    if not public_only and restricted == 0:
        for r in active:
            if r["isPrivate"]:
                for c in r["commits"]:
                    extra[local(c["committedDate"]).date().isoformat()] += 1

    days = []
    for w in cc["contributionCalendar"]["weeks"]:
        row = []
        for d in w["contributionDays"]:
            n = max(0, d["contributionCount"] + extra[d["date"]])
            row.append(n)
            if d["date"] <= today:
                days.append((d["date"], n, d["weekday"]))
        s["cal"].append(row)

    wd, run = [0] * 7, 0
    for dt, n, w in days:
        s["total"] += n
        if n > 0:
            run += 1
            s["active_days"] += 1
        else:
            run = 0
        s["best_streak"] = max(s["best_streak"], run)
        s["months"][int(dt[5:7]) - 1] += n
        wd[w] += n
        if n > s["best_day"]["n"]:
            s["best_day"] = {"date": dt, "n": n}
    for dt, n, _ in reversed(days):
        if n > 0:
            s["cur_streak"] += 1
        elif dt != today:
            break
    s["best_month"], s["best_weekday"] = argmax(s["months"]), argmax(wd)
    if restricted > 0 and not public_only:
        s["private_pct"] = pct(restricted, s["total"])

    night = 0
    lang_w, colors = defaultdict(float), {}
    for r in active:
        n = len(r["commits"])
        s["commits"] += n
        s["repos"] += 1
        if r["isPrivate"]:
            s["private_repos"] += 1
            s["private_commits"] += n
        for c in r["commits"]:
            h = local(c["committedDate"]).hour
            s["hours"][h] += 1
            night += h >= 22 or h < 5
            s["adds"] += c["additions"] or 0
            s["dels"] += c["deletions"] or 0
        edges = r["languages"]["edges"]
        tot = sum(e["size"] for e in edges)
        for e in edges:
            lang_w[e["node"]["name"]] += n * e["size"] / tot
            colors[e["node"]["name"]] = e["node"]["color"]
    if restricted == 0 and s["total"] > 0 and not public_only:
        s["private_pct"] = pct(s["private_commits"], s["total"])
    s["peak_hour"] = argmax(s["hours"])
    s["night_pct"] = pct(night, s["commits"])

    ls = sorted(lang_w.items(), key=lambda kv: -kv[1])
    ltot, total_pct = sum(lang_w.values()), 0
    for k, v in ls[:4]:
        p = int(round(v / ltot * 100))
        if p == 0:
            break
        s["langs"].append({"name": k, "pct": p, "color": colors.get(k) or "#888888"})
        total_pct += p
    if len(ls) > len(s["langs"]) and total_pct < 100 and s["langs"]:
        s["langs"].append({"name": "Other", "pct": 100 - total_pct, "color": "#888888"})

    active.sort(key=lambda r: -len(r["commits"]))
    for r in active[:5]:
        # private repositories are counted, but their name and owner never leave the machine
        priv = r["isPrivate"]
        s["top_repos"].append({"name": "" if priv else r["nameWithOwner"].split("/", 1)[1],
                               "owner": "" if priv else r["owner"]["login"],
                               "private": priv, "commits": len(r["commits"])})
    return s


# ---------- the card: one HTML file, no network needed to open it ----------

def data_url(raw, mime):
    return f"data:{mime};base64,{base64.b64encode(raw).decode()}"


def avatar_data_url(url):
    if not re.match(r"^https://avatars\.githubusercontent\.com/", url or ""):
        return ""
    try:
        sep = "&" if "?" in url else "?"
        with urllib.request.urlopen(url + sep + "s=240", timeout=10) as r:
            mime = r.headers.get_content_type()
            if mime not in ("image/png", "image/jpeg", "image/gif", "image/webp"):
                return ""
            return data_url(r.read(), mime)
    except Exception:
        return ""


STYLES = ["terminal", "press", "newyear"]
ACCENTS = ["orange", "lime", "sky", "violet", "rose"]


def render(stats, lang, style="terminal", accent="orange"):
    vendor = ASSETS / "vendor"
    fonts = (vendor / "fonts.css").read_text()
    fonts = re.sub(r"url\((fonts/[\w.-]+\.woff2)\)",
                   lambda m: f"url({data_url((vendor / m.group(1)).read_bytes(), 'font/woff2')})", fonts)
    page = (ASSETS / "card.html").read_text()
    blob = json.dumps(stats, ensure_ascii=False).replace("<", "\\u003c")
    for k, v in (("/*FONTS*/", fonts), ("/*HTML_TO_IMAGE*/", (vendor / "html-to-image.js").read_text()),
                 ("/*STATS*/", blob), ('/*LANG*/"en"', json.dumps(lang)),
                 ('/*STYLE*/"terminal"', json.dumps(style)), ('/*ACC*/"orange"', json.dumps(accent))):
        page = page.replace(k, v, 1)
    return page


def summary(s):
    where = "public repos" if s.get("pub") else f"repos ({s['private_repos']} private)"
    lines = [f"{s['total']} contributions · {s['commits']} commits in {s['repos']} {where}",
             f"best streak {s['best_streak']} days · {s['active_days']} active days · peak hour {s['peak_hour']:02d}:00",
             f"PRs {s['prs']} · reviews {s['reviews']} · issues {s['issues']} · +{s['adds']} / -{s['dels']} lines"]
    if s["langs"]:
        lines.append("languages: " + ", ".join(f"{l['name']} {l['pct']}%" for l in s["langs"]))
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Your GitHub year as a card, built locally with gh.")
    ap.add_argument("--year", type=int, default=date.today().year)
    ap.add_argument("--private", action="store_true",
                    help="also count private repositories (as numbers only, never names)")
    ap.add_argument("--lang", choices=["en", "tr"], default="en", help="card language (switchable in the page)")
    ap.add_argument("--style", choices=STYLES, default="terminal",
                    help="template the card opens with: terminal, press or newyear (all three are in the page)")
    ap.add_argument("--accent", choices=ACCENTS, default="orange", help="accent color (switchable in the page)")
    ap.add_argument("--out", help="where to write the card (default: ./gh-recap-YEAR.html)")
    ap.add_argument("--json", action="store_true", help="print the stats as JSON and write no card")
    ap.add_argument("--no-open", action="store_true", help="do not open the card in the browser")
    a = ap.parse_args()

    since, until = f"{a.year}-01-01T00:00:00Z", f"{a.year}-12-31T23:59:59Z"
    try:
        me = gql(VIEWER_Q, **{"from": since, "to": until})["viewer"]
    except (RuntimeError, FileNotFoundError) as e:
        log(f"could not reach GitHub through gh: {e}\ninstall the GitHub CLI and run `gh auth login`, then try again.")
        sys.exit(1)
    log(f"◆ recapping {a.year} for @{me['login']}")

    repos = fetch_repos()
    # without --private, private repositories are read only when their commits
    # have to be taken out of the calendar, and never counted
    public_only = not a.private
    need_private = a.private or me["contributionsCollection"]["restrictedContributionsCount"] > 0
    todo = [r for r in repos if (r["pushedAt"] or "") >= since and (not r["isPrivate"] or need_private)]

    done = 0

    def walk(r):
        nonlocal done
        r["commits"] = fetch_history(r, me["id"], since, until)
        done += 1
        log(f"\r  scanning repositories {done}/{len(todo)}", end="")

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(walk, todo))
    log("")

    s = compute(a.year, me, repos, public_only)
    if a.json:
        print(json.dumps(s, indent=1, ensure_ascii=False))
        return

    s["avatar"] = avatar_data_url(me["avatarUrl"])
    out = pathlib.Path(a.out or f"gh-recap-{a.year}.html").expanduser().resolve()
    out.write_text(render(s, a.lang, a.style, a.accent))
    print(summary(s))
    print(f"card: {out}")
    if public_only:
        log("public repositories only. Add --private to count private ones too (as numbers only, never names).")
    else:
        log("private repositories are in as numbers only: their names are not in the card.")
    if not a.no_open:
        webbrowser.open(out.as_uri())


if __name__ == "__main__":
    main()
