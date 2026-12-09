"""The `color-extraction-tool` command."""

import argparse
import json
import sys
from pathlib import Path

from . import __version__


def main(argv: list[str] | None = None) -> int:
    """Run the command line interface and return its exit status."""
    parser = argparse.ArgumentParser(prog="color-extraction-tool", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)

    extract = commands.add_parser("extract", help="print the dominant colors of an image")
    extract.add_argument("image", type=Path)
    extract.add_argument("-n", "--colors", type=int, default=3, help="1 to 10 (default: 3)")
    extract.add_argument("--json", action="store_true", help="print JSON")

    serve = commands.add_parser("serve", help="run the web app (needs the server extra)")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)

    commands.add_parser("worker", help="run a worker (needs the server extra)")
    args = parser.parse_args(argv)

    if args.command == "extract":
        from .extraction import extract_colors

        try:
            colors = extract_colors(args.image.read_bytes(), args.colors)
        except (OSError, ValueError) as error:
            print(f"error: {error}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps([color.to_dict() for color in colors]))
        else:
            for color in colors:
                print(f"{color.hex}  {color.share:6.1%}")
        return 0

    try:
        if args.command == "serve":
            import uvicorn

            uvicorn.run("color_extraction_tool.api:app", host=args.host, port=args.port)
        else:
            from .worker import celery_app

            celery_app.worker_main(["worker", "--loglevel=info"])
    except ImportError as error:
        print(
            f"error: {error}\nInstall with: pip install 'color-extraction-tool[server]'",
            file=sys.stderr,
        )
        return 1
    return 0
