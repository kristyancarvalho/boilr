# Contributing to boilr

Thanks for your interest in contributing to boilr.

## Branches

- `master`: stable releases.
- `dev`: development integration.

Create your branch from `dev` and open a pull request back to `dev`.
Only merge changes from `dev` into `master`.

## Commits

Format: `type(scope): summary`

Example: `chore(repo): add readme`

Accepted types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.

## Specifications

The `specs/` directory is local and is not versioned.

## Code

- Python 3.10 or newer, with no runtime dependencies.
- Do not add comments to the code.
- Run `make check` before opening a pull request.
