#!/usr/bin/env python3
"""Synthesises every sound used by HollyGambit.  Needs: pip install numpy"""
import numpy as np, wave, os
R = 22050; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sfx"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(4)
def T(s): return np.arange(int(round(R*s)))/R
def noise(n, k=1): return np.convolve(rng.uniform(-1, 1, n), np.ones(k)/k**.5, "same")
def tone(f, s, d, h=(1,)): t = T(s); return sum(a*np.sin(2*np.pi*f*(i+1)*t) for i, a in enumerate(h))*np.exp(-t*d)
def sweep(a, b, s, d=0): t = T(s); f = a*(b/a)**(t/s); return np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*d)
def mix(*p):
    n = max(int(o*R)+len(x) for o, x in p); y = np.zeros(n)
    for o, x in p: i = int(o*R); y[i:i+len(x)] += x
    return y
def save(n, y, v=.8):
    y = y/np.abs(y).max()*v; f = min(200, len(y)); y[-f:] *= np.linspace(1, 0, f)
    with wave.open(os.path.join(OUT, n+".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((y*32767).astype("<i2").tobytes())
metal = lambda f, s=.35: sum(tone(f*k, s, 9+2*i)*(.9**i) for i, k in enumerate((1, 1.47, 2.09, 2.56, 3.9)))
save("step", noise(1300, 14)*np.exp(-np.arange(1300)/300), .28)
save("clash", mix((0, metal(1250)), (0, noise(900)*np.exp(-np.arange(900)/200))), .55)
save("jab", noise(1800, 5)*np.sin(np.linspace(0, np.pi, 1800))**2, .45)
save("leap", mix((0, sweep(210, 760, .24, 3)), (.05, sweep(300, 900, .2, 6)*.4)), .4)
save("beam", mix((0, sweep(1500, 700, .55, 2)*(1+.5*np.sin(2*np.pi*38*T(.55)))), (0, sweep(750, 350, .55, 2)*.7)), .45)
save("storm", noise(13000, 3)*np.sign(np.sin(2*np.pi*57*T(13000/R)))*np.exp(-T(13000/R)*3)*(rng.random(13000) > .3), .5)
save("slam", mix((0, sweep(150, 38, .6, 6)), (0, noise(6000, 22)*np.exp(-np.arange(6000)/1500))), .85)
save("whack", mix((0, sweep(300, 70, .22, 12)), (0, metal(520, .3)*.4), (.05, sweep(500, 2200, .7, 2)*.35)), .7)
save("gears", mix(*[(rng.uniform(0, .5), metal(rng.uniform(900, 2600), .14)*rng.uniform(.3, 1)) for _ in range(11)]), .5)
save("leaves", mix(*[(i*.06, noise(2600, 2)*np.sin(np.linspace(0, np.pi, 2600))*rng.uniform(.3, 1)) for i in range(8)], (0, sweep(900, 300, .5, 4)*.5)), .42)
save("place", mix((0, tone(210, .12, 34, (1, .4))), (0, noise(500, 6)*np.exp(-np.arange(500)/90))), .5)
save("click", tone(880, .05, 60), .25)
save("check", mix((0, tone(660, .25, 9, (1, .4, .2))), (.13, tone(880, .4, 8, (1, .4, .2)))), .45)
save("star", mix(*[(i*.05, tone(f, .4, 8)) for i, f in enumerate((1047, 1319, 1568, 2093))]), .4)
save("win", mix(*[(o, tone(f, .7, 4, (1, .5, .25, .12))) for o, f in ((0, 392), (.16, 523), (.32, 659), (.48, 784), (.48, 523), (.8, 1047), (.8, 659))]), .6)
save("draw", mix((0, tone(440, .6, 5, (1, .4))), (.25, tone(370, .8, 4, (1, .4)))), .45)
