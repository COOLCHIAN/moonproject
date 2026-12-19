#!/usr/bin/env python3
"""
Package the 3 Nano Banana gallery-grade vertical exhibition posters into
exact ISO A2 (420mm x 594mm / 1190.55 x 1683.78 pt) print-ready PDFs and high-res PNGs.

Outputs:
  - deliverables/望舒玄穹_国际月球科研站_A2海报.pdf & .png   (Primary flagship: Style 2)
  - deliverables/posters_A2/方案1_建筑双年展极简巨构风_A2.pdf & .png
  - deliverables/posters_A2/方案2_建筑剖切专著展板风_A2.pdf & .png
  - deliverables/posters_A2/方案3_NASA_JPL复古未来版画风_A2.pdf & .png
"""

import os
import shutil
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = "/home/antigravity/COOLCHIAN/moonproject"
SRC_DIR = os.path.join(BASE, "assets", "generated", "posters")
DELIV_DIR = os.path.join(BASE, "deliverables")
GALLERY_DIR = os.path.join(DELIV_DIR, "posters_A2")
os.makedirs(GALLERY_DIR, exist_ok=True)

# Exact ISO A2 dimensions in mm and pixels
A2_W_MM = 420.0
A2_H_MM = 594.0
DPI = 250  # 4134 x 5846 px -> ultra-sharp A2 print while keeping repo/ZIP fast
A2_W_PX = int(round(A2_W_MM / 25.4 * DPI))  # 4134
A2_H_PX = int(round(A2_H_MM / 25.4 * DPI))  # 5846


def build_mounted_a2(src_path, out_pdf, out_png, mode="gallery_dark"):
    """
    Mount a 2:3 Nano Banana poster onto an exact ISO A2 (420x594mm) canvas
    with zero distortion, zero text cropping, and gallery-grade framing.
    """
    img = Image.open(src_path).convert("RGB")
    sw, sh = img.size

    if mode == "seamless_cream":
        # Sample exact archival cream paper tone from the poster's outer margin
        arr = np.asarray(img)
        border_samples = np.concatenate([
            arr[:8, :, :].reshape(-1, 3),
            arr[-8:, :, :].reshape(-1, 3),
            arr[:, :8, :].reshape(-1, 3),
            arr[:, -8:, :].reshape(-1, 3),
        ], axis=0)
        bg_rgb = tuple(int(round(v)) for v in np.median(border_samples, axis=0))
        canvas = Image.new("RGB", (A2_W_PX, A2_H_PX), bg_rgb)

        # Fit full height cleanly so left/right archival cream margin extends seamlessly
        target_h = A2_H_PX
        target_w = int(round(sw * (target_h / sh)))
        upscaled = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        upscaled = upscaled.filter(ImageFilter.UnsharpMask(radius=1.2, percent=65, threshold=3))

        x0 = (A2_W_PX - target_w) // 2
        canvas.paste(upscaled, (x0, 0))

    elif mode == "gallery_cutaway":
        # Match exact deep midnight slate background of the V2 cutaway monograph
        arr = np.asarray(img)
        top_samples = arr[:16, :, :].reshape(-1, 3)
        bg_rgb = tuple(int(round(v)) for v in np.median(top_samples, axis=0))
        canvas = Image.new("RGB", (A2_W_PX, A2_H_PX), bg_rgb)

        # Subtle exhibition mat: 8mm top/bottom, ~17.5mm left/right, crisp champagne hairline
        pad_y = int(round(8.0 / 25.4 * DPI))
        target_h = A2_H_PX - 2 * pad_y
        target_w = int(round(sw * (target_h / sh)))
        upscaled = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        upscaled = upscaled.filter(ImageFilter.UnsharpMask(radius=1.2, percent=65, threshold=3))

        x0 = (A2_W_PX - target_w) // 2
        y0 = pad_y
        canvas.paste(upscaled, (x0, y0))

        # Hairline champagne museum exhibition border
        draw = ImageDraw.Draw(canvas)
        m = int(round(2.5 / 25.4 * DPI))
        draw.rectangle(
            [x0 - m, y0 - m, x0 + target_w + m, y0 + target_h + m],
            outline=(196, 161, 95),
            width=max(2, int(round(0.35 / 25.4 * DPI)))
        )

    else:
        # Gallery obsidian mount for full-bleed cosmic monolith poster (V1)
        bg_rgb = (7, 10, 15)
        canvas = Image.new("RGB", (A2_W_PX, A2_H_PX), bg_rgb)

        pad_y = int(round(10.0 / 25.4 * DPI))
        target_h = A2_H_PX - 2 * pad_y
        target_w = int(round(sw * (target_h / sh)))
        upscaled = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        upscaled = upscaled.filter(ImageFilter.UnsharpMask(radius=1.2, percent=65, threshold=3))

        x0 = (A2_W_PX - target_w) // 2
        y0 = pad_y
        canvas.paste(upscaled, (x0, y0))

        # Ultra-refined architectural hairline frame
        draw = ImageDraw.Draw(canvas)
        m = int(round(3.0 / 25.4 * DPI))
        draw.rectangle(
            [x0 - m, y0 - m, x0 + target_w + m, y0 + target_h + m],
            outline=(186, 152, 92),
            width=max(2, int(round(0.35 / 25.4 * DPI)))
        )

    # Save exact ISO A2 PDF (resolution=DPI ensures 420.0 x 594.0 mm = 1190.55 x 1683.78 pt)
    canvas.save(out_pdf, "PDF", resolution=float(DPI), quality=95)
    # Save crisp preview/distribution PNG (200 DPI = 3307 x 4677 px, ideal crispness/size balance)
    png_w = int(round(A2_W_MM / 25.4 * 200))
    png_h = int(round(A2_H_MM / 25.4 * 200))
    canvas_png = canvas.resize((png_w, png_h), Image.Resampling.LANCZOS)
    canvas_png.save(out_png, "PNG", optimize=True)
    print(f"OK  {os.path.basename(out_pdf)} ({os.path.getsize(out_pdf)/1e6:.2f} MB) | "
          f"{os.path.basename(out_png)} ({os.path.getsize(out_png)/1e6:.2f} MB)")


def main():
    specs = [
        (
            "poster_v1_monolith.jpg",
            "方案1_建筑双年展极简巨构风_A2",
            "gallery_dark",
        ),
        (
            "poster_v2_cutaway_flagship.jpg",
            "方案2_建筑剖切专著展板风_A2",
            "gallery_cutaway",
        ),
        (
            "poster_v3_jpl_vision.jpg",
            "方案3_NASA_JPL复古未来版画风_A2",
            "seamless_cream",
        ),
    ]

    for src_name, out_stem, mode in specs:
        src_path = os.path.join(SRC_DIR, src_name)
        out_pdf = os.path.join(GALLERY_DIR, f"{out_stem}.pdf")
        out_png = os.path.join(GALLERY_DIR, f"{out_stem}.png")
        build_mounted_a2(src_path, out_pdf, out_png, mode=mode)

    # Copy Flagship Style 2 as the primary default A2 deliverable
    shutil.copy2(
        os.path.join(GALLERY_DIR, "方案2_建筑剖切专著展板风_A2.pdf"),
        os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站_A2海报.pdf"),
    )
    shutil.copy2(
        os.path.join(GALLERY_DIR, "方案2_建筑剖切专著展板风_A2.png"),
        os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站_A2海报.png"),
    )
    print("\nVerifying exact ISO A2 PDF page dimensions:")
    subprocess.run(
        ["pdfinfo", os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站_A2海报.pdf")],
        check=False,
    )


if __name__ == "__main__":
    main()
