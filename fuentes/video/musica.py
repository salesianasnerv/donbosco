"""Música de fondo original (sin derechos): ukelele y campanitas sintetizados. python3 musica.py <segundos> <salida.wav>"""
import sys, wave
import numpy as np
SR = 44100; BPM = 116; B = 60 / BPM
dur = float(sys.argv[1]); N = int(dur * SR); mix = np.zeros(N + SR * 3)
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def pon(x, t, g):
    k = int(t * SR)
    if k < N: mix[k:k + len(x)] += g * x[:len(mix) - k]
def cuerda(m, d=.55, cache={}):
    if m not in cache:
        t = np.arange(int(d * SR)) / SR
        cache[m] = sum(np.sin(2 * np.pi * f(m) * h * t) / h ** 1.3 * np.exp(-t * (5 + 2.5 * h)) for h in range(1, 7)) * np.minimum(1, t / .003)
    return cache[m]
def campana(m, d=1.1, cache={}):
    if m not in cache:
        t = np.arange(int(d * SR)) / SR
        cache[m] = (np.sin(2 * np.pi * f(m) * t) * np.exp(-4 * t) + .35 * np.sin(2 * np.pi * f(m) * 2.76 * t) * np.exp(-11 * t)) * np.minimum(1, t / .002)
    return cache[m]
r = np.random.default_rng(3); tt = np.arange(int(.05 * SR)) / SR
shaker = np.diff(r.normal(size=len(tt) + 1)) * np.exp(-90 * tt)
AC = {'C': (60, 64, 67, 72), 'G': (59, 62, 67, 71), 'Am': (60, 64, 69, 72), 'F': (60, 65, 69, 72)}; BAJO = {'C': 48, 'G': 43, 'Am': 45, 'F': 41}
PROG = ['C', 'G', 'Am', 'F', 'C', 'G', 'F', 'C']
MEL = [[76, 0, 79, 0, 84, 0, 79, 76], [74, 0, 79, 0, 83, 0, 79, 0], [72, 0, 76, 0, 81, 0, 76, 72], [77, 0, 81, 79, 77, 0, 72, 0],
       [76, 79, 84, 0, 88, 0, 84, 79], [83, 0, 79, 0, 74, 0, 79, 0], [81, 79, 77, 0, 72, 0, 77, 0], [76, 0, 72, 0, 84, 0, 0, 0]]
c = 0
while c * 4 * B < dur:
    a = PROG[c % 8]; t0 = c * 4 * B
    pon(cuerda(BAJO[a]), t0, .5); pon(cuerda(BAJO[a] + 7), t0 + 2 * B, .4)
    for g, (p, v) in enumerate([(1, .3), (1.5, .18), (2.5, .2), (3, .3), (3.5, .18)]):
        for j, m in enumerate(AC[a] if g % 2 == 0 else AC[a][::-1]): pon(cuerda(m), t0 + p * B + j * .012, v)
    for k in range(8): pon(shaker, t0 + k * B / 2, .05 if k % 2 else .025)
    if (c // 8) % 2 == 0 or c % 8 > 3:
        for k, m in enumerate(MEL[c % 8]):
            if m: pon(campana(m), t0 + k * B / 2, .16)
    c += 1
mix = mix[:N]; n = int(2 * SR); mix[-n:] *= np.linspace(1, 0, n); mix *= .7 / abs(mix).max()
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
