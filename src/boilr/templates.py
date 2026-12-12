from dataclasses import dataclass

from boilr.validators import COMMIT_TYPES

GITIGNORE = "/specs/\n"


@dataclass(frozen=True)
class License:
    label: str
    key: str
    needs_holder: bool = False


LICENSES = (
    License("Nenhuma", ""),
    License("MIT", "mit", needs_holder=True),
    License("Apache 2.0", "apache-2.0"),
    License("GPL 3.0", "gpl-3.0"),
    License("BSD 3-Clause", "bsd-3-clause", needs_holder=True),
    License("Mozilla Public License 2.0", "mpl-2.0"),
)


def fill_license(body: str, year: int, holder: str) -> str:
    return body.replace("[year]", str(year)).replace("[fullname]", holder)


def contributing(name: str) -> str:
    types = ", ".join(f"`{item}`" for item in COMMIT_TYPES)
    return f"""# Contribuindo com o {name}

Obrigado pelo interesse em contribuir com o {name}.

## Branches

- `master`: versão estável.
- `dev`: integração do desenvolvimento.

Crie sua branch a partir de `dev` e abra o pull request de volta para `dev`.
A `master` recebe apenas merges vindos de `dev`.

## Commits

Formato: `tipo(escopo): sumário`

Exemplo: `chore(repo): add readme`

Tipos aceitos: {types}.

## Especificações

O diretório `specs/` é local e não é versionado.
"""


def security(name: str, contact: str) -> str:
    return f"""# Política de Segurança do {name}

## Como reportar uma vulnerabilidade

Não abra uma issue pública. Envie os detalhes para {contact}.

Inclua:

- descrição do problema e do impacto;
- passos para reproduzir;
- versão ou commit afetado.

## Versões suportadas

Correções de segurança são aplicadas à versão mais recente da branch `master`.
"""
