# boilr

CLI em Python que cria o boilerplate de um projeto e o publica no GitHub.

## O que ele cria

- Branches `master` e `dev`.
- `.gitignore` ignorando `specs/` na raiz.
- `README.md` vazio.
- `LICENSE`, `CONTRIBUTING.md` e `SECURITY.md`, se você escolher.
- Primeiro commit no formato `tipo(escopo): sumário` (padrão: `chore(repo): add readme`).
- Repositório no GitHub, privado por padrão.

## Requisitos

- Python 3.10 ou superior
- [git](https://git-scm.com/)
- [GitHub CLI](https://cli.github.com/) autenticado (`gh auth login`)

## Instalação

Com [pipx](https://pipx.pypa.io/), para usar o comando `boilr` em qualquer diretório:

```sh
pipx install .
```

Para desenvolvimento:

```sh
make install
make run
```

## Uso

```sh
boilr
```

O programa pergunta:

| Pergunta | Padrão |
| --- | --- |
| Nome do projeto | obrigatório |
| Diretório onde criar o projeto | diretório atual |
| Descrição do repositório | vazia |
| Nome e e-mail para commits | só se o git não tiver |
| Licença | nenhuma |
| Titular dos direitos autorais | `user.name` do git (MIT e BSD) |
| CONTRIBUTING.md | não |
| SECURITY.md e e-mail de contato | não |
| Visibilidade | privado |
| Mensagem do primeiro commit | `chore(repo): add readme` |
| Confirmação do usuário do GitHub | não |

Nada é criado antes da confirmação final. O texto das licenças é obtido da API do GitHub.

Para usar outra conta, execute `gh auth switch` antes.

## Desenvolvimento

| Comando | Ação |
| --- | --- |
| `make install` | cria `.venv` e instala as dependências |
| `make lint` | verifica lint e formatação |
| `make format` | corrige e formata |
| `make test` | roda os testes |
| `make check` | lint e testes |
| `make build` | gera o pacote |
| `make clean` | remove artefatos |

Os testes usam git real e um GitHub simulado; nenhum repositório é criado.

Veja [CONTRIBUTING.md](CONTRIBUTING.md).
