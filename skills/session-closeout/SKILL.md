---
name: session-closeout
description: "End-of-work upkeep so the next session starts from the truth: the decisions log line, the learning-log entry, the current-priorities line, the waiting-on-you list, the artifact or link registry, notes about people and systems, and memory. Use when the user says \"wrap up\", \"close out\", \"log this\", \"update the logs\", \"we're done\", \"hand this over\", before switching machine, or at the end of any session that changed a decision, a release, a priority or a published page."
---

# Session closeout

Only write what this session actually changed. A closeout that adds nothing is fine; a padded one is noise.

Every file below is append-only, or "replace the line it supersedes". Never delete history: move old lines to an archive folder with the date in its name.

The file names are examples. Use whatever your `CLAUDE.md` names for each job; if it names none, ask once where each should live and record the answer there.

## 1. Decide what changed

List, one line each: decisions made (quote the user's words), things built or verified, pages published, things now waiting on the user, facts about a person, company or machine. Skip anything another record already holds (git history, a PR description).

## 2. Write each to its one home

| What changed | Where | Format |
| --- | --- | --- |
| A decision (the user's, or one they approved) | your decisions log (append) | `[YYYY-MM-DD] DECISION: ... \| REASONING: ... \| CONTEXT: ...`, with the user's words quoted in REASONING |
| Code, a fix, an audit finding, an architecture choice | your learning log (append) | `[YYYY-MM-DD]` title, what changed, why, **what this teaches** in plain language naming the concept, any trade-off |
| What is true now, and the next dated thing | your current-priorities file | Replace the line it supersedes and update its "last updated" stamp. No story of what the session did |
| Something only the user can do | your waiting-on-me list | One dated line with the exact step. Remove items you saw done |
| A published or updated page or artifact | your link registry | Name, link, source file, date published. Only after you opened the link this session and it loaded |
| A lasting fact about a named person, company or machine | that entity's note | One dated line with a source; strike superseded facts, never delete |
| How to work (a correction or a confirmed approach) | memory, plus its index line | One fact per file; update an existing one rather than add a duplicate |

Rules for every line: dates absolute (never "today" or "Friday"), releases named by PR or version, follow your writing-style rules, and never a secret or token value.

If more than one session or machine can edit the same file, re-read its tail right before appending. If another session holds a lock or claim on it, send it your lines instead of writing.

## 3. Publish when it matters to others

- A shared context page or doc that other tools or people read: update it if priorities, decisions or what is built changed, then read it back. It counts only once the read-back matches.
- A big decision (pricing, scope, a commitment to someone) goes wherever your team records decisions, the same day.
- One-way mirrors (for example local notes copied to Notion): sync any tracked file that changed.

## 4. Hand over, if the work continues elsewhere

- Switching machine: write a short brief of where it stands and the next step, somewhere the other machine reads first.
- Mid-task to another session: hand over through a file or branch made for that, never by pushing work in progress to a shared branch.
- Release every lock, claim or hold this session took, including any you asked another session for.

## 5. Report

Say in two or three lines what was written where, and anything you could not write (a file held by another session, a publish that failed its read-back).

When the closeout also needs an update someone else will read (a cofounder, a manager, a client), write it in four bullets: what was asked, what was done, risks or blockers, what more time would buy.
