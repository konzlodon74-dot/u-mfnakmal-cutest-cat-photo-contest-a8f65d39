#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry: procedurally draws an adorable kitten
illustration using only the Python standard library and writes it to
/output/entry.png with a hand-written PNG encoder (zlib + struct)."""
import os, zlib, struct, math

W = H = 1024
SS = 2  # supersampling factor for soft anti-aliased edges

# --- tiny software renderer on a supersampled RGB buffer -----------------
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)

def set_px(x, y, rgb):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i], buf[i+1], buf[i+2] = rgb

def blend_px(x, y, rgb, a):
    if 0 <= x < SW and 0 <= y < SH and a > 0:
        i = (y * SW + x) * 3
        buf[i]   = int(buf[i]   * (1-a) + rgb[0] * a)
        buf[i+1] = int(buf[i+1] * (1-a) + rgb[1] * a)
        buf[i+2] = int(buf[i+2] * (1-a) + rgb[2] * a)

def ellipse(cx, cy, rx, ry, rgb, alpha=1.0, rot=0.0):
    cx, cy, rx, ry = cx*SS, cy*SS, rx*SS, ry*SS
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    x0, x1 = int(cx-R), int(cx+R+1)
    y0, y1 = int(cy-R), int(cy+R+1)
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx, dy = x-cx, y-cy
            u = (dx*cr + dy*sr) / rx
            v = (-dx*sr + dy*cr) / ry
            d = u*u + v*v
            if d <= 1.0:
                a = alpha if d < 0.97 else alpha * (1.0 - (d-0.97)/0.03)
                blend_px(x, y, rgb, a)

def circle(cx, cy, r, rgb, alpha=1.0):
    ellipse(cx, cy, r, r, rgb, alpha)

def tri(p1, p2, p3, rgb, alpha=1.0):
    pts = [(p[0]*SS, p[1]*SS) for p in (p1, p2, p3)]
    x0 = int(min(p[0] for p in pts)); x1 = int(max(p[0] for p in pts)+1)
    y0 = int(min(p[1] for p in pts)); y1 = int(max(p[1] for p in pts)+1)
    (ax, ay), (bx, by), (cx, cy) = pts
    den = (by-cy)*(ax-cx) + (cx-bx)*(ay-cy)
    if den == 0: return
    for y in range(y0, y1):
        for x in range(x0, x1):
            l1 = ((by-cy)*(x-cx) + (cx-bx)*(y-cy)) / den
            l2 = ((cy-ay)*(x-cx) + (ax-cx)*(y-cy)) / den
            l3 = 1 - l1 - l2
            if l1 >= 0 and l2 >= 0 and l3 >= 0:
                edge = min(l1, l2, l3)
                blend_px(x, y, rgb, alpha * min(1.0, edge*SS*6))

def line(x1, y1, x2, y2, rgb, width=3.0, alpha=1.0):
    steps = int(max(abs(x2-x1), abs(y2-y1)) * SS) + 1
    for i in range(steps+1):
        t = i / steps
        circle(x1 + (x2-x1)*t, y1 + (y2-y1)*t, width/2, rgb, alpha)

def heart(cx, cy, s, rgb, alpha=1.0):
    circle(cx - s*0.35, cy - s*0.25, s*0.42, rgb, alpha)
    circle(cx + s*0.35, cy - s*0.25, s*0.42, rgb, alpha)
    tri((cx - s*0.72, cy - s*0.1), (cx + s*0.72, cy - s*0.1), (cx, cy + s*0.85), rgb, alpha)

# --- palette --------------------------------------------------------------
CREAM   = (255, 243, 224)
FUR     = (255, 183, 102)   # warm orange tabby
FUR_D   = (240, 148,  62)
WHITE   = (255, 252, 247)
PINK    = (255, 140, 165)
PINK_L  = (255, 190, 205)
BLUSH   = (255, 160, 170)
DARK    = (58, 42, 38)
EYE     = (48, 36, 34)
YARN    = (255, 105, 140)

# --- background: soft warm pastel gradient + bokeh dots -------------------
for y in range(SH):
    t = y / SH
    r = int(255 - 25*t); g = int(238 - 55*t); b = int(220 - 45*t)
    row = bytes((r, g, b)) * SW
    buf[y*SW*3:(y+1)*SW*3] = row
for (bx, by, br, ba) in [(150,150,55,.18),(880,120,70,.15),(820,860,80,.14),
                          (120,820,60,.16),(500,90,40,.12),(920,480,45,.13)]:
    circle(bx, by, br, WHITE, ba)

# ground shadow
ellipse(512, 920, 330, 42, (225, 165, 120), 0.35)

# --- tail (curled around the side) ----------------------------------------
for i in range(60):
    t = i / 59
    ang = math.pi * (0.9 + 1.15*t)
    tx = 760 + 150*math.cos(ang); ty = 800 + 95*math.sin(ang)
    circle(tx, ty, 34 - 10*t, FUR if (i//8) % 2 == 0 else FUR_D)

# --- body -----------------------------------------------------------------
ellipse(512, 800, 250, 175, FUR)
ellipse(512, 835, 160, 115, WHITE)            # chest bib
# front paws
ellipse(400, 945, 62, 34, FUR)
ellipse(624, 945, 62, 34, FUR)
for px in (400, 624):
    for off in (-22, 0, 22):
        line(px+off, 930, px+off, 950, FUR_D, 3)

# --- ears (tall, peeking well above the head) ------------------------------
tri((285, 340), (305, 95),  (475, 245), FUR)
tri((739, 340), (719, 95),  (549, 245), FUR)
tri((315, 305), (328, 145), (442, 248), PINK_L)
tri((709, 305), (696, 145), (582, 248), PINK_L)

# --- big round head --------------------------------------------------------
ellipse(512, 470, 285, 245, FUR)
# tabby stripes on forehead
for (sx, sy, sr) in [(430,268,0.25),(512,250,0.0),(594,268,-0.25)]:
    ellipse(sx, sy, 16, 42, FUR_D, 0.55, sr)
# white muzzle / cheeks
ellipse(512, 580, 185, 120, WHITE)
ellipse(395, 560, 95, 80, WHITE)
ellipse(629, 560, 95, 80, WHITE)
# blush
ellipse(330, 585, 55, 32, BLUSH, 0.55)
ellipse(694, 585, 55, 32, BLUSH, 0.55)

# --- huge sparkly eyes ------------------------------------------------------
for ex in (405, 619):
    ellipse(ex, 470, 52, 68, EYE)
    circle(ex-16, 442, 20, WHITE)          # big highlight
    circle(ex+14, 492, 10, WHITE, 0.9)     # small highlight
    # eyelash flick
    line(ex + (52 if ex > 512 else -52), 440, ex + (72 if ex > 512 else -72), 422, EYE, 6)
# happy closed-eye shine brows
line(370, 388, 440, 380, FUR_D, 6, 0.5)
line(584, 380, 654, 388, FUR_D, 6, 0.5)

# --- tiny pink nose + mouth --------------------------------------------------
tri((494, 548), (530, 548), (512, 568), PINK)
line(512, 568, 512, 580, DARK, 4)
for i in range(21):
    a = math.pi * (i/20)
    circle(494 + 17*math.cos(a+math.pi), 582 + 11*math.sin(a), 3.2, DARK)
    circle(530 - 17*math.cos(a+math.pi), 582 + 11*math.sin(a), 3.2, DARK)

# --- whiskers -----------------------------------------------------------------
for sgn in (-1, 1):
    bx = 512 + sgn*120
    line(bx, 560, bx + sgn*150, 540, WHITE, 4, 0.95)
    line(bx, 578, bx + sgn*155, 582, WHITE, 4, 0.95)
    line(bx, 596, bx + sgn*140, 620, WHITE, 4, 0.95)

# --- collar with bell -----------------------------------------------------------
ellipse(512, 700, 150, 40, YARN)
ellipse(512, 672, 160, 60, FUR)  # hide top of collar ring under chin fur
circle(512, 718, 26, (255, 205, 70))
circle(512, 726, 6, (200, 150, 30))
line(498, 706, 526, 706, (200, 150, 30), 4)

# --- yarn ball + hearts -----------------------------------------------------------
circle(180, 880, 62, YARN)
for a in (0.4, 1.1, 1.9, 2.6):
    ellipse(180, 880, 58, 20, (230, 80, 115), 0.8, a)
line(235, 905, 330, 930, YARN, 5)
heart(845, 300, 42, PINK, 0.9)
heart(905, 385, 28, PINK_L, 0.9)
heart(140, 330, 30, PINK_L, 0.85)
# little sparkle stars for extra charm
for (sx, sy, ss) in [(200, 470, 16), (855, 540, 14), (120, 640, 12), (910, 660, 12)]:
    line(sx-ss, sy, sx+ss, sy, WHITE, 4, 0.9)
    line(sx, sy-ss, sx, sy+ss, WHITE, 4, 0.9)
    circle(sx, sy, 4, WHITE, 0.9)

# --- downsample SSxSS -> final pixels ----------------------------------------------
raw = bytearray()
for y in range(H):
    raw.append(0)  # filter: none
    for x in range(W):
        r = g = b = 0
        for dy in range(SS):
            for dx in range(SS):
                i = ((y*SS+dy)*SW + (x*SS+dx)) * 3
                r += buf[i]; g += buf[i+1]; b += buf[i+2]
        n = SS*SS
        raw += bytes((r//n, g//n, b//n))

# --- minimal PNG encoder --------------------------------------------------------------
def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
print(f"wrote /output/entry.png ({len(png)} bytes, {W}x{H})")
