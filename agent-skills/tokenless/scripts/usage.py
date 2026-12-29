#!/usr/bin/env python3
"""Real token usage from Claude Code's local logs (stdlib only).

  usage.py                      report: latest session + current window
  usage.py --budget 500000      also show your own budget: used / left
  usage.py statusline           status line command (stdin: Claude Code JSON)
  usage.py hook                 Stop hook command (stdin: Claude Code JSON)

Budget can also be set with TOKENLESS_BUDGET. Plan limit percentages come only
from the status line input (Pro/Max); they are never guessed.
"""
import argparse, json, os, sys, time
from datetime import datetime
from pathlib import Path

HOME = Path(os.environ.get("CLAUDE_CONFIG_DIR", str(Path.home() / ".claude")))
LIMITS = HOME / "tokenless-limits.json"
KEYS = ("input_tokens", "output_tokens", "cache_creation_input_tokens",
        "cache_read_input_tokens")


def read(paths):
    """{message id: (time, usage)}; repeated log lines for one reply count once."""
    out = {}
    for path in paths:
        try:
            f = open(path, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with f:
            for line in f:
                try:
                    d = json.loads(line)
                    m = d["message"]
                    u = {k: int(m["usage"].get(k) or 0) for k in KEYS}
                    t = datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp()
                    out[m.get("id") or d["uuid"]] = (t, u)
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
    return out


def total(records):
    return {k: sum(u[k] for _, u in records) for k in KEYS}


def counted(u):
    """Tokens charged to your budget: everything except cache reads."""
    return u["input_tokens"] + u["output_tokens"] + u["cache_creation_input_tokens"]


def session_files(transcript):
    p = Path(transcript)
    return [p, *p.with_suffix("").rglob("*.jsonl")]  # includes subagents


def window(records, hours, now):
    """Fixed windows: one starts at the first reply after the last one expired."""
    start, used = None, 0
    for t, u in sorted(records, key=lambda r: r[0]):
        if start is None or t >= start + hours * 3600:
            start, used = t, 0
        used += counted(u)
    if start is None or now >= start + hours * 3600:
        return 0, None  # reset
    return used, start + hours * 3600


def left_time(ts, now):
    m = max(0, int(ts - now) // 60)
    d, m = divmod(m, 1440)
    h, m = divmod(m, 60)
    return f"{d}d {h}h" if d else f"{h}h {m}m"


def n(x):
    return f"{x / 1e6:.2f}M" if x >= 1e6 else f"{x / 1e3:.1f}k" if x >= 1e3 else str(x)


def limit_lines(limits, now):
    lines = []
    for key, name in (("five_hour", "5-hour"), ("seven_day", "Weekly")):
        w = (limits or {}).get(key) or {}
        pct, reset = w.get("used_percentage"), w.get("resets_at")
        if pct is None or reset is None:
            continue
        if now >= reset:
            lines.append(f"{name} limit: 0% used, 100% left (reset)")
        else:
            lines.append(f"{name} limit: {pct:.0f}% used, {100 - pct:.0f}% left, "
                         f"resets in {left_time(reset, now)}")
    return lines


def load_limits():
    try:
        return json.loads(LIMITS.read_text())
    except (OSError, ValueError):
        return {}


def report(transcript, budget, hours, now):
    every = list((HOME / "projects").rglob("*.jsonl"))
    if not transcript:
        main = [p for p in every if "subagents" not in p.parts]
        transcript = max(main, key=lambda p: p.stat().st_mtime, default=None)
    if not transcript:
        return ("No Claude Code logs found, so real token usage is not available here.")
    s = total(read(session_files(transcript)).values())
    lines = [f"Session: {n(counted(s))} tokens (input {n(s['input_tokens'])}, "
             f"output {n(s['output_tokens'])}, cache write {n(s['cache_creation_input_tokens'])}) "
             f"+ {n(s['cache_read_input_tokens'])} cache read"]
    used, reset = window(read(every).values(), hours, now)
    when = f"resets in {left_time(reset, now)}" if reset else "reset"
    lines.append(f"Last {hours:g}h window, all local sessions: {n(used)} tokens, {when}")
    if budget:
        lines.append(f"Your budget: {n(used)} used, {n(max(0, budget - used))} left of {n(budget)}"
                     + (f" (over by {n(used - budget)})" if used > budget else ""))
    lines += limit_lines(load_limits(), now) or ["Plan limit: not available"]
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", nargs="?", default="report", choices=["report", "statusline", "hook"])
    p.add_argument("--budget", type=int, default=os.environ.get("TOKENLESS_BUDGET"))
    p.add_argument("--window-hours", type=float, default=5)
    p.add_argument("--transcript")
    a = p.parse_args()
    if a.window_hours <= 0:
        p.error("--window-hours must be positive")
    now = time.time()
    if a.mode == "report":
        print(report(a.transcript, a.budget, a.window_hours, now))
        return
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    transcript = data.get("transcript_path")
    if a.mode == "hook":
        if transcript:
            print(json.dumps({"systemMessage": report(transcript, a.budget, a.window_hours, now)}))
        return
    limits = data.get("rate_limits")
    if limits:
        try:
            HOME.mkdir(parents=True, exist_ok=True)
            LIMITS.write_text(json.dumps(limits))
        except OSError:
            pass
    s = total(read(session_files(transcript)).values()) if transcript else None
    parts = [f"Session {n(counted(s))} tok"] if s else []
    parts += limit_lines(limits or load_limits(), now)
    print(" | ".join(parts))


if __name__ == "__main__":
    main()
