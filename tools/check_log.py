"""Check a Flight Logger CSV log against the logging requirements (test TP-04).

Usage:
    python tools/check_log.py LOGFILE [--min-rate 100] [--max-gap-ms 100]
                                      [--min-duration-s 1800] [--json]

Checks:
    FL-REQ-010  at least --min-rate valid samples in every full 1-second window
    FL-REQ-011  log lasts at least --min-duration-s, and no gap between valid
                samples is longer than --max-gap-ms
    FL-REQ-012  every data row has a whole-number millisecond timestamp that
                never goes backwards
    FL-REQ-014  the file is plain CSV with a header row

The log may start with free-text lines (the firmware prints its startup
pressure first). Reading starts at the first line whose first column is
"time_ms". A row whose second column is "ERROR" has a timestamp but no
sensor data: it counts as a missing sample, so a run of errors shows up as
a gap.

Exit code: 0 all checks pass, 1 a check fails, 2 the file could not be read.
Standard library only, so it runs anywhere Python 3.8+ does.
"""

import argparse
import csv
import json
import sys

HEADER_FIRST_COLUMN = "time_ms"
WINDOW_MS = 1000


class LogError(Exception):
    """The file is not a log this tool can read."""


def read_log(path):
    """Returns (valid_times, error_times, problems) from a log file.

    valid_times and error_times are lists of millisecond timestamps.
    problems lists rows that break FL-REQ-012 (bad or backwards timestamps).
    """
    valid, errors, problems = [], [], []
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        rows = csv.reader(f)
        header_found = False
        last_time = None
        for line_no, row in enumerate(rows, start=1):
            if not header_found:
                if row and row[0].strip() == HEADER_FIRST_COLUMN:
                    header_found = True
                continue
            if not row or not any(cell.strip() for cell in row):
                continue  # blank line
            text = row[0].strip()
            if not text.isdigit():
                problems.append(f"line {line_no}: timestamp {text!r} is not a whole number")
                continue
            t = int(text)
            if last_time is not None and t < last_time:
                problems.append(f"line {line_no}: timestamp {t} is earlier than {last_time}")
            last_time = t
            is_error = len(row) > 1 and row[1].strip().upper() == "ERROR"
            (errors if is_error else valid).append(t)
        if not header_found:
            raise LogError(f"no header row starting with {HEADER_FIRST_COLUMN!r}")
    return valid, errors, problems


def worst_window_count(times, window_ms=WINDOW_MS):
    """Fewest samples in any full window of window_ms that starts at a sample.

    Returns None if the log is shorter than one window.
    """
    if not times or times[-1] - times[0] < window_ms:
        return None
    worst = None
    end = 0
    for start, t0 in enumerate(times):
        if t0 + window_ms > times[-1]:
            break  # this window would run past the end of the log
        while end < len(times) and times[end] < t0 + window_ms:
            end += 1
        count = end - start
        worst = count if worst is None else min(worst, count)
    return worst


def longest_gap(times):
    """Returns (gap_ms, start_ms) for the longest gap between samples, or (0, None)."""
    gap, at = 0, None
    for a, b in zip(times, times[1:]):
        if b - a > gap:
            gap, at = b - a, a
    return gap, at


def check(path, min_rate=100, max_gap_ms=100, min_duration_s=1800):
    """Runs every check and returns a result dictionary."""
    valid, errors, problems = read_log(path)
    duration_ms = valid[-1] - valid[0] if len(valid) > 1 else 0
    worst = worst_window_count(valid)
    gap, gap_at = longest_gap(valid)
    mean_rate = (len(valid) - 1) / (duration_ms / 1000) if duration_ms else 0.0

    checks = {
        "FL-REQ-010 rate": {
            "pass": worst is not None and worst >= min_rate,
            "detail": (f"worst 1 s window has {worst} samples (need {min_rate}); "
                       f"mean {mean_rate:.1f} per second")
            if worst is not None else "log shorter than 1 second",
        },
        "FL-REQ-011 duration": {
            "pass": duration_ms >= min_duration_s * 1000,
            "detail": f"{duration_ms / 1000:.1f} s logged (need {min_duration_s} s)",
        },
        "FL-REQ-011 gaps": {
            "pass": len(valid) > 1 and gap <= max_gap_ms,
            "detail": (f"longest gap {gap} ms starting at {gap_at} ms (limit {max_gap_ms} ms)"
                       if gap_at is not None else "fewer than 2 valid samples"),
        },
        "FL-REQ-012 timestamps": {
            "pass": not problems,
            "detail": "all timestamps whole numbers, never backwards" if not problems
            else f"{len(problems)} bad rows; first: {problems[0]}",
        },
    }
    return {
        "file": str(path),
        "valid_samples": len(valid),
        "error_rows": len(errors),
        "checks": checks,
        "pass": all(c["pass"] for c in checks.values()),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a Flight Logger log (TP-04).")
    parser.add_argument("logfile")
    parser.add_argument("--min-rate", type=int, default=100)
    parser.add_argument("--max-gap-ms", type=int, default=100)
    parser.add_argument("--min-duration-s", type=int, default=1800)
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)

    try:
        result = check(args.logfile, args.min_rate, args.max_gap_ms, args.min_duration_s)
    except (OSError, LogError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{result['file']}: {result['valid_samples']} valid samples, "
              f"{result['error_rows']} error rows")
        for name, c in result["checks"].items():
            print(f"  {'PASS' if c['pass'] else 'FAIL'}  {name}: {c['detail']}")
        print("RESULT:", "PASS" if result["pass"] else "FAIL")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
