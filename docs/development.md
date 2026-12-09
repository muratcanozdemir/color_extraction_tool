# Development

```bash
uv sync
uv run pytest
uv run ruff check
uv run --group docs mkdocs build --strict
```

## Releases

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/)
(`feat:`, `fix:`, `docs:`, ...). On every push to `main`,
[release-please](https://github.com/googleapis/release-please) opens or updates a
release pull request that bumps the version and writes `CHANGELOG.md`. Merging it
tags the commit, creates the GitHub release and publishes that build to PyPI.

Do not edit the version by hand.

### One-time setup

1. In the repository's *Settings > Actions > General*, allow GitHub Actions to
   create pull requests. Alternatively, add a `RELEASE_PLEASE_TOKEN` secret
   holding a token that can write contents and pull requests; CI then also runs
   on the release pull request.
2. On PyPI, add a pending trusted publisher: project `color-extraction-tool`,
   owner `muratcanozdemir`, repository `color_extraction_tool`, workflow
   `ci.yaml`, environment `pypi`.
