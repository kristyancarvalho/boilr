import argparse
import shlex
import shutil
from datetime import date
from pathlib import Path

from boilr import __version__, templates
from boilr.project import Project, create_local, publish_commands
from boilr.prompts import Prompter
from boilr.runner import CommandError, Runner
from boilr.validators import commit_message_error, email_error, project_name_error

DEFAULT_COMMIT = "chore(repo): add readme"


class BoilrError(Exception):
    pass


def git_setting(runner: Runner, key: str) -> str:
    try:
        return runner.run(["git", "config", "--get", key]).strip()
    except CommandError:
        return ""


def current_user(runner: Runner) -> str:
    for tool in ("git", "gh"):
        if shutil.which(tool) is None:
            raise BoilrError(f"'{tool}' was not found on PATH. Install it before continuing.")
    try:
        return runner.run(["gh", "api", "user", "--jq", ".login"]).strip()
    except CommandError as error:
        raise BoilrError(f"{error}\nAuthenticate with: gh auth login") from error


def ask_location(prompter: Prompter, runner: Runner, owner: str) -> tuple[str, Path]:
    while True:
        name = prompter.text("Project name", validate=project_name_error)
        default = str(Path.cwd() / name)
        location = prompter.text("Project directory", default=default)
        path = Path(location).expanduser().resolve()
        if path.exists() and (not path.is_dir() or any(path.iterdir())):
            prompter.write(f"{path} already exists and is not empty.", "red")
        elif runner.succeeds(["gh", "repo", "view", f"{owner}/{name}", "--json", "name"]):
            prompter.write(f"The repository {owner}/{name} already exists on GitHub.", "red")
        else:
            return name, path


def ask_identity(prompter: Prompter, runner: Runner) -> dict[str, str]:
    identity = {}
    if not git_setting(runner, "user.name"):
        identity["user.name"] = prompter.text("Your name for commits")
    if not git_setting(runner, "user.email"):
        identity["user.email"] = prompter.text("Your email for commits", validate=email_error)
    return identity


def ask_files(
    prompter: Prompter,
    runner: Runner,
    name: str,
    description: str,
    identity: dict[str, str],
) -> dict[str, str]:
    files = {"README.md": templates.readme(name, description), ".gitignore": templates.GITIGNORE}

    labels = [item.label for item in templates.LICENSES]
    chosen = templates.LICENSES[prompter.choose("License", labels)]
    if chosen.key:
        holder = ""
        if chosen.needs_holder:
            default = identity.get("user.name") or git_setting(runner, "user.name")
            holder = prompter.text("Copyright holder", default=default)
        body = runner.run(["gh", "api", f"licenses/{chosen.key}", "--jq", ".body"])
        files["LICENSE"] = templates.fill_license(body, date.today().year, holder)

    if prompter.confirm("Create CONTRIBUTING.md?"):
        files["CONTRIBUTING.md"] = templates.contributing(name)

    if prompter.confirm("Create SECURITY.md?"):
        default = identity.get("user.email") or git_setting(runner, "user.email")
        contact = prompter.text(
            "Email for vulnerability reports",
            default=default,
            validate=email_error,
        )
        files["SECURITY.md"] = templates.security(name, contact)

    return files


def collect(prompter: Prompter, runner: Runner, owner: str) -> Project:
    name, path = ask_location(prompter, runner, owner)
    description = prompter.text("Repository description (optional)", required=False)
    identity = ask_identity(prompter, runner)
    files = ask_files(prompter, runner, name, description, identity)
    visibility = prompter.choose("Visibility", ["Private", "Public"])
    message = prompter.text(
        "Initial commit message",
        default=DEFAULT_COMMIT,
        validate=commit_message_error,
    )
    return Project(
        owner=owner,
        name=name,
        path=path,
        files=files,
        commit_message=message,
        private=visibility == 0,
        description=description,
        identity=identity,
    )


def summary(project: Project) -> str:
    return "\n".join(
        [
            "",
            f"Repository:   {project.slug} ({'private' if project.private else 'public'})",
            f"Directory:    {project.path}",
            f"Files:        {', '.join(project.files)}",
            "Branches:     master, dev",
            f"Commit:       {project.commit_message}",
            "",
        ]
    )


def publish(project: Project, runner: Runner) -> None:
    commands = publish_commands(project)
    for index, command in enumerate(commands):
        try:
            runner.run(command, project.path)
        except CommandError as error:
            pending = "\n".join(f"  {shlex.join(item)}" for item in commands[index:])
            raise BoilrError(
                f"{error}\n\nThe local project is at {project.path}.\n"
                f"To finish publishing, run these commands from that directory:\n{pending}"
            ) from error


def run(prompter: Prompter, runner: Runner) -> int:
    owner = current_user(runner)
    prompter.write(f"Authenticated GitHub account: {owner}", "green")
    project = collect(prompter, runner, owner)
    prompter.write(summary(project))
    if not prompter.confirm(f"Create this project under the '{owner}' account?"):
        prompter.write("Canceled. Nothing was created. To switch accounts: gh auth switch", "yellow")
        return 1
    create_local(project, runner)
    publish(project, runner)
    prompter.write(f"\nDone: https://github.com/{project.slug}", "green")
    prompter.write(f"Local project created at {project.path} on the dev branch.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="boilr",
        description="Generate project boilerplate and publish it to GitHub.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.parse_args(argv)
    prompter = Prompter()
    try:
        return run(prompter, Runner())
    except (BoilrError, CommandError, OSError) as error:
        prompter.write(f"Error: {error}", "red")
        return 1
    except (KeyboardInterrupt, EOFError):
        prompter.write("\nInterrupted.", "yellow")
        return 130
