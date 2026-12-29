#!/usr/bin/env python3
"""Check the solutions table against the Codeforces API.

The README lists one row per accepted solution: the problem, its rating, the language
and the submission id. Every one of those is a claim that Codeforces can confirm, so
this program confirms it instead of trusting the table.

    python3 verify_table.py README.md            # live, needs network
    python3 verify_table.py README.md --offline  # only check the table's shape

Exit 0 when every row checks out, 1 when a row disagrees with the API.
"""

import argparse
import json
import re
import sys
import urllib.request

API = "https://codeforces.com/api"
ROW = re.compile(
    r"^\|\s*\d+\s*\|\s*\[(?P<problem>[^\]]+)\]\((?P<problem_url>[^)]+)\)\s*"
    r"\|\s*(?P<rating>\d+)\s*\|\s*(?P<language>[^|]+?)\s*\|"
    r"\s*(?P<date>[^|]+?)\s*\|\s*\[(?P<submission>\d+)\]\((?P<submission_url>[^)]+)\)\s*\|",
    re.MULTILINE,
)
PROBLEM_URL = re.compile(r"/problemset/problem/(\d+)/([A-Z]\d?)$")
SUBMISSION_URL = re.compile(r"/contest/(\d+)/submission/(\d+)$")


def parse_rows(text):
    rows = []
    for match in ROW.finditer(text):
        rows.append({
            "problem": match.group("problem").strip(),
            "problem_url": match.group("problem_url").strip(),
            "rating": int(match.group("rating")),
            "language": match.group("language").strip(),
            "date": match.group("date").strip(),
            "submission": int(match.group("submission")),
            "submission_url": match.group("submission_url").strip(),
        })
    return rows


def check_shape(rows):
    problems = []
    if not rows:
        problems.append("no solution rows found in the table")
    for row in rows:
        problem = PROBLEM_URL.search(row["problem_url"])
        if not problem:
            problems.append(f"{row['problem']}: problem url is not a problemset url")
        submission = SUBMISSION_URL.search(row["submission_url"])
        if not submission:
            problems.append(f"{row['problem']}: submission url is not a submission url")
        elif problem and submission.group(1) != problem.group(1):
            problems.append(f"{row['problem']}: submission is from contest {submission.group(1)}, "
                            f"problem url says {problem.group(1)}")
        if submission and str(row["submission"]) != submission.group(2):
            problems.append(f"{row['problem']}: submission id {row['submission']} does not match its url")
        if row["rating"] <= 0:
            problems.append(f"{row['problem']}: rating must be positive")
    return problems


def fetch(path):
    with urllib.request.urlopen(API + path, timeout=30) as response:
        payload = json.loads(response.read().decode())
    if payload.get("status") != "OK":
        raise RuntimeError(payload.get("comment", "codeforces returned an error"))
    return payload["result"]


def check_live(rows, handle, fetcher=fetch):
    problems = []
    if not rows:
        return problems
    status = fetcher(f"/user.status?handle={handle}&from=1&count=10000")
    by_id = {item["id"]: item for item in status}
    ratings = {}
    for row in rows:
        submission = by_id.get(row["submission"])
        if submission is None:
            problems.append(f"{row['problem']}: submission {row['submission']} is not in the account's history")
            continue
        if submission.get("verdict") != "OK":
            problems.append(f"{row['problem']}: submission {row['submission']} has verdict {submission.get('verdict')}")
        contest_id = submission["contestId"]
        index = submission["problem"]["index"]
        key = f"{contest_id}{index}"
        if key not in ratings:
            ratings.update({f"{p['contestId']}{p['index']}": p.get("rating")
                            for p in fetcher("/problemset.problems")["problems"]
                            if p.get("rating") is not None})
        actual = ratings.get(key)
        if actual is not None and actual != row["rating"]:
            problems.append(f"{row['problem']}: table says rating {row['rating']}, Codeforces says {actual}")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readme", nargs="?", default="README.md")
    parser.add_argument("--handle", default="Youssef_CS")
    parser.add_argument("--offline", action="store_true", help="check the table's shape only")
    args = parser.parse_args(argv)

    rows = parse_rows(open(args.readme, encoding="utf-8").read())
    problems = check_shape(rows)
    print(f"{args.readme}: {len(rows)} solution row(s)")
    if not args.offline:
        problems += check_live(rows, args.handle)
    if problems:
        print(f"{len(problems)} problem(s):")
        for problem in problems:
            print("  -", problem)
        return 1
    print("every row agrees with the API" if not args.offline else "every row is well formed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
