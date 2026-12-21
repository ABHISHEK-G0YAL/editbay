# Human-in-the-loop protocol (all steps)

The editors are web pages served by `editor/server.py`. **They can't wake the agent.** They only write
files in `.work/`. The handshake is always:

1. The agent produces an artifact (cut, storyboard, picture, cues), writes the JSON the editor reads, starts
   the server (`scripts/open_editor.sh <project> <page>`), and opens the URL for the user:
   - An agent with a built-in browser pane (Claude Code desktop, Antigravity, VS Code Copilot's Simple Browser,
     Codex app browser): open the URL there, beside the chat. That is how the video uses it.
   - Otherwise: `open <url>` (macOS) / `xdg-open <url>` (Linux) / `start <url>` (Windows), or print it.
2. The agent ends its turn with exactly one short instruction, e.g.
   *"Rough cut is open. Trim anything that's off, then say **go** (I'll apply your edits) or **approved**."*
   The agent does **not** poll, sleep, or keep working on that step.
3. The user reviews, leaves notes / trims / decisions (autosaved), then says in chat:
   - **"go"**: the agent reads the feedback file(s) and `.work/events.log` tail, applies only what
     changed, re-renders only what's affected, reopens the editor, and loops to 2.
   - **"approved"** (or presses Approve in the editor): the agent checks `state.py <project> get <gate>`; if the
     user said it in chat but didn't press the button, the agent sets the gate itself
     (`state.py <project> set <gate> true`) *because the user said so in chat*. Then moves on.
4. Never set a gate on your own judgment. Never skip a gate because "it looks fine".

| Step | Editor page | Feedback file(s) the agent reads on "go" | Gate |
|------|-------------|----------------------------------------|------|
| 2 rough cut | `rough-cut` | `edl.json` (the user's trims are written straight into it) | `rough_cut_approved` |
| 3 storyboard | `storyboard` | `storyboard-feedback.json` | `storyboard_approved` |
| 4 edit | `beats` | `notes.json` (status `open`) | `picture_approved` |
| 5a curation | `sounds` | `curation.json` | (none; feeds 5b) |
| 5b sound | `sound-review` | `notes.json` (round `sound`), `cues.json` | `sound_approved` |

When applying notes: mark each handled note `"status": "applied"` (pass `--applied n1,n2` to
`build_preview.py`), never delete notes, and say in chat which notes you applied and which you
couldn't (and why).
