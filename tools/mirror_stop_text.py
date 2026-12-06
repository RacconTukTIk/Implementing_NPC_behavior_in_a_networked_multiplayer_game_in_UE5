"""Mirror the STOP lettering on the sign textures so it reads POTS."""

from PIL import Image

TEXTURES = [
    r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\textures\NullSurface_Color.png",
    r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\textures\Null.1Surface_Color.png",
    r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\textures\Null.2Surface_Color.png",
]
PREVIEW_DIR = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\textures"


def is_red(r, g, b):
    return r > 110 and r > g + 25 and r > b + 25


def is_letter(r, g, b):
    return min(r, g, b) > 168 and (max(r, g, b) - min(r, g, b)) < 70


def letter_pixels(image):
    pixels = image.load()
    width, height = image.size
    found = []
    for y in range(1, height - 1):
        for x in range(1, width - 1):
            color = pixels[x, y]
            if not is_letter(*color):
                continue
            # Letters sit on the red face. The white rim has black outside it.
            red_neighbors = 0
            dark_neighbors = 0
            for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-3, 0), (3, 0), (0, -3), (0, 3)):
                nx, ny = x + ox, y + oy
                if not (0 <= nx < width and 0 <= ny < height):
                    continue
                sample = pixels[nx, ny]
                if is_red(*sample):
                    red_neighbors += 1
                elif max(sample) < 30:
                    dark_neighbors += 1
            if red_neighbors >= 2 and dark_neighbors == 0:
                found.append((x, y))
    return found


def mirror_word(path):
    image = Image.open(path).convert("RGB")
    pixels = image.load()
    letters = letter_pixels(image)
    if len(letters) < 50:
        raise RuntimeError("too few letter pixels in " + path)
    left = min(p[0] for p in letters)
    right = max(p[0] for p in letters)
    top = min(p[1] for p in letters)
    bottom = max(p[1] for p in letters)
    pad = 2
    left = max(0, left - pad)
    top = max(0, top - pad)
    right = min(image.width - 1, right + pad)
    bottom = min(image.height - 1, bottom + pad)
    region = image.crop((left, top, right + 1, bottom + 1))
    image.paste(region.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (left, top))
    image.save(path)
    preview = path.replace(".png", "_preview.png")
    image.save(preview)
    print(path, "letters", len(letters), "bbox", left, top, right, bottom)


def main():
    for path in TEXTURES:
        mirror_word(path)


if __name__ == "__main__":
    main()
