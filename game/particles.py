import math
import random
import pygame
from .settings import C, VW, VH
from . import utils

AMBIENT = {
    'leaf':   dict(c=[(150, 230, 120), (255, 214, 140)], vx=(-18, -6), vy=(6, 18),  g=0,   life=(4, 7), size=2, glow=False, rate=5),
    'spore':  dict(c=[C['magenta'], C['venom']],        vx=(-6, 6),   vy=(-8, -2), g=0,   life=(4, 8), size=1, glow=True,  rate=6),
    'dust':   dict(c=[(150, 130, 190), (110, 95, 150)], vx=(-5, 5),   vy=(2, 8),   g=0,   life=(4, 8), size=1, glow=False, rate=4),
    'ember':  dict(c=[C['ember'], C['gold']],           vx=(-8, 8),   vy=(-26, -10), g=0, life=(2, 5), size=2, glow=True,  rate=8),
    'snow':   dict(c=[(235, 245, 255), (200, 225, 250)],vx=(-14, -4), vy=(14, 30), g=0,   life=(4, 8), size=2, glow=False, rate=10),
    'bubble': dict(c=[(140, 230, 230), C['cyan']],      vx=(-4, 4),   vy=(-22, -10), g=0, life=(3, 6), size=2, glow=True,  rate=6),
    'mote':   dict(c=[C['magenta'], C['cyan']],         vx=(-10, 10), vy=(-12, 12), g=0,  life=(3, 6), size=1, glow=True,  rate=8),
}

class Particles:
    def __init__(self):
        self.parts = []
        self.texts = []
        self._acc = 0.0

    def clear(self):
        self.parts.clear(); self.texts.clear()

    def _add(self, x, y, vx, vy, life, color, size, grav=0, glow=False, wob=0):
        if len(self.parts) > 420:
            self.parts.pop(0)
        self.parts.append(dict(x=x, y=y, vx=vx, vy=vy, t=0.0, life=life,
                               c=color, s=size, g=grav, glow=glow, wob=wob, ph=random.random() * 6.28))

    def burst(self, x, y, color, n=10, spd=90, life=.5, grav=220, size=2, glow=False):
        for _ in range(n):
            a = random.random() * 6.283
            v = spd * (0.35 + random.random() * 0.65)
            self._add(x, y, math.cos(a) * v, math.sin(a) * v - spd * .2,
                      life * (0.6 + random.random() * .7), color, size, grav, glow)

    def ring(self, x, y, color, n=16, spd=110, life=.5, glow=True):
        for i in range(n):
            a = i / n * 6.283
            self._add(x, y, math.cos(a) * spd, math.sin(a) * spd, life, color, 2, 0, glow)

    def trail(self, x, y, color, size=2):
        self._add(x, y, random.uniform(-8, 8), random.uniform(-8, 8), .3, color, size, 0, True)

    def teleport_fx(self, x, y):
        self.ring(x, y, C['cyan'], 20, 150, .6)
        self.ring(x, y, C['magenta'], 14, 90, .8)
        self.burst(x, y, C['white'], 12, 60, .5, 0, 1, True)

    def add_text(self, x, y, s, color, size=10):
        if len(self.texts) > 40:
            self.texts.pop(0)
        self.texts.append(dict(x=x, y=y, s=str(s), c=color, t=0.0, life=0.9, size=size))

    def ambient(self, biome, camx, camy, dt):
        cfg = AMBIENT.get(biome)
        if not cfg: return
        self._acc += cfg['rate'] * dt
        while self._acc >= 1:
            self._acc -= 1
            x = camx + random.uniform(-20, VW + 20)
            y = camy + random.uniform(0, VH)
            self._add(x, y, random.uniform(*cfg['vx']), random.uniform(*cfg['vy']),
                      random.uniform(*cfg['life']), random.choice(cfg['c']),
                      cfg['size'], cfg['g'], cfg['glow'], wob=14)

    def update(self, dt):
        alive = []
        for p in self.parts:
            p['t'] += dt
            if p['t'] >= p['life']: continue
            p['vy'] += p['g'] * dt
            p['x'] += (p['vx'] + math.sin(p['t'] * 2 + p['ph']) * p['wob']) * dt
            p['y'] += p['vy'] * dt
            alive.append(p)
        self.parts = alive
        self.texts = [t for t in self.texts if (t.__setitem__('t', t['t'] + dt) or t['t'] < t['life'])]
        for t in self.texts:
            t['y'] -= 26 * dt

    def draw(self, surf, ox, oy):
        for p in self.parts:
            k = 1 - p['t'] / p['life']
            x, y = int(p['x'] - ox), int(p['y'] - oy)
            if -8 <= x <= VW + 8 and -8 <= y <= VH + 8:
                if p['glow'] and k > .3:
                    g = utils.glow(5, p['c'])
                    surf.blit(g, (x - 5, y - 5), special_flags=pygame.BLEND_RGB_ADD)
                s = max(1, int(p['s'] * (0.5 + k * .5)))
                pygame.draw.rect(surf, p['c'], (x, y, s, s))
        for t in self.texts:
            k = 1 - t['t'] / t['life']
            if k <= 0: continue
            utils.text(surf, t['s'], t['size'], t['c'], t['x'] - ox, t['y'] - oy, 'center')