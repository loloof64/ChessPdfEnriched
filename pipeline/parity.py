"""Colour parity of a checkerboard box (kept apart from autocrop.py: editing that file empties the disk cache of board searches)."""
import numpy as np


def parity(g, box, p=.22):
    """Positive when the grid `box` has its light squares at the top left and bottom right (a1 and h8 are dark, so in print the bottom left and top right
    corners are dark whichever side is at the bottom), negative when the colours are the other way round: a box one cell off a real board.
    g = grey picture as an array. Measured on 321 diagrams read right: 316 positive. The mean checker contrast, in luminance levels."""
    x0, y0, x1, y1 = box
    c = (x1 - x0) / 8
    m = np.zeros((8, 8))
    for i in range(8):
        for j in range(8):
            v = []
            for fx in (.12, .88 - p):
                for fy in (.12, .88 - p):
                    xa, ya = round(x0 + (j + fx) * c), round(y0 + (i + fy) * c)
                    xb, yb = max(xa + 1, round(x0 + (j + fx + p) * c)), max(ya + 1, round(y0 + (i + fy + p) * c))
                    v.append(g[ya:yb, xa:xb].mean() if xb <= g.shape[1] and yb <= g.shape[0] else np.nan)
            m[i, j] = np.mean(v)
    if np.isnan(m).any():
        return 0.0
    return float(((m - m.mean()) * np.fromfunction(lambda i, j: (-1.0) ** (i + j), (8, 8))).mean())


if __name__ == "__main__":  # self-check: a board with its light square at the top left is positive, one cell over it is negative
    g = np.fromfunction(lambda y, x: np.where((y // 20 + x // 20) % 2 == 0, 230.0, 120.0), (200, 200))
    assert parity(g, (20, 20, 180, 180)) > 50 and parity(g, (0, 20, 160, 180)) < -50
    print("ok")
