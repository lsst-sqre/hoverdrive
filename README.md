# Hoverdrive

VO service providing documentation links for hover tooltips in the Rubin Science Platform, described by [SQR-086: Deep linking to data documentation with IVOA DataLink](https://sqr-086.lsst.io)

hoverdrive is developed with [FastAPI](https://fastapi.tiangolo.com) and [Safir](https://safir.lsst.io).

## Development

### Lint hooks

[prek](https://prek.j178.dev) runs the hooks in `.pre-commit-config.yaml`.
`make init` installs them as a Git pre-commit hook.
To run every hook on every file, as the `lint` job in CI does:

```sh
uv run --only-group=tox tox run -e lint
```

Each hook repository is pinned to a commit, and a comment names the tag of that commit:

```yaml
rev: 3e8a8703264a2f4a69428a0aa4dcb512790b2c8c  # frozen: v6.0.0
```

The pin protects against a tag that is moved in the hook repository.
A pinned hook still installs its tool from PyPI.

The hooks are updated in two ways, and both update the commit and the comment together:

- `make update-deps` runs `prek autoupdate --freeze --cooldown-days 7` with the `--exclude-tag` patterns in the `PREK_EXCLUDE_TAGS` variable of the `Makefile`.
  It moves each hook to its newest tag that is at least seven days old and is not a pre-release.
- Dependabot opens a grouped pull request each month (the `pre-commit` entry in `.github/dependabot.yml`).

Don't run a plain `prek autoupdate`.
It replaces the commits with tags, and it takes a pre-release when it is the newest tag.

### Dependency updates

Dependabot opens a grouped pull request each month for each of the GitHub Actions, the Docker base image and the hooks.
Each of these version updates waits seven days before it takes a release.
Dependabot security updates don't wait.

Dependabot has no version updates for the Python dependencies in `uv.lock`.
`make update-deps` updates them with `uv lock --upgrade`, which takes the newest release of every package without the seven-day wait.
It also sets `UV_VERSION` in the workflows and the uv image in the `Dockerfile` to the newest uv release.
The `uv-lock` hook installs its own uv, at the release that its pin names, so it can be on another release than `UV_VERSION`.
Nothing compares the two.
