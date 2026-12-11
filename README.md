# manuscript-editor

**Safe, chapter-by-chapter editing for novel manuscripts, with an AI editor that never touches your
files without your say-so.**

A [Claude Code](https://claude.com/claude-code) skill (also usable by any agent that can follow a
`SKILL.md` and run Python) for long-running fiction projects stored as
[novelWriter](https://novelwriter.io) projects or plain Markdown files.

- **Propose, approve, then merge.** Every edit is a proposal first. Nothing is written until you accept it.
- **Never races your editor.** It refuses to write while novelWriter has the project open.
- **Backed up and logged.** Every write makes a timestamped backup and a row in an edit log.
- **Mechanical checks cost nothing.** Prose habits, action beats, continuity and lint run as plain Python,
  so the AI spends its effort on judgement, not counting.
- **Built for months-long projects.** A per-book `_edits/` folder keeps the style guide, open issues,
  continuity canon and chapter reviews, so session 40 starts where session 39 ended.

## Contents

- [What it does](#what-it-does)
- [Requirements](#requirements)
- [Install](#install)
- [Quick start (2 minutes, with the bundled example)](#quick-start)
- [Using it on your own book](#using-it-on-your-own-book)
- [How it keeps your manuscript safe](#how-it-keeps-your-manuscript-safe)
- [What is in the toolkit](#what-is-in-the-toolkit)
- [The `_edits/` folder](#the-_edits-folder)
- [Supported formats](#supported-formats)
- [FAQ](#faq)
- [Limitations](#limitations)
- [Development and tests](#development-and-tests)
- [Companion skill](#companion-skill)
- [License](#license)

## What it does

| You say | The skill does |
|---|---|
| "Let's edit chapter 3." | Pulls the chapter fresh from disk, lints it, reads it, and proposes old-to-new edits with a reason each. Waits for you. |
| "Apply the edits." | Checks the app is closed, dry-runs every replacement, applies them all-or-nothing with a backup, logs the pass. |
| "Run a prose-habits pass on chapter 5." | Counts dialogue-tag and body-beat tics, one-sentence-paragraph runs and named pauses, then proposes fixes as a validated patch. |
| "Audit the action beats." | Finds repeated stock gestures (`He nodded.` x19), decides keep / drop / trim / refine per beat with you, and builds the patch. |
| "Check continuity across chapters 4 to 7." | Builds a per-scene ledger (time, weather, places, who is present, injuries, clothing, timeline phrases) and flags contradictions as questions. |
| "How is the story reading so far?" | Writes a reader-level read (hook, momentum, arcs, best and weakest moments) into `_edits/story_notes.md`. |

## Requirements

- Python 3.9 or newer on your PATH (`python` or `python3`). No other dependencies; the toolkit uses only
  the standard library. Tested on Python 3.11.
- Claude Code (or another agent harness that loads `SKILL.md` skills).
- A novelWriter project (2.x or 26.x format) or a Markdown manuscript.
- Windows, macOS or Linux. Nothing is sent anywhere by the toolkit: it never makes a network call.

## Install

Clone the repository into your skills folder. The folder name must be `manuscript-editor`.

macOS / Linux:

```
git clone https://github.com/SwaroopShenoy/manuscript-editor-skill.git ~/.claude/skills/manuscript-editor
```

Windows (PowerShell):

```
git clone https://github.com/SwaroopShenoy/manuscript-editor-skill.git "$env:USERPROFILE\.claude\skills\manuscript-editor"
```

No git? Download the repository as a ZIP and unzip it to the same location so that
`.../skills/manuscript-editor/SKILL.md` exists. To make the skill available to one project only, use
`<your-project>/.claude/skills/manuscript-editor` instead.

Check it works:

```
python ~/.claude/skills/manuscript-editor/toolkit/nw_tool.py --help
python -m unittest discover -s ~/.claude/skills/manuscript-editor/tests
```

Claude Code finds skills in `~/.claude/skills/` automatically and you can also call it as
`/manuscript-editor`.

## Quick start

The repository ships a tiny fictional novel, *The Lantern Keeper*, in `examples/` (a novelWriter project and
the same text as a flat Markdown file). It contains a few deliberate flaws, so every tool has something to
find. Work on a **copy** of it:

```
cp -r examples/lantern-keeper /tmp/lantern-keeper        # Windows: Copy-Item -Recurse
```

Then, in Claude Code:

> Edit chapter 1 of /tmp/lantern-keeper. Run the prose-habits and beat passes and show me the proposal.

Or try the toolkit by hand:

```
python toolkit/nw_tool.py list /tmp/lantern-keeper
python toolkit/nw_tool.py lint /tmp/lantern-keeper "Chapter 1"
python toolkit/nw_tool.py get  /tmp/lantern-keeper "Chapter 1" --out ch1.txt
python toolkit/prose_tools.py tics ch1.txt
python toolkit/beat_tools.py beats ch1.txt
```

`examples/README.md` walks through a whole edit, from the first lint to the logged merge, with the output
you should see at each step.

## Using it on your own book

1. **Tell the skill where the book is**: the novelWriter project folder (it contains `nwProject.nwx`) or the
   Markdown file.
2. **First time only**: the skill runs `init_tracking.py`, which creates `_edits/` next to the manuscript.
   Fill in `style_guide.md` (voice rules and the "do not fix" list); it is read before every pass.
3. **Each session**: ask for a chapter. The skill pulls it, proposes, waits, merges, logs.
4. **Close novelWriter before a merge.** If the project is open, the skill stops and asks you to close it.
   Reopen afterwards; novelWriter re-indexes the changed file itself.

## How it keeps your manuscript safe

The four rules are in `SKILL.md` and the toolkit enforces them in code:

1. **No writes while the project is open.** `set` and `patch` refuse when `nwProject.lock` exists. The skill
   never deletes or bypasses the lock.
2. **No merge without approval.** Proposing and applying are separate steps with you in between.
3. **Automatic backups.** Before any write the previous file is copied to `_edits/backups/` with a timestamp.
4. **Everything is logged.** One row per pass in `_edits/edit_log.md`.

Plus: `patch` is **all-or-nothing** (if one replacement does not match exactly where expected, nothing is
written) and `--dry-run` shows which replacement would fail before anything changes.

## What is in the toolkit

All scripts are in `toolkit/` and print `--help`.

| Script | Commands | Purpose |
|---|---|---|
| `nw_tool.py` | `list`, `export`, `get`, `set`, `patch`, `lint`, `log-append` and the same set prefixed `flat-` for Markdown | Read and write chapters safely |
| `prose_tools.py` | `tics`, `tags-patch`, `paras`, `merge-patch`, `pauses`, `build-patch`, `stats` | Dialogue-tag and body-beat tics, one-sentence-paragraph habit, named pauses |
| `beat_tools.py` | `beats`, `beats-patch` | Action-beat audit with keep / drop / trim / refine decisions |
| `continuity_tools.py` | `ledger`, `names`, `state` | Per-scene continuity ledger, spelling variants, end-of-chapter state |
| `init_tracking.py` | (one command) | Create the `_edits/` tracking folder from `tracking_template/` |

Patch files are plain JSON: `[{"old": "exact text", "new": "replacement", "count": 1}]`, shared by every
tool that proposes edits.

## The `_edits/` folder

Created next to each manuscript; never overwritten once it exists.

| File | Holds |
|---|---|
| `edit_log.md` | One row per editing pass |
| `open_issues.md` | Continuity and craft issues across sessions (open and resolved) |
| `style_guide.md` | Your voice rules and the "do not fix" list |
| `continuity.md` | Canon facts and auto-appended chapter end states |
| `story_notes.md` | Arcs, hook and momentum log, chapter reviews, overall feel |
| `query_and_synopsis.md` | Query letter and synopsis drafts, with history |
| `proposals/` | Saved proposals for deep-edit passes |
| `backups/` | A copy of every file before it was changed |

## Supported formats

- **novelWriter 26.x**: `content/<handle>.md` with a `+++` TOML header.
- **novelWriter 2.x and earlier**: `content/<handle>.nwd` with `%%~` headers.
- **Flat Markdown**: one file; chapter level (`#` or `##`) is auto-detected, or pass `--level`.

Hash and date headers are kept readable on write; novelWriter recomputes them on its next save.

## FAQ

**Does the AI see my whole book?** Only what you or the skill pulls into the conversation: one chapter at a
time, plus the small `_edits/` notes. The toolkit never uploads anything.

**Can it edit while novelWriter is open?** No, by design. novelWriter owns the project while it is open and
will not merge outside changes into a live session.

**Can I undo a merge?** Yes: copy the file from `_edits/backups/` back over the chapter (with novelWriter closed).

**I do not use novelWriter.** Use the `flat-*` commands on a Markdown file; everything else is identical.

**The continuity ledger flagged a flashback or a nickname.** Flags are questions, not verdicts. Record
intentional variants with `--known "Mara=Marisol"` or in `continuity.md`.

**Python is not found.** Install Python 3.9+ and make sure `python` (or `python3`) runs in your terminal.

## Using with other models and agents

The toolkit is plain Python with no model calls and no network access, so it works with any LLM or agent harness.
`SKILL.md` is written for Claude Code skills, but its workflow is a sequence of shell commands plus
propose-then-approve steps, so any agent that can run commands and follow instructions can use it. You can also
run the tools by hand from a terminal.

## Limitations

- It reads English prose; the heuristics (tag verbs, stock beats, named pauses) are tuned for English fiction.
- The continuity ledger is a heuristic reader, not a parser: expect false positives around flashbacks and
  dream sequences, and expect it to miss things. It is a prompt for the editor, not a replacement.
- It does not format, typeset or export. For novelWriter, use the app's own Build tool.

## Development and tests

```
python -m unittest discover -s tests -v
```

The tests copy the bundled example into a temp folder and exercise every command, including the lock-file
refusal and the all-or-nothing patch rule. Please run them before sending a change. Issues and pull requests
welcome.

## Companion skill

**beta-reader-panel** reviews the same manuscripts from a reader's side (a running story analysis, or a panel
of simulated beta readers) and reads chapters through this skill's `nw_tool.py`. It never edits anything.

## Author

Created and maintained by [Swaroop Shenoy](https://github.com/SwaroopShenoy). Issues and pull requests are welcome at <https://github.com/SwaroopShenoy/manuscript-editor-skill>.

## License

MIT. See `LICENSE`.

---

*manuscript-editor by Swaroop Shenoy, MIT licensed.*
