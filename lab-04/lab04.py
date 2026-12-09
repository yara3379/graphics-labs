"""Лабораторна №4: зв'язні компоненти, центри ваги, діаграма Вороного."""
import argparse
from pathlib import Path

import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lab-02"))
from lab02 import HEIGHT, WIDTH, read_points


def centers(points):
    xy = np.asarray(points, dtype=int)
    mask = np.zeros((HEIGHT, WIDTH), dtype=bool)
    mask[xy[:, 1], xy[:, 0]] = True
    # Сусіди за стороною чи кутом: 8-зв'язність растрових точок.
    labels, n = ndimage.label(mask, structure=np.ones((3, 3), dtype=bool))
    cyx = ndimage.center_of_mass(mask, labels, range(1, n + 1))
    return [(float(x), float(y)) for y, x in cyx]


def clip(poly, a, b, c):
    """Перетин многокутника з напівплощиною ax + by <= c."""
    out = []
    if not poly:
        return out
    p = poly[-1]
    fp = a*p[0] + b*p[1] - c
    for q in poly:
        fq = a*q[0] + b*q[1] - c
        if (fp <= 0) != (fq <= 0):
            t = fp / (fp - fq)
            out.append((p[0] + t*(q[0] - p[0]), p[1] + t*(q[1] - p[1])))
        if fq <= 0:
            out.append(q)
        p, fp = q, fq
    return out


def cells(sites):
    sites = list(dict.fromkeys(sites))
    bounds = [(0, 0), (WIDTH-1, 0), (WIDTH-1, HEIGHT-1), (0, HEIGHT-1)]
    for p in sites:
        poly = bounds[:]
        for q in sites:
            if p == q:
                continue
            a, b = 2*(q[0]-p[0]), 2*(q[1]-p[1])
            c = q[0]**2 + q[1]**2 - p[0]**2 - p[1]**2
            poly = clip(poly, a, b, c)
        yield poly


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--out", type=Path, default=Path("."))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    pts = read_points(args.dataset)
    sites = centers(pts)
    img = Image.new("RGB", (WIDTH, HEIGHT), "white")
    for x, y in pts:
        img.putpixel((x, HEIGHT-1-y), (229, 229, 229))  # 10% чорного на білому
    draw = ImageDraw.Draw(img)
    for cell in cells(sites):
        if len(cell) >= 2:
            xy = [(x, HEIGHT-1-y) for x, y in cell + cell[:1]]
            draw.line(xy, fill=(20, 95, 150), width=1)
    for x, y in sites:
        xc, yc = round(x), round(HEIGHT - 1 - y)
        draw.ellipse((xc-2, yc-2, xc+2, yc+2), fill=(175, 36, 36))
    img.save(args.out / "lab04.png")
    args.out.joinpath("lab04_centers.txt").write_text(
        "".join(f"{x:.8f} {y:.8f}\n" for x, y in sites), encoding="utf-8"
    )
    print(f"Зв'язних областей і центрів: {len(sites)}.")


if __name__ == "__main__":
    main()
