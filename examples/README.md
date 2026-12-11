# Walkthrough: one edit, start to finish

This takes about five minutes and uses the fictional novel *The Lantern Keeper*. Everything runs on a copy,
so you cannot hurt the original. Replace `python` with `python3` if that is what your system calls it.

## 0. Copy the example

```
cp -r examples/lantern-keeper /tmp/lantern-keeper      # Windows: Copy-Item -Recurse examples\lantern-keeper $env:TEMP\lantern-keeper
```

## 1. See what is in the project

```
$ python toolkit/nw_tool.py list /tmp/lantern-keeper
c1d2e3f4a5b62  NOVEL      DOCUMENT       0w  Title Page
d1e2f3a4b5c63  NOVEL      DOCUMENT     256w  Chapter 1
e1f2a3b4c5d64  NOVEL      DOCUMENT     216w  Chapter 2
f1a2b3c4d5e65  NOVEL      DOCUMENT     180w  Chapter 3
```

The first column is each document's handle (used for writing); the title is used for reading.

## 2. Mechanical lint

```
$ python toolkit/nw_tool.py lint /tmp/lantern-keeper "Chapter 1"
--- 5 lint hit(s) in [d1e2f3a4b5c63] Chapter 1 ---
9:2  straight-apostrophe  “I'm not the supply boat,” the stranger replied.
13:1  straight-double-quote  "Then who are you?"
13:19  straight-double-quote  "Then who are you?"
21:1  doubled-word  The the wind pushed at the shutters. Down on the rocks the sea made its slow, patient noise.
23:52  triple-dot-ellipsis  “Come in,” Mara said at last. “Don’t touch the lens...”
```

Five planted problems: two straight quotes and an apostrophe pasted in, a doubled word (`The the`) and a
three-dot ellipsis. Lint only reports; it never changes the text.

## 3. Pull the chapter and check the prose habits

```
$ python toolkit/nw_tool.py get /tmp/lantern-keeper "Chapter 1" --out ch1.txt
python toolkit/prose_tools.py tics ch1.txt
== Dialogue tags (4 found, 15.7/1k words) ==
  said           4  (100%)

== Body-beat / adverb tics ==
  nodded                                   3  (11.8/1k)
  for a moment                             1  (3.9/1k)

== Repeated sentence openers ==
  none notable
```

```
$ python toolkit/beat_tools.py beats ch1.txt
beats: 6 (23.5/1k words)   standalone beat paragraphs: 0   dialogue lines carrying a beat: 0/9

REPEATED STOCK BEATS (keep the best one or two; refine or drop the rest):
  'nodded' x3: B3 B4 B5

DENSE EXCHANGES (a beat after nearly every line - most beats there slow the rhythm):
  none

CANDIDATES (>= 2 distinct flags): 3 of 6 beats; the rest are left alone by default

B3    para 10   [head] 'nodded'  repeat x3; chain
      BEAT: He nodded.
...
```

```
$ python toolkit/prose_tools.py pauses ch1.txt
[1] para 9  "for a moment"
     before: “I was told the same thing about the weather.”
     HERE:   He nodded. She nodded back, and for a moment neither of them said anything at all.
     after:  The the wind pushed at the shutters. Down on the rocks the sea made its slow, patient noise.

1 named pause(s), 3.9/1k words
```

`nodded` and `glanced` each appear three times in a 250-word chapter, and one pause is named (`for a moment`).
These are prompts for judgement, not verdicts. The skill reads them in context before proposing anything.

## 4. Continuity across chapters

```
$ python toolkit/continuity_tools.py ledger ch1.txt ch2.txt --brief
FLAGS (1) - each is a question for the editor, not a verdict:
  - NAME Teo (3) vs Theo (2): variant or nickname - confirm intended; rarer form 'Theo' first seen 1. The Light at Harrow Point / scene 1
```

The hero is `Theo` in chapter 1 and `Teo` in chapter 2. The ledger asks; you answer (typo, or an intended
nickname recorded with `--known "Theo=Teo"`).

## 5. Propose, approve, then validate the patch

The skill shows you a proposal (old to new, with a reason each). Once you approve, the fixes live in a patch file;
the one for this walkthrough is `examples/lantern-keeper-chapter1-fixes.json`:

```json
[
  {
    "old": "“I'm not the supply boat,” the stranger replied.",
    "new": "“I’m not the supply boat,” the stranger replied."
  },
  {
    "old": "\"Then who are you?\"",
    "new": "“Then who are you?”"
  },
  {
    "old": "The the wind",
    "new": "The wind"
  },
  {
    "old": "Don’t touch the lens...”",
    "new": "Don’t touch the lens…”"
  }
]
```

```
$ python toolkit/nw_tool.py patch /tmp/lantern-keeper d1e2f3a4b5c63 fixes.json --dry-run
Dry run OK: all 4 patch(es) match cleanly against [d1e2f3a4b5c63] Chapter 1
```

## 6. Merge (novelWriter must be closed)

```
$ python toolkit/nw_tool.py patch /tmp/lantern-keeper d1e2f3a4b5c63 fixes.json
Applied 4 patch(es) to [d1e2f3a4b5c63] Chapter 1
Backup saved: /tmp/lantern-keeper/_edits/backups/20261211_183318__d1e2f3a4b5c63.md
Reminder: open the project in novelWriter and let it re-index before editing there.
```

```
$ python toolkit/nw_tool.py lint /tmp/lantern-keeper "Chapter 1"
No lint hits in [d1e2f3a4b5c63] Chapter 1
```

A timestamped copy of the original is in `_edits/backups/`. To prove the lock rule, create an empty file named
`nwProject.lock` in the project and run the patch again: it refuses and writes nothing.

## 7. Log the pass

```
$ python toolkit/init_tracking.py /tmp/lantern-keeper "The Lantern Keeper"      # first time only
python toolkit/nw_tool.py log-append /tmp/lantern-keeper/_edits/edit_log.md row.md
Appended 1 line(s) to /tmp/lantern-keeper/_edits/edit_log.md
```

## Same thing for a Markdown file

Every command has a `flat-` twin that takes the file and a heading substring instead of a project and a handle:

```
python toolkit/nw_tool.py flat-list examples/lantern-keeper-flat.md
python toolkit/nw_tool.py flat-get  examples/lantern-keeper-flat.md "A Second Keeper" --out ch2.txt
python toolkit/nw_tool.py flat-patch examples/lantern-keeper-flat.md "The Light at Harrow Point" fixes.json --dry-run
```
