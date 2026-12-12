from datetime import date
from pathlib import Path

import pytest
from conftest import FakeGitHub, scripted

from boilr.cli import BoilrError, run
from boilr.runner import CommandError, Runner


def answers(base: Path, *extra: str, name: str = "demo") -> list[str]:
    return [name, str(base / name), *extra]


def git(path: Path, *args: str) -> str:
    return Runner().run(["git", *args], path).strip()


def test_full_flow(tmp_path: Path) -> None:
    github = FakeGitHub(tmp_path)
    prompter, _ = scripted(answers(tmp_path, "", "2", "", "y", "y", "", "", "", "y"))

    assert run(prompter, github) == 0

    project = tmp_path / "demo"
    assert (project / "README.md").read_text() == "# demo\n\nA brief description of demo.\n"
    assert (project / ".gitignore").read_text() == "/specs/\n"
    assert f"{date.today().year} Ada" in (project / "LICENSE").read_text()
    assert "demo" in (project / "CONTRIBUTING.md").read_text(encoding="utf-8")
    assert "ada@example.com" in (project / "SECURITY.md").read_text(encoding="utf-8")
    assert git(project, "log", "--format=%s") == "chore(repo): add readme"
    assert git(project, "branch", "--show-current") == "dev"
    assert git(github.remote, "branch", "--format=%(refname:short)").split() == ["dev", "master"]
    assert any("--private" in call for call in github.calls)


def test_minimal_public_project(tmp_path: Path) -> None:
    github = FakeGitHub(tmp_path)
    prompter, _ = scripted(answers(tmp_path, "", "", "", "", "2", "", "y"))

    assert run(prompter, github) == 0

    assert git(tmp_path / "demo", "ls-files").split() == [".gitignore", "README.md"]
    assert any("--public" in call for call in github.calls)


def test_specs_directory_is_ignored(tmp_path: Path) -> None:
    prompter, _ = scripted(answers(tmp_path, "", "", "", "", "", "", "y"))
    run(prompter, FakeGitHub(tmp_path))
    project = tmp_path / "demo"
    (project / "specs").mkdir()
    (project / "specs" / "a.md").write_text("x")

    assert git(project, "status", "--porcelain") == ""


def test_declined_confirmation_creates_nothing(tmp_path: Path) -> None:
    github = FakeGitHub(tmp_path)
    prompter, _ = scripted(answers(tmp_path, "", "", "", "", "", "", ""))

    assert run(prompter, github) == 1
    assert not (tmp_path / "demo").exists()
    assert not any(call[1:3] == ["repo", "create"] for call in github.calls)


def test_existing_repository_asks_again(tmp_path: Path) -> None:
    github = FakeGitHub(tmp_path, existing=("octocat/taken",))
    prompter, output = scripted(
        answers(tmp_path, *answers(tmp_path, "", "", "", "", "", "", "y"), name="taken")
    )

    assert run(prompter, github) == 0
    assert any("already exists on GitHub" in line for line in output)


def test_publish_failure_explains_how_to_finish(tmp_path: Path) -> None:
    prompter, _ = scripted(answers(tmp_path, "", "", "", "", "", "", "y"))

    with pytest.raises(BoilrError, match="gh repo create octocat/demo --private"):
        run(prompter, FakeGitHub(tmp_path, fail_create=True))

    assert (tmp_path / "demo" / ".git").is_dir()


def test_commit_failure_removes_new_directory(tmp_path: Path) -> None:
    class BrokenCommit(FakeGitHub):
        def run(self, args: list[str], cwd: Path | None = None) -> str:
            if args[:2] == ["git", "commit"]:
                raise CommandError(args, "boom")
            return super().run(args, cwd)

    prompter, _ = scripted(answers(tmp_path, "", "", "", "", "", "", "y"))

    with pytest.raises(CommandError):
        run(prompter, BrokenCommit(tmp_path))

    assert not (tmp_path / "demo").exists()
