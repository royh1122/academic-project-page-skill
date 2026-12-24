"""The maps the board shows: pin heights 0 to 8 on a 32 x 20 grid (row 0 is the far edge)."""
import numpy as np

COLS, ROWS = 32, 20
STEP = 0.22     # one height step, in pin spacings, as drawn


def village():
    """Roads one step and a half up, houses higher, the green flat."""
    h = np.zeros((ROWS, COLS))
    for y, x, a, b in ((1, 1, 5, 7), (1, 14, 5, 3), (1, 19, 5, 4), (1, 27, 6, 4), (12, 1, 6, 5), (12, 14, 3, 6), (17, 14, 2, 6), (13, 25, 5, 5)):
        h[y:y + a, x:x + b] = 7
    h[8:10, :] = 3
    h[:, 10:12] = 3
    h[10:, 22] = 3
    return h


ROUTE = [(19, 22), (18, 22), (17, 22), (16, 22), (15, 22), (14, 22), (13, 22), (12, 22), (11, 22), (10, 22), (9, 22), (9, 21), (9, 20), (9, 19), (9, 18), (9, 17),
         (9, 16), (9, 15), (9, 14), (9, 13), (9, 12), (9, 11), (8, 11), (7, 11), (6, 11), (5, 11), (4, 11), (3, 11)]


def island():
    """Two hills and a beach."""
    y, x = np.mgrid[0:ROWS, 0:COLS]
    z = 9.2 * np.exp(-((x - 11) / 6.2) ** 2 - ((y - 8.5) / 4.6) ** 2) + 6.4 * np.exp(-((x - 22) / 4.6) ** 2 - ((y - 11.5) / 3.9) ** 2) - 0.7
    return np.clip(np.round(z), 0, 8)


def station():
    """Outer walls, two platforms, stairs and a ticket hall."""
    h = np.zeros((ROWS, COLS))
    h[1, 1:31] = h[18, 1:31] = 6
    h[1:19, 1] = h[1:19, 30] = 6
    h[18, 13:18] = 0
    h[4:6, 4:28] = 3
    h[9:11, 4:28] = 3
    h[12, 1:12] = h[12, 19:31] = 6
    for k in range(4):
        h[6 + 0 * k:9, 8 + k] = 1 + k
        h[6 + 0 * k:9, 23 - k] = 1 + k
    h[14:17, 23:28] = 8
    return h


def sweep(a, b, t):
    """The board sets one column after another, left to right; t runs from 0 to 1."""
    x = np.arange(COLS) / COLS
    w = np.clip((t * 1.06 - x) / 0.06, 0, 1)
    w = w * w * (3 - 2 * w)
    return a + (b - a) * w
