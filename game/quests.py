from .settings import LOCS, MATS, BOSS, C

NPCS = {
    'miron': dict(name='Староста Мирон', loc='meadow', x=70,
                  greet=['Эльдра помнит тебя, дитя Грани. Луга ещё держатся — но лес уже шепчет о тьме.',
                         'Каждый осколок Эфира — нота нашей песни. Собери их все.'],
                  lore='Говорят, первый Рыцарь Зари выковал клинок из упавшей звезды. Ты носишь его тень.'),
    'rada': dict(name='Кузнец Радим', loc='meadow', x=110, smith=True,
                  greet=['Молот горяч, сталь поёт. Принеси золото — верну тебе клинок острее.'],
                  lore='Хорошая броня — это не толщина. Это уверенность.'),
    'lada': dict(name='Травница Лада', loc='meadow', x=200, shop=True,
                  greet=['Зелья свежые, травы лунные. Заходи, герой, пока луга зелёные.'],
                  lore='Луговая трава растёт только там, где Эфир ещё дышит. Собирай — пригодится.'),
    'veles': dict(name='Друид Велес', loc='forest', x=80,
                  greet=['Корни слышат твои шаги, Грань. Лес болен: железы зверей полны яда раскола.'],
                  lore='Обелиск леса спит. Разбуди его — и катакомбы откроют свои двери.'),
    'yar': dict(name='Охотник Ярь', loc='forest', x=190,
                  greet=['Волки здесь стали злее стали. Покажешь им, кто настоящий хищник?'],
                  lore='Элитные звери носят метку раскола — золотую искру. Их шкуры дороже.'),
    'nima': dict(name='Хранительница Нима', loc='catacombs', x=90,
                  greet=['Тише. Кости здесь помнят имена. Руны на них — слёзы старого мира.'],
                  lore='Ключ Хранителя лежит в дальнем сундуке. Без него Тиран не выпустит нас.'),
    'grib': dict(name='Костоправ Гриб', loc='catacombs', x=200,
                  greet=['Хи-хи! Живой гость! Гриб починит твои кости, если твари их сломают.'],
                  lore='Скелеты бросаются костями. Уклоняйся рывком — Shift, запомни!'),
    'gorn': dict(name='Кузнец Горн', loc='wastes', x=80, smith=True,
                  greet=['Горн пылает даже в пепле. Мой молот — последний голос огня, что не сошёл с ума.'],
                  lore='Тотемы кормят Колосса. Сломай их — и он ослабнет... разозлится, но ослабнет.'),
    'asha': dict(name='Шаманка Аша', loc='wastes', x=200,
                  greet=['Пепел говорит со мной. Он говорит: «угольки ярости ещё горячи». Принеси мне их.'],
                  lore='Бесы держат дистанцию и плюются огнём. Двойной прыжок и рывок — твои крылья.'),
    'bran': dict(name='Смотритель Бран', loc='peaks', x=90,
                  greet=['Маяки погасли, и пики ослепли. Зажги их — но берегись Матриарх льда.'],
                  lore='Големы медлительны, но их удар рождает волну по земле. Перепрыгивай.'),
    'snezha': dict(name='Следопыт Снежа', loc='peaks', x=200,
                  greet=['Снег скрывает следы призраков. Я вижу их по свечению — и ты теперь увидишь.'],
                  lore='Передай посылку Мире в руины — телепорт носит тебя быстрее ветра.'),
    'coral': dict(name='Ныряльщик Корал', loc='ruins', x=80,
                  greet=['Глубины затопили город, но не память. Печати глубин держат Стража во сне.'],
                  lore='Жемчужины глубин растут в утопленниках. Печально? Да. Полезно? Тоже да.'),
    'mira': dict(name='Торговка Мира', loc='ruins', x=200, shop=True,
                  greet=['Товар сухой, цены честные, эликсиры — чудо. Торгуем, герой?'],
                  lore='Осколки эфира из стражей цитадели — дороже жемчуга. Продавай с умом.'),
    'eira': dict(name='Хранительница Эйра', loc='citadel', x=100,
                  greet=['Ты дошёл. Песня почти собрана. Архонт ждёт за щитами — он был первым, кто услышал раскол.'],
                  lore='Три щита питают Архонта. Погаси их — и останется лишь он и ты.'),
}

def _sq(id, name, giver, typ, target, count, lvl, xp, gold, desc, repeat=False, extra=None):
    return dict(id=id, name=name, giver=giver, loc=NPCS[giver]['loc'], typ=typ, target=target,
                count=count, lvl=lvl, xp=xp, gold=gold, desc=desc, repeat=repeat, extra=extra or {})

SIDE_QUESTS = {q['id']: q for q in [
    _sq('s_herb1', 'Луковая аптека', 'lada', 'collect', 'herb', 5, 1, 120, 60,
        'Соберите 5 луговых трав на лугах и принесите травнице.', extra={'potion': 1}),
    _sq('s_herb2', 'Большой сбор', 'lada', 'collect', 'herb', 12, 6, 380, 160,
        'Травнице нужен большой запас: 12 трав (луга и лес).', extra={'potion': 2}),
    _sq('s_bounty_meadow', 'Доска: очистка лугов', 'lada', 'kill', 'any', 10, 1, 0, 0,
        'Истребите 10 любых тварей на лугах. Повторяемое: награда растёт с уровнем.', repeat=True),
    _sq('s_blade', 'Проверка клинка', 'rada', 'kill', 'any', 12, 2, 150, 80,
        'Кузнец хочет посмотреть сталь в деле: одолейте 12 тварей на лугах.'),
    _sq('s_letter', 'Письмо друиду', 'miron', 'talk', 'veles', 1, 5, 220, 100,
        'Отнесите письмо старосты друиду Велесу в Тёмный лес (телепорт — клавиша T).'),
    _sq('s_spore', 'Яд раскола', 'veles', 'collect', 'gland', 6, 6, 420, 140,
        'Соберите 6 ядовитых желёз зверей леса.'),
    _sq('s_bats', 'Ночная охота', 'veles', 'kill', ['bat'], 12, 7, 480, 150,
        'Нетопыри разносят споры раскола. Истребите 12 в лесу.'),
    _sq('s_wolf', 'Волчья стая', 'yar', 'kill', ['wolf'], 14, 8, 560, 180,
        'Охотник просит проредить стаю: 14 волков.'),
    _sq('s_elite_wolf', 'Вожак с искрой', 'yar', 'elite', 'wolf', 1, 9, 700, 260,
        'Убейте элитного волка (золотая метка). Элиты встречаются реже обычных.', extra={'potion': 1}),
    _sq('s_deliver_nima', 'Кости для Хранительницы', 'yar', 'talk', 'nima', 1, 12, 900, 320,
        'Доставьте свёрток Яря Ниме в катакомбы. Телепорт уже знает дорогу.'),
    _sq('s_bones', 'Слёзы старого мира', 'nima', 'collect', 'rune', 8, 11, 800, 240,
        'Соберите 8 костяных рун со скелетов.'),
    _sq('s_skeletons', 'Покой для костей', 'nima', 'kill', ['skeleton'], 16, 12, 950, 280,
        'Упокойте 16 скелетов катакомб.'),
    _sq('s_bounty_cata', 'Доска: тихие катакомбы', 'grib', 'kill', 'any', 14, 11, 0, 0,
        'Гриб просит тишины: 14 тварей катакомб. Повторяемое.', repeat=True),
    _sq('s_bat_cata', 'Крылья во тьме', 'grib', 'kill', ['bat'], 10, 11, 700, 200,
        'Нетопыри в катакомбах мешают Грибу спать. 12... ладно, 10 хватит.'),
    _sq('s_ghoul', 'Пепельная охота', 'gorn', 'kill', ['ghoul'], 16, 16, 1400, 380,
        'Упыри куются в пепле. Сломайте 16 — Горн закалит вам сталь.'),
    _sq('s_bounty_wastes', 'Доска: меньше пепла', 'gorn', 'kill', 'any', 16, 16, 0, 0,
        '16 любых тварей пустошей. Повторяемое.', repeat=True),
    _sq('s_ember', 'Угольки ярости', 'asha', 'collect', 'ember', 10, 17, 1500, 400,
        'Шаманке нужны 10 угольков ярости из пепельных тварей.'),
    _sq('s_imp', 'Бесовский огонь', 'asha', 'kill', ['imp'], 12, 17, 1450, 380,
        'Погасите 12 бесов — их огонь не должен кормить Колосса.'),
    _sq('s_wraith', 'Призраки на склонах', 'bran', 'kill', ['wraith'], 16, 21, 2200, 520,
        'Развейте 16 ледяных призраков.'),
    _sq('s_golem', 'Сердца големов', 'bran', 'kill', ['golem'], 6, 22, 2600, 640,
        'Разбейте 6 големов. Награда — эликсир эфира.', extra={'elixir': 1}),
    _sq('s_ice', 'Ледяные сердца', 'snezha', 'collect', 'iceheart', 10, 22, 2300, 540,
        'Соберите 10 ледяных сердец.'),
    _sq('s_bounty_peaks', 'Доска: чистые пики', 'snezha', 'kill', 'any', 18, 21, 0, 0,
        '18 тварей пиков. Повторяемое.', repeat=True),
    _sq('s_deliver_mira', 'Посылка на глубину', 'snezha', 'talk', 'mira', 1, 26, 3200, 800,
        'Доставьте посылку Снежи торговке Мире в Затонувшие руины.'),
    _sq('s_drowned', 'Сон утопленников', 'coral', 'kill', ['drowned'], 16, 26, 3300, 700,
        'Верните 16 утопленникам покой глубин.'),
    _sq('s_pearl', 'Жемчуг памяти', 'coral', 'collect', 'pearl', 10, 27, 3400, 720,
        'Соберите 10 жемчужин глубин.'),
    _sq('s_bounty_ruins', 'Доска: сухие руины', 'mira', 'kill', 'any', 18, 26, 0, 0,
        '18 тварей руин. Повторяемое.', repeat=True),
    _sq('s_eel', 'Угри-предатели', 'mira', 'kill', ['eel'], 12, 27, 3300, 700,
        'Мира просит разогнать 12 электрических угрей — они пугают покупателей.'),
    _sq('s_sentinel', 'Стражи без песни', 'eira', 'kill', ['sentinel'], 14, 31, 5200, 1100,
        'Разбейте 14 стражей цитадели.'),
    _sq('s_shard', 'Осколки песни', 'eira', 'collect', 'shard', 12, 32, 5600, 1200,
        'Соберите 12 осколков эфира из тварей цитадели.', extra={'elixir': 1}),
    _sq('s_bounty_citadel', 'Доска: путь к Архонту', 'eira', 'kill', 'any', 20, 31, 0, 0,
        '20 тварей цитадели. Повторяемое.', repeat=True),
]}

def _ms(id, loc, typ, target, count, title, desc, xp, gold, unlock=None):
    return dict(id=id, loc=loc, typ=typ, target=target, count=count, title=title,
                desc=desc, xp=xp, gold=gold, unlock=unlock)

MAIN_STAGES = [
    _ms('m1', 'meadow', 'talk', 'miron', 1, 'Голос старосты', 'Поговорите со старостой Мироном у кристалла телепорта.', 60, 30),
    _ms('m2', 'meadow', 'kill', ['slime'], 12, 'Слизни на лугах', 'Истребите 12 слизней — раскол превратил их в беду.', 150, 60),
    _ms('m3', 'meadow', 'collect', 'essence', 6, 'Первые сгустки', 'Соберите 6 сгустков эфира (выпадают из слизней).', 180, 70),
    _ms('m4', 'meadow', 'reach', None, 1, 'Разведка востока', 'Дойдите до метки разведки на восточном краю лугов.', 120, 50),
    _ms('m5', 'meadow', 'boss', 'slime_king', 1, 'Слизневый Король', 'Одолейте Слизневого Короля в восточной низине.', 0, 0),
    _ms('m6', 'meadow', 'talk', 'miron', 1, 'Печать на вратах', 'Расскажите Мирону о победе — он снимет печать с врат в лес.', 150, 80, 'forest'),
    _ms('f1', 'forest', 'talk', 'veles', 1, 'Шёпот корней', 'Найдите друида Велеса в Тёмном лесу.', 220, 90),
    _ms('f2', 'forest', 'kill', ['wolf', 'bat'], 20, 'Боль леса', 'Истребите 20 зверей леса.', 420, 140),
    _ms('f3', 'forest', 'collect', 'gland', 8, 'Яд раскола', 'Соберите 8 ядовитых желёз.', 460, 150),
    _ms('f4', 'forest', 'elite', 'wolf', 1, 'Вожак стаи', 'Убейте элитного волка — вожака с золотой искрой.', 500, 200),
    _ms('f5', 'forest', 'boss', 'root_beast', 1, 'Корень-Пожиратель', 'Сразите Корень-Пожиратель в чаще.', 0, 0),
    _ms('f6', 'forest', 'object', 'obelisk', 1, 'Обелиск леса', 'Активируйте обелиск леса (E) и откройте путь в катакомбы.', 600, 220, 'catacombs'),
    _ms('c1', 'catacombs', 'talk', 'nima', 1, 'Имена на костях', 'Поговорите с Хранительницей Нимой.', 400, 160),
    _ms('c2', 'catacombs', 'kill', ['skeleton', 'bat'], 24, 'Тихий марш', 'Упокойте 24 обитателя катакомб.', 700, 240),
    _ms('c3', 'catacombs', 'collect', 'rune', 10, 'Слёзы мира', 'Соберите 10 костяных рун.', 760, 260),
    _ms('c4', 'catacombs', 'object', 'key_chest', 1, 'Ключ Хранителя', 'Откройте Сундук Хранителя в дальнем зале.', 820, 300),
    _ms('c5', 'catacombs', 'boss', 'bone_tyrant', 1, 'Костяной Тиран', 'Одолейте Костяного Тирана.', 0, 0),
    _ms('c6', 'catacombs', 'object', 'obelisk', 1, 'Обелиск костей', 'Активируйте обелиск катакомб — путь в пустоши.', 900, 340, 'wastes'),
    _ms('w1', 'wastes', 'talk', 'gorn', 1, 'Голос горна', 'Найдите кузнеца Горна среди пепла.', 650, 260),
    _ms('w2', 'wastes', 'kill', ['ghoul', 'imp'], 28, 'Пепел к пеплу', 'Истребите 28 тварей пустошей.', 1050, 380),
    _ms('w3', 'wastes', 'collect', 'ember', 12, 'Угольки ярости', 'Соберите 12 угольков ярости.', 1150, 400),
    _ms('w4', 'wastes', 'object', 'totem', 3, 'Три тотема', 'Сломайте 3 пепельных тотема (остерегайтесь засад).', 1250, 460),
    _ms('w5', 'wastes', 'boss', 'ash_colossus', 1, 'Пепельный Колосс', 'Сразите Пепельного Колосса.', 0, 0),
    _ms('w6', 'wastes', 'object', 'obelisk', 1, 'Обелиск огня', 'Активируйте обелиск пустошей — путь к пикам.', 1400, 520, 'peaks'),
    _ms('p1', 'peaks', 'talk', 'bran', 1, 'Слепые пики', 'Поговорите со смотрителем Браном.', 950, 380),
    _ms('p2', 'peaks', 'kill', ['wraith', 'golem'], 30, 'Морозная зачистка', 'Развейте 30 тварей пиков.', 1500, 540),
    _ms('p3', 'peaks', 'collect', 'iceheart', 12, 'Ледяные сердца', 'Соберите 12 ледяных сердец.', 1650, 580),
    _ms('p4', 'peaks', 'object', 'beacon', 3, 'Три маяка', 'Зажгите 3 маяка на склонах.', 1800, 640),
    _ms('p5', 'peaks', 'boss', 'frost_matriarch', 1, 'Ледяная Матриарх', 'Одолейте Ледяную Матриарх.', 0, 0),
    _ms('p6', 'peaks', 'object', 'obelisk', 1, 'Обелиск льда', 'Активируйте обелиск пиков — путь в руины.', 2000, 720, 'ruins'),
    _ms('r1', 'ruins', 'talk', 'coral', 1, 'Память глубин', 'Найдите ныряльщика Корала.', 1300, 520),
    _ms('r2', 'ruins', 'kill', ['drowned', 'eel'], 30, 'Сон глубин', 'Верните покой 30 обитателям руин.', 2000, 700),
    _ms('r3', 'ruins', 'collect', 'pearl', 12, 'Жемчуг памяти', 'Соберите 12 жемчужин глубин.', 2200, 760),
    _ms('r4', 'ruins', 'object', 'seal', 3, 'Три печати', 'Поднимите 3 печати глубин.', 2400, 820),
    _ms('r5', 'ruins', 'boss', 'deep_warden', 1, 'Страж Глубин', 'Сразите Стража Глубин.', 0, 0),
    _ms('r6', 'ruins', 'object', 'obelisk', 1, 'Обелиск воды', 'Активируйте обелиск руин — путь в Цитадель.', 2700, 900, 'citadel'),
    _ms('a1', 'citadel', 'talk', 'eira', 1, 'Последняя Хранительница', 'Поговорите с Эйрой у врат Цитадели.', 1800, 700),
    _ms('a2', 'citadel', 'kill', ['sentinel', 'wisp'], 36, 'Стражи без песни', 'Разбейте 36 стражей цитадели.', 2800, 1000),
    _ms('a3', 'citadel', 'collect', 'shard', 15, 'Осколки песни', 'Соберите 15 осколков эфира.', 3000, 1100),
    _ms('a4', 'citadel', 'object', 'shield', 3, 'Три щита Архонта', 'Погасите 3 эфирных щита.', 3400, 1300),
    _ms('a5', 'citadel', 'boss', 'aether_archon', 1, 'Архонт Эфира', 'Финал: одолейте Архонта Эфира и верните миру песню.', 0, 0),
]

class QuestManager:
    def __init__(self):
        self.main_index = 0
        self.main_count = 0
        self.sides = {}         
        self.tracked = []
        self.done_count = 0

    def current(self):
        if self.main_index < len(MAIN_STAGES):
            return MAIN_STAGES[self.main_index]
        return None

    def _match_kill(self, stage, etype, elite, loc):
        if stage['loc'] != loc: return False
        if stage['typ'] == 'elite':
            return elite and stage['target'] == etype
        if stage['typ'] != 'kill': return False
        t = stage['target']
        return t == 'any' or etype in t

    def on_kill(self, etype, elite, loc, game):
        st = self.current()
        if st and self._match_kill(st, etype, elite, loc):
            self.main_count += 1
            if self.main_count >= st['count']:
                self.advance_main(game)
        for sid, s in self.sides.items():
            if s['status'] != 'active': continue
            q = SIDE_QUESTS[sid]
            if self._match_kill(q, etype, elite, loc):
                s['count'] += 1
                if s['count'] >= q['count']:
                    game.toast(f'Готово: «{q["name"]}» — сдайте: {NPCS[q["giver"]]["name"]}', C['ok'])
                    audio_q = True
        for sid, s in self.sides.items():
            q = SIDE_QUESTS[sid]
            if s['status'] == 'active' and s['count'] == q['count']:
                pass

    def on_pickup(self, mat, game):
        st = self.current()
        if st and st['typ'] == 'collect' and st['target'] == mat:
            self.main_count += 1
            if self.main_count >= st['count']:
                self.advance_main(game)
        for sid, s in self.sides.items():
            if s['status'] != 'active': continue
            q = SIDE_QUESTS[sid]
            if q['typ'] == 'collect' and q['target'] == mat:
                s['count'] += 1
                if s['count'] >= q['count']:
                    game.toast(f'Готово: «{q["name"]}» — сдайте: {NPCS[q["giver"]]["name"]}', C['ok'])

    def on_object(self, kind, loc, game):
        st = self.current()
        if st and st['typ'] == 'object' and st['target'] == kind and st['loc'] == loc:
            self.main_count += 1
            game.toast(f'{st["title"]}: {self.main_count}/{st["count"]}', C['cyan'])
            if self.main_count >= st['count']:
                self.advance_main(game)

    def on_talk(self, npc_id, game):
        st = self.current()
        if st and st['typ'] == 'talk' and st['target'] == npc_id:
            self.advance_main(game)
        for sid, s in self.sides.items():
            q = SIDE_QUESTS[sid]
            if s['status'] == 'active' and q['typ'] == 'talk' and q['target'] == npc_id:
                self.complete_side(sid, game)

    def on_boss(self, bid, game):
        st = self.current()
        if st and st['typ'] == 'boss' and st['target'] == bid:
            self.advance_main(game)

    def on_reach(self, loc, x, game):
        st = self.current()
        if st and st['typ'] == 'reach' and st['loc'] == loc:
            mx = LOCS[loc].get('marker')
            if mx and x >= LOCS[loc]['length'] * 16 * mx:
                self.advance_main(game)

    def advance_main(self, game):
        st = self.current()
        if not st: return
        p = game.player
        if st['xp']: p.add_xp(st['xp'], game)
        if st['gold']:
            g = int(st['gold'] * game.diff['gold'])
            p.gold += g
        if st['unlock']:
            game.flags.add('gate_' + st['unlock'])
            game.toast(f'Врата открыты: {LOCS[st["unlock"]]["name"]}!', C['magenta'])
        self.main_index += 1
        self.main_count = 0
        audio_play_quest()
        game.toast(f'Сюжет пройден: «{st["title"]}»', C['gold'])
        nxt = self.current()
        if nxt:
            game.toast(f'Новая цель: {nxt["title"]}', C['cyan'])
        game.save_dirty = True
        game.autosave_now()

    def side_state(self, sid):
        return self.sides.get(sid, {'status': 'available', 'count': 0})

    def active_count(self):
        return sum(1 for s in self.sides.values() if s['status'] == 'active')

    def offers(self, npc_id, game):
        out = []
        for sid, q in SIDE_QUESTS.items():
            if q['giver'] != npc_id: continue
            s = self.side_state(sid)
            if s['status'] == 'active': continue
            if s['status'] == 'done' and not q['repeat']: continue
            if game.player.level < q['lvl']: continue
            out.append(sid)
        return out

    def ready(self, npc_id, game):
        out = []
        for sid, s in self.sides.items():
            if s['status'] != 'active': continue
            q = SIDE_QUESTS[sid]
            if s['count'] >= q['count'] and q['giver'] == npc_id and q['typ'] != 'talk':
                out.append(sid)
        return out

    def accept(self, sid, game):
        q = SIDE_QUESTS[sid]
        if self.active_count() >= 3:
            game.toast('Не больше 3 поручений сразу (журнал — L)', C['warn'])
            return False
        self.sides[sid] = {'status': 'active', 'count': 0}
        if sid not in self.tracked and len(self.tracked) < 3:
            self.tracked.append(sid)
        game.toast(f'Поручение: «{q["name"]}»', C['cyan'])
        audio_play_quest()
        game.save_dirty = True
        return True

    def rewards(self, sid, game):
        q = SIDE_QUESTS[sid]
        if q['repeat']:
            lvl = game.player.level
            return 60 + 18 * lvl, 35 + 12 * lvl
        return q['xp'], q['gold']

    def complete_side(self, sid, game):
        q = SIDE_QUESTS[sid]
        xp, gold = self.rewards(sid, game)
        p = game.player
        p.add_xp(xp, game)
        p.gold += int(gold * game.diff['gold'])
        p.potions += q['extra'].get('potion', 0)
        p.elixirs += q['extra'].get('elixir', 0)
        self.sides[sid] = {'status': 'done', 'count': 0}
        if sid in self.tracked: self.tracked.remove(sid)
        self.done_count += 1
        game.stats['quests'] += 1
        game.toast(f'Сдано: «{q["name"]}»  +{xp} опыта, +{gold} з.', C['ok'])
        audio_play_quest()
        game.save_dirty = True
        game.autosave_now()

    def abandon(self, sid, game):
        self.sides[sid] = {'status': 'available', 'count': 0}
        if sid in self.tracked: self.tracked.remove(sid)
        game.toast('Поручение отменено', C['dim'])

    def toggle_track(self, sid, game):
        if sid in self.tracked:
            self.tracked.remove(sid)
        elif len(self.tracked) < 3:
            self.tracked.append(sid)
        else:
            game.toast('Отслеживается не больше 3 поручений', C['warn'])

    def npc_marker(self, npc_id, game):
        if self.ready(npc_id, game): return ('✓', C['ok'])
        for sid, s in self.sides.items():
            q = SIDE_QUESTS[sid]
            if s['status'] == 'active' and q['typ'] == 'talk' and q['target'] == npc_id:
                return ('?', C['gold'])
        st = self.current()
        if st and st['typ'] == 'talk' and st['target'] == npc_id: return ('!', C['gold'])
        if self.offers(npc_id, game): return ('!', C['gold'])
        for sid, s in self.sides.items():
            if s['status'] == 'active' and SIDE_QUESTS[sid]['giver'] == npc_id:
                return ('?', C['dim'])
        return None

    def npc_options(self, npc_id, game):
        opts = []
        for sid in self.ready(npc_id, game):
            opts.append((f'Сдать: {SIDE_QUESTS[sid]["name"]}', ('complete', sid)))
        for sid in self.offers(npc_id, game)[:3]:
            opts.append((f'Взять: {SIDE_QUESTS[sid]["name"]}', ('accept', sid)))
        n = NPCS[npc_id]
        if n.get('shop'): opts.append(('Торговля', ('shop',)))
        if n.get('smith'): opts.append(('Улучшить снаряжение', ('smith',)))
        opts.append(('Поговорить', ('lore',)))
        opts.append(('Уйти', ('leave',)))
        return opts[:7]

    def elite_needed(self, loc):
        st = self.current()
        if st and st['typ'] == 'elite' and st['loc'] == loc:
            return st['target']
        for sid, s in self.sides.items():
            q = SIDE_QUESTS[sid]
            if s['status'] == 'active' and q['typ'] == 'elite' and q['loc'] == loc:
                return q['target']
        return None

    def progress(self, stage, count):
        t = stage['typ']
        if t in ('kill', 'collect', 'object', 'elite'):
            return f'{min(count, stage["count"])}/{stage["count"]}'
        if t == 'talk':
            return f'Найдите: {NPCS[stage["target"]]["name"]}'
        if t == 'boss':
            return f'Одолейте: {BOSS[stage["target"]]["name"]}'
        if t == 'reach':
            return 'Дойдите до метки →'
        return ''

    def side_progress(self, sid):
        q = SIDE_QUESTS[sid]
        s = self.side_state(sid)
        if q['typ'] == 'talk':
            return f'Доставьте: {NPCS[q["target"]]["name"]} ({LOCS[NPCS[q["target"]]["loc"]]["name"]})'
        return f'{min(s["count"], q["count"])}/{q["count"]}'

    def target_x(self, game):
        st = self.current()
        if not st or st['loc'] != game.player.loc or not game.loc:
            return None
        loc = game.loc
        if st['typ'] == 'talk':
            for n in loc.npcs:
                if n.nid == st['target']: return n.cx
        if st['typ'] == 'boss':
            return loc.boss_x
        if st['typ'] == 'reach':
            return loc.marker_x
        if st['typ'] == 'object':
            for o in loc.objects:
                if o.kind == st['target'] and not o.done(game):
                    return o.cx
        return None

def audio_play_quest():
    from . import audio
    audio.play('quest')