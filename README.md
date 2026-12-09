# color-extraction-tool

Find the dominant colors of an image, from the command line, from Python, or
through a small web app that stores uploads and results in S3-compatible
storage.

## Command line

```bash
pip install color-extraction-tool
color-extraction-tool extract photo.jpg -n 5
```

## Python

```python
from pathlib import Path

from color_extraction_tool.extraction import extract_colors

for color in extract_colors(Path("photo.jpg").read_bytes(), n_colors=5):
    print(color.hex, color.share)
```

## Web app

```bash
docker compose up -d --build
```

Open <http://localhost:8000> and upload a JPEG, PNG or WebP.

## Documentation

The sources are in [`docs/`](docs). To read them as a site:

```bash
uv run --group docs mkdocs serve -a localhost:8001
```

## License

MIT
