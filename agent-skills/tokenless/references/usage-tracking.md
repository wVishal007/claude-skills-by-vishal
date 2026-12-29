# Token usage and limits

Run `python3 scripts/usage.py` (from the skill folder) and show its output as is. Add `--budget N` if the user gave a budget, `--window-hours H` to change the 5-hour window.

## What is real
- Token counts: Claude Code's local logs. Other devices and claude.ai chats are not included.
- Plan limit used/left and reset: Claude Code status line input, Pro/Max only, after the first reply. Saved by the status line for later reports, so it can be stale.
- Budget: the user's own number, not Anthropic's limit. Cache reads are shown but not charged to it. The window is this script's approximation.
- claude.ai and mobile chats: the skill cannot read usage or limits. Say so; never estimate "tokens left".

## Automatic display (Claude Code)
Merge into `~/.claude/settings.json`, keeping existing settings. Ask before editing it. Use `python` on Windows if `python3` is missing.

```json
{
  "statusLine": {
    "type": "command",
    "command": "python3 ~/.claude/skills/tokenless/scripts/usage.py statusline"
  },
  "hooks": {
    "Stop": [{"hooks": [{
      "type": "command",
      "command": "python3 ~/.claude/skills/tokenless/scripts/usage.py hook"
    }]}]
  }
}
```

The status line stays on screen; the Stop hook prints the report after every reply. Drop the hook if that is too noisy. For a budget, append `--budget 500000` to both commands.
