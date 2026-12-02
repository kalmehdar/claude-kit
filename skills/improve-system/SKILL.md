---
name: improve-system
description: Mines your recent Claude Code sessions for what went wrong and what keeps repeating, then proposes rules, memories, new skills and automations, applying none without your yes. Use when the user says "improve the system", "/improve-system", "what am I doing wrong with Claude", "what skills should I build", "mine my sessions", or on a scheduled run.
---

# Improve the system (from the session transcripts)

Claude Code keeps every session as a transcript on disk. Read together, they are a record of every correction you had to make and every request you typed more than once. This skill turns that record into a short list of changes, and applies only the ones you approve.

## 1. Mine

```bash
python ~/.claude/skills/improve-system/mine_sessions.py            # since the last run, else the last 4 days
python ~/.claude/skills/improve-system/mine_sessions.py --days 7   # a set window
```

It reads `~/.claude/projects/*/*.jsonl` and writes a digest to the system temp folder (never a synced or committed folder): everything you typed in your own sessions, the most frequent permission refusals and tool errors, and how often each skill ran. Tool output, hooks, scheduled prompts and messages between sessions are left out. Use `--skip REGEX` to leave out project folders that belong to headless or scheduled jobs, since those are not you typing. It records the run time in `~/.claude/improve-system-last-run.txt`, so pass `--days` when you only want to test it.

Read the whole digest.

## 2. Find, in this order

1. **Corrections.** Where you had to say something twice, said "no", "wrong", "that's not it", pushed back on a result, or asked again for something already reported as done. For each: what Claude did, what you wanted, and the rule that would have prevented it. Check your `CLAUDE.md`, any rules files and the memory index first: if a rule already exists and was broken, the finding is "rule exists, not followed", not a new rule.
2. **Repeated asks.** The same request in three or more sessions. Each is a skill or automation candidate. A phrase you type at the end of almost every turn ("keep going", "ask me everything at once") means a default is wrong: what would make it unnecessary?
3. **Refusals and errors that recur.** A permission rule worth proposing (through `/fewer-permission-prompts` or your settings, never edited from here), a tool trap worth a memory, or a script bug.
4. **Context gaps.** Facts you had to supply that should already have been in your context files or memory.
5. **Automations.** Work you did by hand, or watched Claude do step by step, that a scheduled task, a script or a hook could run.

Skip anything that only matters to one session. Fewer, stronger findings beat a long list.

## 3. Report

Write the report to your notes folder as `improve-system/<YYYY-MM-DD>.md`: one table per section above, each row with its evidence (session id and date, quoted in a few words), the proposed change and where it would live. Never quote a secret, a token, a customer's details or anything from private mail into the report.

Then ask, with one multiple-choice question per change worth making, recommendation first.

## 4. Apply only what the user says yes to

- A rule goes in the narrowest place that will be read when it matters (`CLAUDE.md`, a rules file, a skill, or a memory). The story of why goes in your decisions log, not the rule. Prune the rule it supersedes.
- A new skill gets its own folder and one real test run before it counts as done.
- An automation is a scheduled task or script, draft-only unless the user says otherwise.
- Never edit permission settings, hooks or the global `CLAUDE.md` from this skill; propose them.

Log one line for the run in your decisions log: how many sessions and messages were read, how many changes were applied.
