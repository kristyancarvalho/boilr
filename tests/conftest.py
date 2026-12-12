from pathlib import Path

import pytest

from boilr.prompts import Prompter
from boilr.runner import CommandError, Runner


class FakeGitHub(Runner):
    def __init__(self, root: Path, existing: tuple[str, ...] = (), fail_create: bool = False):
        self.remote = root / "remote.git"
        self.existing = existing
        self.fail_create = fail_create
        self.calls: list[list[str]] = []

    def run(self, args: list[str], cwd: Path | None = None) -> str:
        self.calls.append(args)
        if args[0] != "gh":
            return super().run(args, cwd)
        if args[1:3] == ["api", "user"]:
            return "octocat\n"
        if args[1] == "api":
            return "Copyright (c) [year] [fullname]\n"
        if args[1:3] == ["repo", "view"]:
            if args[3] in self.existing:
                return "{}"
            raise CommandError(args, "not found")
        if args[1:3] == ["repo", "create"]:
            if self.fail_create:
                raise CommandError(args, "boom")
            super().run(["git", "init", "--bare", str(self.remote)])
            super().run(["git", "remote", "add", "origin", str(self.remote)], cwd)
        return ""


def scripted(answers: list[str]) -> tuple[Prompter, list[str]]:
    queue = iter(answers)
    output: list[str] = []
    return Prompter(read=lambda _: next(queue), write=output.append), output


@pytest.fixture(autouse=True)
def isolated_git(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / "gitconfig"
    config.write_text("[user]\n\tname = Ada\n\temail = ada@example.com\n", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setattr("boilr.cli.shutil.which", lambda tool: tool)
