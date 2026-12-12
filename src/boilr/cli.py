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
            raise BoilrError(f"'{tool}' não encontrado no PATH. Instale antes de continuar.")
    try:
        return runner.run(["gh", "api", "user", "--jq", ".login"]).strip()
    except CommandError as error:
        raise BoilrError(f"{error}\nAutentique-se com: gh auth login") from error


def ask_location(prompter: Prompter, runner: Runner, owner: str) -> tuple[str, Path]:
    while True:
        name = prompter.text("Nome do projeto", validate=project_name_error)
        base = prompter.text("Diretório onde criar o projeto", default=str(Path.cwd()))
        path = Path(base).expanduser().resolve() / name
        if path.exists() and (not path.is_dir() or any(path.iterdir())):
            prompter.write(f"{path} já existe e não está vazio.")
        elif runner.succeeds(["gh", "repo", "view", f"{owner}/{name}", "--json", "name"]):
            prompter.write(f"O repositório {owner}/{name} já existe no GitHub.")
        else:
            return name, path


def ask_identity(prompter: Prompter, runner: Runner) -> dict[str, str]:
    identity = {}
    if not git_setting(runner, "user.name"):
        identity["user.name"] = prompter.text("Seu nome para os commits")
    if not git_setting(runner, "user.email"):
        identity["user.email"] = prompter.text("Seu e-mail para os commits", validate=email_error)
    return identity


def ask_files(
    prompter: Prompter,
    runner: Runner,
    name: str,
    identity: dict[str, str],
) -> dict[str, str]:
    files = {"README.md": "", ".gitignore": templates.GITIGNORE}

    labels = [item.label for item in templates.LICENSES]
    chosen = templates.LICENSES[prompter.choose("Licença", labels)]
    if chosen.key:
        holder = ""
        if chosen.needs_holder:
            default = identity.get("user.name") or git_setting(runner, "user.name")
            holder = prompter.text("Titular dos direitos autorais", default=default)
        body = runner.run(["gh", "api", f"licenses/{chosen.key}", "--jq", ".body"])
        files["LICENSE"] = templates.fill_license(body, date.today().year, holder)

    if prompter.confirm("Criar CONTRIBUTING.md?"):
        files["CONTRIBUTING.md"] = templates.contributing(name)

    if prompter.confirm("Criar SECURITY.md?"):
        default = identity.get("user.email") or git_setting(runner, "user.email")
        contact = prompter.text(
            "E-mail para reporte de vulnerabilidades",
            default=default,
            validate=email_error,
        )
        files["SECURITY.md"] = templates.security(name, contact)

    return files


def collect(prompter: Prompter, runner: Runner, owner: str) -> Project:
    name, path = ask_location(prompter, runner, owner)
    description = prompter.text("Descrição do repositório (opcional)", required=False)
    identity = ask_identity(prompter, runner)
    files = ask_files(prompter, runner, name, identity)
    visibility = prompter.choose("Visibilidade", ["Privado", "Público"])
    message = prompter.text(
        "Mensagem do primeiro commit",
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
            f"Repositório:  {project.slug} ({'privado' if project.private else 'público'})",
            f"Diretório:    {project.path}",
            f"Arquivos:     {', '.join(project.files)}",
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
                f"{error}\n\nO projeto local está em {project.path}.\n"
                f"Para concluir, execute dentro dele:\n{pending}"
            ) from error


def run(prompter: Prompter, runner: Runner) -> int:
    owner = current_user(runner)
    prompter.write(f"Conta do GitHub autenticada: {owner}")
    project = collect(prompter, runner, owner)
    prompter.write(summary(project))
    if not prompter.confirm(f"Confirma a criação com o usuário '{owner}'?"):
        prompter.write("Cancelado, nada foi criado. Para trocar de conta: gh auth switch")
        return 1
    create_local(project, runner)
    publish(project, runner)
    prompter.write(f"\nPronto: https://github.com/{project.slug}")
    prompter.write(f"Projeto local em {project.path}, na branch dev.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="boilr",
        description="Cria o boilerplate de um projeto e o publica no GitHub.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.parse_args(argv)
    prompter = Prompter()
    try:
        return run(prompter, Runner())
    except (BoilrError, CommandError, OSError) as error:
        prompter.write(f"Erro: {error}")
        return 1
    except (KeyboardInterrupt, EOFError):
        prompter.write("\nInterrompido.")
        return 130
