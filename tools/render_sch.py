#!/usr/bin/env python3
"""Render a KiCad schematic to a cropped, readable PNG (kicad-cli SVG -> headless chromium -> crop to the drawing).

  python3 tools/render_sch.py file.kicad_sch out.png [--scale 8] [--pad 6]

--scale is pixels per mm of sheet (A4 is 297 x 210 mm). Needs kicad-cli, chromium and Pillow."""
import argparse, os, re, subprocess, sys, tempfile
from PIL import Image, ImageChops


def render(sch, out, scale=8, pad=6):
    tmp = tempfile.mkdtemp()
    r = subprocess.run(["kicad-cli", "sch", "export", "svg", "--no-background-color", "--exclude-drawing-sheet", "-o", tmp, sch],
                       capture_output=True, text=True)
    svgs = [f for f in os.listdir(tmp) if f.endswith(".svg")]
    if r.returncode or not svgs:
        sys.exit("kicad-cli svg export failed: " + r.stdout + r.stderr)
    svg = os.path.join(tmp, svgs[0])
    t = open(svg).read()
    m = re.search(r'width="([\d.]+)mm" height="([\d.]+)mm" viewBox="[^"]*"', t)
    w, h = float(m.group(1)), float(m.group(2))
    t = t.replace(m.group(0), 'width="100%%" height="100%%" viewBox="0 0 %g %g" preserveAspectRatio="xMidYMid meet"' % (w, h), 1)
    t = t.replace("<svg", "<svg style='background:#fff'", 1)
    page = os.path.join(tmp, "page.svg")
    open(page, "w").write(t)
    png = os.path.join(tmp, "page.png")
    subprocess.run(["chromium", "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--default-background-color=FFFFFFFF", "--screenshot=" + png,
                    "--window-size=%d,%d" % (w * scale, h * scale), "file://" + page],
                   capture_output=True)
    im = Image.open(png).convert("RGB")
    bbox = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    p = int(pad * scale)
    box = (max(bbox[0] - p, 0), max(bbox[1] - p, 0), min(bbox[2] + p, im.width), min(bbox[3] + p, im.height))
    im.crop(box).save(out)
    print("wrote", out, im.crop(box).size)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("sch"); ap.add_argument("out")
    ap.add_argument("--scale", type=float, default=8); ap.add_argument("--pad", type=float, default=6)
    a = ap.parse_args()
    render(a.sch, a.out, a.scale, a.pad)
