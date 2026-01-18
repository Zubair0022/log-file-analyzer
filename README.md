# Log File Analyzer (Python CLI)

A terminal-only log analyzer that summarizes log levels 
(INFO/WARN/ERROR/CRIT), filters by keyword, and shows top repeated error 
messages. Designed for IT Support and backend debugging workflows.

## What it does
- Counts total log lines
- Detects log levels (INFO, WARN, ERROR, CRIT, UNKNOWN)
- Filters lines by keyword (case-insensitive)
- Groups similar error messages by normalizing numbers to `<N>`
- Shows the top N error messages
- Optional JSON output for scripting

## Project structure
- `src/log_analyzer.py` . CLI tool
- `logs/sample.log` . sample log file for demo
- `outputs/` . optional folder for saved results

## Run

Summary:
python3 src/log_analyzer.py logs/sample.log --summary

Top errors:
python3 src/log_analyzer.py logs/sample.log --top-errors 5

Filter (example: timeouts):
python3 src/log_analyzer.py logs/sample.log --filter timeout --summary

JSON output:
python3 src/log_analyzer.py logs/sample.log --summary --json

## Example output
Top 5 error messages:
2 . ERROR db Connection timeout after 5000ms
1 . ERROR api GET /users <N> Internal Server Error
1 . ERROR auth Invalid token format
1 . ERROR api POST /login <N> Unauthorized

## Tech
Python 3, argparse, regex, collections.Counter

