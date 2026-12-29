# codeforces-solutions

Accepted solutions from my Codeforces profile: **[Youssef_CS](https://codeforces.com/profile/Youssef_CS)**.

The table below is the index, and every row of it is checked against the Codeforces API by `verify_table.py` before a push is allowed to pass: the submission id must exist in the account's history, its verdict must be `OK`, and the rating in the table must be the rating Codeforces reports.

The source files are **not committed yet**. Codeforces shows a submission's source only to the signed-in owner, so the code has to be exported from the account page; the table is honest about what exists until that export happens.

| # | problem | rating | language | accepted | submission |
| --- | --- | --- | --- | --- | --- |
| 1 | [4A - Watermelon](https://codeforces.com/problemset/problem/4/A) | 800 | C++20 (GCC 13-64) | 2026-11-18 | [399053898](https://codeforces.com/contest/4/submission/399053898) |

## What this is not

- Not a solutions dump from other people. Everything here is my own accepted submission.
- Not auto-generated. I add a file when I solve a problem, so the repo lags my profile by a day or two at most.

## Profile

- Codeforces: [Youssef_CS](https://codeforces.com/profile/Youssef_CS)
- GitHub: [YoussefAxiom](https://github.com/YoussefAxiom)

## The checker

```bash
python3 verify_table.py README.md --offline   # is the table well formed?
python3 verify_table.py README.md             # does Codeforces agree with it?
python3 -m unittest -v                        # 9 tests, fixtures only, no network
```

What it refuses: a problem URL that is not a problemset URL, a submission URL from a different contest than the problem, a submission id that does not match its own link, a submission that is not in the account's history, a verdict that is not `OK`, and a rating that has changed since the table was written.

On the committed table it prints `every row agrees with the API`, which is the only reason the single row here can be trusted.

## Interview question

**Why check a table against an API at all, instead of trusting it?**

Because a table of claims is exactly the kind of file that rots. A rating gets recalculated, a submission is re-judged, a row is copied from another problem, and nobody notices because the table still looks fine. An API check turns "I solved this" into a claim with a verifiable source, and it fails the build the moment the two disagree.
