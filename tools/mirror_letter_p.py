"""Flip only the letter P on the stop-sign textures."""

from collections import deque
from PIL import Image

TEXTURES = [
    r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\textures\NullSurface_Color.png",
    r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\textures\Null.1Surface_Color.png",
    r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\textures\Null.2Surface_Color.png",
]


def white(color):
    return min(color) > 150 and (max(color) - min(color)) < 90


def dark(color):
    return max(color) < 45


def components(image):
    pixels = image.load()
    width, height = image.size
    rim = [[False] * width for _ in range(height)]
    queue = deque()
    for y in range(height):
        for x in range(width):
            if not white(pixels[x, y]):
                continue
            touches_outside = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if not (0 <= nx < width and 0 <= ny < height) or dark(pixels[nx, ny]):
                    touches_outside = True
                    break
            if touches_outside:
                rim[y][x] = True
                queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + ox, y + oy
            if 0 <= nx < width and 0 <= ny < height and not rim[ny][nx] and white(pixels[nx, ny]):
                rim[ny][nx] = True
                queue.append((nx, ny))

    letters = [
        (x, y)
        for y in range(230)
        for x in range(360)
        if white(pixels[x, y]) and not rim[y][x]
    ]
    remaining = set(letters)
    found = []
    for start in letters:
        if start not in remaining:
            continue
        remaining.remove(start)
        stack = [start]
        comp = [start]
        while stack:
            x, y = stack.pop()
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    neighbor = (x + ox, y + oy)
                    if neighbor in remaining:
                        remaining.remove(neighbor)
                        stack.append(neighbor)
                        comp.append(neighbor)
        if len(comp) > 400:
            found.append(set(comp))
    return found


def hole_size(comp):
    xs = [point[0] for point in comp]
    ys = [point[1] for point in comp]
    x0, x1 = min(xs), max(xs) + 1
    y0, y1 = min(ys), max(ys) + 1
    visited = set()
    best = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            if (x, y) in visited or (x, y) in comp:
                continue
            queue = deque([(x, y)])
            visited.add((x, y))
            touches_border = False
            count = 0
            while queue:
                cx, cy = queue.popleft()
                count += 1
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = cx + ox, cy + oy
                    if not (x0 <= nx < x1 and y0 <= ny < y1):
                        touches_border = True
                        continue
                    if (nx, ny) in visited or (nx, ny) in comp:
                        continue
                    visited.add((nx, ny))
                    queue.append((nx, ny))
            if not touches_border:
                best = max(best, count)
    return best


def mirror_p(path, mask, protected, bounds, fill):
    image = Image.open(path).convert("RGB")
    source = image.copy().load()
    destination = image.load()
    x0, y0, x1, y1 = bounds
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            mirrored_x = x0 + x1 - x
            if (x, y) in protected:
                continue
            if (mirrored_x, y) in mask and (mirrored_x, y) not in protected:
                destination[x, y] = source[mirrored_x, y]
            elif (x, y) in mask:
                destination[x, y] = fill
    image.save(path)
    print("flipped P in", path)


def main():
    clean = Image.open(TEXTURES[0]).convert("RGB")
    letter_p = None
    others = set()
    for comp in components(clean):
        if 200 < hole_size(comp) < 900:
            letter_p = comp
        else:
            others |= comp
    if letter_p is None:
        raise RuntimeError("letter P was not found")

    protected = set()
    for x, y in others:
        for ox in range(-2, 3):
            for oy in range(-2, 3):
                protected.add((x + ox, y + oy))

    width, height = clean.size
    mask = set()
    for x, y in letter_p:
        for ox in range(-2, 3):
            for oy in range(-2, 3):
                point = (x + ox, y + oy)
                if point in protected:
                    continue
                if 0 <= point[0] < width and 0 <= point[1] < height:
                    mask.add(point)

    xs = [point[0] for point in letter_p]
    ys = [point[1] for point in letter_p]
    bounds = (min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2)
    fill = clean.getpixel((250, 64))
    print("P pixels", len(letter_p), "bounds", bounds, "fill", fill)
    for path in TEXTURES:
        mirror_p(path, mask, protected, bounds, fill)


if __name__ == "__main__":
    main()
