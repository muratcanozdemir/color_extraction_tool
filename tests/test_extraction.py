import pytest

from color_extraction_tool import extraction
from color_extraction_tool.extraction import extract_colors


def test_colors_are_ordered_by_share(two_color_png):
    colors = extract_colors(two_color_png, 2)
    assert [c.hex for c in colors] == ["#FF0000", "#0000FF"]
    assert [c.share for c in colors] == [0.75, 0.25]


def test_returns_only_the_colors_the_image_has(two_color_png):
    assert len(extract_colors(two_color_png, 5)) == 2


@pytest.mark.parametrize("data", [b"", b"not an image", b"\x89PNG\r\n\x1a\nbroken"])
def test_rejects_unreadable_data(data):
    with pytest.raises(ValueError):
        extract_colors(data)


@pytest.mark.parametrize("n_colors", [0, 11])
def test_rejects_color_count_out_of_range(two_color_png, n_colors):
    with pytest.raises(ValueError):
        extract_colors(two_color_png, n_colors)


def test_rejects_too_many_pixels(two_color_png, monkeypatch):
    monkeypatch.setattr(extraction, "MAX_PIXELS", 100)
    with pytest.raises(ValueError, match="pixels"):
        extract_colors(two_color_png)
