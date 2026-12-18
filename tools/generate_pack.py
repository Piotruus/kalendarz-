#!/usr/bin/env python3
"""Generuje paczkę zasobów (modele 3D + tekstury + tła okien) dla pluginu AdwentCalendar (jeden, zwykły kalendarz).
Uruchom: python3 tools/generate_pack.py   (wymaga: pip install pillow)
Wynik: resourcepack/ (źródła), src/main/resources/AdwentPack.zip oraz output/AdwentPack.zip"""
import os, sys, json, random, zipfile, shutil, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gui_art as G
from gui_art import text4, tw4, text3, tw3, lerp, A, supers

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "resourcepack")
if os.path.isdir(PACK): shutil.rmtree(PACK)
TEX = f"{PACK}/assets/adwent/textures/item"; MOD = f"{PACK}/assets/adwent/models/item"; ITM = f"{PACK}/assets/adwent/items"
for d in (TEX, MOD, ITM): os.makedirs(d)

def clamp(v): return max(0, min(255, int(v)))
def jit(c, n): return (clamp(c[0]+n), clamp(c[1]+n), clamp(c[2]+n), 255)
def save(im, name): im.save(f"{TEX}/{name}.png")

# ---------------------------------------------------------------- tekstury materiałów (16x16)
def noisy(base, dark=None, seed=1, vertical=True, amp=8):
    r = random.Random(seed); im = Image.new("RGBA", (16, 16)); px = im.load()
    for x in range(16):
        for y in range(16):
            c = dark if (dark and (x % 5 == 0 if vertical else y % 5 == 0)) else base
            px[x, y] = jit(c, r.randint(-amp, amp))
    return im

def snow_tex():
    r = random.Random(11); im = Image.new("RGBA", (16, 16)); px = im.load()
    for x in range(16):
        for y in range(16): px[x, y] = jit((214, 230, 250) if r.random() < .16 else (244, 249, 255), r.randint(-4, 3))
    return im

def candy_tex():
    im = Image.new("RGBA", (16, 16)); px = im.load()
    for x in range(16):
        for y in range(16):
            c = (206, 34, 48) if ((x+y)//4) % 2 == 0 else (248, 244, 244)
            px[x, y] = jit(c, 0) if x not in (0, 15) else jit(lerp(c, (0, 0, 0), .35), 0)
    return im

def roof_tex():
    r = random.Random(5); im = Image.new("RGBA", (16, 16)); px = im.load()
    for y in range(16):
        off = ((y//4) % 2)*4
        for x in range(16):
            c = (126, 84, 58)
            if y % 4 == 3 or (x+off) % 8 == 0: c = (70, 44, 30)
            elif y % 4 == 0: c = (150, 104, 70)
            px[x, y] = jit(c, r.randint(-6, 6))
    return im

def tree_tex():
    r = random.Random(3); im = Image.new("RGBA", (16, 16), (28, 120, 72, 255)); d = ImageDraw.Draw(im)
    for _ in range(18):
        x, y = r.randint(0, 15), r.randint(0, 15); d.ellipse((x-2, y-1, x+2, y+1), fill=r.choice([(18, 90, 56, 255), (50, 160, 96, 255)]))
    for _ in range(14): d.point((r.randint(0, 15), r.randint(0, 15)), fill=(246, 250, 255, 255))
    return im

def solid(c, hi=True):
    im = Image.new("RGBA", (16, 16), c + (255,)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 15, 15), outline=tuple(int(v*.7) for v in c)+(255,))
    if hi: d.rectangle((3, 3, 5, 5), fill=tuple(min(255, int(v*1.4)+40) for v in c)+(255,))
    return im

def gift_tex(body, rib):
    im = Image.new("RGBA", (16, 16), body + (255,)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 15, 15), outline=tuple(int(v*.72) for v in body)+(255,))
    d.rectangle((6, 0, 9, 15), fill=rib+(255,)); d.rectangle((0, 6, 15, 9), fill=rib+(255,))
    d.line((6, 0, 6, 15), fill=tuple(min(255, v+40) for v in rib)+(255,)); d.line((0, 6, 15, 6), fill=tuple(min(255, v+40) for v in rib)+(255,))
    return im

def sign_tex():
    im = Image.new("RGBA", (96, 16)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 95, 15), fill=(255, 214, 96, 255)); d.rectangle((2, 2, 93, 13), fill=(120, 28, 44, 255))
    for j in range(12): d.line((3, 2+j, 92, 2+j), fill=A(lerp((150, 38, 54), (96, 20, 36), j/12)))
    text4(d, "KALENDARZ", 48 - tw4("KALENDARZ", 2)//2, 3, 2, A((255, 232, 150)), A((50, 8, 16)))
    for p_ in ((0, 0), (95, 0), (0, 15), (95, 15)): im.putpixel(p_, (0, 0, 0, 0))
    return im

def star_tex():
    def f(d, k):
        s = 32*k; c = s/2
        pts = [(c+(.47*s if i % 2 == 0 else .21*s)*math.cos(math.radians(-90+i*36)), c*1.04+(.47*s if i % 2 == 0 else .21*s)*math.sin(math.radians(-90+i*36))) for i in range(10)]
        d.polygon(pts, fill=(190, 120, 20, 255))
        inner = [(c+(.37*s if i % 2 == 0 else .16*s)*math.cos(math.radians(-90+i*36)), c*1.04+(.37*s if i % 2 == 0 else .16*s)*math.sin(math.radians(-90+i*36))) for i in range(10)]
        d.polygon(inner, fill=(255, 220, 90, 255))
    im = Image.new("RGBA", (32, 32)); supers(im, 0, 0, 32, 32, f); return im

def lantern_tex():
    im = Image.new("RGBA", (16, 16), (40, 30, 24, 255)); d = ImageDraw.Draw(im)
    d.rectangle((2, 3, 13, 12), fill=(255, 190, 70, 255)); d.rectangle((4, 5, 11, 10), fill=(255, 236, 150, 255)); d.line((7, 3, 7, 12), fill=(90, 60, 30, 255)); d.line((2, 7, 13, 7), fill=(90, 60, 30, 255))
    return im

save(noisy((104, 66, 44), (70, 42, 30), 2), "wood_dark"); save(noisy((170, 116, 76), (126, 84, 56), 1), "wood_light"); save(noisy((136, 94, 70), (100, 66, 50), 4), "gable")
save(roof_tex(), "roof"); save(snow_tex(), "snow"); save(candy_tex(), "candy"); save(tree_tex(), "tree")
# granatowa płyta z gwiazdkami
r = random.Random(8); im = Image.new("RGBA", (16, 16), (22, 30, 78, 255)); d = ImageDraw.Draw(im)
for _ in range(9): d.point((r.randint(0, 15), r.randint(0, 15)), fill=(190, 210, 255, 255))
save(im, "panel_navy")
save(solid((250, 196, 60)), "gold"); save(solid((206, 36, 50)), "red"); save(solid((226, 242, 255), False), "ice"); save(solid((24, 24, 28), False), "black"); save(solid((250, 130, 30), False), "orange")
save(solid((220, 60, 70)), "orn_red"); save(solid((250, 200, 60)), "orn_gold"); save(solid((70, 140, 240)), "orn_blue")
for n, c in {"light_r": (235, 50, 50), "light_g": (60, 220, 80), "light_b": (60, 170, 255), "light_y": (255, 220, 60)}.items(): save(solid(c), n)
for n, (b_, r_) in {"gift_red": ((206, 40, 56), (255, 214, 90)), "gift_green": ((40, 150, 90), (230, 60, 60)), "gift_blue": ((60, 110, 224), (255, 214, 90)),
                    "gift_purple": ((150, 70, 214), (255, 214, 90)), "gift_gold": ((244, 170, 40), (206, 40, 56)), "gift_white": ((236, 236, 246), (206, 40, 56))}.items():
    save(gift_tex(b_, r_), n)
save(sign_tex(), "sign"); save(star_tex(), "star"); save(lantern_tex(), "lantern")

# ---------------------------------------------------------------- drzwiczki (32x32)
PALS = [dict(base=(178, 32, 44), frame=(104, 14, 26), light=(226, 74, 74), num=(255, 226, 170), shadow=(96, 10, 22), inset=(200, 56, 60)),      # czerwone
        dict(base=(36, 110, 62), frame=(18, 66, 38), light=(76, 164, 104), num=(255, 226, 170), shadow=(10, 52, 28), inset=(58, 136, 84)),       # zielone
        dict(base=(224, 212, 186), frame=(146, 128, 100), light=(252, 246, 228), num=(150, 56, 48), shadow=(190, 174, 146), inset=(240, 232, 212))]  # kremowe
def color_idx(day): return (((day-1) % 6) + (day-1)//6) % 3

def door(day, kind):
    im = Image.new("RGBA", (32, 32)); d = ImageDraw.Draw(im); r = random.Random(day*3+1)
    if kind == "today": P = dict(base=(246, 190, 52), frame=(196, 110, 18), light=(255, 236, 130), num=(124, 62, 10), shadow=(226, 160, 40), inset=(255, 214, 90))
    else: P = PALS[color_idx(day)]
    d.rectangle((0, 0, 31, 31), fill=A(P["frame"])); d.rectangle((2, 2, 29, 29), fill=A(P["base"]))
    d.line((2, 2, 29, 2), fill=A(P["light"])); d.line((2, 2, 2, 29), fill=A(P["light"])); d.line((2, 29, 29, 29), fill=A(lerp(P["base"], (0, 0, 0), .3))); d.line((29, 2, 29, 29), fill=A(lerp(P["base"], (0, 0, 0), .3)))
    px = im.load()
    for x in range(3, 29):
        for y in range(3, 29):
            if r.random() < .08: px[x, y] = jit(px[x, y], r.randint(-8, 7))
    s = str(day); k = 3; x0 = (32-tw3(s, k))//2
    text3(d, s, x0+1, 6, k, A(P["shadow"])); text3(d, s, x0, 5, k, A(P["num"]))
    d.rectangle((9, 19, 22, 26), fill=A(P["inset"]), outline=A(lerp(P["base"], (0, 0, 0), .35)))   # wpuszczony panel
    d.line((10, 20, 21, 20), fill=A(P["light"])); d.rectangle((20, 22, 21, 23), fill=A((250, 210, 90) if kind != "today" else (140, 70, 10)))
    if kind == "today":
        for p_ in ((1, 1), (30, 1), (1, 30), (30, 30)): d.point(p_, fill=(255, 255, 220, 255))
    return im

def door_open(day):
    im = Image.new("RGBA", (32, 32)); d = ImageDraw.Draw(im); P = PALS[color_idx(day)]
    d.rectangle((0, 0, 31, 31), fill=A(P["frame"]))
    for y in range(2, 30):
        for x in range(2, 30):
            dist = math.hypot(x-16, y-18)/16; t = max(0, 1-dist)
            im.putpixel((x, y), (clamp(30+120*t), clamp(34+84*t), clamp(76+20*t), 255))
    G.gift(im, 11, 14, 10, 10, (206, 54, 66), (255, 214, 90))
    for p_ in ((8, 10), (23, 12), (10, 24), (22, 22)): d.point(p_, fill=(255, 248, 200, 255))
    d.rectangle((2, 2, 7, 2+4), fill=A(P["base"])); text3(d, str(day), 3, 3, 1, A(P["num"]))
    return im

for day in range(1, 25):
    save(door(day, "closed"), f"door_closed_{day}"); save(door(day, "today"), f"door_today_{day}"); save(door_open(day), f"door_open_{day}")

# ---------------------------------------------------------------- modele
FACES = ["north", "south", "east", "west", "up", "down"]
FULL_UV = {"star", "sign", "lantern", "gift_red", "gift_green", "gift_blue", "gift_purple", "gift_gold", "gift_white"}
def box(f, t, tex, rot=None):
    dx, dy, dz = abs(t[0]-f[0]), abs(t[1]-f[1]), abs(t[2]-f[2])
    dims = {"north": (dx, dy), "south": (dx, dy), "east": (dz, dy), "west": (dz, dy), "up": (dx, dz), "down": (dx, dz)}
    faces = {}
    for k in FACES:
        uv = [0, 0, 16, 16] if tex in FULL_UV else [0, 0, round(min(16, dims[k][0]), 3), round(min(16, dims[k][1]), 3)]
        faces[k] = {"texture": "#"+tex, "uv": uv}
    e = {"from": [round(v, 3) for v in f], "to": [round(v, 3) for v in t], "faces": faces}
    if rot: e["rotation"] = {"angle": rot[0], "axis": rot[1], "origin": [round(v, 3) for v in rot[2]]}
    return e

def write_item(name):
    json.dump({"model": {"type": "minecraft:model", "model": f"adwent:item/{name}"}}, open(f"{ITM}/{name}.json", "w"))

def write_model(name, elements, display=None):
    used = {f["texture"][1:] for e in elements for f in e["faces"].values()}
    tex = {u: f"adwent:item/{u}" for u in used}; tex["particle"] = "adwent:item/wood_dark"
    m = {"textures": tex, "elements": elements}
    if display: m["display"] = display
    json.dump(m, open(f"{MOD}/{name}.json", "w")); write_item(name)

for day in range(1, 25):
    for st in ("closed", "today", "open"):
        name = f"door_{st}_{day}"
        els = [{"from": [0, 0, 7.5], "to": [16, 16, 8.5], "faces": {
            "north": {"uv": [0, 0, 16, 16], "texture": "#front"}, "south": {"uv": [0, 0, 16, 16], "texture": "#back"},
            "east": {"uv": [0, 0, 1, 16], "texture": "#back"}, "west": {"uv": [0, 0, 1, 16], "texture": "#back"},
            "up": {"uv": [0, 0, 16, 1], "texture": "#back"}, "down": {"uv": [0, 0, 16, 1], "texture": "#back"}}}]
        json.dump({"textures": {"front": f"adwent:item/{name}", "back": "adwent:item/wood_dark", "particle": "adwent:item/wood_dark"}, "elements": els,
                   "display": {"gui": {"scale": [1, 1, 1]}}}, open(f"{MOD}/{name}.json", "w")); write_item(name)

GUI = {"gui": {"rotation": [16, 172, 0], "translation": [0, -2.5, 0], "scale": [0.3, 0.3, 0.3]},
       "ground": {"scale": [0.18, 0.18, 0.18]}, "head": {"scale": [0.32, 0.32, 0.32]},
       "thirdperson_righthand": {"scale": [0.16, 0.16, 0.16]}, "firstperson_righthand": {"scale": [0.16, 0.16, 0.16]}}

def house():
    E = []; add = lambda f, t, tex, rot=None: E.append(box(f, t, tex, rot))
    add([-16, 0, -3], [32, 1.5, 14], "snow")                                                  # śnieżna platforma
    add([-4, 1.5, 5], [20, 6.5, 11], "wood_dark"); add([-4.6, 1.5, 4.4], [20.6, 2.6, 11.6], "wood_light")   # cokół
    add([-4, 6.5, 5], [20, 24, 11], "wood_dark"); add([-3, 7, 4.7], [19, 23.5, 5.0], "panel_navy")            # korpus + płyta
    add([-4, 23.5, 4.3], [20, 24.6, 5.4], "wood_light"); add([-4, 6.5, 4.3], [20, 7.4, 5.4], "wood_light")    # rama
    add([-4, 6.5, 4.3], [-3, 24.6, 5.4], "wood_light"); add([19, 6.5, 4.3], [20, 24.6, 5.4], "wood_light")
    add([-7, 1.5, 3.6], [-4, 25.5, 7.6], "candy"); add([20, 1.5, 3.6], [23, 25.5, 7.6], "candy")             # laski cukrowe
    add([-7.3, 25.5, 3.3], [-3.7, 26.3, 7.9], "snow"); add([19.7, 25.5, 3.3], [23.3, 26.3, 7.9], "snow")
    for sx in (-1, 1):                                                                         # dzwonki z kokardami
        bx = -9.2 if sx < 0 else 23.2; kx = -9.8 if sx < 0 else 22.6
        add([bx, 19, 4.2], [bx+3, 22, 7.2], "gold"); add([kx, 22, 4.0], [kx+4.2, 23.6, 7.4], "red")
    for (y1, y2, x1, x2) in [(24.6, 26.0, -3.2, 19.2), (26.0, 27.4, 0.2, 15.8), (27.4, 28.8, 3.4, 12.6), (28.8, 29.8, 5.8, 10.2)]:
        add([x1, y1, 4.6], [x2, y2, 10.5], "gable")                                           # szczyt
    cxl, cxr, cy, L = -0.5, 16.5, 26.18, 18.4
    add([cxl-L/2, cy-0.9, 2.5], [cxl+L/2, cy+0.9, 13], "roof", (22.5, "z", [cxl, cy, 8]))     # dach
    add([cxr-L/2, cy-0.9, 2.5], [cxr+L/2, cy+0.9, 13], "roof", (-22.5, "z", [cxr, cy, 8]))
    add([cxl-L/2-0.5, cy+0.9, 2.3], [cxl+L/2-0.4, cy+2.3, 13.2], "snow", (22.5, "z", [cxl, cy, 8]))
    add([cxr-L/2+0.4, cy+0.9, 2.3], [cxr+L/2+0.5, cy+2.3, 13.2], "snow", (-22.5, "z", [cxr, cy, 8]))
    add([5.8, 30.0, 2.3], [10.2, 31.9, 13.2], "snow")
    add([2.5, 24.9, 3.95], [13.5, 26.9, 4.45], "sign")                                         # tabliczka
    add([6.2, 28.6, 1.6], [9.8, 32, 2.1], "star")                                              # gwiazda na szczycie
    cols = ["light_r", "light_g", "light_b", "light_y"]
    for i in range(9):                                                                         # girlanda i sople
        x = -8.5 + i*(16/8.0); y = 22.66 + 0.4142*(x+9) - 1.1
        add([x-0.4, y-0.4, 2.0], [x+0.4, y+0.4, 2.9], cols[i % 4]); add([16-x-0.4, y-0.4, 2.0], [16-x+0.4, y+0.4, 2.9], cols[(i+2) % 4])
    for i, ln in enumerate([1.2, 2.2, 1.6, 2.4, 1.4, 2.0, 1.6]):
        x = -8.7 + i*1.7; yl = 22.66 + 0.4142*(x+9) - 0.98
        add([x-0.35, yl-ln, 2.6], [x+0.35, yl+0.1, 3.3], "ice"); add([16-x-0.35, yl-ln, 2.6], [16-x+0.35, yl+0.1, 3.3], "ice")
    n_decor = len(E)
    for (x1, x2, y1, y2, z1, z2) in [(-16, -8, 1.5, 4.5, -1, 8), (-15, -9, 4.5, 7.5, 0, 7), (-14, -10, 7.5, 10.5, 1, 6), (-13, -11, 10.5, 13.5, 2, 5)]:
        add([x1, y1, z1], [x2, y2, z2], "tree")                                               # choinka
    add([-15.4, 4.3, -1.2], [-8.6, 4.8, 0.2], "snow"); add([-14.4, 7.3, -0.2], [-9.6, 7.8, 1.2], "snow")
    add([-12.7, 13.5, 3.0], [-11.3, 15.2, 4.4], "orn_gold")
    for (x, y, z, t) in [(-14.5, 2.5, -1.4, "orn_red"), (-10, 3.5, -1.4, "orn_gold"), (-13.5, 5.8, -0.6, "orn_blue"), (-10.5, 6.2, 0.2, "orn_red"), (-12.6, 9.0, 0.6, "orn_gold"), (-11.4, 11.6, 1.6, "orn_red")]:
        add([x-0.6, y-0.6, z-0.6], [x+0.6, y+0.6, z+0.6], t)
    add([9.2, 1.5, 1.2], [13.8, 3.9, 5.6], "snow"); add([9.7, 3.9, 1.7], [13.3, 5.9, 5.1], "snow"); add([10.2, 5.9, 2.1], [12.8, 7.5, 4.7], "snow")   # bałwan
    add([9.9, 7.5, 2.0], [13.1, 7.9, 5.0], "black"); add([10.5, 7.9, 2.5], [12.5, 9.2, 4.5], "black")
    add([10.9, 6.4, 1.4], [12.1, 6.9, 2.2], "orange"); add([10.4, 6.6, 1.9], [10.8, 7.0, 2.2], "black"); add([12.2, 6.6, 1.9], [12.6, 7.0, 2.2], "black")
    add([9.8, 5.7, 1.6], [13.2, 6.1, 5.2], "red")
    for (f, t, tx) in [([23, 1.5, 0], [30, 8, 6.5], "gift_green"), ([24.5, 1.5, 6.8], [29.5, 5.5, 11.8], "gift_red"), ([24, 8, 1], [28, 11.5, 5], "gift_blue"),
                       ([20.8, 1.5, -1.5], [24, 4.2, 1.7], "gift_purple"), ([27.5, 1.5, -2.5], [31.5, 5, 1.2], "gift_gold"), ([-8, 1.5, -1.5], [-4.6, 4.2, 1.6], "gift_white"),
                       ([2, 1.5, 0.5], [4.6, 5.3, 3.1], "lantern")]:
        add(f, t, tx)
    for e in E[n_decor:]:                                  # dekoracje odbite: choinka po lewej od frontu, prezenty po prawej
        x1, x2 = e["from"][0], e["to"][0]; e["from"][0] = round(16-x2, 3); e["to"][0] = round(16-x1, 3)
    write_model("house_standard", E, GUI)
house()

# ---------------------------------------------------------------- okna (GUI)
G.build(PACK)

with open(f"{PACK}/pack.mcmeta", "w") as fh:
    json.dump({"pack": {"pack_format": 46, "description": "§c§lKalendarz Adwentowy §7- paczka pluginu AdwentCalendar",
                        "supported_formats": {"min_inclusive": 46, "max_inclusive": 99}, "min_format": 46, "max_format": 99}}, fh, ensure_ascii=False)
door(24, "closed").resize((64, 64), Image.NEAREST).save(f"{PACK}/pack.png")

def zip_pack(dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst): os.remove(dst)
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in sorted(os.walk(PACK)):
            for f in sorted(files):
                full = os.path.join(base, f); z.write(full, os.path.relpath(full, PACK).replace(os.sep, "/"))
zip_pack(os.path.join(ROOT, "src/main/resources/AdwentPack.zip")); zip_pack(os.path.join(ROOT, "output/AdwentPack.zip"))
print("OK: paczka gotowa:", sum(len(f) for _, _, f in os.walk(PACK)), "plików")
