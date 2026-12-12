from collections.abc import Callable

Validator = Callable[[str], str | None]


class Prompter:
    def __init__(
        self,
        read: Callable[[str], str] = input,
        write: Callable[[str], None] = print,
    ) -> None:
        self.read = read
        self.write = write

    def text(
        self,
        question: str,
        default: str = "",
        validate: Validator | None = None,
        required: bool = True,
    ) -> str:
        suffix = f" [{default}]" if default else ""
        while True:
            answer = self.read(f"{question}{suffix}: ").strip() or default
            if not answer:
                if not required:
                    return ""
                self.write("Este campo é obrigatório.")
                continue
            error = validate(answer) if validate else None
            if error is None:
                return answer
            self.write(error)

    def confirm(self, question: str, default: bool = False) -> bool:
        hint = "S/n" if default else "s/N"
        while True:
            answer = self.read(f"{question} [{hint}]: ").strip().lower()
            if not answer:
                return default
            if answer in ("s", "sim", "y", "yes"):
                return True
            if answer in ("n", "nao", "não", "no"):
                return False
            self.write("Responda com 's' ou 'n'.")

    def choose(self, question: str, options: list[str], default: int = 0) -> int:
        self.write(f"{question}:")
        for number, option in enumerate(options, start=1):
            self.write(f"  {number}) {option}")
        while True:
            answer = self.read(f"Opção [{default + 1}]: ").strip()
            if not answer:
                return default
            if answer.isdecimal() and 1 <= int(answer) <= len(options):
                return int(answer) - 1
            self.write(f"Escolha um número de 1 a {len(options)}.")
