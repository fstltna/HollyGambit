#!/usr/bin/env python3
"""Draws every picture used by HollyGambit.  Needs: pip install cairocffi
Run from the HollyGambit folder:  python3 tools/make_art.py"""
import cairocffi as cairo, math, random, os
from math import sin, cos, pi

CW, CH, FX, FY = 144, 128, 72, 114          # sprite cell and foot position
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gfx")
os.makedirs(OUT, exist_ok=True)

def rgb(h): return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
SUN = dict(main="E3A93C", dark="96601D", light="FFE79B", acc="D9472B", accd="8E2417", glow="FFD84F", hot="FF8A2B",
           metal="D5D9E2", metald="7F8796", line="37200F", eye="FFF6C8", cloth="B8322A", clothl="F0714F")
MOON = dict(main="3FA89A", dark="1B5C66", light="B5F0D5", acc="8D58DB", accd="4B2A8A", glow="C9FAFF", hot="8CF0E0",
           metal="A98A68", metald="5E4535", line="10202F", eye="EFFFFA", cloth="5B3FA6", clothl="A98BF0")
PAL = [SUN, MOON]
c = None; C = None                          # current context and palette
die = None                                  # (style, t) while a piece falls apart
rng = random.Random(1)

def interp(t, xs, ys):
    if t <= xs[0]: return ys[0]
    for i in range(1, len(xs)):
        if t <= xs[i]:
            f = (t - xs[i-1]) / (xs[i] - xs[i-1]); f = f*f*(3-2*f)
            return ys[i-1] + (ys[i] - ys[i-1]) * f
    return ys[-1]

def paint(fill, shade=None, x0=-20, x1=20, lw=2.2, line="line", y=False):
    """fill the current path (optionally light-to-dark) and outline it"""
    if shade:
        g = cairo.LinearGradient(0, x0, 0, x1) if y else cairo.LinearGradient(x0, 0, x1, 0)
        a, b, d = (rgb(C.get(k, k)) for k in shade)
        g.add_color_stop_rgb(0, *d); g.add_color_stop_rgb(.38, *a) ; g.add_color_stop_rgb(.68, *b); g.add_color_stop_rgb(1, *d)
        c.set_source(g)
    else: c.set_source_rgb(*rgb(C.get(fill, fill)))
    if lw:
        c.fill_preserve(); c.set_line_width(lw); c.set_source_rgb(*rgb(C[line])); c.stroke()
    else: c.fill()

def poly(pts):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path()
def blob(pts):                              # smooth closed curve
    n = len(pts)
    c.move_to((pts[-1][0]+pts[0][0])/2, (pts[-1][1]+pts[0][1])/2)
    for i in range(n):
        p, q = pts[i], pts[(i+1) % n]; m = ((p[0]+q[0])/2, (p[1]+q[1])/2)
        x, y = c.get_current_point()
        c.curve_to(x+(p[0]-x)*2/3, y+(p[1]-y)*2/3, m[0]+(p[0]-m[0])*2/3, m[1]+(p[1]-m[1])*2/3, *m)
    c.close_path()
def ell(x, y, a, b=None, rot=0):
    b = b or a
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(a, b); c.new_sub_path(); c.arc(0, 0, 1, 0, 2*pi); c.restore()
def rrect(x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, pi/2)
    c.arc(x+r, y+h-r, r, pi/2, pi); c.arc(x+r, y+r, r, pi, 1.5*pi); c.close_path()
def limb(pts, w, col):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for ww, k in ((w+4, "line"), (w, col)):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_line_width(ww); c.set_source_rgb(*rgb(C.get(k, k))); c.stroke()
def glow(x, y, r, col="glow", a=.8):
    g = cairo.RadialGradient(x, y, 0, x, y, r); q = rgb(C.get(col, col))
    g.add_color_stop_rgba(0, *q, a); g.add_color_stop_rgba(.4, *q, a*.45); g.add_color_stop_rgba(1, *q, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2*pi); c.fill()
def gear(x, y, r, teeth=8, col="metal", rot=0):
    for i in range(teeth*4):
        a = rot + i*2*pi/(teeth*4); q = r if i % 4 < 2 else r*.74
        (c.line_to if i else c.move_to)(x+q*cos(a), y+q*sin(a))
    c.close_path(); paint(col, lw=1.6); ell(x, y, r*.3); paint("line", lw=0)
def leaf(x, y, l, rot, col="5FBF62"):
    c.save(); c.translate(x, y); c.rotate(rot); c.move_to(0, 0)
    c.curve_to(l*.3, -l*.45, l*.8, -l*.35, l, 0); c.curve_to(l*.8, l*.35, l*.3, l*.45, 0, 0); paint(col, lw=1.6)
    c.move_to(l*.1, 0); c.line_to(l*.8, 0); c.set_line_width(1); c.set_source_rgb(*rgb(C["line"])); c.stroke(); c.restore()
def eye(x, y, r=3, hurt=False):
    if hurt:
        c.set_line_width(2); c.set_source_rgb(*rgb(C["line"]))
        for s in (-1, 1): c.move_to(x-r, y-r*s); c.line_to(x+r, y+r*s)
        c.stroke()
    else:
        ell(x, y, r, r*1.25); paint("eye", lw=1.4); ell(x+r*.35, y, r*.45, r*.7); paint("line", lw=0)

pn = 0
def part(x, y):
    """start a body part centred on x,y; when defeated each part goes its own way"""
    global pn
    pn += 1; c.save()
    if not die: return
    style, t = die; r = random.Random(pn*7+3); s = r.choice((-1, 1)); q = max(0, t-.08)
    a = 1 - max(0, (t-.72)/.28); dx = dy = rot = 0; sx = sy = 1; floor = -9 if style < 2 else -14
    if style == 0:   dx = -q*r.uniform(-8, 46); dy = -q*r.uniform(70, 130) + 190*q*q; rot = s*q*5
    elif style == 1:
        sy = interp(t, [0, .15, .3, .45], [1, .6, 1.25, 1]); q = max(0, t-.3); ang = pn*1.9+q*7
        dx = cos(ang)*q*52; dy = -q*90 + 185*q*q + sin(ang)*q*18; rot = q*9*s
    elif style == 2: sy = interp(t, [0, .65], [1, .14]); sx = interp(t, [0, .65], [1, 1.3]); dy = 0; dx = sin(t*9+pn)*3*(1-t)
    elif style == 3: q = max(0, t-.06*(pn % 5)); dy = 160*q*q; dx = s*q*r.uniform(4, 26); rot = s*min(q, .5)*r.uniform(.4, 2.2)
    elif style == 4: dy = -q*r.uniform(26, 62); dx = sin(q*6+pn)*13*q; rot = s*q*1.3; a = 1-interp(t, [.25, 1], [0, 1]); sx = sy = 1-q*.35
    if style in (0, 1, 3) and y+dy > floor: dy = floor-y
    if style == 2:
        c.scale(sx, sy)
    else: c.translate(x+dx, y+dy); c.rotate(rot); c.scale(sx, sy); c.translate(-x, -y)
    c.push_group(); part.a = max(0, a)
def end():
    if die: c.pop_group_to_source(); c.paint_with_alpha(part.a)
    c.restore()

# ---------------------------------------------------------------- the twelve fighters
# pose: ph walk phase, w weapon swing (-1 back .. 1 strike), f frame time, hurt, cheer
def feet(p, dx, w, col, h=16):
    k = p["ph"]
    for s in (-1, 1):
        lift = max(0, sin(k+s*pi/2))*6 if k is not None else 0; fx = s*dx + (cos(k+s*pi/2)*8 if k is not None else 0)
        part(s*dx, -6); limb([(s*dx*.8, -h), (fx, -4-lift)], w, col)
        ell(fx+3, -3-lift, w*.95, w*.55); paint(col, lw=2); end()

def pawn(m, p):
    w = p["w"]; feet(p, 7, 6, "dark", 14)
    part(0, -24)
    if m == 0:
        rrect(-14, -38, 28, 26, 7); paint("main", ("light", "main", "dark"), -16, 16)
        rrect(-14, -22, 28, 5, 2); paint("acc", lw=1.4); end()
    else:
        blob([(-17, -28), (-8, -44), (10, -44), (17, -28), (10, -11), (-10, -11)]); paint("main", ("light", "main", "dark"), -18, 18)
        leaf(-6, -20, 13, .3); end()
    part(0, -48)
    ell(1, -47, 13, 12); paint("light" if m else "metal", ("ffffff", "metal" if not m else "light", "metald" if not m else "main"), -14, 16)
    eye(3, -48, 3, p["hurt"]); eye(10, -48, 2.6, p["hurt"]); end()
    part(0, -60)
    if m == 0:
        rrect(-10, -62, 21, 6, 3); paint("acc", lw=1.8); fl = 2*sin(p["f"]*2*pi)
        glow(0, -70, 14); blob([(-6, -64), (-4+fl, -73), (1+fl, -82), (6, -72), (6, -64)]); paint("hot", lw=1.6)
        blob([(-2, -64), (0+fl/2, -73), (3, -64)]); paint("glow", lw=0)
    else:
        c.move_to(-16, -51); c.curve_to(-15, -70, 17, -70, 18, -51); c.close_path(); paint("metal", ("metal", "metald", "metald"), -16, 18)
        c.set_line_width(1); c.set_source_rgb(*rgb(C["line"]))
        for i in range(-2, 4): c.move_to(i*5-1, -52); c.line_to(i*4, -62)
        c.stroke(); limb([(1, -66), (2, -71)], 2.5, "metald"); leaf(2, -71, 14, -.6+.2*sin(p["f"]*2*pi)); leaf(2, -71, 11, -2.4)
    end()
    x = 4 + w*17; tilt = -.9 if p["cheer"] else interp(abs(w), [0, 1], [-1.15, -.02])
    part(14, -28); c.translate(x, -28); limb([(-8, 0), (4, 1)], 5, "dark"); c.rotate(tilt)
    limb([(-18, 0), (30, 0)], 3, "C99A5B" if m == 0 else "metald")
    if m == 0: ell(33, 0, 6, 4.5); paint("acc", lw=1.6); glow(35, 0, 9, "hot", .7)
    else: poly([(29, -5), (43, 0), (29, 5)]); paint("glow", lw=1.6)
    ell(3, 0, 4.4); paint("light", lw=1.6); end()

def knight(m, p):
    w = p["w"]; feet(p, 10, 7, "dark", 22)
    part(-20, -34)
    if m == 0: limb([(-14, -34), (-22, -34)], 3, "metald"); c.save(); c.translate(-27, -34); s = cos(p["f"]*2*pi); ell(0, -5*abs(s)-2, 4, 6); paint("metal", lw=1.7); ell(0, 5*abs(s)+2, 4, 6); paint("metal", lw=1.7); c.restore()
    else:
        for i in range(3): leaf(-13, -28, 20-i*3, pi-.7+i*.45+.1*sin(p["f"]*2*pi))
    end()
    part(-2, -34); blob([(-17, -34), (-14, -50), (8, -52), (16, -38), (14, -20), (-12, -18)]); paint("main", ("light", "main", "dark"), -18, 18)
    if m == 0: gear(0, -34, 8, 8, "metal", p["f"]*pi/2)
    else: ell(1, -34, 6); paint("acc", lw=1.6); ell(1, -34, 2.5); paint("glow", lw=0)
    end()
    part(8, -72)                             # the horse's head
    c.save(); c.translate(0, -48); c.rotate(.09*w+(-.18 if p["cheer"] else 0)+(-.25 if p["hurt"] else 0)); c.translate(0, 48)
    if m == 0:
        for i in range(5): limb([(-9-i*.4, -52-i*7), (-18, -56-i*8)], 3.5, "acc")
    blob([(-13, -46), (-13, -72), (-4, -90), (8, -90), (18, -78), (33, -68), (31, -58), (17, -60), (12, -56), (14, -44)])
    paint("main", ("light", "main", "dark"), -16, 34)
    poly([(-4, -86), (-5, -100), (5, -89)]); paint("main", lw=2)
    if m: 
        for i in range(5): leaf(-7-i*1.5, -86+i*8, 15, pi-.5+i*.12+.12*sin(p["f"]*2*pi+i))
        poly([(8, -88), (17, -103), (14, -84)]); paint("glow", lw=1.6)
    else:
        c.move_to(20, -76); c.line_to(16, -59); c.set_line_width(3.4); c.set_source_rgb(*rgb(C["acc"])); c.stroke()
    eye(10, -77, 3, p["hurt"]); ell(28, -65, 1.5); paint("line", lw=0); c.restore(); end()
    part(18, -36); c.translate(13, -38); a = -1.9 if p["cheer"] else interp(w, [-1, 0, 1], [-2.5, -1.0, .45]); c.rotate(a)
    limb([(-6, 0), (4, 0)], 6, "dark")
    if m == 0: poly([(8, -4), (38, -5), (46, 0), (38, 5), (8, 4)]); paint("metal", ("ffffff", "metal", "metald"), -6, 6, y=True); rrect(4, -9, 5, 18, 2); paint("acc", lw=1.6)
    else: c.move_to(8, -4); c.curve_to(20, -13, 36, -11, 46, 0); c.curve_to(34, -3, 20, 1, 8, 5); c.close_path(); paint("hot", lw=2)
    ell(3, 0, 5); paint("light", lw=1.6); end()

def robe(m, w0, w1, top, cols=("clothl", "cloth", "accd"), sway=0):
    c.move_to(-w0, top); c.curve_to(-w0-3, top*.5, -w1, -12, -w1+sway, -2)
    for i in range(4):
        x = -w1+sway+(i+.5)*w1/2; c.curve_to(x-3, 3, x+3, 3, -w1+sway+(i+1)*w1/2, -2)
    c.curve_to(w1, -12, w0+3, top*.5, w0, top); c.close_path(); paint("cloth", cols, -w1, w1)

def bishop(m, p):
    w = p["w"]; k = p["ph"]; sway = 3*sin(k) if k is not None else 0
    part(0, -24); robe(m, 9, 21, -50, sway=sway)
    if m == 0: rrect(-4, -48, 8, 43, 2); paint("main", lw=1.4)
    else:
        for x, y in ((-8, -14), (7, -20), (1, -34)): ell(x, y, 2.6); paint("glow", lw=0)
    end()
    part(1, -56); ell(1, -56, 11, 10); paint("light", ("ffffff", "light", "main"), -12, 14); eye(4, -57, 2.6, p["hurt"]); eye(10, -57, 2.3, p["hurt"])
    if m == 0: blob([(-4, -50), (3, -40), (12, -50), (4, -51)]); paint("metal", lw=1.5)
    end()
    part(0, -78)
    if m == 0:
        c.move_to(-13, -62); c.curve_to(-19, -80, -5, -92, 1, -101); c.curve_to(8, -92, 20, -80, 15, -62); c.close_path(); paint("main", ("light", "main", "dark"), -16, 18)
        c.move_to(5, -95); c.line_to(1, -80); c.set_line_width(3); c.set_source_rgb(*rgb(C["line"])); c.stroke()
        rrect(-15, -67, 32, 6, 3); paint("acc", lw=1.8); ell(1, -103, 4); paint("glow", lw=1.8)
    else:
        c.move_to(-21, -61); c.curve_to(-22, -78, -6, -84, 0, -103); c.curve_to(8, -86, 24, -78, 23, -61); c.curve_to(10, -66, -8, -66, -21, -61); c.close_path(); paint("acc", ("clothl", "acc", "accd"), -22, 24)
        for x, y, r in ((-9, -70, 3.4), (8, -72, 4), (0, -86, 2.8)): ell(x, y, r, r*.8); paint("glow", lw=0)
        c.move_to(6, -92); c.line_to(3, -80); c.set_line_width(2.6); c.set_source_rgb(*rgb(C["line"])); c.stroke()
    end()
    part(22, -44); c.translate(15+max(0, w)*8, -40-(14 if p["cheer"] else 0)); c.rotate(-.35 if w < -.1 else .42*max(0, w))
    limb([(-10, 0), (0, 0)], 6, "cloth"); limb([(0, 34), (0, -30)], 3, "metald")
    pw = .55+.45*abs(w); glow(0, -38, 20*pw+4, "glow", .9*pw)
    if m == 0: rrect(-7, -47, 14, 17, 3); paint("main", lw=1.8); rrect(-4, -44, 8, 11, 2); paint("eye", lw=1.2); limb([(-3, -50), (3, -50)], 2, "metald")
    else: c.move_to(-11, -36); c.curve_to(-9, -53, 9, -53, 11, -36); c.close_path(); paint("hot", lw=1.8); ell(-3, -42, 2); paint("eye", lw=0); ell(4, -44, 2); paint("eye", lw=0)
    ell(0, 0, 4.6); paint("light", lw=1.6); end()

def rook(m, p):
    w = p["w"]; feet(p, 13, 10, "dark", 14)
    arm = interp(w, [-1, 0, 1], [-34, 0, 14]) - (30 if p["cheer"] else 0)
    part(-22, -40); limb([(-20, -48), (-27, -36+arm)], 7, "dark"); ell(-27, -33+arm, 8); paint("metald", lw=2); end()
    part(0, -26)
    if m == 0: poly([(-23, -40), (23, -40), (25, -9), (-25, -9)]); paint("main", ("light", "main", "dark"), -26, 26)
    else: blob([(-24, -44), (24, -44), (22, -22), (29, -6), (0, -11), (-29, -6), (-22, -22)]); paint("metal", ("C7A67F", "metal", "metald"), -26, 26)
    if m == 0:
        rrect(-12, -32, 24, 15, 4); paint("line", lw=1.8); g = .6+.4*abs(w); glow(0, -24, 17, "hot", g)
        for i in range(-2, 3): limb([(i*4.6, -30), (i*4.6, -19)], .8, "metal")
    else: ell(2, -24, 10, 7); paint("line", lw=1.8); poly([(-4, -28), (0, -23), (4, -28)]); paint("eye", lw=0); glow(2, -23, 12, "hot", .5*abs(w)+.15)
    end()
    part(0, -52); 
    if m == 0:
        rrect(-24, -64, 48, 26, 3); paint("main", ("light", "main", "dark"), -25, 25)
        for x in (-19, 19): ell(x, -43, 2); paint("metal", lw=1)
    else: blob([(-24, -40), (-26, -64), (26, -64), (24, -40), (0, -37)]); paint("metal", ("C7A67F", "metal", "metald"), -26, 26); leaf(-22, -44, 14, 1.2); leaf(-19, -48, 11, .2)
    for x in (4, 15): eye(x, -52, 4, p["hurt"])
    if not p["hurt"]: c.move_to(-3, -60); c.line_to(8, -56); c.move_to(21, -60); c.line_to(13, -56); c.set_line_width(2.6); c.set_source_rgb(*rgb(C["line"])); c.stroke()
    end()
    for i, x in enumerate((-28, -8.5, 11)):
        part(x+8, -72); rrect(x, -80, 17, 20, 2); paint("main", ("light", "main", "dark") if m == 0 else ("C7A67F", "metal", "metald"), x, x+18)
        if m: ell(x+8.5, -79, 8, 4); paint("5FBF62", lw=1.6)
        else: rrect(x, -66, 17, 5, 1); paint("acc", lw=1.4)
        end()
    part(24, -36); limb([(20, -48), (29+max(0, w)*10, -34+arm)], 7, "dark"); ell(30+max(0, w)*10, -31+arm, 10); paint("metal", lw=2); end()

def queen(m, p):
    w = p["w"]; k = p["ph"]; sway = 3*sin(k) if k is not None else 1.2*sin(p["f"]*2*pi); fl = sin(p["f"]*2*pi)
    part(-10, -58)
    if m:                                    # moth wings
        for s, col in ((-1, "acc"), (1, "clothl")):
            c.save(); c.translate(-3, -56); c.scale(s*(.8+.16*fl), 1); blob([(0, 0), (12, -32), (38, -38), (40, -14), (22, 0), (30, 20), (14, 24)]); paint(col, lw=2)
            ell(26, -20, 6); paint("glow", lw=1.4); ell(26, -20, 2.4); paint("accd", lw=0); c.restore()
    else:                                    # copper collar coils
        for r in (24, 18): c.arc(0, -62, r, pi*1.02, pi*1.98); c.set_line_width(6.5); c.set_source_rgb(*rgb(C["line"])); c.stroke(); c.arc(0, -62, r, pi*1.03, pi*1.97); c.set_line_width(3); c.set_source_rgb(*rgb(C["hot"])); c.stroke()
    end()
    part(0, -22); robe(m, 6, 25, -48, ("clothl", "cloth", "accd") if m == 0 else ("light", "main", "dark"), sway)
    for i in range(3):
        if m == 0: gear(-13+i*13, -11, 5, 6, "main", p["f"]*pi/3)
        else: ell(-13+i*13, -11-i % 2*4, 3); paint("glow", lw=1)
    end()
    part(0, -52); blob([(-10, -60), (10, -60), (7, -46), (11, -38), (-11, -38), (-7, -46)]); paint("main", ("light", "main", "dark"), -11, 11); end()
    part(1, -72); 
    if m: blob([(-13, -78), (-3, -86), (12, -82), (6, -70), (-10, -58), (-16, -60)]); paint("accd", lw=1.8)
    ell(2, -72, 10.5, 11); paint("light", ("ffffff", "F7E3C0" if m == 0 else "D9F7EA", "main"), -10, 14); eye(4, -73, 2.6, p["hurt"]); eye(10, -73, 2.3, p["hurt"])
    c.arc(8, -67, 3, .2, pi-.6); c.set_line_width(1.6); c.set_source_rgb(*rgb(C["acc"])); c.stroke(); end()
    part(1, -90); pts = [(-11, -79)]
    for i in range(5): pts += [(-15+i*8, -93-(4 if i == 2 else 0)), (-10+i*7, -84)]
    pts[-1] = (13, -79); poly(pts); paint("glow", lw=1.8)
    for i in range(5): ell(-15+i*8, -95-(4 if i == 2 else 0), 2.7); paint("acc", lw=1.3)
    end()
    part(16, -54); up = 1 if p["cheer"] else max(0, abs(w)); hx, hy = 17+max(0, w)*10, -46-up*16
    limb([(7, -56), (12, -46), (hx, hy)], 4.5, "main"); glow(hx+2, hy-3, 9+13*abs(w), "glow", .95); ell(hx+2, hy-3, 4); paint("eye", lw=1.2); end()

def king(m, p):
    w = p["w"]; feet(p, 10, 8, "dark", 14)
    part(-8, -34); c.move_to(-14, -62); c.curve_to(-30, -40, -28, -20, -33+(3*sin(p["f"]*2*pi)), -4); c.curve_to(-18, -8, -4, -6, 8, -8); c.line_to(12, -60); c.close_path(); paint("cloth", ("clothl", "cloth", "accd"), -34, 14); end()
    part(0, -34); blob([(-18, -56), (18, -56), (24, -32), (17, -9), (-17, -9), (-24, -32)]); paint("main", ("light", "main", "dark"), -24, 24)
    rrect(-20, -28, 40, 7, 3); paint("acc", lw=1.8); ell(3, -24.5, 6); paint("glow", lw=1.8); end()
    part(1, -66); ell(1, -66, 14, 13); paint("light", ("ffffff", "F3D9B0" if m == 0 else "C8EBD9", "main"), -14, 18); eye(5, -68, 2.8, p["hurt"]); eye(12, -68, 2.4, p["hurt"])
    blob([(-9, -64), (2, -61), (17, -63), (14, -48), (4, -42), (-5, -50)]); paint("metal" if m == 0 else "7CCB7F", lw=1.8); end()
    part(0, -88)
    if m:
        for s in (-1, 1): limb([(s*8, -80), (s*18, -92), (s*17, -103)], 3, "metal"); limb([(s*18, -92), (s*27, -98)], 3, "metal")
    rrect(-13, -86, 28, 9, 3); paint("glow", lw=1.8); poly([(-13, -85), (-16, -97), (-6, -90), (1, -100), (8, -90), (18, -97), (15, -85)]); paint("glow", lw=1.8)
    if m == 0: limb([(1, -98), (1, -104)], 2.6, "metal"); limb([(-5, -106), (7, -106)], 4, "metal")
    else: c.arc(1, -104, 6, .5, 2*pi-.9); c.arc_negative(4, -106, 5, 2*pi-1.4, .8); c.close_path(); paint("eye", lw=1.5)
    end()
    part(22, -42); c.translate(18, -42); c.rotate(-.5 if p["cheer"] else interp(w, [-1, 0, 1], [-1.5, 0, 1.45])); limb([(-10, 4), (0, 0)], 7, "main"); limb([(0, 16), (0, -34)], 3.6, "metald")
    if m == 0: rrect(-14, -48, 28, 17, 4); paint("metal", ("ffffff", "metal", "metald"), -48, -30, y=True); rrect(-4, -49, 8, 19, 1); paint("acc", lw=1.4)
    else: blob([(-12, -34), (-14, -48), (0, -54), (14, -48), (12, -34)]); paint("metald", lw=2); poly([(12, -46), (23, -42), (12, -37)]); paint("glow", lw=1.4); poly([(-5, -50), (0, -60), (5, -50)]); paint("glow", lw=1.4)
    ell(0, 0, 5.4); paint("light", lw=1.6); end()

DRAW = [pawn, knight, bishop, rook, queen, king]; NAMES = ["pawn", "knight", "bishop", "rook", "queen", "king"]

def shadow(a=1, w=26):
    c.save(); c.scale(1, .32); g = cairo.RadialGradient(0, 0, 0, 0, 0, w); g.add_color_stop_rgba(0, 0, 0, 0, .5*a); g.add_color_stop_rgba(.6, 0, 0, 0, .35*a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.arc(0, 0, w, 0, 2*pi); c.fill(); c.restore()

def sprite(m, k, row, col):
    """row 0: idle 0-5, guard 6, hit 7, cheer 8-9; row 1: walk 0-7; row 2: attack 0-9; row 3: defeat 0-9"""
    global C, die, pn
    C = PAL[m]; die = None; pn = 0
    p = dict(ph=None, w=0, f=0, hurt=False, cheer=False); lean = bob = 0; sq = 1
    if row == 0:
        p["f"] = col/6; sq = 1+.018*sin(col/6*2*pi)
        if col == 6: p["w"] = -.35; lean = -.07; p["f"] = 0
        if col == 7: p["hurt"] = True; lean = -.24; p["f"] = 0
        if col > 7: p["cheer"] = True; bob = -6*(col-8); p["f"] = 0
    elif row == 1: p["ph"] = col/8*2*pi; p["f"] = col/8; bob = -abs(sin(p["ph"]))*3; lean = .05
    elif row == 2:
        t = col/9; p["f"] = t; p["w"] = interp(t, [0, .33, .56, .78, 1], [0, -1, 1, 1, 0]); lean = p["w"]*.13
    else:
        t = col/9; p["f"] = t; p["hurt"] = True; die = (k, t) if k < 5 else None; lean = -.24*(1-min(1, t*2))
    shadow(1 if row < 3 else max(0, 1-col/9), 24+k*1.6)
    c.save(); c.translate(0, bob); c.scale(1/sq, sq); c.rotate(lean if row != 3 or k == 5 else -.1)
    if row == 3 and k == 5: q = interp(t, [0, .25, .8], [0, 0, 1]); c.translate(46*q, -12*q); c.rotate(-1.42*q)
    DRAW[k](m, p); c.restore(); die = None

def surface(w, h):
    global c
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s); return s
def save(s, n): s.write_to_png(os.path.join(OUT, n))

def sheets():
    for m in (0, 1):
        for k in range(6):
            for d, dn in ((1, "r"), (-1, "l")):
                s = surface(CW*10, CH*4)
                for row, n in ((0, 10), (1, 8), (2, 10), (3, 10)):
                    for i in range(n):
                        c.save(); c.rectangle(i*CW, row*CH, CW, CH); c.clip(); c.translate(i*CW+(FX if d > 0 else CW-FX), row*CH+FY); c.scale(d*.88, .88); sprite(m, k, row, i); c.restore()
                save(s, "%s_%s_%s.png" % ("sun" if m == 0 else "moon", NAMES[k], dn))
    s = surface(40*6, 40*2)                  # small versions for the panel
    for m in (0, 1):
        for k in range(6):
            c.save(); c.rectangle(k*40, m*40, 40, 40); c.clip(); c.translate(k*40+18, m*40+38); c.scale(.34, .34); sprite(m, k, 0, 0); c.restore()
    save(s, "mini.png")

def effects():
    global C
    s = surface(32*4, 32*12)
    def cell(r, i): c.save(); c.translate(i*32+16, r*32+16)
    for i in range(4):
        C = SUN; cell(0, i); gear(0, 0, 10, 8, "main", i*pi/16); c.restore()
        cell(1, i); c.rotate(i*pi/4); pts = [(-10+j*2.5, (-5, 5)[j % 2]) for j in range(9)]; limb(pts, 1.8, "metal"); c.restore()
        cell(2, i); glow(0, 0, 14-i*2, "glow", 1); poly([(q*cos(a), q*sin(a)) for j in range(8) for a, q in [(j*pi/4+i*.3, (10-i*2 if j % 2 == 0 else 3))]]); paint("eye", lw=0); c.restore()
        cell(3, i); glow(0, 0, 9+i*2, "D8D0C8", .75-i*.16); c.restore()
        C = MOON; cell(4, i); leaf(-8, 0, 17, 0) if i == 0 else (c.rotate(i*pi/4), leaf(-8, 0, 17, 0)); c.restore()
        cell(5, i); c.rotate(i*pi/4); ell(0, 0, 8, 4); paint("clothl", lw=1.4); c.restore()
        cell(6, i); q = (1, .6, .25, .6)[i]
        for sg in (-1, 1): c.save(); c.scale(sg*q, 1); blob([(0, 0), (5, -11), (13, -9), (9, 1), (10, 9), (3, 6)]); paint("clothl", lw=1.5); c.restore()
        glow(0, 0, 13, "glow", .5); limb([(0, -4), (0, 5)], 2, "accd"); c.restore()
        C = SUN; cell(7, i); glow(0, 0, 15, "glow", 1); ell(0, 0, 5+i % 2); paint("eye", lw=0); c.set_line_width(1.8); c.set_source_rgb(*rgb("FFFFFF"))
        r = random.Random(i)
        for j in range(4):
            a = j*pi/2+r.random(); c.move_to(4*cos(a), 4*sin(a)); c.line_to(9*cos(a+.5), 9*sin(a+.5)); c.line_to(14*cos(a), 14*sin(a))
        c.stroke(); c.restore()
        C = MOON; cell(8, i); glow(0, 0, 15, "clothl", 1); ell(0, 0, 5+i % 2); paint("eye", lw=0); c.restore()
        C = SUN; cell(9, i); poly([(q*cos(a), q*sin(a)) for j in range(10) for a, q in [(j*pi/5-pi/2+i*.3, 12 if j % 2 == 0 else 5)]]); paint("glow", lw=1.6); c.restore()
        cell(10, i); glow(0, 0, 14+i % 2, "glow", .9); ell(0, 0, 6); paint("eye", lw=0); c.restore()
        C = MOON; cell(11, i); glow(0, 0, 14+i % 2, "hot", .9); ell(0, 0, 6); paint("eye", lw=0); c.restore()
    save(s, "fx.png")
    s = surface(200*6, 80)
    for i in range(6):
        c.save(); c.translate(i*200+100, 40); c.scale(1, .38); c.arc(0, 0, 18+i*15, 0, 2*pi); c.restore(); c.set_line_width(9-i*1.2); c.set_source_rgba(1, .95, .8, .95-i*.16); c.stroke()
    save(s, "ring.png")
    s = surface(88*6, 66)                    # square markers
    def tile(i, col, a, inset=3, edge=True):
        c.rectangle(i*88+inset, inset, 88-2*inset, 66-2*inset); c.set_source_rgba(*rgb(col), a); c.fill_preserve() if edge else c.fill()
        if edge: c.set_source_rgba(*rgb(col), .95); c.set_line_width(3); c.stroke()
    tile(0, "FFE45C", .42); tile(4, "FF4030", .5); tile(5, "7FD8FF", .12); tile(2, "FF7A4A", .32); tile(3, "FFE45C", .24, 0, False)
    c.save(); c.translate(88*1+44, 33); c.scale(1, .68); c.arc(0, 0, 13, 0, 2*pi); c.restore(); c.set_source_rgba(1, .93, .45, .85); c.fill_preserve(); c.set_source_rgba(.2, .12, 0, .7); c.set_line_width(2); c.stroke()
    save(s, "marks.png")

def background():
    global C
    W, H, BX, BY, SW, SH = 1024, 768, 28, 150, 88, 66
    s = surface(W, H); C = SUN; r = random.Random(5)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *rgb("171C38")); g.add_color_stop_rgb(.45, *rgb("3A2F5C")); g.add_color_stop_rgb(1, *rgb("1B1830")); c.set_source(g); c.paint()
    for i in range(90): x, y = r.random()*740, r.random()*150; c.arc(x, y, r.random()*1.3+.3, 0, 7); c.set_source_rgba(1, 1, .9, r.random()*.8); c.fill()
    glow(120, 150, 210, "FF9A3C", .5); glow(640, 60, 150, "9FE8FF", .45); c.arc(640, 60, 24, 0, 7); c.set_source_rgb(*rgb("EAFBFF")); c.fill(); c.arc(630, 54, 4, 0, 7); c.arc(648, 68, 6, 0, 7); c.set_source_rgba(*rgb("B9DCE6"), .8); c.fill()
    # foundry skyline on the left, forest on the right
    c.set_source_rgb(*rgb("2A1E38")); x = 0
    while x < 360:
        w = r.randint(22, 48); h = r.randint(26, 84); c.rectangle(x, 152-h, w, h+10); c.fill()
        if r.random() < .6: c.rectangle(x+w*.3, 152-h-24, 9, 26); c.fill(); glow(x+w*.3+4, 152-h-26, 12, "FF9A3C", .7); c.set_source_rgb(*rgb("2A1E38"))
        for q in range(3):
            if r.random() < .6: c.rectangle(x+6+q*10, 152-h+10+r.randint(0, 12), 4, 6); c.set_source_rgb(*rgb("FFC35A")); c.fill(); c.set_source_rgb(*rgb("2A1E38"))
        x += w-2
    for layer, col in ((0, "28405A"), (1, "1D2C44")):
        for i in range(16):
            x = 395+i*24+r.randint(-8, 8); h = r.randint(48, 96)-layer*20; c.set_source_rgb(*rgb(col))
            for q in range(3): c.move_to(x-20+q*4, 156-h*q*.27); c.line_to(x, 156-h*(.5+q*.25)); c.line_to(x+20-q*4, 156-h*q*.27); c.close_path(); c.fill()
    # board frame, front edge and squares
    rrect(BX-14, BY-12, SW*8+28, SH*8+48, 8); g = cairo.LinearGradient(0, BY, 0, BY+SH*8+36); g.add_color_stop_rgb(0, *rgb("7A5233")); g.add_color_stop_rgb(1, *rgb("4A2D1B")); c.set_source(g); c.fill_preserve(); c.set_line_width(3); c.set_source_rgb(*rgb("1E1210")); c.stroke()
    c.rectangle(BX-4, BY-4, SW*8+8, SH*8+8); c.set_source_rgb(*rgb("D9A441")); c.set_line_width(2.5); c.stroke()
    for y in range(8):
        for x in range(8):
            a, b = (("EFD9AE", "DDC08C") if (x+y) % 2 == 0 else ("6F7FA6", "586790")); X, Y = BX+x*SW, BY+y*SH
            g = cairo.LinearGradient(X, Y, X+SW, Y+SH); g.add_color_stop_rgb(0, *rgb(a)); g.add_color_stop_rgb(1, *rgb(b)); c.rectangle(X, Y, SW, SH); c.set_source(g); c.fill()
            for i in range(5): px, py = X+r.random()*SW, Y+r.random()*SH; c.move_to(px, py); c.line_to(min(X+SW, px+r.random()*26), py+r.random()*2-1); c.set_line_width(1); c.set_source_rgba(0, 0, 0, .05); c.stroke()
            c.rectangle(X+.5, Y+.5, SW-1, SH-1); c.set_source_rgba(0, 0, 0, .16); c.set_line_width(1); c.stroke()
    # side panel
    rrect(762, 14, 250, 740, 10); c.set_source_rgb(*rgb("221D3B")); c.fill_preserve(); c.set_source_rgb(*rgb("D9A441")); c.set_line_width(2.5); c.stroke()
    rrect(774, 150, 226, 258, 6); c.set_source_rgb(*rgb("17132B")); c.fill()
    s.write_to_png(os.path.join(OUT, "back.png"))

def icon():
    s = surface(256, 256); global C; C = SUN; rrect(6, 6, 244, 244, 40); g = cairo.LinearGradient(0, 0, 256, 256)
    g.add_color_stop_rgb(0, *rgb("FF9A3C")); g.add_color_stop_rgb(.5, *rgb("5A3F86")); g.add_color_stop_rgb(1, *rgb("2E8F8C")); c.set_source(g); c.fill_preserve(); c.set_source_rgb(*rgb("1E1210")); c.set_line_width(6); c.stroke()
    c.save(); c.translate(82, 226); c.scale(1.55, 1.75); sprite(0, 1, 2, 5); c.restore(); c.save(); c.translate(184, 226); c.scale(-1.55, 1.75); sprite(1, 1, 2, 3); c.restore(); save(s, "icon.png")

if __name__ == "__main__":
    sheets(); effects(); background(); icon()
