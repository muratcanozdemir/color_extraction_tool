# Configuration

The web app and the worker read these environment variables.

| Variable | Default | |
| -------- | ------- | - |
| `S3_ENDPOINT` | `localhost:9000` | Host and port, without a scheme |
| `S3_ACCESS_KEY` | `minioadmin` | |
| `S3_SECRET_KEY` | `minioadmin123` | |
| `S3_BUCKET` | `color-extraction` | Created if missing |
| `S3_SECURE` | `false` | `true` to use HTTPS |
| `REDIS_URL` | `redis://localhost:6379/0` | The job queue |
| `MAX_UPLOAD_BYTES` | `10485760` | Largest accepted image |

With Docker Compose, set `S3_ACCESS_KEY` and `S3_SECRET_KEY` in a `.env` file to
change the credentials of both MinIO and the app.
