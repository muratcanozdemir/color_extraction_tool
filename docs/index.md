# color-extraction-tool

Finds the dominant colors of an image with k-means clustering.

It is also a small example of serving processed assets from S3, run entirely on
your own machine:

1. The **web** process stores an upload in the bucket and queues a job in Redis.
2. A **worker** reads the image from the bucket, extracts its colors and writes
   the result back.
3. The web process serves the image and the palette from the bucket.

Objects are named after the SHA-256 of the image (`images/<id>`,
`results/<id>-<n>.json`), so uploading the same image again reuses the stored
result.
