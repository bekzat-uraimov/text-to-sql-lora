"""Record docs/index.html as docs/demo.gif. Needs playwright and ffmpeg."""
import subprocess
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent.parent
FPS = 10
SHOTS = [(0, 6.6), (1, 7.6), (6, 6.2)]   # (question number, seconds): two wins, one failure

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1000, "height": 1100}, reduced_motion="reduce")
    page.goto((ROOT / "docs" / "index.html").as_uri())
    box = page.locator("#demo").bounding_box()
    n = 0
    for i, seconds in SHOTS:
        for f in range(int(seconds * FPS)):
            page.evaluate("([i, t]) => draw(ANSWERS[i], t)", [i, f * 1000 / FPS])
            page.screenshot(path=f"{tmp}/{n:04}.png", clip=box)
            n += 1
    browser.close()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/%04d.png", "-vf",
                    "split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none:diff_mode=rectangle",
                    str(ROOT / "docs" / "demo.gif")], check=True)
