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

`make update-deps` updates every package in `uv.lock`, every hook in `.pre-commit-config.yaml` and the uv version that the workflows and the `Dockerfile` install.
It takes the newest release that is at least seven days old.
`make update` runs `make update-deps` and then `make init`.

The packages that Rubin Observatory publishes are exempt from this wait, so the command takes their newest release.
They are listed in the `UV_COOLDOWN_EXEMPT` variable in the `Makefile`: safir and safir-logging.
To exempt another package, add its name to that variable.

Because of the wait, a package whose locked release is less than seven days old moves back to an older release when you run `make update-deps`, unless the package is exempt.
This can happen to a release that a Dependabot security update has just locked.
To take the newer release of that package again, run `uv lock --upgrade-package <name>` after `make update-deps`.

The command sets `UV_VERSION` in the workflows and the uv image in the `Dockerfile` to the uv release that `uv.lock` pins.
Nothing else changes those two.

Don't set `exclude-newer` under `[tool.uv]` in `pyproject.toml`.
It would also apply to Dependabot's uv runs and to every `uv sync`.

#### Dependabot

Dependabot opens a grouped pull request each month for each of:

- the GitHub Actions;
- the Docker base image;
- the dependencies that `pyproject.toml` names, which it updates together with `uv.lock` (the `uv` updates);
- the hooks in `.pre-commit-config.yaml` (the `pre-commit` updates).

Each of these version updates waits seven days before it takes a release, like `make update-deps`.
Dependabot security updates don't wait.

Dependabot's version updates don't change these:

- A package that is only in `uv.lock`, and not named in `pyproject.toml`.
  It changes with `make update-deps` or with a Dependabot security update.
- `UV_VERSION` in the workflows and the uv image in the `Dockerfile`.
  A Dependabot pull request can raise the `uv` pin in `uv.lock`, or the version of the `uv-lock` hook, past the uv version that the workflows install.
  Nothing compares these versions, and the next `make update-deps` updates all of them.
