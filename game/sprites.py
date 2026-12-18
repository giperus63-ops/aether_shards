import random
import pygame
from .settings import C, TILE, CLASSES, ENEMIES, BOSS, MATS, BIOMES

S = {}

def px(s, x, y, w, h, c):
    pygame.draw.rect(s, c, (int(x), int(y), int(w), int(h)))

def _flip_list(frames):
    return [pygame.transform.flip(f, True, False) for f in frames]

def _hero_frame(cls, state, f):
    s = pygame.Surface((16, 22), pygame.SRCALPHA)
    p = CLASSES[cls]['pal']
    bob = 1 if state == 'idle' and f == 1 else 0
    lean = 1 if state == 'dash' else 0
    lp = [(0, 0), (2, -2), (0, 0), (-2, 2)]
    if state == 'run':   a, b = lp[f % 4]
    elif state == 'jump':  a, b = 1, -1
    elif state == 'fall':  a, b = 2, -2
    elif state == 'dash':  a, b = -2, -2
    elif state == 'hurt':  a, b = -1, 1
    else:                  a, b = 0, 0
    lh = 3 if state == 'jump' else 5
    px(s, 5 + a, 15 + bob, 3, lh, p['dark']); px(s, 8 + b, 15 + bob, 3, lh, p['dark'])
    px(s, 5 + a, 14 + bob + lh, 3, 2, p['trim']); px(s, 8 + b, 14 + bob + lh, 3, 2, p['trim'])
    px(s, 4 + lean, 8 + bob, 8, 7, p['main'])
    px(s, 4 + lean, 13 + bob, 8, 1, p['trim'])
    px(s, 3 + lean, 9 + bob, 2, 5, p['dark'])
    px(s, 5 + lean, 2 + bob, 6, 6, p['skin'])
    px(s, 9 + lean, 4 + bob, 1, 2, (20, 12, 30))
    if cls == 'knight':
        px(s, 4 + lean, 1 + bob, 8, 3, C['steel'])
        px(s, 5 + lean, 4 + bob, 6, 1, C['steel'])
        px(s, 4 + lean, 0 + bob, 3, 2, p['accent'])
        px(s, 10 + lean, 4 + bob, 2, 1, (20, 12, 30))
    elif cls == 'ranger':
        px(s, 4 + lean, 1 + bob, 8, 3, p['main'])
        px(s, 3 + lean, 3 + bob, 2, 3, p['main'])
        px(s, 5 + lean, 4 + bob, 1, 1, (20, 12, 30))
    else:
        px(s, 3 + lean, 2 + bob, 10, 1, p['accent'])
        px(s, 5 + lean, 0, 6, 2, p['accent'])
        px(s, 6 + lean, 0, 4, 1, p['main'])
    if state == 'attack':
        px(s, 11 + lean, 9 + bob, 4, 2, p['main'])
        if cls == 'knight':
            if f == 0:   px(s, 13, 3, 2, 7, C['steel']); px(s, 12, 9, 4, 1, p['trim'])
            elif f == 1: px(s, 12, 9, 4, 2, C['steel']); px(s, 14, 8, 2, 4, C['steel'])
            else:        px(s, 12, 12, 4, 2, C['steel']); px(s, 13, 14, 2, 3, C['steel'])
        elif cls == 'ranger':
            px(s, 13, 5, 1, 9, C['wood']); px(s, 14, 6, 1, 7, p['trim'])
            px(s, 12, 7, 1, 5, (230, 230, 240))
        else:
            px(s, 13, 3, 1, 12, C['wood']); px(s, 12, 1, 3, 3, p['accent'])
    else:
        px(s, 11 + lean, 9 + bob, 2, 5, p['main'])
        if cls == 'knight':
            px(s, 13, 8 + bob, 2, 8, C['steel']); px(s, 12, 11 + bob, 4, 1, p['trim'])
        elif cls == 'ranger':
            px(s, 13, 6 + bob, 1, 9, C['wood']); px(s, 14, 7 + bob, 1, 7, p['trim'])
        else:
            px(s, 13, 3 + bob, 1, 12, C['wood']); px(s, 12, 1 + bob, 3, 3, p['accent'])
    return s

def _enemy_frame(t, f):
    w, h = ENEMIES[t]['w'], ENEMIES[t]['h']
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    b = f % 2
    if t == 'slime':
        sq = 2 if b else 0
        px(s, 1 - sq // 2, 2 + sq, 12 + sq, 10 - sq, (70, 200, 90))
        px(s, 2 - sq // 2, 3 + sq, 10 + sq, 4 - sq // 2, (140, 255, 120))
        px(s, 4, 6 + sq, 2, 2, (16, 40, 24)); px(s, 9, 6 + sq, 2, 2, (16, 40, 24))
        px(s, 6, 9 + sq, 3, 1, (16, 40, 24))
    elif t == 'bat':
        px(s, 5, 3, 4, 5, (70, 44, 110))
        if b: px(s, 0, 1, 5, 3, (96, 62, 150)); px(s, 9, 1, 5, 3, (96, 62, 150))
        else: px(s, 0, 5, 5, 3, (96, 62, 150)); px(s, 9, 5, 5, 3, (96, 62, 150))
        px(s, 5, 4, 1, 1, C['ember']); px(s, 8, 4, 1, 1, C['ember'])
        px(s, 5, 1, 1, 2, (70, 44, 110)); px(s, 8, 1, 1, 2, (70, 44, 110))
    elif t == 'wolf':
        px(s, 3, 4, 14, 6, (96, 116, 128))
        px(s, 15, 2, 7, 6, (110, 132, 146))
        px(s, 16, 0, 2, 3, (96, 116, 128)); px(s, 20, 0, 2, 3, (96, 116, 128))
        px(s, 19, 4, 2, 1, C['gold'])
        px(s, 0, 3, 4, 2, (80, 98, 110))
        off = [(0, 0), (2, -2)][b]
        px(s, 4 + off[0], 10, 2, 4, (70, 86, 98)); px(s, 8 + off[1], 10, 2, 4, (70, 86, 98))
        px(s, 12 - off[0], 10, 2, 4, (70, 86, 98)); px(s, 15 - off[1], 10, 2, 4, (70, 86, 98))
    elif t == 'skeleton':
        px(s, 4, 0, 7, 6, C['bone'])
        px(s, 5, 2, 2, 2, (20, 12, 30)); px(s, 9, 2, 2, 2, C['venom'])
        px(s, 5, 6, 5, 8, C['bone'])
        for i in range(3): px(s, 5, 7 + i * 2, 5, 1, (150, 140, 120))
        px(s, 2, 7, 2, 6, C['bone']); px(s, 11, 7, 2, 6, C['bone'])
        px(s, 5 + b, 14, 2, 6, C['bone']); px(s, 8 - b, 14, 2, 6, C['bone'])
    elif t == 'ghoul':
        px(s, 3, 2, 9, 8, (200, 110, 70))
        px(s, 4, 0, 7, 4, (220, 130, 80))
        px(s, 5, 1, 2, 1, C['gold']); px(s, 9, 1, 2, 1, C['gold'])
        px(s, 2, 8, 3, 6, (170, 90, 56)); px(s, 10, 8, 3, 6, (170, 90, 56))
        px(s, 1, 13, 2, 2, C['bone']); px(s, 12, 13, 2, 2, C['bone'])
        px(s, 4 + b, 12, 3, 6, (150, 76, 48)); px(s, 8 - b, 12, 3, 6, (150, 76, 48))
    elif t == 'imp':
        px(s, 3, 3, 8, 8, (230, 120, 60))
        px(s, 4, 1, 6, 4, (250, 140, 70))
        px(s, 3, 0, 2, 2, (120, 40, 30)); px(s, 9, 0, 2, 2, (120, 40, 30))
        px(s, 5, 2, 1, 1, (60, 16, 16)); px(s, 8, 2, 1, 1, (60, 16, 16))
        px(s, 5, 4, 4, 1, (60, 16, 16))
        if b: px(s, 0, 2, 3, 3, (200, 90, 50)); px(s, 11, 2, 3, 3, (200, 90, 50))
        else: px(s, 0, 6, 3, 3, (200, 90, 50)); px(s, 11, 6, 3, 3, (200, 90, 50))
        px(s, 6, 11, 2, 3, (200, 90, 50))
    elif t == 'wraith':
        px(s, 3, 0, 10, 6, (150, 200, 240))
        px(s, 4, 2, 8, 4, (30, 50, 90))
        px(s, 5, 3, 2, 1, C['cyan']); px(s, 9, 3, 2, 1, C['cyan'])
        px(s, 2, 6, 12, 8, (170, 215, 250))
        px(s, 4, 8, 8, 4, (120, 170, 220))
        for i in range(4):
            px(s, 2 + i * 3, 14 + ((i + b) % 2) * 2, 3, 4, (150, 200, 240))
    elif t == 'golem':
        px(s, 4, 2, 16, 14, (150, 190, 230))
        px(s, 6, 0, 12, 5, (190, 220, 250))
        px(s, 8, 2, 3, 2, (30, 60, 110)); px(s, 14, 2, 3, 2, (30, 60, 110))
        core = C['cyan'] if b else (200, 255, 255)
        px(s, 10, 8, 4, 4, core)
        px(s, 0, 6, 4, 12, (120, 160, 205)); px(s, 20, 6, 4, 12, (120, 160, 205))
        px(s, 6, 16, 5, 8, (100, 140, 190)); px(s, 13, 16, 5, 8, (100, 140, 190))
    elif t == 'drowned':
        px(s, 4, 1, 7, 6, (90, 160, 150))
        px(s, 3, 0, 9, 3, (40, 100, 90))
        px(s, 5, 3, 2, 1, C['cyan']); px(s, 9, 3, 2, 1, C['cyan'])
        px(s, 4, 7, 7, 8, (70, 130, 120))
        px(s, 2, 8, 2, 7, (60, 115, 105)); px(s, 11, 8, 2, 7, (60, 115, 105))
        px(s, 4 + b, 15, 3, 5, (50, 100, 92)); px(s, 8 - b, 15, 3, 5, (50, 100, 92))
        px(s, 6, 9, 1, 4, (30, 80, 72))
    elif t == 'eel':
        for i in range(6):
            yy = 3 + int(2 * ((i + b) % 2))
            px(s, i * 3, yy, 3, 4, (90, 220, 210) if i % 2 else (200, 255, 160))
        px(s, 15, 2, 3, 4, (90, 220, 210))
        px(s, 16, 3, 1, 1, (16, 40, 40))
        px(s, 7, 0, 3, 2, (200, 255, 160))
    elif t == 'sentinel':
        px(s, 4, 3, 10, 14, (140, 70, 180))
        px(s, 2, 3, 3, 6, (100, 46, 140)); px(s, 13, 3, 3, 6, (100, 46, 140))
        px(s, 5, 0, 8, 4, (170, 90, 210))
        px(s, 6, 1, 6, 2, C['magenta'] if b else (255, 170, 240))
        px(s, 7, 8, 4, 4, C['magenta'])
        px(s, 5, 17, 3, 7, (90, 40, 130)); px(s, 10, 17, 3, 7, (90, 40, 130))
    elif t == 'wisp':
        px(s, 3, 3, 6, 6, C['magenta'])
        px(s, 4, 4, 4, 4, (255, 180, 245))
        ang = [(5, 0), (10, 5), (5, 10), (0, 5)][f % 4]
        px(s, ang[0], ang[1], 2, 2, C['cyan'])
        ang2 = [(5, 10), (0, 5), (5, 0), (10, 5)][f % 4]
        px(s, ang2[0], ang2[1], 2, 2, C['cyan'])
    return s

NPC_PAL = {
    'miron':  ((150, 110, 170), (90, 60, 120), 'elder'),
    'rada':   ((140, 100, 70), (90, 62, 44), 'smith'),
    'lada':   ((90, 170, 110), (50, 110, 70), 'hood'),
    'veles':  ((70, 130, 90), (40, 86, 58), 'druid'),
    'yar':    ((120, 130, 90), (76, 84, 56), 'hood'),
    'nima':   ((120, 150, 210), (70, 96, 150), 'keeper'),
    'grib':   ((150, 140, 110), (96, 88, 66), 'hood'),
    'gorn':   ((180, 90, 60), (110, 54, 36), 'smith'),
    'asha':   ((200, 120, 150), (130, 70, 96), 'shaman'),
    'bran':   ((140, 180, 220), (86, 116, 160), 'elder'),
    'snezha': ((170, 210, 240), (110, 140, 180), 'hood'),
    'coral':  ((80, 170, 170), (46, 110, 110), 'diver'),
    'mira':   ((210, 160, 90), (140, 100, 54), 'merchant'),
    'eira':   ((190, 120, 230), (120, 70, 170), 'keeper'),
}

def _npc_frame(nid, f):
    main, dark, hat = NPC_PAL[nid]
    s = pygame.Surface((16, 22), pygame.SRCALPHA)
    bob = f % 2
    px(s, 5, 16, 3, 6, dark); px(s, 8, 16, 3, 6, dark)
    px(s, 4, 8 + bob, 8, 8, main)
    px(s, 4, 13 + bob, 8, 1, C['gold'])
    px(s, 3, 9 + bob, 2, 5, dark); px(s, 11, 9 + bob, 2, 5, main)
    px(s, 5, 2 + bob, 6, 6, C['skin'])
    px(s, 9, 4 + bob, 1, 2, (20, 12, 30)); px(s, 6, 4 + bob, 1, 2, (20, 12, 30))
    if hat == 'elder':
        px(s, 4, 1 + bob, 8, 2, (220, 220, 230)); px(s, 5, 7 + bob, 6, 3, (220, 220, 230))
        px(s, 13, 4, 1, 14, C['wood']); px(s, 12, 2, 3, 3, C['cyan'])
    elif hat == 'smith':
        px(s, 4, 8 + bob, 8, 7, (90, 60, 40)); px(s, 12, 8, 3, 2, C['steel']); px(s, 13, 10, 1, 5, C['wood'])
    elif hat == 'hood':
        px(s, 4, 1 + bob, 8, 3, main); px(s, 3, 3 + bob, 2, 4, main)
    elif hat == 'druid':
        px(s, 4, 0, 2, 3, C['wood']); px(s, 10, 0, 2, 3, C['wood'])
        px(s, 3, 0, 2, 1, C['wood']); px(s, 11, 0, 2, 1, C['wood'])
        px(s, 4, 1 + bob, 8, 2, (60, 110, 70))
    elif hat == 'keeper':
        px(s, 4, 0 + bob, 8, 2, C['gold']); px(s, 5, 0, 1, 1, C['cyan']); px(s, 10, 0, 1, 1, C['cyan'])
    elif hat == 'shaman':
        px(s, 3, 0, 2, 4, C['ember']); px(s, 11, 0, 2, 4, C['magenta'])
        px(s, 4, 1 + bob, 8, 2, dark)
    elif hat == 'diver':
        px(s, 4, 1 + bob, 8, 5, (140, 160, 170)); px(s, 6, 3 + bob, 4, 2, C['cyan'])
    elif hat == 'merchant':
        px(s, 3, 1 + bob, 10, 3, C['gold']); px(s, 5, 0, 6, 2, C['ember'])
    return s

def _face(nid):
    main, dark, hat = NPC_PAL[nid]
    s = pygame.Surface((24, 24), pygame.SRCALPHA)
    px(s, 0, 0, 24, 24, (24, 14, 42))
    px(s, 5, 6, 14, 14, C['skin'])
    px(s, 8, 11, 2, 3, (20, 12, 30)); px(s, 14, 11, 2, 3, (20, 12, 30))
    px(s, 10, 17, 4, 1, (160, 110, 90))
    px(s, 4, 3, 16, 4, main)
    if hat == 'elder':  px(s, 6, 17, 12, 5, (220, 220, 230))
    if hat == 'keeper': px(s, 4, 1, 16, 3, C['gold'])
    if hat == 'druid':  px(s, 3, 0, 3, 5, C['wood']); px(s, 18, 0, 3, 5, C['wood'])
    if hat == 'diver':  px(s, 6, 10, 12, 5, (140, 160, 170)); px(s, 8, 11, 8, 3, C['cyan'])
    if hat == 'merchant': px(s, 3, 2, 18, 4, C['gold'])
    if hat == 'shaman': px(s, 2, 0, 3, 6, C['ember']); px(s, 19, 0, 3, 6, C['magenta'])
    pygame.draw.rect(s, C['line'], (0, 0, 24, 24), 1)
    return s

def _tiles(biome):
    g = BIOMES[biome]['ground']
    rng = random.Random(hash(biome) & 0xffff)
    d = {}
    top = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    px(top, 0, 0, 16, 16, g['fill']); px(top, 0, 0, 16, 4, g['top'])
    for _ in range(4): px(top, rng.randrange(16), rng.randrange(3), 1, 1, g['accent'])
    for _ in range(3): px(top, rng.randrange(16), 6 + rng.randrange(9), 2, 1, g['dark'])
    d['top'] = top
    fill = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    px(fill, 0, 0, 16, 16, g['fill'])
    for _ in range(5): px(fill, rng.randrange(15), rng.randrange(15), 2, 1, g['dark'])
    d['fill'] = fill
    dark = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    px(dark, 0, 0, 16, 16, g['dark'])
    for _ in range(3): px(dark, rng.randrange(14), rng.randrange(14), 2, 2, g['fill'])
    d['dark'] = dark
    plat = pygame.Surface((TILE, 8), pygame.SRCALPHA)
    px(plat, 0, 0, 16, 3, g['top']); px(plat, 0, 3, 16, 3, g['fill']); px(plat, 1, 6, 14, 2, g['dark'])
    d['plat'] = plat
    spike = pygame.Surface((TILE, 10), pygame.SRCALPHA)
    sc = C['bone'] if biome in ('catacombs',) else (C['frost'] if biome == 'peaks' else C['steel'])
    for i in range(4):
        pygame.draw.polygon(spike, sc, [(i * 4, 10), (i * 4 + 2, 1), (i * 4 + 4, 10)])
    d['spike'] = spike
    dec = []
    for k in range(3):
        s = pygame.Surface((8, 8), pygame.SRCALPHA)
        if biome in ('meadow', 'forest'):
            px(s, 3, 3, 1, 5, (60, 140, 70))
            px(s, 2, 1, 3, 3, g['accent'] if k else C['magenta'])
            px(s, 3, 2, 1, 1, C['gold'])
        elif biome == 'peaks':
            pygame.draw.polygon(s, C['frost'], [(1, 8), (4, 0), (7, 8)])
            px(s, 3, 3, 2, 2, C['white'])
        elif biome == 'ruins':
            px(s, 2, 2, 4, 6, (40, 120, 110)); px(s, 3, 0, 2, 3, C['cyan'])
        elif biome == 'citadel':
            pygame.draw.polygon(s, C['magenta'], [(1, 8), (4, 0), (7, 8)])
            px(s, 3, 2, 2, 2, C['white'])
        else:
            px(s, 1, 5, 6, 2, g['top']); px(s, 2, 3, 4, 2, g['accent'])
        dec.append(s)
    d['decor'] = dec
    return d

def _objects():
    o = {}
    wp = []
    for f in range(4):
        s = pygame.Surface((16, 28), pygame.SRCALPHA)
        pygame.draw.polygon(s, C['cyan'], [(8, 0), (14, 10), (8, 24), (2, 10)])
        inner = (200, 255, 250) if f % 2 else C['cyan']
        pygame.draw.polygon(s, inner, [(8, 4 + f), (11, 10), (8, 19), (5, 10)])
        px(s, 3, 24, 10, 4, C['line'])
        wp.append(s)
    o['waypoint'] = wp
    gate = []
    for open_ in (False, True):
        for f in range(2):
            s = pygame.Surface((32, 48), pygame.SRCALPHA)
            col = C['cyan'] if open_ else (90, 80, 110)
            px(s, 0, 6, 5, 42, C['panel2']); px(s, 27, 6, 5, 42, C['panel2'])
            px(s, 0, 0, 32, 7, C['panel2'])
            px(s, 1, 7, 3, 40, col); px(s, 28, 7, 3, 40, col); px(s, 1, 1, 30, 2, col)
            if open_:
                sw = C['magenta'] if f else C['cyan']
                px(s, 7, 9, 18, 37, (24, 12, 44))
                pygame.draw.ellipse(s, sw, (8, 12 + f * 3, 16, 26), 2)
                pygame.draw.ellipse(s, C['white'], (12, 20 + f * 4, 8, 12), 1)
            else:
                px(s, 7, 9, 18, 37, (18, 10, 32))
                px(s, 13, 22, 6, 8, (90, 80, 110)); px(s, 14, 18, 4, 5, (90, 80, 110))
            gate.append(s)
    o['gate'] = gate  
    for kind, col, w, h in (('obelisk', C['cyan'], 14, 40), ('totem', C['ember'], 14, 26),
                            ('beacon', C['frost'], 14, 30), ('seal', C['cyan'], 16, 10),
                            ('shield', C['magenta'], 14, 34)):
        frames = []
        for on in (False, True):
            s = pygame.Surface((w, h), pygame.SRCALPHA)
            base = col if on else (80, 70, 100)
            if kind == 'seal':
                pygame.draw.ellipse(s, base, (0, 0, w, h), 2)
                pygame.draw.ellipse(s, C['white'] if on else C['panel2'], (4, 2, w - 8, h - 4), 1)
            else:
                px(s, 2, 2, w - 4, h - 4, C['panel2'])
                px(s, 3, 3, w - 6, h - 6, (24, 14, 42))
                px(s, w // 2 - 1, 4, 2, h - 8, base)
                px(s, 4, h // 2 - 1, w - 8, 2, base)
                if on: px(s, w // 2 - 2, h // 2 - 2, 4, 4, C['white'])
                px(s, 0, h - 3, w, 3, C['line'])
            frames.append(s)
        o[kind] = frames
    chest = []
    for open_ in (False, True):
        s = pygame.Surface((16, 12), pygame.SRCALPHA)
        px(s, 0, 4, 16, 8, C['wood']); px(s, 0, 0 if open_ else 2, 16, 4, (150, 108, 74))
        px(s, 7, 4, 2, 4, C['gold'])
        if open_: px(s, 2, 4, 12, 3, (20, 12, 30)); px(s, 4, 5, 3, 2, C['gold'])
        pygame.draw.rect(s, (70, 48, 32), (0, 0 if open_ else 2, 16, 12), 1)
        chest.append(s)
    o['chest'] = chest
    kc = chest[0].copy(); px(kc, 6, 5, 4, 3, C['gold']); o['key_chest'] = [kc, chest[1]]
    herb = pygame.Surface((12, 10), pygame.SRCALPHA)
    px(herb, 5, 4, 2, 6, (50, 130, 70))
    px(herb, 2, 2, 3, 3, C['ok']); px(herb, 7, 1, 3, 3, C['ok']); px(herb, 4, 0, 4, 3, C['venom'])
    o['herb'] = [herb]
    banner = pygame.Surface((10, 26), pygame.SRCALPHA)
    px(banner, 1, 0, 2, 26, C['wood'])
    px(banner, 3, 1, 7, 6, C['gold']); px(banner, 3, 7, 5, 2, C['ember'])
    o['banner'] = [banner]
    return o

def _pickups():
    d = {}
    coin = []
    for w in (6, 4, 2, 4):
        s = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(s, C['gold'], (4 - w // 2, 1, w, 6))
        if w >= 4: px(s, 3, 2, 1, 4, (255, 240, 180))
        coin.append(s)
    d['coin'] = coin
    heart = pygame.Surface((9, 8), pygame.SRCALPHA)
    px(heart, 1, 1, 3, 3, C['hp']); px(heart, 5, 1, 3, 3, C['hp'])
    px(heart, 0, 2, 9, 3, C['hp']); px(heart, 2, 5, 5, 2, C['hp']); px(heart, 4, 7, 1, 1, C['hp'])
    px(heart, 2, 2, 1, 1, C['white'])
    d['heart'] = heart
    for name, col in (('potion', C['hp']), ('elixir', C['cyan'])):
        s = pygame.Surface((8, 12), pygame.SRCALPHA)
        px(s, 3, 0, 2, 3, C['steel']); px(s, 1, 3, 6, 8, (200, 210, 230))
        px(s, 2, 5, 4, 5, col); px(s, 2, 4, 1, 2, C['white'])
        d[name] = s
    for mid, m in MATS.items():
        s = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.polygon(s, m['c'], [(4, 0), (8, 3), (4, 8), (0, 3)])
        px(s, 3, 2, 1, 2, C['white'])
        d['gem_' + mid] = s
    return d

def _fx():
    slash = []
    for f in range(3):
        s = pygame.Surface((18, 18), pygame.SRCALPHA)
        a = 255 - f * 60
        pygame.draw.arc(s, (*C['cyan'], a), (0, 0, 17, 17), -1.2 + f * .5, 1.2 + f * .5, 2)
        pygame.draw.arc(s, (*C['white'], a), (2, 2, 13, 13), -1.0 + f * .5, 1.0 + f * .5, 1)
        slash.append(s)
    proj = {}
    arrow = pygame.Surface((10, 3), pygame.SRCALPHA)
    px(arrow, 0, 1, 8, 1, C['wood']); px(arrow, 8, 0, 2, 3, C['steel']); px(arrow, 0, 0, 2, 3, C['venom'])
    proj['arrow'] = arrow
    for kind, col, sz in (('bolt', C['cyan'], 7), ('fire', C['ember'], 8), ('ice', C['frost'], 7),
                          ('zap', (140, 255, 240), 7), ('aether', C['magenta'], 8), ('seed', C['venom'], 6)):
        s = pygame.Surface((sz, sz), pygame.SRCALPHA)
        pygame.draw.circle(s, col, (sz // 2, sz // 2), sz // 2)
        px(s, sz // 2 - 1, sz // 2 - 1, 2, 2, C['white'])
        proj[kind] = s
    bone = pygame.Surface((8, 4), pygame.SRCALPHA)
    px(bone, 1, 1, 6, 2, C['bone']); px(bone, 0, 0, 2, 4, C['bone']); px(bone, 6, 0, 2, 4, C['bone'])
    proj['bone'] = bone
    shock = pygame.Surface((10, 12), pygame.SRCALPHA)
    pygame.draw.polygon(shock, C['ember'], [(0, 12), (5, 0), (10, 12)])
    pygame.draw.polygon(shock, C['gold'], [(3, 12), (5, 4), (7, 12)])
    proj['shock'] = shock
    return slash, proj

def build():
    S.clear()
    S['hero'] = {}; S['hero_f'] = {}
    states = {'idle': 2, 'run': 4, 'jump': 1, 'fall': 1, 'attack': 3, 'dash': 1, 'hurt': 1}
    for cls in CLASSES:
        S['hero'][cls] = {}; S['hero_f'][cls] = {}
        for st, n in states.items():
            fr = [_hero_frame(cls, st, i) for i in range(n)]
            S['hero'][cls][st] = fr
            S['hero_f'][cls][st] = _flip_list(fr)
    S['enemy'] = {}; S['enemy_f'] = {}; S['enemy_e'] = {}; S['enemy_ef'] = {}
    for t in ENEMIES:
        n = 4 if t == 'wisp' else 2
        fr = [_enemy_frame(t, i) for i in range(n)]
        S['enemy'][t] = fr; S['enemy_f'][t] = _flip_list(fr)
        ef = []
        for f in fr:
            w, h = f.get_size()
            e = pygame.transform.scale(f, (int(w * 1.3), int(h * 1.3)))
            e.fill((40, 26, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
            px(e, e.get_width() // 2 - 3, 0, 6, 2, C['gold'])
            px(e, e.get_width() // 2 - 3, 0, 1, 1, C['white'])
            ef.append(e)
        S['enemy_e'][t] = ef; S['enemy_ef'][t] = _flip_list(ef)
    S['boss'] = {}; S['boss_f'] = {}
    for bid, b in BOSS.items():
        fr = []
        for i in range(2):
            base = _enemy_frame(b['base'], i)
            w, h = base.get_size()
            big = pygame.transform.scale(base, (w * 3, h * 3))
            s = pygame.Surface((w * 3 + 8, h * 3 + 10), pygame.SRCALPHA)
            s.blit(big, (4, 10))
            px(s, w * 3 // 2 - 6, 2, 16, 5, C['gold'])
            for k in range(3): px(s, w * 3 // 2 - 6 + k * 6, 0, 3, 4, C['gold'])
            px(s, 8, 14, 3, 3, b['acc']); px(s, w * 3 - 3, 14, 3, 3, b['acc'])
            pygame.draw.rect(s, b['acc'], (4, 10, w * 3, h * 3), 1)
            fr.append(s)
        S['boss'][bid] = fr; S['boss_f'][bid] = _flip_list(fr)
    S['npc'] = {}; S['face'] = {}
    for nid in NPC_PAL:
        S['npc'][nid] = [_npc_frame(nid, 0), _npc_frame(nid, 1)]
        S['face'][nid] = _face(nid)
    S['tiles'] = {b: _tiles(b) for b in BIOMES}
    S['obj'] = _objects()
    S['pick'] = _pickups()
    S['fx'], S['proj'] = _fx()
    icon = pygame.Surface((16, 16), pygame.SRCALPHA)
    pygame.draw.polygon(icon, C['cyan'], [(8, 0), (14, 6), (8, 16), (2, 6)])
    pygame.draw.polygon(icon, C['white'], [(8, 3), (11, 6), (8, 12), (5, 6)])
    S['icon'] = icon