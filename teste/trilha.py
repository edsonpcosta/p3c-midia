#!/usr/bin/env python3
"""Trilha própria da P3C para os vídeos dos carrosséis (aprovada por Edson Costa em 19/12/2026).

Música composta por código, sem amostras nem direitos de terceiros: acordes suaves (pad),
baixo, notas espaçadas tipo sino/piano e reverberação. Andamento lento, clima calmo e
acolhedor. A tonalidade, a sequência de acordes e o desenho das notas variam com a
"semente" (o nome da pasta do post), então cada post tem a sua variação, sempre igual
para o mesmo post.

Uso: python3 teste/trilha.py <duração em s> <semente> <saida.wav>
"""
import hashlib, sys, wave
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 44100
BPM = 68
# progressões em graus da escala maior (0 = I); cada acorde = (fundamental em semitons, intervalos)
MAJ7, MIN7, ADD9, SUS2 = (0, 4, 7, 11), (0, 3, 7, 10), (0, 4, 7, 14), (0, 2, 7, 12)
PROGS = [
    [(0, MAJ7), (9, MIN7), (5, MAJ7), (7, SUS2)],    # I  vi  IV  V
    [(9, MIN7), (5, MAJ7), (0, ADD9), (7, SUS2)],    # vi IV  I   V
    [(0, ADD9), (5, MAJ7), (0, MAJ7), (5, ADD9)],    # I  IV  I   IV
    [(5, MAJ7), (0, ADD9), (7, SUS2), (9, MIN7)],    # IV I   V   vi
    [(0, MAJ7), (4, MIN7), (5, MAJ7), (5, ADD9)],    # I  iii IV  IV
]
TONS = [-5, -3, -2, 0, 2]  # G, A, Bb, C, D (em relação a C4), faixa confortável


def hz(semi):  # semitons em relação a C4
    return 261.63 * 2 ** (semi / 12)


def env(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na) if na else 1
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e


def pad(freq, dur):
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * freq * (1 + d) * t + p) for d, p in ((0, 0), (0.0035, 1.1), (-0.003, 2.3)))
    s += 0.25 * np.sin(2 * np.pi * freq * 2 * t)  # brilho leve
    return s / 3.5 * env(len(t), 1.2, 1.4)


def sino(freq, dur=2.6):
    t = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 2.01 * t) + 0.08 * np.sin(2 * np.pi * freq * 3 * t)
    return s * np.exp(-t * 2.2) * env(len(t), 0.008, 0.3)


def baixo(freq, dur):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * freq * t) + 0.15 * np.sin(2 * np.pi * freq * 2 * t)) * env(len(t), 0.25, 0.8)


def gerar(dur, semente, saida):
    h = int(hashlib.sha256(semente.encode()).hexdigest(), 16)
    rng = np.random.default_rng(h % 2**32)
    tom = TONS[h % len(TONS)]
    prog = PROGS[(h // 7) % len(PROGS)]
    beat = 60 / BPM
    cdur = beat * 8  # dois compassos por acorde
    total = int((dur + 3) * SR)
    L = np.zeros(total); R = np.zeros(total)

    def soma(sig, t0, g, pan=0.0):
        i = int(t0 * SR)
        if i < 0: sig = sig[-i:]; i = 0  # sino adiantado pelo jitter antes do início
        j = min(total, i + len(sig))
        if i >= total: return
        L[i:j] += sig[:j - i] * g * (1 - pan) ; R[i:j] += sig[:j - i] * g * (1 + pan)

    t, k = 0.0, 0
    while t < dur + 1:
        raiz, intervalos = prog[k % len(prog)]
        base = tom + raiz
        for n, iv in enumerate(intervalos):
            soma(pad(hz(base + iv - 12), cdur + 1.2), t, 0.10, pan=(-0.4 + 0.8 * n / 3))
        soma(baixo(hz(base - 24), cdur + 0.6), t, 0.22)
        notas = [base + iv for iv in intervalos] + [base + intervalos[1] + 12]
        for b in range(8):
            if rng.random() < (0.55 if b % 2 == 0 else 0.25):
                soma(sino(hz(notas[rng.integers(len(notas))] + 12)), t + b * beat + rng.normal(0, 0.012), 0.07,
                     pan=rng.uniform(-0.5, 0.5))
        t += cdur; k += 1

    mix = np.stack([L, R])
    mix = sosfilt(butter(2, 5200, "low", fs=SR, output="sos"), mix)
    # reverberação: resposta ao impulso de ruído com decaimento de ~2,5 s
    n = int(2.5 * SR)
    ir = rng.standard_normal((2, n)) * np.exp(-np.linspace(0, 6, n))
    ir = sosfilt(butter(2, 3500, "low", fs=SR, output="sos"), ir)
    wet = np.stack([fftconvolve(mix[c], ir[c])[:total] for c in range(2)])
    wet /= np.max(np.abs(wet)) + 1e-9
    seco = mix / (np.max(np.abs(mix)) + 1e-9)
    out = (0.65 * seco + 0.45 * wet)[:, :int(dur * SR)]
    out *= env(out.shape[1], 1.5, 2.5)
    out = out / (np.max(np.abs(out)) + 1e-9) * 0.5
    pcm = (out.T * 32767).astype(np.int16)
    with wave.open(str(saida), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    gerar(float(sys.argv[1]), sys.argv[2], sys.argv[3])
