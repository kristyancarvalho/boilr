import re

COMMIT_TYPES = (
    "feat",
    "fix",
    "docs",
    "style",
    "refactor",
    "perf",
    "test",
    "build",
    "ci",
    "chore",
    "revert",
)

NAME_PATTERN = re.compile(r"[A-Za-z0-9._-]{1,100}")
COMMIT_PATTERN = re.compile(rf"(?:{'|'.join(COMMIT_TYPES)})\([a-z0-9._-]+\): \S.*")
EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def project_name_error(value: str) -> str | None:
    if not NAME_PATTERN.fullmatch(value):
        return "Use apenas letras, números, ponto, hífen e underline (máx. 100)."
    if value.startswith(("-", ".")) or value.lower().endswith(".git"):
        return "O nome não pode começar com '-' ou '.', nem terminar com '.git'."
    return None


def commit_message_error(value: str) -> str | None:
    if COMMIT_PATTERN.fullmatch(value):
        return None
    return f"Use o formato tipo(escopo): sumário. Tipos: {', '.join(COMMIT_TYPES)}."


def email_error(value: str) -> str | None:
    if EMAIL_PATTERN.fullmatch(value):
        return None
    return "Informe um e-mail válido."
