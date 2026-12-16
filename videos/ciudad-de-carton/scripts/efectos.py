#!/usr/bin/env python3
"""Efectos de sonido hechos por código (sin grabaciones de nadie): public/audio/efectos/*.wav

Uso: $MAQUETA_PY -I scripts/efectos.py
Todos salen iguales siempre (semilla fija). El origen queda anotado en CREDITOS.md.
"""
import os
import numpy as np
import soundfile as sf

SR = 48000
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RAIZ, "public/audio/efectos")
rng = np.random.default_rng(20261215)


def t(seg):
    return np.arange(int(SR * seg)) / SR


def env(n, ataque=0.002, caida=0.08):
    x = np.arange(n) / SR
    return np.minimum(1, x / ataque) * np.exp(-x / caida)


def pasabajos(x, corte):
    # filtro de un polo, ida y vuelta (sin desfase)
    a = np.exp(-2 * np.pi * corte / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    acc = 0.0
    for i in range(len(x) - 1, -1, -1):
        acc = (1 - a) * y[i] + a * acc
        y[i] = acc
    return y


def pasaaltos(x, corte):
    return x - pasabajos(x, corte)


def guardar(nombre, x, pico=0.7):
    x = x / (np.max(np.abs(x)) + 1e-9) * pico
    fade = int(SR * 0.004)
    x[-fade:] *= np.linspace(1, 0, fade)
    sf.write(os.path.join(OUT, f"{nombre}.wav"), x.astype(np.float32), SR, subtype="PCM_16")
    print(nombre, round(len(x) / SR, 2), "s")


def carton(var=0):
    """Pieza de cartón que cae y se asienta: golpe sordo + crujido de fibra."""
    n = int(SR * 0.28)
    golpe = pasabajos(rng.standard_normal(n), 260 + var * 40) * env(n, 0.001, 0.045) * 4
    cuerpo = np.sin(2 * np.pi * (95 + var * 12) * t(0.28)) * env(n, 0.002, 0.05) * 0.5
    fibra = pasaaltos(pasabajos(rng.standard_normal(n), 3500), 900) * env(n, 0.001, 0.02) * 0.6
    rebote = np.zeros(n)
    k = int(SR * 0.09)
    m = n - k
    rebote[k:] = pasabajos(rng.standard_normal(m), 300) * env(m, 0.001, 0.025) * 1.2
    return golpe + cuerpo + fibra + rebote


def cinta():
    """Cinta adhesiva que se despega: siseo con crujidos."""
    d = 0.55
    n = int(SR * d)
    ruido = pasaaltos(pasabajos(rng.standard_normal(n), 6000), 1200)
    crujido = (rng.random(n) < 0.012) * rng.standard_normal(n) * 3
    curva = np.sin(np.linspace(0, np.pi, n)) ** 0.6
    return (ruido * 0.6 + pasabajos(crujido, 5000)) * curva


def canica(var=0):
    """Canica de vidrio que choca: clic brillante con resonancia."""
    n = int(SR * 0.16)
    f = 2600 + var * 380
    x = np.sin(2 * np.pi * f * t(0.16)) * env(n, 0.0005, 0.018)
    x += 0.5 * np.sin(2 * np.pi * f * 1.52 * t(0.16)) * env(n, 0.0005, 0.012)
    x += pasaaltos(rng.standard_normal(n), 2000) * env(n, 0.0002, 0.002) * 0.6
    return x


def chorro():
    """Chorro de muchas canicas (para la manguera): muchos clics al azar."""
    d = 1.6
    y = np.zeros(int(SR * d))
    for _ in range(140):
        c = canica(int(rng.integers(0, 5)))
        i = int(rng.random() * (len(y) - len(c)))
        y[i:i + len(c)] += c * (0.3 + rng.random() * 0.7)
    return y * np.minimum(1, np.linspace(0, 6, len(y))) * np.minimum(1, np.linspace(6, 0, len(y)))


def madera(var=0):
    """Golpecito de madera (tren de juguete)."""
    n = int(SR * 0.12)
    f = 720 + var * 160
    x = np.sin(2 * np.pi * f * t(0.12)) * env(n, 0.0008, 0.022)
    x += 0.6 * np.sin(2 * np.pi * f * 2.3 * t(0.12)) * env(n, 0.0005, 0.01)
    x += pasabajos(rng.standard_normal(n), 2500) * env(n, 0.0003, 0.004) * 0.8
    return x


def traqueteo():
    """Tren de madera rodando: clac-clac en ritmo, 2 s (se repite)."""
    d = 2.0
    y = np.zeros(int(SR * d))
    paso = 0.25
    for k in range(int(d / paso)):
        for j, dt in enumerate((0.0, 0.07)):
            c = madera(j)
            i = int((k * paso + dt) * SR)
            if i + len(c) < len(y):
                y[i:i + len(c)] += c * (0.8 if j == 0 else 0.55)
    y += pasabajos(rng.standard_normal(len(y)), 400) * 0.05
    return y


def freno():
    """Frenón del tren de madera: raspón que se apaga y golpe de vagones."""
    d = 0.7
    n = int(SR * d)
    raspa = pasaaltos(pasabajos(rng.standard_normal(n), 2400), 500) * np.exp(-np.arange(n) / SR / 0.18)
    y = raspa * 0.7
    for k, dt in enumerate((0.32, 0.4, 0.47)):
        c = madera(k + 1)
        i = int(dt * SR)
        y[i:i + len(c)] += c * (1 - k * 0.25)
    return y


def pop():
    """¡Pop!: barrido rápido hacia abajo con un clic."""
    d = 0.22
    n = int(SR * d)
    x = t(d)
    f = 900 * np.exp(-x / 0.03) + 180
    fase = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(fase) * env(n, 0.0005, 0.06)
    y += pasaaltos(rng.standard_normal(n), 1500) * env(n, 0.0002, 0.004) * 0.7
    return y


def zumbido():
    """Aire suave para un giro de cámara (muy bajito)."""
    d = 1.6
    n = int(SR * d)
    y = pasabajos(rng.standard_normal(n), 700) - pasabajos(rng.standard_normal(n), 150)
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2


def engrane():
    """Engrane de madera girando: tic-tic de dientes, 2 s."""
    d = 2.0
    y = np.zeros(int(SR * d))
    for k in range(16):
        c = madera(2) * 0.6
        i = int(k * d / 16 * SR)
        y[i:i + len(c)] += c
    return y


def foco():
    """Foquito que se prende: clic de interruptor y zumbido breve."""
    d = 0.5
    n = int(SR * d)
    y = madera(3)[: int(SR * 0.05)]
    y = np.concatenate([y, np.zeros(n - len(y))])
    y += np.sin(2 * np.pi * 120 * t(d)) * 0.08 * np.exp(-t(d) / 0.25)
    return y


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for v in range(3):
        guardar(f"carton-{v}", carton(v), 0.75)
    guardar("cinta", cinta(), 0.5)
    for v in range(3):
        guardar(f"canica-{v}", canica(v), 0.55)
    guardar("chorro", chorro(), 0.6)
    guardar("traqueteo", traqueteo(), 0.5)
    guardar("freno", freno(), 0.7)
    guardar("pop", pop(), 0.8)
    guardar("zumbido", zumbido(), 0.35)
    guardar("engrane", engrane(), 0.5)
    guardar("foco", foco(), 0.6)
