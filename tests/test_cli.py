import json

from color_extraction_tool.cli import main


def test_extract_json(tmp_path, capsys, two_color_png):
    image = tmp_path / "image.png"
    image.write_bytes(two_color_png)
    assert main(["extract", str(image), "-n", "2", "--json"]) == 0
    assert [c["hex"] for c in json.loads(capsys.readouterr().out)] == ["#FF0000", "#0000FF"]


def test_extract_missing_file(tmp_path, capsys):
    assert main(["extract", str(tmp_path / "nope.png")]) == 1
    assert "error:" in capsys.readouterr().err
