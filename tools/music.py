"""Two little tunes of our own, synthesised from scratch: a tavern jig and a slow reef song."""
import os, subprocess, tempfile, wave
import numpy as np
R = 32000
rng = np.random.default_rng(3)
def hz(n): return 440 * 2 ** ((n - 69) / 12)

def pluck(n, dur, amp):
    """Karplus-Strong string"""
    p = int(R / hz(n)); buf = rng.uniform(-1, 1, p); out = np.empty(int(R * dur))
    for i in range(len(out)):
        out[i] = buf[i % p]
        buf[i % p] = .996 * .5 * (buf[i % p] + buf[(i + 1) % p])
    out[-800:] *= np.linspace(1, 0, 800)
    return out * amp

def bell(n, dur, amp):
    t = np.arange(int(R * dur)) / R
    s = np.sin(2 * np.pi * hz(n) * t) + .4 * np.sin(2 * np.pi * hz(n) * 2.76 * t) * np.exp(-4 * t) + .2 * np.sin(2 * np.pi * hz(n) * 2 * t)
    return s * np.exp(-2.2 * t) * np.minimum(1, t * 200) * amp

def flute(n, dur, amp):
    t = np.arange(int(R * dur)) / R
    s = np.sin(2 * np.pi * hz(n) * t + .12 * np.sin(2 * np.pi * 5 * t)) + .15 * np.sin(4 * np.pi * hz(n) * t)
    return s * np.minimum(1, t * 8) * np.minimum(1, (dur - t) * 6) * amp

def drum(amp):
    t = np.arange(int(R * .16)) / R
    return (np.sin(2 * np.pi * (90 - 160 * t) * t) + .15 * rng.uniform(-1, 1, len(t))) * np.exp(-28 * t) * amp

def add(track, at, s):
    i = int(at * R); track[i:i + len(s)] += s[:len(track) - i]

def save(track, path):
    track = track / np.abs(track).max() * .7
    tmp = tempfile.mktemp('.wav')
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((track * 32767).astype('<i2').tobytes())
    os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-c:a', 'libvorbis', '-q:a', '3', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', path], check=True)
    os.remove(tmp)

def tavern(path):
    e = .16                                   # one eighth of a 6/8 bar
    bars = [(50, [74, 78, 81, 78, 74, 78]), (50, [81, 83, 81, 78, 76, 74]), (43, [79, 83, 86, 83, 79, 83]), (45, [81, 79, 78, 76, 73, 76]),
            (50, [74, 78, 81, 86, 85, 83]), (43, [83, 81, 79, 83, 81, 79]), (45, [78, 76, 74, 73, 76, 81]), (50, [74, 74, 78, 74, 0, 0])]
    t = np.zeros(int(R * (len(bars) * 3 * 6 * e + 1)))
    for rep in range(3):
        for b, (root, notes) in enumerate(bars):
            start = (rep * len(bars) + b) * 6 * e
            for i, n in enumerate(notes):
                if n: add(t, start + i * e, pluck(n, .45, .5))
                if rep and n and i % 3 == 0: add(t, start + i * e, flute(n - 12, 3 * e, .16))
            for i in (0, 3):
                add(t, start + i * e, pluck(root + (7 if i else 0), .5, .55)); add(t, start + i * e, drum(.55))
            for i in (2, 5):
                for n in (root + 12, root + 16 if root != 45 else root + 15, root + 19): add(t, start + i * e, pluck(n, .2, .14))
                add(t, start + i * e, drum(.2))
    save(t, path)

def reef(path):
    q = .62
    tune = [69, 72, 76, 74, 72, 0, 69, 67, 69, 72, 74, 0, 76, 79, 76, 74, 72, 74, 69, 0, 67, 69, 72, 69, 64, 67, 69, 0]
    t = np.zeros(int(R * (len(tune) * q + 4)))
    for i, n in enumerate(tune):
        if n:
            add(t, i * q, bell(n, 2.4, .4)); add(t, i * q + q / 2, bell(n + 12, 1.2, .07))
        if i % 4 == 0:
            root = (45, 41, 48, 43, 45, 41, 45)[i // 4]
            for k, m in enumerate((root, root + 7, root + 12)): add(t, i * q + k * .12, flute(m, 4 * q, .12))
    save(t, path)

def elves(path):
    """a slow air for flute over a harp"""
    q = .55
    tune = [76, 0, 79, 81, 83, 0, 81, 79, 76, 0, 74, 76, 79, 0, 0, 0, 81, 0, 83, 86, 88, 0, 86, 83, 81, 79, 81, 0, 76, 0, 0, 0]
    chords = [(52, 59, 64, 67), (48, 55, 60, 64), (43, 50, 59, 62), (50, 57, 62, 66), (45, 52, 60, 64), (48, 55, 64, 67), (50, 57, 62, 66), (52, 59, 64, 71)]
    t = np.zeros(int(R * (len(tune) * q + 4)))
    for i, n in enumerate(tune):
        if n:
            add(t, i * q, flute(n, q * (2.2 if i + 1 < len(tune) and not tune[i + 1] else 1.1), .2)); add(t, i * q, bell(n + 12, 1.6, .05))
        chord = chords[i // 4]
        add(t, i * q, pluck(chord[i % 4], 1.6, .3)); add(t, i * q + q / 2, pluck(chord[(i + 2) % 4] + 12, 1.0, .12))
    save(t, path)

def squeak(path, chirps, base):
    out = np.zeros(int(R * .5))
    for k in range(chirps):
        t = np.arange(int(R * .07)) / R
        f = base + 1400 * np.sin(np.pi * t / .07) + 250 * k
        add(out, .02 + k * .11, np.sin(2 * np.pi * np.cumsum(f) / R) * np.sin(np.pi * t / .07) ** 2 * (1 - .15 * k))
    save(out, path)

def build(folder):
    squeak(f'{folder}/squeak1.ogg', 2, 3600); squeak(f'{folder}/squeak2.ogg', 3, 4100); squeak(f'{folder}/squeak3.ogg', 1, 3900)
    tavern(f'{folder}/tavern.ogg'); reef(f'{folder}/reef.ogg'); elves(f'{folder}/elves.ogg')
