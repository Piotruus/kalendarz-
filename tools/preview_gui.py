"""Makiety okien kalendarza (kompozycja tła + ikon). To NIE jest zrzut z gry - tylko poglądowy render."""
import os, sys, random
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gui_art as G
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = f"{ROOT}/resourcepack/assets/adwent/textures"
def tex(p): return Image.open(f"{T}/{p}.png").convert("RGBA")

def mock_icon(kind):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == 0: d.ellipse((1, 5, 14, 13), fill=(196, 140, 70, 255), outline=(120, 80, 30, 255))
    elif kind == 1: d.ellipse((2, 4, 13, 12), fill=(176, 70, 52, 255), outline=(100, 36, 28, 255)); d.rectangle((9, 3, 13, 5), fill=(235, 225, 205, 255))
    elif kind == 2: d.polygon([(2, 11), (5, 5), (14, 5), (11, 11)], fill=(214, 214, 222, 255), outline=(120, 120, 134, 255))
    elif kind == 3: d.polygon([(2, 11), (5, 5), (14, 5), (11, 11)], fill=(250, 210, 70, 255), outline=(170, 110, 10, 255))
    elif kind == 4: d.polygon([(8, 1), (14, 6), (11, 14), (5, 14), (2, 6)], fill=(60, 210, 110, 255), outline=(20, 110, 60, 255))
    elif kind == 5: d.rectangle((5, 5, 10, 14), fill=(150, 90, 220, 255), outline=(70, 30, 120, 255)); d.rectangle((6, 2, 9, 5), fill=(200, 170, 120, 255))
    elif kind == 6: d.polygon([(8, 1), (14, 7), (8, 15), (2, 7)], fill=(90, 230, 240, 255), outline=(30, 130, 150, 255))
    else: d.polygon([(3, 14), (6, 4), (9, 4), (7, 14)], fill=(240, 150, 40, 255), outline=(150, 80, 10, 255)); d.rectangle((5, 1, 9, 4), fill=(80, 190, 90, 255))
    return im

def screen(w, h):
    im = Image.new("RGBA", (w, h), (20, 24, 36, 255)); r = random.Random(3); d = ImageDraw.Draw(im)
    for _ in range(300): d.point((r.randint(0, w-1), r.randint(0, h-1)), fill=(60+r.randint(0, 30),)*3+(255,))
    return im

def put(im, icon, ox, oy, c, r, count=None):
    x, y = ox+8+18*c, oy+18+18*r; im.alpha_composite(icon, (x, y))
    if count:
        d = ImageDraw.Draw(im); s = str(count); w = G.tw3(s, 1)
        G.text3(d, s, x+17-w+1, y+10, 1, (40, 40, 40, 255)); G.text3(d, s, x+16-w+1, y+9, 1, (255, 255, 255, 255))

def state(d, today): return "claimed" if d < today else ("avail" if d == today else "locked")

def render(out, today=10, S=3):
    w, h = G.TW+40, G.TH+40; im = screen(w, h); im.alpha_composite(tex("font/gui_std"), (20, 20)); ox, oy = 20+G.EX, 20+G.EY
    for i, (c, r, pw, ph, day) in enumerate(G.PIECES):
        st = state(day, today); area = pw*ph
        cells = [(c+i_, r+j_) for j_ in range(ph) for i_ in range(pw)]
        for (cc, rr) in cells[1:]:
            if st == "claimed": put(im, tex("item/ui/veil"), ox, oy, cc, rr)
        if area >= 2 and st != "claimed":
            rc = (c+pw//2, r) if area >= 4 else cells[1]
            put(im, mock_icon((day*3) % 8), ox, oy, rc[0], rc[1], [8, 6, 8, 6, 4, 8, 2, 8][(day-1) % 8]*2)
        if area >= 4: put(im, tex(f"item/ui/icon_{st}"), ox, oy, c+pw-1, r+ph-1)
        put(im, tex(f"item/ui/plate_{st}_{day}"), ox, oy, c, r)
    put(im, tex("item/ui/info"), ox, oy, 0, 5); put(im, mock_icon(5), ox, oy, 4, 5); put(im, tex("item/ui/close"), ox, oy, 8, 5)
    im.resize((im.width*S, im.height*S), Image.NEAREST).save(out)

def render_claim(out, S=3):
    bg = tex("font/claim_std"); w, h = bg.width+40, bg.height+40; im = screen(w, h); im.alpha_composite(bg, (20, 20)); ox, oy = 20, 20
    for i in range(4): put(im, mock_icon(i*2+1), ox, oy, 1+i, 0, [12, 8, 1, 4][i])
    put(im, tex("item/ui/back"), ox, oy, 0, 2); put(im, tex("item/ui/claim_avail"), ox, oy, 4, 2); put(im, tex("item/ui/close"), ox, oy, 8, 2)
    im.resize((im.width*S, im.height*S), Image.NEAREST).save(out)

if __name__ == "__main__":
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    render(f"{o}/okno_kalendarz.png"); render_claim(f"{o}/okno_nagroda.png")
