from dataclasses import dataclass

from boilr.validators import COMMIT_TYPES

GITIGNORE = "/specs/\n"


@dataclass(frozen=True)
class License:
    label: str
    key: str
    needs_holder: bool = False


LICENSES = (
    License("None", ""),
    License("MIT", "mit", needs_holder=True),
    License("Apache 2.0", "apache-2.0"),
    License("GPL 3.0", "gpl-3.0"),
    License("BSD 3-Clause", "bsd-3-clause", needs_holder=True),
    License("Mozilla Public License 2.0", "mpl-2.0"),
)


def fill_license(body: str, year: int, holder: str) -> str:
    return body.replace("[year]", str(year)).replace("[fullname]", holder)


def readme(name: str, description: str) -> str:
    summary = description or f"A brief description of {name}."
    return f"# {name}\n\n{summary}\n"


def contributing(name: str) -> str:
    types = ", ".join(f"`{item}`" for item in COMMIT_TYPES)
    return f"""# Contributing to {name}

Thanks for your interest in contributing to {name}.

## Branches

- `master`: stable releases.
- `dev`: development integration.

Create your branch from `dev` and open a pull request back to `dev`.
Only merge changes from `dev` into `master`.

## Commits

Format: `type(scope): summary`

Example: `chore(repo): add readme`

Accepted types: {types}.

## Specifications

The `specs/` directory is local and is not versioned.
"""


def security(name: str, contact: str) -> str:
    return f"""# Security Policy for {name}

## Reporting a vulnerability

Do not open a public issue. Send the details to {contact}.

Include:

- a description of the issue and its impact;
- steps to reproduce it;
- the affected version or commit.

## Supported versions

Security fixes are applied to the latest version on the `master` branch.
"""
