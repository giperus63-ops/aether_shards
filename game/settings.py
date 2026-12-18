VW, VH = 480, 270         
TILE = 16
ROWS = 22                
FPS = 60
STEP = 1.0 / 60.0
GRAV = 900
JUMP = 300
DASH_SPD = 330
SAVE_VERSION = 3

C = {
    'bg': (16, 9, 30), 'panel': (32, 18, 54), 'panel2': (43, 25, 74),
    'line': (109, 79, 161), 'text': (242, 236, 255), 'dim': (155, 143, 192),
    'cyan': (53, 224, 212), 'gold': (255, 201, 74), 'hp': (255, 79, 109),
    'mp': (79, 169, 255), 'xp': (157, 255, 87), 'danger': (255, 59, 86),
    'ok': (87, 227, 137), 'warn': (255, 176, 46), 'magenta': (255, 79, 216),
    'ember': (255, 122, 60), 'frost': (120, 200, 255), 'venom': (140, 255, 90),
    'white': (255, 255, 255), 'black': (8, 4, 16), 'scrim': (10, 6, 20),
    'steel': (172, 182, 208), 'bone': (225, 215, 190), 'skin': (235, 180, 145),
    'wood': (122, 86, 60),
}

def xp_for(level):
    return int(55 * level ** 1.75)

CLASSES = {
    'knight': {
        'name': 'Рыцарь', 'hero': 'Кайн, Рыцарь Зари',
        'desc': 'Стальной клинок и стойкость. Медленнее всех, но переживает то, что ломает других.',
        'hp': 110, 'mp': 40, 'dmg': 13, 'spd': 118, 'atk_cd': 0.42, 'range': 'melee',
        'ability': 'Вихрь клинка', 'adesc': 'Круговой удар: 180% урона всем врагам рядом. 12 эфира.',
        'cost': 12, 'skill_cd': 5.0,
        'pal': {'main': (96, 108, 140), 'dark': (60, 68, 96), 'trim': C['gold'],
                'skin': C['skin'], 'accent': C['cyan']},
    },
    'ranger': {
        'name': 'Следопыт', 'hero': 'Лира, Следопыт Грани',
        'desc': 'Быстрые стрелы и ещё более быстрые ноги. Держит дистанцию и критует чаще.',
        'hp': 85, 'mp': 50, 'dmg': 11, 'spd': 132, 'atk_cd': 0.38, 'range': 'arrow',
        'ability': 'Веер стрел', 'adesc': 'Выпускает 5 стрел веером. 10 эфира.',
        'cost': 10, 'skill_cd': 4.0,
        'pal': {'main': (70, 150, 90), 'dark': (40, 96, 62), 'trim': (220, 170, 80),
                'skin': C['skin'], 'accent': C['venom']},
    },
    'mage': {
        'name': 'Чародей', 'hero': 'Орин, Чародей Эфира',
        'desc': 'Хрупок, но каждый снаряд несёт осколок самой песни мира. Огромный запас эфира.',
        'hp': 75, 'mp': 80, 'dmg': 14, 'spd': 112, 'atk_cd': 0.50, 'range': 'bolt',
        'ability': 'Эфирная нова', 'adesc': 'Взрыв эфира: 260% урона в большой области. 18 эфира.',
        'cost': 18, 'skill_cd': 6.0,
        'pal': {'main': (120, 74, 200), 'dark': (78, 46, 140), 'trim': C['gold'],
                'skin': C['skin'], 'accent': C['magenta']},
    },
}
DIFFS = {
    'easy':   {'name': 'Лёгкий',  'ehp': 0.75, 'edmg': 0.70, 'xp': 1.30, 'gold': 1.2, 'pen': 0.5,
               'desc': 'Сюжет ≈ 7 часов'},
    'normal': {'name': 'Обычный', 'ehp': 1.00, 'edmg': 1.00, 'xp': 1.00, 'gold': 1.0, 'pen': 1.0,
               'desc': 'Сюжет ≈ 10 часов'},
    'hard':   {'name': 'Сложный', 'ehp': 1.35, 'edmg': 1.40, 'xp': 0.85, 'gold': 0.9, 'pen': 1.5,
               'desc': 'Сюжет ≈ 12 часов'},
}
ENEMIES = {
    'slime':    dict(w=14, h=12, hp=26,  dmg=6,  spd=55,  xp=12,  gold=3,  beh='hop',    aggro=150, cd=1.0, mat='essence',  mc=.45),
    'bat':      dict(w=14, h=10, hp=18,  dmg=5,  spd=85,  xp=10,  gold=2,  beh='fly',    aggro=190, cd=0.9, mat='gland',    mc=.30, fly=True),
    'wolf':     dict(w=22, h=14, hp=40,  dmg=9,  spd=95,  xp=22,  gold=5,  beh='run',    aggro=200, cd=1.3, mat='gland',    mc=.40),
    'skeleton': dict(w=14, h=20, hp=55,  dmg=12, spd=70,  xp=34,  gold=7,  beh='walk',   aggro=210, cd=1.5, mat='rune',     mc=.40, proj='bone'),
    'ghoul':    dict(w=14, h=18, hp=70,  dmg=15, spd=105, xp=50,  gold=9,  beh='run',    aggro=220, cd=1.1, mat='ember',    mc=.40),
    'imp':      dict(w=14, h=14, hp=55,  dmg=13, spd=80,  xp=50,  gold=8,  beh='ranged', aggro=240, cd=2.2, mat='ember',    mc=.35, proj='fire', fly=True),
    'wraith':   dict(w=16, h=20, hp=95,  dmg=18, spd=90,  xp=70,  gold=12, beh='fly',    aggro=240, cd=1.4, mat='iceheart', mc=.40, fly=True),
    'golem':    dict(w=24, h=24, hp=160, dmg=22, spd=45,  xp=90,  gold=14, beh='tank',   aggro=200, cd=2.4, mat='iceheart', mc=.50),
    'drowned':  dict(w=14, h=20, hp=120, dmg=21, spd=60,  xp=95,  gold=13, beh='walk',   aggro=210, cd=1.6, mat='pearl',    mc=.40),
    'eel':      dict(w=18, h=10, hp=90,  dmg=19, spd=85,  xp=95,  gold=12, beh='ranged', aggro=250, cd=2.0, mat='pearl',    mc=.35, proj='zap', fly=True),
    'sentinel': dict(w=18, h=24, hp=190, dmg=26, spd=55,  xp=130, gold=18, beh='ranged', aggro=240, cd=2.2, mat='shard',    mc=.40, proj='aether'),
    'wisp':     dict(w=12, h=12, hp=110, dmg=22, spd=120, xp=130, gold=15, beh='fly',    aggro=260, cd=1.0, mat='shard',    mc=.35, fly=True),
}

BOSS = {
    'slime_king':     dict(name='Слизневый Король',   base='slime',    hp=420,  dmg=10, xp=400,   gold=120,  acc=C['gold']),
    'root_beast':     dict(name='Корень-Пожиратель',  base='wolf',     hp=1300, dmg=16, xp=1300,  gold=260,  acc=C['venom']),
    'bone_tyrant':    dict(name='Костяной Тиран',     base='skeleton', hp=2200, dmg=20, xp=2400,  gold=420,  acc=C['bone']),
    'ash_colossus':   dict(name='Пепельный Колосс',   base='golem',    hp=3400, dmg=26, xp=3800,  gold=620,  acc=C['ember']),
    'frost_matriarch':dict(name='Ледяная Матриарх',   base='wraith',   hp=4600, dmg=32, xp=5400,  gold=860,  acc=C['frost']),
    'deep_warden':    dict(name='Страж Глубин',       base='drowned',  hp=5600, dmg=38, xp=7200,  gold=1150, acc=C['cyan']),
    'aether_archon':  dict(name='Архонт Эфира',       base='sentinel', hp=7200, dmg=46, xp=12000, gold=2000, acc=C['magenta']),
}
MATS = {
    'essence':  dict(name='Сгусток эфира',    c=C['cyan'],    sell=4),
    'gland':    dict(name='Ядовитая железа',  c=C['venom'],   sell=6),
    'rune':     dict(name='Костяная руна',    c=C['bone'],    sell=8),
    'ember':    dict(name='Уголёк ярости',    c=C['ember'],   sell=10),
    'iceheart': dict(name='Ледяное сердце',   c=C['frost'],   sell=12),
    'pearl':    dict(name='Жемчужина глубин', c=(180,240,230),sell=14),
    'shard':    dict(name='Осколок эфира',    c=C['magenta'], sell=18),
    'herb':     dict(name='Луговая трава',    c=C['ok'],      sell=5),
    'key':      dict(name='Ключ Хранителя',   c=C['gold'],    sell=0),
}
BIOMES = {
    'meadow': dict(
        name='Изумрудные луга',
        sky=[(0,(64,180,205)),(0.55,(126,214,190)),(1,(255,214,140))],
        far=(58,140,120), mid=(44,120,92), near=(30,92,66),
        ground=dict(top=(86,190,92), fill=(74,120,66), dark=(52,84,52), accent=C['gold']),
        fog=((255,230,170), 26), ambient='leaf', rays=True, aurora=False, clouds=True,
        music=(11, 112, 57, 'major', 'pulse')),
    'forest': dict(
        name='Тёмный лес',
        sky=[(0,(18,44,58)),(0.6,(28,74,66)),(1,(52,110,84))],
        far=(22,58,54), mid=(16,46,42), near=(10,34,30),
        ground=dict(top=(58,140,86), fill=(40,86,58), dark=(26,58,40), accent=C['magenta']),
        fog=((60,140,100), 34), ambient='spore', rays=True, aurora=False, clouds=False,
        music=(23, 96, 50, 'minor', 'tri')),
    'catacombs': dict(
        name='Забытые катакомбы',
        sky=[(0,(24,14,40)),(0.6,(38,22,62)),(1,(58,32,88))],
        far=(44,26,70), mid=(34,20,56), near=(26,14,44),
        ground=dict(top=(120,104,150), fill=(74,62,104), dark=(48,38,72), accent=C['venom']),
        fog=((90,60,140), 40), ambient='dust', rays=False, aurora=False, clouds=False,
        music=(37, 88, 45, 'minor', 'square')),
    'wastes': dict(
        name='Пепельные пустоши',
        sky=[(0,(70,22,34)),(0.55,(140,52,40)),(1,(255,140,64))],
        far=(96,34,40), mid=(70,24,32), near=(48,16,26),
        ground=dict(top=(150,96,74), fill=(104,62,52), dark=(70,40,36), accent=C['ember']),
        fog=((255,120,60), 30), ambient='ember', rays=False, aurora=False, clouds=False,
        music=(41, 120, 48, 'minor', 'saw')),
    'peaks': dict(
        name='Ледяные пики',
        sky=[(0,(30,60,120)),(0.55,(90,150,220)),(1,(200,235,255))],
        far=(70,110,180), mid=(50,84,140), near=(34,58,100),
        ground=dict(top=(235,245,255), fill=(150,190,230), dark=(100,140,190), accent=C['frost']),
        fog=((200,230,255), 36), ambient='snow', rays=False, aurora=True, clouds=True,
        music=(53, 100, 55, 'minor', 'tri')),
    'ruins': dict(
        name='Затонувшие руины',
        sky=[(0,(8,34,52)),(0.6,(12,64,84)),(1,(20,110,120))],
        far=(14,70,88), mid=(10,52,68), near=(6,38,52),
        ground=dict(top=(60,150,150), fill=(36,96,100), dark=(24,64,70), accent=C['cyan']),
        fog=((30,140,150), 42), ambient='bubble', rays=True, aurora=False, clouds=False,
        music=(67, 92, 52, 'minor', 'sine')),
    'citadel': dict(
        name='Цитадель Эфира',
        sky=[(0,(26,8,48)),(0.5,(64,16,96)),(1,(150,40,140))],
        far=(70,24,110), mid=(52,16,84), near=(36,10,60),
        ground=dict(top=(150,90,200), fill=(92,52,140), dark=(60,32,96), accent=C['magenta']),
        fog=((200,60,200), 34), ambient='mote', rays=False, aurora=True, clouds=False,
        music=(71, 126, 47, 'minor', 'pulse')),
    'menu': dict(
        name='Эльдра',
        sky=[(0,(20,8,44)),(0.5,(52,16,88)),(1,(140,44,130))],
        far=(70,24,110), mid=(52,16,84), near=(36,10,60),
        ground=dict(top=(86,190,92), fill=(74,120,66), dark=(52,84,52), accent=C['cyan']),
        fog=((180,60,200), 26), ambient='mote', rays=False, aurora=True, clouds=False,
        music=(97, 104, 57, 'minor', 'tri')),
}
LOCS = {
    'meadow':    dict(name='Изумрудные луга',    biome='meadow',    length=200, base=1,  rec=1,
                     enemies=[('slime',7),('bat',3)], boss='slime_king',
                     gate='forest', gate_lvl=5, objs=[], herbs=True, marker=0.78),
    'forest':    dict(name='Тёмный лес',         biome='forest',    length=240, base=6,  rec=5,
                     enemies=[('wolf',6),('bat',4)], boss='root_beast',
                     gate='catacombs', gate_lvl=10, objs=[('obelisk',1)], herbs=True),
    'catacombs': dict(name='Забытые катакомбы',  biome='catacombs', length=240, base=11, rec=10,
                     enemies=[('skeleton',6),('bat',4)], boss='bone_tyrant',
                     gate='wastes', gate_lvl=15, objs=[('obelisk',1),('key_chest',1)], herbs=False),
    'wastes':    dict(name='Пепельные пустоши',  biome='wastes',    length=260, base=16, rec=15,
                     enemies=[('ghoul',6),('imp',4)], boss='ash_colossus',
                     gate='peaks', gate_lvl=20, objs=[('totem',3),('obelisk',1)], herbs=False),
    'peaks':     dict(name='Ледяные пики',       biome='peaks',     length=260, base=21, rec=20,
                     enemies=[('wraith',6),('golem',3)], boss='frost_matriarch',
                     gate='ruins', gate_lvl=25, objs=[('beacon',3),('obelisk',1)], herbs=False),
    'ruins':     dict(name='Затонувшие руины',   biome='ruins',     length=260, base=26, rec=25,
                     enemies=[('drowned',6),('eel',4)], boss='deep_warden',
                     gate='citadel', gate_lvl=30, objs=[('seal',3),('obelisk',1)], herbs=False),
    'citadel':   dict(name='Цитадель Эфира',     biome='citadel',   length=280, base=31, rec=30,
                     enemies=[('sentinel',5),('wisp',5)], boss='aether_archon',
                     gate=None, gate_lvl=99, objs=[('shield',3)], herbs=False),
}
LOC_ORDER = ['meadow', 'forest', 'catacombs', 'wastes', 'peaks', 'ruins', 'citadel']
SHOP = {'potion': 35, 'elixir': 140}
def weapon_cost(tier): return int(150 * tier ** 1.8)
def armor_cost(tier):  return int(120 * tier ** 1.8)
KEY_HELP = [
    ('A / D  или  ← / →', 'Движение'),
    ('Space / W / ↑', 'Прыжок (двойной — с 5 уровня)'),
    ('S + Space', 'Спрыгнуть с платформы'),
    ('Shift', 'Рывок (неуязвимость)'),
    ('J  или  ЛКМ', 'Атака'),
    ('K  или  ПКМ', 'Умение класса (эфир)'),
    ('E', 'Говорить / открыть / активировать'),
    ('Q', 'Выпить зелье лечения'),
    ('T', 'Телепорт по открытым локациям'),
    ('C', 'Герой: очки характеристик'),
    ('I', 'Инвентарь и снаряжение'),
    ('L', 'Журнал заданий'),
    ('1–4 / 1–7', 'Быстрый выбор в панелях'),
    ('M', 'Звук вкл/выкл'),
    ('F5', 'Быстрое сохранение'),
    ('F11', 'Полный экран'),
    ('Esc', 'Пауза / назад'),
]
INTRO = [
    'Мир Эльдры держался на Эфире — кристалле, что пел в сердце Цитадели. Пока однажды песня не оборвалась.',
    'Эфир раскололся на семь осколков. Земля задрожала, и из разломов полезли твари, каких не помнили старики.',
    'Ты — последний из Ордена Грани. Пройди семь земель, верни осколки обелискам и заставь мир запеть вновь. Впереди долгий путь — около десяти часов испытаний.',
]