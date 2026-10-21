# Archicad-MCP

Приватный репозиторий: https://github.com/FATHERYARIK/home-26
В Git хранятся исходники, проект Archicad `.pln`, копия до исправления балконной двери,
план БТИ, превью и отчёты проверки. Автоматические `.bpn`, блокировки и локальное
Python-окружение исключены из обычного списка файлов, но сохранены вместе со всеми
остальными файлами рабочей папки в полном архиве `full_project_backup/`
(порядок распаковки — в README этой папки).

Проекты Archicad 29, которые Claude Code строит и правит через JSON API Archicad и аддон Tapir.

## Как продолжить работу с другого аккаунта Claude
1. Откройте Archicad 29 и проект, например `projects/kv26_bendery/kv26.pln`.
2. Откройте эту папку в Claude Code (desktop → Code → выбрать папку `~/Desktop/Archicad-MCP`).
3. Claude прочитает `CLAUDE.md` и `docs/HISTORY.md` — там всё, что нужно знать.

## Что установлено
- `archicad-mcp-server` (MCP-сервер, `~/.local/bin/archicad-mcp`), подключён в `.mcp.json`.
- Аддон Tapir 1.7.2 в `/Applications/Graphisoft/Archicad 29/Расширения Archicad/Tapir/`.
- Python-окружение: `uv sync`.

## Проекты
| Папка | Объект | Что есть |
|---|---|---|
| `projects/kv26_bendery` | кв. 26, ул. Московская, 30, г. Бендеры | Принятое исходное состояние, зафиксировано меткой `kv26-existing-2026-10-21` |
| `projects/kv26_replanning` | кв. 26 — перепланировка | Вариант 01: кабинет 2 м / 8,6 м², кухня 16,0 м², глухая перегородка, вход из прихожей |

Просмотр обоих проектов в 2D и 3D: [home-26-viewer.vercel.app](https://home-26-viewer.vercel.app).
Исходники и инструкции: [viewer/README.md](viewer/README.md).
