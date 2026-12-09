# Getting started

## Command line

```bash
pip install color-extraction-tool
color-extraction-tool extract photo.jpg
color-extraction-tool extract photo.jpg -n 5 --json
```

## The whole stack with Docker

```bash
docker compose up -d --build
```

Open <http://localhost:8000>. This runs the web app, one worker, Redis and
MinIO. `docker compose down -v` removes them along with the stored images.

## Without a container for the app

Install the `server` extra, point it at your own S3 storage and Redis (see
[Configuration](configuration.md)), and run the two processes:

```bash
pip install 'color-extraction-tool[server]'
color-extraction-tool serve
color-extraction-tool worker   # in another terminal
```

!!! warning
    The web app has no authentication, and anyone who knows an image's ID can
    fetch it. Do not expose it to the internet as it is.
