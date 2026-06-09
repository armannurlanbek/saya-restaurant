# -*- coding: utf-8 -*-
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = r"C:\Users\user\Desktop\Projects\ai-services\restaurant"
OUT = os.path.join(ROOT, "ad"); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920; FPS = 30
PORC = (246, 242, 235); INK = (26, 23, 20); BRASS = (168, 136, 78)
FD = r"C:\Windows\Fonts"
def fnt(c, s):
    for x in c:
        p = os.path.join(FD, x)
        if os.path.exists(p):
            try: return ImageFont.truetype(p, s)
            except: pass
    return ImageFont.truetype(os.path.join(FD, "arial.ttf"), s)
SERIF = lambda s: fnt(["georgia.ttf", "times.ttf", "cambria.ttc"], s)
SANS  = lambda s: fnt(["segoeui.ttf", "calibri.ttf", "arial.ttf"], s)

# ---------- 1. render site (mobile, reveals forced, photos loaded) + cover/cta frames ----------
site_path = os.path.join(OUT, "_site.png")
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    pg = b.new_page(viewport={"width":432, "height":936}, device_scale_factor=2.5)
    pg.goto("file:///" + os.path.join(ROOT, "index.html").replace("\\","/"), wait_until="load", timeout=30000)
    try: pg.wait_for_load_state("networkidle", timeout=15000)
    except: pass
    pg.evaluate("""()=>{document.querySelectorAll('.reveal').forEach(e=>e.classList.add('is-visible'));
      document.querySelectorAll('img').forEach(i=>i.loading='eager');
      const s=document.createElement('style');s.textContent='*{scroll-behavior:auto!important}.reveal{opacity:1!important;transform:none!important}';document.head.appendChild(s);}""")
    hh = pg.evaluate("document.body.scrollHeight"); y = 0
    while y < hh:
        pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(120); y += 700
    pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(700)
    try: pg.wait_for_load_state("networkidle", timeout=6000)
    except: pass
    pg.screenshot(path=site_path, full_page=True)
    pg.close()
    # cover + cta frames
    fr = b.new_page(viewport={"width":1080, "height":1920}, device_scale_factor=1)
    fr.goto("file:///" + os.path.join(OUT, "frames.html").replace("\\","/"), wait_until="load", timeout=30000)
    try: fr.wait_for_load_state("networkidle", timeout=12000)
    except: pass
    fr.wait_for_timeout(1200)  # let webfont + hero image settle
    fr.query_selector("#cover").screenshot(path=os.path.join(OUT, "cover.png"))
    fr.query_selector("#cta").screenshot(path=os.path.join(OUT, "cta.png"))
    b.close()
print("renders done")

cover = Image.open(os.path.join(OUT, "cover.png")).convert("RGB")
cta = Image.open(os.path.join(OUT, "cta.png")).convert("RGB")
site = Image.open(site_path).convert("RGB")
if site.width != W:
    site = site.resize((W, int(site.height*W/site.width)))

def pil2bgr(im): return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
def ease(t): return t*t*(3-2*t)

BAR = 118
def draw_bar(im):
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, H-BAR, W, H], fill=PORC+(255,))
    d.rectangle([0, H-BAR, W, H-BAR+3], fill=BRASS+(255,))
    sf = SERIF(54)
    # letterspaced SAYA
    x = 60; cy = H-BAR + (BAR-58)//2 - 6
    for ch in "SAÝA":
        d.text((x, cy), ch, font=sf, fill=INK)
        x += d.textlength(ch, font=sf) + 10
    rf = SANS(34); t = "Забронировать стол  →"
    tw = d.textlength(t, font=rf)
    d.text((W-tw-60, H-BAR + (BAR-40)//2), t, font=rf, fill=(60, 54, 46))
    # subtle top vignette so content meets frame cleanly
    return im

def cover_frames(n):
    blackfade = int(0.45*FPS)
    for i in range(n):
        s = 1.0 + 0.075*(i/(n-1))
        nw, nh = int(W*s), int(H*s)
        big = cover.resize((nw, nh))
        x = (nw-W)//2; y = int((nh-H)*0.32)
        fr = big.crop((x, y, x+W, y+H))
        if i < blackfade:
            a = i/blackfade
            fr = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), fr, a)
        yield pil2bgr(fr)

def scroll_frames(n):
    winH = H
    maxpan = max(1, int(site.height*0.66) - winH)
    for i in range(n):
        y = int(ease(i/(n-1))*maxpan)
        crop = site.crop((0, y, W, y+winH)).copy()
        crop = draw_bar(crop)
        yield pil2bgr(crop)

def cta_frames(n):
    for i in range(n):
        yield pil2bgr(cta)

def write_xfade(vw, segs, K):
    prev_tail = None
    for gen in segs:
        it = iter(gen)
        if prev_tail is not None:
            firstK = []
            for _ in range(K):
                try: firstK.append(next(it))
                except StopIteration: break
            m = len(firstK)
            for j in range(m):
                a = prev_tail[min(j, len(prev_tail)-1)]
                t = (j+1)/m
                vw.write(cv2.addWeighted(a, 1-t, firstK[j], t, 0))
        tail = []
        for fr in it:
            tail.append(fr)
            if len(tail) > K:
                vw.write(tail.pop(0))
        prev_tail = tail
    if prev_tail:
        for fr in prev_tail: vw.write(fr)

OUTV = os.path.join(OUT, "ad_saya_9x16.mp4")
vw = cv2.VideoWriter(OUTV, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
write_xfade(vw, [cover_frames(int(2.8*FPS)), scroll_frames(int(14*FPS)), cta_frames(int(3.8*FPS))], 12)
vw.release()
print("VIDEO:", OUTV, os.path.getsize(OUTV), "bytes")

# compact gif (scroll highlights, downscaled)
gif = []
for i, fr in enumerate(scroll_frames(int(14*FPS))):
    if i % 5 == 0:
        gif.append(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((W//2, H//2)))
gif[0].save(os.path.join(OUT, "ad_saya.gif"), save_all=True, append_images=gif[1:], duration=110, loop=0, optimize=True)
print("GIF saved")
