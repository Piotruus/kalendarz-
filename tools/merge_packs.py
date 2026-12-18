#!/usr/bin/env python3
"""Łączy kilka paczek zasobów (zip) w jedną.
Użycie: python3 merge_packs.py wynik.zip paczka1.zip paczka2.zip [...]
- pliki z różnych paczek są po prostu sumowane,
- gdy ten sam plik występuje w kilku paczkach, wygrywa późniejsza (z ostrzeżeniem), a identyczne duplikaty są pomijane,
- pack.mcmeta: opisy są sklejane, zakres wersji = część wspólna,
- pack.png: bierze się z pierwszej paczki."""
import sys, json, zipfile, hashlib

def main(out, srcs):
    files, order, warns = {}, [], []
    desc, lo, hi, pack_png = [], None, None, None
    for src in srcs:
        with zipfile.ZipFile(src) as z:
            for n in z.namelist():
                if n.endswith("/"): continue
                data = z.read(n)
                if n == "pack.mcmeta":
                    m = json.loads(data.decode("utf-8"))["pack"]
                    d = m.get("description"); desc.append(d if isinstance(d, str) else json.dumps(d, ensure_ascii=False))
                    sf = m.get("supported_formats", {})
                    a = m.get("min_format", sf.get("min_inclusive", m.get("pack_format", 0)))
                    b = m.get("max_format", sf.get("max_inclusive", m.get("pack_format", 0)))
                    a = a[0] if isinstance(a, list) else a; b = b[0] if isinstance(b, list) else b
                    lo = a if lo is None else max(lo, a); hi = b if hi is None else min(hi, b)
                    continue
                if n == "pack.png":
                    pack_png = pack_png or data; continue
                if n in files and hashlib.md5(files[n]).digest() != hashlib.md5(data).digest():
                    warns.append(f"KONFLIKT: {n} (wygrywa {src})")
                if n not in files: order.append(n)
                files[n] = data
    if lo is not None and hi is not None and lo > hi:
        warns.append(f"UWAGA: paczki nie mają wspólnego zakresu wersji ({lo}..{hi}), ustawiam {lo}..{max(lo, hi)}"); hi = max(lo, hi)
    meta = {"pack": {"pack_format": lo, "min_format": lo, "max_format": hi,
                     "supported_formats": {"min_inclusive": lo, "max_inclusive": hi},
                     "description": " §r§8| §r".join(desc)}}
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("pack.mcmeta", json.dumps(meta, ensure_ascii=False, indent=1))
        if pack_png: z.writestr("pack.png", pack_png)
        for n in sorted(order): z.writestr(n, files[n])
    print(f"OK: {out} - {len(order)} plików z {len(srcs)} paczek")
    for w in warns: print(w)

if __name__ == "__main__":
    if len(sys.argv) < 4: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
