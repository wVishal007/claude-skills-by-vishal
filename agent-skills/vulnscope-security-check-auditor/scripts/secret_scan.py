#!/usr/bin/env python3
"""Find likely hardcoded secrets WITHOUT ever printing their values. Standard library only.

A heuristic aid: no hits does not mean no secrets, and hits need human review.
"""
import argparse, os, re, subprocess, sys

SKIP = {".git", "node_modules", "vendor", "venv", ".venv", "__pycache__", "dist", "build", "target", ".next"}
MAX_BYTES = 2_000_000
# (rule, pattern, safe_prefix_length). Group "v" is the sensitive value.
RULES = [
    ("aws-access-key-id", r"\b(?P<v>(?:AKIA|ASIA)[0-9A-Z]{16})\b", 4),
    ("github-token", r"\b(?P<v>(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,}))", 4),
    ("google-api-key", r"\b(?P<v>AIza[0-9A-Za-z_\-]{35})", 4),
    ("slack-token", r"\b(?P<v>xox[abprs]-[0-9A-Za-z\-]{10,})", 4),
    ("stripe-live-key", r"\b(?P<v>(?:sk|rk)_live_[0-9A-Za-z]{16,})", 8),
    ("anthropic-or-openai-key", r"\b(?P<v>sk-(?:ant-|proj-)?[A-Za-z0-9_\-]{32,})", 3),
    ("private-key-block", r"(?P<v>-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----)", 0),
    ("jwt", r"\b(?P<v>eyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,})", 0),
    ("url-with-password", r"\b[a-z][a-z0-9+.\-]*://[^/\s:@'\"]*:(?P<v>[^/\s@'\"]{3,})@", 0),
    ("assigned-secret", r"(?i)(?:password|passwd|pwd|secret|api[_\-]?key|access[_\-]?key|auth[_\-]?token|client[_\-]?secret|private[_\-]?key)[A-Za-z0-9_\-]*['\"]?\s*(?:=|:|=>)\s*(?P<q>['\"])(?P<v>[^'\"\n]{6,})(?P=q)", 0),
    ("env-style-secret", r"^\s*(?:export\s+)?[A-Z0-9_]*(?:PASSWORD|SECRET|TOKEN|API_KEY|PRIVATE_KEY)[A-Z0-9_]*=(?P<v>[^\s'\"$#<{][^\s#]{5,})", 0),
]
RULES = [(n, re.compile(p), k) for n, p, k in RULES]
PLACEHOLDER = re.compile(r"(?i)^(\$\{|\{\{|<|%|process\.env|os\.environ)|change[-_]?me|example|placeholder|your[-_]|x{4,}|\*{4,}|dummy")


def check(line):
    seen = []
    for rule, rx, keep in RULES:
        for m in rx.finditer(line[:5000]):
            value = m.group("v")
            span = m.span("v")
            if any(span[0] < e and s < span[1] for s, e in seen):
                continue
            seen.append(span)
            preview = (value[:keep] if keep else "") + "[REDACTED]"
            note = " likely-placeholder" if PLACEHOLDER.search(value) else ""
            yield rule, preview, len(value), note


def safe_name(path):
    """Mask secrets that appear in file names and strip control characters."""
    for _, rx, _ in RULES[:6]:
        path = rx.sub("[REDACTED]", path)
    return "".join(c if c.isprintable() else "?" for c in path)


def scan_tree(root, skipped):
    if os.path.isfile(root):
        targets = [root]
    else:
        targets = []
        for base, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = sorted(d for d in dirs if d not in SKIP and not os.path.islink(os.path.join(base, d)))
            targets += [os.path.join(base, f) for f in sorted(files)]
    for full in targets:
        rel = safe_name(os.path.relpath(full, root) if os.path.isdir(root) else os.path.basename(full))
        try:
            if os.path.islink(full) or os.path.getsize(full) > MAX_BYTES:
                skipped.append(rel)
                continue
            with open(full, "rb") as fh:
                data = fh.read()
        except OSError:
            skipped.append(rel)
            continue
        if b"\0" in data[:4096]:
            skipped.append(rel)
            continue
        for number, line in enumerate(data.decode("utf-8", "replace").split("\n"), 1):
            for hit in check(line):
                yield (f"{rel}:{number}",) + hit


def scan_history(root):
    # Overrides stop an untrusted repository's config from running helper programs.
    cmd = ["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "-c", "log.showSignature=false",
           "-C", root, "log", "--all", "-p", "--unified=0", "--no-color", "--no-ext-diff", "--no-textconv", "--format=commit %h"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    commit, path = "?", "?"
    for raw in proc.stdout:
        line = raw.decode("utf-8", "replace").rstrip("\n")
        if line.startswith("commit "):
            commit = line[7:]
        elif line.startswith("+++ "):
            path = safe_name(line[6:])
        elif line.startswith("+"):
            for hit in check(line[1:]):
                yield (f"history {commit} {path}",) + hit
    if proc.wait() != 0:
        sys.exit("error: git history could not be read (not a git repository?)")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path")
    ap.add_argument("--history", action="store_true", help="also scan lines added in git history")
    a = ap.parse_args()
    if not os.path.exists(a.path):
        sys.exit(f"error: no such path: {a.path}")
    skipped, count, seen = [], 0, set()
    sources = [scan_tree(a.path, skipped)]
    if a.history:
        sources.append(scan_history(a.path))
    for source in sources:
        for where, rule, preview, length, note in source:
            if (where, rule, length) not in seen:
                seen.add((where, rule, length))
                count += 1
                print(f"{where}  [{rule}] {preview} (length {length}){note}")
    print(f"\n{count} candidate(s). {len(skipped)} file(s) skipped (binary, large, symlink or unreadable).")
    for item in skipped[:20]:
        print(f"  skipped: {item}")
    print("Not scanned: " + ", ".join(sorted(SKIP)) + ". History scanned: " + ("yes" if a.history else "no"))


if __name__ == "__main__":
    main()
