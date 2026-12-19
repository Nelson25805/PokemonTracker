import os, shutil
from PIL import Image, ImageFilter

ROOT = os.path.join("assets", "sprites", "Colosseum-XD")
BACKUP = ROOT + "-original"
FIT = 192          # longest side saved; the card shows it at 100px (2x for sharp screens)
MAX_SCALE = 12     # don't blow up very tiny sprites more than this
SS = 3             # supersampling used while smoothing the outline

if not os.path.isdir(BACKUP):
    shutil.copytree(ROOT, BACKUP)        # originals are kept, so you can rerun safely

def smooth(im):
    im = im.crop(im.getbbox())
    w, h = im.size
    s = min(FIT / max(w, h), MAX_SCALE)
    tw, th = max(1, round(w * s)), max(1, round(h * s))
    # 1. smooth upscale (premultiplied alpha avoids dark fringes at the edges)
    big = im.convert("RGBa").resize((tw * SS, th * SS), Image.BICUBIC).convert("RGBA")
    # 2. round off the stair-stepped outline: blur the alpha, then sharpen it again
    r, g, b, a = big.split()
    a = a.filter(ImageFilter.GaussianBlur(0.55 * s * SS))
    a = a.point(lambda v: max(0, min(255, (v - 80) * 255 // 96)))
    big = Image.merge("RGBA", (r, g, b, a))
    # 3. shrink to the final size
    return big.convert("RGBa").resize((tw, th), Image.LANCZOS).convert("RGBA")

for dirpath, _, files in os.walk(BACKUP):
    for f in files:
        if not f.endswith(".png"):
            continue
        src = os.path.join(dirpath, f)
        dst = os.path.join(ROOT, os.path.relpath(src, BACKUP))
        im = Image.open(src).convert("RGBA")
        if not im.getbbox():
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        smooth(im).save(dst)
print("done")