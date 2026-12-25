#!/usr/bin/env python3
"""Draws the 2160x720 banner and the 512x512 snap icon.
Needs cairocffi and the Cinzel and Cinzel Decorative fonts (both free, SIL OFL)."""
import cairocffi as cairo, random, os
from math import pi, sin, cos
import make_art as A
from make_art import rgb, SUN, MOON
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H, HZ = 2160, 720, 400                   # HZ is the horizon

def lin(x0, y0, x1, y1, *stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for p, h, *a in stops: g.add_color_stop_rgba(p, *rgb(h), a[0] if a else 1)
    return g

def fighter(m, k, row, col, x, y, s, d):
    c = A.c; c.save(); c.translate(x, y); c.scale(d*s, s); A.sprite(m, k, row, col); c.restore()

def fx(name, x, y, s, r=0):
    c = A.c; c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); A.C = SUN if name in ("gear", "spark") else MOON
    if name == "gear": A.gear(0, 0, 10, 8, "main")
    elif name == "leaf": A.leaf(-8, 0, 17, 0)
    elif name == "moth":
        for g in (-1, 1): c.save(); c.scale(g*.8, 1); A.blob([(0, 0), (5, -11), (13, -9), (9, 1), (10, 9), (3, 6)]); A.paint("clothl", lw=1.5); c.restore()
        A.limb([(0, -4), (0, 5)], 2, "accd")
    c.restore()

def banner():
    s = A.surface(W, H); c = A.c; r = random.Random(11); A.C = SUN
    c.set_source(lin(0, 0, W, 0, (0, "5A2A3C"), (.32, "43305F"), (.62, "24305C"), (1, "12304A"))); c.paint()
    c.set_source(lin(0, 0, 0, HZ, (0, "0B0D20", .75), (1, "0B0D20", 0))); c.paint()
    for i in range(170): c.arc(r.random()*W, r.random()*300, r.random()*2+.5, 0, 7); c.set_source_rgba(1, 1, .92, r.random()*.8); c.fill()
    A.glow(280, HZ, 640, "FF8A2B", .6); A.glow(2010, 122, 420, "9FE8FF", .5)
    c.arc(2010, 122, 66, 0, 7); c.set_source_rgb(*rgb("EAFBFF")); c.fill()
    for x, y, q in ((1988, 104, 12), (2030, 142, 17), (2026, 92, 7)): c.arc(x, y, q, 0, 7); c.set_source_rgba(*rgb("B9DCE6"), .8); c.fill()
    x = -10                                 # foundry
    while x < 1060:
        w = r.randint(56, 120); h = r.randint(50, 210)*(1-x/1900); c.rectangle(x, HZ-h, w+2, h+4); c.set_source_rgb(*rgb("24182F")); c.fill()
        if r.random() < .6: c.rectangle(x+w*.3, HZ-h-60, 22, 64); c.fill(); A.glow(x+w*.3+11, HZ-h-64, 34, "FF9A3C", .8)
        for q in range(int(w/22)-1):
            for v in range(3):
                if r.random() < .4 and h > 60+v*26: c.rectangle(x+14+q*22, HZ-h+16+v*26, 9, 14); c.set_source_rgb(*rgb("FFC35A")); c.fill()
        x += w
    for layer, col in ((0, "245064"), (1, "143246")):   # forest
        for i in range(34):
            x = 1050+i*35+r.randint(-14, 14); h = (r.randint(120, 230)-layer*50)*min(1, .3+i/14); c.set_source_rgb(*rgb(col))
            for q in range(3): c.move_to(x-44+q*9, HZ+4-h*q*.27); c.line_to(x, HZ-h*(.5+q*.25)); c.line_to(x+44-q*9, HZ+4-h*q*.27); c.close_path(); c.fill()
    rows = [HZ, 425, 462, 516, 596, 730]     # chessboard running to the horizon
    X = lambda i, y: W/2+(i-8)*(110+(y-HZ)*.72)
    for j in range(5):
        for i in range(-4, 20):
            y0, y1 = rows[j], rows[j+1]; c.move_to(X(i, y0), y0); c.line_to(X(i+1, y0), y0); c.line_to(X(i+1, y1), y1); c.line_to(X(i, y1), y1); c.close_path()
            c.set_source_rgb(*rgb("E3C893" if (i+j) % 2 else "56658F")); c.fill()
    c.rectangle(0, HZ, W, H-HZ); c.set_source(lin(0, HZ, 0, H, (0, "141230", .72), (.4, "141230", .18), (1, "141230", .3))); c.fill()
    c.rectangle(0, HZ, W, H-HZ); c.set_source(lin(0, 0, W, 0, (0, "FF7A2B", .3), (.45, "FF7A2B", 0), (.55, "30C8C0", 0), (1, "30C8C0", .3))); c.fill()
    # the two armies
    for m, d in ((0, 1), (1, -1)):
        P = lambda x: x if m == 0 else W-x
        fighter(m, 5, 0, 0, P(118), 566, 2.35, d); fighter(m, 4, 0, 8, P(560), 552, 2.0, d); fighter(m, 2, 2, 5, P(345), 566, 2.3, d)
        fighter(m, 3, 1, 1, P(232), 700, 2.55, d); fighter(m, 0, 1, 2, P(480), 700, 2.6, d); fighter(m, 0, 2, 5, P(665), 704, 2.6, d)
    A.C = SUN; A.glow(W/2, 565, 230, "FFE79B", .75)
    fighter(0, 1, 2, 5, 938, 694, 2.75, 1); fighter(1, 1, 2, 5, 1222, 694, 2.75, -1)
    A.C = SUN; A.glow(W/2, 604, 120, "FFFFFF", .95); c = A.c
    A.poly([(W/2+q*cos(a), 604+q*sin(a)) for j in range(20) for a, q in [(j*pi/10+.1, (82 if j % 4 == 0 else 52) if j % 2 == 0 else 20)]]); A.paint("FFF3B8", lw=0)
    for n, x, y, z, a in (("gear", 1066, 500, 1.7, .3), ("gear", 890, 455, 1.4, 1), ("gear", 1030, 428, 1.2, .8), ("leaf", 1098, 520, 1.7, -.9), ("leaf", 1300, 545, 1.7, .6), ("moth", 1100, 418, 1.4, .3), ("moth", 1290, 480, 1.3, -.3), ("leaf", 1090, 690, 1.9, .2), ("gear", 1062, 672, 1.3, 0)): fx(n, x, y, z, a)
    # title
    def title(txt, font, size, y, w0, fill, weight):
        c.select_font_face(font, weight=weight); c.set_font_size(size); e = c.text_extents(txt); x = W/2-e[2]/2-e[0]
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        for i in range(8, 0, -1): c.move_to(x, y+6); c.text_path(txt); c.set_line_width(w0+i*7); c.set_source_rgba(0, 0, 0, .07); c.stroke()
        c.move_to(x, y); c.text_path(txt); c.set_line_width(w0); c.set_source_rgb(*rgb("24122B")); c.stroke_preserve()
        c.set_source(fill(x, e[2])); c.fill(); return x, e[2]
    title("HollyGambit", "Cinzel Decorative Black", 190, 232, 26, lambda x, w: lin(x, 0, x+w, 0, (0, "FFB347"), (.42, "FFE79B"), (.58, "DDF7DC"), (1, "62D9C6")), cairo.FONT_WEIGHT_BOLD)
    title("Chess where every capture is a duel", "Cinzel", 50, 330, 10, lambda x, w: lin(0, 0, 1, 0, (0, "FFF6E4"), (1, "FFF6E4")), cairo.FONT_WEIGHT_BOLD)
    s.write_to_png(os.path.join(ROOT, "hollygambit-banner.png"))

def icon():
    s = A.surface(512, 512); c = A.c; c.scale(2, 2); A.C = SUN
    A.rrect(6, 6, 244, 244, 44); c.set_source(lin(0, 0, 256, 256, (0, "FF9A3C"), (.5, "5A3F86"), (1, "2E8F8C"))); c.fill_preserve(); c.save(); c.clip()
    for j in range(2):
        for i in range(8): c.rectangle(i*36-16, 196+j*30, 36, 30); c.set_source_rgba(*rgb("E3C893" if (i+j) % 2 else "3F4C78"), .9); c.fill()
    A.glow(128, 128, 92, "FFE79B", .9)
    fighter(0, 1, 2, 3, 72, 232, 1.72, 1); fighter(1, 1, 2, 3, 184, 232, 1.72, -1); c.restore()
    A.rrect(6, 6, 244, 244, 44); c.set_line_width(7); c.set_source_rgb(*rgb("1E1210")); c.stroke()
    p = os.path.join(ROOT, "snap", "gui"); os.makedirs(p, exist_ok=True); s.write_to_png(os.path.join(p, "hollygambit.png"))

if __name__ == "__main__": banner(); icon()
