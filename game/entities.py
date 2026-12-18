import math
import random
import pygame
from .settings import (C, TILE, ROWS, GRAV, JUMP, DASH_SPD, CLASSES, ENEMIES, BOSS,
                       MATS, LOCS, DIFFS, xp_for)
from . import utils, audio
from .sprites import S

def move_entity(e, world, dt, gravity=True, platforms=True):
    if gravity:
        e.vy = min(e.vy + GRAV * dt, 540)
    e.x += e.vx * dt
    for tx, ty, t in world.tiles_in_rect(e.x, e.y, e.w, e.h):
        if t == 1:
            if e.vx > 0: e.x = tx * TILE - e.w - 0.01
            elif e.vx < 0: e.x = (tx + 1) * TILE + 0.01
            e.vx = 0
            break
    pb = e.y + e.h
    e.y += e.vy * dt
    e.on_ground = False
    dropping = getattr(e, 'drop_t', 0) > 0
    for tx, ty, t in world.tiles_in_rect(e.x, e.y, e.w, e.h):
        top = ty * TILE
        land = t == 1 or (t == 2 and platforms and e.vy > 0 and pb <= top + 1 and not dropping)
        if land:
            if e.vy > 0:
                e.y = top - e.h; e.vy = 0; e.on_ground = True
            elif e.vy < 0 and t == 1:
                e.y = (ty + 1) * TILE; e.vy = 0
            break
    e.x = utils.clamp(e.x, 2, world.wpx - e.w - 2)
    e.hazard = False
    for tx, ty, t in world.tiles_in_rect(e.x + 2, e.y + 2, max(1, e.w - 4), max(1, e.h - 2)):
        if t == 3:
            e.hazard = True
            break

class Entity:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = float(x), float(y), w, h
        self.vx = self.vy = 0.0
        self.facing = 1
        self.on_ground = False
        self.hazard = False
        self.dead = False
        self.flash = 0.0
        self.drop_t = 0.0
        self.anim_t = random.random() * 4

    @property
    def rect(self): return pygame.Rect(int(self.x), int(self.y), self.w, self.h)
    @property
    def cx(self): return self.x + self.w / 2
    @property
    def cy(self): return self.y + self.h / 2

class Player(Entity):
    def __init__(self, cls):
        super().__init__(0, 0, 10, 20)
        self.cls = cls
        self.cfg = CLASSES[cls]
        self.level, self.xp, self.gold, self.points = 1, 0, 30, 0
        self.attrs = {'str': 0, 'vit': 0, 'agi': 0, 'mag': 0}
        self.weapon, self.armor = 0, 0
        self.potions, self.elixirs = 3, 0
        self.materials = {}
        self.loc = 'meadow'
        self.hp = self.maxhp(); self.mp = self.maxmp()
        self.attack_t = 0.0; self.attack_cd = 0.0
        self.skill_cd = 0.0; self.dash_cd = 0.0; self.dash_t = 0.0
        self.iframes = 0.0; self.hazard_cd = 0.0; self.potion_cd = 0.0
        self.jump_buf = 0.0; self.coyote = 0.0; self.air_jumps = 1
        self.regen_delay = 0.0
        self.swing_hit = set()
        self.mp_warn = 0.0

    def maxhp(self): return int(self.cfg['hp'] + self.attrs['vit'] * 8 + self.armor * 15 + (self.level - 1) * 4)
    def maxmp(self): return int(self.cfg['mp'] + self.attrs['mag'] * 6)
    def dmg(self):   return int(self.cfg['dmg'] + self.attrs['str'] * 2 + self.weapon * 4 + self.level * 0.5)
    def speed(self): return self.cfg['spd'] + min(40, self.attrs['agi'] * 1.5)
    def crit(self):  return 0.05 + self.attrs['agi'] * 0.005
    def update(self, dt, game):
        for k in ('attack_t', 'attack_cd', 'skill_cd', 'dash_cd', 'dash_t', 'iframes',
                  'hazard_cd', 'potion_cd', 'jump_buf', 'coyote', 'regen_delay', 'drop_t', 'mp_warn'):
            setattr(self, k, max(0.0, getattr(self, k) - dt))
        self.anim_t += dt
        keys = game.keys
        direction = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  direction -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: direction += 1
        if self.dash_t > 0:
            self.vx = self.facing * DASH_SPD
            self.vy = 0
            game.particles.trail(self.cx, self.cy, self.cfg['pal']['accent'], 3)
        else:
            target = direction * self.speed()
            self.vx = utils.lerp(self.vx, target, min(1, 14 * dt))
            if direction and self.attack_t <= 0:
                self.facing = direction
        if self.on_ground:
            self.coyote = 0.1
            self.air_jumps = 1
        if self.jump_buf > 0:
            if self.on_ground or self.coyote > 0:
                self.vy = -JUMP; self.jump_buf = 0; self.coyote = 0
                audio.play('jump'); game.particles.burst(self.cx, self.y + self.h, C['dim'], 5, 40, .3, 100, 1)
            elif self.level >= 5 and self.air_jumps > 0:
                self.vy = -JUMP * 0.92; self.jump_buf = 0; self.air_jumps -= 1
                audio.play('jump'); game.particles.ring(self.cx, self.y + self.h, C['cyan'], 8, 60, .3)
        move_entity(self, game.loc, dt)
        if self.hazard and self.hazard_cd <= 0:
            self.hazard_cd = 0.8
            self.take_damage(10 + LOCS[self.loc]['base'] * 2, game)
        if self.y > game.loc.wpy + 40:
            self.x = game.loc.waypoint_x; self.y = 0; self.vy = 0
            self.take_damage(self.maxhp() * 0.15, game)
        mouse = pygame.mouse.get_pressed()
        if keys[pygame.K_j] or mouse[0]:
            self.try_attack(game)
        if keys[pygame.K_k] or mouse[2]:
            self.try_skill(game)
        if self.cfg['range'] == 'melee' and 0.05 < self.attack_t < 0.17:
            hb = pygame.Rect(int(self.cx + (4 if self.facing > 0 else -30)), int(self.y - 2), 26, self.h + 4)
            for e in game.loc.enemies:
                if not e.dead and id(e) not in self.swing_hit and hb.colliderect(e.rect):
                    self.swing_hit.add(id(e))
                    self.hit_enemy(e, self.dmg(), game)
        self.mp = min(self.maxmp(), self.mp + (2 + self.attrs['mag'] * 0.15) * dt)
        near_wp = abs(self.cx - game.loc.waypoint_x) < 60
        if self.regen_delay <= 0 or near_wp:
            self.hp = min(self.maxhp(), self.hp + (4 if near_wp else 1) * dt)

    def hit_enemy(self, e, base, game):
        crit = utils.chance(self.crit())
        dmg = int(base * (1.7 if crit else 1) * random.uniform(0.9, 1.1))
        e.take_damage(dmg, game, self.cx, crit)
        if crit:
            game.hitstop = max(game.hitstop, 0.05)
            game.cam.shake(0.18)

    def try_attack(self, game):
        if self.attack_cd > 0: return
        self.attack_cd = self.cfg['atk_cd']
        self.attack_t = 0.22
        self.swing_hit = set()
        r = self.cfg['range']
        if r == 'melee':
            audio.play('swing')
        else:
            audio.play('shoot')
            kind = 'arrow' if r == 'arrow' else 'bolt'
            spd = 340 if r == 'arrow' else 300
            game.projectiles.append(Projectile(kind, 'player', self.cx + self.facing * 8,
                                               self.cy - 2, self.facing * spd, 0, self.dmg(), game))

    def try_skill(self, game):
        if self.skill_cd > 0: return
        cost = self.cfg['cost']
        if self.mp < cost:
            if self.mp_warn <= 0:
                self.mp_warn = 1.5
                game.toast('Не хватает эфира', C['mp'])
                audio.play('error')
            return
        self.mp -= cost
        self.skill_cd = self.cfg['skill_cd']
        audio.play('crit')
        game.cam.shake(0.3)
        if self.cls == 'knight':
            game.particles.ring(self.cx, self.cy, C['cyan'], 22, 160, .4)
            for e in game.loc.enemies:
                if not e.dead and utils.dist(self.cx, self.cy, e.cx, e.cy) < 48:
                    self.hit_enemy(e, self.dmg() * 1.8, game)
        elif self.cls == 'ranger':
            for i in range(5):
                a = (i - 2) * 0.16
                vx = math.cos(a) * 330 * self.facing
                vy = math.sin(a) * 330
                game.projectiles.append(Projectile('arrow', 'player', self.cx, self.cy - 2,
                                                   vx, vy, int(self.dmg() * 0.8), game))
        else:
            game.particles.ring(self.cx, self.cy, C['magenta'], 26, 200, .5)
            game.particles.burst(self.cx, self.cy, C['cyan'], 16, 120, .5, 0, 2, True)
            for e in game.loc.enemies:
                if not e.dead and utils.dist(self.cx, self.cy, e.cx, e.cy) < 62:
                    self.hit_enemy(e, self.dmg() * 2.6, game)

    def dash(self, game):
        if self.dash_cd > 0: return
        self.dash_t = 0.16
        self.dash_cd = max(0.55, 1.15 - self.attrs['agi'] * 0.02)
        self.iframes = max(self.iframes, 0.22)
        audio.play('dash')
        game.particles.burst(self.cx, self.cy, self.cfg['pal']['accent'], 6, 50, .3, 0, 2, True)

    def take_damage(self, n, game, srcx=None):
        if self.iframes > 0 or self.dead: return
        n = max(1, int(n * game.diff['edmg']))
        self.hp -= n
        self.iframes = 0.9
        self.regen_delay = 6
        game.hurt_flash = 0.3
        game.cam.shake(0.35)
        audio.play('hurt')
        game.particles.add_text(self.cx, self.y - 6, f'-{n}', C['hp'], 10)
        game.particles.burst(self.cx, self.cy, C['hp'], 8, 80, .4)
        if srcx is not None:
            self.vx = 140 * (1 if self.cx > srcx else -1)
            self.vy = -120
        if self.hp <= 0:
            self.hp = 0
            game.player_died()

    def heal(self, n):
        self.hp = min(self.maxhp(), self.hp + n)

    def add_xp(self, n, game):
        n = int(n * game.diff['xp'])
        self.xp += n
        while self.xp >= xp_for(self.level):
            self.xp -= xp_for(self.level)
            self.level += 1
            self.points += 3
            self.hp = self.maxhp(); self.mp = self.maxmp()
            audio.play('level')
            game.particles.ring(self.cx, self.cy, C['gold'], 24, 150, .7)
            game.particles.add_text(self.cx, self.y - 16, f'УРОВЕНЬ {self.level}!', C['gold'], 14)
            game.toast(f'Новый уровень: {self.level}  (+3 очка, клавиша C)', C['gold'])
            if self.level == 5:
                game.toast('Открыт двойной прыжок!', C['cyan'])
            game.save_dirty = True

    def use_potion(self, game):
        if self.potion_cd > 0: return
        if self.potions <= 0:
            game.toast('Нет зелий — купите у травницы или торговки', C['warn']); audio.play('error'); return
        if self.hp >= self.maxhp(): return
        self.potions -= 1
        self.potion_cd = 1.0
        self.heal(self.maxhp() * 0.45)
        audio.play('potion')
        game.particles.burst(self.cx, self.cy, C['ok'], 10, 60, .5, -60, 2, True)

    def use_elixir(self, game):
        if self.elixirs <= 0: return
        self.elixirs -= 1
        self.hp = self.maxhp(); self.mp = self.maxmp()
        audio.play('potion')
        game.particles.ring(self.cx, self.cy, C['cyan'], 18, 120, .6)
        game.toast('Эликсир эфира: силы восстановлены', C['cyan'])

    def state_frame(self):
        if self.dash_t > 0: return 'dash', 0
        if self.attack_t > 0:
            f = 0 if self.attack_t > 0.15 else (1 if self.attack_t > 0.07 else 2)
            return 'attack', f
        if not self.on_ground:
            return ('jump', 0) if self.vy < 0 else ('fall', 0)
        if abs(self.vx) > 20:
            return 'run', int(self.anim_t * 10) % 4
        return 'idle', int(self.anim_t * 2) % 2

    def draw(self, surf, ox, oy, game):
        if self.iframes > 0 and int(self.iframes * 12) % 2 == 0 and self.dash_t <= 0:
            return
        st, f = self.state_frame()
        frames = (S['hero'] if self.facing > 0 else S['hero_f'])[self.cls][st]
        img = frames[f % len(frames)]
        x, y = int(self.x - ox) - 3, int(self.y - oy) - 2
        pygame.draw.ellipse(surf, (10, 6, 20), (x + 3, int(self.y + self.h - oy) - 1, 10, 3))
        surf.blit(img, (x, y))
        if self.cfg['range'] == 'melee' and self.attack_t > 0.04:
            fi = 0 if self.attack_t > 0.15 else (1 if self.attack_t > 0.07 else 2)
            sl = S['fx'][fi]
            if self.facing < 0: sl = pygame.transform.flip(sl, True, False)
            surf.blit(sl, (x + (10 if self.facing > 0 else -12), y + 1), special_flags=pygame.BLEND_RGB_ADD)

class Enemy(Entity):
    def __init__(self, etype, x, y, lvl, elite=False, spawn_ref=None, minion=False):
        cfg = ENEMIES[etype]
        w, h = cfg['w'], cfg['h']
        if elite: w, h = int(w * 1.3), int(h * 1.3)
        super().__init__(x, y - h, w, h)
        self.etype = etype
        self.cfg = cfg
        self.lvl = lvl
        self.elite = elite
        self.minion = minion
        self.spawn_ref = spawn_ref
        m = 1 + 0.07 * (lvl - 1)
        self.maxhp = int(cfg['hp'] * m * (3.2 if elite else 1))
        self.hp = self.maxhp
        self.dmg = int(cfg['dmg'] * (1 + 0.045 * (lvl - 1)) * (1.5 if elite else 1))
        self.xp = int(cfg['xp'] * (1 + 0.06 * (lvl - 1)) * (3 if elite else 1))
        self.gold = int(cfg['gold'] * (3 if elite else 1))
        self.spd = cfg['spd'] * (1.15 if elite else 1)
        self.fly = cfg.get('fly', False)
        self.anchor_x, self.anchor_y = self.cx, self.cy
        self.state = 'idle'
        self.state_t = 0.0
        self.atk_cd = random.uniform(0.4, 1.4)
        self.touch_cd = 0.0
        self.hop_t = random.uniform(0.2, 1.0)
        self.patrol_dir = random.choice((-1, 1))
        self.throw_cd = random.uniform(1, 3)
        self.windup = 0.0

    def update(self, dt, game):
        if self.dead: return
        self.anim_t += dt
        self.flash = max(0, self.flash - dt)
        self.atk_cd = max(0, self.atk_cd - dt)
        self.touch_cd = max(0, self.touch_cd - dt)
        self.throw_cd = max(0, self.throw_cd - dt)
        self.windup = max(0, self.windup - dt)
        p = game.player
        d = utils.dist(self.cx, self.cy, p.cx, p.cy)
        aggro = self.cfg['aggro']
        beh = self.cfg['beh']
        sgn = 1 if p.cx > self.cx else -1
        if self.windup > 0:
            self.vx *= 0.8
        elif beh == 'hop':
            if self.on_ground:
                self.vx *= 0.8
                self.hop_t -= dt
                if self.hop_t <= 0:
                    self.hop_t = self.cfg['cd'] + random.uniform(0, .5)
                    if d < aggro:
                        self.vx = sgn * self.spd; self.vy = -170
                    else:
                        self.vx = self.patrol_dir * self.spd * .5; self.vy = -120
                        if utils.chance(.3): self.patrol_dir *= -1
        elif beh == 'run':
            if d < aggro:
                self.facing = sgn
                self.vx = sgn * self.spd
                if d < 30 and self.atk_cd <= 0 and self.on_ground:
                    self.vx = sgn * self.spd * 2.4; self.vy = -90
                    self.atk_cd = self.cfg['cd']
            else:
                self.vx = self.patrol_dir * self.spd * .35
                self.facing = self.patrol_dir
                if abs(self.cx - self.anchor_x) > 70: self.patrol_dir *= -1
        elif beh == 'fly':
            if d < aggro:
                dx, dy = p.cx - self.cx, p.cy - self.cy
                dd = max(1, d)
                self.vx = utils.lerp(self.vx, dx / dd * self.spd, min(1, 3 * dt))
                self.vy = utils.lerp(self.vy, dy / dd * self.spd, min(1, 3 * dt))
            else:
                tx = self.anchor_x + math.sin(self.anim_t * 1.3) * 30
                ty = self.anchor_y + math.sin(self.anim_t * 2.1) * 14
                self.vx = utils.lerp(self.vx, (tx - self.cx) * 2, min(1, 2 * dt))
                self.vy = utils.lerp(self.vy, (ty - self.cy) * 2, min(1, 2 * dt))
            self.facing = 1 if self.vx > 0 else -1
        elif beh == 'walk':
            if d < aggro:
                self.facing = sgn
                self.vx = sgn * self.spd if d > 26 else 0
                if d < 34 and self.atk_cd <= 0:
                    self.windup = 0.35
                    self.atk_cd = self.cfg['cd']
                    self.state = 'swing'; self.state_t = 0.35
                if self.cfg.get('proj') and 60 < d < 170 and self.throw_cd <= 0:
                    self.throw_cd = 2.6
                    game.projectiles.append(Projectile('bone', 'enemy', self.cx, self.cy - 4,
                                                       sgn * 150, -120, self.dmg, game))
            else:
                self.vx = self.patrol_dir * self.spd * .3
                self.facing = self.patrol_dir
                if abs(self.cx - self.anchor_x) > 60: self.patrol_dir *= -1
            if self.state == 'swing':
                self.state_t -= dt
                if self.state_t <= 0:
                    self.state = 'idle'
                    hb = pygame.Rect(int(self.cx + (0 if self.facing > 0 else -30)), int(self.y), 30, self.h)
                    if hb.colliderect(p.rect):
                        p.take_damage(self.dmg, game, self.cx)
        elif beh == 'ranged':
            if d < aggro:
                self.facing = sgn
                want = 120
                if d < want - 20: self.vx = -sgn * self.spd
                elif d > want + 30: self.vx = sgn * self.spd
                else: self.vx *= 0.8
                if self.fly:
                    ty = p.cy - 30 + math.sin(self.anim_t * 2) * 12
                    self.vy = utils.lerp(self.vy, (ty - self.cy) * 2.5, min(1, 3 * dt))
                if self.atk_cd <= 0:
                    self.windup = 0.4
                    self.atk_cd = self.cfg['cd']
                    self.state = 'shot'; self.state_t = 0.4
            else:
                self.vx *= 0.8
                if self.fly:
                    self.vy = math.sin(self.anim_t * 2) * 14
            if self.state == 'shot':
                self.state_t -= dt
                if self.state_t <= 0:
                    self.state = 'idle'
                    dx, dy = p.cx - self.cx, p.cy - self.cy
                    dd = max(1, math.hypot(dx, dy))
                    spd = 170
                    game.projectiles.append(Projectile(self.cfg['proj'], 'enemy', self.cx, self.cy,
                                                       dx / dd * spd, dy / dd * spd, self.dmg, game))
        elif beh == 'tank':
            if d < aggro:
                self.facing = sgn
                self.vx = sgn * self.spd if d > 40 else 0
                if d < 48 and self.atk_cd <= 0:
                    self.windup = 0.6
                    self.atk_cd = self.cfg['cd']
                    self.state = 'slam'; self.state_t = 0.6
            else:
                self.vx = self.patrol_dir * self.spd * .3
                if abs(self.cx - self.anchor_x) > 50: self.patrol_dir *= -1
            if self.state == 'slam':
                self.state_t -= dt
                if self.state_t <= 0:
                    self.state = 'idle'
                    game.shock(self.cx, self.y + self.h, 1, self.dmg)
                    game.shock(self.cx, self.y + self.h, -1, self.dmg)
                    game.cam.shake(0.3)
                    audio.play('hit')
        move_entity(self, game.loc, dt, gravity=not self.fly, platforms=not self.fly)
        if self.y > game.loc.wpy + 30:
            self.y = game.loc.surface_y(self.cx) - self.h - 2
            self.vy = 0
        if self.touch_cd <= 0 and self.rect.colliderect(p.rect):
            self.touch_cd = 0.9
            p.take_damage(self.dmg, game, self.cx)

    def take_damage(self, n, game, srcx=None, crit=False):
        if self.dead: return
        self.hp -= n
        self.flash = 0.08
        if srcx is not None and not isinstance(self, Boss):
            self.vx += 110 * (1 if self.cx > srcx else -1)
        game.particles.add_text(self.cx, self.y - 4, (f'КРИТ {n}' if crit else str(n)),
                                C['gold'] if crit else C['white'], 12 if crit else 10)
        game.particles.burst(self.cx, self.cy, C['white'], 4, 60, .25, 120, 1)
        audio.play('crit' if crit else 'hit', .8)
        if self.hp <= 0:
            self.die(game)

    def die(self, game):
        self.dead = True
        col = MATS.get(self.cfg['mat'], {}).get('c', C['venom'])
        game.particles.burst(self.cx, self.cy, col, 14, 110, .5)
        game.particles.burst(self.cx, self.cy, C['white'], 6, 60, .3)
        audio.play('die')
        game.on_enemy_killed(self)

    def draw(self, surf, ox, oy, game):
        key = 'enemy_e' if self.elite else 'enemy'
        keyf = 'enemy_ef' if self.elite else 'enemy_f'
        frames = (S[key] if self.facing > 0 else S[keyf])[self.etype]
        img = frames[int(self.anim_t * 6) % len(frames)]
        x, y = int(self.x - ox) - (img.get_width() - self.w) // 2, int(self.y - oy) - (img.get_height() - self.h)
        if self.elite:
            surf.blit(utils.glow(12, C['gold']), (int(self.cx - ox) - 12, int(self.cy - oy) - 12),
                      special_flags=pygame.BLEND_RGB_ADD)
        if self.flash > 0:
            img = utils.white(img)
        elif self.windup > 0 and int(self.windup * 14) % 2 == 0:
            img = utils.white(img)
        surf.blit(img, (x, y))
        if self.hp < self.maxhp:
            utils.bar(surf, self.x - ox, self.y - oy - 5, self.w, 3, self.hp / self.maxhp, C['hp'], border=(40, 24, 60))
        if self.elite:
            utils.text(surf, 'Элита', 8, C['gold'], self.cx - ox, self.y - oy - 14, 'center')

class Boss(Enemy):
    PATTERNS = {
        'slime_king':      [['hop_slam', 'summon'], ['hop_slam', 'summon', 'hop_slam']],
        'root_beast':      [['spike_row', 'seed_volley'], ['spike_row', 'seed_volley', 'summon']],
        'bone_tyrant':     [['charge', 'nova'], ['charge', 'nova', 'summon']],
        'ash_colossus':    [['fire_rain', 'slam'], ['fire_rain', 'slam', 'slam']],
        'frost_matriarch': [['ice_fan', 'icicles'], ['ice_fan', 'icicles', 'blink']],
        'deep_warden':     [['zap_orbs', 'tentacles'], ['zap_orbs', 'tentacles', 'bubble_ring']],
        'aether_archon':   [['bolt_triple', 'tele_strike'], ['ring10', 'summon', 'tele_strike'],
                            ['spiral', 'tele_strike', 'ring10']],
    }

    def __init__(self, bid, x, y, game):
        cfg = BOSS[bid]
        base = ENEMIES[cfg['base']]
        w, h = base['w'] * 3, base['h'] * 3
        Entity.__init__(self, x, y - h, w, h)
        self.bid = bid
        self.bcfg = cfg
        self.etype = cfg['base']
        self.cfg = base
        self.elite = False
        self.minion = False
        self.spawn_ref = None
        self.fly = False
        self.lvl = LOCS[game.player.loc]['base'] + 2
        self.maxhp = int(cfg['hp'] * game.diff['ehp'])
        self.hp = self.maxhp
        self.dmg = cfg['dmg']
        self.xp = cfg['xp']
        self.gold = cfg['gold']
        self.spd = 40 if bid != 'root_beast' else 12
        self.phase = 1
        self.max_phase = 3 if bid == 'aether_archon' else 2
        self.state = 'idle'
        self.state_t = 0.0
        self.atk_timer = 2.0
        self.atk_idx = 0
        self.cur_atk = None
        self.touch_cd = 0.0
        self.windup = 0.0
        self.slam_on_land = False
        self.charge_t = 0.0
        self.spiral_t = 0.0
        self.spiral_n = 0
        self.spiral_a = 0.0
        self.anchor_x = self.cx

    def update(self, dt, game):
        if self.dead: return
        self.anim_t += dt
        self.flash = max(0, self.flash - dt)
        self.touch_cd = max(0, self.touch_cd - dt)
        p = game.player
        frac = self.hp / self.maxhp
        want = 3 if (self.max_phase == 3 and frac < 0.33) else (2 if frac < 0.66 else 1)
        if want > self.phase:
            self.phase = want
            audio.play('roar')
            game.cam.shake(0.5)
            game.particles.ring(self.cx, self.cy, self.bcfg['acc'], 26, 180, .7)
            game.toast(f'{self.bcfg["name"]}: фаза {self.phase}!', C['danger'])
        mult = 1 + 0.25 * (self.phase - 1)
        sgn = 1 if p.cx > self.cx else -1
        if self.state == 'idle':
            self.facing = sgn
            self.vx = sgn * self.spd if abs(p.cx - self.cx) > 60 else 0
            self.atk_timer -= dt * mult
            if self.atk_timer <= 0:
                pats = self.PATTERNS[self.bid][min(self.phase, len(self.PATTERNS[self.bid])) - 1]
                self.cur_atk = pats[self.atk_idx % len(pats)]
                self.atk_idx += 1
                self.state = 'windup'
                self.state_t = 0.55 / mult
                self.windup = self.state_t
                self.vx = 0
        elif self.state == 'windup':
            self.vx = 0
            self.state_t -= dt
            if self.state_t <= 0:
                self.execute(game)
                if self.state == 'windup':
                    self.state = 'recover'; self.state_t = 0.6 / mult
        elif self.state == 'recover':
            self.vx *= 0.85
            self.state_t -= dt
            if self.state_t <= 0:
                self.state = 'idle'
                self.atk_timer = random.uniform(1.4, 2.2)
        elif self.state == 'charge':
            self.charge_t -= dt
            if self.charge_t <= 0 or abs(self.vx) < 10:
                self.state = 'recover'; self.state_t = 0.7
        elif self.state == 'spiral':
            self.spiral_t -= dt
            self.vx = 0
            if self.spiral_t <= 0 and self.spiral_n > 0:
                self.spiral_t = 0.1
                self.spiral_n -= 1
                self.spiral_a += 0.55
                game.projectiles.append(Projectile('aether', 'enemy', self.cx, self.cy,
                                                   math.cos(self.spiral_a) * 140,
                                                   math.sin(self.spiral_a) * 140, self.dmg, game))
            if self.spiral_n <= 0:
                self.state = 'recover'; self.state_t = 0.8
        move_entity(self, game.loc, dt, gravity=True, platforms=False)
        if self.slam_on_land and self.on_ground:
            self.slam_on_land = False
            game.shock(self.cx, self.y + self.h, 1, self.dmg)
            game.shock(self.cx, self.y + self.h, -1, self.dmg)
            game.cam.shake(0.45)
            audio.play('hit')
            game.particles.burst(self.cx, self.y + self.h, self.bcfg['acc'], 12, 100, .4)
        if self.touch_cd <= 0 and self.rect.colliderect(p.rect):
            self.touch_cd = 0.8
            p.take_damage(self.dmg * (1.4 if self.state == 'charge' else 1), game, self.cx)

    def execute(self, game):
        p = game.player
        a = self.cur_atk
        sgn = 1 if p.cx > self.cx else -1
        if a == 'hop_slam':
            self.vy = -260; self.vx = sgn * 170
            self.slam_on_land = True
            self.state = 'recover'; self.state_t = 1.2
        elif a == 'summon':
            et = {'slime_king': 'slime', 'root_beast': 'bat', 'bone_tyrant': 'skeleton',
                  'aether_archon': 'wisp'}.get(self.bid, 'slime')
            game.summon(et, self.cx - 60, self.y, 2)
            game.summon(et, self.cx + 60, self.y, 1)
            audio.play('roar', .6)
        elif a == 'spike_row':
            for dx in (-40, 0, 40):
                game.marker(p.cx + dx, 26, 0.7, self.dmg, C['venom'])
        elif a == 'seed_volley':
            game.fan('seed', self.cx, self.cy, p.cx, p.cy, 3, 0.5, 190, self.dmg)
        elif a == 'charge':
            self.state = 'charge'; self.charge_t = 0.75
            self.vx = sgn * 300
            audio.play('dash')
        elif a == 'nova':
            game.ring_proj('bone', self.cx, self.cy, 8, 150, self.dmg)
        elif a == 'fire_rain':
            for _ in range(5):
                game.marker(p.cx + random.uniform(-130, 130), 24, 0.85, self.dmg, C['ember'], rain='fire')
        elif a == 'slam':
            game.shock(self.cx, self.y + self.h, 1, self.dmg)
            game.shock(self.cx, self.y + self.h, -1, self.dmg)
            game.cam.shake(0.5); audio.play('hit')
        elif a == 'ice_fan':
            game.fan('ice', self.cx, self.cy, p.cx, p.cy, 5, 0.7, 190, self.dmg)
        elif a == 'icicles':
            for i in range(6):
                game.marker(p.cx - 90 + i * 36, 20, 0.5 + i * 0.18, self.dmg, C['frost'], rain='ice')
        elif a == 'blink':
            game.particles.teleport_fx(self.cx, self.cy)
            self.x = utils.clamp(p.cx + (140 if utils.chance(.5) else -140), 40, game.loc.wpx - 80)
            game.particles.teleport_fx(self.cx, self.cy)
            audio.play('teleport', .6)
            game.fan('ice', self.cx, self.cy, p.cx, p.cy, 3, 0.4, 200, self.dmg)
        elif a == 'zap_orbs':
            for i in range(2):
                game.projectiles.append(Projectile('zap', 'enemy', self.cx, self.cy - 10 + i * 20,
                                                   sgn * 80, -40 + i * 60, self.dmg, game, homing=True))
        elif a == 'tentacles':
            for dx in (-50, 0, 50):
                game.marker(p.cx + dx, 26, 0.65, self.dmg, C['cyan'])
        elif a == 'bubble_ring':
            game.ring_proj('aether', self.cx, self.cy, 10, 120, self.dmg)
        elif a == 'bolt_triple':
            game.fan('aether', self.cx, self.cy, p.cx, p.cy, 3, 0.25, 220, self.dmg)
        elif a == 'tele_strike':
            bx = self
            def strike():
                if bx.dead: return
                game.particles.teleport_fx(bx.cx, bx.cy)
                bx.x = utils.clamp(p.cx - bx.w / 2 + random.choice((-50, 50)), 40, game.loc.wpx - 80)
                game.particles.teleport_fx(bx.cx, bx.cy)
                audio.play('teleport', .7)
                if abs(p.cx - bx.cx) < 60:
                    p.take_damage(bx.dmg, game, bx.cx)
            game.marker(p.cx, 30, 0.6, 0, C['magenta'], cb=strike)
        elif a == 'ring10':
            game.ring_proj('aether', self.cx, self.cy, 10, 130, self.dmg)
        elif a == 'spiral':
            self.state = 'spiral'; self.spiral_n = 14; self.spiral_t = 0; self.spiral_a = random.random() * 6

    def die(self, game):
        self.dead = True
        game.particles.burst(self.cx, self.cy, self.bcfg['acc'], 30, 160, .8)
        game.particles.ring(self.cx, self.cy, C['gold'], 30, 200, .9)
        game.cam.shake(0.8)
        game.hitstop = max(game.hitstop, 0.12)
        audio.play('roar'); audio.play('victory', .6)
        game.on_boss_killed(self.bid, self)

    def draw(self, surf, ox, oy, game):
        frames = (S['boss'] if self.facing > 0 else S['boss_f'])[self.bid]
        img = frames[int(self.anim_t * 3) % 2]
        x = int(self.cx - ox) - img.get_width() // 2
        y = int(self.y + self.h - oy) - img.get_height() + 2
        surf.blit(utils.glow(24, self.bcfg['acc']), (int(self.cx - ox) - 24, int(self.cy - oy) - 24),
                  special_flags=pygame.BLEND_RGB_ADD)
        if self.flash > 0 or (self.windup > 0 and int(self.windup * 12) % 2 == 0):
            img = utils.white(img)
        surf.blit(img, (x, y))
        if self.windup > 0:
            utils.text(surf, '!', 16, C['warn'], self.cx - ox, y - 16, 'center')

PROJ_GRAV = {'fire': 220, 'bone': 300, 'seed': 260, 'ice': 60}
PROJ_COL = {'arrow': C['gold'], 'bolt': C['cyan'], 'fire': C['ember'], 'ice': C['frost'],
            'zap': (140, 255, 240), 'bone': C['bone'], 'shock': C['ember'],
            'aether': C['magenta'], 'seed': C['venom']}

class Projectile:
    def __init__(self, kind, owner, x, y, vx, vy, dmg, game, homing=False):
        self.kind, self.owner = kind, owner
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = float(vx), float(vy)
        self.dmg = dmg
        self.homing = homing
        self.life = 4.0 if homing else (1.5 if kind == 'shock' else 3.0)
        self.t = 0.0
        self.dead = False
        img = S['proj'][kind]
        self.w, self.h = img.get_size()

    def update(self, dt, game):
        self.t += dt
        if self.t > self.life:
            self.dead = True; return
        p = game.player
        if self.homing:
            dx, dy = p.cx - self.x, p.cy - self.y
            dd = max(1, math.hypot(dx, dy))
            self.vx = utils.lerp(self.vx, dx / dd * 130, min(1, 2.5 * dt))
            self.vy = utils.lerp(self.vy, dy / dd * 130, min(1, 2.5 * dt))
        if self.kind == 'shock':
            self.x += self.vx * dt
            gy = game.loc.surface_y(self.x + self.w / 2)
            self.y = gy - self.h
            if game.loc.tile_at(self.x + (self.w if self.vx > 0 else 0), self.y + 4) == 1:
                self.dead = True
        else:
            self.vy += PROJ_GRAV.get(self.kind, 0) * dt
            self.x += self.vx * dt
            self.y += self.vy * dt
            if game.loc.tile_at(self.x + self.w / 2, self.y + self.h / 2) == 1:
                self.dead = True
        if utils.chance(.5):
            game.particles.trail(self.x + self.w / 2, self.y + self.h / 2, PROJ_COL[self.kind], 1)
        r = pygame.Rect(int(self.x), int(self.y), self.w, self.h)
        if self.owner == 'player':
            for e in game.loc.enemies:
                if not e.dead and r.colliderect(e.rect):
                    game.player.hit_enemy(e, self.dmg, game)
                    self.dead = True
                    break
        else:
            if r.colliderect(p.rect):
                p.take_damage(self.dmg, game, self.x)
                self.dead = True
        if self.dead:
            game.particles.burst(self.x + self.w / 2, self.y + self.h / 2, PROJ_COL[self.kind], 5, 60, .3, 60, 1)

    def draw(self, surf, ox, oy):
        img = S['proj'][self.kind]
        if self.kind in ('arrow', 'bone', 'seed') and (self.vx or self.vy):
            ang = -math.degrees(math.atan2(self.vy, self.vx))
            img = pygame.transform.rotate(img, ang)
        x, y = int(self.x - ox), int(self.y - oy)
        surf.blit(utils.glow(6, PROJ_COL[self.kind]), (x - 4, y - 4), special_flags=pygame.BLEND_RGB_ADD)
        surf.blit(img, (x, y))

class Pickup:
    def __init__(self, kind, x, y, val=1, mat=None):
        self.kind, self.mat, self.val = kind, mat, val
        self.x, self.y = float(x), float(y)
        self.vx = random.uniform(-60, 60)
        self.vy = random.uniform(-160, -80)
        self.t = 0.0
        self.life = 25.0
        self.dead = False
        self.w = self.h = 8

    def update(self, dt, game):
        self.t += dt
        if self.t > self.life:
            self.dead = True; return
        p = game.player
        d = utils.dist(self.x, self.y, p.cx, p.cy)
        if d < 52:
            dx, dy = p.cx - self.x, p.cy - self.y
            dd = max(1, d)
            self.vx = utils.lerp(self.vx, dx / dd * 240, min(1, 8 * dt))
            self.vy = utils.lerp(self.vy, dy / dd * 240, min(1, 8 * dt))
        else:
            self.vy += 600 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        gy = game.loc.surface_y(self.x)
        if self.y + 8 > gy:
            self.y = gy - 8
            if abs(self.vy) > 40: self.vy *= -0.35
            else: self.vy = 0
            self.vx *= 0.7
        if d < 14:
            self.dead = True
            game.on_pickup(self)

    def draw(self, surf, ox, oy):
        if self.life - self.t < 4 and int(self.t * 8) % 2 == 0:
            return
        bob = math.sin(self.t * 5) * 1.5
        if self.kind == 'coin':
            img = S['pick']['coin'][int(self.t * 8) % 4]
        elif self.kind == 'mat':
            img = S['pick']['gem_' + self.mat]
        else:
            img = S['pick'][self.kind]
        surf.blit(img, (int(self.x - ox), int(self.y - oy + bob)))

class NPC(Entity):
    def __init__(self, nid, x, ground_y, name):
        super().__init__(x, ground_y - 20, 10, 20)
        self.nid = nid
        self.name = name

    def update(self, dt, game):
        self.anim_t += dt

    def interact(self, game):
        game.open_dialogue(self)

    def draw(self, surf, ox, oy, game):
        img = S['npc'][self.nid][int(self.anim_t * 1.5) % 2]
        x, y = int(self.x - ox) - 3, int(self.y - oy) - 2
        surf.blit(img, (x, y))
        marker = game.quest.npc_marker(self.nid, game) if game.quest else None
        if marker:
            ch, col = marker
            bounce = math.sin(game.t * 4) * 2
            utils.text(surf, ch, 14, col, self.cx - ox, y - 16 + bounce, 'center')
        if utils.dist(self.cx, self.cy, game.player.cx, game.player.cy) < 60:
            utils.text(surf, self.name, 8, C['dim'], self.cx - ox, y - 8, 'center')