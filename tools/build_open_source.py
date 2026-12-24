#!/usr/bin/env python3
"""Build the open-source edition of 星夜拾光.

Replaces all embedded personal photos with procedurally generated nebula
placeholders and adds an optional photos.json override hook.

Usage:
    python tools/build_open_source.py "D:/Desktop/圣诞树/星夜拾光.html"
"""
import base64
import io
import json
import math
import os
import random
import re
import sys
from PIL import Image, ImageDraw, ImageFilter

W, H = 800, 600

PALETTES = [
    ("月银 · 初见",   (8, 14, 34),   [(126, 174, 255), (198, 220, 255), (92, 120, 210)], (235, 244, 255)),
    ("烟粉 · 微光",   (24, 10, 30),  [(255, 146, 190), (214, 130, 235), (120, 92, 190)], (255, 232, 244)),
    ("杏桃 · 晚照",   (28, 14, 24),  [(255, 172, 120), (255, 214, 158), (190, 105, 130)], (255, 240, 220)),
    ("琥珀 · 星尘",   (26, 16, 10),  [(255, 186, 84), (255, 226, 150), (178, 98, 60)],   (255, 245, 215)),
    ("青碧 · 极光",   (6, 22, 30),   [(72, 230, 198), (96, 176, 255), (56, 120, 160)],   (214, 255, 248)),
    ("靛蓝 · 深空",   (6, 10, 32),   [(74, 110, 255), (148, 96, 240), (56, 176, 232)],   (226, 236, 255)),
    ("玫瑰 · 余晖",   (28, 10, 26),  [(240, 96, 146), (255, 168, 140), (142, 72, 168)],  (255, 226, 236)),
    ("紫罗兰 · 暮色", (16, 10, 34),  [(158, 110, 255), (226, 156, 255), (92, 106, 224)],  (240, 228, 255)),
    ("松绿 · 雪夜",   (6, 22, 22),   [(86, 206, 164), (138, 232, 200), (52, 128, 146)],  (224, 255, 242)),
    ("海蓝 · 潮汐",   (6, 16, 32),   [(64, 160, 240), (128, 216, 255), (48, 96, 188)],   (224, 244, 255)),
    ("暖金 · 炉火",   (28, 16, 12),  [(255, 196, 96), (255, 150, 88), (196, 118, 64)],   (255, 242, 214)),
    ("群星 · 归梦",   (8, 12, 28),   [(180, 200, 255), (116, 148, 235), (220, 180, 235)], (248, 248, 255)),
]


def nebula_placeholder(title, bg, clouds, star_tint, seed):
    rng = random.Random(seed)
    # Base vertical gradient
    base = Image.new("RGB", (W, H))
    px = base.load()
    for y in range(H):
        t = y / (H - 1)
        px_row = tuple(int(bg[c] * (1 - 0.35 * t) + 10 * t) for c in range(3))
        for x in range(W):
            px[x, y] = px_row
    base = base.convert("RGBA")

    # Low-res cloud layer, blurred then upscaled for a soft gaseous look
    cw, ch = 80, 60
    cloud = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(cloud, "RGBA")
    cx = rng.uniform(0.2, 0.8) * cw
    cy = rng.uniform(0.2, 0.75) * ch
    angle = rng.uniform(-0.7, 0.7)
    for k in range(16):
        col = clouds[k % len(clouds)]
        u = rng.gauss(0, 0.24) * cw
        v = rng.gauss(0, 0.14) * ch
        x = cx + u * math.cos(angle) - v * math.sin(angle)
        y = cy + u * math.sin(angle) + v * math.cos(angle)
        rx = rng.uniform(7, 22)
        ry = rng.uniform(4, 13)
        alpha = rng.randint(28, 70)
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(*col, alpha))
    cloud = cloud.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC)
    cloud = cloud.filter(ImageFilter.GaussianBlur(14))
    out = Image.alpha_composite(base, cloud)

    # Soft diagonal aurora ribbon
    ribbon = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ribbon, "RGBA")
    pts = []
    for i in range(14):
        x = -6 + i * (cw + 12) / 13
        y = ch * (0.42 + 0.18 * math.sin(i * 0.55 + seed) + angle * (i - 6.5) / 14)
        pts.append((x, y))
    rd.line(pts, fill=(*clouds[0], 38), width=5, joint="curve")
    rd.line(pts, fill=(*clouds[1], 26), width=11, joint="curve")
    ribbon = ribbon.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC)
    ribbon = ribbon.filter(ImageFilter.GaussianBlur(10))
    out = Image.alpha_composite(out, ribbon)

    # Stars
    sd = ImageDraw.Draw(out, "RGBA")
    for _ in range(210):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.choice([0.7, 0.8, 1.0, 1.2, 1.6])
        a = rng.randint(70, 230)
        sd.ellipse((x - r, y - r, x + r, y + r), fill=(*star_tint, a))
    for _ in range(8):
        x, y = rng.uniform(40, W - 40), rng.uniform(30, H - 30)
        arm = rng.uniform(4, 9)
        sd.line((x - arm, y, x + arm, y), fill=(*star_tint, 140), width=1)
        sd.line((x, y - arm, x, y + arm), fill=(*star_tint, 140), width=1)
        sd.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=(255, 255, 255, 240))

    # Vignette via alpha mask
    mask = Image.new("L", (60, 45), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((-12, -10, 72, 55), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC)
    dark = Image.new("RGBA", (W, H), (3, 6, 18, 0))
    dark.putalpha(Image.eval(mask, lambda v: int((255 - v) * 0.62)))
    out = Image.alpha_composite(out, dark)

    # Subtle frame label so placeholders look intentional
    label = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(label, "RGBA")
    ld.line((34, H - 56, W - 34, H - 56), fill=(*star_tint, 48), width=1)
    out = Image.alpha_composite(out, label)
    return out.convert("RGB")


def to_webp_data_url(img):
    buf = io.BytesIO()
    img.save(buf, format="WEBP", quality=80, method=5)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


HOOK = """
// 可选：在同目录放置 photos.json（格式 [["标题", "图片路径或 data URL"], ...]）即可替换相册
function rebuildFrames(list){
  frames.length=0;
  $('film').innerHTML='';
  list.forEach(([label,src],i)=>{
    const img=new Image(); img.src=src; img.alt=label;
    frames.push({label,img});
    const b=document.createElement('button');
    b.appendChild(img); b.onclick=()=>album(i); $('film').appendChild(b);
  });
  if(!$('album').hidden) album(Math.min(focusIndex,frames.length-1));
}
if(location.protocol!=='file:'){
  fetch('photos.json').then(r=>r.ok?r.json():null).then(list=>{
    if(Array.isArray(list)&&list.length&&Array.isArray(list[0])&&list[0].length>=2)
      rebuildFrames(list);
  }).catch(()=>{});
}
"""


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else r"D:\Desktop\圣诞树\星夜拾光.html"
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    text = open(src, encoding="utf-8").read()
    m = re.search(r'(<script type="application/json" id="assets">)(.*?)(</script>)', text, re.S)
    if not m:
        raise SystemExit("assets JSON not found")
    assets = json.loads(m.group(2))
    photos = []
    for i, (title, bg, clouds, tint) in enumerate(PALETTES):
        img = nebula_placeholder(title, bg, clouds, tint, seed=100 + i * 17)
        photos.append([title, to_webp_data_url(img)])
        print(f"generated {i+1}/{len(PALETTES)}: {title}")
    assets["photos"] = photos
    new_json = json.dumps(assets, ensure_ascii=False, separators=(",", ":"))
    text = text[:m.start(2)] + new_json + text[m.end(2):]

    anchor = "$('starlight')"
    idx = text.find("const assets = JSON.parse($('assets').textContent);")
    if idx < 0:
        raise SystemExit("assets init line not found")
    insert_at = text.find("\n", idx) + 1
    text = text[:insert_at] + HOOK + text[insert_at:]

    out = os.path.join(root, "index.html")
    open(out, "w", encoding="utf-8", newline="\n").write(text)
    print("wrote", out, "size", len(text.encode("utf-8")))


if __name__ == "__main__":
    main()
