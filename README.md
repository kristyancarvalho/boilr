# boilr

A Python CLI that generates project boilerplate and publishes it to GitHub.

## What it creates

- `master` and `dev` branches.
- A `.gitignore` that excludes the root `specs/` directory.
- An English starter `README.md`.
- Optional `LICENSE`, `CONTRIBUTING.md`, and `SECURITY.md` files.
- An initial commit in `type(scope): summary` format (default: `chore(repo): add readme`).
- A GitHub repository, private by default.

## Requirements

- Python 3.10 or newer
- [git](https://git-scm.com/)
- [GitHub CLI](https://cli.github.com/) authenticated with `gh auth login`

## Installation

With [pipx](https://pipx.pypa.io/), install the `boilr` command for use from any directory:

```sh
pipx install .
```

For development:

```sh
make install
make run
```

## Usage

```sh
boilr
```

The program asks for:

| Prompt | Default |
| --- | --- |
| Project name | required |
| Project directory | current directory / project name |
| Repository description | empty |
| Name and email for commits | only if missing from git config |
| License | none |
| Copyright holder | `user.name` from git (MIT and BSD) |
| `CONTRIBUTING.md` | no |
| `SECURITY.md` and contact email | no |
| Visibility | private |
| Initial commit message | `chore(repo): add readme` |
| GitHub account confirmation | no |

The project directory is the full destination path. Relative paths and `~` are supported.
Nothing is created before the final confirmation. License text comes from the GitHub API.

To use a different GitHub account, run `gh auth switch` first.

## Development

| Command | Action |
| --- | --- |
| `make install` | creates `.venv` and installs dependencies |
| `make lint` | checks lint and formatting |
| `make format` | fixes and formats code |
| `make test` | runs the tests |
| `make check` | runs lint and tests |
| `make build` | builds the package |
| `make clean` | removes build artifacts |

See [CONTRIBUTING.md](CONTRIBUTING.md).
