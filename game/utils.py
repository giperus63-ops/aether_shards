import math
import random
import pygame
from .settings import C, VW, VH

_fonts = {}
def font(size):
    f = _fonts.get(size)
    if f is None:
        f = pygame.font.Font(None, size)
        _fonts[size] = f
    return f

def text(surf, s, size, color, x, y, align='left', shadow=True):
    f = font(size)
    img = f.render(str(s), True, color)
    r = img.get_rect()
    if align == 'left':   r.topleft = (int(x), int(y))
    elif align == 'center': r.midtop = (int(x), int(y))
    else:                 r.topright = (int(x), int(y))
    if shadow:
        surf.blit(f.render(str(s), True, (8, 4, 16)), (r.x + 1, r.y + 1))
    surf.blit(img, r)
    return r

def wrap(s, size, width):
    f = font(size)
    lines, cur = [], ''
    for w in str(s).split():
        t = (cur + ' ' + w).strip()
        if f.size(t)[0] <= width:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def ellipsis(s, size, width):
    f = font(size)
    if f.size(s)[0] <= width: return s
    while s and f.size(s + '…')[0] > width:
        s = s[:-1]
    return s + '…'

def clamp(v, a, b): return a if v < a else b if v > b else v
def lerp(a, b, t):  return a + (b - a) * t
def dist(x1, y1, x2, y2): return math.hypot(x2 - x1, y2 - y1)
def chance(p): return random.random() < p

def gradient(w, h, stops):
    s = pygame.Surface((w, h))
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]; p1, c1 = stops[i + 1]
            if t <= p1 or i == len(stops) - 2:
                k = clamp((t - p0) / max(1e-6, p1 - p0), 0, 1)
                col = tuple(int(lerp(c0[j], c1[j], k)) for j in range(3))
                pygame.draw.line(s, col, (0, y), (w, y))
                break
    return s

_glows = {}
def glow(radius, color):
    key = (radius, tuple(color))
    g = _glows.get(key)
    if g is None:
        g = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 0, -1):
            a = int(95 * (1 - r / radius) ** 1.6)
            pygame.draw.circle(g, (*color, a), (radius, radius), r)
        _glows[key] = g
    return g

def bar(surf, x, y, w, h, frac, color, bg=(14, 8, 26), border=None):
    x, y, w, h = int(x), int(y), int(w), int(h)
    pygame.draw.rect(surf, bg, (x, y, w, h))
    fw = int(clamp(frac, 0, 1) * (w - 2))
    if fw > 0:
        pygame.draw.rect(surf, color, (x + 1, y + 1, fw, h - 2))
    pygame.draw.rect(surf, border or C['line'], (x, y, w, h), 1)

def fmt_time(sec):
    sec = int(sec)
    return f"{sec//3600:02d}:{sec%3600//60:02d}:{sec%60:02d}"

def white(surf):
    w = surf.copy()
    w.fill((255, 255, 255, 255), special_flags=pygame.BLEND_RGB_ADD)
    return w

def make_vignette(color, strength=110):
    s = pygame.Surface((VW, VH), pygame.SRCALPHA)
    for i in range(26):
        a = int(strength * (1 - i / 26) ** 2)
        pygame.draw.rect(s, (*color, a), (i, i, VW - 2 * i, VH - 2 * i), 1)
    return s