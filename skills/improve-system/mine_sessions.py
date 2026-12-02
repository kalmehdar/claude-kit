"""Mine Claude Code session transcripts for the improve-system skill.

    python ~/.claude/skills/improve-system/mine_sessions.py [--days 4] [--out PATH] [--skip REGEX]

Reads ~/.claude/projects/*/*.jsonl changed in the last N days (default: since the last run, else 4) and writes a
compact digest: every message you typed (not tool output, hooks or system text), the permission refusals and
tool errors Claude hit, and how often each skill was invoked. The digest goes to the path given (default the
system temp folder), never into a synced or committed folder: it is raw material, and only the written report is kept.
"""
import argparse
import collections
import datetime as dt
import json
import os
import re
import tempfile
from pathlib import Path

PROJECTS = Path.home() / '.claude' / 'projects'
STAMP = Path.home() / '.claude' / 'improve-system-last-run.txt'
NOISE = re.compile(r'^\s*(<system-reminder>|<task-notification>|<command-|<local-command|Caveat:|\[Request interrupted|<scheduled-task|<cross-session|<agent-message|<side-sessions|Another Claude session|\(Re-invocation of /|This session is being continued|You are Claude|You are sorting)')
# Machine-driven sessions (headless jobs, temp scratch, scheduled workspaces) are not you typing; extend with --skip.
SKIP_DEFAULT = r'AppData|scratch|tmp'
HOME_PREFIX = re.compile(r'^[A-Za-z]?-*(Users|home)-[^-]+-')
REFUSAL = re.compile(r'Permission for this|was denied|permission layer|refused by', re.I)


def typed_text(msg):
    """What you typed in one user record, or None for tool results, hooks and system text."""
    c = msg.get('content')
    if isinstance(c, str):
        parts = [c]
    elif isinstance(c, list):
        if any(isinstance(p, dict) and p.get('type') == 'tool_result' for p in c):
            return None
        parts = [p.get('text', '') for p in c if isinstance(p, dict) and p.get('type') == 'text']
    else:
        return None
    text = '\n'.join(p for p in parts if p and not NOISE.match(p)).strip()
    # keep only the human part of a message that carries appended system blocks
    text = re.split(r'\n<system-reminder>', text)[0].strip()
    return text or None


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--days', type=float)
    a.add_argument('--out', default=str(Path(tempfile.gettempdir()) / 'improve-system-digest.md'))
    a.add_argument('--skip', default=SKIP_DEFAULT, help='regex of project folder names to leave out')
    o = a.parse_args()
    since = dt.datetime.now() - dt.timedelta(days=o.days) if o.days else None
    if since is None and STAMP.exists():
        since = dt.datetime.fromisoformat(STAMP.read_text().strip())
    since = since or dt.datetime.now() - dt.timedelta(days=4)

    skip = re.compile(o.skip, re.I) if o.skip else None
    files = [f for f in PROJECTS.glob('*/*.jsonl')
             if dt.datetime.fromtimestamp(f.stat().st_mtime) >= since and not (skip and skip.search(f.parent.name))]
    typed, refusals, errors, skills = [], collections.Counter(), collections.Counter(), collections.Counter()
    for f in sorted(files, key=lambda p: p.stat().st_mtime):
        project = HOME_PREFIX.sub('', f.parent.name).replace('-', '/')[:40]
        with f.open(encoding='utf-8', errors='replace') as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                ts = (r.get('timestamp') or '')[:16]
                if ts and ts < since.isoformat()[:16]:
                    continue
                msg = r.get('message') or {}
                if (r.get('type') == 'user' and not r.get('isSidechain') and not r.get('isMeta')
                        and msg.get('role') == 'user'):
                    t = typed_text(msg)
                    if t:
                        typed.append((ts, project, f.stem[:8], t[:1500]))
                    for p in msg.get('content') if isinstance(msg.get('content'), list) else []:
                        if isinstance(p, dict) and p.get('type') == 'tool_result' and p.get('is_error'):
                            body = json.dumps(p.get('content'))[:300]
                            (refusals if REFUSAL.search(body) else errors)[re.sub(r'\d+', '#', body[:120])] += 1
                if r.get('type') == 'assistant':
                    for p in msg.get('content') or []:
                        if isinstance(p, dict) and p.get('type') == 'tool_use' and p.get('name') == 'Skill':
                            skills[(p.get('input') or {}).get('skill', '?')] += 1

    out = Path(o.out)
    with out.open('w', encoding='utf-8') as w:
        w.write(f'# Session digest since {since:%Y-%m-%d %H:%M}\n\n{len(files)} transcripts, {len(typed)} typed messages.\n\n')
        w.write('## What you typed (oldest first)\n\n')
        for ts, project, sid, t in typed:
            w.write(f'- `{ts}` {project} {sid}: {t}\n')
        w.write('\n## Permission refusals (most frequent)\n\n')
        for k, n in refusals.most_common(25):
            w.write(f'- {n}x {k}\n')
        w.write('\n## Tool errors (most frequent)\n\n')
        for k, n in errors.most_common(25):
            w.write(f'- {n}x {k}\n')
        w.write('\n## Skills used\n\n')
        for k, n in skills.most_common():
            w.write(f'- {n}x {k}\n')
    STAMP.write_text(dt.datetime.now().isoformat(timespec='minutes'))
    print(f'DIGEST {out}\nTRANSCRIPTS {len(files)}\nTYPED {len(typed)}\nREFUSALS {sum(refusals.values())}\nERRORS {sum(errors.values())}')


if __name__ == '__main__':
    main()
