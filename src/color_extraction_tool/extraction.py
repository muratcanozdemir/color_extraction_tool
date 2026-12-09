"""Dominant color extraction with k-means clustering."""

import io
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageOps
from sklearn.cluster import KMeans

MAX_COLORS = 10
SAMPLE_SIZE = (400, 400)
FORMATS = ("JPEG", "PNG", "WEBP")
# Stops a small, highly compressed upload from decoding into gigabytes of pixels.
MAX_PIXELS = 50_000_000


@dataclass(frozen=True)
class Color:
    """One dominant color of an image.

    Attributes:
        rgb: Red, green and blue components, each from 0 to 255.
        share: Fraction of the image's pixels closest to this color, from 0 to 1.
    """

    rgb: tuple[int, int, int]
    share: float

    @property
    def hex(self) -> str:
        """The color as `#RRGGBB`."""
        return "#{:02X}{:02X}{:02X}".format(*self.rgb)

    def to_dict(self) -> dict:
        """The color as a JSON-serializable dictionary."""
        return {"hex": self.hex, "rgb": list(self.rgb), "share": round(self.share, 4)}


def extract_colors(data: bytes, n_colors: int = 3) -> list[Color]:
    """Find the dominant colors of an encoded image.

    The image is downscaled to 400x400 pixels before clustering, which keeps
    the run time independent of the original resolution.

    Args:
        data: The bytes of an image file, such as a JPEG, PNG or WebP.
        n_colors: How many colors to look for, from 1 to 10.

    Returns:
        The colors, most common first. An image with fewer distinct colors than
        `n_colors` returns only the colors it has.

    Raises:
        ValueError: If `n_colors` is out of range or `data` is not a readable image.
    """
    if not 1 <= n_colors <= MAX_COLORS:
        raise ValueError(f"n_colors must be between 1 and {MAX_COLORS}")
    pixels = _sample_pixels(data)
    n_clusters = min(n_colors, len(np.unique(pixels, axis=0)))
    kmeans = KMeans(n_clusters=n_clusters, n_init=4, random_state=0).fit(pixels)

    counts = np.bincount(kmeans.labels_, minlength=n_clusters)
    return [
        Color(
            rgb=tuple(int(v) for v in np.rint(kmeans.cluster_centers_[i])),
            share=float(counts[i] / len(pixels)),
        )
        for i in np.argsort(counts)[::-1]
    ]


def _sample_pixels(data: bytes) -> np.ndarray:
    """Decode an image and return its downscaled RGB pixels, one row per pixel."""
    try:
        with Image.open(io.BytesIO(data), formats=FORMATS) as image:
            if image.width * image.height > MAX_PIXELS:  # known before decoding
                raise ValueError(f"image has more than {MAX_PIXELS} pixels")
            upright = ImageOps.exif_transpose(image).convert("RGB")
    except (OSError, SyntaxError, Image.DecompressionBombError) as error:
        raise ValueError("not a readable image") from error
    return np.asarray(upright.resize(SAMPLE_SIZE, Image.Resampling.BOX)).reshape(-1, 3)
