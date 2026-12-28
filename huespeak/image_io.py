"""Load photos the way a camera or phone produces them."""

from pathlib import Path

from PIL import Image, ImageOps

try:
    from pillow_heif import register_heif_opener

    register_heif_opener()  # iPhone photos
    HEIC = {".heic", ".heif"}
except ImportError:
    HEIC = set()

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"} | HEIC
WORKING_SIZE = 640  # longest side; enough for colour, and 20 times cheaper than 12 MP


def list_images(folder):
    """Every photo in the folder and its subfolders, in a stable order."""
    files = (p for p in Path(folder).rglob("*") if p.is_file() and p.suffix.lower() in EXTENSIONS)
    return sorted(files, key=lambda p: str(p).lower())


def load_image(path):
    """Return an upright RGB image no larger than WORKING_SIZE."""
    with Image.open(path) as image:
        image.draft("RGB", (WORKING_SIZE, WORKING_SIZE))  # JPEG: decode at reduced size
        image = ImageOps.exif_transpose(image)
        if image.mode in ("RGBA", "LA", "PA") or "transparency" in image.info:
            image = image.convert("RGBA")
            backdrop = Image.new("RGBA", image.size, "white")
            image = Image.alpha_composite(backdrop, image)
        image = image.convert("RGB")
        image.thumbnail((WORKING_SIZE, WORKING_SIZE), Image.Resampling.BOX)
        return image
