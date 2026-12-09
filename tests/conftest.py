import io

import pytest
from PIL import Image


@pytest.fixture
def two_color_png() -> bytes:
    """Three quarters red, one quarter blue."""
    image = Image.new("RGB", (400, 400), (255, 0, 0))
    image.paste((0, 0, 255), (300, 0, 400, 400))
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()
