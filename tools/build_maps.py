"""Pinta las ocho escenas pixeladas. Ejecutar con python tools/build_maps.py."""

from __future__ import annotations

import random
import sys
from pathlib import Path

from build_sprites import Canvas

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from calvitos.stage_layouts import STAGE_LIGHTS

DEST = ROOT / "calvitos" / "assets" / "maps"
W, H = 384, 224


class Scene(Canvas):
    def __init__(self, seed):
        super().__init__(W, H, 1)
        self.rng = random.Random(seed)

    def rect(self, x, y, w, h, color):
        left, right = max(0, int(x)), min(W, int(x + w))
        if right <= left:
            return
        for row in range(max(0, int(y)), min(H, int(y + h))):
            self.pixels[row][left:right] = bytes([color]) * (right - left)

    def poly(self, points, color, edge=None):
        self.polygon(points, color, edge)

    def oval(self, x, y, rx, ry, color, edge=None):
        self.ellipse(x, y, rx, ry, color, edge)

    def box(self, x, y, w, h, color, edge=1):
        self.rect(x, y, w, h, edge)
        self.rect(x + 1, y + 1, w - 2, h - 2, color)

    def bands(self, bands):
        for index, (y, color) in enumerate(bands):
            end = bands[index + 1][0] if index + 1 < len(bands) else 168
            self.rect(0, y, W, end - y, color)
        for (y, color), (_, previous) in zip(bands[1:], bands):
            for x in range(0, W, 2):
                self.dot(x, y, previous)
                if x % 4 == 0:
                    self.dot(x, y + 1, previous)

    def stars(self, count=70, bottom=95):
        for _ in range(count):
            x, y = self.rng.randrange(W), self.rng.randrange(6, bottom)
            self.dot(x, y, self.rng.choice((5, 6, 12, 7)))
            if self.rng.randrange(15) == 0:
                self.line((x - 1, y), (x + 1, y), 6)
                self.line((x, y - 1), (x, y + 1), 6)

    def cloud(self, x, y, width, color, light):
        self.poly([(x, y+5),(x+8,y+3),(x+15,y+3),(x+21,y),(x+34,y),
                   (x+40,y+3),(x+width-9,y+3),(x+width,y+6),(x+width-5,y+8),(x+4,y+8)],color)
        self.line((x+12,y+4),(x+31,y+4),light)
        self.line((x+34,y+5),(x+width-8,y+5),light)


def lantern(s, x, y, color=9, scale=1):
    s.line((x,y-13*scale),(x,y-6*scale),1)
    s.rect(x-4*scale,y-7*scale,8*scale,2*scale,1)
    s.oval(x,y,6*scale,7*scale,color,1)
    s.line((x-3*scale,y-4*scale),(x-3*scale,y+4*scale),10)
    s.line((x+2*scale,y-5*scale),(x+2*scale,y+5*scale),4)
    s.rect(x-3*scale,y+6*scale,6*scale,2*scale,1)


def building(s, x, top, width, base, face=5, window=12, seed=0):
    rng = random.Random(seed)
    s.box(x,top,width,base-top,face)
    s.rect(x+2,top+3,4,base-top-5,1)
    s.rect(x+width-4,top+3,2,base-top-5,4 if face == 5 else 5)
    s.rect(x-2,top-3,width+4,4,1)
    s.rect(x,top-4,width,2,5)
    for wy in range(top+9, base-8, 15):
        for wx in range(x+9, x+width-7, 13):
            s.rect(wx-1,wy-1,9,10,1)
            c = window if rng.random() > 0.32 else 4
            s.rect(wx,wy,7,8,c)
            s.rect(wx+3,wy,1,8,1)
            s.rect(wx,wy+5,7,1,5)
            if c != 4:
                s.rect(wx+1,wy+1,2,2,10 if window == 9 else 6)
    s.line((x+6,base-3),(x+width-5,base-3),1)


def tiled_roof(s, x, y, width, height, color=5):
    s.poly([(x+12,y),(x+width-12,y),(x+width+4,y+height),(x-4,y+height)],color,1)
    for row in range(1, 4):
        yy = y + height * row // 4
        inset = 12 - (16 * row // 4)
        s.line((x+inset,yy),(x+width-inset,yy),1)
        s.line((x+inset+2,yy-1),(x+width-inset-3,yy-1),5 if color == 1 else 12)
    for xx in range(x+14, x+width-10, 12):
        s.line((xx,y+1),(xx-5,y+height-1),1)
    s.rect(x-5,y+height,width+10,3,1)


def stall(s, x, y, width, color, stripe, goods):
    s.box(x,y+13,width,55,4)
    s.rect(x+3,y+19,width-6,32,1)
    s.rect(x+5,y+48,width-10,15,4)
    for xx in range(x+6,x+width-5,13):
        s.oval(xx+4,y+45,4,3,goods,1)
        s.dot(xx+3,y+43,10)
    s.poly([(x+4,y),(x+width-4,y),(x+width+4,y+19),(x-4,y+19)],color,1)
    for xx in range(x+2,x+width-2,15):
        s.poly([(xx+3,y+1),(xx+9,y+1),(xx+10,y+17),(xx+1,y+17)],stripe)
    s.rect(x-4,y+17,width+8,4,1)
    s.rect(x,y+18,width,2,stripe)
    for xx in (x+1,x+width-3):
        s.rect(xx,y+21,2,46,9)
    s.line((x+5,y+57),(x+width-5,y+57),1)


def pine(s, x, bottom, height, color, shade, light):
    top = bottom - height
    s.rect(x-2,bottom-height//3,5,height//3,4)
    for i in range(5):
        yy = top + i * height // 7
        half = max(5, (i+2) * height // 15)
        tip = yy - height // 8
        s.poly([(x,tip),(x+half//2,yy+height//10),(x+half,yy+height//4),
                (x+half//2,yy+height//4-2),(x+half,yy+height//3),
                (x,yy+height//4),(x-half,yy+height//3),(x-half//2,yy+height//5),
                (x-half,yy+height//4)],color,1)
        s.poly([(x,tip+3),(x-2,yy+height//5),(x-half+3,yy+height//4),
                (x-half//2,yy+height//7)],shade)
        s.line((x-2,yy+height//9),(x-half//2,yy+height//5),light)
        s.dot(x+half//2,yy+height//6,shade)


def floor(s, kind):
    palettes = {
        "dojo": (4,9,1), "street": (1,5,0), "market": (4,9,1), "industrial": (5,13,1),
        "coast": (4,9,1), "rooftop": (5,12,1), "festival": (4,9,1), "forest": (3,11,1),
    }
    base, shine, seam = palettes[kind]
    s.rect(0,152,W,16,1)
    s.rect(0,155,W,9,base)
    s.rect(0,164,W,4,1)
    s.rect(0,167,W,57,base)
    s.rect(0,167,W,2,shine)
    if kind in ("dojo", "coast"):
        for x in range(0,W,48):
            s.rect(x,155,2,10,1)
            s.dot(x+4,158,shine)
        for x in range(-48, W+60, 48):
            s.line((x,169),(192+(x-192)*2.5,223),seam)
            s.line((x+2,170),(192+(x-192)*2.5+2,223),shine if kind == "coast" else 9)
        for y in (184,203,222):
            s.line((0,y),(383,y),seam)
            s.line((0,y-1),(383,y-1),4 if kind == "dojo" else 9)
    elif kind in ("street", "rooftop"):
        s.rect(0,183,W,2,seam)
        s.rect(0,211,W,2,seam)
        for x in range(-30,W+30,52):
            s.line((x,169),(192+(x-192)*2.4,223),seam)
        for _ in range(45):
            x,y=s.rng.randrange(W),s.rng.randrange(172,H)
            s.rect(x,y,s.rng.randrange(3,14),1,s.rng.choice((4,5,12)))
    elif kind == "industrial":
        for x in range(0,W,48):
            s.rect(x,168,2,56,1)
            for y in (174,194,217):
                s.oval(x+5,y,2,2,13,1)
        for y in (188,211):
            s.rect(0,y,W,2,1)
            s.rect(0,y-1,W,1,13)
    else:
        for row,y in enumerate(range(172,224,10)):
            s.line((0,y),(383,y),seam)
            for x in range(-20+(row%2)*14,W,28):
                s.line((x,y),(x+4,min(223,y+9)),seam)
                s.line((x+5,y+2),(x+14,y+2),shine if row%3 == 0 else base)
    for _ in range(170):
        x,y=s.rng.randrange(W),s.rng.randrange(171,H)
        s.rect(x,y,s.rng.choice((1,2,3)),1,s.rng.choice((base,seam,4 if base == 5 else 5)))


def dojo():
    s=Scene(10)
    s.bands([(0,1),(32,5),(67,4),(105,4)])
    s.oval(307,43,20,20,10,1)
    s.oval(300,39,19,19,1)
    s.cloud(22,52,79,5,12)
    s.cloud(213,62,70,5,12)
    s.rect(0,76,W,76,4)
    for x in range(10,380,46):
        s.box(x,80,40,58,9)
        s.rect(x+3,83,34,51,10)
        for xx in range(x+4,x+38,9): s.rect(xx,83,1,51,4)
        for yy in range(87,134,11): s.rect(x+3,yy,34,1,4)
        s.rect(x+40,72,5,80,1)
        s.rect(x+41,76,2,69,9)
    tiled_roof(s,-8,57,400,20,5)
    s.rect(0,73,W,4,1)
    for x,y in STAGE_LIGHTS["dojo"]: lantern(s,x,y,9)
    s.rect(0,141,W,11,4)
    for x in range(0,W,24):
        s.rect(x,143,20,2,9)
        s.rect(x+2,148,15,1,1)
    floor(s,"dojo")
    return s


def street():
    s=Scene(20)
    s.bands([(0,1),(40,5),(83,2),(110,1)])
    s.stars(36,55)
    for i,(x,y,w) in enumerate(((-8,74,45),(34,54,49),(86,72,46),(126,43,56),
                                  (183,65,41),(222,49,57),(279,68,46),(323,39,65))):
        building(s,x,y,w,148,5 if i%2 else 1,12 if i%3 else 9,30+i)
    for x,y in ((52,74),(155,66),(278,82),(349,59)):
        s.box(x-13,y-8,27,17,1,8 if x%2 else 12)
        s.line((x-8,y+2),(x-2,y-3),12)
        s.line((x-2,y-3),(x+7,y-3),12)
    s.line((0,47),(383,67),0)
    s.line((0,50),(383,70),1)
    s.rect(0,140,W,12,1)
    for x in range(0,W,38):
        s.rect(x,142,24,2,8 if x%3 else 12)
        s.rect(x+3,147,17,1,5)
    floor(s,"street")
    return s


def market():
    s=Scene(30)
    s.bands([(0,1),(34,5),(67,4),(100,1)])
    s.cloud(4,36,82,5,12)
    s.cloud(258,29,100,5,12)
    for x,y,w,c,stripe,goods in ((-9,77,97,8,9,11),(98,65,89,9,10,8),
                                  (196,72,83,3,11,10),(285,64,100,8,10,9)):
        stall(s,x,y,w,c,stripe,goods)
    for x,y in STAGE_LIGHTS["market"]:
        s.line((x-27,y-7),(x+26,y-7),1)
        lantern(s,x,y,9,1)
    for x in (4,77,184,275,367):
        s.box(x,137,17,14,4)
        s.line((x+2,140),(x+14,140),9)
        s.line((x+2,146),(x+14,146),1)
    floor(s,"market")
    return s


def industrial():
    s=Scene(40)
    s.bands([(0,1),(36,5),(72,4),(112,1)])
    s.cloud(15,28,90,5,12)
    s.cloud(220,39,120,5,12)
    for i,(x,y,w) in enumerate(((-15,67,61),(44,46,61),(102,78,56),(157,55,66),(224,71,61),(284,43,64),(347,75,55))):
        building(s,x,y,w,146,1 if i%2 else 5,9,100+i)
    for x,top in ((39,20),(90,8),(288,16),(336,5)):
        s.poly([(x,top),(x+13,top),(x+17,112),(x-4,112)],5,1)
        s.rect(x-2,top+4,17,4,1)
        for y in range(top+17,103,14): s.rect(x-1,y,15,2,4)
    for y in (89,105,124):
        s.rect(0,y,W,7,1); s.rect(0,y+1,W,4,5); s.rect(0,y+1,W,1,13)
    for x in (14,116,217,320):
        s.rect(x,75,5,75,1); s.rect(x+1,77,2,69,13)
    for x,y in STAGE_LIGHTS["industrial"]:
        s.box(x-7,y-7,15,15,4)
        s.oval(x,y,4,4,9,1); s.dot(x-1,y-2,10)
    floor(s,"industrial")
    return s


def coast():
    s=Scene(50)
    s.bands([(0,1),(23,5),(45,8),(64,9),(83,10),(94,3),(112,5),(139,3)])
    s.oval(285,74,24,24,10,9)
    s.oval(285,74,17,17,10)
    s.cloud(13,49,88,5,12)
    s.cloud(191,35,70,8,9)
    s.poly([(0,91),(26,84),(48,85),(71,78),(105,88),(129,93),(155,95),(0,97)],1,4)
    s.poly([(0,95),(31,90),(63,91),(80,88),(120,97),(0,101)],4)
    s.rect(0,99,W,49,3)
    for y in range(101,148,6):
        s.rect(0,y,W,2,5 if y%3 else 3)
        for _ in range(18):
            x=s.rng.randrange(W)
            s.rect(x,y-1,s.rng.randrange(4,18),1,s.rng.choice((12,11,7,9)))
    for x in (10,66,125,260,319,373):
        s.poly([(x,120),(x+6,120),(x+8,151),(x-2,151)],4,1)
        s.rect(x+1,122,2,26,9)
        s.line((x,128),(x+6,129),10)
    for x,y in STAGE_LIGHTS["coast"]: lantern(s,x,y,9)
    s.rect(0,145,W,7,4)
    s.rect(0,145,W,2,9)
    floor(s,"coast")
    return s


def rooftop():
    s=Scene(60)
    s.bands([(0,1),(32,5),(68,1),(102,5),(130,1)])
    s.cloud(-17,41,98,1,5)
    s.cloud(102,23,123,1,5)
    s.cloud(245,44,124,1,5)
    for i,(x,y,w) in enumerate(((-10,83,42),(26,66,43),(65,91,36),(96,53,52),(145,79,43),(184,47,51),
                                  (234,77,42),(272,57,49),(316,85,42),(351,49,42))):
        building(s,x,y,w,150,1 if i%2 else 5,12 if i%3 else 9,200+i)
    s.box(246,57,27,24,4)
    s.oval(259,57,14,5,5,1)
    s.rect(246,80,3,15,1); s.rect(268,80,3,15,1)
    for x,y in STAGE_LIGHTS["rooftop"]:
        s.line((x,y+5),(x,110),1)
        s.line((x-10,y+7),(x+10,y+7),13)
        s.line((x-6,y+11),(x+6,y+11),13)
        s.oval(x,y,3,3,8,1)
    s.rect(0,139,W,13,1)
    s.rect(0,140,W,3,13)
    for x in range(0,W,24): s.rect(x,143,3,9,5)
    floor(s,"rooftop")
    return s


def festival():
    s=Scene(70)
    s.bands([(0,1),(48,2),(82,4),(116,1)])
    s.oval(310,38,19,19,10,1)
    s.oval(304,35,17,17,1)
    s.cloud(7,29,79,5,12)
    s.cloud(185,19,69,5,12)
    for x in (0,49,93,266,316,356):
        stall(s,x,95,47,8 if x%2 else 4,10,9)
    s.poly([(113,64),(271,64),(279,73),(105,73)],8,1)
    s.poly([(106,60),(117,54),(267,54),(279,60),(275,64),(109,64)],1,0)
    s.rect(119,72,13,71,1); s.rect(121,73,9,69,8); s.rect(122,75,2,62,9)
    s.rect(252,72,13,71,1); s.rect(254,73,9,69,8); s.rect(255,75,2,62,9)
    s.rect(127,81,130,6,8); s.rect(129,82,126,2,9)
    for x,y in STAGE_LIGHTS["festival"]: lantern(s,x,y,8)
    s.rect(0,146,W,6,4)
    s.rect(0,146,W,2,9)
    floor(s,"festival")
    return s


def forest():
    s=Scene(80)
    s.bands([(0,1),(32,5),(66,3),(95,1)])
    s.stars(50,65)
    s.oval(294,38,20,20,7,1)
    s.cloud(54,37,93,5,12)
    for x in range(-10,400,14):
        h=s.rng.randint(25,49)
        s.poly([(x,111-h),(x-11,110),(x+11,110)],5,1)
    s.rect(0,106,W,46,3)
    for x in range(-12,400,24):
        pine(s,x,131,s.rng.randint(34,58),3,5,11)
    s.box(132,94,121,48,4)
    s.rect(140,101,105,34,9)
    for x in range(143,245,10): s.rect(x,102,2,32,4)
    tiled_roof(s,122,77,141,18,1)
    s.box(173,104,38,38,1)
    s.rect(179,109,26,26,10)
    s.rect(190,109,2,26,4)
    for x in (3,42,78,307,348,382): pine(s,x,151,72+(x%3)*9,1,3,11)
    for y in (137,143,149):
        for x in range(-12,W,43):
            s.rect(x+(y%3)*9,y,27,1,5)
    for x,y in STAGE_LIGHTS["forest"]:
        s.oval(x,y,3,3,10,1)
    floor(s,"forest")
    return s


SCENES = {"dojo":dojo,"street":street,"market":market,"industrial":industrial,
          "coast":coast,"rooftop":rooftop,"festival":festival,"forest":forest}


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    for name, make_scene in SCENES.items():
        make_scene().save(DEST / f"{name}.png")


if __name__ == "__main__":
    main()
