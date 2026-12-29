import unittest

import verify_table

HEADER = """| # | problem | rating | language | accepted | submission |
| --- | --- | --- | --- | --- | --- |
"""
GOOD = ("| 1 | [4A - Watermelon](https://codeforces.com/problemset/problem/4/A) | 800 | "
        "C++20 (GCC 13-64) | 2026-11-18 | [399053898](https://codeforces.com/contest/4/submission/399053898) |\n")


def fetcher(status, problems):
    def fake(path):
        if path.startswith("/user.status"):
            return status
        return {"problems": problems}
    return fake


STATUS = [{"id": 399053898, "contestId": 4, "verdict": "OK",
           "problem": {"contestId": 4, "index": "A", "rating": 800}}]
PROBLEMS = [{"contestId": 4, "index": "A", "rating": 800}]


class VerifyTableTest(unittest.TestCase):
    def test_parses_a_row(self):
        rows = verify_table.parse_rows(HEADER + GOOD)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["rating"], 800)
        self.assertEqual(rows[0]["submission"], 399053898)

    def test_empty_table_is_a_problem(self):
        self.assertEqual(verify_table.check_shape([]), ["no solution rows found in the table"])

    def test_good_row_has_no_shape_problem(self):
        self.assertEqual(verify_table.check_shape(verify_table.parse_rows(HEADER + GOOD)), [])

    def test_contest_mismatch_is_reported(self):
        bad = GOOD.replace("/contest/4/submission/", "/contest/5/submission/")
        problems = verify_table.check_shape(verify_table.parse_rows(HEADER + bad))
        self.assertTrue(any("submission is from contest 5" in p for p in problems), problems)

    def test_live_check_accepts_a_matching_row(self):
        rows = verify_table.parse_rows(HEADER + GOOD)
        self.assertEqual(verify_table.check_live(rows, "Youssef_CS", fetcher(STATUS, PROBLEMS)), [])

    def test_live_check_reports_a_missing_submission(self):
        rows = verify_table.parse_rows(HEADER + GOOD)
        problems = verify_table.check_live(rows, "Youssef_CS", fetcher([], PROBLEMS))
        self.assertTrue(any("not in the account's history" in p for p in problems), problems)

    def test_live_check_reports_a_non_accepted_verdict(self):
        status = [dict(STATUS[0], verdict="WRONG_ANSWER")]
        rows = verify_table.parse_rows(HEADER + GOOD)
        problems = verify_table.check_live(rows, "Youssef_CS", fetcher(status, PROBLEMS))
        self.assertTrue(any("verdict WRONG_ANSWER" in p for p in problems), problems)

    def test_live_check_reports_a_rating_that_moved(self):
        problems_list = [{"contestId": 4, "index": "A", "rating": 900}]
        rows = verify_table.parse_rows(HEADER + GOOD)
        problems = verify_table.check_live(rows, "Youssef_CS", fetcher(STATUS, problems_list))
        self.assertTrue(any("table says rating 800" in p for p in problems), problems)

    def test_offline_main_returns_zero_on_a_good_table(self):
        import tempfile, os
        handle = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8")
        handle.write(HEADER + GOOD); handle.close()
        try:
            self.assertEqual(verify_table.main([handle.name, "--offline"]), 0)
        finally:
            os.unlink(handle.name)


if __name__ == "__main__":
    unittest.main()
