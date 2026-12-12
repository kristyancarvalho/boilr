# Contribuindo com o boilr

Obrigado pelo interesse em contribuir com o boilr.

## Branches

- `master`: versão estável.
- `dev`: integração do desenvolvimento.

Crie sua branch a partir de `dev` e abra o pull request de volta para `dev`.
A `master` recebe apenas merges vindos de `dev`.

## Commits

Formato: `tipo(escopo): sumário`

Exemplo: `chore(repo): add readme`

Tipos aceitos: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.

## Especificações

O diretório `specs/` é local e não é versionado.

## Código

- Python 3.10 ou superior, sem dependências em tempo de execução.
- Não use comentários no código.
- Rode `make check` antes de abrir o pull request.
