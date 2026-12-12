import os
import sys
from collections.abc import Callable

Validator = Callable[[str], str | None]

COLORS = {
    "cyan": "\033[36m",
    "dim": "\033[2m",
    "green": "\033[32m",
    "red": "\033[31m",
    "yellow": "\033[33m",
}
RESET = "\033[0m"


class Prompter:
    def __init__(
        self,
        read: Callable[[str], str] = input,
        write: Callable[[str], None] = print,
        color: bool | None = None,
    ) -> None:
        self.read = read
        self._write = write
        self.color = (
            color
            if color is not None
            else sys.stdout.isatty()
            and "NO_COLOR" not in os.environ
            and os.environ.get("TERM") != "dumb"
        )

    def paint(self, value: str, color: str) -> str:
        if not self.color:
            return value
        return f"{COLORS[color]}{value}{RESET}"

    def write(self, message: str, color: str | None = None) -> None:
        self._write(self.paint(message, color) if color else message)

    def text(
        self,
        question: str,
        default: str = "",
        validate: Validator | None = None,
        required: bool = True,
    ) -> str:
        suffix = f" [{default}]" if default else ""
        while True:
            prompt = f"{self.paint(question, 'cyan')}{self.paint(suffix, 'dim')}: "
            answer = self.read(prompt).strip() or default
            if not answer:
                if not required:
                    return ""
                self.write("This field is required.", "red")
                continue
            error = validate(answer) if validate else None
            if error is None:
                return answer
            self.write(error, "red")

    def confirm(self, question: str, default: bool = False) -> bool:
        hint = "Y/n" if default else "y/N"
        while True:
            label = self.paint(question, "cyan")
            colored_hint = self.paint(f"[{hint}]", "dim")
            answer = self.read(f"{label} {colored_hint}: ").strip().lower()
            if not answer:
                return default
            if answer in ("y", "yes"):
                return True
            if answer in ("n", "no"):
                return False
            self.write("Please answer 'y' or 'n'.", "red")

    def choose(self, question: str, options: list[str], default: int = 0) -> int:
        self.write(f"{self.paint(question, 'cyan')}:")
        for number, option in enumerate(options, start=1):
            self.write(f"  {self.paint(str(number), 'yellow')}) {option}")
        while True:
            hint = self.paint(f"[{default + 1}]", "dim")
            answer = self.read(f"Option {hint}: ").strip()
            if not answer:
                return default
            if answer.isdecimal() and 1 <= int(answer) <= len(options):
                return int(answer) - 1
            self.write(f"Choose a number from 1 to {len(options)}.", "red")
