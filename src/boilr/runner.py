import subprocess
from pathlib import Path


class CommandError(Exception):
    def __init__(self, args: list[str], detail: str) -> None:
        super().__init__(f"Falha ao executar `{' '.join(args)}`: {detail}")


class Runner:
    def run(self, args: list[str], cwd: Path | None = None) -> str:
        try:
            result = subprocess.run(
                args,
                cwd=cwd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
        except OSError as error:
            raise CommandError(args, str(error)) from error
        if result.returncode != 0:
            raise CommandError(args, result.stderr.strip() or result.stdout.strip())
        return result.stdout

    def succeeds(self, args: list[str], cwd: Path | None = None) -> bool:
        try:
            self.run(args, cwd)
        except CommandError:
            return False
        return True
