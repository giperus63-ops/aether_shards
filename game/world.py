import math
import random
import pygame
from .settings import C, TILE, ROWS, VW, VH, BIOMES, LOCS, ENEMIES, BOSS
from . import utils, audio
from .sprites import S, px
from .entities import NPC, Boss
from .quests import NPCS

def _silhouette(biome, color, layer, seed):
    rng = random.Random(seed)
    s = pygame.Surface((960, VH), pygame.SRCALPHA)
    base = VH - 30 - layer * 26
    if biome in ('meadow', 'peaks', 'wastes', 'menu'):
        pts = [(0, VH)]
        x = 0
        while x <= 960:
            h = rng.uniform(30, 110 - layer * 25)
            pts.append((x, base - h))
            x += rng.uniform(30, 70)
        pts.append((960, VH))
        pygame.draw.polygon(s, color, pts)
        if biome == 'peaks':
            for i in range(1, len(pts) - 1):
                if pts[i][1] < base - 60:
                    pygame.draw.polygon(s, (235, 245, 255),
                                        [(pts[i][0] - 8, pts[i][1] + 12), pts[i], (pts[i][0] + 8, pts[i][1] + 12)])
    elif biome == 'forest':
        for x in range(0, 960, 26 - layer * 4):
            h = rng.uniform(60, 150 - layer * 30)
            w = rng.uniform(14, 26)
            pygame.draw.rect(s, color, (x + w / 2 - 2, base - h * .3, 4, h * .3 + 40))
            pygame.draw.polygon(s, color, [(x, base - h * .25), (x + w / 2, base - h), (x + w, base - h * .25)])
            pygame.draw.polygon(s, color, [(x + 2, base - h * .5), (x + w / 2, base - h * 1.1), (x + w - 2, base - h * .5)])
        pygame.draw.rect(s, color, (0, base, 960, VH - base))
    elif biome in ('catacombs', 'ruins'):
        pygame.draw.rect(s, color, (0, base - 8, 960, VH - base + 8))
        for x in range(0, 960, 56):
            h = rng.uniform(50, 130 - layer * 25)
            pygame.draw.rect(s, color, (x, base - h, 14, h))
            if rng.random() < .6:
                pygame.draw.rect(s, color, (x, base - h, 40, 8))
            pygame.draw.circle(s, color, (x + 7, base - h), 9)
    elif biome == 'citadel':
        for x in range(0, 960, 70):
            h = rng.uniform(60, 160 - layer * 30)
            y0 = base - h + rng.uniform(-20, 10)
            pygame.draw.rect(s, color, (x, y0, 22, h + 60))
            pygame.draw.polygon(s, color, [(x - 3, y0), (x + 11, y0 - 18), (x + 25, y0)])
            if rng.random() < .5:
                pygame.draw.rect(s, color, (x + 30, y0 + 30, 12, 40))
    return s

def make_parallax(biome):
    b = BIOMES[biome]
    sky = utils.gradient(VW, VH, b['sky'])
    seed = hash(biome) & 0xffff
    far = _silhouette(biome, b['far'], 0, seed + 1)
    mid = _silhouette(biome, b['mid'], 1, seed + 2)
    near = _silhouette(biome, b['near'], 2, seed + 3)
    return sky, far, mid, near

class WorldObject:
    LABELS = {
        'waypoint': 'Кристалл телепорта', 'gate': 'Врата', 'obelisk': 'Обелиск',
        'totem': 'Пепельный тотем', 'beacon': 'Маяк', 'seal': 'Печать глубин',
        'shield': 'Эфирный щит', 'chest': 'Сундук', 'key_chest': 'Сундук Хранителя',
        'herb': 'Собрать траву', 'banner': 'Метка разведки',
    }

    def __init__(self, kind, x, y, oid, loc_id):
        self.kind, self.x, self.y, self.oid, self.loc_id = kind, x, y, oid, loc_id
        self.timer = 0.0
        img = S['obj'][kind][0]
        self.w, self.h = img.get_size()
        self.y = y - self.h

    @property
    def rect(self): return pygame.Rect(int(self.x), int(self.y), self.w, self.h)
    @property
    def cx(self): return self.x + self.w / 2

    def done(self, game):
        return self.oid in game.flags

    def hidden(self):
        return self.kind == 'herb' and self.timer > 0

    def update(self, dt, game):
        if self.kind == 'herb' and self.timer > 0:
            self.timer = max(0, self.timer - dt)

    def label(self, game):
        if self.kind == 'gate':
            cfg = LOCS[self.loc_id]
            if cfg['gate']:
                return f'Врата: {LOCS[cfg["gate"]]["name"]} (ур. {cfg["gate_lvl"]})'
        if self.kind == 'chest' and self.done(game):
            return 'Сундук (пуст)'
        return self.LABELS.get(self.kind, '???')

    def interact(self, game):
        k = self.kind
        if k == 'waypoint':
            audio.play('ui')
            game.open_panel('teleport')
        elif k == 'gate':
            cfg = LOCS[self.loc_id]
            nxt = cfg['gate']
            if not nxt: return
            if ('gate_' + nxt) not in game.flags:
                game.toast('Врата запечатаны. Двигайтесь по сюжету.', C['warn']); audio.play('error')
            elif game.player.level < cfg['gate_lvl']:
                game.toast(f'Вратам нужен уровень {cfg["gate_lvl"]} (у вас {game.player.level})', C['warn'])
                audio.play('error')
            else:
                audio.play('door')
                game.enter_location(nxt, via='gate')
        elif k in ('obelisk', 'totem', 'beacon', 'seal', 'shield'):
            if self.done(game):
                game.toast('Уже активировано.', C['dim']); return
            stage = game.quest.current()
            if stage and stage['typ'] == 'object' and stage['target'] == k and stage['loc'] == self.loc_id:
                game.flags.add(self.oid)
                game.quest.on_object(k, self.loc_id, game)
                game.particles.ring(self.cx, self.y + self.h / 2, C['cyan'], 20, 140, .6)
                audio.play('quest')
                game.cam.shake(0.25)
                game.ambush(self.cx)
            else:
                game.toast('Древний механизм молчит. Его время ещё не пришло.', C['dim'])
        elif k in ('chest', 'key_chest'):
            if self.done(game):
                game.toast('Сундук пуст.', C['dim']); return
            if k == 'key_chest':
                stage = game.quest.current()
                if not (stage and stage['typ'] == 'object' and stage['target'] == 'key_chest'):
                    game.toast('Сундук Хранителя заперт. Нужен знак из сюжета.', C['warn'])
                    audio.play('error'); return
                game.flags.add(self.oid)
                game.player.materials['key'] = 1
                game.quest.on_object('key_chest', self.loc_id, game)
                game.toast('Получен Ключ Хранителя!', C['gold'])
                game.ambush(self.cx)
            else:
                game.flags.add(self.oid)
                base = LOCS[self.loc_id]['base']
                game.player.gold += int((40 + base * 8) * game.diff['gold'])
                game.player.potions += 1
                audio.play('item')
                game.toast(f'Сундук: +{40 + base * 8} золота, +1 зелье', C['gold'])
            game.particles.burst(self.cx, self.y, C['gold'], 14, 100, .6)
        elif k == 'herb':
            if self.hidden(): return
            self.timer = 75.0
            game.on_pickup_mat('herb')
            audio.play('item')
            game.particles.burst(self.cx, self.y, C['ok'], 6, 60, .4)

    def draw(self, surf, ox, oy, game):
        if self.hidden(): return
        k = self.kind
        x, y = int(self.x - ox), int(self.y - oy)
        t = game.t
        if k == 'waypoint':
            img = S['obj']['waypoint'][int(t * 4) % 4]
            surf.blit(utils.glow(18, C['cyan']), (x - 10, y - 4), special_flags=pygame.BLEND_RGB_ADD)
        elif k == 'gate':
            open_ = ('gate_' + (LOCS[self.loc_id]['gate'] or '')) in game.flags
            idx = (2 if open_ else 0) + int(t * 3) % 2
            img = S['obj']['gate'][idx]
            if open_:
                surf.blit(utils.glow(20, C['magenta']), (x - 4, y + 4), special_flags=pygame.BLEND_RGB_ADD)
        elif k in ('obelisk', 'totem', 'beacon', 'seal', 'shield'):
            on = self.done(game)
            img = S['obj'][k][1 if on else 0]
            if on:
                col = {'obelisk': C['cyan'], 'totem': C['ember'], 'beacon': C['frost'],
                       'seal': C['cyan'], 'shield': C['magenta']}[k]
                surf.blit(utils.glow(14, col), (x - 6, y), special_flags=pygame.BLEND_RGB_ADD)
        elif k in ('chest', 'key_chest'):
            img = S['obj'][k][1 if self.done(game) else 0]
        else:
            img = S['obj'][k][0]
        surf.blit(img, (x, y))

class Location:
    def __init__(self, loc_id, game):
        self.id = loc_id
        self.cfg = LOCS[loc_id]
        self.biome = self.cfg['biome']
        self.cols = self.cfg['length']
        self.wpx = self.cols * TILE
        self.wpy = ROWS * TILE
        rng = random.Random(hash(loc_id) & 0xffff)
        self.heights = []
        h = 17
        for c in range(self.cols):
            if c % 6 == 0:
                h = utils.clamp(h + rng.choice((-1, 0, 0, 1)), 14, 19)
            if c < 20: h = 17
            self.heights.append(h)
        self.grid = [[0] * self.cols for _ in range(ROWS)]
        for c in range(self.cols):
            for r in range(self.heights[c], ROWS):
                self.grid[r][c] = 1
        c = 24
        while c < self.cols - 14:
            if rng.random() < .6:
                span = rng.randrange(3, 6)
                pr = utils.clamp(self.heights[c] - rng.randrange(3, 6), 6, 18)
                for i in range(span):
                    if c + i < self.cols:
                        self.grid[pr][c + i] = 2
                c += span + rng.randrange(8, 16)
            else:
                c += rng.randrange(6, 12)
        if self.biome in ('wastes', 'peaks', 'catacombs', 'citadel'):
            for _ in range(self.cols // 34):
                sx = rng.randrange(30, self.cols - 20)
                for i in range(rng.randrange(2, 4)):
                    cc = sx + i
                    gr = self.heights[cc]
                    if self.grid[gr - 1][cc] == 0:
                        self.grid[gr - 1][cc] = 3
        self.terrain = pygame.Surface((self.wpx, self.wpy), pygame.SRCALPHA)
        tiles = S['tiles'][self.biome]
        for c in range(self.cols):
            gr = self.heights[c]
            self.terrain.blit(tiles['top'], (c * TILE, gr * TILE))
            for r in range(gr + 1, ROWS):
                self.terrain.blit(tiles['fill' if r <= gr + 2 else 'dark'], (c * TILE, r * TILE))
            if rng.random() < .3:
                dec = rng.choice(tiles['decor'])
                self.terrain.blit(dec, (c * TILE + rng.randrange(8), gr * TILE - 8))
        for r in range(ROWS):
            for c in range(self.cols):
                if self.grid[r][c] == 2:
                    self.terrain.blit(tiles['plat'], (c * TILE, r * TILE))
                elif self.grid[r][c] == 3:
                    self.terrain.blit(tiles['spike'], (c * TILE, r * TILE + 6))
        self.sky, self.far, self.mid, self.near = make_parallax(self.biome)
        fog_c, fog_a = BIOMES[self.biome]['fog']
        self.fog_strip = pygame.Surface((VW, 60), pygame.SRCALPHA)
        for yy in range(60):
            pygame.draw.line(self.fog_strip, (*fog_c, int(fog_a * yy / 60)), (0, yy), (VW, yy))
        self.torches = []
        if self.biome in ('catacombs', 'wastes', 'citadel', 'ruins'):
            for c in range(16, self.cols - 8, 22):
                self.torches.append((c * TILE + 8, self.heights[c] * TILE - 20))
        self.objects = []
        self.waypoint_x = 140
        self.objects.append(WorldObject('waypoint', self.waypoint_x, self.surface_y(self.waypoint_x + 8),
                                        f'wp_{loc_id}', loc_id))
        if self.cfg['gate']:
            gx = self.wpx - 60
            self.objects.append(WorldObject('gate', gx, self.surface_y(gx + 16), f'gate_{loc_id}', loc_id))
        fractions = {'totem': [0.35, 0.55, 0.75], 'beacon': [0.35, 0.55, 0.75],
                     'seal': [0.35, 0.55, 0.75], 'shield': [0.35, 0.55, 0.75],
                     'obelisk': [0.9], 'key_chest': [0.82]}
        for kind, count in self.cfg['objs']:
            for i, fr in enumerate(fractions[kind][:count]):
                ox_ = int(self.wpx * fr)
                self.objects.append(WorldObject(kind, ox_, self.surface_y(ox_ + 8),
                                                f'obj_{loc_id}_{kind}_{i}', loc_id))
        for i, fr in enumerate((0.45, 0.68)):
            cx_ = int(self.wpx * fr)
            self.objects.append(WorldObject('chest', cx_, self.surface_y(cx_ + 8),
                                            f'chest_{loc_id}_{i}', loc_id))
        if self.cfg['herbs']:
            for i in range(6):
                hx = rng.randrange(320, self.wpx - 300)
                self.objects.append(WorldObject('herb', hx, self.surface_y(hx + 6),
                                                f'herb_{loc_id}_{i}', loc_id))
        self.marker_x = int(self.wpx * self.cfg['marker']) if self.cfg.get('marker') else None
        if self.marker_x:
            self.objects.append(WorldObject('banner', self.marker_x, self.surface_y(self.marker_x + 5),
                                            f'banner_{loc_id}', loc_id))
        self.npcs = []
        for nid, n in NPCS.items():
            if n['loc'] == loc_id:
                self.npcs.append(NPC(nid, n['x'], self.surface_y(n['x'] + 5), n['name']))
        self.points = []
        x = 320
        table = self.cfg['enemies']
        total = sum(w for _, w in table)
        while x < self.wpx - 380:
            r = rng.uniform(0, total)
            et = table[0][0]
            for e, w in table:
                r -= w
                if r <= 0: et = e; break
            self.points.append(dict(x=x, etype=et, timer=0.0, ref=None,
                                    elite=rng.random() < 0.06))
            x += rng.uniform(90, 150)
        self.enemies = []
        self.boss_x = self.wpx - 300
        self.boss_spawned = False

    def tile_at(self, px_, py_):
        tx, ty = int(px_ // TILE), int(py_ // TILE)
        if 0 <= tx < self.cols and 0 <= ty < ROWS:
            return self.grid[ty][tx]
        return 0

    def tiles_in_rect(self, x, y, w, h):
        x0, x1 = int(x // TILE), int((x + w - 0.01) // TILE)
        y0, y1 = int(y // TILE), int((y + h - 0.01) // TILE)
        for ty in range(max(0, y0), min(ROWS - 1, y1) + 1):
            for tx in range(max(0, x0), min(self.cols - 1, x1) + 1):
                t = self.grid[ty][tx]
                if t: yield tx, ty, t

    def surface_y(self, px_):
        tx = utils.clamp(int(px_ // TILE), 0, self.cols - 1)
        for r in range(ROWS):
            if self.grid[r][tx] == 1:
                return r * TILE
        return 17 * TILE
    
    def update(self, dt, game):
        p = game.player
        alive = sum(1 for e in self.enemies if not e.dead)
        need_elite = game.quest.elite_needed(self.id) if game.quest else None
        for pt in self.points:
            if pt['ref'] is not None and pt['ref'].dead:
                pt['ref'] = None
                pt['timer'] = random.uniform(28, 46)
            if pt['ref'] is None:
                if pt['timer'] > 0:
                    pt['timer'] -= dt
                    continue
                d = abs(pt['x'] - p.cx)
                if d < 560 and d > 120 and alive < 10:
                    elite = pt['elite'] or (need_elite == pt['etype'])
                    lvl = self.cfg['base'] + random.randrange(3) + utils.clamp((p.level - self.cfg['rec']) // 4, 0, 3)
                    e = game.spawn_enemy(pt['etype'], pt['x'], self.surface_y(pt['x']), lvl,
                                         elite=elite, spawn_ref=pt)
                    pt['ref'] = e
                    pt['elite'] = random.random() < 0.06
                    alive += 1
        for e in self.enemies:
            e.update(dt, game)
        self.enemies = [e for e in self.enemies if not e.dead]
        for o in self.objects:
            o.update(dt, game)
        for n in self.npcs:
            n.update(dt, game)
        stage = game.quest.current() if game.quest else None
        if (stage and stage['typ'] == 'boss' and stage['loc'] == self.id
                and not self.boss_spawned and ('boss_' + self.cfg['boss']) not in game.flags
                and p.cx > self.boss_x - 260):
            self.boss_spawned = True
            b = Boss(self.cfg['boss'], self.boss_x, self.surface_y(self.boss_x), game)
            self.enemies.append(b)
            game.active_boss = b
            audio.play('roar')
            game.cam.shake(0.6)
            game.toast(f'БОСС: {BOSS[self.cfg["boss"]]["name"]}!', C['danger'])
        game.particles.ambient(self.biome, game.cam.x, game.cam.y, dt)

    def draw_bg(self, surf, ox, oy, t):
        surf.blit(self.sky, (0, 0))
        b = BIOMES[self.biome]
        if b['aurora']:
            aur = pygame.Surface((VW, 90), pygame.SRCALPHA)
            for i, col in enumerate((C['cyan'], C['magenta'], C['venom'])):
                pts = [(x, 30 + i * 12 + math.sin(x * 0.02 + t * (0.6 + i * .2)) * 12) for x in range(0, VW, 16)]
                if len(pts) > 1:
                    pygame.draw.lines(aur, (*col, 46), False, pts, 3)
            surf.blit(aur, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        for layer, factor in ((self.far, .12), (self.mid, .3), (self.near, .55)):
            off = int(ox * factor) % 960
            yy = int(-oy * factor * .4)
            surf.blit(layer, (-off, yy))
            surf.blit(layer, (960 - off, yy))
        if b['clouds']:
            for i in range(3):
                cx_ = (t * (6 + i * 3) + i * 180 - ox * .05) % (VW + 160) - 80
                cy_ = 24 + i * 22
                cl = pygame.Surface((70, 16), pygame.SRCALPHA)
                pygame.draw.ellipse(cl, (255, 255, 255, 60), (0, 4, 70, 12))
                pygame.draw.ellipse(cl, (255, 255, 255, 60), (14, 0, 40, 12))
                surf.blit(cl, (int(cx_), cy_))
        if b['rays']:
            rays = pygame.Surface((VW, VH), pygame.SRCALPHA)
            for i in range(3):
                x0 = 60 + i * 150 + math.sin(t * .3 + i) * 20 - int(ox * .1) % 150
                pygame.draw.polygon(rays, (255, 250, 200, 16),
                                    [(x0, 0), (x0 + 34, 0), (x0 - 40, VH), (x0 - 90, VH)])
            surf.blit(rays, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

    def draw_terrain(self, surf, ox, oy):
        surf.blit(self.terrain, (-ox, -oy))

    def draw_front(self, surf, ox, oy, t):
        surf.blit(self.fog_strip, (0, VH - 60))
        fog_c, fog_a = BIOMES[self.biome]['fog']
        band = pygame.Surface((VW, 22), pygame.SRCALPHA)
        band.fill((*fog_c, max(8, fog_a // 3)))
        for i in range(2):
            yy = VH - 90 - i * 40 + math.sin(t * .5 + i * 2) * 6
            surf.blit(band, (0, int(yy)))

    def lights(self, surf, ox, oy, t):
        for tx, ty in self.torches:
            x, y = int(tx - ox), int(ty - oy)
            if -20 < x < VW + 20:
                fl = int(t * 8 + tx) % 2
                col = C['venom'] if self.biome == 'catacombs' else C['ember']
                pygame.draw.rect(surf, C['wood'], (x - 1, y + 4, 2, 12))
                pygame.draw.rect(surf, col, (x - 2, y - fl, 4, 5 + fl))
                pygame.draw.rect(surf, C['gold'], (x - 1, y + 1 - fl, 2, 2))
                r = 14 + fl * 2
                surf.blit(utils.glow(r, col), (x - r, y - r + 2), special_flags=pygame.BLEND_RGB_ADD)