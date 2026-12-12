import shutil
from dataclasses import dataclass, field
from pathlib import Path

from boilr.runner import CommandError, Runner

GH_CREDENTIALS = [
    "-c",
    "credential.helper=",
    "-c",
    "credential.helper=!gh auth git-credential",
]


@dataclass
class Project:
    owner: str
    name: str
    path: Path
    files: dict[str, str]
    commit_message: str
    private: bool = True
    description: str = ""
    identity: dict[str, str] = field(default_factory=dict)

    @property
    def slug(self) -> str:
        return f"{self.owner}/{self.name}"

    @property
    def visibility(self) -> str:
        return "private" if self.private else "public"


def create_local(project: Project, runner: Runner) -> None:
    existed = project.path.exists()
    project.path.mkdir(parents=True, exist_ok=True)
    try:
        for filename, content in project.files.items():
            (project.path / filename).write_text(content, encoding="utf-8", newline="\n")
        runner.run(["git", "init"], project.path)
        runner.run(["git", "symbolic-ref", "HEAD", "refs/heads/master"], project.path)
        for key, value in project.identity.items():
            runner.run(["git", "config", key, value], project.path)
        runner.run(["git", "add", "--force", "--", *project.files], project.path)
        runner.run(["git", "commit", "-m", project.commit_message], project.path)
        runner.run(["git", "branch", "dev"], project.path)
    except (CommandError, OSError):
        if not existed:
            shutil.rmtree(project.path, ignore_errors=True)
        raise


def publish_commands(project: Project) -> list[list[str]]:
    create = [
        "gh",
        "repo",
        "create",
        project.slug,
        f"--{project.visibility}",
        "--source=.",
        "--remote=origin",
    ]
    if project.description:
        create.append(f"--description={project.description}")
    push = ["git", *GH_CREDENTIALS, "push", "--set-upstream", "origin"]
    return [
        create,
        [*push, "master"],
        [*push, "dev"],
        ["gh", "repo", "edit", project.slug, "--default-branch", "master"],
        ["git", "checkout", "dev"],
    ]
