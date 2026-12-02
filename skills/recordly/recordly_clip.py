#!/usr/bin/env python3
"""Recordly clips from a scripted walk.

Playwright films a page headless and logs every cursor move and click. This script turns that log into
Recordly's own files: <video>.cursor.json (its cursor telemetry, v2) and a .recordly project (v2) with a
zoom on each click and a plain frame. Open the project in Recordly and export MP4 or GIF, or render it
headless with `render`. Recordly draws its cursor from the telemetry, because a headless page has no OS cursor.

    recordly_clip.py record --steps walk.json --out DIR [--size 1280x800] [--name clip]
    recordly_clip.py project --video DIR/clip.mp4 --events DIR/clip.events.json [--aspect 16:9] [--wallpaper '#0e0e0e']
    recordly_clip.py render --project DIR/clip.recordly --out DIR/clip-final.mp4 [--format mp4|gif]
    recordly_clip.py --test

walk.json is a list of steps: {"goto": url} {"click": selector} {"hover": selector} {"type": [selector, text]}
{"scroll": px} {"wait": ms}. Record a public page or a demo account only, never real users' data.
Set RECORDLY_DENY to comma-separated URL fragments the walk must refuse (for example links that carry a
login token): `RECORDLY_DENY="/invite/,token=" recordly_clip.py record ...`.
"""
import json, os, subprocess, sys, time

ZOOM_LEAD_MS, ZOOM_HOLD_MS, ZOOM_DEPTH = 450, 1500, 2
DENY = [d for d in os.environ.get("RECORDLY_DENY", "").split(",") if d]


def build_cursor(events, width, height):
    """Recordly cursor telemetry v2: {version, samples:[{timeMs, cx, cy, interactionType}]}, cx/cy in 0..1."""
    clamp = lambda v: max(0.0, min(1.0, v))
    samples = []
    for e in events:
        s = {"timeMs": max(0, int(e["tMs"])), "cx": round(clamp(e["x"] / width), 5), "cy": round(clamp(e["y"] / height), 5),
             "interactionType": e.get("type", "move")}
        if s["interactionType"] == "click":
            s["mouseButton"] = 1
        samples.append(s)
    samples.sort(key=lambda s: s["timeMs"])
    return {"version": 2, "samples": samples}


def build_zooms(events, width, height, duration_ms):
    """One manual zoom per click, merged when two clicks are close, never past the end of the video."""
    zooms = []
    for e in sorted((e for e in events if e.get("type") == "click"), key=lambda e: e["tMs"]):
        start = max(0, int(e["tMs"]) - ZOOM_LEAD_MS)
        end = min(duration_ms, int(e["tMs"]) + ZOOM_HOLD_MS)
        focus = {"cx": round(e["x"] / width, 4), "cy": round(e["y"] / height, 4)}
        if zooms and start <= zooms[-1]["endMs"]:
            zooms[-1]["endMs"] = max(zooms[-1]["endMs"], end)
            continue
        if end > start:
            zooms.append({"id": f"zoom-{len(zooms) + 1}", "startMs": start, "endMs": end, "depth": ZOOM_DEPTH,
                          "focus": focus, "focusSpace": "source", "mode": "manual"})
    return zooms


def build_project(video_path, events, width, height, duration_ms, aspect="16:9", wallpaper="#0e0e0e"):
    """Recordly project v2 ({version, videoPath, editor}); only fields its normalizer reads."""
    return {"version": 2, "videoPath": video_path, "editor": {
        "zoomRegions": build_zooms(events, width, height, duration_ms), "trimRegions": [], "speedRegions": [],
        "annotationRegions": [], "aspectRatio": aspect, "wallpaper": wallpaper, "padding": 6, "borderRadius": 14,
        "shadowIntensity": 0.4, "showCursor": True, "cursorClickBounce": True, "connectZooms": True}}


def video_duration_ms(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout.strip()
    return int(float(out) * 1000)


def record(steps_path, out_dir, size="1280x800", name="clip"):
    from playwright.sync_api import sync_playwright
    w, h = (int(v) for v in size.split("x"))
    steps = json.load(open(steps_path, encoding="utf-8"))
    os.makedirs(out_dir, exist_ok=True)
    events, pos = [], [w / 2, h / 2]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": w, "height": h}, record_video_dir=out_dir,
                                  record_video_size={"width": w, "height": h})
        page = ctx.new_page()
        t0 = time.monotonic()  # the video starts with the page; any offset is fixed later with --offset-ms
        now = lambda: int((time.monotonic() - t0) * 1000)

        def glide(x, y, steps=24):
            for i in range(1, steps + 1):
                cx, cy = pos[0] + (x - pos[0]) * i / steps, pos[1] + (y - pos[1]) * i / steps
                page.mouse.move(cx, cy)
                events.append({"tMs": now(), "x": cx, "y": cy, "type": "move"})
                page.wait_for_timeout(16)
            pos[:] = [x, y]

        def centre(selector):
            el = page.locator(selector).first
            el.scroll_into_view_if_needed()
            b = el.bounding_box()
            return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2

        for s in steps:
            if "goto" in s:
                if any(d in s["goto"] for d in DENY):
                    raise SystemExit(f"refused: {s['goto']} matches RECORDLY_DENY")
                page.goto(s["goto"], wait_until="networkidle")
            elif "click" in s or "hover" in s:
                x, y = centre(s.get("click") or s["hover"])
                glide(x, y)
                if "click" in s:
                    events.append({"tMs": now(), "x": x, "y": y, "type": "click"})
                    page.mouse.click(x, y)
            elif "type" in s:
                sel, text = s["type"]
                x, y = centre(sel)
                glide(x, y)
                events.append({"tMs": now(), "x": x, "y": y, "type": "click"})
                page.mouse.click(x, y)
                page.keyboard.type(text, delay=60)
            elif "scroll" in s:
                page.mouse.wheel(0, s["scroll"])
            page.wait_for_timeout(s.get("wait", 700))
        video = page.video.path()
        ctx.close()
        browser.close()
    mp4 = os.path.join(out_dir, f"{name}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-r", "30", mp4], check=True)
    os.remove(video)
    json.dump({"width": w, "height": h, "events": events}, open(os.path.join(out_dir, f"{name}.events.json"), "w"))
    return mp4


def project(video, events_path, aspect, wallpaper, offset_ms=0):
    log = json.load(open(events_path, encoding="utf-8"))
    events = [{**e, "tMs": e["tMs"] + offset_ms} for e in log["events"]]
    w, h = log["width"], log["height"]
    video = os.path.abspath(video)
    json.dump(build_cursor(events, w, h), open(video + ".cursor.json", "w"), indent=2)
    proj = os.path.splitext(video)[0] + ".recordly"
    json.dump(build_project(video, events, w, h, video_duration_ms(video), aspect, wallpaper), open(proj, "w"), indent=2)
    return proj


# ---- Headless render, no app window -------------------------------------------------------------------
# Approach after CLI-Anything's OpenScreen harness (HKUDS/CLI-Anything@34f5195, Apache-2.0): read the
# project JSON and let ffmpeg do the work, no app window. Rewritten for Recordly's own format, with eased
# zooms that pan to the click, the cursor drawn from <video>.cursor.json, trims, and a solid hex frame.
# ponytail: speed regions, rounded corners, shadows and annotations are not rendered (Recordly's app
# does those); add them if a clip needs them.
ZOOM_SCALE = {1: 1.25, 2: 1.5, 3: 1.8, 4: 2.2, 5: 3.5, 6: 5.0}       # OpenScreen harness's depth table
ASPECT = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350), "4:3": (1440, 1080)}
RAMP_S = 0.45
CURSOR_PNG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cursor.png")


def zoom_exprs(zooms):
    """ffmpeg expressions in t for the zoom factor and the focus point, eased in and out of each region."""
    def weight(z):
        s, e = z["startMs"] / 1000, z["endMs"] / 1000
        x = f"min(clip((t-{s:.3f})/{RAMP_S},0,1),clip(({e:.3f}-t)/{RAMP_S},0,1))"
        return f"({x})*({x})*(3-2*({x}))"                                     # smoothstep
    if not zooms:
        return "1", "0.5", "0.5"
    w = [weight(z) for z in zooms]
    zf = "1+" + "+".join(f"{ZOOM_SCALE.get(int(z.get('depth', 2)), 1.5) - 1:.3f}*{wi}" for z, wi in zip(zooms, w))
    fx = "0.5+" + "+".join(f"{z['focus']['cx'] - 0.5:.4f}*{wi}" for z, wi in zip(zooms, w))
    fy = "0.5+" + "+".join(f"{z['focus']['cy'] - 0.5:.4f}*{wi}" for z, wi in zip(zooms, w))
    return zf, fx, fy


def cursor_cmds(samples, src_w, src_h):
    """sendcmd lines that move the cursor overlay; its tip is the image's top-left corner."""
    return "\n".join(f"{s['timeMs'] / 1000:.3f} overlay@cursor x {s['cx'] * src_w:.1f}, overlay@cursor y {s['cy'] * src_h:.1f};"
                     for s in samples)


def render(project_path, out_path, fmt="mp4"):
    p = json.load(open(project_path, encoding="utf-8"))
    video, ed = p["videoPath"], p.get("editor", {})
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=width,height:format=duration", "-of", "json", video],
                                      capture_output=True, text=True, check=True).stdout)
    dur = float(probe["format"]["duration"])
    probe = probe["streams"][0]
    sw, sh = probe["width"], probe["height"]
    ow, oh = ASPECT.get(ed.get("aspectRatio", "16:9"), (1920, 1080))
    pad = max(0, min(40, float(ed.get("padding", 6)))) / 100
    vw, vh = int(ow * (1 - 2 * pad)), int(oh * (1 - 2 * pad))
    if vw / vh > sw / sh:
        vw = int(vh * sw / sh)
    else:
        vh = int(vw * sh / sw)
    vw, vh = vw - vw % 2, vh - vh % 2
    bg = ed.get("wallpaper", "#0e0e0e")
    bg = bg if isinstance(bg, str) and bg.startswith("#") and len(bg) in (4, 7) else "#0e0e0e"
    zf, fx, fy = zoom_exprs(ed.get("zoomRegions", []))
    trims = ed.get("trimRegions", [])
    tmp = os.path.splitext(out_path)[0] + ".cursor-cmds.txt"
    cpath = video + ".cursor.json"
    samples = json.load(open(cpath, encoding="utf-8"))["samples"] if (ed.get("showCursor", True) and os.path.exists(cpath)) else []
    inputs = ["-i", video]
    chain = "[0:v]"
    if samples:
        open(tmp, "w", encoding="utf-8").write(cursor_cmds(samples, sw, sh))
        inputs += ["-loop", "1", "-i", CURSOR_PNG]
        cmdfile = tmp.replace("\\", "/").replace(":", "\\:")
        chain = f"[1:v]format=rgba[cur];[0:v]sendcmd=f='{cmdfile}'[sv];[sv][cur]overlay@cursor=x=-100:y=-100:shortest=1[wc];[wc]"
    sel = ""
    if trims:
        keep = "*".join(f"not(between(t,{t['startMs'] / 1000:.3f},{t['endMs'] / 1000:.3f}))" for t in trims)
        sel = f",select='{keep}',setpts=N/FRAME_RATE/TB"
    # zoompan re-evaluates per frame (crop sizes its window once); `it` is the input time in seconds
    zf, fx, fy = (e.replace("t-", "it-").replace("-t)", "-it)") for e in (zf, fx, fy))
    crop = (f"zoompan=z='{zf}':x='clip(({fx})*iw-iw/zoom/2,0,iw-iw/zoom)':"
            f"y='clip(({fy})*ih-ih/zoom/2,0,ih-ih/zoom)':d=1:s={sw}x{sh}:fps=30")
    graph = (f"{chain}{crop},scale={vw}:{vh}:flags=lanczos,setsar=1{sel},"
             f"pad={ow}:{oh}:(ow-iw)/2:(oh-ih)/2:color={bg},fps=30,format=yuv420p")
    if fmt == "gif":
        graph = graph.replace(",format=yuv420p", f",scale={ow // 2}:-2,split[a][b];[a]palettegen[p];[b][p]paletteuse")
    # -t: the looped cursor image is an endless input; without a cap the render never ends
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", graph, "-an", "-t", f"{dur:.3f}"]
    cmd += ["-c:v", "libx264", "-crf", "18", "-movflags", "+faststart"] if fmt == "mp4" else []
    subprocess.run(cmd + [out_path], check=True)
    if samples:
        os.remove(tmp)
    return {"output": os.path.abspath(out_path), "size": [ow, oh], "zooms": len(ed.get("zoomRegions", [])),
            "trims": len(trims), "cursor_samples": len(samples),
            "not_rendered": [k for k in ("speedRegions", "annotationRegions") if ed.get(k)]}


def test():
    ev = [{"tMs": 0, "x": 640, "y": 400}, {"tMs": 1000, "x": 1280, "y": 0, "type": "click"},
          {"tMs": 1500, "x": 100, "y": 80, "type": "click"}, {"tMs": 6000, "x": 1400, "y": -5, "type": "click"}]
    c = build_cursor(ev, 1280, 800)
    assert c["version"] == 2 and c["samples"][0]["cx"] == 0.5 and c["samples"][1]["mouseButton"] == 1
    assert c["samples"][3]["cx"] == 1.0 and c["samples"][3]["cy"] == 0.0          # clamped into the frame
    z = build_zooms(ev, 1280, 800, 6500)
    assert len(z) == 2, z                                                       # 1000 and 1500 merge into one
    assert z[0]["startMs"] == 550 and z[0]["endMs"] == 3000 and z[1]["endMs"] == 6500, z
    p = build_project("C:/v.mp4", ev, 1280, 800, 6500)
    assert p["version"] == 2 and p["videoPath"] and p["editor"]["aspectRatio"] == "16:9"
    zf, fx, fy = zoom_exprs(z)
    assert zf.startswith("1+0.500*") and zf.count("smooth") == 0 and "clip((t-0.550)" in zf and fx.startswith("0.5+0.5000*")
    assert zoom_exprs([]) == ("1", "0.5", "0.5")
    assert cursor_cmds([{"timeMs": 1500, "cx": 0.5, "cy": 0.25}], 1280, 800) == "1.500 overlay@cursor x 640.0, overlay@cursor y 200.0;"
    print("recordly_clip self-check ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if a == ["--test"]:
        test()
    elif a[:1] == ["record"]:
        print(record(opt("--steps"), opt("--out"), opt("--size", "1280x800"), opt("--name", "clip")))
    elif a[:1] == ["render"]:
        print(json.dumps(render(opt("--project"), opt("--out"), opt("--format", "mp4")), indent=2))
    elif a[:1] == ["project"]:
        print(project(opt("--video"), opt("--events"), opt("--aspect", "16:9"), opt("--wallpaper", "#0e0e0e"),
                      int(opt("--offset-ms", "0"))))
    else:
        print(__doc__)
