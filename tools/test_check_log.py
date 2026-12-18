"""Tests for check_log.py, using made-up logs with known faults.

Run: python -m unittest discover -s tools -v
"""

import os
import tempfile
import unittest

import check_log

HEADER = "time_ms,pressure_pa,temp_c,rel_alt_m"
PREAMBLE = "Starting pressure: 101325.0 Pa from 100 readings"


def make_rows(times, errors=()):
    """CSV rows for the given timestamps; those in errors become ERROR rows."""
    errors = set(errors)
    return [f"{t},ERROR,," if t in errors else f"{t},101325.0,21.50,0.00" for t in times]


def every(step_ms, start_ms, end_ms):
    return list(range(start_ms, end_ms, step_ms))


class LogTest(unittest.TestCase):
    def write(self, lines):
        fd, path = tempfile.mkstemp(suffix=".csv")
        with os.fdopen(fd, "w", newline="") as f:
            f.write("\n".join(lines) + "\n")
        self.addCleanup(os.remove, path)
        return path

    def run_check(self, rows, min_duration_s=5, preamble=True):
        lines = ([PREAMBLE] if preamble else []) + [HEADER] + rows
        return check_log.check(self.write(lines), min_duration_s=min_duration_s)

    def assertChecks(self, result, **expected):
        names = {"rate": "FL-REQ-010 rate", "duration": "FL-REQ-011 duration",
                 "gaps": "FL-REQ-011 gaps", "timestamps": "FL-REQ-012 timestamps"}
        for short, want in expected.items():
            got = result["checks"][names[short]]
            self.assertEqual(got["pass"], want, f"{names[short]}: {got['detail']}")

    def test_full_30_minutes_at_100_hz_passes(self):
        result = self.run_check(make_rows(every(10, 0, 30 * 60 * 1000 + 10)), min_duration_s=1800)
        self.assertTrue(result["pass"])
        self.assertEqual(result["valid_samples"], 180001)

    def test_short_log_fails_duration_only(self):
        result = self.run_check(make_rows(every(10, 0, 10_000)), min_duration_s=1800)
        self.assertChecks(result, rate=True, duration=False, gaps=True, timestamps=True)

    def test_one_150_ms_gap_fails(self):
        times = every(10, 0, 3000) + every(10, 3140, 8000)  # 2990 -> 3140 is 150 ms
        result = self.run_check(make_rows(times))
        self.assertChecks(result, gaps=False, timestamps=True)
        self.assertIn("150 ms starting at 2990", result["checks"]["FL-REQ-011 gaps"]["detail"])

    def test_gap_of_exactly_100_ms_passes(self):
        times = every(10, 0, 3000) + every(10, 3090, 8000)  # 2990 -> 3090 is 100 ms
        self.assertChecks(self.run_check(make_rows(times)), gaps=True)

    def test_run_of_error_rows_counts_as_gap(self):
        times = every(10, 0, 8000)
        errors = every(10, 4000, 4150)  # 15 rows of ERROR -> 160 ms with no data
        result = self.run_check(make_rows(times, errors))
        self.assertEqual(result["error_rows"], 15)
        self.assertChecks(result, gaps=False, timestamps=True)

    def test_slow_stretch_fails_rate_but_not_gaps(self):
        # 3 s at 10 per second: every gap is 100 ms (allowed), but too few samples.
        times = every(10, 0, 3000) + every(100, 3000, 6000) + every(10, 6000, 10_000)
        result = self.run_check(make_rows(times))
        self.assertChecks(result, rate=False, gaps=True)

    def test_backwards_timestamp_fails(self):
        times = every(10, 0, 8000)
        times[200], times[201] = times[201], times[200]
        self.assertChecks(self.run_check(make_rows(times)), timestamps=False)

    def test_non_numeric_timestamp_fails(self):
        rows = make_rows(every(10, 0, 8000))
        rows[50] = "abc,101325.0,21.50,0.00"
        self.assertChecks(self.run_check(rows), timestamps=False)

    def test_log_without_startup_text_is_fine(self):
        result = self.run_check(make_rows(every(10, 0, 8000)), preamble=False)
        self.assertTrue(result["pass"])

    def test_missing_header_is_unreadable(self):
        path = self.write(make_rows(every(10, 0, 1000)))
        self.assertEqual(check_log.main([path]), 2)

    def test_exit_codes(self):
        good = self.write([HEADER] + make_rows(every(10, 0, 8000)))
        bad = self.write([HEADER] + make_rows(every(200, 0, 8000)))
        self.assertEqual(check_log.main([good, "--min-duration-s", "5"]), 0)
        self.assertEqual(check_log.main([bad, "--min-duration-s", "5"]), 1)


if __name__ == "__main__":
    unittest.main()
