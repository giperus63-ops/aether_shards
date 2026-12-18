import io
import math
import wave
import random
from array import array
import pygame
from .settings import BIOMES

SR = 22050
_ok = False
_muted = False
_sfx = {}
_tracks = {}
_current = None
_channel = None
TABLES = {}
MAJOR = [0, 2, 4, 5, 7, 9, 11]
MINOR = [0, 2, 3, 5, 7, 8, 10]

def _midi(m): return 440.0 * 2 ** ((m - 69) / 12)

def _tables():
    TABLES['sine']   = [math.sin(2 * math.pi * i / 256) for i in range(256)]
    TABLES['square'] = [1.0 if i < 128 else -1.0 for i in range(256)]
    TABLES['pulse']  = [1.0 if i < 64 else -1.0 for i in range(256)]
    TABLES['tri']    = [(i / 64 - 1) if i < 128 else (3 - i / 64) for i in range(256)]
    TABLES['saw']    = [i / 128 - 1 for i in range(256)]
    TABLES['noise']  = [random.uniform(-1, 1) for _ in range(256)]

def _note(buf, start, dur, freq, wave_name, vol, decay):
    tab = TABLES[wave_name]; L = len(buf)
    n = int(dur * SR); step = freq * 256.0 / SR
    ph = 0.0; e = 1.0; mul = math.exp(-decay / SR)
    for i in range(n):
        buf[(start + i) % L] += tab[int(ph) & 255] * vol * e
        ph += step; e *= mul

def _noise(buf, start, dur, vol, decay):
    tab = TABLES['noise']; L = len(buf)
    n = int(dur * SR); e = 1.0; mul = math.exp(-decay / SR)
    for i in range(n):
        buf[(start + i) % L] += tab[(i * 7 + start) & 255] * vol * e
        e *= mul

def _kick(buf, start):
    tab = TABLES['sine']; L = len(buf)
    n = int(0.11 * SR); ph = 0.0; e = 1.0; mul = math.exp(-16 / SR)
    for i in range(n):
        f = 110 - 70 * (i / n)
        ph += f * 256.0 / SR
        buf[(start + i) % L] += tab[int(ph) & 255] * 0.5 * e
        e *= mul

def _to_sound(buf):
    data = array('h', (max(-32000, min(32000, int(v * 32000))) for v in buf))
    bio = io.BytesIO()
    w = wave.open(bio, 'wb')
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(data.tobytes()); w.close()
    bio.seek(0)
    return pygame.mixer.Sound(file=bio)

def _sfx_buf(dur):
    return [0.0] * max(1, int(dur * SR))

def _build_sfx():
    d = {}
    def mk(name, dur, parts):
        buf = _sfx_buf(dur)
        for kind, off, ln, freq, wv, vol, dec in parts:
            if kind == 'n': _noise(buf, int(off * SR), ln, vol, dec)
            else:           _note(buf, int(off * SR), ln, freq, wv, vol, dec)
        d[name] = _to_sound(buf)
    mk('jump',   .14, [('t',0,.09,380,'square',.14,18), ('t',.03,.07,540,'square',.10,20)])
    mk('dash',   .16, [('n',0,.12,.16,12), ('t',0,.10,210,'tri',.12,14)])
    mk('swing',  .09, [('n',0,.07,.20,26)])
    mk('shoot',  .10, [('t',0,.06,720,'pulse',.12,22), ('t',.03,.05,520,'pulse',.09,22)])
    mk('hit',    .10, [('t',0,.07,170,'square',.20,22), ('n',0,.05,.14,30)])
    mk('crit',   .14, [('t',0,.10,120,'square',.24,16), ('n',0,.10,.18,18)])
    mk('hurt',   .20, [('t',0,.16,140,'saw',.20,10), ('n',0,.12,.14,14)])
    mk('die',    .26, [('t',0,.10,190,'saw',.16,10), ('t',.08,.14,120,'saw',.16,8), ('n',.02,.16,.12,10)])
    mk('coin',   .12, [('t',0,.05,920,'pulse',.10,26), ('t',.04,.07,1380,'pulse',.10,22)])
    mk('item',   .14, [('t',0,.06,620,'tri',.12,20), ('t',.05,.08,930,'tri',.12,18)])
    mk('potion', .30, [('t',0,.08,420,'tri',.12,14), ('t',.08,.09,620,'tri',.12,14), ('t',.16,.12,830,'tri',.12,12)])
    mk('level',  .50, [('t',i*.07,.12,f,'pulse',.14,10) for i, f in enumerate((523,659,784,1047))])
    mk('quest',  .30, [('t',0,.12,660,'tri',.14,10), ('t',.10,.16,880,'tri',.14,9)])
    mk('door',   .34, [('t',0,.14,300,'tri',.14,9), ('t',.10,.20,450,'tri',.14,8)])
    mk('error',  .18, [('t',0,.07,180,'square',.12,18), ('t',.09,.07,150,'square',.12,18)])
    mk('ui',     .05, [('t',0,.04,820,'pulse',.07,30)])
    mk('select', .10, [('t',0,.05,620,'pulse',.09,24), ('t',.04,.05,930,'pulse',.09,24)])
    mk('roar',   .55, [('t',0,.45,88,'saw',.22,5), ('n',0,.40,.16,6)])
    mk('heal',   .22, [('t',0,.10,520,'tri',.12,12), ('t',.08,.12,660,'tri',.12,10)])
    mk('victory',1.10, [('t',i*.10,.22,f,'pulse',.13,7) for i, f in enumerate((523,659,784,1047,784,1047,1319))])
    buf = _sfx_buf(.42); tab = TABLES['sine']; ph = 0.0
    for i in range(len(buf)):
        f = 200 + 750 * (i / len(buf))
        ph += f * 256.0 / SR
        buf[i] += tab[int(ph) & 255] * .16 * (1 - i / len(buf))
    _noise(buf, 0, .4, .05, 8)
    d['teleport'] = _to_sound(buf)
    return d

def _track(key):
    seed, tempo, root, mode, wave_name = BIOMES[key]['music']
    rng = random.Random(seed)
    scale = MAJOR if mode == 'major' else MINOR
    pent = [0, 2, 4, 7, 9] if mode == 'major' else [0, 3, 5, 7, 10]
    prog = [0, 3, 4, 5] if mode == 'major' else [0, 5, 3, 6]
    spb = 60.0 / tempo; sd = spb / 2
    steps = 64
    buf = [0.0] * int(steps * sd * SR)
    for bar_i in range(8):
        deg = prog[bar_i % 4]
        r0 = root + scale[deg % 7]
        for beat in (0, 2):
            _note(buf, int((bar_i * 4 + beat) * spb * SR), spb * .9, _midi(r0 - 12), 'square', .15, 3.5)
        _kick(buf, int(bar_i * 4 * spb * SR))
        _noise(buf, int((bar_i * 4 + 2) * spb * SR), .09, .11, 22)
        for s in range(8):
            t0 = int((bar_i * 8 + s) * sd * SR)
            _noise(buf, t0, .03, .045 if s % 2 else .075, 40)
            if rng.random() < .52:
                n = root + 12 + pent[rng.randrange(5)] + (12 if rng.random() < .22 else 0)
                _note(buf, t0, sd * (1.6 if rng.random() < .3 else .9), _midi(n), wave_name, .105, 6)
            if s % 2 == 1:
                _note(buf, t0, sd * .7, _midi(r0 + 12 + scale[(deg + 2) % 7]), 'tri', .055, 9)
    return _to_sound(buf)

def init():
    global _ok, _channel
    try:
        pygame.mixer.pre_init(SR, -16, 1, 512)
        pygame.mixer.init()
        pygame.mixer.set_num_channels(16)
        _tables()
        _sfx.update(_build_sfx())
        _channel = pygame.mixer.Channel(0)
        _channel.set_volume(0.45)
        _ok = True
    except Exception:
        _ok = False

def available(): return _ok
def is_muted():  return _muted

def play(name, vol=1.0):
    if not _ok or _muted: return
    s = _sfx.get(name)
    if s:
        s.set_volume(min(1.0, 0.7 * vol))
        s.play()

def music(key):
    global _current
    if not _ok or key == _current: return
    _current = key
    try:
        snd = _tracks.get(key)
        if snd is None:
            snd = _track(key)
            _tracks[key] = snd
        _channel.fadeout(550)
        pygame.time.set_timer(pygame.USEREVENT + 1, 0) 
        _channel.play(snd, loops=-1, fade_ms=700)
    except Exception:
        pass

def toggle_mute():
    global _muted
    if not _ok: return False
    _muted = not _muted
    if _muted: pygame.mixer.pause()
    else:      pygame.mixer.unpause()
    return True

def set_muted(m):
    global _muted
    if not _ok: return
    if m != _muted:
        toggle_mute()