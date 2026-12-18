import math
import pygame
from .settings import (C, VW, VH, CLASSES, DIFFS, LOCS, LOC_ORDER, MATS, BOSS, SHOP,
                       KEY_HELP, INTRO, xp_for, weapon_cost, armor_cost)
from . import utils, audio
from .sprites import S
from .quests import NPCS, SIDE_QUESTS, MAIN_STAGES

ATTR_INFO = [
    ('str', 'Сила', '+2 урона', C['ember']),
    ('vit', 'Живучесть', '+8 здоровья', C['hp']),
    ('agi', 'Ловкость', '+скорость, +крит, −откат рывка', C['venom']),
    ('mag', 'Магия', '+6 эфира, +реген', C['mp']),
]

class UI:
    def __init__(self, game):
        self.g = game
        self.clickables = []
        self.toasts = []
        self.red_vig = utils.make_vignette(C['danger'], 130)
        self.dark_vig = utils.make_vignette((6, 2, 14), 90)

    def begin_frame(self):
        self.clickables = []

    def button(self, x, y, w, h, label, cb, disabled=False, accent=None, size=12):
        r = pygame.Rect(int(x), int(y), int(w), int(h))
        hov = r.collidepoint(self.g.mouse_pos()) and not disabled
        fill = C['panel2'] if not hov else (58, 36, 96)
        border = (accent or C['line']) if not disabled else (60, 48, 88)
        if hov: border = accent or C['cyan']
        pygame.draw.rect(self.g.canvas, fill, r)
        pygame.draw.rect(self.g.canvas, border, r, 1 if not hov else 2)
        col = C['text'] if not disabled else C['dim']
        utils.text(self.g.canvas, utils.ellipsis(label, size, w - 8), size, col,
                   r.centerx, r.y + (h - size) // 2 + 1, 'center')
        if not disabled:
            self.clickables.append((r, cb))
        return r

    def toast(self, msg, color=None):
        self.toasts.append(dict(msg=msg, c=color or C['text'], t=0.0, life=4.2))
        if len(self.toasts) > 5: self.toasts.pop(0)

    def update(self, dt):
        for t in self.toasts: t['t'] += dt
        self.toasts = [t for t in self.toasts if t['t'] < t['life']]

    def draw_toasts(self, surf, y0=26):
        y = y0
        for t in self.toasts:
            k = min(1, t['t'] * 4) * min(1, (t['life'] - t['t']) * 2)
            lines = utils.wrap(t['msg'], 10, 190)
            h = 6 + len(lines) * 11
            w = max(font_w(l, 10) for l in lines) + 14
            x = VW - 8 - w - int((1 - k) * 30)
            box = pygame.Surface((w, h), pygame.SRCALPHA)
            box.fill((*C['panel'], int(220 * k)))
            pygame.draw.rect(box, (*t['c'], int(255 * k)), (0, 0, w, h), 1)
            pygame.draw.rect(box, (*t['c'], int(255 * k)), (0, 0, 3, h))
            surf.blit(box, (x, y))
            for i, l in enumerate(lines):
                utils.text(surf, l, 10, t['c'], x + 8, y + 3 + i * 11)
            y += h + 3

    def scrim(self, surf, a=170):
        s = pygame.Surface((VW, VH), pygame.SRCALPHA)
        s.fill((*C['scrim'], a))
        surf.blit(s, (0, 0))

    def chrome(self, surf, rect, title):
        x, y, w, h = rect
        pygame.draw.rect(surf, C['panel'], rect)
        pygame.draw.rect(surf, C['line'], rect, 2)
        pygame.draw.rect(surf, C['panel2'], (x + 2, y + 2, w - 4, 16))
        for cx, cy in ((x, y), (x + w - 3, y), (x, y + h - 3), (x + w - 3, y + h - 3)):
            pygame.draw.rect(surf, C['cyan'], (cx, cy, 3, 3))
        utils.text(surf, title, 12, C['cyan'], x + 8, y + 4)
        self.button(x + w - 16, y + 3, 12, 12, '×', self.g.close_panel, size=10)

    def draw_hud(self, surf, game):
        p = game.player
        pygame.draw.rect(surf, C['panel'], (4, 4, 130, 34))
        pygame.draw.rect(surf, C['line'], (4, 4, 130, 34), 1)
        face = S['hero'][p.cls]['idle'][0]
        surf.blit(face, (7, 8))
        utils.text(surf, f'Ур. {p.level}', 10, C['gold'], 26, 6)
        utils.bar(surf, 26, 16, 104, 7, p.hp / p.maxhp(), C['hp'])
        utils.text(surf, f'{int(p.hp)}/{p.maxhp()}', 8, C['text'], 78, 16, 'center')
        utils.bar(surf, 26, 25, 104, 5, p.mp / p.maxmp(), C['mp'])
        utils.bar(surf, 26, 32, 104, 3, p.xp / xp_for(p.level), C['xp'])
        if p.points > 0:
            pulse = int(game.t * 3) % 2
            utils.text(surf, f'+{p.points} очк. [C]', 9, C['gold'] if pulse else C['warn'], 140, 8)
        surf.blit(S['pick']['coin'][0], (VW - 92, 18))
        utils.text(surf, str(p.gold), 11, C['gold'], VW - 80, 17)
        surf.blit(S['pick']['potion'], (VW - 44, 15))
        utils.text(surf, f'{p.potions}', 11, C['text'], VW - 33, 17)
        loc = LOCS[p.loc]
        utils.text(surf, f'{loc["name"]} · реком. ур. {loc["rec"]}', 9, C['dim'], VW - 24, 30, 'right')
        q = game.quest
        y = 46
        st = q.current()
        box_w = 150
        if st:
            lines = utils.wrap(st['title'], 10, box_w - 12)
            prog = q.progress(st, q.main_count)
            h = 16 + len(lines) * 11 + (11 if prog else 0)
            self._tracker_box(surf, VW - 8 - box_w, y, box_w, h, 'СЮЖЕТ', C['gold'], lines, prog)
            y += h + 4
        else:
            self._tracker_box(surf, VW - 8 - box_w, y, box_w, 26, 'СЮЖЕТ', C['gold'],
                              ['Песнь возвращена!'], 'Свободная игра')
            y += 30
        for sid in q.tracked:
            s = q.side_state(sid)
            if s['status'] != 'active': continue
            sq = SIDE_QUESTS[sid]
            lines = utils.wrap(sq['name'], 9, box_w - 12)
            prog = q.side_progress(sid)
            h = 4 + len(lines) * 10 + 11
            self._tracker_box(surf, VW - 8 - box_w, y, box_w, h, None, C['cyan'], lines, prog, small=True)
            y += h + 3
        b = game.active_boss
        if b and not b.dead:
            utils.text(surf, b.bcfg['name'], 12, C['danger'], VW // 2, 4, 'center')
            utils.bar(surf, VW // 2 - 110, 16, 220, 8, b.hp / b.maxhp, C['magenta'], border=C['danger'])
            for i in range(b.max_phase):
                col = C['gold'] if i < b.phase else C['panel2']
                pygame.draw.rect(surf, col, (VW // 2 + 114 + i * 6, 17, 4, 6))
        chips = [
            ('J', 'Удар', 0, None),
            ('K', f'{p.cfg["cost"]}', p.skill_cd / p.cfg['skill_cd'], C['mp']),
            ('⇧', 'Рывок', p.dash_cd / 1.15, C['cyan']),
            ('Q', f'×{p.potions}', p.potion_cd, C['ok']),
        ]
        x = 6
        for key, label, frac, col in chips:
            w = 40
            pygame.draw.rect(surf, C['panel'], (x, VH - 22, w, 16))
            pygame.draw.rect(surf, C['line'], (x, VH - 22, w, 16), 1)
            if frac > 0:
                fh = int(14 * min(1, frac))
                pygame.draw.rect(surf, (20, 12, 36), (x + 1, VH - 21 + (14 - fh), w - 2, fh))
            utils.text(surf, key, 9, col or C['text'], x + 3, VH - 20)
            utils.text(surf, label, 8, C['dim'], x + 16, VH - 19)
            x += w + 3
        it = game.interact_target
        if it is not None:
            label = it.label(game) if hasattr(it, 'label') else f'Поговорить: {it.name}'
            txt = f'E — {label}'
            w = font_w(txt, 10) + 16
            pygame.draw.rect(surf, C['panel'], (VW // 2 - w // 2, VH - 40, w, 15))
            pygame.draw.rect(surf, C['cyan'], (VW // 2 - w // 2, VH - 40, w, 15), 1)
            utils.text(surf, txt, 10, C['text'], VW // 2, VH - 38, 'center')
        tx = q.target_x(game)
        if tx is not None:
            sx = tx - game.camx
            if sx < 0 or sx > VW:
                px_ = 8 if sx < 0 else VW - 8
                py_ = utils.clamp(p.cy - game.camy, 50, VH - 60)
                d = int(abs(tx - p.cx) / 16)
                tri = [(px_, py_), (px_ + (6 if sx < 0 else -6), py_ - 5), (px_ + (6 if sx < 0 else -6), py_ + 5)]
                pygame.draw.polygon(surf, C['gold'], tri)
                utils.text(surf, f'{d}м', 8, C['gold'], px_ + (12 if sx < 0 else -12), py_ - 4,
                           'left' if sx < 0 else 'right')
        surf.blit(self.dark_vig, (0, 0))
        if game.hurt_flash > 0:
            self.red_vig.set_alpha(int(255 * min(1, game.hurt_flash * 3)))
            surf.blit(self.red_vig, (0, 0))
        elif p.hp < p.maxhp() * 0.25:
            self.red_vig.set_alpha(int(60 + 40 * math.sin(game.t * 5)))
            surf.blit(self.red_vig, (0, 0))

    def _tracker_box(self, surf, x, y, w, h, header, col, lines, prog, small=False):
        box = pygame.Surface((w, h), pygame.SRCALPHA)
        box.fill((*C['panel'], 200))
        pygame.draw.rect(box, (*col, 200), (0, 0, w, h), 1)
        pygame.draw.rect(box, (*col, 255), (0, 0, 2, h))
        surf.blit(box, (x, y))
        yy = y + 2
        if header:
            utils.text(surf, header, 8, col, x + 6, yy); yy += 10
        size = 9 if small else 10
        for l in lines:
            utils.text(surf, l, size, C['text'], x + 6, yy); yy += size + 1
        if prog:
            utils.text(surf, prog, size, col, x + 6, yy)

    def draw_dialogue(self, surf, game):
        d = game.dlg
        npc = d['npc']
        self.scrim(surf, 60)
        rect = (10, VH - 98, VW - 20, 90)
        pygame.draw.rect(surf, C['panel'], rect)
        pygame.draw.rect(surf, C['line'], rect, 2)
        pygame.draw.rect(surf, C['cyan'], (10, VH - 98, VW - 20, 2))
        face = pygame.transform.scale(S['face'][npc.nid], (48, 48))
        surf.blit(face, (18, VH - 90))
        utils.text(surf, npc.name, 12, C['gold'], 74, VH - 92)
        shown = d['text'][:int(d['shown'])]
        for i, l in enumerate(utils.wrap(shown, 10, 250)[:5]):
            utils.text(surf, l, 10, C['text'], 74, VH - 78 + i * 11)
        self.clickables.append((pygame.Rect(rect), game.dlg_advance))
        ox = 336
        for i, (label, action) in enumerate(d['options']):
            y = VH - 92 + i * 12
            sel = i == d['sel']
            if sel:
                pygame.draw.rect(surf, C['panel2'], (ox - 4, y - 1, 138, 12))
                pygame.draw.rect(surf, C['cyan'], (ox - 4, y - 1, 138, 12), 1)
            utils.text(surf, utils.ellipsis(('▸ ' if sel else '') + label, 9, 132), 9,
                       C['cyan'] if sel else C['dim'], ox, y)
            self.clickables.append((pygame.Rect(ox - 4, y - 1, 138, 12),
                                    lambda i=i: game.dlg_choose(i)))
        utils.text(surf, 'E — далее · ↑↓ — выбор · Esc — уйти', 8, C['dim'], VW - 16, VH - 18, 'right')

    def draw_shop(self, surf, game):
        self.scrim(surf)
        n = NPCS[game.shop_npc]
        rect = (90, 30, 300, 210)
        self.chrome(surf, rect, f'{n["name"]} — {"кузница" if n.get("smith") and not n.get("shop") else "лавка"}')
        p = game.player
        y = 54
        surf.blit(S['pick']['coin'][0], (100, y))
        utils.text(surf, f'{p.gold} золота', 11, C['gold'], 112, y - 1)
        y += 18
        if n.get('shop'):
            for item, name, icon in (('potion', 'Зелье лечения (45% HP)', 'potion'),
                                     ('elixir', 'Эликсир эфира (полный откат)', 'elixir')):
                price = SHOP[item]
                surf.blit(S['pick'][icon], (100, y))
                utils.text(surf, name, 10, C['text'], 114, y)
                self.button(316, y - 2, 64, 14, f'{price} з.', lambda it=item: game.buy(it),
                            disabled=p.gold < price, size=10)
                y += 20
        if n.get('smith'):
            for kind, label, cost_fn, cur in (('weapon', 'Оружие', weapon_cost, p.weapon),
                                              ('armor', 'Броня', armor_cost, p.armor)):
                maxed = cur >= 5
                cost = cost_fn(cur + 1) if not maxed else 0
                bonus = '+4 урона' if kind == 'weapon' else '+15 здоровья'
                utils.text(surf, f'{label} ур. {cur}/5 → {bonus}', 10, C['text'], 100, y)
                self.button(316, y - 2, 64, 14, 'МАКС' if maxed else f'{cost} з.',
                            lambda k=kind: game.upgrade(k),
                            disabled=maxed or p.gold < cost, accent=C['ember'], size=10)
                y += 20
        sell = sum(MATS[m]['sell'] * c for m, c in p.materials.items() if MATS[m]['sell'] > 0)
        self.button(100, y + 4, 280, 16, f'Продать все материалы (+{sell} з.)', game.sell_mats,
                    disabled=sell <= 0, accent=C['gold'], size=10)
        utils.text(surf, 'Esc — закрыть', 9, C['dim'], 240, 226, 'center')

    def draw_pause(self, surf, game):
        self.scrim(surf)
        rect = (150, 44, 180, 182)
        self.chrome(surf, rect, 'ПАУЗА')
        p = game.player
        utils.text(surf, f'{CLASSES[p.cls]["hero"]}', 9, C['dim'], 240, 66, 'center')
        utils.text(surf, f'Ур. {p.level} · {LOCS[p.loc]["name"]}', 9, C['dim'], 240, 78, 'center')
        utils.text(surf, f'В пути: {utils.fmt_time(game.playtime)}', 9, C['cyan'], 240, 90, 'center')
        items = [
            ('Продолжить', game.close_panel),
            ('Управление', lambda: game.open_controls('pause')),
            (f'Звук: {"ВКЛ" if not audio.is_muted() else "ВЫКЛ"}', game.toggle_mute),
            ('Сохранить игру', lambda: game.save_now(True)),
            ('В главное меню', game.to_menu),
        ]
        y = 106
        for label, cb in items:
            self.button(162, y, 156, 18, label, cb, size=11)
            y += 23

    def draw_char(self, surf, game):
        self.scrim(surf)
        rect = (80, 22, 320, 226)
        self.chrome(surf, rect, 'ГЕРОЙ  [C]')
        p = game.player
        img = pygame.transform.scale(S['hero'][p.cls]['idle'][int(game.t * 2) % 2], (48, 66))
        surf.blit(img, (94, 46))
        utils.text(surf, CLASSES[p.cls]['hero'], 11, C['gold'], 152, 44)
        utils.text(surf, f'Уровень {p.level}', 11, C['text'], 152, 58)
        utils.bar(surf, 152, 72, 150, 6, p.xp / xp_for(p.level), C['xp'])
        utils.text(surf, f'{p.xp}/{xp_for(p.level)} опыта', 8, C['dim'], 152, 80)
        pts_col = C['gold'] if p.points > 0 else C['dim']
        utils.text(surf, f'Свободных очков: {p.points}', 11, pts_col, 152, 92)
        y = 112
        for i, (key, name, eff, col) in enumerate(ATTR_INFO):
            utils.text(surf, f'{i+1}. {name}', 11, col, 94, y)
            utils.text(surf, str(p.attrs[key]), 12, C['text'], 190, y)
            utils.text(surf, eff, 8, C['dim'], 210, y + 2)
            self.button(366, y - 2, 22, 14, '+', lambda k=key: game.alloc(k),
                        disabled=p.points <= 0, accent=col, size=12)
            y += 19
        utils.text(surf, f'Урон {p.dmg()} · Крит {int(p.crit()*100)}% · Скор. {int(p.speed())}', 9, C['text'], 94, y + 2)
        utils.text(surf, f'HP {p.maxhp()} · Эфир {p.maxmp()} · Оружие {p.weapon}/5 · Броня {p.armor}/5', 9, C['text'], 94, y + 13)
        utils.text(surf, f'Умение [K]: {p.cfg["ability"]}', 10, C['cyan'], 94, y + 26)
        for i, l in enumerate(utils.wrap(p.cfg['adesc'], 9, 290)):
            utils.text(surf, l, 9, C['dim'], 94, y + 38 + i * 10)
        self.button(300, 226, 92, 14, 'Сброс (100 з.)', game.reset_attrs,
                    disabled=p.gold < 100 or sum(p.attrs.values()) == 0, size=9)

    def draw_inv(self, surf, game):
        self.scrim(surf)
        rect = (80, 22, 320, 226)
        self.chrome(surf, rect, 'ИНВЕНТАРЬ  [I]')
        p = game.player
        y = 46
        utils.text(surf, 'Расходники', 11, C['cyan'], 94, y); y += 15
        surf.blit(S['pick']['potion'], (94, y))
        utils.text(surf, f'Зелье лечения ×{p.potions}', 10, C['text'], 108, y)
        self.button(300, y - 2, 88, 14, 'Выпить [Q]', lambda: game.player.use_potion(game),
                    disabled=p.potions <= 0, size=9)
        y += 18
        surf.blit(S['pick']['elixir'], (94, y))
        utils.text(surf, f'Эликсир эфира ×{p.elixirs}', 10, C['text'], 108, y)
        self.button(300, y - 2, 88, 14, 'Выпить', lambda: game.player.use_elixir(game),
                    disabled=p.elixirs <= 0, accent=C['cyan'], size=9)
        y += 22
        utils.text(surf, 'Материалы', 11, C['cyan'], 94, y); y += 15
        mats = [(m, c) for m, c in p.materials.items() if MATS[m]['sell'] > 0 and c > 0]
        if not mats:
            utils.text(surf, 'Пока пусто — материалы падают из тварей.', 9, C['dim'], 94, y)
        for i, (m, c) in enumerate(mats):
            xx = 94 + (i % 2) * 150
            yy = y + (i // 2) * 15
            surf.blit(S['pick']['gem_' + m], (xx, yy))
            utils.text(surf, f'{MATS[m]["name"]} ×{c}', 9, C['text'], xx + 12, yy)
        y += ((len(mats) + 1) // 2) * 15 + 6
        quest_items = [(m, c) for m, c in p.materials.items() if MATS[m]['sell'] == 0 and c > 0]
        if quest_items:
            utils.text(surf, 'Сюжетные предметы', 11, C['gold'], 94, y); y += 15
            for m, c in quest_items:
                surf.blit(S['pick']['gem_' + m], (94, y))
                utils.text(surf, f'{MATS[m]["name"]}', 10, C['gold'], 108, y)
                y += 15
        sell = sum(MATS[m]['sell'] * c for m, c in p.materials.items() if MATS[m]['sell'] > 0)
        self.button(94, 222, 200, 16, f'Продать материалы (+{sell} з.)', game.sell_mats,
                    disabled=sell <= 0, accent=C['gold'], size=10)
        surf.blit(S['pick']['coin'][0], (330, 224))
        utils.text(surf, str(p.gold), 11, C['gold'], 342, 223)

    def draw_quests(self, surf, game):
        self.scrim(surf)
        rect = (60, 18, 360, 234)
        self.chrome(surf, rect, 'ЖУРНАЛ  [L]')
        q = game.quest
        rows = []
        st = q.current()
        if st:
            rows.append(('main', st['title'], C['gold']))
        else:
            rows.append(('done', 'Сюжет завершён ✓', C['ok']))
        for sid, s in q.sides.items():
            if s['status'] == 'active':
                sq = SIDE_QUESTS[sid]
                ready = s['count'] >= sq['count']
                rows.append((sid, ('✓ ' if ready else '') + sq['name'], C['ok'] if ready else C['cyan']))
        if game.quest_sel is None or game.quest_sel not in [r[0] for r in rows]:
            game.quest_sel = rows[0][0] if rows else None
        y = 42
        for rid, label, col in rows[:12]:
            sel = rid == game.quest_sel
            if sel:
                pygame.draw.rect(surf, C['panel2'], (68, y - 1, 150, 13))
                pygame.draw.rect(surf, col, (68, y - 1, 150, 13), 1)
            utils.text(surf, utils.ellipsis(label, 9, 144), 9, col if sel else C['text'], 72, y)
            self.clickables.append((pygame.Rect(68, y - 1, 150, 13), lambda r=rid: game.set_quest_sel(r)))
            y += 15
        dx = 228
        pygame.draw.rect(surf, C['panel2'], (dx - 4, 40, 186, 176))
        pygame.draw.rect(surf, C['line'], (dx - 4, 40, 186, 176), 1)
        sel = game.quest_sel
        if sel == 'main' and st:
            utils.text(surf, 'ОСНОВНОЙ СЮЖЕТ', 8, C['gold'], dx, 46)
            for i, l in enumerate(utils.wrap(st['title'], 11, 176)):
                utils.text(surf, l, 11, C['text'], dx, 58 + i * 12)
            yy = 58 + len(utils.wrap(st['title'], 11, 176)) * 12 + 4
            for i, l in enumerate(utils.wrap(st['desc'], 9, 176)):
                utils.text(surf, l, 9, C['dim'], dx, yy + i * 10)
            yy += len(utils.wrap(st['desc'], 9, 176)) * 10 + 6
            utils.text(surf, q.progress(st, q.main_count), 11, C['cyan'], dx, yy)
            utils.text(surf, f'Локация: {LOCS[st["loc"]]["name"]}', 8, C['dim'], dx, yy + 14)
            if st['xp']:
                utils.text(surf, f'Награда: {st["xp"]} опыта, {st["gold"]} з.', 8, C['gold'], dx, yy + 26)
        elif sel == 'done':
            utils.text(surf, 'Эльдра исцелена.', 10, C['ok'], dx, 46)
            utils.text(surf, 'Мир открыт для охоты и поручений.', 9, C['dim'], dx, 60)
        elif sel in SIDE_QUESTS:
            sq = SIDE_QUESTS[sel]
            s = q.side_state(sel)
            utils.text(surf, 'ПОРУЧЕНИЕ' + (' (повтор.)' if sq['repeat'] else ''), 8, C['cyan'], dx, 46)
            for i, l in enumerate(utils.wrap(sq['name'], 11, 176)):
                utils.text(surf, l, 11, C['text'], dx, 58 + i * 12)
            yy = 58 + len(utils.wrap(sq['name'], 11, 176)) * 12 + 4
            for i, l in enumerate(utils.wrap(sq['desc'], 9, 176)):
                utils.text(surf, l, 9, C['dim'], dx, yy + i * 10)
            yy += len(utils.wrap(sq['desc'], 9, 176)) * 10 + 6
            utils.text(surf, q.side_progress(sel), 11, C['cyan'], dx, yy)
            xp, gold = q.rewards(sel, game)
            utils.text(surf, f'Награда: {xp} опыта, {gold} з.', 8, C['gold'], dx, yy + 14)
            utils.text(surf, f'Выдаёт: {NPCS[sq["giver"]]["name"]}', 8, C['dim'], dx, yy + 26)
            tracked = sel in q.tracked
            self.button(dx, 186, 86, 14, 'Снять с учёта' if tracked else 'Отслеживать',
                        lambda: q.toggle_track(sel, game), size=9)
            self.button(dx + 92, 186, 86, 14, 'Отказаться', lambda: game.abandon_side(sel),
                        accent=C['danger'], size=9)
        utils.text(surf, f'Выполнено поручений: {q.done_count}', 9, C['dim'], 70, 236)

    def draw_teleport(self, surf, game):
        self.scrim(surf)
        rect = (56, 18, 368, 234)
        self.chrome(surf, rect, 'КРИСТАЛЛ ТЕЛЕПОРТА  [T]')
        utils.text(surf, 'Перемещение в открытые локации. В бою с боссом — недоступно.', 9, C['dim'], 66, 40)
        for i, lid in enumerate(LOC_ORDER):
            loc = LOCS[lid]
            x = 66 + (i % 4) * 90
            y = 56 + (i // 4) * 92
            visited = lid in game.visited
            cur = lid == game.player.loc
            pygame.draw.rect(surf, C['panel2'], (x, y, 84, 84))
            border = C['cyan'] if cur else (C['line'] if visited else (60, 48, 88))
            pygame.draw.rect(surf, border, (x, y, 84, 84), 1)
            from .settings import BIOMES
            b = BIOMES[loc['biome']]
            prev = utils.gradient(76, 30, b['sky'])
            pygame.draw.rect(prev, b['ground']['top'], (0, 24, 76, 6))
            pygame.draw.rect(prev, b['ground']['fill'], (0, 27, 76, 3))
            surf.blit(prev, (x + 4, y + 4))
            if visited:
                for j, l in enumerate(utils.wrap(loc['name'], 8, 78)[:2]):
                    utils.text(surf, l, 8, C['text'], x + 4, y + 38 + j * 9)
                utils.text(surf, f'ур. {loc["rec"]}', 8, C['dim'], x + 4, y + 56)
                label = 'Здесь' if cur else f'[{i+1}] Путь'
                self.button(x + 4, y + 66, 76, 14, label, lambda l=lid: game.teleport_to(l),
                            disabled=cur or game.active_boss is not None, accent=C['cyan'], size=9)
            else:
                pygame.draw.rect(surf, (*C['scrim'], 200), (x + 1, y + 1, 82, 82))
                utils.text(surf, '? ? ?', 12, C['dim'], x + 42, y + 30, 'center')
                utils.text(surf, 'Не открыто', 8, C['dim'], x + 42, y + 50, 'center')

    def draw_controls(self, surf, game):
        self.scrim(surf, 200)
        rect = (50, 14, 380, 242)
        self.chrome(surf, rect, 'УПРАВЛЕНИЕ')
        y = 38
        for keys, action in KEY_HELP:
            utils.text(surf, keys, 10, C['cyan'], 62, y)
            utils.text(surf, action, 10, C['text'], 210, y)
            y += 12
        self.button(190, 236, 100, 15, 'Назад (Esc)', game.close_controls, size=10)

    def draw_death(self, surf, game):
        self.scrim(surf, 200)
        utils.text(surf, 'ВЫ ПАЛИ', 32, C['danger'], VW // 2, 70, 'center')
        utils.text(surf, f'Грань забрала {game.death_loss} золота…', 12, C['dim'], VW // 2, 112, 'center')
        utils.text(surf, 'Но песня ещё не допета.', 11, C['text'], VW // 2, 130, 'center')
        self.button(VW // 2 - 80, 158, 160, 20, 'Возродиться у кристалла (Enter)', game.respawn, accent=C['ok'], size=10)
        self.button(VW // 2 - 80, 184, 160, 18, 'В главное меню', game.to_menu, size=10)

    def draw_victory(self, surf, game):
        game.particles.ambient('mote', 0, 0, 0.016)
        surf.blit(game.menu_bg[0], (0, 0))
        for layer, f in ((game.menu_bg[1], .1), (game.menu_bg[2], .25)):
            off = int(game.t * 8 * f) % 960
            surf.blit(layer, (-off, 0)); surf.blit(layer, (960 - off, 0))
        self.scrim(surf, 120)
        glow = utils.glow(60, C['cyan'])
        surf.blit(glow, (VW // 2 - 60, 20), special_flags=pygame.BLEND_RGB_ADD)
        utils.text(surf, 'ПЕСНЬ ВОЗВРАЩЕНА', 26, C['cyan'], VW // 2, 34, 'center')
        utils.text(surf, 'Эфир спет вновь. Эльдра исцелена — благодаря тебе.', 11, C['text'], VW // 2, 66, 'center')
        s = game.stats
        rows = [
            ('Время в пути', utils.fmt_time(game.playtime)),
            ('Уровень героя', str(game.player.level)),
            ('Тварей упокоено', str(s['kills'])),
            ('Боссов повержено', str(s['bosses'])),
            ('Поручений выполнено', str(s['quests'])),
            ('Падений', str(s['deaths'])),
        ]
        y = 92
        for k, v in rows:
            utils.text(surf, k, 11, C['dim'], VW // 2 - 100, y)
            utils.text(surf, v, 11, C['gold'], VW // 2 + 100, y, 'right')
            y += 15
        self.button(VW // 2 - 130, 196, 125, 20, 'Свободная игра', game.free_play, accent=C['cyan'], size=10)
        self.button(VW // 2 + 5, 196, 125, 20, 'В главное меню', game.to_menu, size=10)
        game.particles.update(0.016)
        game.particles.draw(surf, 0, 0)

    def draw_menu_bg(self, surf, game):
        sky, far, mid, near = game.menu_bg
        surf.blit(sky, (0, 0))
        t = game.t
        aur = pygame.Surface((VW, 90), pygame.SRCALPHA)
        for i, col in enumerate((C['cyan'], C['magenta'])):
            pts = [(x, 26 + i * 16 + math.sin(x * .02 + t * (.5 + i * .3)) * 12) for x in range(0, VW, 16)]
            pygame.draw.lines(aur, (*col, 50), False, pts, 3)
        surf.blit(aur, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        for layer, f in ((far, .06), (mid, .12), (near, .2)):
            off = int(t * 10 * f) % 960
            surf.blit(layer, (-off, 0)); surf.blit(layer, (960 - off, 0))
        tiles = S['tiles']['meadow']
        for x in range(0, VW, 16):
            surf.blit(tiles['top'], (x, VH - 32))
            surf.blit(tiles['fill'], (x, VH - 16))
        for i, cls in enumerate(('knight', 'ranger', 'mage')):
            xx = (t * 55 + i * 60) % (VW + 60) - 30
            img = S['hero'][cls]['run'][int(t * 10 + i) % 4]
            surf.blit(img, (int(xx), VH - 54))
        game.particles.ambient('mote', 0, 0, 0.016)
        game.particles.update(0.016)
        game.particles.draw(surf, 0, 0)

    def draw_menu(self, surf, game):
        self.draw_menu_bg(surf, game)
        surf.blit(utils.glow(70, C['magenta']), (VW // 2 - 70, -16), special_flags=pygame.BLEND_RGB_ADD)
        utils.text(surf, 'ОСКОЛКИ ЭФИРА', 34, C['magenta'], VW // 2 + 2, 36, 'center')
        utils.text(surf, 'ОСКОЛКИ ЭФИРА', 34, C['cyan'], VW // 2, 34, 'center')
        utils.text(surf, 'пиксельная сага о расколотом мире · вид сбоку', 11, C['dim'], VW // 2, 68, 'center')
        items = game.menu_items()
        y = 96
        for i, (label, cb, enabled) in enumerate(items):
            sel = i == game.menu_idx
            r = self.button(VW // 2 - 90, y, 180, 22, label, cb, disabled=not enabled,
                            accent=C['cyan'] if sel else None, size=13)
            if sel and enabled:
                pygame.draw.rect(surf, C['cyan'], r, 2)
                utils.text(surf, '▸', 13, C['cyan'], r.x - 12, r.y + 4)
            y += 28
        if game.has_save:
            utils.text(surf, game.save_info, 9, C['dim'], VW // 2, y + 2, 'center')
        utils.text(surf, 'v1.0 · pygame · весь арт и звук синтезируются кодом', 8, C['dim'], VW // 2, VH - 12, 'center')

    def draw_select(self, surf, game):
        self.draw_menu_bg(surf, game)
        self.scrim(surf, 140)
        utils.text(surf, 'ВЫБЕРИТЕ ГЕРОЯ', 20, C['cyan'], VW // 2, 10, 'center')
        order = ['knight', 'ranger', 'mage']
        for i, cls in enumerate(order):
            cfg = CLASSES[cls]
            x = 34 + i * 140
            y = 34
            sel = i == game.select_idx
            pygame.draw.rect(surf, C['panel'], (x, y, 132, 148))
            pygame.draw.rect(surf, C['cyan'] if sel else C['line'], (x, y, 132, 148), 2 if sel else 1)
            self.clickables.append((pygame.Rect(x, y, 132, 148), lambda i=i: game.set_select(i)))
            img = pygame.transform.scale(S['hero'][cls]['run'][int(game.t * 8) % 4], (32, 44))
            surf.blit(img, (x + 50, y + 6))
            utils.text(surf, cfg['name'], 13, C['gold'] if sel else C['text'], x + 66, y + 52, 'center')
            stats = [('Урон', cfg['dmg'] / 16, C['ember']), ('Здоровье', cfg['hp'] / 120, C['hp']),
                     ('Скорость', cfg['spd'] / 140, C['venom']), ('Эфир', cfg['mp'] / 90, C['mp'])]
            yy = y + 68
            for name, frac, col in stats:
                utils.text(surf, name, 8, C['dim'], x + 6, yy)
                utils.bar(surf, x + 52, yy + 1, 72, 5, frac, col)
                yy += 10
            for j, l in enumerate(utils.wrap(cfg['desc'], 8, 122)[:3]):
                utils.text(surf, l, 8, C['dim'], x + 6, yy + 2 + j * 9)
            utils.text(surf, f'✦ {cfg["ability"]}', 8, C['cyan'], x + 6, y + 138)
        utils.text(surf, 'Сложность (влияет на урон врагов и скорость опыта):', 10, C['text'], VW // 2, 190, 'center')
        diffs = ['easy', 'normal', 'hard']
        for i, d in enumerate(diffs):
            x = VW // 2 - 150 + i * 102
            sel = i == game.diff_idx
            self.button(x, 204, 96, 18, DIFFS[d]['name'], lambda i=i: game.set_diff(i),
                        accent=C['gold'] if sel else None, size=11)
            if sel:
                utils.text(surf, DIFFS[d]['desc'], 8, C['gold'], x + 48, 224, 'center')
        self.button(VW // 2 - 90, 238, 180, 22, 'НАЧАТЬ ПУТЕШЕСТВИЕ ⏎', game.start_new, accent=C['ok'], size=12)
        self.button(8, 244, 60, 16, '← Назад', game.back_to_menu, size=9)
        if game.has_save:
            utils.text(surf, 'Внимание: новое путешествие перезапишет сохранение', 8, C['warn'], VW - 8, 246, 'right')
        if game.confirm_new:
            self.scrim(surf, 160)
            rect = (120, 96, 240, 80)
            self.chrome(surf, rect, 'Перезаписать сохранение?')
            utils.text(surf, 'Старый путь будет утерян навсегда.', 10, C['dim'], 240, 122, 'center')
            self.button(132, 146, 100, 18, 'Да, заново', game.confirm_yes, accent=C['danger'], size=10)
            self.button(248, 146, 100, 18, 'Отмена', game.confirm_no, size=10)

    def draw_intro(self, surf, game):
        surf.blit(game.menu_bg[0], (0, 0))
        game.particles.ambient('mote', 0, 0, 0.016)
        game.particles.update(0.016)
        game.particles.draw(surf, 0, 0)
        self.scrim(surf, 100)
        page = INTRO[game.intro_page]
        lines = utils.wrap(page, 14, 380)
        y = 90
        for l in lines:
            utils.text(surf, l, 14, C['text'], VW // 2, y, 'center')
            y += 18
        utils.text(surf, f'{game.intro_page + 1} / {len(INTRO)}', 10, C['dim'], VW // 2, 170, 'center')
        last = game.intro_page >= len(INTRO) - 1
        self.button(VW // 2 - 80, 196, 160, 22, 'В ПУТЬ! ⏎' if last else 'Далее (E) ⏎', game.intro_next,
                    accent=C['cyan'], size=12)
        self.button(VW // 2 - 40, 226, 80, 14, 'Пропустить', game.intro_skip, size=9)

    def draw_mute(self, surf, game):
        x, y = VW - 18, 4
        r = pygame.Rect(x, y, 14, 12)
        hov = r.collidepoint(game.mouse_pos())
        pygame.draw.rect(surf, C['panel'], r)
        pygame.draw.rect(surf, C['cyan'] if hov else C['line'], r, 1)
        col = C['text'] if audio.available() else C['dim']
        pygame.draw.rect(surf, col, (x + 2, y + 4, 3, 4))
        pygame.draw.polygon(surf, col, [(x + 5, y + 4), (x + 8, y + 1), (x + 8, y + 11), (x + 5, y + 8)])
        if not audio.available() or audio.is_muted():
            pygame.draw.line(surf, C['danger'], (x + 9, y + 3), (x + 12, y + 9), 1)
            pygame.draw.line(surf, C['danger'], (x + 12, y + 3), (x + 9, y + 9), 1)
        else:
            pygame.draw.arc(surf, C['cyan'], (x + 7, y + 2, 6, 8), -0.9, 0.9, 1)
        self.clickables.append((r, game.toggle_mute))

def font_w(s, size):
    return utils.font(size).size(str(s))[0]