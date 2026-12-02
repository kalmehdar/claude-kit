# Claude kit

Khalid's Claude Code setup, with everything personal taken out: 147 skills, 14 agents, the 3D printing skills (tools in [claude-3d-printing](https://github.com/kalmehdar/claude-3d-printing)), the plugins and MCP servers he uses, a writing-style rules file, a skill-gate hook, and a template for your own `CLAUDE.md`.

## Install

You need Claude Code installed first (https://claude.com/claude-code).

**Mac or Linux**

```bash
git clone https://github.com/kalmehdar/claude-kit.git
mkdir -p ~/.claude/skills ~/.claude/agents
cp -R claude-kit/skills/* ~/.claude/skills/
cp -R claude-kit/agents/* ~/.claude/agents/
```

**Windows (Git Bash)**: the same commands work. In PowerShell:

```powershell
git clone https://github.com/kalmehdar/claude-kit.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills","$HOME\.claude\agents" | Out-Null
Copy-Item -Recurse -Force claude-kit\skills\* "$HOME\.claude\skills\"
Copy-Item -Recurse -Force claude-kit\agents\* "$HOME\.claude\agents\"
```

Restart Claude Code. Skills load when a request matches their description, or by name (`/humanizer`). Copying over a skill you already have replaces it.

To update later: `git pull` in `claude-kit`, then copy again.

## What's in it

| Folder | What it is |
| --- | --- |
| `skills/` | One folder per skill, each with its licence file. `SOURCES.md` says where each came from and what was removed. |
| `agents/` | Subagent definitions: 3D work (`agents/3d/`) and startup roles such as CTO, product manager and finance lead (`agents/personas/`). |
| `3d-printing/` | A pointer: the 3D printing tools and examples live in [claude-3d-printing](https://github.com/kalmehdar/claude-3d-printing). |
| `rules/writing-style.md` | Rules that stop Claude's writing sounding like AI. Copy to `~/.claude/rules/` or paste into your `CLAUDE.md`. |
| `hooks/` | The skill gate: makes Claude load the right skill before certain jobs. See below. |
| `CLAUDE-template.md` | How Khalid structures his `CLAUDE.md`, with the personal parts blanked. Copy it to `~/.claude/CLAUDE.md` and fill it in. |

Some skills are worth starting with:

| Skill | Use it for |
| --- | --- |
| `humanizer` | Rewrites text so it doesn't read like AI wrote it |
| `brainstorming` | Talks through a feature before any code is written |
| `never-get-hacked`, `security-audit` | A quick pre-deploy security sweep, and a deep review |
| `frontend-design`, `hallmark`, `taste-skill` | Web pages that look designed |
| `webapp-testing` | Testing a local web app with Playwright |
| `council-this` | Five agents argue a big decision, then one report with a recommendation |
| `pdf-ops` | Merge, split, redact, compress, fill and build PDFs without a PDF editor |
| `review` | Checks work against the project's own rules and says honestly what was tested |
| `evidence-bank` | Every claim on a CV or application cites a source you banked; copy its `TEMPLATE.md` to `~/.claude/evidence-bank.md` first |
| `pre-launch-check` | Ten legal and money checks before a product goes public |
| `reel-extract`, `learn-from-video` | Turn an Instagram reel, a TikTok or a tutorial video into a Claude skill |
| `session-closeout`, `improve-system` | End a session with every fact in one home, and mine past sessions for rules worth adding |
| `hyperframes` | Make videos from HTML |

`media-use` and the hyperframes skills send anonymous usage data to their makers by default. Set `HYPERFRAMES_NO_TELEMETRY=1` (or `DO_NOT_TRACK=1`) to turn it off.
| `caveman` | Much shorter answers, when you ask for them |
| `3d-print-designer` | Designs printable parts in OpenSCAD with FDM rules, then checks them; tools in claude-3d-printing |
| `cli-anything-drawio`, `cli-anything-libreoffice` | Diagrams and office documents from the command line (each needs its CLI-Anything harness installed) |

## The skill gate (optional)

`hooks/skill-gate.py` blocks a tool call until Claude has loaded the matching skill, for example `pdf-ops` before touching a PDF or `dataviz` before drawing a chart. The gates are in `hooks/skill-gates.json`; add your own. It fails open, so a broken gate never stops work, and `SKILL_GATE_OFF=1` turns it off.

To turn it on, copy `hooks/` to `~/.claude/hooks/`, then add this to `~/.claude/settings.json` (change `python3` to `python` on Windows):

```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Write|Edit|MultiEdit|Bash|Artifact",
        "hooks": [{ "type": "command", "command": "python3 ~/.claude/hooks/skill-gate.py" }] }
    ]
  }
}
```

Check it works: `python3 ~/.claude/hooks/test_skill_gate.py`.

## Plugins

Install these from inside Claude Code with `/plugin`. Add the marketplace first, then the plugin.

| Plugin | Marketplace |
| --- | --- |
| `ponytail` (keeps code minimal) | `DietrichGebert/ponytail` |
| `chrome-devtools-mcp`, `discord`, `aikido` | `anthropics/claude-plugins-official` |
| `cloudflare` | `cloudflare/skills` |
| `hyperframes` (HTML to video) | `heygen-com/hyperframes` |
| `claude-hud` (status line) | `jarrodwatts/claude-hud` |
| `pmo`, `security`, `legal-risk`, `revenue`, `executive`, `customer-experience`, `it-operations`, finance | `cbrock84/headcount` |

## MCP servers

Only one is public and needs no account: Front-End Checklist.

```bash
claude mcp add --transport http frontend-checklist https://mcp.frontendchecklist.io/mcp
```

Khalid also uses Notion, Google Drive, Google Calendar, Figma and Vercel through Claude's own connectors (claude.ai, Settings, Connectors). Sign in with your own accounts.

## Not included

- Khalid's `CLAUDE.md`, context files, memory and notes: they're personal.
- His own skills about his CV, uni, KeyProof, Bygild and his machines.
- Any API key, password or login. Never paste a key into a chat with Claude or commit one to a repo.
