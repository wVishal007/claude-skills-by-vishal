#!/usr/bin/env python3
"""Count input tokens of text files, or compare before/after.

Methods:
  estimate   stdlib only; rough, NOT a measurement (default fallback)
  tiktoken   OpenAI raw-text count; needs the tiktoken package
  anthropic  Claude count_tokens API; needs ANTHROPIC_API_KEY and --model;
             sends the text to Anthropic
"""
import argparse, json, math, os, sys, urllib.request


def estimate(text):
    # ~4 ASCII chars per token; non-ASCII (CJK, Indic, emoji) is denser.
    ascii_chars = sum(c.isascii() for c in text)
    return math.ceil(ascii_chars / 4 + (len(text) - ascii_chars))


def tiktoken_counter(encoding):
    import tiktoken
    enc = tiktoken.get_encoding(encoding)
    return lambda t: len(enc.encode(t, disallowed_special=()))


def anthropic_counter(model):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key or not model:
        raise SystemExit("anthropic method needs ANTHROPIC_API_KEY and --model")

    def count(text):
        if not text:
            return 0
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages/count_tokens",
            data=json.dumps({"model": model, "messages": [
                {"role": "user", "content": text}]}).encode(),
            headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                     "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)["input_tokens"]
    return count


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+", help="one file, or BEFORE AFTER with --compare; - for stdin")
    p.add_argument("--compare", action="store_true")
    p.add_argument("--method", choices=["estimate", "tiktoken", "anthropic"], default="estimate")
    p.add_argument("--model", help="Claude model ID (anthropic method)")
    p.add_argument("--encoding", default="o200k_base", help="tiktoken encoding")
    a = p.parse_args()
    if a.compare and len(a.files) != 2:
        p.error("--compare needs exactly two files")

    try:
        if a.method == "tiktoken":
            count, label = tiktoken_counter(a.encoding), f"tiktoken {a.encoding}, raw text"
        elif a.method == "anthropic":
            count, label = anthropic_counter(a.model), f"Anthropic count_tokens, {a.model}, includes message overhead"
        else:
            count, label = estimate, "ESTIMATE (character heuristic, not a measurement)"
        results = []
        for f in a.files:
            text = sys.stdin.read() if f == "-" else open(f, encoding="utf-8").read()
            results.append((f, len(text), count(text)))
    except (ImportError, OSError, ValueError) as e:
        hint = "" if a.method == "estimate" else "\nUse --method estimate for a rough figure."
        raise SystemExit(f"{a.method} failed: {e}{hint}")

    print(f"method: {label}")
    for name, chars, tokens in results:
        print(f"{name}: {tokens} tokens, {chars} chars")
    if a.compare:
        before, after = results[0][2], results[1][2]
        pct = f" ({(after - before) / before:+.1%})" if before else ""
        print(f"change: {after - before:+d} tokens{pct}; input text only, says nothing about quality")


if __name__ == "__main__":
    main()
