import math
import random
import pygame
from .settings import (C, VW, VH, TILE, FPS, STEP, LOCS, LOC_ORDER, CLASSES, DIFFS,
                       ENEMIES, BOSS, MATS, SHOP, INTRO, xp_for, weapon_cost, armor_cost)
from . import utils, audio, save
from .sprites import S, build as build_sprites
from .particles import Particles
from .entities import Player, Enemy, Projectile, Pickup
from .world import Location, make_parallax, WorldObject
from .quests import QuestManager, NPCS, SIDE_QUESTS, MAIN_STAGES
from .ui import UI

class Camera:
    def __init__(self):
        self.x = self.y = 0.0
        self.trauma = 0.0

    def shake(self, n):
        self.trauma = min(1.0, self.trauma + n)

    def update(self, dt, target, wpx, wpy):
        tx = target.cx - VW / 2 + target.facing * 36
        ty = target.cy - VH * 0.58
        self.x = utils.lerp(self.x, utils.clamp(tx, 0, max(0, wpx - VW)), min(1, 6 * dt))
        self.y = utils.lerp(self.y, utils.clamp(ty, 0, max(0, wpy - VH)), min(1, 5 * dt))
        self.trauma = max(0, self.trauma - 2.2 * dt)

    def snap(self, target, wpx, wpy):
        self.x = utils.clamp(target.cx - VW / 2, 0, max(0, wpx - VW))
        self.y = utils.clamp(target.cy - VH * 0.58, 0, max(0, wpy - VH))

    def off(self):
        s = self.trauma * self.trauma * 7
        return (int(self.x + random.uniform(-s, s)), int(self.y + random.uniform(-s, s)))

class Game:
    def __init__(self):
        pygame.init()
        self.window = pygame.display.set_mode((960, 540), pygame.RESIZABLE)
        pygame.display.set_caption('Осколки Эфира — пиксельная сага')
        self.fullscreen = False
        self.canvas = pygame.Surface((VW, VH))
        self.clock = pygame.time.Clock()
        audio.init()
        build_sprites()
        pygame.display.set_icon(pygame.transform.scale(S['icon'], (32, 32)))
        self.particles = Particles()
        self.ui = UI(self)
        self.cam = Camera()
        self.menu_bg = make_parallax('menu')
        self.state = 'menu'
        self.running = True
        self.t = 0.0
        self.keys = pygame.key.get_pressed()
        self.view_scale, self.view_ox, self.view_oy = 2, 0, 0
        self.player = None
        self.quest = None
        self.loc = None
        self.locations = {}
        self.projectiles = []
        self.pickups = []
        self.warnings = []
        self.active_boss = None
        self.flags = set()
        self.visited = []
        self.difficulty = 'normal'
        self.diff = DIFFS['normal']
        self.stats = dict(kills=0, deaths=0, quests=0, bosses=0)
        self.playtime = 0.0
        self.panel = None
        self.dlg = None
        self.shop_npc = None
        self.quest_sel = None
        self.controls_from = 'menu'
        self.menu_idx = 0
        self.select_idx = 0
        self.diff_idx = 1
        self.intro_page = 0
        self.confirm_new = False
        self.hitstop = 0.0
        self.hurt_flash = 0.0
        self.fade = None
        self.victory_t = 0.0
        self.death_loss = 0
        self.interact_target = None
        self.save_dirty = False
        self.save_timer = 0.0
        self.audio_muted_pref = False
        self.camx = self.camy = 0
        self.has_save = save.has()
        self.save_info = save.info() if self.has_save else ''
        audio.music('menu')

    def mouse_pos(self):
        mx, my = pygame.mouse.get_pos()
        s = max(1e-6, self.view_scale)
        return (mx - self.view_ox) / s, (my - self.view_oy) / s

    def toast(self, msg, color=None):
        self.ui.toast(msg, color)

    def overlay(self):
        return self.panel or self.dlg or self.shop_npc

    def toggle_mute(self):
        if not audio.toggle_mute():
            self.toast('Аудиоустройство недоступно', C['dim'])
        self.audio_muted_pref = audio.is_muted()

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode((960, 540), pygame.RESIZABLE)

    def menu_items(self):
        return [
            ('НОВАЯ ИГРА', lambda: self.open_select(), True),
            ('ПРОДОЛЖИТЬ', self.continue_game, self.has_save),
            ('УПРАВЛЕНИЕ', lambda: self.open_controls('menu'), True),
            ('ВЫХОД', self.quit_game, True),
        ]

    def open_select(self):
        self.state = 'select'
        self.confirm_new = False
        audio.play('select')

    def back_to_menu(self):
        self.state = 'menu'
        self.confirm_new = False
        audio.play('ui')

    def set_select(self, i): self.select_idx = i; audio.play('ui')
    def set_diff(self, i): self.diff_idx = i; audio.play('ui')

    def start_new(self):
        if self.has_save and not self.confirm_new:
            self.confirm_new = True
            audio.play('ui')
            return
        self.confirm_yes()

    def confirm_yes(self):
        self.confirm_new = False
        cls = ['knight', 'ranger', 'mage'][self.select_idx]
        self.difficulty = ['easy', 'normal', 'hard'][self.diff_idx]
        self.diff = DIFFS[self.difficulty]
        self.player = Player(cls)
        self.quest = QuestManager()
        self.flags = set()
        self.visited = []
        self.locations = {}
        self.stats = dict(kills=0, deaths=0, quests=0, bosses=0)
        self.playtime = 0.0
        self.state = 'intro'
        self.intro_page = 0
        audio.play('select')

    def confirm_no(self):
        self.confirm_new = False
        audio.play('ui')

    def intro_next(self):
        audio.play('ui')
        if self.intro_page >= len(INTRO) - 1:
            self.begin_play()
        else:
            self.intro_page += 1

    def intro_skip(self):
        self.begin_play()

    def begin_play(self):
        self.enter_location('meadow', first=True)
        self.state = 'play'
        self.toast(f'Цель: {self.quest.current()["title"]}', C['gold'])
        self.autosave_now()

    def continue_game(self):
        d = save.load()
        if not d:
            self.toast('Сохранение не найдено', C['warn'])
            return
        self.difficulty = d['difficulty']
        self.diff = DIFFS[self.difficulty]
        p = Player(d['cls'])
        p.level, p.xp, p.gold, p.points = d['level'], d['xp'], d['gold'], d['points']
        p.attrs = d['attrs']; p.weapon, p.armor = d['weapon'], d['armor']
        p.potions, p.elixirs = d['potions'], d['elixirs']
        p.materials = d['materials']
        p.hp = min(d['hp'], p.maxhp()); p.mp = min(d['mp'], p.maxmp())
        self.player = p
        self.quest = QuestManager()
        self.quest.main_index = d['main_index']
        self.quest.main_count = d['main_count']
        self.quest.sides = d['sides']
        self.quest.tracked = d['tracked']
        self.quest.done_count = d['done_count']
        self.flags = set(d['flags'])
        self.visited = d['visited']
        self.stats = d['stats']
        self.playtime = d['playtime']
        self.locations = {}
        audio.set_muted(d.get('muted', False))
        self.audio_muted_pref = audio.is_muted()
        self.enter_location(d['loc'], x=d['x'], quiet=True)
        self.state = 'play'
        self.toast('Путешествие продолжается', C['cyan'])

    def to_menu(self):
        if self.player and self.state in ('play', 'death', 'victory', 'pause'):
            save.save(self)
        self.state = 'menu'
        self.panel = self.dlg = self.shop_npc = None
        self.has_save = save.has()
        self.save_info = save.info() if self.has_save else ''
        audio.music('menu')
        audio.play('ui')

    def quit_game(self):
        if self.player:
            save.save(self)
        self.running = False

    def free_play(self):
        self.state = 'play'
        audio.play('select')

    def open_controls(self, origin):
        self.controls_from = origin
        self.state = 'controls'
        audio.play('ui')

    def close_controls(self):
        self.state = self.controls_from if self.controls_from in ('menu', 'pause') else 'menu'
        if self.state == 'pause':
            self.state = 'play'
            self.panel = 'pause'
        audio.play('ui')

    def enter_location(self, lid, x=None, via='walk', first=False, quiet=False):
        loc = self.locations.get(lid)
        if loc is None:
            loc = Location(lid, self)
            self.locations[lid] = loc
        self.loc = loc
        p = self.player
        p.loc = lid
        p.x = x if x is not None else loc.waypoint_x + 24
        p.y = loc.surface_y(p.x + p.w / 2) - p.h - 2
        p.vx = p.vy = 0
        self.projectiles = []
        self.pickups = []
        self.warnings = []
        if self.active_boss and not self.active_boss.dead:
            self.active_boss.dead = True
            loc.boss_spawned = False
        self.active_boss = None
        for l in self.locations.values():
            if l is not loc and l.boss_spawned:
                l.boss_spawned = False
                l.enemies = [e for e in l.enemies if not hasattr(e, 'bid')]
        self.particles.clear()
        self.cam.snap(p, loc.wpx, loc.wpy)
        audio.music(loc.biome)
        new = lid not in self.visited
        if new:
            self.visited.append(lid)
        if not quiet:
            if new and not first:
                self.toast(f'НОВАЯ ЛОКАЦИЯ: {loc.cfg["name"]}!', C['magenta'])
                self.toast('Телепорт (T) теперь знает эту землю', C['cyan'])
            else:
                self.toast(f'Локация: {loc.cfg["name"]}', C['dim'])
        self.save_dirty = True

    def teleport_to(self, lid):
        if lid not in self.visited or lid == self.player.loc:
            return
        if self.active_boss is not None:
            self.toast('Босс не отпускает: телепорт недоступен!', C['danger'])
            audio.play('error')
            return
        self.panel = None
        self.fade = dict(t=0.0, dur=0.8, to=lid, switched=False)
        audio.play('teleport')
        self.particles.teleport_fx(self.player.cx, self.player.cy)

    def open_panel(self, name):
        self.panel = name
        self.dlg = None
        self.shop_npc = None
        audio.play('ui')

    def close_panel(self):
        self.panel = None
        self.shop_npc = None
        self.dlg = None
        audio.play('ui')

    def open_dialogue(self, npc):
        self.quest.on_talk(npc.nid, self)
        n = NPCS[npc.nid]
        text = random.choice(n['greet'])
        self.dlg = dict(npc=npc, text=text, shown=0.0, sel=0,
                        options=self.quest.npc_options(npc.nid, self))
        audio.play('ui')

    def dlg_advance(self):
        d = self.dlg
        if not d: return
        if d['shown'] < len(d['text']):
            d['shown'] = len(d['text'])
        else:
            self.dlg_choose(d['sel'])

    def dlg_choose(self, i):
        d = self.dlg
        if not d: return
        d['sel'] = i
        label, action = d['options'][i]
        kind = action[0]
        npc = d['npc']
        if kind == 'accept':
            self.quest.accept(action[1], self)
            d['text'] = f'«{SIDE_QUESTS[action[1]]["name"]}» — записано в журнал (L).'
            d['shown'] = 0
        elif kind == 'complete':
            self.quest.complete_side(action[1], self)
            d['text'] = 'Прими мою благодарность, Грань. Эльдра помнит добрые дела.'
            d['shown'] = 0
        elif kind == 'shop' or kind == 'smith':
            self.shop_npc = npc.nid
            self.panel = 'shop'
            self.dlg = None
            audio.play('select')
            return
        elif kind == 'lore':
            d['text'] = NPCS[npc.nid]['lore']
            d['shown'] = 0
            audio.play('ui')
        elif kind == 'leave':
            self.dlg = None
            audio.play('ui')
            return
        d['options'] = self.quest.npc_options(npc.nid, self)
        d['sel'] = 0

    def buy(self, item):
        p = self.player
        price = SHOP[item]
        if p.gold < price:
            audio.play('error'); return
        p.gold -= price
        if item == 'potion': p.potions += 1
        else: p.elixirs += 1
        audio.play('coin')
        self.toast(f'Куплено: {"зелье" if item == "potion" else "эликсир"}', C['gold'])
        self.save_dirty = True

    def upgrade(self, kind):
        p = self.player
        cur = p.weapon if kind == 'weapon' else p.armor
        if cur >= 5: return
        cost = weapon_cost(cur + 1) if kind == 'weapon' else armor_cost(cur + 1)
        if p.gold < cost:
            audio.play('error'); return
        p.gold -= cost
        if kind == 'weapon': p.weapon += 1
        else:
            p.armor += 1
            p.hp = min(p.hp + 15, p.maxhp())
        audio.play('level', .6)
        self.toast(f'{"Оружие" if kind == "weapon" else "Броня"} улучшено до ур. {cur + 1}!', C['ember'])
        self.save_dirty = True

    def sell_mats(self):
        p = self.player
        total = sum(MATS[m]['sell'] * c for m, c in p.materials.items() if MATS[m]['sell'] > 0)
        if total <= 0: return
        p.gold += int(total * self.diff['gold'])
        p.materials = {m: c for m, c in p.materials.items() if MATS[m]['sell'] == 0}
        audio.play('coin')
        self.toast(f'Материалы проданы: +{total} золота', C['gold'])
        self.save_dirty = True

    def alloc(self, key):
        p = self.player
        if p.points <= 0: return
        p.points -= 1
        p.attrs[key] += 1
        if key == 'vit': p.hp = min(p.hp + 8, p.maxhp())
        if key == 'mag': p.mp = min(p.mp + 6, p.maxmp())
        audio.play('select')
        self.save_dirty = True

    def reset_attrs(self):
        p = self.player
        if p.gold < 100 or sum(p.attrs.values()) == 0: return
        p.gold -= 100
        p.points += sum(p.attrs.values())
        p.attrs = {k: 0 for k in p.attrs}
        p.hp = min(p.hp, p.maxhp()); p.mp = min(p.mp, p.maxmp())
        audio.play('potion')
        self.toast('Характеристики сброшены', C['cyan'])

    def set_quest_sel(self, rid):
        self.quest_sel = rid
        audio.play('ui')

    def abandon_side(self, sid):
        self.quest.abandon(sid, self)
        self.quest_sel = None
        audio.play('ui')

    def spawn_enemy(self, etype, x, y, lvl, elite=False, spawn_ref=None, minion=False):
        e = Enemy(etype, x, y, lvl, elite, spawn_ref, minion)
        self.loc.enemies.append(e)
        return e

    def summon(self, etype, x, y, n):
        minions = sum(1 for e in self.loc.enemies if getattr(e, 'minion', False) and not e.dead)
        for _ in range(n):
            if minions >= 4: break
            xx = utils.clamp(x + random.uniform(-20, 20), 20, self.loc.wpx - 20)
            self.spawn_enemy(etype, xx, self.loc.surface_y(xx), self.loc.cfg['base'], minion=True)
            minions += 1
        self.particles.burst(x, y, C['magenta'], 8, 80, .4)

    def ambush(self, x):
        n = 2 + self.loc.cfg['base'] // 10
        for i in range(n):
            xx = utils.clamp(x + random.choice((-70, 70)) + random.uniform(-20, 20), 20, self.loc.wpx - 20)
            et = random.choice(self.loc.cfg['enemies'])[0]
            self.spawn_enemy(et, xx, self.loc.surface_y(xx), self.loc.cfg['base'] + 1,
                             elite=utils.chance(.25), minion=True)
        self.toast('Засада!', C['warn'])
        audio.play('roar', .5)

    def shock(self, x, y, direction, dmg):
        self.projectiles.append(Projectile('shock', 'enemy', x, y - 12, direction * 160, 0, dmg, self))

    def fan(self, kind, x, y, tx, ty, n, spread, spd, dmg):
        base = math.atan2(ty - y, tx - x)
        for i in range(n):
            a = base + (i - (n - 1) / 2) * (spread / max(1, n - 1)) * 2
            self.projectiles.append(Projectile(kind, 'enemy', x, y, math.cos(a) * spd, math.sin(a) * spd, dmg, self))

    def ring_proj(self, kind, x, y, n, spd, dmg):
        for i in range(n):
            a = i / n * 6.283
            self.projectiles.append(Projectile(kind, 'enemy', x, y, math.cos(a) * spd, math.sin(a) * spd, dmg, self))

    def marker(self, x, w, delay, dmg, color, rain=None, cb=None):
        x = utils.clamp(x, 20, self.loc.wpx - 20)
        self.warnings.append(dict(x=x - w / 2, w=w, t=0.0, delay=delay, dmg=dmg,
                                  c=color, rain=rain, cb=cb))

    def on_enemy_killed(self, e):
        self.stats['kills'] += 1
        self.quest.on_kill(e.etype, e.elite, self.player.loc, self)
        self.player.add_xp(e.xp, self)
        self.particles.add_text(e.cx, e.y - 14, f'+{int(e.xp * self.diff["xp"])}', C['xp'], 8)
        g = max(1, int(e.gold * self.diff['gold']))
        for _ in range(random.randrange(2, 4)):
            self.pickups.append(Pickup('coin', e.cx, e.cy, val=max(1, g // 3)))
        if utils.chance(.12):
            self.pickups.append(Pickup('heart', e.cx, e.cy))
        if utils.chance(.05) or (e.elite and utils.chance(.2)):
            self.pickups.append(Pickup('potion', e.cx, e.cy))
        mc = e.cfg['mc'] * (2 if e.elite else 1)
        if utils.chance(min(1, mc)):
            self.pickups.append(Pickup('mat', e.cx, e.cy, mat=e.cfg['mat']))

    def on_pickup(self, pk):
        p = self.player
        if pk.kind == 'coin':
            p.gold += pk.val
            audio.play('coin', .6)
            self.particles.add_text(p.cx, p.y - 8, f'+{pk.val}з', C['gold'], 8)
        elif pk.kind == 'heart':
            p.heal(15)
            audio.play('heal', .7)
            self.particles.add_text(p.cx, p.y - 8, '+15', C['ok'], 9)
        elif pk.kind == 'potion':
            p.potions += 1
            audio.play('item')
            self.toast('+1 зелье лечения', C['ok'])
        elif pk.kind == 'mat':
            self.on_pickup_mat(pk.mat)

    def on_pickup_mat(self, mat):
        p = self.player
        p.materials[mat] = p.materials.get(mat, 0) + 1
        audio.play('item', .7)
        self.particles.add_text(p.cx, p.y - 8, MATS[mat]['name'], MATS[mat]['c'], 8)
        self.quest.on_pickup(mat, self)
        self.save_dirty = True

    def on_boss_killed(self, bid, boss):
        self.flags.add('boss_' + bid)
        self.active_boss = None
        self.stats['bosses'] += 1
        p = self.player
        p.add_xp(boss.xp, self)
        g = int(boss.gold * self.diff['gold'])
        p.gold += g
        p.potions += 2
        self.toast(f'ПОБЕДА: {BOSS[bid]["name"]}! +{g} золота, +2 зелья', C['gold'])
        self.quest.on_boss(bid, self)
        if bid == 'aether_archon':
            self.victory_t = 2.0
        self.autosave_now()

    def player_died(self):
        if self.state != 'play': return
        self.stats['deaths'] += 1
        self.death_loss = int(self.player.gold * 0.1 * self.diff['pen'])
        self.player.gold -= self.death_loss
        self.state = 'death'
        audio.play('die')
        audio.play('roar', .4)
        self.particles.burst(self.player.cx, self.player.cy, C['hp'], 24, 140, .8)
        if self.active_boss:
            self.active_boss.dead = True
            self.loc.enemies = [e for e in self.loc.enemies if e is not self.active_boss]
            self.loc.boss_spawned = False
            self.active_boss = None
        self.projectiles = []
        self.warnings = []

    def respawn(self):
        p = self.player
        p.hp = p.maxhp(); p.mp = p.maxmp()
        p.iframes = 2.0
        self.enter_location(p.loc, quiet=True)
        self.state = 'play'
        self.toast('Кристалл вернул вас к жизни', C['cyan'])
        audio.play('heal')
        self.autosave_now()

    def victory(self):
        if self.state == 'victory': return
        self.state = 'victory'
        audio.play('victory')
        audio.music('menu')
        self.autosave_now()

    def save_now(self, manual=False):
        save.save(self)
        self.save_dirty = False
        self.save_timer = 0
        self.has_save = True
        self.save_info = save.info()
        if manual:
            self.toast('Игра сохранена ✓', C['ok'])
            audio.play('quest')

    def autosave_now(self):
        if self.player:
            save.save(self)
            self.save_dirty = False
            self.save_timer = 0
            self.has_save = True

    def run(self):
        acc = 0.0
        while self.running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            self.t += dt
            self.keys = pygame.key.get_pressed()
            self.handle_events()
            self.ui.update(dt)
            if self.state == 'play':
                acc += dt
                steps = 0
                while acc >= STEP and steps < 4:
                    self.update_play(STEP)
                    acc -= STEP
                    steps += 1
                if steps == 4: acc = 0
            else:
                acc = 0
            self.render()
        pygame.quit()

    def update_play(self, dt):
        if self.fade:
            f = self.fade
            f['t'] += dt
            if not f['switched'] and f['t'] >= f['dur'] / 2:
                f['switched'] = True
                self.enter_location(f['to'], via='teleport', quiet=True)
                self.particles.teleport_fx(self.player.cx, self.player.cy)
            if f['t'] >= f['dur']:
                self.fade = None
                self.autosave_now()
            return
        if self.victory_t > 0:
            self.victory_t -= dt
            self.particles.update(dt)
            if self.victory_t <= 0:
                self.victory()
            return
        if self.hitstop > 0:
            self.hitstop -= dt
            return
        if self.overlay():
            if self.dlg:
                self.dlg['shown'] = min(len(self.dlg['text']), self.dlg['shown'] + 55 * dt)
            return
        self.playtime += dt
        self.hurt_flash = max(0, self.hurt_flash - dt)
        self.player.update(dt, self)
        self.loc.update(dt, self)
        for pr in self.projectiles:
            pr.update(dt, self)
        self.projectiles = [p for p in self.projectiles if not p.dead]
        for pk in self.pickups:
            pk.update(dt, self)
        self.pickups = [p for p in self.pickups if not p.dead]
        for w in self.warnings:
            w['t'] += dt
            if w['t'] >= w['delay']:
                p = self.player
                gy = self.loc.surface_y(w['x'] + w['w'] / 2)
                if w['rain']:
                    self.projectiles.append(Projectile(w['rain'], 'enemy', w['x'] + w['w'] / 2,
                                                       max(0, p.y - 170), 0, 150, w['dmg'], self))
                elif w['dmg'] and p.x + p.w > w['x'] and p.x < w['x'] + w['w'] and p.y + p.h > gy - 70:
                    p.take_damage(w['dmg'], self, w['x'] + w['w'] / 2)
                if w['cb']:
                    w['cb']()
                self.particles.burst(w['x'] + w['w'] / 2, gy - 10, w['c'], 12, 110, .5, -40, 2, True)
                audio.play('hit', .7)
                w['done'] = True
        self.warnings = [w for w in self.warnings if not w.get('done')]
        self.particles.update(dt)
        self.cam.update(dt, self.player, self.loc.wpx, self.loc.wpy)
        self.quest.on_reach(self.player.loc, self.player.cx, self)
        self.interact_target = None
        best = 36
        for n in self.loc.npcs:
            d = abs(n.cx - self.player.cx)
            if d < best and abs(n.cy - self.player.cy) < 40:
                best = d; self.interact_target = n
        for o in self.loc.objects:
            if o.hidden() or o.kind == 'banner': continue
            d = abs(o.cx - self.player.cx)
            if d < best and abs((o.y + o.h) - (self.player.y + self.player.h)) < 44:
                best = d; self.interact_target = o
        self.save_timer += dt
        if self.save_dirty and self.save_timer > 4:
            self.autosave_now()

    def handle_events(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.quit_game()
            elif ev.type == pygame.VIDEORESIZE and not self.fullscreen:
                self.window = pygame.display.set_mode((max(480, ev.w), max(270, ev.h)), pygame.RESIZABLE)
            elif ev.type == pygame.KEYDOWN:
                self.on_key(ev.key)
            elif ev.type == pygame.MOUSEBUTTONDOWN:
                self.on_mouse(ev.button)

    def on_mouse(self, button):
        pos = self.mouse_pos()
        for r, cb in reversed(self.ui.clickables):
            if r.collidepoint(pos):
                cb()
                return
        if self.state == 'play' and not self.overlay() and not self.fade:
            if button == 1:
                self.player.try_attack(self)
            elif button == 3:
                self.player.try_skill(self)

    def on_key(self, k):
        if k == pygame.K_F11:
            self.toggle_fullscreen(); return
        if k == pygame.K_m:
            self.toggle_mute(); return
        st = self.state
        if st == 'menu':
            items = self.menu_items()
            if k in (pygame.K_UP, pygame.K_w):
                self.menu_idx = (self.menu_idx - 1) % len(items); audio.play('ui')
            elif k in (pygame.K_DOWN, pygame.K_s):
                self.menu_idx = (self.menu_idx + 1) % len(items); audio.play('ui')
            elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_e):
                label, cb, en = items[self.menu_idx]
                if en: cb()
        elif st == 'select':
            if self.confirm_new:
                if k in (pygame.K_RETURN, pygame.K_KP_ENTER): self.confirm_yes()
                elif k == pygame.K_ESCAPE: self.confirm_no()
                return
            if k in (pygame.K_LEFT, pygame.K_a): self.set_select((self.select_idx - 1) % 3)
            elif k in (pygame.K_RIGHT, pygame.K_d): self.set_select((self.select_idx + 1) % 3)
            elif k in (pygame.K_1, pygame.K_2, pygame.K_3): self.set_diff(k - pygame.K_1)
            elif k in (pygame.K_RETURN, pygame.K_KP_ENTER): self.start_new()
            elif k == pygame.K_ESCAPE: self.back_to_menu()
        elif st == 'intro':
            if k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_e, pygame.K_SPACE): self.intro_next()
            elif k == pygame.K_ESCAPE: self.intro_skip()
        elif st == 'controls':
            if k in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_F1): self.close_controls()
        elif st == 'death':
            if k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_e): self.respawn()
            elif k == pygame.K_ESCAPE: self.to_menu()
        elif st == 'victory':
            if k in (pygame.K_RETURN, pygame.K_KP_ENTER): self.free_play()
            elif k == pygame.K_ESCAPE: self.to_menu()
        elif st == 'play':
            self.on_key_play(k)

    def on_key_play(self, k):
        p = self.player
        if self.dlg:
            if k in (pygame.K_e, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.dlg_advance()
            elif k in (pygame.K_UP, pygame.K_w):
                self.dlg['sel'] = (self.dlg['sel'] - 1) % len(self.dlg['options']); audio.play('ui')
            elif k in (pygame.K_DOWN, pygame.K_s):
                self.dlg['sel'] = (self.dlg['sel'] + 1) % len(self.dlg['options']); audio.play('ui')
            elif k == pygame.K_ESCAPE:
                self.dlg = None; audio.play('ui')
            return
        if self.panel:
            if k == pygame.K_ESCAPE:
                self.close_panel(); return
            if self.panel == 'char' and k in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                self.alloc(['str', 'vit', 'agi', 'mag'][k - pygame.K_1]); return
            if self.panel == 'teleport' and pygame.K_1 <= k <= pygame.K_7:
                lid = LOC_ORDER[k - pygame.K_1]
                if lid in self.visited: self.teleport_to(lid)
                return
            toggles = {pygame.K_c: 'char', pygame.K_i: 'inv', pygame.K_l: 'quests', pygame.K_t: 'teleport'}
            if k in toggles:
                if toggles[k] == self.panel: self.close_panel()
                else: self.open_panel(toggles[k])
            return
        if k == pygame.K_ESCAPE:
            self.open_panel('pause'); return
        if k == pygame.K_F5:
            self.save_now(True); return
        if k == pygame.K_F1:
            self.open_controls('pause'); return
        toggles = {pygame.K_c: 'char', pygame.K_i: 'inv', pygame.K_l: 'quests', pygame.K_t: 'teleport'}
        if k in toggles:
            self.open_panel(toggles[k]); return
        if self.fade: return
        if k in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
            down = self.keys[pygame.K_s] or self.keys[pygame.K_DOWN]
            if down and p.on_ground:
                p.drop_t = 0.25
                p.vy = 60
            else:
                p.jump_buf = 0.12
        elif k in (pygame.K_LSHIFT, pygame.K_RSHIFT):
            p.dash(self)
        elif k == pygame.K_e:
            if self.interact_target is not None:
                self.interact_target.interact(self)
        elif k == pygame.K_q:
            p.use_potion(self)

    def render(self):
        self.ui.begin_frame()
        cv = self.canvas
        cv.fill(C['bg'])
        st = self.state
        if st == 'menu':
            self.ui.draw_menu(cv, self)
        elif st == 'select':
            self.ui.draw_select(cv, self)
        elif st == 'intro':
            self.ui.draw_intro(cv, self)
        elif st == 'controls':
            if self.controls_from == 'menu' or self.player is None:
                self.ui.draw_menu_bg(cv, self)
            else:
                self.render_world(cv)
            self.ui.draw_controls(cv, self)
        elif st == 'victory':
            self.ui.draw_victory(cv, self)
        elif st in ('play', 'death'):
            self.render_world(cv)
            if st == 'play':
                self.ui.draw_hud(cv, self)
                self.ui.draw_toasts(cv, y0=30 if self.active_boss else 26)
                if self.dlg: self.ui.draw_dialogue(cv, self)
                elif self.panel == 'pause': self.ui.draw_pause(cv, self)
                elif self.panel == 'char': self.ui.draw_char(cv, self)
                elif self.panel == 'inv': self.ui.draw_inv(cv, self)
                elif self.panel == 'quests': self.ui.draw_quests(cv, self)
                elif self.panel == 'teleport': self.ui.draw_teleport(cv, self)
                elif self.panel == 'shop': self.ui.draw_shop(cv, self)
                if self.fade:
                    f = self.fade
                    half = f['dur'] / 2
                    a = int(255 * (f['t'] / half if f['t'] < half else 1 - (f['t'] - half) / half))
                    s = pygame.Surface((VW, VH), pygame.SRCALPHA)
                    s.fill((*C['scrim'], utils.clamp(a, 0, 255)))
                    cv.blit(s, (0, 0))
            else:
                self.ui.draw_death(cv, self)
        self.ui.draw_mute(cv, self)
        ww, wh = self.window.get_size()
        scale = max(1, min(ww // VW, wh // VH))
        if ww < VW or wh < VH:
            scaled = pygame.transform.smoothscale(cv, (ww, wh))
            self.window.blit(scaled, (0, 0))
            self.view_scale, self.view_ox, self.view_oy = ww / VW, 0, 0
        else:
            dw, dh = VW * scale, VH * scale
            ox, oy = (ww - dw) // 2, (wh - dh) // 2
            self.window.fill(C['bg'])
            self.window.blit(pygame.transform.scale(cv, (dw, dh)), (ox, oy))
            self.view_scale, self.view_ox, self.view_oy = scale, ox, oy
        pygame.mouse.set_visible(not (self.state == 'play' and not self.overlay()))
        pygame.display.flip()

    def render_world(self, cv):
        if self.loc is None or self.player is None:
            self.ui.draw_menu_bg(cv, self)
            return
        ox, oy = self.cam.off()
        self.camx, self.camy = ox, oy
        loc = self.loc
        loc.draw_bg(cv, ox, oy, self.t)
        loc.draw_terrain(cv, ox, oy)
        for o in loc.objects:
            o.draw(cv, ox, oy, self)
        for n in loc.npcs:
            n.draw(cv, ox, oy, self)
        for pk in self.pickups:
            pk.draw(cv, ox, oy)
        for w in self.warnings:
            k = w['t'] / w['delay']
            gy = loc.surface_y(w['x'] + w['w'] / 2)
            x, y = int(w['x'] - ox), int(gy - oy)
            zone = pygame.Surface((int(w['w']), 70), pygame.SRCALPHA)
            zone.fill((*w['c'], int(30 + 50 * k)))
            cv.blit(zone, (x, y - 70))
            pygame.draw.rect(cv, w['c'], (x, y - 3, int(w['w'] * k), 3))
            pygame.draw.rect(cv, w['c'], (x, y - 70, int(w['w']), 70), 1)
        for e in loc.enemies:
            e.draw(cv, ox, oy, self)
        self.player.draw(cv, ox, oy, self)
        for pr in self.projectiles:
            pr.draw(cv, ox, oy)
        loc.lights(cv, ox, oy, self.t)
        self.particles.draw(cv, ox, oy)
        loc.draw_front(cv, ox, oy, self.t)