"""Original instrumental score, rendered deterministically without samples."""

import numpy as np
import wave


def score(path, seconds, accents):
    sr = 48000
    rng = np.random.default_rng(846)
    total = int(seconds * sr)
    bus = np.zeros((total, 2), np.float32)

    def put(at, x, pan=0):
        i = round(at * sr)
        if i < 0:
            x = x[-i:]
            i = 0
        if i >= total:
            return
        x = x[: total - i]
        for c, g in enumerate([1 - pan, 1 + pan]):
            bus[i : i + len(x), c] += x * np.sqrt(g)

    def time(d):
        return np.arange(round(sr * d), dtype=np.float32) / sr

    tau = 2 * np.pi

    def note(at, pitch, d, g, mode, pan=0):
        t = time(d)
        a = tau * (440 * 2 ** ((pitch - 69) / 12)) * t
        if mode == "bow":
            x = (
                np.sin(a)
                + 0.48 * np.sin(a * 1.003)
                + 0.32 * np.sin(a * 2.001)
                + 0.12 * np.sin(a * 3.003)
            ) * np.sin(np.pi * t / d) ** 1.6
        elif mode == "low":
            x = (
                (np.sin(a) + 0.24 * np.sin(2 * a) + 0.09 * np.sin(3 * a))
                * np.minimum(t * 80, 1)
                * np.exp(-t * 2.2)
            )
        else:
            x = (
                np.sin(a + 0.48 * np.sin(a * 2.003) * np.exp(-t * 6))
                + 0.26 * np.sin(2.004 * a)
                + 0.08 * np.sin(a * 4.02)
            )
            x *= np.exp(-t * 3.2) * np.minimum(t * 240, 1)
        put(at, x * g * np.minimum(1, (d - t) * 20), pan)

    def air(at, d, g, rev=False):
        t = time(d)
        for side in (-0.7, 0.7):
            x = rng.normal(size=len(t)).astype("f")
            z = np.cumsum(x, dtype=np.float64)
            x = (z - np.roll(z, 32)) / 6 - (z - np.roll(z, 320)) / 56
            env = (t / d) ** 3 if rev else np.exp(-5 * t / d)
            put(
                at,
                x * g * env * np.minimum(1, (d - t) * 20) * np.minimum(1, t * 60),
                side,
            )

    notes = [
        (38, 45, 50, 53, 57, 64),
        (34, 41, 46, 53, 57, 62),
        (41, 48, 53, 57, 60, 67),
        (36, 43, 48, 52, 55, 62),
    ]
    end = seconds - 4
    for bar in range(int(end / 2) + 1):
        at = bar * 2
        ch = notes[(bar // 2) % 4]
        for i, p in enumerate(ch[1:]):
            note(at - 0.3, p, 3.7, 0.051, "bow", (-1) ** i * 0.45)
        for j in range(8):
            if at + j / 4 >= end:
                break
            if at < 8 and j % 3:
                continue
            if 30 <= at < 36 and j % 2:
                continue
            p = ch[[2, 4, 3, 5, 4, 2, 3, 4][j]] + (12 if bar % 4 == 3 else 0)
            note(
                at + j / 4,
                p,
                1.85,
                0.103 if j in (0, 3, 6) else 0.048,
                "bell",
                0.54 * np.sin(j * 1.4),
            )
        note(at, ch[0] - 12, 1.89, 0.24, "low")
        if at < 7 or 30 <= at < 36 or at >= end:
            continue
        for j in (0, 1.5, 2.5, 3.5) if at > 40 else (0, 2.5):
            t = time(0.46)
            x = (
                np.sin(tau * (46 * t + 2.3 * (1 - np.exp(-43 * t))))
                * np.exp(-t * 10)
                * np.minimum(1, t * 600)
            )
            put(at + j * 0.5, 0.35 * x)
            note(at + j * 0.5, ch[0], 0.39, 0.105, "low")
        for j in (1, 3):
            air(at + j * 0.5, 0.21, 0.055)
            t = time(0.19)
            put(at + j * 0.5, 0.072 * np.sin(tau * 181 * t) * np.exp(-25 * t))
        if at > 16:
            for j in range(8):
                air(at + j * 0.25 + 0.125, 0.049, 0.013 if j % 2 else 0.019)
    for at in accents:
        air(at - 1.85, 1.86, 0.084, True)
        air(at, 2.45, 0.09)
        t = time(2.5)
        put(
            at,
            0.4 * np.sin(tau * (34 * t + 3 * (1 - np.exp(-12 * t)))) * np.exp(-2.1 * t),
        )
    for i, p in enumerate((38, 45, 50, 57, 64, 69)):
        note(end + i * 0.075, p, 3.8, 0.095, "bell", i * 0.22 - 0.55)
    for delay, g in ((0.375, 0.19), (0.512, 0.105), (0.78, 0.08)):
        n = int(delay * sr)
        bus[n:] += g * bus[:-n, ::-1]
    bus[-sr * 2 :] *= np.linspace(1, 0, sr * 2)[:, None]
    with wave.open(str(path), "wb") as f:
        f.setparams((2, 2, sr, 0, "NONE", "NONE"))
        f.writeframes((np.tanh(bus * 1.48) * 30000).astype("<i2").tobytes())
