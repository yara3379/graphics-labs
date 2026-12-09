"""Лабораторна №2: візуалізація координат з індивідуального DS-файлу."""
import argparse
from pathlib import Path

from PIL import Image

WIDTH, HEIGHT = 960, 540


def read_points(path: Path) -> list[tuple[int, int]]:
    points = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            x, y = map(int, line.split())
        except ValueError as exc:
            raise ValueError(f"Рядок {line_no}: очікуються два цілі числа.") from exc
        if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
            raise ValueError(f"Рядок {line_no}: ({x}, {y}) поза полотном.")
        points.append((x, y))
    if not points:
        raise ValueError("Датасет порожній.")
    return points


def render(points: list[tuple[int, int]]) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), "white")
    for x, y in points:
        # Y зростає вгору в датасеті, але вниз у координатах зображення.
        image.putpixel((x, HEIGHT - 1 - y), (0, 0, 0))
    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="Індивідуальний файл DS0.txt–DS9.txt")
    parser.add_argument("-o", "--output", type=Path, default=Path("lab02.png"))
    args = parser.parse_args()
    points = read_points(args.dataset)
    render(points).save(args.output, format="PNG")
    print(f"Зчитано точок: {len(points)}. Результат: {args.output}")


if __name__ == "__main__":
    main()
