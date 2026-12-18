"""Grafika okien (GUI) kalendarzy: tła w stylu "inventory", ikony dni, plakietki, czcionka z glifami tła.
Używane przez generate_pack.py"""
import os, json, math, random
from PIL import Image, ImageDraw

W = 176
def clamp(v): return max(0, min(255, int(v)))
def new(w, h): return Image.new("RGBA", (w, h), (0, 0, 0, 0))
def lerp(a, b, t): return tuple(clamp(a[i] + (b[i]-a[i])*t) for i in range(3))
def A(c, a=255): return tuple(c)[:3] + (a,)

# ---------------------------------------------------------------- czcionki pikselowe
F4 = {"A": ["0110", "1001", "1111", "1001", "1001"], "B": ["1110", "1001", "1110", "1001", "1110"],
      "D": ["1110", "1001", "1001", "1001", "1110"], "E": ["1111", "1000", "1110", "1000", "1111"],
      "I": ["1110", "0100", "0100", "0100", "1110"], "K": ["1001", "1010", "1100", "1010", "1001"],
      "L": ["1000", "1000", "1000", "1000", "1111"], "N": ["1001", "1101", "1011", "1001", "1001"],
      "O": ["0110", "1001", "1001", "1001", "0110"], "P": ["1110", "1001", "1110", "1000", "1000"],
      "R": ["1110", "1001", "1110", "1010", "1001"], "T": ["1111", "0110", "0110", "0110", "0110"],
      "V": ["1001", "1001", "1001", "0110", "0110"], "W": ["10001", "10001", "10101", "11011", "10001"],
      "Y": ["1001", "1001", "0110", "0110", "0110"], "Z": ["1111", "0001", "0110", "1000", "1111"],
      " ": ["0000"]*5}
F3 = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111",
      "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001010010010",
      "8": "111101111101111", "9": "111101111001111"}

def text4(d, s, x, y, k, col, shadow=None):
    for ox, oy, c in ([(k, k, shadow)] if shadow else []) + [(0, 0, col)]:
        cx = x
        for ch in s:
            g = F4[ch]
            for j, row in enumerate(g):
                for i, b in enumerate(row):
                    if b == "1": d.rectangle((cx+ox+i*k, y+oy+j*k, cx+ox+i*k+k-1, y+oy+j*k+k-1), fill=c)
            cx += (len(g[0])+1)*k
def tw4(s, k): return sum((len(F4[ch][0])+1)*k for ch in s) - k
def text3(d, s, x, y, k, col):
    cx = x
    for ch in s:
        for i, b in enumerate(F3[ch]):
            if b == "1": d.rectangle((cx+(i % 3)*k, y+(i//3)*k, cx+(i % 3)*k+k-1, y+(i//3)*k+k-1), fill=col)
        cx += 4*k
def tw3(s, k): return len(s)*4*k - k

# ---------------------------------------------------------------- narzędzia rysunkowe
def supers(im, x, y, w, h, fn, k=8):
    big = Image.new("RGBA", (w*k, h*k), (0, 0, 0, 0)); fn(ImageDraw.Draw(big), k)
    sm = big.resize((w, h), Image.BOX); px = sm.load()
    for i in range(w):
        for j in range(h):
            r, g, b, a = px[i, j]; px[i, j] = (r, g, b, 255) if a > 110 else (0, 0, 0, 0)
    im.alpha_composite(sm, (x, y))

def wood(im, x, y, w, h, base, dark, seed=1):
    r = random.Random(seed); px = im.load()
    for i in range(x, x+w):
        st = ((i*7+seed) % 5 == 0)
        for j in range(y, y+h):
            c = dark if st else base; n = r.randint(-6, 6)
            px[i, j] = (clamp(c[0]+n), clamp(c[1]+n), clamp(c[2]+n), 255)

def bevel(d, x, y, w, h, hi, lo):
    d.line((x, y, x+w-1, y), fill=A(hi)); d.line((x, y, x, y+h-1), fill=A(hi))
    d.line((x, y+h-1, x+w-1, y+h-1), fill=A(lo)); d.line((x+w-1, y, x+w-1, y+h-1), fill=A(lo))

PAL = {
 "small": dict(wood=(188, 140, 92), wood_d=(150, 104, 66), wood_l=(228, 184, 128), pt=(34, 70, 78), pb=(22, 46, 58),
               cell=(44, 98, 104), cell_d=(18, 44, 52), cell_l=(96, 168, 164), trim=(250, 214, 110), accent=(60, 176, 120), text=(255, 236, 170), plaque=(150, 40, 48)),
 "large": dict(wood=(114, 72, 50), wood_d=(80, 48, 34), wood_l=(168, 116, 76), pt=(52, 30, 58), pb=(30, 20, 44),
               cell=(70, 44, 92), cell_d=(22, 14, 34), cell_l=(128, 92, 160), trim=(255, 210, 88), accent=(214, 54, 66), text=(255, 230, 150), plaque=(150, 30, 44)),
 "std": dict(wood=(122, 78, 52), wood_d=(84, 52, 36), wood_l=(176, 122, 82), pt=(24, 34, 86), pb=(12, 18, 54),
             cell=(40, 52, 120), cell_d=(10, 14, 44), cell_l=(104, 124, 208), trim=(255, 214, 96), accent=(210, 52, 66), text=(255, 230, 150), plaque=(130, 30, 46)),
 "huge": dict(wood=(94, 56, 42), wood_d=(60, 34, 26), wood_l=(156, 100, 66), pt=(26, 34, 84), pb=(14, 18, 52),
              cell=(44, 56, 128), cell_d=(10, 14, 40), cell_l=(110, 130, 214), trim=(255, 220, 100), accent=(226, 62, 76), text=(255, 232, 150), plaque=(140, 28, 52)),
}

def panel(im, x, y, w, h, p, seed=0, snow=True):
    d = ImageDraw.Draw(im); r = random.Random(seed)
    for j in range(h): d.line((x, y+j, x+w-1, y+j), fill=A(lerp(p["pt"], p["pb"], j/max(1, h-1))))
    bevel(d, x, y, w, h, p["cell_d"], p["cell_l"])
    if snow:
        for _ in range(w*h//90):
            sx, sy = r.randint(x+1, x+w-2), r.randint(y+1, y+h-2); d.point((sx, sy), fill=(255, 255, 255, 255) if r.random() < .5 else (190, 210, 240, 255))

def cell(im, x, y, p, glow=False, wood_btn=False):
    """komórka 18x18; (x,y) = lewy górny róg komórki (slot-1)"""
    d = ImageDraw.Draw(im)
    if wood_btn:
        d.rectangle((x, y, x+17, y+17), fill=A(p["wood_d"])); d.rectangle((x+1, y+1, x+16, y+16), fill=A(p["wood"]))
        bevel(d, x+1, y+1, 16, 16, p["wood_l"], p["wood_d"]); d.rectangle((x+3, y+3, x+14, y+14), fill=A(lerp(p["wood"], p["wood_d"], .5)))
        return
    d.rectangle((x, y, x+17, y+17), fill=A(p["cell_d"])); d.rectangle((x+1, y+1, x+16, y+16), fill=A(p["cell"]))
    d.line((x+1, y+16, x+16, y+16), fill=A(p["cell_l"])); d.line((x+16, y+1, x+16, y+16), fill=A(p["cell_l"]))
    d.line((x+1, y+1, x+15, y+1), fill=A(lerp(p["cell"], p["cell_d"], .6)))
    if glow: d.rectangle((x+1, y+1, x+16, y+16), outline=A(p["trim"]))

def garland(im, x0, x1, y, amp, period, seed=3):
    d = ImageDraw.Draw(im); pts = []
    for x in range(x0, x1):
        yy = y + int(round(amp*math.sin((x-x0)/period*2*math.pi))); pts.append((x, yy))
        d.point((x, yy), fill=(30, 120, 70, 255)); d.point((x, yy+1), fill=(18, 84, 52, 255)); d.point((x, yy-1), fill=(60, 170, 100, 255))
    cols = [(255, 80, 80), (255, 214, 80), (90, 206, 255), (130, 236, 120)]
    for i, (x, yy) in enumerate(pts[3::8]):
        c = cols[i % 4]; d.rectangle((x, yy+2, x+1, yy+3), fill=A(c))
        for dx, dy in ((-1, 2), (2, 2), (0, 4), (1, 4)): d.point((x+dx, yy+dy), fill=A(lerp(c, (20, 20, 40), .55)))

def star(im, cx, cy, r, col=(255, 214, 90), dark=(190, 120, 20)):
    sz = int(r*2+3)
    def f(d, k):
        c = sz*k/2
        pts = [(c+(r*k if i % 2 == 0 else r*k*.45)*math.cos(math.radians(-90+i*36)), c+(r*k if i % 2 == 0 else r*k*.45)*math.sin(math.radians(-90+i*36))) for i in range(10)]
        d.polygon(pts, fill=A(dark))
        inner = [(c+(r*.78*k if i % 2 == 0 else r*k*.35)*math.cos(math.radians(-90+i*36)), c+(r*.78*k if i % 2 == 0 else r*k*.35)*math.sin(math.radians(-90+i*36))) for i in range(10)]
        d.polygon(inner, fill=A(col))
    supers(im, int(cx-sz/2), int(cy-sz/2), sz, sz, f)

def gift(im, x, y, w, h, body, ribbon, seed=0):
    d = ImageDraw.Draw(im); dark = lerp(body, (0, 0, 0), .35); lt = lerp(body, (255, 255, 255), .3)
    d.rectangle((x, y+3, x+w-1, y+h-1), fill=A(body)); d.line((x, y+3, x+w-1, y+3), fill=A(lt)); d.line((x, y+h-1, x+w-1, y+h-1), fill=A(dark)); d.line((x+w-1, y+3, x+w-1, y+h-1), fill=A(dark))
    d.rectangle((x-1, y, x+w, y+3), fill=A(lt)); d.rectangle((x-1, y+3, x+w, y+3), fill=A(dark))
    rx = x + w//2 - 1
    d.rectangle((rx, y, rx+2, y+h-1), fill=A(ribbon)); d.rectangle((x-1, y+h//2+1, x+w, y+h//2+3), fill=A(ribbon))
    d.rectangle((rx-3, y-3, rx-1, y-1), fill=A(ribbon)); d.rectangle((rx+3, y-3, rx+5, y-1), fill=A(ribbon)); d.rectangle((rx, y-2, rx+2, y), fill=A(lerp(ribbon, (0, 0, 0), .25)))

def candle(im, x, y, h, wax=(214, 46, 60)):
    d = ImageDraw.Draw(im); d.rectangle((x, y, x+4, y+h), fill=A(wax)); d.rectangle((x, y, x+1, y+h), fill=A(lerp(wax, (255, 255, 255), .25)))
    d.rectangle((x+4, y, x+4, y+h), fill=A(lerp(wax, (0, 0, 0), .35))); d.rectangle((x-1, y+h, x+5, y+h+1), fill=A((255, 214, 90)))
    def fl(dd, k):
        dd.polygon([(2.5*k, 0), (4.2*k, 3.4*k), (2.5*k, 6.8*k), (.8*k, 3.4*k)], fill=(255, 140, 30, 255)); dd.polygon([(2.5*k, 2.2*k), (3.5*k, 4*k), (2.5*k, 5.8*k), (1.5*k, 4*k)], fill=(255, 226, 110, 255))
    supers(im, x, y-8, 5, 7, fl)

def tree(im, cx, base, h, w, seed=0, star_r=7):
    r = random.Random(seed)
    def f(d, k):
        ox = w*k/2
        for t in range(4):
            top = (h*t*.24); bot = h*(.28+t*.24)
            hw = w*(.32+t*.22)/2
            col = [(30, 130, 78), (24, 112, 68), (20, 98, 60), (16, 84, 52)][t]
            d.polygon([(ox, top*k), (ox+hw*k, bot*k), (ox-hw*k, bot*k)], fill=A(col))
            d.line([(ox-hw*k, bot*k), (ox+hw*k, bot*k)], fill=A((12, 60, 40)), width=int(k*.8))
    trunk_h = 5 if h < 40 else 14; trunk_w = 2 if h < 40 else 4
    wid, hei = int(w)+2, int(h)+trunk_h
    layer = new(wid, hei); supers(layer, 0, 0, wid, hei, f)
    d = ImageDraw.Draw(layer); d.rectangle((wid//2-trunk_w, hei-trunk_h, wid//2+trunk_w-1, hei-1), fill=A((90, 54, 36)))
    cols = [(240, 60, 70), (255, 210, 80), (90, 190, 255), (240, 130, 220)]
    for _ in range(int(h*w/130)):
        ox, oy = r.randint(6, wid-7), r.randint(int(h*.3), hei-18)
        if layer.getpixel((ox, oy))[3]: d.ellipse((ox-1, oy-1, ox+1, oy+1), fill=A(r.choice(cols)))
    im.alpha_composite(layer, (int(cx-wid/2), int(base-hei)))
    star(im, cx, base-hei+2, star_r)

def snow_strip(im, y, w=None, seed=1, h=12):
    r = random.Random(seed); d = ImageDraw.Draw(im); w = w or im.width
    for x in range(w):
        top = y + int(2*math.sin(x/7.0) + r.randint(-1, 1))
        for j in range(top, y+h): d.point((x, j), fill=A(lerp((246, 250, 255), (206, 224, 248), (j-top)/max(1, h))))

def plaque(im, cx, y, w, h, label, scale, p, tier):
    d = ImageDraw.Draw(im); x = cx - w//2
    d.rectangle((x, y, x+w-1, y+h-1), fill=A(p["trim"])); d.rectangle((x+1, y+1, x+w-2, y+h-2), fill=A(p["plaque"]))
    for j in range(h-4): d.line((x+2, y+2+j, x+w-3, y+2+j), fill=A(lerp(lerp(p["plaque"], (255, 255, 255), .12), lerp(p["plaque"], (0, 0, 0), .25), j/max(1, h-5))))
    tx = cx - tw4(label, scale)//2; ty = y + (h - 5*scale)//2
    text4(d, label, tx, ty, scale, A(p["text"]), A((60, 10, 20)))
    d.point((x, y), fill=(0, 0, 0, 0)); d.point((x+w-1, y), fill=(0, 0, 0, 0)); d.point((x, y+h-1), fill=(0, 0, 0, 0)); d.point((x+w-1, y+h-1), fill=(0, 0, 0, 0))

# ---------------------------------------------------------------- kontener
def container(R, tier, seed, garland=True):
    p = PAL[tier]; H = 114 + 18*R; im = new(W, H); wood(im, 0, 0, W, H, p["wood"], p["wood_d"], seed)
    d = ImageDraw.Draw(im); bevel(d, 0, 0, W, H, p["wood_l"], p["wood_d"]); bevel(d, 1, 1, W-2, H-2, lerp(p["wood_l"], p["wood"], .5), lerp(p["wood_d"], (0, 0, 0), .3))
    # złota listwa
    d.rectangle((3, 17+18*R+1+1, 3, 17+18*R+1+1), fill=A(p["trim"]))
    top_h = 18*R + 3
    panel(im, 6, 16, 164, top_h, p, seed)
    inv_y = 32 + 18*R
    panel(im, 6, inv_y-3, 164, 81, p, seed+1, snow=False)
    for r_ in range(3):
        for c_ in range(9): cell(im, 7+18*c_, inv_y-1+18*r_, dict(p, cell=lerp(p["cell"], p["pb"], .55)))
    for c_ in range(9): cell(im, 7+18*c_, inv_y+57, dict(p, cell=lerp(p["cell"], p["pb"], .55)))
    if garland: globals()["garland"](im, 8, 168, 18*R+24, 2, 40, seed)
    return im, p

def slot_xy(c, r): return 8+18*c, 18+18*r

def finish_tile(im, adv_col=True):
    if adv_col and im.getpixel((im.width-1, 0))[3] == 0:
        im.putpixel((im.width-1, 0), (0, 0, 0, 1))
    return im

# ================================================================ KALENDARZ STANDARDOWY (styl: domek z laskami cukrowymi)
EX, EY, TW, TH = 14, 28, 204, 254            # przesunięcie okna w kafelku i rozmiar kafelka

# (kolumna, wiersz, szerokość, wysokość, dzień) - układ prezentów 9x5 (wiersz 5 = przyciski)
PIECES = [(0, 0, 2, 2, 22), (2, 0, 1, 1, 14), (3, 0, 1, 2, 3), (4, 0, 1, 1, 20), (5, 0, 2, 2, 21), (7, 0, 1, 1, 9), (8, 0, 1, 2, 5),
          (2, 1, 1, 1, 17), (4, 1, 1, 1, 2), (7, 1, 1, 1, 11), (0, 2, 3, 2, 24), (3, 2, 1, 1, 7), (4, 2, 2, 1, 12), (6, 2, 1, 2, 1),
          (7, 2, 2, 2, 23), (3, 3, 1, 1, 16), (4, 3, 2, 1, 8), (0, 4, 1, 1, 19), (1, 4, 1, 1, 4), (2, 4, 1, 1, 15), (3, 4, 2, 1, 6),
          (5, 4, 1, 1, 13), (6, 4, 2, 1, 10), (8, 4, 1, 1, 18)]
GC = [((214, 52, 66), (255, 214, 90)), ((46, 160, 100), (255, 90, 90)), ((60, 110, 224), (255, 214, 90)), ((150, 70, 214), (255, 214, 90)),
      ((244, 170, 40), (214, 52, 66)), ((236, 236, 246), (214, 52, 66)), ((30, 172, 182), (255, 214, 90)), ((240, 112, 164), (255, 255, 255))]

def big_gift(im, x0, y0, x1, y1, body, rib):
    d = ImageDraw.Draw(im); w, h = x1-x0+1, y1-y0+1
    lt = lerp(body, (255, 255, 255), .30); dk = lerp(body, (0, 0, 0), .40); lid_h = max(4, h//4)
    for x in range(x0, x1+1):
        t = (x-x0)/max(1, w-1)
        d.line((x, y0+lid_h, x, y1), fill=A(lerp(lerp(body, (255, 255, 255), .12), dk, t)))
        d.line((x, y0, x, y0+lid_h-1), fill=A(lerp(lt, lerp(body, (0, 0, 0), .1), t)))
    d.line((x0, y0+lid_h, x1, y0+lid_h), fill=A(lerp(body, (0, 0, 0), .55))); d.line((x0, y0, x1, y0), fill=A(lerp(lt, (255, 255, 255), .4)))
    d.line((x0, y1, x1, y1), fill=A(lerp(dk, (0, 0, 0), .4))); d.line((x1, y0, x1, y1), fill=A(lerp(dk, (0, 0, 0), .3)))
    rd = lerp(rib, (0, 0, 0), .35); rw = 3 if w < 30 else 4; cx = (x0+x1)//2
    d.rectangle((cx-rw//2, y0, cx-rw//2+rw-1, y1), fill=A(rib)); d.line((cx-rw//2, y0, cx-rw//2, y1), fill=A(lerp(rib, (255, 255, 255), .4))); d.line((cx-rw//2+rw-1, y0, cx-rw//2+rw-1, y1), fill=A(rd))
    if h >= 30: d.rectangle((x0, y0+h//2, x1, y0+h//2+2), fill=A(rib)); d.line((x0, y0+h//2+2, x1, y0+h//2+2), fill=A(rd))
    if w >= 16 and h >= 16:                                   # kokarda
        for sx in (-1, 1):
            bx0, bx1 = (cx-7, cx-1) if sx < 0 else (cx+1, cx+7)
            d.ellipse((bx0, y0-1, bx1, y0+5), fill=A(rib), outline=A(rd)); d.ellipse((bx0+2, y0+1, bx1-2, y0+3), fill=A(lerp(body, (0, 0, 0), .35)))
        d.rectangle((cx-1, y0, cx+1, y0+4), fill=A(rd))

def pine(im, cx, base, h, w, seed):
    r = random.Random(seed); d = ImageDraw.Draw(im); top = base - h; n = 4
    d.rectangle((cx-1, base-6, cx+1, base), fill=A((86, 52, 34)))
    for t in range(n):
        y0 = top + int(t*(h-8)/n); y1 = y0 + int((h-8)/n) + 7; hw = (w/2)*(0.5+0.17*t)
        for y in range(y0, y1+1):
            k = (y-y0)/max(1, y1-y0); half = max(1, int(hw*k))
            for x in range(cx-half, cx+half+1):
                shade = (x-cx)/max(1, half); col = lerp((30, 120, 72), (14, 72, 46), (shade+1)/2*.8 + k*.2)
                d.point((x, y), fill=A(col))
            if y-y0 <= 1: d.line((cx-half, y, cx+half, y), fill=A((250, 252, 255)))
            if y1-y <= 1 and r.random() < .7:
                for x in range(cx-half, cx+half+1):
                    if r.random() < .5: d.point((x, y), fill=A((240, 246, 255)))
        for _ in range(3):
            ox = r.randint(cx-int(hw*.6), cx+int(hw*.6)); oy = r.randint(y0+int((y1-y0)*.4), y1-1)
            d.point((ox, oy), fill=A(r.choice([(240, 70, 80), (255, 214, 90), (90, 190, 255)])))

def bell_bow(im, cx, cy):
    def f(d, k):
        d.polygon([(2*k, 7*k), (3*k, 2*k), (7*k, 2*k), (8*k, 7*k), (9.5*k, 9*k), (.5*k, 9*k)], fill=A((250, 196, 60)))
        d.polygon([(3.5*k, 3*k), (6.5*k, 3*k), (7*k, 7*k), (3*k, 7*k)], fill=A((255, 232, 130)))
        d.ellipse((3.8*k, 8.6*k, 6.2*k, 10.6*k), fill=A((150, 96, 10)))
    supers(im, cx-5, cy, 10, 11, f)
    d = ImageDraw.Draw(im)
    for sx in (-1, 1): d.ellipse((cx+(0 if sx > 0 else -7), cy-7, cx+(7 if sx > 0 else 0), cy-1), fill=A((200, 36, 50)), outline=A((120, 16, 30)))
    d.rectangle((cx-1, cy-5, cx+1, cy-2), fill=A((140, 20, 34)))

def candy_pillar(im, x0, x1, y0, y1):
    d = ImageDraw.Draw(im)
    for y in range(y0, y1+1):
        for x in range(x0, x1+1):
            red = ((x+y)//5) % 2 == 0; col = (206, 34, 48) if red else (248, 244, 244)
            e = x-x0; w = x1-x0
            if e == 0 or e == w: col = lerp(col, (0, 0, 0), .45)
            elif e in (1, 2): col = lerp(col, (255, 255, 255), .22)
            elif e >= w-2: col = lerp(col, (0, 0, 0), .22)
            d.point((x, y), fill=A(col))
    d.rectangle((x0-1, y1-3, x1+1, y1), fill=A((250, 252, 255))); d.rectangle((x0-1, y1-4, x1+1, y1-4), fill=A((196, 212, 238)))

def draw_roof(tile):
    d = ImageDraw.Draw(tile); r = random.Random(5); icl = {}
    for x in range(TW):
        top = int(4 + abs(x-101.5)*0.215); sh = 7 + int(round(1.3*math.sin(x/5.0)))
        for y in range(top, top+sh):
            t = (y-top)/max(1, sh-1); d.point((x, y), fill=A(lerp((252, 254, 255), (196, 214, 240), t*.9)))
        for y in range(top+sh, top+sh+6):
            sh2 = 1 if (x//4) % 2 else 0
            d.point((x, y), fill=A(lerp((140, 92, 60), (82, 52, 36), (y-top-sh)/6) if not (y == top+sh+5 or (x % 8 == 0)) else (62, 38, 26)))
        icl[x] = top+sh+6
    for x in range(1, TW-1, 5):
        L = r.choice([4, 7, 5, 9, 6]); bottom = icl[x]
        for k in range(L):
            for dx in range(2 if k < L-3 else 1):
                d.point((x+dx, bottom+k), fill=A(lerp((214, 236, 252), (150, 196, 236), k/L)))
    return icl

def bg_standard():
    p = PAL["std"]
    cont, _ = container(6, "std", 51, garland=False); d = ImageDraw.Draw(cont)
    for c_ in range(9): cell(cont, 7+18*c_, 17+18*5, p)                                 # rząd przycisków
    for i, (c, r, w, h, day) in enumerate(PIECES):
        body, rib = GC[(i*3 + i//3) % 8]
        big_gift(cont, 7+18*c+1, 17+18*r+1, 7+18*(c+w)-2, 17+18*(r+h)-2, body, rib)
    rr = random.Random(9)
    for x in range(6, 170):                                                              # śnieżna półka między częściami
        top = 129 + int(round(1.2*math.sin(x/6.0)))
        for y in range(top, 135): d.point((x, y), fill=A(lerp((252, 254, 255), (200, 218, 244), (y-top)/6)))
    for x in range(8, 168, 5):
        L = rr.choice([2, 4, 3, 5])
        for k in range(L): d.point((x, 135+k), fill=A(lerp((214, 236, 252), (150, 196, 236), k/L)))
    tile = new(TW, TH)
    candy_pillar(tile, 1, 12, 20, 166); candy_pillar(tile, TW-13, TW-2, 20, 166)
    tile.alpha_composite(cont, (EX, EY)); td = ImageDraw.Draw(tile)
    icl = draw_roof(tile)
    for x in range(EX, TW-EX):                                                         # szczyt: drewno pod dachem
        for y in range(icl[x], EY+1):
            col = lerp((126, 84, 58), (96, 62, 44), ((y-icl[x]) % 6)/6)
            if x % 7 == 0: col = lerp(col, (0, 0, 0), .25)
            td.point((x, y), fill=A(col))
    td.rectangle((EX, EY, TW-EX-1, EY+15), fill=A((100, 64, 44)))                       # belka nad panelem
    bevel(td, EX, EY, TW-2*EX, 16, (176, 122, 82), (60, 36, 26))
    plaque(tile, TW//2, 23, 112, 14, "KALENDARZ ADWENTOWY", 1, p, "std")
    garland(tile, EX+4, TW-EX-4, 44, 2, 44, 3)
    for sx in (7, TW-8): bell_bow(tile, sx, 52)
    star(tile, TW//2, 5, 6)
    pine(tile, 11, 252, 78, 22, 1); pine(tile, TW-12, 252, 78, 22, 2)
    snow_strip(tile, 247, TW, 4, 8)
    return finish_tile(tile)

def bg_claim(tier):
    im, p = container(3, tier, 43); d = ImageDraw.Draw(im)
    plaque(im, 88, 2, 90, 14, "PREZENT", 2, p, tier)
    star(im, 22, 9, 5); star(im, 154, 9, 5)
    for c_ in range(1, 8): cell(im, 7+18*c_, 17, p, glow=True)
    d.rectangle((9, 36, 167, 52), fill=A(lerp(p["pt"], p["pb"], .6)))
    gcols = [((214, 54, 66), (255, 214, 90)), ((60, 170, 110), (255, 90, 90)), ((150, 70, 220), (255, 214, 90)), ((60, 130, 230), (255, 214, 90))]
    for i, gx in enumerate([20, 46, 70, 104, 130, 150]): gift(im, gx, 41+(i % 2)*2, 12 if i % 2 == 0 else 10, 10 if i % 2 == 0 else 8, *gcols[i % 4])
    star(im, 88, 44, 6)
    for c_ in (0, 8): cell(im, 7+18*c_, 17+36, p, wood_btn=True)
    cell(im, 7+18*4, 17+36, p, glow=True)
    return finish_tile(im)

def bg_claim_std():
    return bg_claim("std")

# ---------------------------------------------------------------- ikony (elementy w slotach)
STATE_COL = {"avail": ((250, 196, 60), (150, 96, 10), (70, 36, 0)), "claimed": ((60, 184, 96), (20, 100, 50), (255, 255, 255)),
             "locked": ((70, 92, 160), (28, 40, 96), (255, 255, 255)), "missed": ((116, 116, 128), (62, 62, 74), (214, 214, 224))}

def glyph_small(d, state, x, y):
    if state == "locked":
        d.ellipse((x, y, x+4, y+4), fill=A((255, 214, 60)), outline=A((150, 100, 10))); d.point((x+2, y+1), fill=A((60, 30, 0))); d.point((x+2, y+2), fill=A((60, 30, 0))); d.point((x+3, y+2), fill=A((60, 30, 0)))
    elif state == "claimed":
        for p_ in ((0, 2), (1, 3), (2, 2), (3, 1), (4, 0)): d.point((x+p_[0], y+p_[1]), fill=(255, 255, 255, 255))
    elif state == "avail":
        for p_ in ((2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (0, 2), (1, 2), (3, 2), (4, 2)): d.point((x+p_[0], y+p_[1]), fill=(120, 60, 0, 255))
    else:
        for i in range(5): d.point((x+i, y+i), fill=(230, 230, 240, 255)); d.point((x+4-i, y+i), fill=(230, 230, 240, 255))

def plate_icon(day, state):
    im = new(16, 16); d = ImageDraw.Draw(im); fill, edge, txt = STATE_COL[state]
    d.rectangle((0, 0, 14, 8), fill=A(edge)); d.rectangle((1, 1, 13, 7), fill=A(fill)); d.line((1, 1, 13, 1), fill=A(lerp(fill, (255, 255, 255), .4)))
    s = str(day); text3(d, s, 2, 2, 1, A(txt)); glyph_small(d, state, 9, 2)
    for p_ in ((0, 0), (14, 0), (0, 8), (14, 8)): im.putpixel(p_, (0, 0, 0, 0))
    return im

def big_state_icon(state):
    im = new(16, 16); d = ImageDraw.Draw(im)
    if state == "locked":
        d.ellipse((3, 3, 14, 14), fill=A((255, 206, 50)), outline=A((140, 90, 8))); d.ellipse((5, 5, 12, 12), fill=A((255, 252, 240)))
        d.line((8, 8, 8, 6), fill=A((60, 40, 10))); d.line((8, 8, 11, 8), fill=A((60, 40, 10))); d.point((8, 8), fill=A((200, 30, 30)))
    elif state == "claimed":
        d.ellipse((3, 3, 14, 14), fill=A((60, 184, 96)), outline=A((20, 100, 50)))
        for p_ in ((5, 9), (6, 10), (7, 11), (8, 10), (9, 9), (10, 8), (11, 7)): d.point(p_, fill=(255, 255, 255, 255)); d.point((p_[0], p_[1]-1), fill=(255, 255, 255, 255))
    elif state == "avail":
        for p_ in ((8, 3), (8, 4), (8, 5), (8, 6), (8, 7), (8, 8), (8, 9), (8, 10), (8, 11), (8, 12), (3, 8), (4, 8), (5, 8), (6, 8), (7, 8), (9, 8), (10, 8), (11, 8), (12, 8), (13, 8)):
            d.point(p_, fill=(255, 240, 150, 255))
        d.ellipse((6, 6, 10, 10), fill=A((255, 214, 60))); d.ellipse((7, 7, 9, 9), fill=A((255, 255, 230)))
    else:
        d.ellipse((3, 3, 14, 14), fill=A((116, 116, 128)), outline=A((62, 62, 74)))
        for i in range(5, 11): d.point((i, i), fill=(230, 230, 240, 255)); d.point((15-i, i), fill=(230, 230, 240, 255))
    return im

def ui_icon2(name):
    im = new(16, 16); d = ImageDraw.Draw(im)
    if name == "close":
        d.rectangle((1, 1, 14, 14), fill=A((170, 30, 44)), outline=A((90, 10, 22)))
        for i in range(4, 12): d.point((i, i), fill=(255, 255, 255, 255)); d.point((15-i, i), fill=(255, 255, 255, 255))
    elif name == "back":
        d.rectangle((1, 1, 14, 14), fill=A((40, 120, 170)), outline=A((16, 60, 100)))
        d.polygon([(4, 8), (9, 3), (9, 6), (12, 6), (12, 10), (9, 10), (9, 13)], fill=(255, 255, 255, 255))
    elif name == "info":
        d.rectangle((1, 1, 14, 14), fill=A((40, 120, 170)), outline=A((16, 60, 100))); d.rectangle((7, 3, 8, 4), fill=(255, 255, 255, 255)); d.rectangle((7, 6, 8, 12), fill=(255, 255, 255, 255))
    else:
        st = name.split("_")[1]; col = {"avail": ((60, 190, 110), (20, 110, 60)), "claimed": ((60, 150, 90), (20, 80, 50)), "locked": ((190, 60, 70), (100, 20, 34)), "missed": ((120, 120, 132), (64, 64, 76))}[st]
        d.rectangle((0, 2, 15, 13), fill=A(col[1])); d.rectangle((1, 3, 14, 12), fill=A(col[0])); d.line((1, 3, 14, 3), fill=A(lerp(col[0], (255, 255, 255), .4)))
        if st == "avail":
            gift(im, 5, 5, 6, 6, (214, 54, 66), (255, 214, 90))
            for p_ in ((1, 1), (14, 1), (1, 13), (14, 13)): d.point(p_, fill=(255, 240, 150, 255))
        elif st == "claimed":
            for p_ in [(4, 8), (5, 9), (6, 10), (7, 9), (8, 8), (9, 7), (10, 6), (11, 5)]: d.point(p_, fill=(255, 255, 255, 255)); d.point((p_[0], p_[1]+1), fill=(255, 255, 255, 255))
        elif st == "locked":
            d.rectangle((5, 7, 10, 12), fill=A((230, 230, 240)), outline=A((60, 60, 70))); d.arc((5, 3, 10, 9), 180, 360, fill=A((230, 230, 240)), width=1); d.rectangle((7, 9, 8, 10), fill=A((100, 30, 40)))
        else:
            for i in range(5, 11): d.point((i, i+1), fill=(230, 230, 240, 255)); d.point((15-i, i+1), fill=(230, 230, 240, 255))
    return im

def build(PACK):
    NS = f"{PACK}/assets/adwent"
    tex_font = f"{NS}/textures/font"; tex_ui = f"{NS}/textures/item/ui"; mod_ui = f"{NS}/models/item/ui"; itm_ui = f"{NS}/items/ui"; fnt = f"{NS}/font"
    for d_ in (tex_font, tex_ui, mod_ui, itm_ui, fnt): os.makedirs(d_, exist_ok=True)
    tiles = {"gui_std": bg_standard(), "claim_std": bg_claim_std()}
    for n, im in tiles.items(): im.save(f"{tex_font}/{n}.png")
    prov = [{"type": "space", "advances": {**{chr(0xE100+i): -(1 << i) for i in range(10)}, **{chr(0xE200+i): (1 << i) for i in range(10)}}},
            {"type": "bitmap", "file": "adwent:font/gui_std.png", "ascent": 13+EY, "height": TH, "chars": [chr(0xE000)]},
            {"type": "bitmap", "file": "adwent:font/claim_std.png", "ascent": 13, "height": tiles["claim_std"].height, "chars": [chr(0xE010)]}]
    json.dump({"providers": prov}, open(f"{fnt}/gui.json", "w"))
    names = []
    for day in range(1, 25):
        for st in ("avail", "claimed", "locked", "missed"):
            plate_icon(day, st).save(f"{tex_ui}/plate_{st}_{day}.png"); names.append(f"plate_{st}_{day}")
            gift_icon_small(day, st).save(f"{tex_ui}/gift_{st}_{day}.png"); names.append(f"gift_{st}_{day}")
    for st in ("avail", "claimed", "locked", "missed"):
        big_state_icon(st).save(f"{tex_ui}/icon_{st}.png"); names.append(f"icon_{st}")
    veil = Image.new("RGBA", (16, 16), (6, 8, 24, 128)); veil.save(f"{tex_ui}/veil.png"); names.append("veil")
    Image.new("RGBA", (16, 16), (0, 0, 0, 0)).save(f"{tex_ui}/empty.png"); names.append("empty")
    for n in ("close", "back", "info", "claim_avail", "claim_claimed", "claim_locked", "claim_missed"):
        ui_icon2(n).save(f"{tex_ui}/{n}.png"); names.append(n)
    for n in names:
        json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"adwent:item/ui/{n}"}}, open(f"{mod_ui}/{n}.json", "w"))
        json.dump({"model": {"type": "minecraft:model", "model": f"adwent:item/ui/{n}"}}, open(f"{itm_ui}/{n}.json", "w"))
    return tiles

def gift_icon_small(day, state):
    """ikona prezentu z numerem (widok awaryjny/ikona w oknie nagrody)"""
    im = new(16, 16); d = ImageDraw.Draw(im); body, rib = GC[day % 8]
    gift(im, 3, 4, 10, 10, body, rib)
    if state == "claimed": gray(im)
    text3(d, str(day), 16-tw3(str(day), 1), 10, 1, (255, 255, 255, 255))
    return im

def gray(im):
    px = im.load()
    for i in range(im.width):
        for j in range(im.height):
            r, g, b, a = px[i, j]
            if a: l = int(.3*r+.59*g+.11*b); px[i, j] = (l, l, int(l*1.05), a)
    return im
