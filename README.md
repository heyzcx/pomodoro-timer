# pomodoro-timer

A zero-dependency Pomodoro timer CLI. Work in focused intervals, take short
breaks, get a long break after every four work sessions — and keep a log of
your focused time so you can see what you actually did.

## Usage

```bash
python3 pomodoro.py                  # 25 min work / 5 min break, repeat
python3 pomodoro.py --work 50 --break 10
python3 pomodoro.py --cycles 2       # stop after 2 work sessions
python3 pomodoro.py --stats          # show totals from the log
python3 pomodoro.py --demo           # 3-second sessions, for a quick test
```

Press Ctrl+C any time to stop. An interrupted session is still logged,
marked as incomplete.

## Options

| Flag | Default | Meaning |
| --- | --- | --- |
| `--work` | 25 | work session length, minutes |
| `--break` | 5 | short break length, minutes |
| `--long-break` | 15 | long break length, minutes |
| `--cycles` | 0 (forever) | number of work sessions, then stop |
| `--log` | `~/.pomodoro_sessions.json` | session log file |
| `--no-log` | — | do not write sessions to the log |
| `--stats` | — | show totals and exit |
| `--demo` | — | 3-second sessions for testing |

## Session log

Every session is appended to `~/.pomodoro_sessions.json` with its kind,
start/end time, planned and actual length, and whether it completed.
`--stats` summarises total focused time, today's focused time, and how many
days have focus sessions.

## Requirements

Python 3.8+ only. No third-party packages.
