"""Лабораторна №3: опукла оболонка методом монотонного ланцюга."""
import argparse
from pathlib import Path
from PIL import ImageDraw
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lab-02"))
from lab02 import HEIGHT, read_points, render


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def hull(points):
    pts = sorted(set(points))
    if len(pts) < 2:
        return pts

    def chain(order):
        result = []
        for p in order:
            while len(result) >= 2 and cross(result[-2], result[-1], p) <= 0:
                result.pop()
            result.append(p)
        return result

    return chain(pts)[:-1] + chain(reversed(pts))[:-1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--out", type=Path, default=Path("."))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    pts = read_points(args.dataset)
    vertices = hull(pts)
    args.out.joinpath("lab03_vertices.txt").write_text(
        "".join(f"{x} {y}\n" for x, y in vertices), encoding="utf-8"
    )
    img = render(pts)
    if len(vertices) > 1:
        xy = [(x, HEIGHT - 1 - y) for x, y in vertices + vertices[:1]]
        ImageDraw.Draw(img).line(xy, fill="blue", width=2)
    img.save(args.out / "lab03.png")
    print(f"Вершин оболонки: {len(vertices)}.")


if __name__ == "__main__":
    main()
