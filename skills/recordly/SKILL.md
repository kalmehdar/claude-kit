---
name: recordly
description: "Make a polished screen-recording clip of a website or web app with Recordly: Claude films a scripted walk with Playwright, then writes Recordly's own cursor file and a .recordly project with a zoom on every click, and renders the MP4 or GIF headless (or the user opens it in Recordly to tweak and export). Use when the user says \"record a clip\", \"make a demo clip\", \"screen recording of\", \"a walkthrough video\", \"film the app\", \"a GIF of\", \"Recordly\", or a post, a demo or a release note needs real product footage."
---

# Recordly clips

[Recordly](https://github.com/webadderallorg/Recordly) (AGPL-3.0) is a desktop recorder and editor: auto-zooms, a rendered cursor, a styled frame, MP4 or GIF export. It has no command line, but its two file formats are plain JSON, so Claude prepares the edit and `recordly_clip.py render` (in this folder) turns the project into the finished clip with ffmpeg, no app window. The headless render follows the approach of CLI-Anything's OpenScreen harness (HKUDS/CLI-Anything, Apache-2.0), rewritten for Recordly's format. Use the app only; never copy its AGPL code into your own repos.

Needs: `pip install playwright && playwright install chromium`, and `ffmpeg`/`ffprobe` on PATH. Self-check: `python ~/.claude/skills/recordly/recordly_clip.py --test`.

## The two routes

| Route | Use for | Who does what |
|---|---|---|
| **Scripted (default)** | Marketing pages, demo-account flows, release clips, anything a selector can click | Claude: `record`, then `project`, then `render`. The user: optionally open the `.recordly` in Recordly to tweak and export. |
| **Live** | Things a script can't drive: a phone simulator, a native app, someone talking over it | The user records in Recordly (a window, not the whole screen). Claude can then rewrite the project's zooms and frame by editing the `.recordly` JSON. |

## Scripted route, step by step

1. **Write the walk** as JSON in a new folder, for example `~/Videos/Recordly-clips/<date>-<slug>/walk.json`. Steps:
   - `{"goto": url}`, `{"click": selector}`, `{"hover": selector}`, `{"type": [selector, text]}`, `{"scroll": px}`;
   - each step can carry `"wait": ms`;
   - selectors must be visible: probe the page with Playwright first, then click. Menus that open on a button need the button clicked before their items exist.
2. **Record:** `python ~/.claude/skills/recordly/recordly_clip.py record --steps <dir>/walk.json --out <dir> --name <slug> [--size 1280x800]`. Run it without `-I` if Playwright is a per-user install. It writes `<slug>.mp4` (H.264, 30 fps) and `<slug>.events.json`. Set `RECORDLY_DENY` to URL fragments the walk must refuse, such as links that carry a login token.
3. **Build the Recordly files:** `python ~/.claude/skills/recordly/recordly_clip.py project --video <dir>/<slug>.mp4 --events <dir>/<slug>.events.json [--aspect 16:9|9:16] [--wallpaper '#0e0e0e'] [--offset-ms N]`. It writes:
   - `<slug>.mp4.cursor.json`: Recordly's cursor telemetry v2. Recordly draws the cursor, so a headless page needs no real one.
   - `<slug>.recordly`: project v2, with a zoom of depth 2 from 450 ms before each click to 1.5 s after. Clicks close together merge into one zoom.
4. **Look before going on.** Pull a contact sheet of a few frames (`ffmpeg -i clip.mp4 -vf "select=not(mod(n\,90)),tile=3x2" -frames:v 1 sheet.jpg`) and read it. A wrong page, a cookie banner or an empty state means re-record.
5. **Render headless (default):** `python ~/.claude/skills/recordly/recordly_clip.py render --project <dir>/<slug>.recordly --out <dir>/<slug>-final.mp4 [--format gif]`. It draws the cursor, the eased zooms, trims, the padding and a solid wallpaper. Speed and annotation regions are not rendered; the JSON reply lists them under `not_rendered`. Look at a contact sheet of the output before sending it anywhere.
6. **Or hand over to the app** when the user wants to tweak by hand: give them the folder. They open the `.recordly` in Recordly, check the zooms, and export MP4 or GIF. If the cursor drifts from the clicks, rerun step 3 with `--offset-ms`: the video starts slightly before the first logged event.

## House style

Set your own, once, and keep it in this section. Sensible defaults:

- **Frame:** a solid background in your brand's darkest or lightest colour (hex), padding 6, radius 14, a soft shadow. No gradients or stock wallpapers.
- **Aspect:** 16:9 for websites and LinkedIn, 9:16 for reels and stories.
- **Data:** a public page or a demo account with made-up data only. Never real customers, never production admin screens, never a page holding a credential in its URL.
- **Prices and numbers:** if a clip is for social posts and you do not want prices in them, leave the pricing page out or blur it.

## Never

- Sign in to Recordly, use its cloud sharing, or buy its paid features unless you mean to. Everything here stays local.
- Copy Recordly's AGPL code into a project you do not want under the AGPL.
- Record the whole screen when a window will do: notifications and other apps leak.

## Formats, for editing a project by hand

- **Project (`version: 2`):** `{videoPath, editor:{zoomRegions, trimRegions, speedRegions, annotationRegions, aspectRatio, wallpaper, padding, borderRadius, shadowIntensity, showCursor, ...}}`.
  - A zoom is `{id, startMs, endMs, depth 1-6, focus:{cx,cy in 0..1}, focusSpace:"source", mode:"manual"}`.
  - A trim or speed region is `{id, startMs, endMs[, speed]}`.
  - A hex wallpaper is valid; anything the app does not know falls back to its default image.
- **Cursor file (`version: 2`):** `{samples:[{timeMs, cx, cy, interactionType: move|click|..., mouseButton}]}`, at most an hour at 30 Hz.
- Checked against Recordly's source (`projectPersistence.ts`, `types.ts`, `electron/ipc/cursor/telemetry.ts`). Re-check them after a Recordly upgrade before trusting the formats.

## Lessons

- A looped cursor image is an endless ffmpeg input: without an output duration cap the render never finishes. `render` caps it at the source length.
- A clip is not done until you have looked at frames of the final file and seen the zooms land on the clicks.
