#!/usr/bin/env python3
"""pomodoro-timer - a zero-dependency Pomodoro timer CLI.

Work in focused intervals, take short breaks, and get a long break after
every four work sessions. Sessions are logged to a JSON file so you can
see how much focused time you actually put in.

Usage:
    python3 pomodoro.py                  # 25 min work / 5 min break, repeat
    python3 pomodoro.py --work 50 --break 10
    python3 pomodoro.py --cycles 2       # stop after 2 work sessions
    python3 pomodoro.py --stats          # show totals from the log
    python3 pomodoro.py --demo           # 3-second sessions, for a quick test
"""

import argparse
import datetime
import json
import os
import sys
import time

DEFAULT_LOG = os.path.expanduser("~/.pomodoro_sessions.json")
LONG_BREAK_AFTER = 4


def now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def load_log(path):
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_log(path, entries):
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
        f.write("\n")


def fmt_duration(seconds):
    seconds = int(round(seconds))
    minutes, secs = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}h {minutes:02d}m"
    return f"{minutes:02d}:{secs:02d}"


def countdown(total_seconds, label):
    """Print a live mm:ss countdown on one line; returns seconds elapsed."""
    end = time.monotonic() + total_seconds
    try:
        while True:
            remaining = end - time.monotonic()
            if remaining <= 0:
                break
            print(f"\r{label}: {fmt_duration(remaining)} remaining",
                  end="", flush=True)
            time.sleep(min(1.0, remaining))
    except KeyboardInterrupt:
        print()
        raise
    print(f"\r{label}: 00:00 done" + " " * 20)
    return total_seconds


def run_session(kind, seconds, log_path, no_log):
    """Run one timed session. Returns the log entry (or None if skipped)."""
    start = now_iso()
    started = time.monotonic()
    print(f"[{start}] {kind} started ({fmt_duration(seconds)})")
    try:
        countdown(seconds, kind)
    except KeyboardInterrupt:
        elapsed = time.monotonic() - started
        print(f"{kind} interrupted after {fmt_duration(elapsed)}.")
        entry = {"kind": kind, "started": start, "ended": now_iso(),
                 "planned_seconds": seconds, "elapsed_seconds": round(elapsed, 1),
                 "completed": False}
        if not no_log:
            entries = load_log(log_path)
            entries.append(entry)
            save_log(log_path, entries)
        return entry
    entry = {"kind": kind, "started": start, "ended": now_iso(),
             "planned_seconds": seconds, "elapsed_seconds": seconds,
             "completed": True}
    if not no_log:
        entries = load_log(log_path)
        entries.append(entry)
        save_log(log_path, entries)
    print("\a", end="", flush=True)  # terminal bell
    return entry


def show_stats(log_path):
    entries = load_log(log_path)
    if not entries:
        print(f"No sessions logged yet ({log_path}).")
        return
    work = [e for e in entries if e["kind"] == "Work" and e["completed"]]
    breaks = [e for e in entries if e["kind"] != "Work" and e["completed"]]
    work_seconds = sum(e["elapsed_seconds"] for e in work)
    today = datetime.date.today().isoformat()
    today_work = sum(e["elapsed_seconds"] for e in work
                     if e["started"][:10] == today)
    print(f"Log: {log_path}")
    print(f"Total sessions: {len(entries)} "
          f"({len(work)} work, {len(breaks)} breaks)")
    print(f"Total focused time: {fmt_duration(work_seconds)}")
    print(f"Focused today ({today}): {fmt_duration(today_work)}")
    if work:
        dates = sorted({e["started"][:10] for e in work})
        print(f"Days with focus sessions: {len(dates)} "
              f"(first {dates[0]}, latest {dates[-1]})")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Pomodoro timer: focused work intervals with breaks.")
    parser.add_argument("--work", type=float, default=25,
                        help="work session length in minutes (default 25)")
    parser.add_argument("--break", dest="short_break", type=float, default=5,
                        help="short break length in minutes (default 5)")
    parser.add_argument("--long-break", type=float, default=15,
                        help="long break length in minutes (default 15)")
    parser.add_argument("--cycles", type=int, default=0,
                        help="number of work sessions, then stop "
                             "(default 0 = run forever)")
    parser.add_argument("--log", default=DEFAULT_LOG,
                        help=f"session log file (default {DEFAULT_LOG})")
    parser.add_argument("--no-log", action="store_true",
                        help="do not write sessions to the log")
    parser.add_argument("--stats", action="store_true",
                        help="show totals from the log and exit")
    parser.add_argument("--demo", action="store_true",
                        help="3-second sessions for a quick test")
    args = parser.parse_args(argv)

    if args.stats:
        show_stats(args.log)
        return 0

    for value, name in ((args.work, "--work"),
                        (args.short_break, "--break"),
                        (args.long_break, "--long-break")):
        if value <= 0:
            parser.error(f"{name} must be > 0")
    if args.cycles < 0:
        parser.error("--cycles must be >= 0")

    if args.demo:
        work_s, short_s, long_s = 3, 3, 3
    else:
        work_s = int(args.work * 60)
        short_s = int(args.short_break * 60)
        long_s = int(args.long_break * 60)

    print("Pomodoro timer — Ctrl+C to stop. "
          f"Work {fmt_duration(work_s)}, break {fmt_duration(short_s)}, "
          f"long break {fmt_duration(long_s)} after "
          f"{LONG_BREAK_AFTER} sessions.")
    if not args.no_log:
        print(f"Sessions logged to {args.log}")
    session = 0
    try:
        while True:
            session += 1
            run_session("Work", work_s, args.log, args.no_log)
            if args.cycles and session >= args.cycles:
                print(f"Done: {session} work session(s). "
                      "Take a proper rest!")
                break
            if session % LONG_BREAK_AFTER == 0:
                run_session("Long break", long_s, args.log, args.no_log)
            else:
                run_session("Break", short_s, args.log, args.no_log)
    except KeyboardInterrupt:
        print("\nTimer stopped. Good work!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
