---
name: evidence-bank
description: "Grounds every claim about the user in sourced evidence and matches a job description against real experience without inventing any. Use when writing or reviewing a CV, cover letter, application answer, LinkedIn post or interview answer, or when the user asks \"can I say this\", \"am I qualified for this\" or \"what have I got for this requirement\"."
---

# Evidence bank

The store is `~/.claude/evidence-bank.md` (copy `TEMPLATE.md` from this folder there on first use, then fill it in with the user). Read it before writing a single claim about the user.

The failure this prevents is rarely a deliberate lie. It is drift: a 2:1 that becomes a First after three rewrites, a booked exam that becomes a held certificate, a side project that picks up customers in the retelling.

## The one rule

**Every claim traces to an entry, by ID. If it has no entry, it does not get written.**

Not "soften it", not "phrase it carefully". When evidence is missing, say so and ask the user: they usually have the fact and it just isn't banked yet.

## Status

| Status | May be written as |
| --- | --- |
| `VERIFIED` | A fact (there is a document, result, link or reference behind it) |
| `SELF` | The user's own account: "I built", "I ran", never "recognised for" |
| `PLANNED` | **Only** "working towards X, sitting <date>" |
| `RETIRED` | Nothing |

**Writing a `PLANNED` entry as an achievement is a fabricated credential.** On an application to a firm that runs background checks, that ends the application.

## Tailoring against a job description

Do this in order. The order is what stops invention.

1. **Extract the requirements.** List what the job description asks for, in its own words, one line each. Split essential from desirable if it does.
2. **Match each requirement to evidence, by ID:**

   | Requirement (their words) | Evidence | ID | Strength |
   | --- | --- | --- | --- |
   | Stakeholder communication | Two years customer-facing retail | EMP-1 | Weak, generic |
   | Azure fundamentals | Booked, not held | PLN-1 | None yet |

3. **Say plainly what has no evidence.** A requirement with no match is information, not a gap to fill with adjacent-sounding experience. It tells the user whether to apply, what to say in the gap question, and what to go and get.
4. **Only then write.** Every bullet comes from a matched row. Where a bullet merges two entries, cite both.
5. **Show the sources back.** End with the ID for each bullet so the user can check every claim in one look.

Lead with the entries most relevant to the role, not the most impressive ones. Generic transferable skills are true and weak; use them only when nothing better covers a requirement, because they crowd out the things nobody else applying has.

## Recurring traps

Watch for these on every pass. Each is a claim that sounds true and drifts.

- **The rounded-up grade.** An overall grade with a few higher module marks is still the overall grade. Never write a phrasing that lets a reader infer the higher result.
- **The implied customer.** "Pre-revenue" and "building towards our first users" are accurate for a project with no paying users. Any wording that implies customers, revenue or adoption is not.
- **The contested number.** When two of your own files disagree on a count (documents signed, users, uptime), write the claim without the number until someone checks the source and settles it.
- **The partial skill.** Speaking a language is not writing it professionally; reading a codebase is not having built it. Bank the exact level and write that level.
- **Figures typed from memory.** Prices, dates and numbers come from their source file or document each time, never retyped from an earlier draft.

## Interview practice

Build answers from banked entries: situation, what the user did, what happened, what changed as a result. Score each answer bluntly:

- Is every fact in it banked?
- Does it answer the question asked, or an easier neighbouring one?
- Is there a result, or does it stop at activity?
- Under sixty seconds spoken?

**Never produce live interview help**, in-ear prompting, or anything meant to be read during an assessment. Practice and self-review only.

## Audit every output, not just the one you edited

One source often builds several files: a CV script with per-employer variants, a cover letter in three versions, the same bio on four sites. Fixing the source and rebuilding the default file leaves every other variant carrying the old claim.

After any correction:

1. Rebuild **every** variant, each with the flags it was built with. Check how the build script takes its options: a script that reads command-line flags silently ignores the same setting passed as an environment variable, and quietly rebuilds the default file instead. Read the output path it prints.
2. Extract the text of **every** produced file (PDF included) and check the old claim is gone from all of them. Reading the produced file is the check; reading the script is not, because the script can be right while a stale file sits beside it.
3. Older files the build no longer produces are superseded, not fixed. Do not send them; ask the user before archiving or moving anything in their personal folders.

## When something changes

Add the entry straight away, with its source and status. Then:

- If a `PLANNED` entry became `VERIFIED`, find every CV and draft that still says "working towards" and fix them all, not just the one in front of you. Re-read the produced PDFs, not only their source.
- If something stopped being true, mark it `RETIRED` with the date and reason. Never delete it: a claim made in last month's application has to stay explicable.

## Related

Any skill or agent that writes about the user (CV, cover letter, application answers, LinkedIn, interview prep) should draw from the bank rather than from general notes or memory. Notes are where facts live for the assistant; the bank is where they live **with a status and a source**, which is what an application needs.
