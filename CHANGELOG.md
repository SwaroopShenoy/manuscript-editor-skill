# Changelog

## 1.0.0

First packaged release.

- Safe pull / propose / reconcile / merge / log workflow (`SKILL.md`) with four non-negotiable rules.
- `nw_tool.py`: list, export, get, set, patch (all-or-nothing, `--dry-run`), lint and log-append for
  novelWriter 26.x (`.md`) and legacy (`.nwd`) projects, plus `flat-*` equivalents for Markdown manuscripts.
- `prose_tools.py`: dialogue-tag and body-beat tics, one-sentence-paragraph habit, named pauses, merge and
  tag patches, combined patch builder, stats.
- `beat_tools.py`: action-beat audit with keep / drop / trim / refine decisions.
- `continuity_tools.py`: per-scene continuity ledger, name variants, end-of-chapter state.
- `init_tracking.py` and the `_edits/` templates (edit log, open issues, style guide, continuity, story notes,
  query and synopsis).
- Bundled fictional example (`examples/`), smoke tests (`tests/`), cross-platform command syntax and a full
  README. Skill instructions no longer contain machine-specific paths.

Maintainer: Swaroop Shenoy (https://github.com/SwaroopShenoy/manuscript-editor-skill)
