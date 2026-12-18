import json, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont
import os
P=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"resourcepack/assets/adwent/")+""
TC={}
def tex(name):
    if name not in TC: TC[name]=np.array(Image.open(f"{P}textures/item/{name}.png").convert("RGBA"))
    return TC[name]
SOLID={}
def solid(c):
    k=tuple(c)
    if k not in SOLID: SOLID[k]=np.array([[list(c)+[255]]],dtype=np.uint8)
    return SOLID[k]

class Scene:
    def __init__(s,W,H,eye,target,f,ss=2):
        s.W,s.H,s.ss=W*ss,H*ss,ss
        s.f=f*ss; s.eye=np.array(eye,float)
        fw=np.array(target,float)-s.eye; fw/=np.linalg.norm(fw)
        rt=np.cross(fw,[0,1,0]); rt/=np.linalg.norm(rt)
        up=np.cross(rt,fw)
        s.R=np.stack([rt,up,fw])
        s.col=np.zeros((s.H,s.W,4),np.uint8); s.z=np.full((s.H,s.W),1e9)
    def proj(s,p):
        c=s.R@(np.array(p)-s.eye); return c
    def tri(s,v,uv,t,shade):
        c=[s.proj(p) for p in v]
        if min(x[2] for x in c)<0.1: return
        sx=[s.W/2+s.f*x[0]/x[2] for x in c]; sy=[s.H/2-s.f*x[1]/x[2] for x in c]
        x0=max(int(min(sx)),0); x1=min(int(max(sx))+1,s.W-1); y0=max(int(min(sy)),0); y1=min(int(max(sy))+1,s.H-1)
        if x0>=x1 or y0>=y1: return
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        d=(sy[1]-sy[2])*(sx[0]-sx[2])+(sx[2]-sx[1])*(sy[0]-sy[2])
        if abs(d)<1e-9: return
        l0=((sy[1]-sy[2])*(gx-sx[2])+(sx[2]-sx[1])*(gy-sy[2]))/d
        l1=((sy[2]-sy[0])*(gx-sx[2])+(sx[0]-sx[2])*(gy-sy[2]))/d
        l2=1-l0-l1
        m=(l0>=-1e-6)&(l1>=-1e-6)&(l2>=-1e-6)
        if not m.any(): return
        iz=[1/x[2] for x in c]
        w=l0*iz[0]+l1*iz[1]+l2*iz[2]
        u=(l0*uv[0][0]*iz[0]+l1*uv[1][0]*iz[1]+l2*uv[2][0]*iz[2])/w
        vv=(l0*uv[0][1]*iz[0]+l1*uv[1][1]*iz[1]+l2*uv[2][1]*iz[2])/w
        h,wd=t.shape[:2]
        tx=(np.floor((u%1.0)*wd)).astype(int).clip(0,wd-1); ty=(np.floor((vv%1.0)*h)).astype(int).clip(0,h-1)
        px=t[ty,tx]; depth=1/w
        sub=s.z[y0:y1+1,x0:x1+1]
        ok=m&(px[...,3]>128)&(depth<sub)
        if not ok.any(): return
        rgb=(px[...,:3]*shade).clip(0,255).astype(np.uint8)
        region=s.col[y0:y1+1,x0:x1+1]; region[ok]=np.concatenate([rgb[ok],np.full((ok.sum(),1),255,np.uint8)],1)
        sub[ok]=depth[ok]
    def quad(s,v,uv,t,shade):
        s.tri([v[0],v[1],v[2]],[uv[0],uv[1],uv[2]],t,shade)
        s.tri([v[0],v[2],v[3]],[uv[0],uv[2],uv[3]],t,shade)

SH={"north":0.95,"south":0.7,"east":0.78,"west":0.78,"up":1.0}
def box_faces(f,t_,rot,uvs=None):
    x1,y1,z1=f; x2,y2,z2=t_
    def R(p):
        if not rot: return p
        a,ax,o=rot; a=math.radians(a); c,sn=math.cos(a),math.sin(a)
        x=p[0]-o[0]; y=p[1]-o[1]
        return (o[0]+x*c-y*sn, o[1]+x*sn+y*c, p[2])
    F={}
    F["north"]=([(x2,y2,z1),(x1,y2,z1),(x1,y1,z1),(x2,y1,z1)],[((16-x2)/16,(16-y2)/16),((16-x1)/16,(16-y2)/16),((16-x1)/16,(16-y1)/16),((16-x2)/16,(16-y1)/16)])
    F["south"]=([(x1,y2,z2),(x2,y2,z2),(x2,y1,z2),(x1,y1,z2)],[(x1/16,(16-y2)/16),(x2/16,(16-y2)/16),(x2/16,(16-y1)/16),(x1/16,(16-y1)/16)])
    F["east"]=([(x2,y2,z2),(x2,y2,z1),(x2,y1,z1),(x2,y1,z2)],[((16-z2)/16,(16-y2)/16),((16-z1)/16,(16-y2)/16),((16-z1)/16,(16-y1)/16),((16-z2)/16,(16-y1)/16)])
    F["west"]=([(x1,y2,z1),(x1,y2,z2),(x1,y1,z2),(x1,y1,z1)],[(z1/16,(16-y2)/16),(z2/16,(16-y2)/16),(z2/16,(16-y1)/16),(z1/16,(16-y1)/16)])
    F["up"]=([(x1,y2,z1),(x2,y2,z1),(x2,y2,z2),(x1,y2,z2)],[(x1/16,z1/16),(x2/16,z1/16),(x2/16,z2/16),(x1/16,z2/16)])
    if uvs:
        for k in list(F):
            if k in uvs:
                u1,v1,u2,v2=[q/16 for q in uvs[k]]
                F[k]=(F[k][0],[(u1,v1),(u2,v1),(u2,v2),(u1,v2)])
    return {k:([R(p) for p in v],uv) for k,(v,uv) in F.items()}

def draw_model(sc,model,xf,doors=None):
    """xf: model->world"""
    for e in model["elements"]:
        rot=None
        if "rotation" in e: rot=(e["rotation"]["angle"],e["rotation"]["axis"],e["rotation"]["origin"])
        for k,(v,uv) in box_faces(e["from"],e["to"],rot,{kk:vv["uv"] for kk,vv in e["faces"].items()}).items():
            if k not in e["faces"]: continue
            tn=e["faces"][k]["texture"][1:]
            sc.quad([xf(p) for p in v],uv,tex(tn),SH[k])
    if doors: doors(sc,xf)

def doors_fn(ctype,opened,seed):
    days,cols={"small":(12,4),"large":(24,6),"huge":(24,6)}[ctype]
    rows=math.ceil(days/cols); cw,ch=30/cols,19.5/rows
    order=list(range(1,days+1)); random.Random(seed).shuffle(order)
    def fn(sc,xf):
        for i,d in enumerate(order):
            c,r=i%cols,i//cols
            mx=23-(c+.5)*cw; my=21-(r+.5)*ch; w,h=cw*.88,ch*.88
            name=("door_open_" if d in opened else "door_closed_")+str(d)
            t=tex(name)
            v=[(mx+w/2,my+h/2,3.6),(mx-w/2,my+h/2,3.6),(mx-w/2,my-h/2,3.6),(mx+w/2,my-h/2,3.6)]
            sc.quad([xf(p) for p in v],[(0,0),(1,0),(1,1),(0,1)],t,1.0)
            # krawędź górna
            vt=[(mx+w/2,my+h/2,3.9),(mx-w/2,my+h/2,3.9),(mx-w/2,my+h/2,3.6),(mx+w/2,my+h/2,3.6)]
            sc.quad([xf(p) for p in vt],[(0,0),(1,0),(1,1),(0,1)],tex("wood_dark"),1.0)
    return fn

def mxf(cx,cz,S):
    return lambda p:((8-p[0])/16*S*-1*-1+0, p[1]/16*S, (p[2]-8)/16*S) if False else (cx+(p[0]-8)/16*S, p[1]/16*S, cz+(p[2]-8)/16*S)

def block(sc,x,y,z,sx,sy,sz,color):
    t=solid(color); f=(x,y,z); to=(x+sx,y+sy,z+sz)
    for k,(v,uv) in box_faces((0,0,0),(1,1,1),None).items(): pass
    # direct world box
    x1,y1,z1=f; x2,y2,z2=to
    faces={"north":[(x2,y2,z1),(x1,y2,z1),(x1,y1,z1),(x2,y1,z1)],"south":[(x1,y2,z2),(x2,y2,z2),(x2,y1,z2),(x1,y1,z2)],
           "east":[(x2,y2,z2),(x2,y2,z1),(x2,y1,z1),(x2,y1,z2)],"west":[(x1,y2,z1),(x1,y2,z2),(x1,y1,z2),(x1,y1,z1)],
           "up":[(x1,y2,z1),(x2,y2,z1),(x2,y2,z2),(x1,y2,z2)]}
    for k,v in faces.items(): sc.quad(v,[(0,0),(1,0),(1,1),(0,1)],t,SH[k])

def player(sc,x,z):
    # Steve-podobna figurka (2 bloki wysokości)
    block(sc,x-.25,0,z-.125,.25,.75,.25,(60,60,150)); block(sc,x,0,z-.125,.25,.75,.25,(60,60,150))
    block(sc,x-.25,.75,z-.125,.5,.75,.25,(0,170,170))
    block(sc,x-.5,.75,z-.125,.25,.75,.25,(200,150,110)); block(sc,x+.25,.75,z-.125,.25,.75,.25,(200,150,110))
    block(sc,x-.25,1.5,z-.25,.5,.5,.5,(200,150,110)); block(sc,x-.25,1.85,z-.25,.5,.15,.5,(70,45,30))

def ground(sc,y=0,ext=60):
    t=np.zeros((8,8,4),np.uint8); r=random.Random(1)
    for i in range(8):
        for j in range(8): v=r.randint(226,246); t[i,j]=(v,v+4 if v<250 else 255,255,255)
    n=30
    for i in range(n):
        for j in range(n):
            x0=-ext+2*ext*i/n; z0=-ext+2*ext*j/n; dx=2*ext/n
            sc.quad([(x0,y,z0),(x0+dx,y,z0),(x0+dx,y,z0+dx),(x0,y,z0+dx)],[(0,0),(1,0),(1,1),(0,1)],t,1.0)

def finish(sc,title=None,caps=None,snow=True):
    W,H=sc.W//sc.ss,sc.H//sc.ss
    # tło: nocne niebo tam gdzie z==1e9
    sky=np.zeros((sc.H,sc.W,3),np.uint8)
    g=np.linspace(0,1,sc.H)[:,None]
    sky[...,0]=(18+40*g).astype(np.uint8); sky[...,1]=(24+50*g).astype(np.uint8); sky[...,2]=(58+70*g).astype(np.uint8)
    img=np.where((sc.z<1e8)[...,None],sc.col[...,:3],sky)
    im=Image.fromarray(img.astype(np.uint8)).resize((W,H),Image.LANCZOS)
    d=ImageDraw.Draw(im)
    if snow:
        r=random.Random(7)
        for _ in range(160):
            x,y=r.randint(0,W),r.randint(0,H); s=r.choice([1,1,2]); d.ellipse((x,y,x+s,y+s),fill=(255,255,255))
    try: fnt=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",22)
    except: fnt=ImageFont.load_default()
    if title: d.text((18,14),title,font=fnt,fill=(255,230,160))
    for (x,y,txt) in (caps or []):
        w=d.textlength(txt,font=fnt); d.text((x-w/2,y),txt,font=fnt,fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0))
    return im


import sys, json as _j
MODEL=_j.load(open(f"{P}models/item/house_standard.json"))
def color_idx(day): return (((day-1)%6)+(day-1)//6)%3
def doors_std(opened, today):
    cols,rows=6,4; cw,ch=22/cols,16/rows
    def fn(sc,xf):
        for d in range(1,25):
            i=d-1; c,r=i%cols,i//cols
            mx=19-(c+.5)*cw; my=23-(r+.5)*ch; w,h=cw*.88,ch*.88
            name=("door_open_" if d in opened else ("door_today_" if d==today else "door_closed_"))+str(d)
            t=tex(name)
            v=[(mx+w/2,my+h/2,4.55),(mx-w/2,my+h/2,4.55),(mx-w/2,my-h/2,4.55),(mx+w/2,my-h/2,4.55)]
            sc.quad([xf(p) for p in v],[(0,0),(1,0),(1,1),(0,1)],t,1.0)
    return fn
def world(out, eye, tgt, f=1100, S=2.4, opened=set(range(1,10)), today=10, W=1000, H=760, caption=None):
    sc=Scene(W,H,eye,tgt,f); ground(sc,0,70)
    draw_model(sc,MODEL,mxf(0,0,S),doors_std(opened,today))
    player(sc,3.6,-1.6) if False else None
    im=finish(sc,caption); im.save(out)
if __name__=="__main__":
    o=sys.argv[1] if len(sys.argv)>1 else "."
    world(f"{o}/swiat_przod.png",(0,3.6,-13.5),(0,3.2,0),caption="Kalendarz Adwentowy - widok z przodu (dni 1-9 otwarte, 10 = dzis)")
    world(f"{o}/swiat_bok.png",(-7.5,4.2,-11),(0.3,3.0,0),caption="Kalendarz Adwentowy - widok z boku")
