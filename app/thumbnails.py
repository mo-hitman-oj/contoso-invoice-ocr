import os

from PIL import Image

THUMB_SIZE = (320, 320)


def make_thumbnail(path: str) -> str | None:
    """Create a PNG preview next to the upload. PDFs are skipped."""
    if path.lower().endswith(".pdf"):
        return None
    thumb_path = os.path.splitext(path)[0] + ".thumb.png"
    with Image.open(path) as img:
        img.thumbnail(THUMB_SIZE)
        img.save(thumb_path, "PNG")
    return thumb_path
