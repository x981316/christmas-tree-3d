#!/usr/bin/env python3
"""Master-quality frame-by-frame renderer: 1920x1080 @ 60fps, CRF 12, slow preset, BT.709 color tags."""
import argparse, pathlib, subprocess, sys, time
from playwright.sync_api import sync_playwright

GPU_ARGS = ["--enable-gpu", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"]


def launch(p):
    for kw in ({}, {"channel": "chrome"}, {"channel": "msedge"}):
        try:
            return p.chromium.launch(headless=True, args=GPU_ARGS, **kw)
        except Exception:
            continue
    sys.exit("No usable Chromium/Chrome browser found")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("out")
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--duration", type=float, default=18.0)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--crf", type=int, default=12)
    a = ap.parse_args()
    W, H = map(int, a.size.lower().split("x"))
    frames = round(a.fps * a.duration)

    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "image2pipe", "-framerate", str(a.fps), "-i", "-",
        "-i", a.audio,
        "-vf", f"setpts=N/({a.fps}*TB),scale=out_color_matrix=bt709,format=yuv420p",
        "-r", str(a.fps),
        "-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf),
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "256k", "-shortest",
        a.out,
    ]

    with sync_playwright() as p:
        browser = launch(p)
        pg = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto(pathlib.Path(a.page).resolve().as_uri())
        pg.wait_for_function("typeof window.render === 'function' && window.ready === true", timeout=60000)
        pg.evaluate("document.fonts ? document.fonts.ready.then(() => true) : true")

        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        t0 = time.time()
        for i in range(frames):
            pg.evaluate("t => window.render(t)", i / a.fps)
            ff.stdin.write(pg.screenshot(type="png"))
            if i and i % max(1, frames // 10) == 0:
                print(f"  {i}/{frames} frames, {time.time() - t0:.0f}s", flush=True)
        browser.close()
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit("ffmpeg failed")
    print(f"{a.out}: {frames} frames, {a.size} @ {a.fps}fps (CRF {a.crf} BT.709), rendered in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
