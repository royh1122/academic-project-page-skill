"""Lane-level results: 24 lanes x 4 settings, built so that the group means equal numbers.json exactly."""
import numpy as np

from .common import NUM

S, KEYS = NUM["study"], ["all_on", "dimmed", "dark_gaps", "all_off"]


def lanes():
    """[(name, habitat, [mean crossings per night in each setting])], one decimal."""
    rng = np.random.default_rng(S["seed"])
    out = []
    for habitat, n in (("hedged", S["hedged"]), ("open", S["open"])):
        base = rng.normal(0, 1.0 if habitat == "hedged" else 0.6, n)
        cols = []
        for k, m in enumerate(NUM["means"][habitat]):
            spread = [0.8, 0.9, 1.9, 1.8][k] if habitat == "hedged" else [0.5, 0.5, 0.5, 0.9][k]
            v = np.round(np.clip(m + base * (1 + m / 20) + rng.normal(0, spread, n), 0.6, None), 1)
            tenths = np.round(v * 10).astype(int)
            gap = int(round(m * 10 * n)) - tenths.sum()                       # spread the rounding gap over the lanes
            for i in range(abs(gap)):
                tenths[i % n] += int(np.sign(gap))
            cols.append(tenths / 10)
        out += [(habitat, [float(c[i]) for c in cols]) for i in range(n)]
    return [(f"L{i + 1:02d}", h, v) for i, (h, v) in enumerate(out)]


def intervals():
    """{habitat: {setting: [difference from all lamps on, low, high]}}: 95% percentile bootstrap over lanes."""
    out = {}
    for habitat in ("hedged", "open"):
        a = np.array([v for _, h, v in lanes() if h == habitat])
        idx = np.random.default_rng(S["seed"] + 1).integers(0, len(a), (S["bootstrap"], len(a)))
        out[habitat] = {}
        for name, k in (("dimmed", 1), ("gaps", 2)):
            d = a[:, k] - a[:, 0]
            lo, hi = np.percentile(d[idx].mean(1), [2.5, 97.5])
            out[habitat][name] = [round(float(d.mean()) + 1e-9, 1), round(float(lo), 1), round(float(hi), 1)]
    return out
