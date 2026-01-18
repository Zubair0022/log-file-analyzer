import argparse
import json
import re
from collections import Counter
from pathlib import Path

LEVEL_RE = re.compile(r"\b(INFO|WARN|WARNING|ERROR|CRIT|CRITICAL)\b")


def detect_level(line: str) -> str:
    m = LEVEL_RE.search(line)
    if not m:
        return "UNKNOWN"
    lvl = m.group(1)
    if lvl == "WARNING":
        return "WARN"
    if lvl == "CRITICAL":
        return "CRIT"
    return lvl


def normalize_error_message(line: str) -> str:
    # Remove timestamp prefix if present
    # Example: "2026-01-18 21:03:44 ERROR db Connection timeout after 5000ms"
    parts = line.split()
    if len(parts) >= 3 and parts[0].count("-") == 2 and parts[1].count(":") >= 1:
        # drop date + time
        line = " ".join(parts[2:])

    # Replace numbers to make grouping better (5000ms, ids, etc.)
    line = re.sub(r"\b\d+\b", "<N>", line)
    return line.strip()


def read_lines(path: Path):
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            yield line.rstrip("\n")


def main():
    p = argparse.ArgumentParser(description="Analyze a log file from the terminal.")
    p.add_argument("file", help="Path to a log file")
    p.add_argument("--summary", action="store_true", help="Print summary counts")
    p.add_argument("--top-errors", type=int, default=0, help="Show top N error messages")
    p.add_argument("--filter", type=str, default="", help="Only include lines containing this text (case-insensitive)")
    p.add_argument("--json", action="store_true", help="Output summary as JSON")
    args = p.parse_args()

    path = Path(args.file)
    if not path.exists():
        raise SystemExit(f"File not found: {path}")

    needle = args.filter.lower().strip()
    total = 0
    by_level = Counter()
    error_messages = Counter()

    for line in read_lines(path):
        if needle and needle not in line.lower():
            continue

        total += 1
        lvl = detect_level(line)
        by_level[lvl] += 1

        if lvl in {"ERROR", "CRIT"}:
            error_messages[normalize_error_message(line)] += 1

    summary = {
        "file": str(path),
        "filter": args.filter,
        "total_lines": total,
        "levels": dict(by_level),
    }

    if args.json:
        print(json.dumps(summary, indent=2))
        if args.top_errors:
            print(json.dumps(error_messages.most_common(args.top_errors), indent=2))
        return

    if args.summary or (not args.top_errors and not args.filter):
        print(f"File: {path}")
        if args.filter:
            print(f'Filter: "{args.filter}"')
        print(f"Total lines: {total}")
        for k in ["INFO", "WARN", "ERROR", "CRIT", "UNKNOWN"]:
            if k in by_level:
                print(f"{k}: {by_level[k]}")

    if args.top_errors:
        print(f"\nTop {args.top_errors} error messages:")
        for msg, count in error_messages.most_common(args.top_errors):
            print(f"{count} . {msg}")


if __name__ == "__main__":
    main()
