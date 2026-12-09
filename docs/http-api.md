# HTTP API

The running app also serves an interactive description at `/docs`.

## Upload

```bash
curl -F file=@photo.jpg -F n_colors=3 http://localhost:8000/extract
```

Returns `202` with `image_id`, `result_url` and `page_url`. A client that
accepts `text/html`, such as a browser, gets a `303` to the result page.

| Status | Meaning |
| ------ | ------- |
| `413`  | Larger than `MAX_UPLOAD_BYTES` |
| `415`  | Not a JPEG, PNG or WebP |
| `422`  | `n_colors` is not between 1 and 10 |

## Results

`GET /api/results/{image_id}/{n_colors}` returns one of:

```json
{"status": "pending"}
{"status": "done", "colors": [{"hex": "#FF0000", "rgb": [255, 0, 0], "share": 0.75}]}
{"status": "failed", "error": "not a readable image"}
```

Poll until the status is not `pending`. If a job is lost, for example because a
worker was killed, upload the image again to queue it again.

## Other routes

| Route | Returns |
| ----- | ------- |
| `GET /results/{image_id}/{n_colors}` | The result page |
| `GET /assets/{image_id}` | The uploaded image, from storage |
| `GET /health` | `200` when the bucket is reachable |
