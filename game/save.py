import json
import os
from .settings import SAVE_VERSION, LOCS, CLASSES

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'saves', 'slot1.json')

def has():
    return os.path.exists(PATH)

def save(game):
    p = game.player
    if p is None: return
    data = {
        'version': SAVE_VERSION,
        'cls': p.cls, 'difficulty': game.difficulty,
        'level': p.level, 'xp': p.xp, 'gold': p.gold, 'points': p.points,
        'attrs': p.attrs, 'weapon': p.weapon, 'armor': p.armor,
        'potions': p.potions, 'elixirs': p.elixirs, 'materials': p.materials,
        'hp': p.hp, 'mp': p.mp,
        'loc': p.loc, 'x': p.x,
        'visited': game.visited, 'flags': sorted(game.flags),
        'main_index': game.quest.main_index, 'main_count': game.quest.main_count,
        'sides': game.quest.sides, 'tracked': game.quest.tracked,
        'done_count': game.quest.done_count,
        'stats': game.stats, 'playtime': game.playtime,
        'muted': game.audio_muted_pref,
    }
    try:
        os.makedirs(os.path.dirname(PATH), exist_ok=True)
        with open(PATH, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
    except OSError:
        pass

def load():
    try:
        with open(PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if data.get('version') != SAVE_VERSION:
            return None
        return data
    except (OSError, ValueError):
        return None

def info():
    d = load()
    if not d: return ''
    from .utils import fmt_time
    return (f'{CLASSES[d["cls"]]["name"]} · ур. {d["level"]} · '
            f'{LOCS[d["loc"]]["name"]} · {fmt_time(d["playtime"])}')